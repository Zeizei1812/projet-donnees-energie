#!/bin/bash
# Calcule les 8 statistiques de l'application à partir de data/processed/.
# Chaque statistique est écrite dans son propre fichier CSV, dans data/stats/.
# L'application n'a plus qu'à lire ces fichiers et à faire les graphiques.
# À lancer après preprocess.sh.
set -e
export LC_ALL=C    # point décimal et tri identiques sur tous les ordinateurs
cd "$(dirname "$0")/../.."     # se placer à la racine du projet

DOSSIER_STATS="data/stats"
MESURES="data/processed/eco2mix_propre.csv"
PAR_JOUR="data/processed/eco2mix_par_jour.csv"
CO2_PAYS="data/processed/co2_pays_propre.csv"
SOURCES_PAYS="data/processed/sources_pays_propre.csv"
LISTE_PAYS="data_statistics/conf/pays.csv"     # les 27 pays de l'Union et le Royaume-Uni

# Arrêter tout de suite s'il manque un fichier
for fichier in "$MESURES" "$PAR_JOUR" "$CO2_PAYS" "$SOURCES_PAYS" "$LISTE_PAYS"; do
    if [[ ! -s "$fichier" ]]; then
        echo "Fichier manquant ou vide : $fichier (lancer d'abord preprocess.sh)"
        exit 1
    fi
done

mkdir -p "$DOSSIER_STATS" logs

# Écrit l'en-tête ($1), puis les lignes reçues, triées. Le reste = options de sort.
function trier_avec_entete {
    echo "$1"
    shift                      # retirer l'en-tête : "$@" ne contient plus que les options
    sort "$@"
}

# Le jour en cours est incomplet, donc on s'arrête au dernier jour qui a une mesure à 23h30
DERNIER_JOUR=$(awk -F',' '$2 == "23:30" { jour = $1 } END { print jour }' "$MESURES")


# ---------- Page 1 : la France en détail ----------

echo "1. Chiffres clés du dernier jour complet..."
awk -F',' -v jour="$DERNIER_JOUR" '
    $1 == jour {
        nb_mesures++
        consommation  += $3
        renouvelable  += $5 + $6 + $7 + $11                         # éolien, solaire, hydraulique, bioénergies
        production    += $4 + $5 + $6 + $7 + $8 + $9 + $10 + $11    # toutes les sources
        taux_co2      += $12
    }
    END {
        print "date,consommation,part_renouvelable,taux_co2"
        printf "%s,%.0f,%.1f,%.1f\n", jour, consommation / nb_mesures,
               100 * renouvelable / production, taux_co2 / nb_mesures
    }
' "$MESURES" > "$DOSSIER_STATS/1_france_chiffres_cles.csv"

echo "2. Évolution du taux de CO2, jour par jour..."
awk -F',' -v OFS=',' -v dernier_jour="$DERNIER_JOUR" '
    NR > 1 && $1 <= dernier_jour { print $1, $5 }
' "$PAR_JOUR" | trier_avec_entete "date,taux_co2" > "$DOSSIER_STATS/2_france_evolution_co2.csv"

echo "3. Production moyenne de chaque source, jour par jour..."
awk -F',' -v dernier_jour="$DERNIER_JOUR" '
    NR > 1 && $1 <= dernier_jour {
        nb_mesures[$1]++
        for (colonne = 4; colonne <= 11; colonne++) somme[$1, colonne] += $colonne
    }
    END {
        for (jour in nb_mesures) {
            ligne = jour
            for (colonne = 4; colonne <= 11; colonne++)
                ligne = ligne "," sprintf("%.0f", somme[jour, colonne] / nb_mesures[jour])
            print ligne
        }
    }
' "$MESURES" | trier_avec_entete "date,nucleaire,eolien,solaire,hydraulique,gaz,charbon,fioul,bioenergies" \
    > "$DOSSIER_STATS/3_france_production_par_source.csv"

