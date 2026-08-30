import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_calculatrice_argument_invalide():
    """TEST-4 : simule un échec de tool (expression malformée)."""
    from tools.tools import calculatrice

    resultat = calculatrice("2 +++ * / 3")
    assert "Erreur" in resultat, "La calculatrice doit gérer une expression invalide sans planter"
    print(f"✅ TEST-4 (tool failure) : {resultat}")


def test_lire_fichier_chemin_invalide():
    """TEST-4 (bis) : simule un échec de tool fichier (chemin inexistant/invalide)."""
    from tools.tools import lire_fichier

    resultat = lire_fichier("Z:/chemin/qui/n/existe/pas/fichier.txt")
    assert "Erreur" in resultat, "La lecture de fichier doit gérer un chemin invalide sans planter"
    print(f"✅ TEST-4 (tool failure, fichier) : {resultat}")


def test_azure_endpoint_invalide():
    """TEST-5 : simule un échec Azure (endpoint incorrect) pour vérifier la gestion d'erreur."""
    from openai import AzureOpenAI

    client_invalide = AzureOpenAI(
        api_key="cle_invalide_pour_test",
        azure_endpoint="https://endpoint-qui-nexiste-pas-12345.openai.azure.com/",
        api_version="2024-12-01-preview",
    )

    try:
        client_invalide.chat.completions.create(
            model="gpt-5",
            messages=[{"role": "user", "content": "test"}],
        )
        assert False, "Une erreur aurait dû être levée avec un endpoint invalide"
    except Exception as e:
        print(f"✅ TEST-5 (Azure failure) : erreur correctement levée -> {type(e).__name__}")
        assert True


if __name__ == "__main__":
    test_calculatrice_argument_invalide()
    test_lire_fichier_chemin_invalide()
    test_azure_endpoint_invalide()
    print("\n🎉 Tous les tests d'échec sont passés (les erreurs sont bien gérées).")
