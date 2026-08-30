from agent.agents_config import planificateur, user_proxy

user_proxy.initiate_chat(
    planificateur,
    message="Utilise l'outil de recherche web pour trouver la dernière version stable de Python.",
    max_turns=3,
)
