from agent.agents_config import research_agent, writer_agent, reviewer_agent, user_proxy


def resumer_court(texte, max_chars: int = 400) -> str:
    texte = texte or ""
    if len(texte) <= max_chars:
        return texte
    return texte[:max_chars] + "\n[...tronqué...]"


def executer_cas_usage(sujet: str, max_iterations: int = 3):
    print("=" * 60)
    print("ÉTAPE 1 — Recherche")
    print("=" * 60)

    user_proxy.initiate_chat(
        research_agent,
        message=f"Recherche des informations sur le sujet suivant : {sujet}",
        max_turns=4,
        clear_history=True,
    )
    informations = user_proxy.last_message(research_agent)["content"]
    informations_resume = resumer_court(informations)
    print("\n[Infos transmises à la rédaction] :", informations_resume[:150], "...\n")

    texte_actuel = None
    for iteration in range(1, max_iterations + 1):
        print("=" * 60)
        print(f"ÉTAPE 2 — Rédaction (itération {iteration})")
        print("=" * 60)

        message_writer = (
            f"Sujet : {sujet}\n\nInformations collectées :\n{informations_resume}"
            if texte_actuel is None
            else f"Corrige le texte précédent selon ces retours :\n{feedback_reviewer}\n\nTexte précédent :\n{resumer_court(texte_actuel)}"
        )

        user_proxy.initiate_chat(
            writer_agent,
            message=message_writer,
            max_turns=1,
            clear_history=True,
        )
        texte_actuel = user_proxy.last_message(writer_agent)["content"]

        print("=" * 60)
        print(f"ÉTAPE 3 — Critique (itération {iteration})")
        print("=" * 60)

        user_proxy.initiate_chat(
            reviewer_agent,
            message=resumer_court(texte_actuel),
            max_turns=1,
            clear_history=True,
        )
        feedback_reviewer = user_proxy.last_message(reviewer_agent)["content"]

        if "TERMINATE" in feedback_reviewer:
            print("\n✅ Texte validé par le Reviewer. Fin du pipeline.")
            break
        else:
            print(f"\n⚠️ Corrections demandées, retour à la rédaction (itération {iteration + 1})...")
    else:
        print(f"\n⏹️ Nombre maximal d'itérations ({max_iterations}) atteint sans validation.")

    print("\n" + "=" * 60)
    print("TEXTE FINAL")
    print("=" * 60)
    print(texte_actuel)


if __name__ == "__main__":
    executer_cas_usage("Les avantages de l'intelligence artificielle multi-agents")
