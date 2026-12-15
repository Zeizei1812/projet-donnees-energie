# data_processor : nettoyage

Deuxième étape du projet : transformer les données brutes en fichiers simples à
utiliser dans l'application.

`bin/preprocess.sh` lit `data/raw/` et écrit quatre fichiers dans `data/processed/` :

- `eco2mix_propre.csv` : historique et temps réel réunis, sans colonnes inutiles,
  sans doublons et sans lignes vides ;
- `eco2mix_par_jour.csv` : les moyennes de chaque jour ;
- `co2_pays_propre.csv` : les émissions par pays et la moyenne de l'Union européenne ;
- `sources_pays_propre.csv` : la part de chaque source d'électricité par pays.

Chaque variable est expliquée dans [docs/donnees.md](../docs/donnees.md).

Pour lancer seulement cette étape, depuis la racine du projet :

```bash
./data_processor/bin/preprocess.sh
```
