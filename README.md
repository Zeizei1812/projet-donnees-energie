# Projet données énergie

Projet d'ingénierie du code (M2, Sorbonne) — Zeinabou Hainikoye & Lyna Roumane.

Le sujet précis (quelles statistiques produire) reste à définir. Les sources de
données sont déjà choisies et se récupèrent avec un seul script.

## Démarrage rapide

```bash
git clone https://github.com/Zeizei1812/projet-donnees-energie.git
cd projet-donnees-energie
./extract.sh
```

Prérequis : `bash` et `curl` (présents par défaut sur macOS et Linux).

Le script crée `data/raw/` et y dépose trois fichiers CSV. Il ne retélécharge
pas un fichier « stable » de moins de 30 jours, sauf le temps réel, mis à jour
à chaque lancement. Chaque exécution est notée dans `logs/extract.log`.

## Données

| Fichier | Contenu | Source | Mise à jour |
|---|---|---|---|
| `data/raw/eco2mix_historique.csv` | Consommation et production d'électricité en France, données consolidées depuis 2022 | RTE éCO2mix via ODRÉ | ~ mensuelle |
| `data/raw/eco2mix_temps_reel.csv` | Mêmes indicateurs, derniers mois, non consolidés | RTE éCO2mix via ODRÉ | quotidienne |
| `data/raw/co2_pays.csv` | Intensité carbone de l'électricité par pays (gCO₂/kWh) | Our World in Data | 1 à 2 fois par an |

Détails dans [docs/donnees.md](docs/donnees.md).

> `data/` et `logs/` ne sont pas versionnés : chacun régénère les données avec
> `./extract.sh`.

## Organisation du dépôt

```
.
├── extract.sh        # téléchargement des données
├── docs/
│   ├── donnees.md    # description des sources
│   └── travail.md    # règles de travail à deux (branches, commits)
├── data/raw/         # créé par extract.sh (ignoré par git)
└── logs/             # créé par extract.sh (ignoré par git)
```

## Prochaines étapes

- [ ] Explorer les fichiers et lister les colonnes utiles
- [ ] Choisir les questions / statistiques du projet
- [ ] Choisir les outils d'analyse (Python, notebooks, tableau de bord…)
