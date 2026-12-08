# Travailler à deux sur le dépôt

## Branches

- `main` : version qui fonctionne, on n'y pousse pas directement.
- Une branche par tâche : `prenom/sujet` (ex. `lyna/exploration-eco2mix`).
- On fusionne dans `main` par une *pull request*, relue par l'autre.

## Routine

```bash
git switch main && git pull          # se mettre à jour
git switch -c prenom/sujet           # nouvelle branche
# ... travail ...
git add -A && git commit -m "feat: ..."
git push -u origin prenom/sujet      # puis ouvrir la PR sur GitHub
```

## Messages de commit

Préfixes courts : `feat:` (ajout), `fix:` (correction), `docs:`, `data:`
(changement de sources ou de `extract.sh`), `chore:` (rangement).

## Données

On ne commite jamais `data/` ni `logs/` : ils se régénèrent avec `./extract.sh`.
Pour ajouter une source, on modifie `extract.sh` **et** `docs/donnees.md`.
