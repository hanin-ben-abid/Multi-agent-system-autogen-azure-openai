from agent.agents_config import codeur, expert_python, user_proxy

# --- Configuration du nested chat ---
# Quand le Codeur reçoit un message, il consulte d'abord l'expert_python
# avant de générer sa réponse finale.

nested_chat_queue = [
    {
        "recipient": expert_python,
        "message": "Quelles sont les bonnes pratiques Python à respecter pour cette tâche ? Sois bref.",
        "max_turns": 1,
        "summary_method": "last_msg",
    }
]

codeur.register_nested_chats(
    trigger=user_proxy,
    chat_queue=nested_chat_queue,
)

# --- Test : le Codeur reçoit une requête, consulte l'expert en interne, puis répond ---
if __name__ == "__main__":
    user_proxy.initiate_chat(
        codeur,
        message="Écris une fonction Python qui divise deux nombres, avec gestion des erreurs.",
        max_turns=1,
    )
