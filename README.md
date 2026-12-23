# Watt propre
 
**Comprendre, en un coup d'œil, l'électricité que l'on consomme : d'où elle vient, ce qu'elle émet et quand l'utiliser pour polluer moins**
 
Projet d'ingénierie du code · M2 MOSEF · Université Paris 1 Panthéon-Sorbonne · Décembre 2026
 
| Équipe | Rôle |
|---|---|
| AMADOU HAINIKOYE Zeinabou | Données, statistiques, automatisation, documentation |
| ROUMANE Lyna | Application, visualisations, conteneurisation |
 
Le rapport complet (enjeux, problématique, solution, résultats) est disponible dans
[docs/rapport.pdf](docs/rapport.pdf).
 
---
 
## 1. Problématique
 
Tout le monde consomme de l'électricité, mais peu de gens savent comment elle est produite ni
combien de CO₂ elle émet. Pourtant, cette empreinte change beaucoup selon l'heure, la saison,
l'année et le pays. Les données existent et sont publiques (RTE, Ember), mais elles sont
volumineuses, techniques et dispersées : impossible de s'en servir sans compétences en données.
 
> **Comment aider particuliers et entreprises à comprendre et à réduire l'empreinte carbone de
> leur consommation d'électricité, à partir de données publiques fiables, mises à jour chaque
> jour et lisibles sans compétence technique ?**
 
Cette question se décline en trois besoins. **Comprendre** d'où vient son électricité et
combien de CO₂ elle émet. **Agir** en choisissant les moments où consommer pour polluer moins.
**Se situer** en comparant la France aux autres pays européens.
 
Pour les entreprises, c'est un enjeu business : elles doivent déclarer les émissions liées à
leur consommation d'électricité (CSRD, bilan carbone) et peuvent les réduire en décalant leurs
usages flexibles ou en choisissant où implanter leurs activités.
 
## 2. La solution
 
*Watt propre* est une application web ludique qui récupère chaque jour les données publiques
de RTE et d'Ember, les fiabilise, calcule huit indicateurs et les présente de façon visuelle,
avec un ton simple et des conseils concrets.
 
| Besoin de l'utilisateur | Réponse de l'application |
|---|---|
| Savoir où on en est aujourd'hui | CO₂ émis par kWh le dernier jour, avec un verdict simple (« plutôt propre »…), part renouvelable, consommation |
| Savoir quand consommer | Heures et jours où l'électricité est la plus propre, en semaine et le week-end |
| Adopter les bons réflexes | Trois conseils calculés à partir des données (meilleur moment, heures à éviter, meilleure saison) |
| Comprendre l'évolution | CO₂ de l'électricité française depuis 2015, année par année et jour par jour |
| Comprendre les causes | Production par source : nucléaire, renouvelables, fossiles |
| Se situer en Europe | Carte interactive, classement des pays, comparaison avec le meilleur et le moins bon pays de l'Union |
| Expliquer les écarts | Sources de production de chaque pays |
 
L'application comporte trois pages. La page **Pour vous** présente la situation du jour, le
meilleur créneau pour consommer et trois réflexes simples. La page **La France** retrace
l'évolution du CO₂ depuis 2015, la production par source et les saisons. La page **Le monde**
propose une carte de l'Europe, le classement des pays et la comparaison avec le meilleur et le
moins bon élève de l'Union.
 
Chaque graphique est accompagné d'une courte note de lecture, calculée à partir des données.
 
> **Version bêta :** l'application est pour l'instant en accès restreint, protégé par un mot de
> passe. Le mot de passe est communiqué sur demande auprès de l'équipe. Une prochaine version
> permettra à chacun de créer son propre compte.
 
## 3. Démarrage rapide (Docker)
 
