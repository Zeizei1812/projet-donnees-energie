#!/bin/bash
# Lance toute la chaîne : extraction des données, nettoyage, puis statistiques.
# Si une étape échoue, la suivante n'est pas lancée.
#
# Automatisation : pour un lancement tous les jours à 11h00, ouvrir la liste
# des tâches avec "crontab -e" et y ajouter (en adaptant le chemin) :
#   0 11 * * * "/chemin/vers/projet-donnees-energie/bin/pipeline.sh"
cd "$(dirname "$0")/.." || exit 1     # se placer à la racine du projet

JOURNAL="logs/pipeline.log"
mkdir -p logs

# Ajoute une ligne datée dans le journal et l'affiche à l'écran
function ecrire_journal {
    echo "$(date '+%F %T') : $1" | tee -a "$JOURNAL"
}

# Lance un script et note s'il a réussi. En cas d'échec, arrête la chaîne.
function lancer_etape {
    nom_etape="$1"
    script="$2"

    ecrire_journal "début - $nom_etape"
    if bash "$script" >> "$JOURNAL" 2>&1; then
        ecrire_journal "succès - $nom_etape"
    else
        ecrire_journal "ÉCHEC - $nom_etape (détails dans $JOURNAL)"
        exit 1
    fi
}

lancer_etape "extraction des données" data_collector/bin/extract.sh
lancer_etape "nettoyage des données" data_processor/bin/preprocess.sh
lancer_etape "calcul des statistiques" data_statistics/bin/statistiques.sh

ecrire_journal "chaîne terminée"
