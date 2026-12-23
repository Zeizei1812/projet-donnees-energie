# Travailler à deux sur le dépôt

## Branches

Nous suivons le GitFlow vu en cours :

- `main` : la version finale, celle qui est évaluée. On n'y pousse jamais directement.
- `develop` : la version en cours, où l'on rassemble le travail terminé.
- `feature/sujet` : une branche par tâche, créée depuis `develop`
  (ex. `feature/dashboard`).

Une branche `feature` est fusionnée dans `develop` par une *pull request*, testée et
relue par l'autre. Quand `develop` est stable, on la fusionne dans `main`.

## Routine

```bash
git switch develop && git pull       # se mettre à jour
git switch -c feature/sujet          # nouvelle branche
# ... travail ...
git add -A && git commit -m "feat: ..."
git push -u origin feature/sujet     # puis ouvrir la PR vers develop sur GitHub
```

## Messages de commit

Préfixes courts : `feat:` (ajout), `fix:` (correction), `docs:`, `data:`
(changement de sources ou de `extract.sh`), `chore:` (rangement).

## Données

On ne commite jamais `data/` ni `logs/` : ils se régénèrent avec `./bin/pipeline.sh`.
Pour ajouter une source, on modifie `data_collector/bin/extract.sh` **et** `docs/donnees.md`.
