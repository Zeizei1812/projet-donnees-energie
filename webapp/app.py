from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Électricité propre", layout="wide")

# Charger le style de la maquette
css = Path(__file__).parent / "style.css"
st.markdown(f"<style>{css.read_text()}</style>", unsafe_allow_html=True)

ANNEE = 2024

# Pays européens affichés sur la carte (code à 3 lettres → nom en français)
PAYS_EUROPE = {
    "ALB": "Albanie", "AUT": "Autriche", "BEL": "Belgique", "BGR": "Bulgarie",
    "BIH": "Bosnie-Herzégovine", "BLR": "Biélorussie", "CHE": "Suisse", "CYP": "Chypre",
    "CZE": "Tchéquie", "DEU": "Allemagne", "DNK": "Danemark", "ESP": "Espagne",
    "EST": "Estonie", "FIN": "Finlande", "FRA": "France", "GBR": "Royaume-Uni",
    "GRC": "Grèce", "HRV": "Croatie", "HUN": "Hongrie", "IRL": "Irlande",
    "ISL": "Islande", "ITA": "Italie", "LTU": "Lituanie", "LUX": "Luxembourg",
    "LVA": "Lettonie", "MDA": "Moldavie", "MKD": "Macédoine du Nord", "MNE": "Monténégro",
    "NLD": "Pays-Bas", "NOR": "Norvège", "POL": "Pologne", "PRT": "Portugal",
    "ROU": "Roumanie", "SRB": "Serbie", "SVK": "Slovaquie", "SVN": "Slovénie",
    "SWE": "Suède", "OWID_KOS": "Kosovo",
}

# Du vert (propre) au brun (émetteur), en g de CO2 par kWh
ECHELLE = [
    [0 / 750, "#1B7F4E"], [100 / 750, "#6FBF73"], [200 / 750, "#D9C94A"],
    [350 / 750, "#E08A3C"], [500 / 750, "#B5532A"], [1, "#5C2E1A"],
]

# Petites icônes (traits fins) pour chaque source
ICONES = {
    "nucleaire": '<circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="9" ry="3.6"/><ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(120 12 12)"/>',
    "hydraulique": '<path d="M12 3c3.5 4.6 6 8 6 11a6 6 0 0 1-12 0c0-3 2.5-6.4 6-11z"/>',
    "eolien": '<path d="M12 11v10M9 21h6"/><path d="M12 11l-1-8 2 0z"/><path d="M12 11l7 4-1 1.7z"/><path d="M12 11l-7 4 1 1.7z"/>',
    "solaire": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/>',
    "bioenergies": '<path d="M5 19c0-8 5-13 14-14-1 9-6 14-14 14z"/><path d="M5 19l7-7"/>',
    "gaz": '<path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2.5 1.5-4 2.5-5 .5 2 1.5 3 2.5 3-1-3 0-6 0-9z"/>',
    "charbon": '<path d="M3 18l4-7 4 3 3-5 7 9z"/>',
    "fioul": '<rect x="6" y="3" width="12" height="18" rx="2"/><path d="M6 8h12M6 16h12"/>',
}
SOURCES = [
    ("nucleaire", "Nucléaire"), ("hydraulique", "Hydraulique"), ("eolien", "Éolien"),
    ("solaire", "Solaire"), ("bioenergies", "Bioénergies"), ("gaz", "Gaz"),
    ("charbon", "Charbon"), ("fioul", "Fioul"),
]
FOSSILES = {"gaz", "charbon", "fioul"}


@st.cache_data
def charger_donnees():
    co2 = pd.read_csv("data/processed/co2_pays_propre.csv")
    sources = pd.read_csv("data/processed/sources_pays_propre.csv")
    co2 = co2[(co2["annee"] == ANNEE) & (co2["code"].isin(PAYS_EUROPE))]
    sources = sources[sources["annee"] == ANNEE].drop(columns=["pays", "annee"])
    donnees = co2.merge(sources, on="code", how="inner")
    donnees["nom"] = donnees["code"].map(PAYS_EUROPE)
    donnees["bioenergies"] = donnees["bioenergies"] + donnees["autres_renouvelables"]
    renouvelables = ["hydraulique", "eolien", "solaire", "bioenergies"]
    donnees["renouvelable"] = donnees[renouvelables].sum(axis=1)
    donnees["bas_carbone"] = donnees["renouvelable"] + donnees["nucleaire"]
    donnees["rang"] = donnees["taux_co2"].rank(method="min").astype(int)
    return donnees.sort_values("nom")


