# Guide de déploiement — Système Multi-Agents

Ce guide décrit la procédure complète pour déployer le système sur une nouvelle machine, du clonage du dépôt jusqu'au lancement de l'application.

---

## Étape 1 — Prérequis système

| Outil          | Version minimale             | Vérification       |
| -------------- | ---------------------------- | ------------------ |
| Python         | 3.10+                        | `python --version` |
| Docker Desktop | Récente, avec WSL2 (Windows) | `docker --version` |
| Git            | Toute version récente        | `git --version`    |

**Windows uniquement** : activer WSL2 avant d'installer Docker Desktop :

```powershell
wsl --install
```

(redémarrage requis)

---

## Étape 2 — Cloner le dépôt

```bash
git clone <url-du-depot>
cd multi-agents-autogen
```

---

## Étape 3 — Provisionner Azure OpenAI

1. Créer une ressource Azure OpenAI sur [portal.azure.com](https://portal.azure.com)
2. Déployer un modèle (ex : `gpt-5` ou équivalent disponible selon le quota du compte)
3. Récupérer la clé API et l'endpoint depuis la page **Clés et points de terminaison**

---

## Étape 4 — Configurer les secrets

Créer `.env` à la racine :

```
AZURE_OPENAI_API_KEY=<clé>
AZURE_OPENAI_ENDPOINT=<endpoint>
AZURE_OPENAI_DEPLOYMENT_NAME=<nom-du-déploiement>
AZURE_OPENAI_API_VERSION=2024-12-01-preview
```

Créer `config/OAI_CONFIG_LIST` :

```json
[
  {
    "model": "<nom-du-déploiement>",
    "api_key": "<clé>",
    "base_url": "<endpoint>",
    "api_type": "azure",
    "api_version": "2024-12-01-preview",
    "tags": ["primary", "reasoning"]
  }
]
```

⚠️ Ces deux fichiers sont exclus du versioning (`.gitignore`) — à recréer manuellement sur chaque nouvelle machine.

---

## Étape 5 — Build et lancement (Docker)

```bash
docker compose build
docker compose up
```

Vérifier l'accès : [http://localhost:8501](http://localhost:8501)

**En cas de conflit de port** (8501 déjà utilisé) :

```bash
# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8501
kill -9 <PID>
```

---

## Étape 6 — Vérification post-déploiement

- [ ] L'interface Streamlit se charge sans erreur
- [ ] Une requête de test simple (ex : "Écris une fonction qui additionne deux nombres") aboutit avec succès
- [ ] Le fichier `logs/executions.jsonl` s'incrémente après chaque requête
- [ ] Le bouton d'export du résultat fonctionne

---

## Limitations connues (à communiquer aux utilisateurs)

- Système conçu pour un usage **séquentiel mono-utilisateur** — des requêtes simultanées peuvent provoquer des interférences entre conversations (voir rapport, section tests de charge).
- Chaque requête engendre des appels facturés à Azure OpenAI.
- Le système est un **prototype (PoC)** — non prévu pour une mise en production à grande échelle sans travaux complémentaires (authentification, scalabilité, base de données persistante).

---

## Arrêt de l'application

```bash
docker compose down
```
