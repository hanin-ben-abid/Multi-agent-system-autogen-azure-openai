import json
from agent.agents_config import planificateur, codeur, reviseur, user_proxy

# --- Chargement config LLM (déjà géré dans agents_config.py) ---


import os
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

client_resume = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)


def resumer(texte: str, max_chars: int = 500) -> str:
    """Résume un texte via un modèle léger (gpt-5-mini), en conservant les informations essentielles (dont TERMINATE)."""
    if len(texte) <= max_chars:
        return texte

    response = client_resume.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "Tu résumes un message technique de manière concise, "
                    "en conservant impérativement tous les éléments critiques : "
                    "décisions prises, erreurs identifiées, et le mot-clé TERMINATE "
                    "s'il est présent dans le texte original."
                ),
            },
            {"role": "user", "content": texte},
        ],
    )
    return response.choices[0].message.content


def executer_pipeline(requete_utilisateur: str, max_iterations: int = 3):
    print("=" * 60)
    print("ÉTAPE A — Planificateur")
    print("=" * 60)

    # A : Planificateur
    user_proxy.initiate_chat(
        planificateur,
        message=requete_utilisateur,
        max_turns=1,
        clear_history=True,
    )
    plan = user_proxy.last_message(planificateur)["content"]
    plan_resume = resumer(plan)
    print("\n[Contexte transmis à l'étape B] :", plan_resume[:150], "...\n")

    # B ↔ C : Codeur ↔ Réviseur (boucle avec branchement)
    code_actuel = None
    for iteration in range(1, max_iterations + 1):
        print("=" * 60)
        print(f"ÉTAPE B — Codeur (itération {iteration})")
        print("=" * 60)

        message_codeur = plan_resume if code_actuel is None else (
            f"Plan initial :\n{plan_resume}\n\n"
            f"Corrections demandées par le Réviseur :\n{feedback_reviseur}"
        )

        user_proxy.initiate_chat(
            codeur,
            message=message_codeur,
            max_turns=1,
            clear_history=True,
        )
        code_actuel = user_proxy.last_message(codeur)["content"]

        print("=" * 60)
        print(f"ÉTAPE C — Réviseur (itération {iteration})")
        print("=" * 60)

        user_proxy.initiate_chat(
            reviseur,
            message=resumer(code_actuel),
            max_turns=1,
            clear_history=True,
        )
        feedback_reviseur = user_proxy.last_message(reviseur)["content"]

        # Branchement : validé -> on sort de la boucle ; sinon -> on repart au Codeur
        if "TERMINATE" in feedback_reviseur:
            print("\n✅ Code validé par le Réviseur. Fin du pipeline.")
            break
        else:
            print(f"\n⚠️ Corrections demandées, retour à l'étape B (itération {iteration + 1})...")
    else:
        print(f"\n⏹️ Nombre maximal d'itérations ({max_iterations}) atteint sans validation.")

    print("\n" + "=" * 60)
    print("RÉSULTAT FINAL")
    print("=" * 60)
    print(code_actuel)


if __name__ == "__main__":
    executer_pipeline(
        "Écris une fonction Python qui calcule la factorielle d'un nombre, avec gestion des erreurs."
    )