donnees = charger_donnees()

# ---------- En-tête ----------
st.markdown(f'<p class="surtitre">L\'Europe · {ANNEE}</p>', unsafe_allow_html=True)
st.title("Qui produit l'électricité la plus propre en Europe ?")
st.markdown(
    '<p class="chapeau">Plus un pays est vert, moins son électricité émet de CO₂. '
    "Choisissez un pays pour voir d'où vient son électricité.</p>",
    unsafe_allow_html=True,
)

colonne_carte, colonne_panneau = st.columns([1.7, 1], gap="large")

# ---------- La carte ----------
with colonne_carte:
    carte = go.Figure(go.Choropleth(
        locations=donnees["code"].replace({"OWID_KOS": "XKX"}),
        z=donnees["taux_co2"],
        text=donnees["nom"],
        zmin=0, zmax=750,
        colorscale=ECHELLE,
        marker_line_color="#F1EDE4", marker_line_width=0.8,
        colorbar=dict(title="g CO₂/kWh", thickness=10, len=0.6, outlinewidth=0),
        hovertemplate="<b>%{text}</b><br>%{z:.0f} g de CO₂ par kWh<extra></extra>",
    ))
    carte.update_geos(
        scope="europe", projection_type="azimuthal equal area",
        lataxis_range=[35, 71], lonaxis_range=[-25, 40],
        showcountries=True, countrycolor="#F1EDE4",
        showland=True, landcolor="#E2DCCF",
        showocean=False, showlakes=False, showframe=False, showcoastlines=False,
        bgcolor="rgba(0,0,0,0)",
    )
    carte.update_layout(
        height=620, margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)", font_family="Inter",
    )
    st.plotly_chart(carte, width="stretch", config={"displayModeBar": False})
    st.markdown(
        f'<p class="source">g de CO₂ par kWh produit, {ANNEE}. Source : Our World in Data (Ember), '
        "émissions sur tout le cycle de vie : ne se compare pas aux chiffres de RTE.</p>",
        unsafe_allow_html=True,
    )

# ---------- Le panneau ----------
with colonne_panneau:
    noms = list(donnees["nom"])
    choix = st.selectbox("Pays affiché", noms, index=noms.index("France"))
    pays = donnees[donnees["nom"] == choix].iloc[0]

    lignes = ""
    for cle, nom in SOURCES:
        valeur = pays[cle]
        teinte = "#C2410C" if cle in FOSSILES else ("#7FB8A4" if cle == "nucleaire" else "#0F6E56")
        trait = "#9A3412" if cle in FOSSILES else "#0F6E56"
        lignes += (
            f'<div class="ligne-source">'
            f'<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="{trait}" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONES[cle]}</svg>'
            f"<span>{nom}</span>"
            f'<div class="barre"><div style="width:{min(valeur, 100):.0f}%;background:{teinte}"></div></div>'
            f'<span class="valeur">{valeur:.0f} %</span></div>'
        )

    st.markdown(
        f"""<div class="panneau">
<h2 style="margin:0">{pays['nom']}</h2>
<p style="color:#5F6B76;margin:0 0 1rem">{pays['rang']}<sup>e</sup> sur {len(donnees)} pays européens</p>
<p class="grand-chiffre">{pays['taux_co2']:.0f}<span>g CO₂ / kWh</span></p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:1.2rem 0">
<div class="case verte"><p>Bas carbone</p><strong>{pays['bas_carbone']:.0f} %</strong></div>
<div class="case"><p>Renouvelable</p><strong>{pays['renouvelable']:.0f} %</strong></div>
</div>
<p style="font-weight:500;margin:0 0 .4rem">D'où vient son électricité</p>
{lignes}
<p class="source">Part de la production {ANNEE}. Source : Our World in Data (Ember).</p>
</div>""",
        unsafe_allow_html=True,
    )
