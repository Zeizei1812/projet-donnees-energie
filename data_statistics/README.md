# data_statistics : statistiques

Troisième étape du projet : calculer les 8 statistiques affichées dans l'application.

`bin/statistiques.sh` lit `data/processed/` et écrit un fichier par statistique dans
`data/stats/`. L'application les lit et fait les graphiques : elle n'a rien à calculer.

Les pays comparés sont dans `conf/pays.csv`. Pour en afficher d'autres au départ dans le
classement, il suffit d'y modifier la colonne `affiche_par_defaut`.

Les colonnes de chaque fichier sont expliquées dans [docs/donnees.md](../docs/donnees.md),
et les règles de calcul dans [docs/conception.md](../docs/conception.md).

Pour lancer seulement cette étape, depuis la racine du projet et après le nettoyage :

```bash
./data_statistics/bin/statistiques.sh
```