echo "4. Taux de CO2 selon l'heure et le jour de la semaine, pour chaque année..."
awk -F',' -v dernier_jour="$DERNIER_JOUR" '
    # Donne le jour de la semaine d une date (1 = lundi, 7 = dimanche).
    # Formule de Sakamoto : awk n a pas de fonction de calendrier sur tous les systèmes.
    function jour_semaine(date,    annee, mois, jour, decalage, numero) {
        annee = substr(date, 1, 4); mois = substr(date, 6, 2) + 0; jour = substr(date, 9, 2)
        split("0 3 2 5 0 3 5 1 4 6 2 4", decalage, " ")
        if (mois < 3) annee--
        numero = (annee + int(annee/4) - int(annee/100) + int(annee/400) + decalage[mois] + jour) % 7
        return numero == 0 ? 7 : numero
    }
    NR > 1 && $1 <= dernier_jour {
        heure = substr($2, 1, 2) + 0          # "13:30" devient 13
        somme[$1, heure] += $12
        nb_mesures[$1, heure]++
    }
    END {
        split("Lundi Mardi Mercredi Jeudi Vendredi Samedi Dimanche", nom_jour, " ")
        # D abord une moyenne par heure de chaque date : les données récentes ont deux
        # fois plus de mesures, et compteraient sinon deux fois plus que les anciennes.
        for (cle in somme) {
            split(cle, partie, SUBSEP)        # partie[1] = date, partie[2] = heure
            groupe = substr(partie[1], 1, 4) "," jour_semaine(partie[1]) "," partie[2]
            total[groupe] += somme[cle] / nb_mesures[cle]
            nb_jours[groupe]++
        }
        for (groupe in total) {
            split(groupe, partie, ",")        # année, jour, heure
            printf "%s,%s,%s,%s,%.1f\n", partie[1], partie[2], nom_jour[partie[2]], partie[3],
                   total[groupe] / nb_jours[groupe]
        }
    }
' "$MESURES" | trier_avec_entete "annee,jour,nom_jour,heure,taux_co2" -t',' -k1,1n -k2,2n -k4,4n \
    > "$DOSSIER_STATS/4_france_co2_par_heure_et_jour.csv"

echo "5. Taux de CO2 selon le mois et l'année..."
awk -F',' -v dernier_jour="$DERNIER_JOUR" '
    NR > 1 && $1 <= dernier_jour {
        mois = substr($1, 1, 7)               # "2025-03-14" devient "2025-03"
        somme[mois] += $5
        nb_jours[mois]++
    }
    END {
        split("Janvier Février Mars Avril Mai Juin Juillet Août Septembre Octobre Novembre Décembre", nom_mois, " ")
        for (mois in somme) {
            numero = substr(mois, 6, 2) + 0
            printf "%s,%d,%s,%.1f\n", substr(mois, 1, 4), numero, nom_mois[numero], somme[mois] / nb_jours[mois]
        }
    }
' "$PAR_JOUR" | trier_avec_entete "annee,mois,nom_mois,taux_co2" -t',' -k1,1n -k2,2n \
    > "$DOSSIER_STATS/5_france_co2_par_mois.csv"


# ---------- Page 2 : la France face aux autres pays ----------

echo "6. Classement des pays, pour chaque année..."
# Une année n'est gardée que si les 28 pays et la moyenne de l'Union ont une valeur :
# une nouvelle année s'ajoute donc toute seule quand ses données sont complètes.
awk -F',' -v OFS=',' '
    FNR == 1 { numero_fichier++; next }       # sauter l en-tête et compter les fichiers
    numero_fichier == 1 { nom[$1] = $2; par_defaut[$1] = $4; nb_pays++; next }
    numero_fichier == 2 && ($2 in nom) { nb_sources[$3]++; next }
    numero_fichier == 3 && $2 == "OWID_EU27" { moyenne_ue[$3] = $4 }
    numero_fichier == 3 && ($2 in nom) { nb_co2[$3]++; taux[$3, $2] = $4 }
    END {
        for (annee in moyenne_ue) {
            if (nb_co2[annee] == nb_pays && nb_sources[annee] == nb_pays)
                for (code in nom)
                    print annee, code, nom[code], sprintf("%.1f", taux[annee, code]),
                          sprintf("%.1f", moyenne_ue[annee]), par_defaut[code]
        }
    }
