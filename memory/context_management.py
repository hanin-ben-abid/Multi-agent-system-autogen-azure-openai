def sliding_window(messages: list, max_messages: int = 10) -> list:
    """Conserve uniquement les N derniers messages d'une conversation."""
    if len(messages) <= max_messages:
        return messages
    return messages[-max_messages:]


def estimer_tokens(texte: str) -> int:
    """Estimation approximative du nombre de tokens (règle empirique : ~4 caractères = 1 token)."""
    return len(texte) // 4


def limiter_par_tokens(messages: list, max_tokens: int = 4000) -> list:
    """Conserve les messages les plus récents jusqu'à atteindre la limite de tokens (en partant de la fin)."""
    messages_retenus = []
    total_tokens = 0

    for msg in reversed(messages):
        contenu = msg.get("content") or ""
        tokens_msg = estimer_tokens(contenu)
        if total_tokens + tokens_msg > max_tokens:
            break
        messages_retenus.insert(0, msg)
        total_tokens += tokens_msg

    return messages_retenus


def resumer_historique(messages: list, client_llm, modele: str = "gpt-5-mini") -> str:
    """Résume l'historique complet d'une conversation via un appel LLM léger."""
    historique_texte = "\n".join(
        f"{m.get('name', m.get('role', '?'))}: {m.get('content', '')}" for m in messages
    )

    if not historique_texte.strip():
        return "Aucun historique à résumer."

    response = client_llm.chat.completions.create(
        model=modele,
        messages=[
            {
                "role": "system",
                "content": (
                    "Résume cette conversation entre agents de manière concise, en "
                    "conservant les décisions prises, le code produit, et les points "
                    "encore en suspens."
                ),
            },
            {"role": "user", "content": historique_texte},
        ],
    )
    return response.choices[0].message.content
