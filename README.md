# Projet données énergie

Projet d'ingénierie du code (M2, Sorbonne).
Auteurs : 
- AMADOU HAINIKOYE Zeinabou 
- ROUMANE Lyna

Ce projet répond à une question : **l'électricité française est-elle de plus en plus
propre, à quels moments l'est-elle le plus, et comment se situe-t-elle face aux autres
pays ?** Les données publiques sont récupérées et nettoyées chaque jour, puis affichées
dans un tableau de bord interactif (en cours de création).

## Démarrage rapide

```bash
git clone https://github.com/Zeizei1812/projet-donnees-energie.git
cd projet-donnees-energie
./bin/pipeline.sh
```

Prérequis : `bash` et `curl` (présents par défaut sur macOS et Linux).

`pipeline.sh` lance trois étapes, et s'arrête si l'une d'elles échoue :

1. `extract.sh` télécharge quatre fichiers CSV dans `data/raw/`. Les deux
   fichiers RTE sont retéléchargés à chaque fois, les deux fichiers pays seulement s'ils
   ont plus de 30 jours.
2. `preprocess.sh` les nettoie et écrit le résultat dans `data/processed/`.
3. `statistiques.sh` calcule les 8 statistiques de l'application, dans `data/stats/`.

Chaque exécution est notée dans `logs/pipeline.log`.

## Bibliothèques Python

Les bibliothèques (pandas, plotly, streamlit) sont gérées avec
[uv](https://docs.astral.sh/uv/). Pour les installer :

```bash
uv sync
```

Nous avons choisi uv plutôt que `pip` et `requirements.txt` car `uv.lock` enregistre la
version exacte de chaque bibliothèque, dépendances comprises. L'application s'installe
donc de la même façon sur nos deux ordinateurs et dans Docker.

## Automatisation quotidienne

Ouvrir la liste des tâches avec `crontab -e` et y ajouter cette ligne, en adaptant
le chemin, pour un lancement tous les jours à 11h00 :

```
0 11 * * * "/chemin/vers/projet-donnees-energie/bin/pipeline.sh"
```

Sur macOS, si le projet est dans `Bureau` ou `Documents`, il faut aussi autoriser cron :
Réglages Système > Confidentialité et sécurité > Accès complet au disque, puis ajouter
`/usr/sbin/cron`. Sinon, cron affiche « Operation not permitted ».

## Données

| Fichier | Contenu | Source | Mise à jour |
|---|---|---|---|
| `data/raw/eco2mix_historique.csv` | Consommation et production d'électricité en France, données consolidées depuis 2015 | RTE éCO2mix via ODRÉ | ~ mensuelle |
| `data/raw/eco2mix_temps_reel.csv` | Mêmes indicateurs, derniers mois, non consolidés | RTE éCO2mix via ODRÉ | quotidienne |
| `data/raw/co2_pays.csv` | Intensité carbone de l'électricité par pays (gCO₂/kWh) | Our World in Data | 1 à 2 fois par an |
| `data/raw/sources_pays.csv` | Part de chaque source dans l'électricité produite, par pays (%) | Our World in Data | 1 à 2 fois par an |

Détails dans [docs/donnees.md](docs/donnees.md).

> `data/` et `logs/` ne sont pas versionnés : chacun régénère les données avec
> `./bin/pipeline.sh`.

## Organisation du dépôt

```
.
├── bin/
│   └── pipeline.sh       # lance les trois étapes ci-dessous (à programmer avec cron)
├── data_collector/
│   └── bin/extract.sh    # 1. téléchargement des données
├── data_processor/
│   └── bin/preprocess.sh # 2. nettoyage des données
├── data_statistics/
│   ├── bin/statistiques.sh # 3. calcul des statistiques
│   └── conf/pays.csv       # pays comparés, avec leur nom en français
├── docs/
│   ├── conception.md # persona, besoins, risques
│   ├── donnees.md    # sources et dictionnaire des variables
│   └── travail.md    # règles de travail à deux (branches, commits)
├── pyproject.toml    # bibliothèques Python de l'application
├── uv.lock           # versions exactes de toutes les bibliothèques
├── data/raw/         # données brutes (ignoré par git)
├── data/processed/   # données nettoyées (ignoré par git)
├── data/stats/       # statistiques lues par l'application (ignoré par git)
└── logs/             # journaux d'exécution (ignoré par git)
```

## Prochaines étapes

- [x] Explorer les fichiers et lister les colonnes utiles
- [x] Choisir la question et les statistiques (voir [docs/conception.md](docs/conception.md))
- [x] Choisir les outils : Python (pandas, plotly) et Streamlit
- [ ] Créer le tableau de bord dans `webapp/`
- [ ] Déployer avec Docker (`Dockerfile`, `install.sh`, `bin/launch.sh`)
