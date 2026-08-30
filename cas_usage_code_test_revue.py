from agent.agents_config import planificateur, codeur, tester_agent, reviseur, user_proxy


def resumer_court(texte, max_chars: int = 400) -> str:
    texte = texte or ""
    if len(texte) <= max_chars:
        return texte
    return texte[:max_chars] + "\n[...tronqué...]"


def executer_pipeline_code_test_revue(requete_utilisateur: str, max_iterations: int = 3):
    print("=" * 60)
    print("ÉTAPE 1 — Planificateur")
    print("=" * 60)

    user_proxy.initiate_chat(
        planificateur,
        message=requete_utilisateur,
        max_turns=1,
        clear_history=True,
    )
    plan = resumer_court(user_proxy.last_message(planificateur)["content"])
    print("\n[Plan transmis au Codeur] :", plan[:150], "...\n")

    code_actuel = None
    for iteration in range(1, max_iterations + 1):

        print("=" * 60)
        print(f"ÉTAPE 2 — Codeur (itération {iteration})")
        print("=" * 60)

        message_codeur = plan if code_actuel is None else (
            f"Plan initial :\n{plan}\n\nCorrections demandées :\n{feedback_final}"
        )
        user_proxy.initiate_chat(
            codeur,
            message=message_codeur,
            max_turns=1,
            clear_history=True,
        )
        code_actuel = user_proxy.last_message(codeur)["content"]

        print("=" * 60)
        print(f"ÉTAPE 3 — Testeur (itération {iteration})")
        print("=" * 60)

        user_proxy.initiate_chat(
            tester_agent,
            message=resumer_court(code_actuel),
            max_turns=1,
            clear_history=True,
        )
        tests_generes = resumer_court(user_proxy.last_message(tester_agent)["content"])

        print("=" * 60)
        print(f"ÉTAPE 4 — Réviseur (itération {iteration})")
        print("=" * 60)

        message_reviseur = (
            f"Code :\n{resumer_court(code_actuel)}\n\nTests proposés :\n{tests_generes}"
        )
        user_proxy.initiate_chat(
            reviseur,
            message=message_reviseur,
            max_turns=1,
            clear_history=True,
        )
        feedback_final = user_proxy.last_message(reviseur)["content"] or ""

        if "TERMINATE" in feedback_final:
            print("\n✅ Code + tests validés par le Réviseur. Fin du pipeline.")
            break
        else:
            print(f"\n⚠️ Corrections demandées, retour au Codeur (itération {iteration + 1})...")
    else:
        print(f"\n⏹️ Nombre maximal d'itérations ({max_iterations}) atteint sans validation.")

    print("\n" + "=" * 60)
    print("CODE FINAL")
    print("=" * 60)
    print(code_actuel)
    print("\n" + "=" * 60)
    print("TESTS FINAUX")
    print("=" * 60)
    print(tests_generes)


if __name__ == "__main__":
    executer_pipeline_code_test_revue(
        "Écris une fonction Python qui vérifie si une chaîne de caractères est un palindrome."
    )
