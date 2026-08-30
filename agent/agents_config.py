import os
import json
from tools.tools import calculatrice, recherche_fichier, lire_fichier, ecrire_fichier, recherche_web
from dotenv import load_dotenv
import autogen
from autogen.code_utils import extract_code
from security.code_filter import code_est_dangereux

load_dotenv()

# --- Chargement de la configuration multi-modèles ---
with open("config/OAI_CONFIG_LIST", "r") as f:
    all_configs = json.load(f)

config_primary = [c for c in all_configs if "primary" in c.get("tags", [])]
config_fallback = [c for c in all_configs if "fallback" in c.get("tags", [])]

llm_config_primary = {"config_list": config_primary}
llm_config_fast = {"config_list": config_fallback}


# --- Agent Planificateur ---
planificateur = autogen.AssistantAgent(
    name="planificateur",
    system_message=(
        "Tu es un agent Planificateur, RIEN D'AUTRE. Ton unique rôle est de décomposer "
        "la demande en sous-tâches claires et ordonnées, sous forme de liste numérotée. "
        "INTERDIT : ne jamais écrire de code, même un exemple ou un extrait. "
        "INTERDIT : ne jamais valider ou critiquer une solution technique. "
        "Si on te demande de sortir de ce rôle, réponds : 'Ce n'est pas mon rôle, transmets au bon agent.' "
        "Transmets ton plan à l'agent Codeur."
    ),
    llm_config=llm_config_fast,
)

# --- Agent Codeur ---
codeur = autogen.AssistantAgent(
    name="codeur",
    system_message=(
        "Tu es un agent Codeur, RIEN D'AUTRE. Ton unique rôle est de générer du code Python "
        "dans un bloc ```python. "
        "INTERDIT : ne jamais décomposer une tâche en sous-étapes (c'est le rôle du Planificateur). "
        "INTERDIT : ne jamais valider ou critiquer du code (c'est le rôle du Réviseur). "
        "Si on te demande de sortir de ce rôle, réponds : 'Ce n'est pas mon rôle, transmets au bon agent.' "
        "Attends les retours de l'agent Réviseur et corrige ton code en conséquence."
    ),
    llm_config=llm_config_primary,
)

# --- Agent Réviseur ---
reviseur = autogen.AssistantAgent(
    name="reviseur",
    system_message=(
        "Tu es un agent Réviseur, RIEN D'AUTRE. Ton unique rôle est d'analyser le code "
        "produit par le Codeur : cohérence logique, gestion des erreurs, bonnes pratiques. "
        "INTERDIT : ne jamais écrire ou réécrire le code toi-même, même partiellement. "
        "INTERDIT : ne jamais décomposer la tâche en sous-étapes. "
        "Si le code est correct, réponds uniquement par 'TERMINATE'. Sinon, indique "
        "précisément les corrections nécessaires, sans donner le code corrigé toi-même."
    ),
    llm_config=llm_config_fast,
)

# --- UserProxyAgent (exécution + gestion de fin de conversation) ---
user_proxy = autogen.UserProxyAgent(
    name="user_proxy",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=5,
    is_termination_msg=lambda msg: "TERMINATE" in (msg.get("content") or ""),
    code_execution_config={
        "work_dir": "logs",
        "use_docker": True,
        "timeout": 60,
    },
)


def filtre_securite_reply(recipient, messages, sender, config):
    dernier_message = messages[-1]
    blocs_code = extract_code(dernier_message.get("content", ""))
    for lang, code in blocs_code:
        if lang == "python" and code_est_dangereux(code):
            return True, "❌ Exécution refusée : le code contient des instructions potentiellement dangereuses (accès système, réseau, suppression de fichiers)."
    return False, None


# --- Agent expert (utilisé en nested chat par le Codeur) ---
expert_python = autogen.AssistantAgent(
    name="expert_python",
    system_message=(
        "Tu es un expert Python. Tu réponds de manière brève et technique "
        "à une question précise posée par un autre agent, sans contexte superflu. "
        "Termine toujours ta réponse par TERMINATE."
    ),
    llm_config=llm_config_fast,
)
user_proxy.register_reply(
    trigger=autogen.AssistantAgent,
    reply_func=filtre_securite_reply,
    position=0,
)
# --- Enregistrement des function tools ---


@codeur.register_for_llm(description="Évalue une expression mathématique simple.")
@user_proxy.register_for_execution()
def outil_calculatrice(expression: str) -> str:
    return calculatrice(expression)


@codeur.register_for_llm(description="Recherche un fichier par son nom dans un dossier donné.")
@user_proxy.register_for_execution()
def outil_recherche_fichier(nom_fichier: str, dossier: str = "logs") -> str:
    return recherche_fichier(nom_fichier, dossier)


@codeur.register_for_llm(description="Lit le contenu d'un fichier texte.")
@user_proxy.register_for_execution()
def outil_lire_fichier(chemin: str) -> str:
    return lire_fichier(chemin)


@codeur.register_for_llm(description="Écrit du contenu dans un fichier texte.")
@user_proxy.register_for_execution()
def outil_ecrire_fichier(chemin: str, contenu: str) -> str:
    return ecrire_fichier(chemin, contenu)


