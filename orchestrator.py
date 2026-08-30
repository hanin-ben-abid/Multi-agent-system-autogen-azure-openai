from agent.agents_config import research_agent, writer_agent, reviewer_agent, tester_agent
from autogen.code_utils import extract_code
from security.code_filter import code_est_dangereux
import json
import queue
import threading
import autogen
from agent.agents_config import planificateur, codeur, reviseur, llm_config_primary
from memory.context_management import sliding_window
import time as time_module
import uuid
import json as json_module
from datetime import datetime
import os
from memory.long_term_memory import memoriser, rechercher_memoire

from agent.agents_config import outil_calculatrice, outil_recherche_fichier, outil_lire_fichier, outil_ecrire_fichier


def _hook_capture(message_queue):
    def hook(sender, message, recipient, silent):
        contenu = message.get("content") if isinstance(message, dict) else str(message)
        message_queue.put({"type": "message", "agent": sender.name, "content": contenu})
        return message
    return hook


def _filtre_securite_reply(recipient, messages, sender, config):
    dernier_message = messages[-1]
    blocs_code = extract_code(dernier_message.get("content", "") or "")
    for lang, code in blocs_code:
        if lang == "python" and code_est_dangereux(code):
            return True, "❌ Exécution refusée : le code contient des instructions potentiellement dangereuses (accès système, réseau, suppression de fichiers)."
    return False, None


def _creer_user_proxy(use_docker: bool):
    """Crée une instance fraîche de UserProxyAgent, avec le filtre de sécurité et les tools ré-enregistrés."""
    up = autogen.UserProxyAgent(
        name="user_proxy",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=5,
        is_termination_msg=lambda msg: "TERMINATE" in (msg.get("content") or ""),
        code_execution_config={"work_dir": "logs", "use_docker": use_docker, "timeout": 60},
    )
    up.register_reply(
        trigger=lambda sender: True,
        reply_func=_filtre_securite_reply,
        position=0,
    )

    up.register_for_execution(name="outil_calculatrice")(outil_calculatrice)
    up.register_for_execution(name="outil_recherche_fichier")(outil_recherche_fichier)
    up.register_for_execution(name="outil_lire_fichier")(outil_lire_fichier)
    up.register_for_execution(name="outil_ecrire_fichier")(outil_ecrire_fichier)

    return up


