# Électricité propre

**Tableau de bord de pilotage de l'empreinte carbone de l'électricité, en France et en Europe**

Projet d'ingénierie du code · M2 MOSEF · Université Paris 1 Panthéon-Sorbonne · Décembre 2026

| Équipe | Rôle |
|---|---|
| AMADOU HAINIKOYE Zeinabou | Données, statistiques, automatisation, documentation |
| ROUMANE Lyna | Application, visualisations, conteneurisation |

Le rapport complet (enjeux, problématique, solution, résultats) est disponible dans
[docs/rapport.pdf](docs/rapport.pdf).

---

## 1. Problématique métier

Les entreprises doivent de plus en plus mesurer et réduire leurs émissions de gaz à effet de
serre, y compris celles liées à l'électricité qu'elles consomment. Or l'intensité carbone de
l'électricité varie fortement selon l'année, la saison, l'heure et le pays. Les données
existent et sont publiques, mais elles sont volumineuses, techniques et dispersées entre
plusieurs sources.

> **Comment permettre à une entreprise de suivre, de comprendre et de réduire l'empreinte
> carbone de sa consommation d'électricité, à partir de données publiques fiables, mises à jour
> chaque jour et lisibles sans compétence technique ?**

## 2. La solution

*Électricité propre* est une application web qui récupère chaque jour les données publiques de
RTE et d'Ember, les fiabilise, calcule huit indicateurs et les présente dans un tableau de bord
interactif.

| Besoin de l'entreprise | Réponse de l'application |
|---|---|
| Connaître la situation actuelle | Indicateurs clés du dernier jour : intensité carbone, part renouvelable, consommation |
| Mesurer la tendance | Évolution de l'intensité carbone depuis 2015, jour par jour |
| Comprendre les causes | Production d'électricité par source (nucléaire, renouvelables, fossiles) |
| Réduire son empreinte | Heures, jours et mois où l'électricité est la moins carbonée |
| Se situer en Europe | Classement des pays, comparaison avec le meilleur, le moins bon et la moyenne de l'Union |
| Expliquer les écarts | Sources de production de chaque pays |

L'application comporte deux pages, « La France » et « La France face à l'Europe ». Chaque
graphique est accompagné d'une note de lecture.

## 3. Démarrage rapide (Docker)

