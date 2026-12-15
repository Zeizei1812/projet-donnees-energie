# data_collector : extraction

Première étape du projet : récupérer les données sur internet.

`bin/extract.sh` télécharge quatre fichiers CSV dans `data/raw/`, sans les modifier :

- l'historique de l'électricité en France (RTE), s'il a plus de 30 jours ;
- les données en temps réel (RTE), à chaque lancement ;
- les émissions de CO₂ par pays (Our World in Data), si elles ont plus de 30 jours ;
- les sources de production d'électricité par pays (Our World in Data), au même rythme.

Si le site est trop lent, le script réessaie jusqu'à 3 fois. Si un téléchargement est
coupé, l'ancien fichier est conservé.

Pour lancer seulement cette étape, depuis la racine du projet :

```bash
./data_collector/bin/extract.sh
```