def lancer_workflow_streaming(requete_utilisateur: str, message_queue: queue.Queue,
                              max_round: int = 15, use_docker: bool = True):
    """Exécute le workflow dans un thread, avec paramètres configurables et suivi d'usage."""

    execution_id = str(uuid.uuid4())
    horodatage_debut = datetime.now().isoformat()
    debut_chrono = time_module.time()

    user_proxy_run = _creer_user_proxy(use_docker)

    allowed_transitions = {
        user_proxy_run: [planificateur],
        planificateur: [codeur],
        codeur: [user_proxy_run],
        reviseur: [codeur, user_proxy_run],
    }

    groupchat = autogen.GroupChat(
        agents=[user_proxy_run, planificateur, codeur, reviseur],
        messages=[],
        max_round=max_round,
        speaker_selection_method="auto",
        allowed_or_disallowed_speaker_transitions=allowed_transitions,
        speaker_transitions_type="allowed",
    )

    manager = autogen.GroupChatManager(
        groupchat=groupchat,
        llm_config=llm_config_primary,
        is_termination_msg=lambda msg: "TERMINATE" in (msg.get("content") or ""),
    )

    def hook_sliding_window(sender, message, recipient, silent):
        groupchat.messages = sliding_window(groupchat.messages, max_messages=10)
        return message

    hook = _hook_capture(message_queue)
    for agent in groupchat.agents:
        agent.register_hook("process_message_before_send", hook)
        agent.register_hook("process_message_before_send", hook_sliding_window)

    def run():
        max_tentatives = 3
        derniere_erreur = None

        for tentative in range(1, max_tentatives + 1):
            try:
                souvenirs = rechercher_memoire(requete_utilisateur, n_resultats=2)
                message_avec_contexte = requete_utilisateur
                if souvenirs and "Aucun souvenir" not in souvenirs:
                    message_avec_contexte = (
                        f"{requete_utilisateur}\n\n"
                        f"[Contexte issu de la mémoire long terme du projet]\n{souvenirs}"
                    )

                user_proxy_run.initiate_chat(manager, message=message_avec_contexte)
                resultat_final = groupchat.messages[-1].get("content", "") if groupchat.messages else ""

                usage = autogen.gather_usage_summary([user_proxy_run, planificateur, codeur, reviseur])
                resume_usage = usage.get("usage_excluding_cached_inference", {})
                total = resume_usage.get("total_cost", 0)
                prompt_tokens = sum(v.get("prompt_tokens", 0) for k, v in resume_usage.items() if k != "total_cost")
                completion_tokens = sum(v.get("completion_tokens", 0)
                                        for k, v in resume_usage.items() if k != "total_cost")

                duree_totale = round(time_module.time() - debut_chrono, 2)
                _sauvegarder_log_execution({
                    "execution_id": execution_id,
                    "horodatage": horodatage_debut,
                    "requete": requete_utilisateur,
                    "statut": "success",
                    "duree_secondes": duree_totale,
                    "nb_tours": len(groupchat.messages),
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "cout_usd": total,
                })

                memoriser(
                    texte=f"Requête : {requete_utilisateur}\nRésultat : {resultat_final[:500]}",
                    id_unique=execution_id,
                    metadata={"type": "execution", "date": horodatage_debut},
                )

                message_queue.put({
                    "type": "done",
                    "content": resultat_final,
                    "nb_tours": len(groupchat.messages),
                    "max_round": max_round,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "cout": total,
                    "execution_id": execution_id,
                })
                return

            except Exception as e:
                erreur_str = str(e)
                derniere_erreur = erreur_str

                erreur_reseau = "ConnectError" in erreur_str or "APIConnectionError" in erreur_str
                erreur_quota = "429" in erreur_str or "RateLimit" in erreur_str

                if (erreur_reseau or erreur_quota) and tentative < max_tentatives:
                    attente = 2 ** tentative  # backoff exponentiel : 2s, 4s, 8s
                    message_queue.put({
                        "type": "retry",
                        "content": f"Problème temporaire ({'réseau' if erreur_reseau else 'quota Azure'}), nouvelle tentative dans {attente}s... ({tentative}/{max_tentatives})",
                    })
                    time_module.sleep(attente)
                    continue
                else:
                    duree_totale = round(time_module.time() - debut_chrono, 2)
                    _sauvegarder_log_execution({
                        "execution_id": execution_id,
                        "horodatage": horodatage_debut,
                        "requete": requete_utilisateur,
                        "statut": "error",
                        "duree_secondes": duree_totale,
                        "erreur": erreur_str[:300],
                    })
                    message_queue.put({
                        "type": "error",
                        "content": _message_erreur_lisible(erreur_str),
                    })
                    return

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread


def _message_erreur_lisible(erreur_str: str) -> str:
    """Traduit une erreur technique en message compréhensible pour l'utilisateur."""
    if "ConnectError" in erreur_str or "getaddrinfo" in erreur_str:
        return "Impossible de contacter Azure OpenAI. Vérifiez votre connexion internet."
    if "429" in erreur_str or "RateLimit" in erreur_str:
        return "Le quota Azure OpenAI est temporairement dépassé. Réessayez dans quelques instants."
    if "docker" in erreur_str.lower():
        return "Docker n'est pas accessible. Vérifiez que Docker Desktop est démarré."
    if "Unauthorized" in erreur_str or "401" in erreur_str:
        return "Erreur d'authentification Azure. Vérifiez la clé API dans le fichier .env."
    return f"Une erreur inattendue est survenue : {erreur_str[:150]}"


def _sauvegarder_log_execution(donnees: dict):
    """Écrit un enregistrement structuré (JSON Lines) pour chaque exécution du workflow."""
    os.makedirs("logs", exist_ok=True)
    chemin = "logs/executions.jsonl"
    with open(chemin, "a", encoding="utf-8") as f:
        f.write(json_module.dumps(donnees, ensure_ascii=False) + "\n")


