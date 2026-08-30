import sys
import os
import time
import concurrent.futures

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

REQUETES = [
    "Écris une fonction qui additionne deux nombres.",
    "Écris une fonction qui multiplie deux nombres.",
    "Écris une fonction qui soustrait deux nombres.",
]


def executer_une_requete(requete, index):
    from agent.agents_config import user_proxy
    from orchestrator import _construire_groupchat

    debut = time.time()
    groupchat, manager = _construire_groupchat()

    try:
        user_proxy.initiate_chat(manager, message=requete)
        duree = time.time() - debut
        return {"index": index, "statut": "✅ SUCCÈS", "duree": round(duree, 1)}
    except Exception as e:
        duree = time.time() - debut
        return {"index": index, "statut": f"❌ ÉCHEC : {e}", "duree": round(duree, 1)}


def executer_test_charge():
    print("Lancement de 3 requêtes simultanées...")
    debut_global = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(executer_une_requete, req, i)
            for i, req in enumerate(REQUETES, 1)
        ]
        resultats = [f.result() for f in concurrent.futures.as_completed(futures)]

    duree_globale = time.time() - debut_global

    print(f"\n{'=' * 60}")
    print("RÉSULTAT DU TEST DE CHARGE (3 requêtes simultanées)")
    print(f"{'=' * 60}")
    for r in sorted(resultats, key=lambda x: x["index"]):
        print(f"Requête {r['index']} : {r['statut']} ({r['duree']}s)")

    reussies = sum(1 for r in resultats if "SUCCÈS" in r["statut"])
    print(f"\nTotal : {reussies}/3 requêtes réussies en {round(duree_globale, 1)}s (temps global)")


if __name__ == "__main__":
    executer_test_charge()
