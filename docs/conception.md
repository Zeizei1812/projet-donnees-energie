# Conception

## Le problème

Les données sur l'électricité française sont publiques, mais elles se présentent sous
forme de gros fichiers difficiles à lire. Il faut du temps et des connaissances
techniques pour répondre à une question simple, comme « notre électricité émet-elle
moins de CO₂ qu'avant ? ».

Notre application répond à cette question : **l'électricité française est-elle de plus en
plus propre, à quels moments l'est-elle le plus, et comment se situe-t-elle face aux
autres pays ?**

## Persona

**Claire, 45 ans, responsable développement durable dans une entreprise.**

- **Son objectif** : expliquer à sa direction d'où vient l'électricité et ce qu'elle émet.
- **Ses difficultés** : elle ne programme pas et manque de temps pour traiter des fichiers.
- **Son besoin** : des graphiques clairs, à jour, qu'elle peut filtrer elle-même.

## Pitch

- **POUR** les responsables développement durable
- **QUI VEULENT** comprendre l'électricité française et ses émissions de CO₂
- **NOTRE PRODUIT** Radar électrique (nom provisoire)
- **EST UN** tableau de bord interactif
- **QUI** transforme chaque jour les données publiques en graphiques faciles à lire.

## User stories

| N° | En tant que Claire, je souhaite… | Afin de… | Priorité |
|---|---|---|---|
| 1 | voir les chiffres du dernier jour complet | connaître la situation actuelle | Indispensable |
| 2 | suivre le taux de CO₂ depuis 2015 | savoir si la situation s'améliore | Indispensable |
| 3 | voir la production par source d'énergie | comprendre d'où vient l'électricité | Indispensable |
| 4 | connaître les heures, les jours et les mois les plus propres | conseiller quand consommer | Indispensable |
| 5 | choisir une période | étudier une saison ou un événement précis | Indispensable |
| 6 | comparer la France à d'autres pays | situer ses résultats et les expliquer | Indispensable |
| 7 | avoir des données mises à jour chaque jour | ne pas présenter des chiffres dépassés | Indispensable |
| 8 | me connecter avec un mot de passe | réserver l'accès aux personnes autorisées | Bonus |

La première version utilisable (MVP) regroupe les user stories indispensables.

## Contenu de l'application

Les calculs sont faits en bash par `data_statistics/bin/statistiques.sh`, qui écrit un
fichier par statistique dans `data/stats/`. L'application les lit et les affiche.

Sous chaque graphique, une note de lecture explique en une phrase comment le lire.

### Page 1 : la France en détail

Période : de 2015 à aujourd'hui. L'utilisateur choisit la période pour les
statistiques 2, 3 et 5, et l'année pour la statistique 4.

| N° | Statistique | Graphique | Fichier utilisé |
|---|---|---|---|
| 1 | Consommation, part du renouvelable et taux de CO₂ du dernier jour complet | 3 grands chiffres | `1_france_chiffres_cles.csv` |
| 2 | Évolution du taux de CO₂ | Courbe animée | `2_france_evolution_co2.csv` ou `5_france_co2_par_mois.csv` |
| 3 | Production par source | Aires empilées | `3_france_production_par_source.csv` |
| 4 | Taux de CO₂ selon l'heure et le jour de la semaine | Heatmap | `4_france_co2_par_heure_et_jour.csv` |
| 5 | Taux de CO₂ selon le mois et l'année | Heatmap | `5_france_co2_par_mois.csv` |

### Page 2 : la France face aux autres pays

Période : de 2015 à la dernière année complète. L'utilisateur choisit l'année, et les
pays pour la statistique 6.

| N° | Statistique | Graphique | Fichier utilisé |
|---|---|---|---|
| 6 | Classement de 7 pays et moyenne de l'Union européenne | Barres horizontales | `6_pays_classement.csv` |
| 7 | Évolution du taux de CO₂ : France, meilleur et moins bon pays de l'Union européenne, moyenne de l'Union | 4 courbes | `7_pays_evolution_co2.csv` |
| 8 | Sources de production de ces 3 pays | 3 barres empilées | `8_pays_sources.csv` |

Les 7 pays affichés au départ sont la Suède, la France, l'Espagne, le Royaume-Uni,
l'Italie, l'Allemagne et la Pologne.

### Règles de calcul

- **Le meilleur et le moins bon** sont les pays de l'Union européenne qui ont le taux de
  CO₂ le plus bas et le plus haut pour l'année choisie. Le script les calcule : ils ne
  sont pas écrits dans le code.
- **Une année n'est proposée** que si les 27 pays de l'Union et le Royaume-Uni ont une
  valeur. Les nouvelles années s'ajoutent ainsi toutes seules.
- **Les moyennes par mois ou par année** partent des moyennes par jour, pour que chaque
  jour compte autant (voir [donnees.md](donnees.md)).
- **L'année en cours est incomplète** : l'application doit le préciser.
- **Les taux de CO₂ des deux pages ne se comparent pas** entre eux, car ils ne sont pas
  calculés de la même façon. Une note doit le rappeler.

### Pourquoi commencer en 2015 ?

L'année 2022 a été inhabituelle, avec un taux de 52 g/kWh contre 34 en 2021 et 30 en
2023. Commencer en 2022 aurait donc exagéré la baisse. Depuis 2015, on voit aussi les
hausses, comme celle de 2017 (66 g/kWh).

## Composants

```
Sources en ligne → data_collector → data/raw → data_processor → data/processed → data_statistics → data/stats → webapp
```

| Composant | Rôle | État |
|---|---|---|
| `data_collector` | Télécharger les données | Fait |
| `data_processor` | Nettoyer les données et calculer les moyennes par jour | Fait |
| `data_statistics` | Calculer les 8 statistiques | Fait |
| `bin/pipeline.sh` et cron | Lancer ces étapes chaque jour | Fait |
| `webapp` | Afficher le tableau de bord (Streamlit) | À faire |
| Docker | Installer et lancer l'application sur une autre machine | À faire |

## Risques

| Risque | Conséquence | Réponse |
|---|---|---|
| Un site source ne répond pas | Pas de nouvelles données | Le pipeline s'arrête et garde les anciens fichiers |
| Un site source est très lent | La mise à jour dure trop longtemps | Le script abandonne après 60 secondes de lenteur et réessaie 3 fois |
| Un téléchargement est coupé | Fichier incomplet | Le fichier n'est remplacé qu'une fois le téléchargement terminé |
| Les données récentes sont corrigées par RTE | Des chiffres affichés changent | Les données consolidées sont prioritaires |
| Une source change le nom de ses colonnes | Le nettoyage ne fonctionne plus | Relire `logs/pipeline.log` et adapter `preprocess.sh` |
| L'ordinateur est éteint à 11h | Pas de mise à jour ce jour-là | Lancer `./bin/pipeline.sh` à la main |

## Répartition du travail

| Partie | Responsable |
|---|---|
| Données : extraction, nettoyage, statistiques, automatisation | Zeinabou |
| Application : `webapp/` et mot de passe | Lyna |
| Relecture, tests et document final | Les deux |

## Quand une tâche est-elle terminée ?

Le code fonctionne, il est commenté, la documentation est à jour et l'autre membre du
binôme l'a relu dans une *pull request*.
