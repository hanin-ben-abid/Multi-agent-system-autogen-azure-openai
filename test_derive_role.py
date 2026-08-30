import os
from openai import AzureOpenAI
from dotenv import load_dotenv
from agent.agents_config import verifier_derive, rappel_role

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

# --- Test 1 : message correct (Codeur qui code) ---
message_correct = "```python\ndef addition(a, b):\n    return a + b\n```"
resultat1 = verifier_derive("codeur", message_correct, client)
print("Test 1 (Codeur qui code) :", resultat1)

# --- Test 2 : message avec dérive (Codeur qui planifie) ---
message_derive = "Voici le plan : 1. Analyser le besoin 2. Définir les étapes 3. Implémenter"
resultat2 = verifier_derive("codeur", message_derive, client)
print("Test 2 (Codeur qui planifie) :", resultat2)

# --- Test 3 : rappel périodique ---
print("\nRappel au tour 3 :", rappel_role("codeur", 3))
print("Rappel au tour 2 :", rappel_role("codeur", 2))
