# Sources de données

Toutes les données sont téléchargées par `extract.sh` dans `data/raw/`.

## 1. éCO2mix national — données consolidées

- **Fichier** : `data/raw/eco2mix_historique.csv`
- **Jeu de données** : `eco2mix-national-cons-def` sur ODRÉ (Open Data Réseaux Énergies)
- **Page** : https://odre.opendatasoft.com/explore/dataset/eco2mix-national-cons-def/
- **Période** : depuis le 1er janvier 2022 (variable `DEBUT` dans `extract.sh`)
- **Contenu** : consommation, production par filière (nucléaire, gaz, éolien,
  solaire, hydraulique…), échanges, émissions de CO₂, au pas de temps infra-horaire
- **Fraîcheur** : retéléchargé s'il a plus de 30 jours

## 2. éCO2mix national — temps réel

- **Fichier** : `data/raw/eco2mix_temps_reel.csv`
- **Jeu de données** : `eco2mix-national-tr` sur ODRÉ
- **Page** : https://odre.opendatasoft.com/explore/dataset/eco2mix-national-tr/
- **Contenu** : mêmes indicateurs que ci-dessus, pour les mois récents, pas
  encore consolidés (valeurs susceptibles d'être corrigées)
- **Fraîcheur** : retéléchargé à chaque lancement

## 3. Intensité carbone de l'électricité par pays

- **Fichier** : `data/raw/co2_pays.csv`
- **Source** : Our World in Data —
  https://ourworldindata.org/grapher/carbon-intensity-electricity
- **Contenu** : gCO₂ émis par kWh d'électricité produit, par pays et par année
- **Fraîcheur** : retéléchargé s'il a plus de 30 jours

## Points d'attention

- Les CSV d'ODRÉ utilisent le **point-virgule** (`;`) comme séparateur.
- Historique et temps réel peuvent se **chevaucher** : en cas de doublon,
  privilégier la donnée consolidée.
- Citer les sources dans le rendu final (RTE / ODRÉ, Our World in Data).
