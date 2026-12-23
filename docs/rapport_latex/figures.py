"""Refait les trois graphiques du rapport à partir des fichiers de data/stats/.

Utilisation, depuis la racine du projet :
    uv run --with matplotlib python docs/rapport_latex/figures.py
Puis recompiler rapport.tex (Overleaf, ou tectonic / pdflatex).
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# racine du projet : donnée en argument, sinon deux dossiers au-dessus de ce script
RACINE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
STATS = RACINE / "data" / "stats"
ICI = Path(__file__).parent
MARINE, BRIQUE, GRIS, ENCRE = "#1B365D", "#B5452B", "#B8BEC6", "#222222"

plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral"], "mathtext.fontset": "stix",
                     "axes.formatter.use_mathtext": True, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#777777"})

# Figure 1 : intensité carbone annuelle en France
mois = pd.read_csv(STATS / "5_france_co2_par_mois.csv")
par_an = mois[mois["annee"] <= 2025].groupby("annee")["taux_co2"].mean()
fig, ax = plt.subplots(figsize=(3.4, 2.3), dpi=250)
ax.bar(par_an.index.astype(str), par_an.values, width=0.7,
       color=[BRIQUE if a in (2017, 2022) else MARINE for a in par_an.index])
for x, v in zip(par_an.index.astype(str), par_an.values):
    ax.text(x, v + 1, f"{v:.0f}", ha="center", va="bottom", fontsize=7.5, color=ENCRE)
ax.set_ylabel(r"g CO$_2$ / kWh"); ax.set_ylim(0, 75); ax.tick_params(axis="x", labelsize=7.5, rotation=45)
fig.tight_layout(); fig.savefig(ICI / "figure1.png"); plt.close(fig)

# Figure 2 : intensité selon l'heure et le jour, 2025
heures = pd.read_csv(STATS / "4_france_co2_par_heure_et_jour.csv")
grille = heures[heures["annee"] == 2025].pivot(index="jour", columns="heure", values="taux_co2")
fig, ax = plt.subplots(figsize=(3.4, 2.3), dpi=250)
im = ax.imshow(grille.values, aspect="auto", cmap="RdYlGn_r")
ax.set_yticks(range(7), ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"], fontsize=7.5)
ax.set_xticks(range(0, 24, 3), [f"{h}h" for h in range(0, 24, 3)], fontsize=7.5)
for cote in ("left", "bottom"):
    ax.spines[cote].set_visible(False)
barre = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03); barre.ax.tick_params(labelsize=7)
barre.set_label(r"g CO$_2$ / kWh", fontsize=8)
fig.tight_layout(); fig.savefig(ICI / "figure2.png"); plt.close(fig)

# Figure 3 : comparaison européenne, 2025
clas = pd.read_csv(STATS / "6_pays_classement.csv")
c = clas[(clas["annee"] == 2025) & (clas["affiche_par_defaut"] == "oui")].sort_values("taux_co2", ascending=False)
moyenne = c["moyenne_ue"].iloc[0]
fig, ax = plt.subplots(figsize=(6.3, 2.0), dpi=250)
ax.barh(c["pays"], c["taux_co2"], height=0.62, color=[MARINE if p == "France" else GRIS for p in c["pays"]])
for y, v in zip(c["pays"], c["taux_co2"]):
    ax.text(v + 6, y, f"{v:.0f}", va="center", fontsize=8, color=ENCRE)
ax.axvline(moyenne, color=BRIQUE, linestyle=":", linewidth=1.4)
ax.text(moyenne + 6, len(c) - 0.45, f"moyenne de l'Union européenne : {moyenne:.0f}", color=BRIQUE, fontsize=8)
ax.set_ylim(-0.6, len(c) - 0.1); ax.set_xlim(0, 660)
ax.set_xlabel(r"g CO$_2$ équivalent / kWh (cycle de vie)")
fig.tight_layout(); fig.savefig(ICI / "figure3.png"); plt.close(fig)
print("figures écrites")
