from tools.tools import calculatrice, recherche_fichier, lire_fichier, ecrire_fichier
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_calculatrice_addition():
    assert calculatrice("2 + 2") == "4"


def test_calculatrice_multiplication():
    assert calculatrice("5 * 3") == "15"


def test_calculatrice_pourcentage():
    assert calculatrice("0.15 * 200") == "30.0"


def test_calculatrice_expression_dangereuse():
    resultat = calculatrice("__import__('os').system('dir')")
    assert "Erreur" in resultat


def test_calculatrice_division_par_zero():
    resultat = calculatrice("1 / 0")
    assert "Erreur" in resultat


def test_ecrire_puis_lire_fichier(tmp_path):
    chemin = str(tmp_path / "test_output.txt")
    resultat_ecriture = ecrire_fichier(chemin, "Contenu de test")
    assert "succès" in resultat_ecriture

    contenu = lire_fichier(chemin)
    assert contenu == "Contenu de test"


def test_lire_fichier_inexistant():
    resultat = lire_fichier("fichier_qui_nexiste_pas.txt")
    assert "Erreur" in resultat


def test_recherche_fichier_absent():
    resultat = recherche_fichier("fichier_absent_xyz.txt", dossier="logs")
    assert "introuvable" in resultat