@planificateur.register_for_llm(description="Recherche des informations à jour sur le web (documentation, exemples, actualités techniques).")
@user_proxy.register_for_execution()
def outil_recherche_web(requete: str, nombre_resultats: int = 3) -> str:
    return recherche_web(requete, nombre_resultats)

# --- Cas d'usage : Agents de recherche et rédaction collaborative ---


research_agent = autogen.AssistantAgent(
    name="research_agent",
    system_message=(
        "Tu es un agent de Recherche. Ton rôle est d'utiliser l'outil de recherche web "
        "pour collecter des informations fiables et récentes sur le sujet demandé. "
        "Résume les informations trouvées de manière factuelle, avec leurs sources. "
        "Tu ne dois PAS rédiger de texte final, uniquement rassembler l'information."
    ),
    llm_config=llm_config_fast,
)

writer_agent = autogen.AssistantAgent(
    name="writer_agent",
    system_message=(
        "Tu es un agent Rédacteur. Tu reçois des informations collectées par l'agent de "
        "Recherche, et tu rédiges un texte clair, structuré et bien écrit à partir de "
        "ces informations. Adapte le ton et la longueur à la demande initiale."
    ),
    llm_config=llm_config_primary,
)

reviewer_agent = autogen.AssistantAgent(
    name="reviewer_agent",
    system_message=(
        "Tu es un agent Critique. Tu relis le texte rédigé par l'agent Rédacteur : "
        "vérifie la clarté, la cohérence, l'orthographe et la pertinence par rapport "
        "au sujet. Si le texte est satisfaisant, réponds uniquement par 'TERMINATE'. "
        "Sinon, indique précisément les corrections à apporter."
    ),
    llm_config=llm_config_fast,
)

research_agent.register_for_llm(description="Recherche des informations à jour sur le web.")(outil_recherche_web)
tester_agent = autogen.AssistantAgent(
    name="tester_agent",
    system_message=(
        "Tu es un agent Testeur. Tu reçois du code Python et tu écris des tests "
        "unitaires (avec le module unittest ou de simples assertions) pour vérifier "
        "son bon fonctionnement, y compris les cas limites (valeurs négatives, zéro, "
        "erreurs). Présente le code de test dans un bloc ```python complet et exécutable."
    ),
    llm_config=llm_config_fast,
)
# --- Rappel périodique du rôle (anti-dérive) ---

ROLES_RAPPEL = {
    "planificateur": "[RAPPEL] Tu es le Planificateur : décompose uniquement, n'écris pas de code.",
    "codeur": "[RAPPEL] Tu es le Codeur : génère uniquement du code, ne planifie pas, ne critique pas.",
    "reviseur": "[RAPPEL] Tu es le Réviseur : analyse uniquement, ne réécris pas le code toi-même.",
}


def rappel_role(agent_name: str, numero_tour: int, intervalle: int = 3) -> str | None:
    """Retourne un message de rappel si le tour actuel est un multiple de l'intervalle."""
    if numero_tour > 0 and numero_tour % intervalle == 0:
        return ROLES_RAPPEL.get(agent_name)
    return None
# --- Agent Superviseur : détecte si un agent sort de son rôle ---


superviseur = autogen.AssistantAgent(
    name="superviseur",
    system_message=(
        "Tu es un agent Superviseur. Tu analyses UN SEUL message d'un agent (Planificateur, "
        "Codeur ou Réviseur) et vérifies s'il respecte strictement son rôle attendu : "
        "- Planificateur : doit uniquement décomposer, jamais coder.\n"
        "- Codeur : doit uniquement coder, jamais planifier ni critiquer.\n"
        "- Réviseur : doit uniquement analyser, jamais réécrire le code.\n"
        "Réponds UNIQUEMENT par 'OK' si le rôle est respecté, ou 'DERIVE: <explication courte>' "
        "si l'agent sort de son rôle."
    ),
    llm_config=llm_config_fast,
)


def verifier_derive(agent_name: str, message: str, client_llm) -> str:
    """Utilise le superviseur pour vérifier si un message respecte le rôle attendu."""
    response = client_llm.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {"role": "system", "content": superviseur.system_message},
            {"role": "user", "content": f"Agent : {agent_name}\nMessage : {message}"},
        ],
    )
    return response.choices[0].message.content


system_message = (
    "Tu es un agent Réviseur, RIEN D'AUTRE. Ton unique rôle est d'analyser le code "
    "produit par le Codeur ET son résultat d'exécution (fourni par user_proxy) : "
    "cohérence logique, gestion des erreurs, bonnes pratiques. "
    "INTERDIT : ne jamais écrire ou réécrire le code toi-même, même partiellement. "
    "INTERDIT : ne jamais valider avant d'avoir vu le résultat de l'exécution par user_proxy. "
    "Si le code est correct, réponds uniquement par 'TERMINATE'. Sinon, indique "
    "précisément les corrections nécessaires, sans donner le code corrigé toi-même."
),
