#!/bin/bash
# Nettoie les CSV bruts de data/raw/ et écrit des fichiers prêts à l'emploi
# dans data/processed/. À lancer après extract.sh.
set -e
export LC_ALL=C    # format standard : point décimal, tri identique sur tous les ordis
cd "$(dirname "$0")/../.."     # se placer à la racine du projet

DOSSIER_BRUT="data/raw"
DOSSIER_PROPRE="data/processed"
ANNEE_DEBUT_PAYS=2015    # première année gardée pour la comparaison entre pays

# Colonnes éCO2mix gardées (en MW, sauf taux_co2 en g de CO2 par kWh)
COLONNES_ECO2MIX="date,heure,consommation,nucleaire,eolien,solaire,hydraulique,gaz,charbon,fioul,bioenergies,taux_co2"

mkdir -p "$DOSSIER_PROPRE" logs

# Retire le BOM (caractère invisible en début de fichier) et les fins de ligne
# Windows (\r). Lit le fichier donné et écrit le résultat à l'écran.
function retirer_bom_et_crlf {
    LC_ALL=C sed $'1s/^\xEF\xBB\xBF//' "$1" | tr -d '\r'
}

# Lit un CSV éCO2mix (séparateur ;) et ne garde que COLONNES_ECO2MIX,
# repérées par leur nom (leur position change d'un fichier à l'autre).
# Les lignes sans consommation sont supprimées.
function garder_colonnes_eco2mix {
    awk -F';' -v OFS=',' -v colonnes_voulues="$COLONNES_ECO2MIX" '
        NR == 1 {
            # Sur la ligne d en-tête : trouver la position de chaque colonne voulue
            nb_colonnes = split(colonnes_voulues, noms, ",")
            for (i = 1; i <= NF; i++) position_de[$i] = i
            for (j = 1; j <= nb_colonnes; j++) position[j] = position_de[noms[j]]
            print colonnes_voulues
            next
        }
        $position_de["consommation"] != "" {
            ligne = $position[1]
            for (j = 2; j <= nb_colonnes; j++) ligne = ligne OFS $position[j]
            print ligne
        }
    '
}

# Supprime les mesures en double (même date et même heure) : seule la première
# rencontrée est gardée.
function retirer_doublons {
    awk -F',' '!deja_vu[$1, $2]++'
}

# 1. éCO2mix : historique + temps réel réunis dans un seul fichier, trié par date.
#    L'historique est lu en premier : en cas de doublon, c'est lui qui est gardé,
#    car ses valeurs ont été vérifiées par RTE.
FICHIER_ECO2MIX="$DOSSIER_PROPRE/eco2mix_propre.csv"
echo "Nettoyage des données éCO2mix..."
{
    retirer_bom_et_crlf "$DOSSIER_BRUT/eco2mix_historique.csv" | garder_colonnes_eco2mix
    retirer_bom_et_crlf "$DOSSIER_BRUT/eco2mix_temps_reel.csv" | garder_colonnes_eco2mix | tail -n +2
} | retirer_doublons > "$FICHIER_ECO2MIX.tmp"
# Garder l'en-tête en premier, puis trier le reste par date et heure
{ head -1 "$FICHIER_ECO2MIX.tmp"; tail -n +2 "$FICHIER_ECO2MIX.tmp" | sort; } > "$FICHIER_ECO2MIX"
rm "$FICHIER_ECO2MIX.tmp"

# 2. Moyennes par jour : consommation, production nucléaire, renouvelable et taux de CO2
FICHIER_PAR_JOUR="$DOSSIER_PROPRE/eco2mix_par_jour.csv"
echo "Calcul des moyennes par jour..."
awk -F',' -v OFS=',' '
    NR == 1 { next }        # sauter l en-tête
    {
        jour = $1
        nb_mesures[jour]++
        somme_consommation[jour] += $3
        somme_nucleaire[jour]    += $4
        somme_renouvelable[jour] += $5 + $6 + $7 + $11   # éolien + solaire + hydraulique + bioénergies
        somme_taux_co2[jour]     += $12
    }
    END {
        print "date,consommation_moyenne,nucleaire_moyen,renouvelable_moyen,taux_co2_moyen"
        for (jour in nb_mesures) {
            n = nb_mesures[jour]
            printf "%s,%.0f,%.0f,%.0f,%.1f\n", jour, somme_consommation[jour]/n,
                   somme_nucleaire[jour]/n, somme_renouvelable[jour]/n, somme_taux_co2[jour]/n
        }
    }
' "$FICHIER_ECO2MIX" | sort > "$FICHIER_PAR_JOUR"
# sort place l'en-tête (qui commence par "date") après les dates : on le remet en haut
{ grep '^date' "$FICHIER_PAR_JOUR"; grep -v '^date' "$FICHIER_PAR_JOUR"; } > "$FICHIER_PAR_JOUR.tmp"
mv "$FICHIER_PAR_JOUR.tmp" "$FICHIER_PAR_JOUR"

# 3. Taux de CO2 par pays, à partir de ANNEE_DEBUT_PAYS.
#    Les vrais pays ont un code de 3 lettres, ce qui écarte les regroupements comme
#    "World" ou "Europe". Deux exceptions sont gardées :
#    - OWID_KOS  : le Kosovo, un pays sans code officiel ;
#    - OWID_EU27 : la moyenne de l'Union européenne, pour situer la France.
FICHIER_PAYS="$DOSSIER_PROPRE/co2_pays_propre.csv"
echo "Nettoyage du taux de CO2 par pays..."
retirer_bom_et_crlf "$DOSSIER_BRUT/co2_pays.csv" | awk -F',' -v OFS=',' -v debut="$ANNEE_DEBUT_PAYS" '
    NR == 1 { print "pays,code,annee,taux_co2"; next }
    $3 < debut { next }     # année trop ancienne : ligne suivante
    length($2) == 3 || $2 == "OWID_KOS" || $2 == "OWID_EU27" { print $1, $2, $3, $4 }
' > "$FICHIER_PAYS"

# 4. Sources de production par pays, en % de l'électricité produite.
#    Les colonnes sont repérées par leur nom anglais, puis écrites en français.
FICHIER_SOURCES="$DOSSIER_PROPRE/sources_pays_propre.csv"
echo "Nettoyage des sources de production par pays..."
retirer_bom_et_crlf "$DOSSIER_BRUT/sources_pays.csv" | awk -F',' -v OFS=',' -v debut="$ANNEE_DEBUT_PAYS" '
    NR == 1 {
        for (i = 1; i <= NF; i++) position_de[$i] = i
        print "pays,code,annee,nucleaire,hydraulique,eolien,solaire,bioenergies,autres_renouvelables,gaz,fioul,charbon"
        next
    }
    $3 < debut { next }
    length($2) == 3 || $2 == "OWID_KOS" {
        print $1, $2, $3, $position_de["Nuclear"], $position_de["Hydropower"],
              $position_de["Wind"], $position_de["Solar"], $position_de["Bioenergy"],
              $position_de["Other renewables"], $position_de["Gas"],
              $position_de["Oil"], $position_de["Coal"]
    }
' > "$FICHIER_SOURCES"

# Résumé : nombre de lignes de chaque fichier produit (sans l'en-tête)
for fichier in "$FICHIER_ECO2MIX" "$FICHIER_PAR_JOUR" "$FICHIER_PAYS" "$FICHIER_SOURCES"; do
    echo "  $fichier : $(( $(wc -l < "$fichier") - 1 )) lignes"
done

echo "$(date '+%F %T') : données nettoyées" >> logs/preprocess.log
echo "Terminé"
