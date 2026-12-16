#!/bin/bash
# Télécharge les quatre fichiers CSV bruts dans data/raw/.
set -e                         # arrêter le script à la première erreur
cd "$(dirname "$0")/../.."     # se placer à la racine du projet

BASE="https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets"
DEBUT="2015-01-01"       # si on change cette date, supprimer data/raw/eco2mix_historique.csv
MAX_JOURS=30             # âge maximum avant de retélécharger un fichier stable

mkdir -p data/raw logs

# Vrai si le fichier existe, n'est pas vide et a moins de MAX_JOURS jours
function est_a_jour {
    [[ -s "$1" ]] && [[ -z $(find "$1" -mtime +$MAX_JOURS) ]]
}

# Télécharge un fichier : $1 = fichier à créer, le reste = options de curl et adresse.
# On écrit d'abord dans un fichier .tmp, renommé seulement si tout s'est bien passé :
# un téléchargement coupé ne remplace donc jamais un fichier complet.
# Si le site reste très lent pendant 60 secondes (moins de 10 000 octets par seconde),
# curl abandonne et réessaie, 3 fois au maximum.
function telecharger {
    fichier_final="$1"
    shift                      # retirer $1 : "$@" ne contient plus que la suite
    curl --fail --retry 3 --speed-limit 10000 --speed-time 60 "$@" -o "$fichier_final.tmp"
    mv "$fichier_final.tmp" "$fichier_final"
}

# 1. Historique : nouveaux mois consolidés environ une fois par mois.
#    Une ligne sur deux n'a pas de consommation (mesure toutes les 30 minutes) :
#    on ne demande que les lignes remplies, le fichier est ainsi plus léger.
FICHIER="data/raw/eco2mix_historique.csv"
if est_a_jour "$FICHIER"; then
    echo "[à jour] $FICHIER"
else
    echo "Téléchargement de l'historique (données vérifiées)..."
    telecharger "$FICHIER" --compressed --get \
      "$BASE/eco2mix-national-cons-def/exports/csv" \
      --data-urlencode "where=date_heure >= '$DEBUT' and consommation is not null"
fi

# 2. Temps réel : change tous les jours, donc toujours téléchargé
echo "Téléchargement des derniers mois (temps réel)..."
telecharger data/raw/eco2mix_temps_reel.csv --compressed \
  "$BASE/eco2mix-national-tr/exports/csv"

# 3. Taux de CO2 par pays : mis à jour une à deux fois par an
FICHIER="data/raw/co2_pays.csv"
if est_a_jour "$FICHIER"; then
    echo "[à jour] $FICHIER"
else
    echo "Téléchargement du taux de CO2 par pays..."
    telecharger "$FICHIER" -L \
      "https://ourworldindata.org/grapher/carbon-intensity-electricity.csv?v=1&csvType=full&useColumnShortNames=false"
fi

# 4. Sources de production par pays (part du nucléaire, du gaz...) : même site, même rythme
FICHIER="data/raw/sources_pays.csv"
if est_a_jour "$FICHIER"; then
    echo "[à jour] $FICHIER"
else
    echo "Téléchargement des sources de production par pays..."
    telecharger "$FICHIER" -L \
      "https://ourworldindata.org/grapher/share-elec-by-source.csv?v=1&csvType=full&useColumnShortNames=false"
fi

echo "$(date '+%F %T') : données mises à jour" >> logs/extract.log
echo "Terminé"