**Prérequis :** [Docker Desktop](https://www.docker.com/products/docker-desktop/) ouvert et une
connexion internet.

```bash
git clone https://github.com/Zeizei1812/projet-donnees-energie.git
cd projet-donnees-energie
bash bin/lancer.sh
```

Le script vérifie que Docker est disponible, construit l'image puis démarre le conteneur. Au
démarrage, le conteneur télécharge et prépare les données (environ une minute), puis lance
l'application. Lorsque le terminal affiche `You can now view your Streamlit app`, ouvrir
**http://localhost:8501**.

La première construction de l'image peut prendre plusieurs minutes. Pour arrêter
l'application : `Ctrl + C`, puis `docker compose down`.

<!-- À compléter quand le mot de passe sera ajouté : où le mettre et comment le donner à Docker. -->

## 4. Installation sans Docker

**Prérequis :** `bash`, `curl` et [uv](https://docs.astral.sh/uv/).

```bash
./bin/pipeline.sh                    # récupère les données et calcule les indicateurs
uv run streamlit run webapp/app.py   # lance l'application sur http://localhost:8501
```

`uv run` installe automatiquement les bibliothèques Python lors de la première exécution.

## 5. Architecture

La solution suit une chaîne de traitement en quatre étapes, avec un dossier par étape :

```
Sources publiques → Extraction → Nettoyage → Statistiques → Application
                    bash         bash        bash          Python (Streamlit, plotly)
```

| Étape | Dossier | Rôle | Sortie |
|---|---|---|---|
| Extraction | `data_collector/` | Télécharger les quatre sources | `data/raw/` |
| Nettoyage | `data_processor/` | Sélectionner les colonnes utiles, fusionner, dédoublonner, calculer les moyennes par jour | `data/processed/` |
| Statistiques | `data_statistics/` | Calculer les huit indicateurs, un fichier CSV par indicateur | `data/stats/` |
| Application | `webapp/` | Afficher les indicateurs et les graphiques | http://localhost:8501 |

`bin/pipeline.sh` enchaîne les trois premières étapes et s'interrompt si l'une d'elles échoue.
Chaque exécution est tracée dans `logs/pipeline.log`.

**Principes de fiabilité :**
- un téléchargement ne remplace l'ancien fichier que s'il est complet ;
- en cas de lenteur du site source, le téléchargement est relancé jusqu'à trois fois ;
- les doublons entre données validées et données temps réel sont supprimés, en conservant
  la donnée validée ;
- les moyennes longues sont calculées à partir de moyennes journalières, pour que chaque jour
  ait le même poids ;
- le meilleur et le moins bon pays sont recalculés chaque année : une nouvelle année publiée
  apparaît automatiquement.

## 6. Automatisation

Les données sont mises à jour chaque jour à 11h00 par une tâche `cron`. Pour l'installer,
ouvrir la liste des tâches avec `crontab -e` et ajouter, en adaptant le chemin :

```
0 11 * * * "/chemin/vers/projet-donnees-energie/bin/pipeline.sh"
```

Sur macOS, si le projet se trouve dans `Bureau` ou `Documents`, autoriser cron dans Réglages
Système > Confidentialité et sécurité > Accès complet au disque, en ajoutant `/usr/sbin/cron`.

Avec Docker, cette étape n'est pas nécessaire : les données sont actualisées à chaque démarrage
du conteneur.

## 7. Sources de données

Les quatre sources sont publiques et gratuites (open data).

| Fichier | Contenu | Producteur | Actualisation |
|---|---|---|---|
| `eco2mix_historique.csv` | Consommation, production par source et intensité carbone en France, données validées depuis 2015 | RTE, via ODRÉ | chaque exécution |
| `eco2mix_temps_reel.csv` | Mêmes indicateurs pour les mois récents, non encore validés | RTE, via ODRÉ | chaque exécution |
| `co2_pays.csv` | Intensité carbone de l'électricité par pays et par année | Ember, via Our World in Data | tous les 30 jours |
| `sources_pays.csv` | Part de chaque source dans la production, par pays et par année | Ember, via Our World in Data | tous les 30 jours |

Le dictionnaire des variables, pour les données nettoyées comme pour les indicateurs, est
disponible dans [docs/donnees.md](docs/donnees.md).

> **Point d'attention :** RTE mesure le CO₂ émis par les centrales françaises, alors qu'Ember
> mesure l'ensemble du cycle de vie. Les deux valeurs ne sont pas comparables entre elles :
> chaque page de l'application utilise une seule source.

## 8. Organisation du dépôt

```
.
├── bin/
│   ├── pipeline.sh            # chaîne de traitement complète (planifiée par cron)
│   └── lancer.sh              # lancement de l'application avec Docker
├── data_collector/bin/        # 1. extraction        (extract.sh)
├── data_processor/bin/        # 2. nettoyage         (preprocess.sh)
├── data_statistics/
│   ├── bin/                   # 3. statistiques      (statistiques.sh)
│   └── conf/pays.csv          #    pays comparés et noms en français
├── webapp/                    # 4. application       (app.py, style.css)
├── docs/
│   ├── rapport.pdf            # rapport de projet
│   ├── rapport_latex/         # source LaTeX du rapport (rapport.tex, figures.py)
│   ├── conception.md          # persona, user stories, règles de calcul, risques
│   ├── donnees.md             # sources et dictionnaire des variables
│   └── travail.md             # règles de collaboration (GitFlow)
├── Dockerfile                 # image de l'application
├── docker-compose.yml         # lancement du conteneur
├── pyproject.toml, uv.lock    # dépendances Python et versions exactes
├── data/                      # données générées (non versionnées)
└── logs/                      # journaux d'exécution (non versionnés)
```

## 9. Choix techniques

- **bash, curl et awk** pour la chaîne de données, conformément au cours.
- **Python, Streamlit et plotly** pour l'application, qui lit les indicateurs déjà calculés.
- **uv** pour les dépendances : `uv.lock` fixe la version exacte de chaque bibliothèque, ce qui
  garantit une installation identique sur chaque poste et dans Docker.
- **Docker** pour un déploiement reproductible en une commande.

## 10. Méthode de travail

L'équipe suit le GitFlow : une branche `feature/...` par fonctionnalité, intégrée dans
`develop` par une pull request relue par l'autre membre, puis `develop` fusionnée dans `main`
pour la version livrée. Les règles sont détaillées dans [docs/travail.md](docs/travail.md).
