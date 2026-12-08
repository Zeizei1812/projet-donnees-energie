#!/bin/bash
set -e
cd "$(dirname "$0")"     # se placer à la racine du projet

BASE="https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets"
DEBUT="2022-01-01"
MAX_JOURS=30             # âge maximum avant de retélécharger un fichier stable

mkdir -p data/raw logs

# Vrai si le fichier existe, n'est pas vide et a moins de MAX_JOURS jours
est_a_jour() {
    [[ -s "$1" ]] && [[ -z $(find "$1" -mtime +$MAX_JOURS) ]]
}

# 1. Historique : nouveaux mois consolidés environ une fois par mois
FICHIER="data/raw/eco2mix_historique.csv"
if est_a_jour "$FICHIER"; then
    echo "[à jour] $FICHIER"
else
    echo "Téléchargement de l'historique (données vérifiées)..."
    curl --fail --compressed --get -o "$FICHIER" \
      "$BASE/eco2mix-national-cons-def/exports/csv" \
      --data-urlencode "where=date_heure >= '$DEBUT'"
fi

# 2. Temps réel : change tous les jours, donc toujours téléchargé
echo "Téléchargement des derniers mois (temps réel)..."
curl --fail --compressed -o data/raw/eco2mix_temps_reel.csv \
  "$BASE/eco2mix-national-tr/exports/csv"

# 3. Données pays : mises à jour une à deux fois par an
FICHIER="data/raw/co2_pays.csv"
if est_a_jour "$FICHIER"; then
    echo "[à jour] $FICHIER"
else
    echo "Téléchargement des données pays..."
    curl --fail -L -o "$FICHIER" \
    "https://ourworldindata.org/grapher/carbon-intensity-electricity.csv?v=1&csvType=full&useColumnShortNames=false"
fi

echo "$(date '+%F %T') : données mises à jour" >> logs/extract.log
echo "Terminé"