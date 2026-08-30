from memory.long_term_memory import collection

resultats = collection.get()
print(f"Nombre de souvenirs stockés : {len(resultats['ids'])}")
for doc in resultats["documents"][-3:]:
    print("-", doc[:100])