def _resumer_court(texte, max_chars=400):
    texte = texte or ""
    if len(texte) <= max_chars:
        return texte
    return texte[:max_chars] + "\n[...tronqué...]"


def lancer_cas_usage_redaction_streaming(sujet: str, message_queue: queue.Queue, max_iterations: int = 3):
    """Pipeline Recherche → Rédaction → Critique, avec streaming vers la queue."""

    def run():
        execution_id = str(uuid.uuid4())
        debut_chrono = time_module.time()
        try:
            up = _creer_user_proxy(use_docker=False)

            up.initiate_chat(
                research_agent, message=f"Recherche des informations sur : {sujet}", max_turns=4, clear_history=True)
            infos = _resumer_court(up.last_message(research_agent)["content"])
            message_queue.put({"type": "message", "agent": "research_agent", "content": infos})

            texte_actuel = None
            for i in range(1, max_iterations + 1):
                msg_writer = f"Sujet : {sujet}\n\nInfos :\n{infos}" if texte_actuel is None else (
                    f"Corrige selon :\n{feedback}\n\nTexte précédent :\n{_resumer_court(texte_actuel)}"
                )
                up.initiate_chat(writer_agent, message=msg_writer, max_turns=1, clear_history=True)
                texte_actuel = up.last_message(writer_agent)["content"]
                message_queue.put({"type": "message", "agent": "writer_agent", "content": texte_actuel})

                up.initiate_chat(reviewer_agent, message=_resumer_court(texte_actuel), max_turns=1, clear_history=True)
                feedback = up.last_message(reviewer_agent)["content"] or ""
                message_queue.put({"type": "message", "agent": "reviewer_agent", "content": feedback})

                if "TERMINATE" in feedback:
                    break

            duree = round(time_module.time() - debut_chrono, 2)
            message_queue.put({
                "type": "done", "content": texte_actuel, "nb_tours": i,
                "max_round": max_iterations, "prompt_tokens": 0, "completion_tokens": 0,
                "cout": 0, "execution_id": execution_id,
            })
        except Exception as e:
            message_queue.put({"type": "error", "content": _message_erreur_lisible(str(e))})

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread


def lancer_cas_usage_code_test_streaming(requete: str, message_queue: queue.Queue, max_iterations: int = 3):
    """Pipeline Planificateur → Codeur → Testeur → Réviseur, avec streaming vers la queue."""

    def run():
        execution_id = str(uuid.uuid4())
        debut_chrono = time_module.time()
        try:
            up = _creer_user_proxy(use_docker=True)

            up.initiate_chat(planificateur, message=requete, max_turns=1, clear_history=True)
            plan = _resumer_court(up.last_message(planificateur)["content"])
            message_queue.put({"type": "message", "agent": "planificateur", "content": plan})

            code_actuel = None
            for i in range(1, max_iterations + 1):
                msg_codeur = plan if code_actuel is None else f"Plan :\n{plan}\n\nCorrections :\n{feedback}"
                up.initiate_chat(codeur, message=msg_codeur, max_turns=1, clear_history=True)
                code_actuel = up.last_message(codeur)["content"]
                message_queue.put({"type": "message", "agent": "codeur", "content": code_actuel})

                up.initiate_chat(tester_agent, message=_resumer_court(code_actuel), max_turns=1, clear_history=True)
                tests = _resumer_court(up.last_message(tester_agent)["content"])
                message_queue.put({"type": "message", "agent": "tester_agent", "content": tests})

                up.initiate_chat(
                    reviseur, message=f"Code:\n{_resumer_court(code_actuel)}\n\nTests:\n{tests}", max_turns=1, clear_history=True)
                feedback = up.last_message(reviseur)["content"] or ""
                message_queue.put({"type": "message", "agent": "reviseur", "content": feedback})

                if "TERMINATE" in feedback:
                    break

            duree = round(time_module.time() - debut_chrono, 2)
            message_queue.put({
                "type": "done", "content": code_actuel, "nb_tours": i,
                "max_round": max_iterations, "prompt_tokens": 0, "completion_tokens": 0,
                "cout": 0, "execution_id": execution_id,
            })
        except Exception as e:
            message_queue.put({"type": "error", "content": _message_erreur_lisible(str(e))})

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread
