from tools.tools import calculatrice, lire_fichier, ecrire_fichier, recherche_fichier
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_calculatrice_addition():
    assert calculatrice("2 + 2") == "4"


def test_calculatrice_multiplication():
    assert calculatrice("5 * 3") == "15"


def test_calculatrice_expression_complexe():
    assert calculatrice("(10 + 5) / 3") == "5.0"


def test_calculatrice_caracteres_interdits():
    resultat = calculatrice("__import__('os').system('dir')")
    assert "Erreur" in resultat


def test_calculatrice_expression_invalide():
    resultat = calculatrice("2 + )")
    assert "Erreur" in resultat


def test_ecrire_et_lire_fichier(tmp_path):
    chemin = str(tmp_path / "test.txt")
    resultat_ecriture = ecrire_fichier(chemin, "Contenu de test")
    assert "succès" in resultat_ecriture

    contenu = lire_fichier(chemin)
    assert contenu == "Contenu de test"


def test_lire_fichier_inexistant():
    resultat = lire_fichier("fichier_qui_nexiste_pas.txt")
    assert "Erreur" in resultat


def test_recherche_fichier_trouve(tmp_path):
    fichier = tmp_path / "cible.txt"
    fichier.write_text("contenu")
    resultat = recherche_fichier("cible.txt", str(tmp_path))
    assert "cible.txt" in resultat


def test_recherche_fichier_absent(tmp_path):
    resultat = recherche_fichier("nexiste_pas.txt", str(tmp_path))
    assert "introuvable" in resultat
