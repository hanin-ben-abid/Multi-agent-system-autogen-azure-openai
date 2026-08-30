from memory.long_term_memory import memoriser, rechercher_memoire

# --- Simulation : on mémorise quelques faits liés au projet ---
memoriser(
    texte="L'agent Codeur utilise le modèle gpt-5, l'agent Testeur utilise gpt-5-mini.",
    id_unique="fait_1",
    metadata={"type": "configuration"},
)

memoriser(
    texte="Le projet utilise Docker pour l'exécution sécurisée du code généré par les agents.",
    id_unique="fait_2",
    metadata={"type": "securite"},
)

memoriser(
    texte="Le système gère les boucles infinies via max_consecutive_auto_reply et is_termination_msg.",
    id_unique="fait_3",
    metadata={"type": "robustesse"},
)

# --- Recherche dans la mémoire long terme ---
resultat = rechercher_memoire("Quel modèle utilise l'agent Codeur ?")
print("Résultat de la recherche :")
print(resultat)
