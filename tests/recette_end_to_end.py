import sys
import os
import time
import concurrent.futures

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

SCENARIOS = [
    "Écris une fonction Python qui calcule la factorielle d'un nombre.",
    "Combien font 25 * 4 ? Utilise l'outil calculatrice.",
]


def executer_recette():
    from agent.agents_config import user_proxy
    from orchestrator import _construire_groupchat

    resultats = []

    for i, scenario in enumerate(SCENARIOS, 1):
        print(f"\n{'=' * 60}")
        print(f"Scénario {i}/{len(SCENARIOS)} : {scenario}")
        print(f"{'=' * 60}")

        debut = time.time()
        groupchat, manager = _construire_groupchat()

        executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        try:
            future = executor.submit(user_proxy.initiate_chat, manager, message=scenario)
            future.result(timeout=180)
            duree = time.time() - debut
            statut = "✅ SUCCÈS"
            nb_tours = len(groupchat.messages)
        except concurrent.futures.TimeoutError:
            duree = time.time() - debut
            statut = "⏱️ TIMEOUT (90s dépassées)"
            nb_tours = len(groupchat.messages)
        except Exception as e:
            duree = time.time() - debut
            statut = f"❌ ÉCHEC : {e}"
            nb_tours = len(groupchat.messages)
        finally:
            executor.shutdown(wait=False)

        resultats.append({
            "scenario": scenario,
            "statut": statut,
            "duree": round(duree, 1),
            "tours": nb_tours,
        })

    print(f"\n\n{'=' * 60}")
    print("RÉCAPITULATIF DE LA RECETTE")
    print(f"{'=' * 60}")
    for r in resultats:
        print(f"{r['statut']} | {r['duree']}s | {r['tours']} tours | {r['scenario'][:50]}")

    reussis = sum(1 for r in resultats if "SUCCÈS" in r["statut"])
    print(f"\nTotal : {reussis}/{len(resultats)} scénarios réussis")


if __name__ == "__main__":
    executer_recette()
