import json
import concurrent.futures
from agent.agents_config import planificateur, codeur, reviseur, user_proxy
import autogen
from memory.context_management import sliding_window, limiter_par_tokens
# --- Configuration du GroupChat ---
groupchat = autogen.GroupChat(
    agents=[user_proxy, planificateur, codeur, reviseur],
    messages=[],
    max_round=10,
    speaker_selection_method="auto",  # "auto" = un LLM choisit dynamiquement le prochain agent
    # Alternative testable : "round_robin" (ordre fixe et cyclique des agents)
)
# --- Application de la gestion de contexte (sliding window) ---
groupchat.messages = sliding_window(groupchat.messages, max_messages=10)

# --- Chargement de la config LLM pour le manager ---
with open("config/OAI_CONFIG_LIST", "r") as f:
    all_configs = json.load(f)

config_primary = [c for c in all_configs if "primary" in c.get("tags", [])]
manager_llm_config = {"config_list": config_primary}

# --- GroupChatManager : orchestre les échanges ---
manager = autogen.GroupChatManager(
    groupchat=groupchat,
    llm_config=manager_llm_config,
    is_termination_msg=lambda msg: "TERMINATE" in msg.get("content", ""),
)

# --- Lancement de la conversation ---


TIMEOUT_GLOBAL_SECONDS = 120  # 2 minutes max pour toute la conversation


def lancer_conversation():
    user_proxy.initiate_chat(
        manager,
        message="Écris une fonction Python qui vérifie si un nombre est premier, avec des tests.",
    )


with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
    future = executor.submit(lancer_conversation)
    try:
        future.result(timeout=TIMEOUT_GLOBAL_SECONDS)
    except concurrent.futures.TimeoutError:
        print(f"\n⚠️ ARRÊT FORCÉ : la conversation a dépassé {TIMEOUT_GLOBAL_SECONDS} secondes.")
