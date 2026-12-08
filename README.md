📦 Fichiers et Commandes GitHub — planif_voyage

1. Contenu du fichier README.md (à coller dans README.md)

# PlanifVoyage — Multi-Agent Travel Planner (CrewAI)

Planificateur de séjour multi-agents construit avec **CrewAI**, **`uv`**, et **Groq** (`groq/openai/gpt-oss-120b`), capable de combiner des données externes (**REST Countries** et **Open-Meteo**) pour générer un carnet de voyage structuré (`voyage.md`) incluant météo, itinéraire jour par jour et répartition budgétaire.

## Architecture & Agents

Le workflow s'exécute en séquence (`Process.sequential`) avec une cadence contrôlée (`max_rpm`) pour limiter la consommation de tokens :

1. **Expert destination et météo (`destination_expert`)** : interroge les outils personnalisés (`CountryInfoTool` et `WeatherForecastTool`) pour récupérer les informations pays et les prévisions météo de la destination.
2. **Planificateur d'itinéraire (`itinerary_planner`)** : construit un programme jour par jour (Matin / Après-midi / Soir) adapté à la météo et à la durée du séjour.
3. **Gestionnaire de budget et rédacteur (`budget_manager`)** : répartit l'enveloppe budgétaire en euros et produit le fichier final `voyage.md`.

## Structure du projet

```text
planif_voyage/
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
├── voyage.md
└── src/
    └── planif_voyage/
        ├── __init__.py
        ├── main.py
        ├── crew.py
        ├── config/
        │   ├── agents.yaml
        │   └── tasks.yaml
        └── tools/
            └── travel_tools.py


Prérequis & Installation

Python (>= 3.10)

uv installé

Une clé API Groq (GROQ_API_KEY)

# 1. Installer les dépendances
uv sync

# 2. Configurer les variables d'environnement
copy .env.example .env
# Ajoutez votre clé GROQ_API_KEY dans .env


Exécution

Modifiez si besoin les paramètres (destination, pays, duree, budget) dans src/planif_voyage/main.py, puis lancez :

uv run crewai run


Le carnet généré est écrit dans voyage.md à la racine du projet.

Bonnes pratiques & Quotas

Garder des descriptions de tâches concises et un max_tokens adapté (ex. 4096) afin d'éviter la troncature en fin de fichier et de maîtriser la limite TPM de Groq.

Ne jamais commiter .env ou le dossier .venv/.


---

## 2. Contenu du fichier `.gitignore` (à coller dans `.gitignore`)

```gitignore
.venv/
__pycache__/
*.py[cod]
.env
.uv/


3. Contenu du fichier .env.example (à coller dans .env.example)

GROQ_API_KEY=votre_cle_api_groq_ici


4. Commandes PowerShell pour pousser sur GitHub (copier-coller dans le terminal)

