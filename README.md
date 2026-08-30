![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Azure OpenAI](https://img.shields.io/badge/Azure-OpenAI-0078D4?logo=microsoftazure&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-Educational-lightgrey)

# Système Multi-Agents — AutoGen + Azure OpenAI

Prototype (PoC) d'un système multi-agents collaboratifs, développé dans le cadre d'un stage/PFE chez **Smartovate Ltd**. Le système orchestre plusieurs agents spécialisés (Planificateur, Codeur, Réviseur) via le framework **AutoGen**, connectés aux modèles **Azure OpenAI (GPT-5 / GPT-5-mini)**.

## Fonctionnalités

- 🤖 4+ agents spécialisés collaborant en autonomie
- 🔀 3 patterns d'orchestration : GroupChat dynamique, pipeline séquentiel, nested chat
- 🛠️ Function tools (calculatrice, fichiers, recherche web)
- 🧠 Mémoire conversationnelle (sliding window) + mémoire long terme (ChromaDB / RAG)
- 🔒 Exécution de code sécurisée (Docker + filtrage préventif)
- 📊 Suivi des coûts et traçabilité des exécutions
- 🖥️ Interface web Streamlit avec streaming en temps réel

## Prérequis

- Docker Desktop
- Un compte Azure avec une ressource Azure OpenAI (modèle déployé)

## Installation & lancement

### Avec Docker (recommandé)

```bash
git clone <url-du-depot>
cd multi-agents-autogen
cp .env.example .env   # renseigner vos clés Azure
docker compose up --build
```

L'interface est accessible sur [http://localhost:8501](http://localhost:8501).

### En local (sans Docker)

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Configuration

Créer un fichier `.env` à la racine avec :
AZURE_OPENAI_API_KEY=votre_clé
AZURE_OPENAI_ENDPOINT=https://votre-ressource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-5
AZURE_OPENAI_API_VERSION=2024-12-01-preview

Les modèles utilisés sont définis dans `config/OAI_CONFIG_LIST`.

## Structure du projet

multi-agents-autogen/
├── agents/ # Définition des agents
├── config/ # Configuration multi-modèles
├── tools/ # Function tools (calculatrice, fichiers, web)
├── memory/ # Mémoire court terme & long terme (RAG)
├── security/ # Filtrage de sécurité du code
├── tests/ # Tests unitaires (pytest)
├── logs/ # Journaux d'exécution
├── app.py # Interface Streamlit
├── orchestrator.py # Logique d'orchestration multi-agents
├── Dockerfile
└── docker-compose.yml

## Tests

```bash
pytest tests/ -v
```

## Documentation

Voir `documentation_technique.md` pour l'architecture détaillée, le guide des agents, les patterns d'orchestration et le guide de dépannage.

## Auteur

Projet réalisé dans le cadre d'un stage de fin d'études — Smartovate Ltd, 2026.

## Limitations connues

- Prototype (PoC) non conçu pour un usage multi-utilisateurs simultané
- L'exécution nécessite Docker Desktop actif sur la machine hôte
- Les coûts Azure OpenAI dépendent du volume de tokens réellement consommé