' "$LISTE_PAYS" "$SOURCES_PAYS" "$CO2_PAYS" \
    | trier_avec_entete "annee,code,pays,taux_co2,moyenne_ue,affiche_par_defaut" -t',' -k1,1n -k4,4n \
    > "$DOSSIER_STATS/6_pays_classement.csv"

# Pour chaque année : la France, le meilleur et le moins bon pays de l'Union.
# Le classement est trié du plus propre au plus polluant : le meilleur est donc le
# premier pays de l'Union rencontré, et le moins bon le dernier.
PAYS_COMPARES="$DOSSIER_STATS/pays_compares.tmp"
awk -F',' -v OFS=',' '
    FNR == 1 { next }
    NR == FNR { if ($3 == "oui") union_europeenne[$1] = 1; next }
    !($2 in union_europeenne) { next }        # le Royaume-Uni n est plus dans l Union
    !($1 in meilleur) { meilleur[$1] = $2 }
    { moins_bon[$1] = $2; nom[$2] = $3 }
    END {
        for (annee in meilleur) {
            print annee, "1_France", "FRA", nom["FRA"]
            # Pas de doublon si la France est elle-même la meilleure ou la moins bonne
            if (meilleur[annee] != "FRA") print annee, "2_Meilleur", meilleur[annee], nom[meilleur[annee]]
            if (moins_bon[annee] != "FRA") print annee, "3_Moins bon", moins_bon[annee], nom[moins_bon[annee]]
        }
    }
' "$LISTE_PAYS" "$DOSSIER_STATS/6_pays_classement.csv" | sort > "$PAYS_COMPARES"

echo "7. Évolution de la France, du meilleur, du moins bon et de la moyenne de l'Union..."
# annee_choisie = l'année du filtre, qui décide quels pays sont comparés.
# On suit ensuite ces mêmes pays sur toutes les années.
awk -F',' -v OFS=',' '
    NR == FNR {
        if (FNR > 1) { taux[$1, $2] = $4; moyenne_ue[$1] = $5 }
        next
    }
    {
        for (annee in moyenne_ue) print $1, annee, $2, $4, taux[annee, $3]
    }
    !deja_vu[$1]++ {
        for (annee in moyenne_ue) print $1, annee, "4_Moyenne", "Moyenne UE", moyenne_ue[annee]
    }
' "$DOSSIER_STATS/6_pays_classement.csv" "$PAYS_COMPARES" | sort -t',' -k1,1n -k3,3 -k2,2n \
    | sed 's/,[1-4]_/,/' | (echo "annee_choisie,annee,role,pays,taux_co2"; cat) \
    > "$DOSSIER_STATS/7_pays_evolution_co2.csv"

echo "8. Sources de production de ces trois pays..."
awk -F',' -v OFS=',' '
    NR == FNR {
        ligne = ""
        for (colonne = 4; colonne <= 12; colonne++) ligne = ligne "," sprintf("%.2f", $colonne)
        parts[$3, $2] = ligne
        next
    }
    { print $1, $2, $4 parts[$1, $3] }
' "$SOURCES_PAYS" "$PAYS_COMPARES" | sort | sed 's/,[1-4]_/,/' \
    | (echo "annee,role,pays,nucleaire,hydraulique,eolien,solaire,bioenergies,autres_renouvelables,gaz,fioul,charbon"; cat) \
    > "$DOSSIER_STATS/8_pays_sources.csv"
rm "$PAYS_COMPARES"

echo "$(date '+%F %T') : statistiques calculées" >> logs/statistiques.log
echo "Terminé"
