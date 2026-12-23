# Watt propre
 
**Savoir d'où vient l'électricité que l'on consomme, ce qu'elle émet, et quand l'utiliser pour polluer moins.**
 
Projet d'ingénierie du code · M2 MOSEF · Université Paris 1 Panthéon-Sorbonne · Décembre 2026
 
| Équipe | Rôle |
|---|---|
| AMADOU HAINIKOYE Zeinabou | Données, statistiques, automatisation, documentation |
| ROUMANE Lyna | Application, visualisations, conteneurisation |
 
Le rapport complet est disponible dans [docs/rapport.pdf](docs/rapport.pdf).
 
---
 
### Je veux…
 
| … | Aller à |
|---|---|
| comprendre le projet en deux minutes | [1. Le projet en bref](#1-le-projet-en-bref) |
| lancer l'application sur mon ordinateur | [3. Lancer l'application](#3-lancer-lapplication-en-3-étapes) |
| résoudre un problème au lancement | [4. En cas de problème](#4-en-cas-de-problème) |
| comprendre comment le code fonctionne | [5. Comment ça marche ?](#5-comment-ça-marche-) |
| connaître les sources des données | [6. D'où viennent les données ?](#6-doù-viennent-les-données-) |
| comprendre un mot technique | [Petit glossaire](#petit-glossaire) |
 
---
 
## 1. Le projet en bref
 
**Le constat.** Tout le monde consomme de l'électricité, mais peu de gens savent comment elle
est produite ni combien de CO₂ elle émet. Pourtant, cette quantité change beaucoup selon
l'heure, la saison, l'année et le pays. Les données existent et sont publiques (RTE pour la
France, Ember pour l'Europe), mais elles sont énormes, techniques et dispersées.
 
**La question à laquelle nous répondons.**
 
> **Comment aider particuliers et entreprises à comprendre et à réduire l'empreinte carbone de
> leur consommation d'électricité, à partir de données publiques fiables, mises à jour chaque
> jour et lisibles sans compétence technique ?**
 
**Notre réponse.** *Watt propre* est une application web qui récupère chaque jour les données
publiques, les nettoie, calcule huit indicateurs et les présente de façon simple et visuelle,
avec des conseils concrets.
 
**Pour qui ?** Pour un particulier curieux, qui veut savoir quand lancer ses machines ou
pourquoi la France pollue moins que ses voisins. Et pour une entreprise, qui doit déclarer les
émissions liées à son électricité et peut les réduire en décalant ses usages ou en choisissant
où implanter ses activités.
 
## 2. Ce que montre l'application
 
L'application comporte trois pages, accessibles par les boutons en haut de l'écran.
 
| Page | Question à laquelle elle répond | Ce qu'on y trouve |
|---|---|---|
| **Pour vous** | Quand consommer ? | Le CO₂ du jour avec un verdict simple, le meilleur créneau heure par heure (en semaine ou le week-end), trois réflexes à adopter |
| **La France** | Notre électricité est-elle plus propre qu'avant ? | Le CO₂ année par année et jour par jour depuis 2015, la production par source (nucléaire, renouvelables, fossiles), les saisons |
| **Le monde** | Comment se situe la France en Europe ? | Une carte de l'Europe, le classement des pays, la comparaison avec le meilleur et le moins bon pays de l'Union, et leurs sources de production |
 
Chaque graphique est accompagné d'une phrase « À lire » qui explique en une ligne ce qu'il
montre. Tous les chiffres et toutes ces phrases sont recalculés automatiquement à partir des
données.
 
> **Version bêta.** L'application est pour l'instant en accès restreint : un mot de passe,
> communiqué sur demande par l'équipe, est demandé à l'ouverture. Une prochaine version
> permettra à chacun de créer son propre compte.
 
## 3. Lancer l'application en 3 étapes
 
**Ce qu'il faut avant de commencer :** [Docker Desktop](https://www.docker.com/products/docker-desktop/)
installé et **ouvert**, Git, et une connexion internet. Rien d'autre : Python, les bibliothèques
et les données sont gérés automatiquement.
 
**Étape 1. Télécharger le projet.** Dans un terminal, taper :
 
```bash
git clone https://github.com/Zeizei1812/projet-donnees-energie.git
cd projet-donnees-energie
```
 
**Étape 2. Lancer l'application.**
 
| Votre ordinateur | Commande à taper |
|---|---|
| macOS ou Linux (Terminal) | `bash bin/lancer.sh` |
| Windows (Git Bash) | `bash bin/lancer.sh` |
| Windows (PowerShell) | `docker compose up --build` |
 
Le terminal affiche alors beaucoup de lignes : c'est normal. Docker prépare l'application, puis
télécharge et calcule les données. **La première fois, cela peut prendre plusieurs minutes.**
C'est prêt quand ce message apparaît :
 
```
You can now view your Streamlit app in your browser.
```
 
**Étape 3. Ouvrir l'application.** Dans votre navigateur, aller sur
**[http://localhost:8501](http://localhost:8501)**, puis saisir le mot de passe reçu de
l'équipe.
 
**Pour arrêter l'application**, revenir dans le terminal et appuyer sur `Ctrl + C`. Pour la
relancer plus tard, refaire seulement l'étape 2 : c'est beaucoup plus rapide la deuxième fois.
 
## 4. En cas de problème
 
| Ce qui s'affiche | Ce que ça veut dire | Que faire |
|---|---|---|
| `ERREUR : Docker n'est pas installé` | Docker n'est pas sur l'ordinateur | Installer [Docker Desktop](https://www.docker.com/products/docker-desktop/) |
| `ERREUR : Docker Desktop n'est pas lancé` | Docker est installé mais fermé | Ouvrir Docker Desktop, attendre qu'il soit prêt, relancer l'étape 2 |
| `port is already allocated` | Une autre application utilise déjà le port 8501 | Fermer l'autre application, ou taper `docker compose down` puis relancer |
| La page ne s'affiche pas | L'application n'a pas fini de démarrer | Attendre le message `You can now view your Streamlit app` |
| « Raté ! Ce n'est pas le bon mot de passe » | Mot de passe incorrect | Vérifier le mot de passe reçu, en respectant les majuscules |
 
## 5. Comment ça marche ?
 
Le projet suit une **chaîne de traitement** en quatre étapes. Chaque étape a son propre dossier
et prend le résultat de la précédente :
 
```
Sources publiques  →  Extraction  →  Nettoyage  →  Statistiques  →  Application
(RTE, Ember)          (bash)         (bash)        (bash)           (Python)
```
 
| Étape | Dossier | Ce qu'elle fait | Ce qu'elle produit |
|---|---|---|---|
| 1. Extraction | `data_collector/` | Télécharge les quatre fichiers de données depuis internet | `data/raw/` |
| 2. Nettoyage | `data_processor/` | Garde les colonnes utiles, fusionne, enlève les doublons, calcule les moyennes par jour | `data/processed/` |
| 3. Statistiques | `data_statistics/` | Calcule les huit indicateurs, un fichier par indicateur | `data/stats/` |
| 4. Application | `webapp/` | Affiche les indicateurs et les graphiques | http://localhost:8501 |
 
Le script `bin/pipeline.sh` enchaîne les étapes 1 à 3. Si l'une d'elles échoue, il s'arrête et
l'écrit dans `logs/pipeline.log`. Avec Docker, il est lancé automatiquement à chaque démarrage.
 
**Comment nous garantissons des chiffres fiables.** Un fichier téléchargé ne remplace l'ancien
que s'il est complet, et le téléchargement est retenté jusqu'à trois fois si le site est lent.
Quand une même journée existe à la fois en données validées et en données temps réel, nous
gardons la donnée validée. Les moyennes sur une année sont calculées à partir de moyennes par
jour, pour que chaque jour compte autant. Enfin, aucune valeur n'est écrite à la main dans le
code : le meilleur et le moins bon pays, les chiffres et les phrases de l'application sont
recalculés, et une nouvelle année apparaît toute seule dès qu'elle est publiée.
 
## 6. D'où viennent les données ?
 
Les quatre sources sont publiques et gratuites (open data).
 
| Fichier | Ce qu'il contient | Qui le produit | Mise à jour |
|---|---|---|---|
| `eco2mix_historique.csv` | Consommation, production par source et CO₂ en France, données validées depuis 2015 | RTE, via ODRÉ | à chaque lancement |
| `eco2mix_temps_reel.csv` | Les mêmes informations pour les mois récents, pas encore validées | RTE, via ODRÉ | à chaque lancement |
| `co2_pays.csv` | CO₂ de l'électricité par pays et par année | Ember, via Our World in Data | tous les 30 jours |
| `sources_pays.csv` | Part de chaque source dans la production, par pays et par année | Ember, via Our World in Data | tous les 30 jours |
 
Le détail de chaque colonne est expliqué dans [docs/donnees.md](docs/donnees.md).
 
> **Attention, deux façons de compter.** RTE compte le CO₂ émis par les centrales françaises
> au moment où elles produisent. Ember compte aussi la construction des centrales et leur
> combustible (tout le « cycle de vie »). Les chiffres d'Ember sont donc plus élevés, et on ne
> peut pas les comparer à ceux de RTE. C'est pourquoi les pages « Pour vous » et « La France »
> utilisent RTE, et la page « Le monde » utilise Ember. L'application le rappelle.
 
## 7. Mise à jour automatique
 
Avec Docker, il n'y a rien à faire : les données sont actualisées à chaque démarrage.
 
Sans Docker, on peut demander à l'ordinateur de lancer la chaîne de traitement tous les jours à
11 h, grâce à l'outil `cron`. Il suffit de taper `crontab -e` et d'ajouter cette ligne, en
remplaçant le chemin par celui du projet :
 
```
0 11 * * * "/chemin/vers/projet-donnees-energie/bin/pipeline.sh"
```
 
Sur macOS, si le projet est dans `Bureau` ou `Documents`, il faut aussi autoriser cron dans
Réglages Système, puis Confidentialité et sécurité, puis Accès complet au disque, en ajoutant
`/usr/sbin/cron`.
 
## 8. Lancer sans Docker
 
Il faut avoir `bash`, `curl` et [uv](https://docs.astral.sh/uv/). Ensuite, deux commandes :
 
```bash
./bin/pipeline.sh                    # télécharge les données et calcule les indicateurs
uv run streamlit run webapp/app.py   # lance l'application sur http://localhost:8501
```
 
La première fois, `uv` installe automatiquement les bibliothèques Python nécessaires.
 
## 9. Organisation des fichiers
 
```
.
├── bin/
│   ├── pipeline.sh            # enchaîne extraction, nettoyage et statistiques
│   └── lancer.sh              # lance l'application avec Docker
├── data_collector/bin/        # étape 1 : extraction   (extract.sh)
├── data_processor/bin/        # étape 2 : nettoyage    (preprocess.sh)
├── data_statistics/
│   ├── bin/                   # étape 3 : statistiques (statistiques.sh)
│   └── conf/pays.csv          #           pays comparés et noms en français
├── webapp/                    # étape 4 : application  (app.py, style.css)
├── .streamlit/config.toml     # couleurs de l'application
├── docs/
│   ├── rapport.pdf            # rapport de projet
│   ├── rapport_latex/         # source LaTeX du rapport
│   ├── conception.md          # personas, besoins, règles de calcul, risques
│   ├── donnees.md             # sources et dictionnaire des variables
│   └── travail.md             # règles de travail en équipe (GitFlow)
├── Dockerfile                 # recette de l'image Docker
├── docker-compose.yml         # lancement du conteneur en une commande
├── .gitattributes             # garde les scripts bash intacts sous Windows
├── pyproject.toml, uv.lock    # bibliothèques Python et versions exactes
├── data/                      # données générées (non envoyées sur GitHub)
└── logs/                      # journaux d'exécution (non envoyés sur GitHub)
```
 
## 10. Choix techniques
 
La chaîne de données est écrite en **bash**, avec **curl** pour télécharger et **awk** pour
calculer, comme vu en cours. L'application est écrite en **Python** avec **Streamlit**, qui
permet de créer une page web sans écrire de HTML, et **plotly**, pour des graphiques
interactifs. Son identité visuelle se veut accessible : titres courts, vert pour les moments
propres, orange pour ceux à éviter, et une phrase d'explication sous chaque graphique.
 
**uv** enregistre la version exacte de chaque bibliothèque dans `uv.lock` : l'application
s'installe donc à l'identique sur tous les ordinateurs. **Docker** emballe le tout dans un
conteneur, ce qui permet de la lancer en une commande sous macOS, Linux et Windows.
 
Le **mot de passe** de la version bêta n'apparaît jamais en clair : le code n'en contient que
l'empreinte (un *hash* SHA-256), à partir de laquelle on ne peut pas le retrouver.
 
## 11. Travail en équipe
 
Nous avons suivi la méthode **GitFlow**. Chaque nouvelle fonctionnalité est développée sur sa
propre branche `feature/...`. Quand elle est prête, une *pull request* est ouverte vers la
branche `develop` et relue par l'autre membre de l'équipe avant d'être intégrée. La branche
`main` ne reçoit que les versions finies. Les règles sont détaillées dans
[docs/travail.md](docs/travail.md).
 
---
 
## Petit glossaire
 
| Mot | Définition simple |
|---|---|
| **Intensité carbone** | Quantité de CO₂ émise pour produire 1 kWh d'électricité, en grammes (g CO₂/kWh) |
| **kWh** | Unité d'énergie : c'est environ ce que consomme un lave-linge pour un cycle |
| **Open data** | Données publiées librement et gratuitement, que tout le monde peut réutiliser |
| **Pipeline** | Chaîne de traitement : une suite d'étapes où chacune utilise le résultat de la précédente |
| **Docker** | Outil qui emballe une application et tout ce dont elle a besoin, pour qu'elle marche pareil sur tous les ordinateurs |
| **Image / conteneur** | L'image est la « recette » préparée par Docker ; le conteneur est l'application qui tourne à partir de cette recette |
| **Git, GitHub** | Git garde l'historique de toutes les modifications du code ; GitHub héberge ce code en ligne |
| **Pull request** | Demande d'intégrer son travail dans la branche commune, relue par l'autre membre avant d'être acceptée |
| **Hash** | Empreinte calculée à partir d'un texte : on peut la recalculer, mais pas retrouver le texte à partir d'elle |
 