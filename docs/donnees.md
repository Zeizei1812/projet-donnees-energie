# Sources de données

Toutes les données sont téléchargées par `data_collector/bin/extract.sh` dans `data/raw/`.

## 1. éCO2mix national — données consolidées

- **Fichier** : `data/raw/eco2mix_historique.csv`
- **Jeu de données** : `eco2mix-national-cons-def` sur ODRÉ (Open Data Réseaux Énergies)
- **Page** : https://odre.opendatasoft.com/explore/dataset/eco2mix-national-cons-def/
- **Période** : depuis le 1er janvier 2015 (variable `DEBUT` dans `extract.sh`)
- **Contenu** : consommation, production par filière (nucléaire, gaz, éolien,
  solaire, hydraulique…), échanges, émissions de CO₂, au pas de temps infra-horaire
- **Mise à jour** : retéléchargé à chaque lancement, car RTE y ajoute ou y corrige régulièrement
  des mois

## 2. éCO2mix national — temps réel

- **Fichier** : `data/raw/eco2mix_temps_reel.csv`
- **Jeu de données** : `eco2mix-national-tr` sur ODRÉ
- **Page** : https://odre.opendatasoft.com/explore/dataset/eco2mix-national-tr/
- **Contenu** : mêmes indicateurs que ci-dessus, pour les mois récents, pas
  encore consolidés (valeurs susceptibles d'être corrigées)
- **Mise à jour** : retéléchargé à chaque lancement

## 3. Intensité carbone de l'électricité par pays

- **Fichier** : `data/raw/co2_pays.csv`
- **Source** : Our World in Data —
  https://ourworldindata.org/grapher/carbon-intensity-electricity
- **Contenu** : gCO₂ émis par kWh d'électricité produit, par pays et par année
- **Mise à jour** : retéléchargé s'il a plus de 30 jours

## 4. Sources de production d'électricité par pays

- **Fichier** : `data/raw/sources_pays.csv`
- **Source** : Our World in Data —
  https://ourworldindata.org/grapher/share-elec-by-source
- **Contenu** : part de chaque source (nucléaire, gaz, éolien…) dans l'électricité
  produite, par pays et par année
- **Mise à jour** : retéléchargé s'il a plus de 30 jours

## Dictionnaire des variables

Ce dictionnaire décrit les fichiers nettoyés de `data/processed/`, créés par
`data_processor/bin/preprocess.sh`, puis les statistiques de `data/stats/`, créées par
`data_statistics/bin/statistiques.sh`. L'application lit les fichiers de `data/stats/`.

Les puissances sont en **mégawatts (MW)** : elles indiquent ce qui est consommé ou
produit à un instant donné, et non une quantité d'énergie cumulée (en MWh).

### `eco2mix_propre.csv` : la France, au fil de la journée

Une ligne correspond à un instant de mesure : toutes les 30 minutes dans
l'historique, toutes les 15 minutes dans les données en temps réel.

| Variable | Signification | Unité |
|---|---|---|
| `date` | Jour de la mesure | AAAA-MM-JJ |
| `heure` | Heure de la mesure, en heure française | HH:MM |
| `consommation` | Électricité consommée en France (hors Corse) | MW |
| `nucleaire` | Production des centrales nucléaires | MW |
| `eolien` | Production des éoliennes, sur terre et en mer | MW |
| `solaire` | Production des panneaux solaires (nulle la nuit) | MW |
| `hydraulique` | Production des barrages et des cours d'eau | MW |
| `gaz` | Production des centrales à gaz | MW |
| `charbon` | Production des centrales à charbon | MW |
| `fioul` | Production des centrales au fioul | MW |
| `bioenergies` | Production à partir de biomasse, de biogaz et de déchets | MW |
| `taux_co2` | Estimation du CO₂ émis pour produire un kWh d'électricité en France | g CO₂/kWh |

### `eco2mix_par_jour.csv` : la France, résumée par jour

Une ligne correspond à un jour. Chaque valeur est la moyenne des mesures du jour,
ce qui permet de suivre l'évolution sur plusieurs années.

| Variable | Signification | Unité |
|---|---|---|
| `date` | Jour concerné | AAAA-MM-JJ |
| `consommation_moyenne` | Consommation moyenne du jour | MW |
| `nucleaire_moyen` | Production nucléaire moyenne du jour | MW |
| `renouvelable_moyen` | Moyenne du jour de la somme éolien + solaire + hydraulique + bioénergies | MW |
| `taux_co2_moyen` | Moyenne du jour de `taux_co2` | g CO₂/kWh |

La part du renouvelable (en %) n'est pas dans ce fichier. Elle se calcule à partir de
`eco2mix_propre.csv` : production renouvelable divisée par la production totale, c'est-à-dire
la somme de toutes les colonnes de `nucleaire` à `bioenergies`.

Le dernier jour du fichier est souvent incomplet, car il s'arrête à l'heure du
téléchargement. Sa moyenne n'est donc pas comparable à celle d'un jour entier.

### `co2_pays_propre.csv` : comparaison entre pays

Une ligne correspond à un pays et une année, depuis 2015. Toutes les années ne
sont pas disponibles pour tous les pays.

| Variable | Signification | Unité |
|---|---|---|
| `pays` | Nom du pays ou du territoire, en anglais | texte |
| `code` | Code ISO à 3 lettres (`FRA` pour la France) | texte |
| `annee` | Année de la mesure | AAAA |
| `taux_co2` | Gaz à effet de serre émis en moyenne pour produire un kWh d'électricité, sur tout le cycle de vie | g équivalent CO₂/kWh |

Les regroupements comme « World » ou « Europe » sont retirés pour ne comparer que
des pays, avec deux codes particuliers :

- `OWID_KOS` : le Kosovo, un pays qui n'a pas de code ISO officiel ;
- `OWID_EU27` : la moyenne de l'Union européenne. Ce n'est pas un pays, elle sert de
  repère dans les graphiques et ne doit pas entrer dans un classement.

### `sources_pays_propre.csv` : d'où vient l'électricité de chaque pays

Une ligne correspond à un pays et une année, depuis 2015. Les valeurs sont des
pourcentages de l'électricité produite : leur somme fait 100 % pour chaque ligne.

| Variable | Signification | Unité |
|---|---|---|
| `pays` | Nom du pays ou du territoire, en anglais | texte |
| `code` | Code ISO à 3 lettres, le même que dans `co2_pays_propre.csv` | texte |
| `annee` | Année de la mesure | AAAA |
| `nucleaire` | Part du nucléaire | % |
| `hydraulique` | Part des barrages et des cours d'eau | % |
| `eolien` | Part des éoliennes | % |
| `solaire` | Part des panneaux solaires | % |
| `bioenergies` | Part de la biomasse, du biogaz et des déchets | % |
| `autres_renouvelables` | Part des autres sources renouvelables (géothermie, marées…) | % |
| `gaz` | Part du gaz | % |
| `fioul` | Part du fioul | % |
| `charbon` | Part du charbon | % |

Une case vide signifie que la source ne donne pas de valeur. Cela concerne quelques
pays seulement, aucun dans l'Union européenne ni au Royaume-Uni.

### Fichiers de `data/stats/` : les 8 statistiques de l'application

Le nom du fichier indique la zone : `france` pour la France seule (données RTE), `pays`
pour la comparaison entre pays (Our World in Data). Les taux de CO₂ sont en g/kWh. Les
statistiques sur la France s'arrêtent au dernier jour complet.

| Fichier | Une ligne correspond à | Colonnes |
|---|---|---|
| `1_france_chiffres_cles.csv` | le dernier jour complet | `date`, `consommation` (MW), `part_renouvelable` (%), `taux_co2` |
| `2_france_evolution_co2.csv` | un jour | `date`, `taux_co2` |
| `3_france_production_par_source.csv` | un jour | `date`, puis la production moyenne de chaque source (MW) |
| `4_france_co2_par_heure_et_jour.csv` | une année, un jour de la semaine et une heure | `annee`, `jour` (1 = lundi), `nom_jour`, `heure` (0 à 23), `taux_co2` |
| `5_france_co2_par_mois.csv` | un mois | `annee`, `mois` (1 à 12), `nom_mois`, `taux_co2` |
| `6_pays_classement.csv` | une année et un pays, du plus propre au plus polluant | `annee`, `code`, `pays`, `taux_co2`, `moyenne_ue`, `affiche_par_defaut` (oui pour les 7 pays du départ) |
| `7_pays_evolution_co2.csv` | une année choisie, une année et un pays | `annee_choisie`, `annee`, `role` (France, Meilleur, Moins bon ou Moyenne), `pays`, `taux_co2` |
| `8_pays_sources.csv` | une année et un pays | `annee`, `role`, `pays`, puis la part de chaque source (%) |

Pour le fichier 7, on garde les lignes où `annee_choisie` est l'année du filtre. Elles
donnent les 4 courbes complètes, avec le meilleur et le moins bon pays de cette année-là.

## Points d'attention

- **Ne pas comparer les deux `taux_co2` entre eux.** Pour la France en 2024, on
  obtient environ 19 g/kWh avec RTE et 40 g/kWh avec Our World in Data. Le second
  compte tout le cycle de vie (construction des centrales, transport du
  combustible…) et tous les gaz à effet de serre. Le taux RTE sert donc à suivre la
  France dans le temps, et celui d'Our World in Data à comparer les pays.
- **Moyennes sur une longue période : partir des moyennes par jour.** Les données en
  temps réel ont deux fois plus de mesures par jour que l'historique. Une moyenne directe
  donnerait donc trop de poids aux derniers mois.
- **Valeurs négatives** : `solaire` et `charbon` sont parfois légèrement négatifs. Une
  centrale à l'arrêt consomme un peu d'électricité. Ces valeurs sont gardées telles quelles.
- Les CSV d'ODRÉ utilisent le **point-virgule** (`;`) comme séparateur.
- Historique et temps réel peuvent se **chevaucher** : si une même date et une même
  heure apparaissent deux fois, `preprocess.sh` garde la donnée consolidée.
- Citer les sources dans le rendu final (RTE / ODRÉ, Our World in Data).
