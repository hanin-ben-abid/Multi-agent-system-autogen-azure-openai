import os
from ddgs import DDGS


def calculatrice(expression: str) -> str:
    """Évalue une expression mathématique simple (ex: '2 + 2 * 3') et retourne le résultat."""
    try:
        # Autorise uniquement les caractères mathématiques sûrs
        caracteres_autorises = set("0123456789+-*/(). ")
        if not set(expression) <= caracteres_autorises:
            return "Erreur : expression contient des caractères non autorisés."
        resultat = eval(expression, {"__builtins__": {}}, {})
        return str(resultat)
    except Exception as e:
        return f"Erreur de calcul : {e}"


def recherche_fichier(nom_fichier: str, dossier: str = "logs") -> str:
    """Recherche un fichier par son nom dans un dossier donné et retourne son chemin s'il existe."""
    for racine, _, fichiers in os.walk(dossier):
        if nom_fichier in fichiers:
            return os.path.join(racine, nom_fichier)
    return f"Fichier '{nom_fichier}' introuvable dans '{dossier}'."


def lire_fichier(chemin: str) -> str:
    """Lit et retourne le contenu d'un fichier texte."""
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Erreur de lecture : {e}"


def ecrire_fichier(chemin: str, contenu: str) -> str:
    """Écrit du contenu dans un fichier texte (crée ou écrase le fichier)."""
    try:
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(contenu)
        return f"Fichier '{chemin}' écrit avec succès."
    except Exception as e:
        return f"Erreur d'écriture : {e}"


def recherche_web(requete: str, nombre_resultats: int = 3) -> str:
    """Effectue une recherche web via DuckDuckGo et retourne un résumé formaté des résultats."""
    try:
        resultats = list(DDGS().text(requete, max_results=nombre_resultats))

        if not resultats:
            return "Aucun résultat trouvé."

        texte_formate = []
        for i, r in enumerate(resultats, 1):
            titre = r.get("title", "Sans titre")
            url = r.get("href", "")
            extrait = r.get("body", "")
            texte_formate.append(f"{i}. {titre}\n   {extrait}\n   Source : {url}")

        return "\n\n".join(texte_formate)

    except Exception as e:
        return f"Erreur lors de la recherche web : {e}"
