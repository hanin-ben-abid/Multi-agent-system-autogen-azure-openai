import chromadb
from chromadb.utils import embedding_functions
import os
from dotenv import load_dotenv

load_dotenv()

# --- Client ChromaDB (stockage local persistant) ---
client_chroma = chromadb.PersistentClient(path="memory/chroma_store")

# --- Fonction d'embedding via Azure OpenAI (text-embedding) ---
# Note : nécessite un modèle d'embedding déployé (ex: text-embedding-3-small)
# Si non déployé, on utilise l'embedding par défaut de Chroma (local, gratuit).
try:
    embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        api_base=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_type="azure",
        api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
        model_name="text-embedding-3-small",
    )
except Exception:
    embedding_fn = embedding_functions.DefaultEmbeddingFunction()

collection = client_chroma.get_or_create_collection(
    name="memoire_projet",
    embedding_function=embedding_fn,
)


def memoriser(texte: str, id_unique: str, metadata: dict = None):
    """Stocke un texte dans la mémoire à long terme."""
    collection.add(
        documents=[texte],
        ids=[id_unique],
        metadatas=[metadata or {}],
    )


def rechercher_memoire(requete: str, n_resultats: int = 3) -> str:
    """Recherche les souvenirs les plus pertinents par rapport à une requête."""
    resultats = collection.query(query_texts=[requete], n_results=n_resultats)

    documents = resultats.get("documents", [[]])[0]
    if not documents:
        return "Aucun souvenir pertinent trouvé."

    return "\n\n".join(f"- {doc}" for doc in documents)
