import uuid
import json
import time
import os

FICHIER_LOG = "logs/executions.jsonl"


def nouveau_execution_id() -> str:
    """Génère un identifiant unique pour une exécution du workflow."""
    return str(uuid.uuid4())[:8]


def enregistrer_execution(
    execution_id: str,
    requete: str,
    statut: str,
    nb_tours: int,
    duree_secondes: float,
    erreur: str = None,
):
    """Ajoute une ligne JSON décrivant une exécution dans le fichier de logs."""
    os.makedirs("logs", exist_ok=True)

    entree = {
        "execution_id": execution_id,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "requete": requete[:200],
        "statut": statut,
        "nb_tours": nb_tours,
        "duree_secondes": round(duree_secondes, 2),
        "erreur": erreur,
    }

    with open(FICHIER_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entree, ensure_ascii=False) + "\n")


def lire_historique(limite: int = 20) -> list:
    """Relit les dernières exécutions enregistrées."""
    if not os.path.exists(FICHIER_LOG):
        return []

    with open(FICHIER_LOG, "r", encoding="utf-8") as f:
        lignes = f.readlines()

    entrees = [json.loads(l) for l in lignes[-limite:]]
    return list(reversed(entrees))