**Prérequis :** [Docker Desktop](https://www.docker.com/products/docker-desktop/) ouvert et une
connexion internet.
 
**1. Récupérer le projet**
 
```bash
git clone https://github.com/Zeizei1812/projet-donnees-energie.git
cd projet-donnees-energie
```
 
**2. Ajouter le mot de passe de la version bêta**
 
Pendant la phase bêta, l'accès à l'application est protégé par un mot de passe, **communiqué sur
demande par l'équipe** (par exemple par e-mail). Pour des raisons de sécurité, il n'est pas
publié dans ce dépôt : chaque personne autorisée l'enregistre elle-même sur son ordinateur,
dans un petit fichier `.streamlit/secrets.toml`, avant le premier lancement.
 
Remplacer `le-mot-de-passe` par le mot de passe reçu, puis exécuter, depuis le dossier du
projet :
 
Sous macOS et Linux :
 
```bash
echo 'mot_de_passe = "le-mot-de-passe"' > .streamlit/secrets.toml
```
 
Sous Windows (PowerShell) :
 
```powershell
Set-Content .streamlit/secrets.toml 'mot_de_passe = "le-mot-de-passe"'
```
 
Le fichier créé contient une seule ligne, par exemple `mot_de_passe = "le-mot-de-passe"`. Sans
ce fichier, l'application démarre mais affiche « Mot de passe non configuré ».
 
**3. Lancer l'application**
 
| Système | Commande |
|---|---|
| macOS, Linux | `bash bin/lancer.sh` |
| Windows (PowerShell) | `docker compose up --build` |
| Windows (Git Bash) | `bash bin/lancer.sh` |
 
Le script `lancer.sh` vérifie que Docker est disponible, construit l'image puis démarre le
conteneur ; `docker compose up --build` fait la même chose sans la vérification. Au démarrage,
le conteneur télécharge et prépare les données (quelques minutes), puis lance l'application.
Lorsque le terminal affiche `You can now view your Streamlit app`, ouvrir
**http://localhost:8501** et saisir le mot de passe.
 
La première construction de l'image peut prendre plusieurs minutes. Pour arrêter
l'application : `Ctrl + C`, puis `docker compose down`. Si le mot de passe est modifié,
relancer avec `docker compose up --build` pour reconstruire l'image.
 
## 4. Installation sans Docker
 
**Prérequis :** `bash`, `curl` et [uv](https://docs.astral.sh/uv/). Créer d'abord le fichier
`.streamlit/secrets.toml` comme indiqué à la section 3.
 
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
 
**Principes de fiabilité.** Un téléchargement ne remplace l'ancien fichier que s'il est
complet, et il est relancé jusqu'à trois fois si le site source est lent. Les doublons entre
données validées et données temps réel sont supprimés, en conservant la donnée validée. Les
moyennes longues sont calculées à partir de moyennes journalières, pour que chaque jour ait le
même poids. Enfin, aucune valeur n'est écrite en dur : le meilleur et le moins bon pays, les
chiffres et les phrases de l'application sont recalculés à partir des données, et une nouvelle
année publiée apparaît automatiquement.
 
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
> les pages « Pour vous » et « La France » utilisent RTE, la page « Le monde » utilise Ember,
> et l'application le rappelle.
 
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
├── .streamlit/
│   ├── config.toml            # couleurs de l'application
│   └── secrets.toml           # mot de passe (à créer, non versionné)
├── docs/
│   ├── rapport.pdf            # rapport de projet
│   ├── rapport_latex/         # source LaTeX du rapport (rapport.tex, figures.py)
│   ├── conception.md          # persona, user stories, règles de calcul, risques
│   ├── donnees.md             # sources et dictionnaire des variables
│   └── travail.md             # règles de collaboration (GitFlow)
├── Dockerfile                 # image de l'application
├── docker-compose.yml         # lancement du conteneur
├── .gitattributes             # fins de ligne des scripts bash (compatibilité Windows)
├── pyproject.toml, uv.lock    # dépendances Python et versions exactes
├── data/                      # données générées (non versionnées)
└── logs/                      # journaux d'exécution (non versionnés)
```
 
## 9. Choix techniques
 
La chaîne de données est écrite en **bash, curl et awk**, conformément au cours.
L'application est développée en **Python avec Streamlit et plotly** ; elle lit les indicateurs
déjà calculés. Son **identité visuelle** se veut accessible : titres courts, code couleur
constant (vert pour les moments propres, orange pour ceux à éviter) et une note de lecture sous
chaque graphique.
 
Le gestionnaire **uv** fixe la version exacte de chaque bibliothèque dans `uv.lock`, ce qui
garantit une installation identique sur chaque poste et dans Docker. **Docker et docker
compose** permettent un déploiement reproductible en une commande, sous macOS, Linux et
Windows.
 
Enfin, le **mot de passe** de la version bêta est conservé hors du dépôt
(`.streamlit/secrets.toml`, listé dans `.gitignore`), pour protéger l'accès sans jamais publier
le secret. La prochaine version remplacera ce mot de passe commun par des comptes personnels.
 
## 10. Méthode de travail
 
L'équipe suit le GitFlow : une branche `feature/...` par fonctionnalité, intégrée dans
`develop` par une pull request relue par l'autre membre, puis `develop` fusionnée dans `main`
pour la version livrée. Les règles sont détaillées dans [docs/travail.md](docs/travail.md).
 