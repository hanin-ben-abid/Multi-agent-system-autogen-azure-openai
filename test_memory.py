from memory.context_management import sliding_window, limiter_par_tokens, estimer_tokens

messages_test = [{"role": "user", "content": f"Message numéro {i}"} for i in range(1, 21)]

print("Avant sliding_window :", len(messages_test), "messages")
resultat = sliding_window(messages_test, max_messages=10)
print("Après sliding_window :", len(resultat), "messages")
print("Premier message conservé :", resultat[0]["content"])
print("Dernier message conservé :", resultat[-1]["content"])

print("\nEstimation tokens 'Bonjour le monde' :", estimer_tokens("Bonjour le monde"))
