from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Électricité propre", layout="wide")

RACINE = Path(__file__).parent.parent
STATS = RACINE / "data" / "stats"
PROPRE = RACINE / "data" / "processed"

css = Path(__file__).parent / "style.css"
st.markdown(f"<style>{css.read_text()}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Couleurs et habillage commun des graphiques
# ---------------------------------------------------------------------------

VERT = "#0F6E56"
BRIQUE = "#C2410C"
GRIS = "#B9B2A5"
TEXTE = "#1F2933"
TRAIT = "#E4DED2"

# du plus propre (vert) au plus sale (brun), en g de CO2 par kWh
ECHELLE_CARTE = [
    [0 / 750, "#1B7F4E"], [100 / 750, "#6FBF73"], [200 / 750, "#D9C94A"],
    [350 / 750, "#E08A3C"], [500 / 750, "#B5532A"], [1, "#5C2E1A"],
]
# pour les cartes de chaleur France (valeurs plus basses)
ECHELLE_FRANCE = [[0, "#1B7F4E"], [0.35, "#A9D18E"], [0.65, "#E8C547"], [1, "#B5532A"]]

SOURCES = {  # nom affiché, couleur
    "nucleaire": ("Nucléaire", "#9B7BB8"),
    "hydraulique": ("Hydraulique", "#2F6F8F"),
    "eolien": ("Éolien", "#7FB8A4"),
    "solaire": ("Solaire", "#E8B931"),
    "bioenergies": ("Bioénergies", "#6B8E4E"),
    "gaz": ("Gaz", "#C2410C"),
    "fioul": ("Fioul", "#8B5E3C"),
    "charbon": ("Charbon", "#3D3D3D"),
}

JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
MOIS = ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin",
        "Juil.", "Août", "Sept.", "Oct.", "Nov.", "Déc."]
MOIS_LONGS = ["janvier", "février", "mars", "avril", "mai", "juin",
              "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def habiller(fig, hauteur=380):
    """Même style pour tous les graphiques : fond transparent, police Inter, grille légère."""
    fig.update_layout(
        height=hauteur,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=13, color=TEXTE),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None, traceorder="normal"),
        hoverlabel=dict(bgcolor="white", font_family="Inter"),
    )
    fig.update_xaxes(showgrid=False, linecolor=TRAIT)
    fig.update_yaxes(gridcolor=TRAIT, zeroline=False)
    return fig


def afficher(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def chiffre(titre, valeur, detail="", verte=False):
    classe = "case verte" if verte else "case"
    return (f'<div class="{classe}"><div class="case-titre">{titre}</div>'
            f'<div class="case-valeur">{valeur}</div>'
            f'<div class="case-detail">{detail}</div></div>')


def lire(nom):
    return pd.read_csv(STATS / f"{nom}.csv")


# ---------------------------------------------------------------------------
# Page 1 : la France
# ---------------------------------------------------------------------------

def page_france():
    cles = lire("1_france_chiffres_cles").iloc[0]
    evol = lire("2_france_evolution_co2")
    prod = lire("3_france_production_par_source")
    heures = lire("4_france_co2_par_heure_et_jour")
    mois = lire("5_france_co2_par_mois")

    evol["date"] = pd.to_datetime(evol["date"])
    prod["date"] = pd.to_datetime(prod["date"])
    derniere_date = evol["date"].max()
    # dernière année complète (l'année en cours n'est pas finie)
    annee_complete = derniere_date.year if derniere_date.month == 12 and derniere_date.day == 31 \
        else derniere_date.year - 1
    premiere = int(mois["annee"].min())

    moy_an = mois.groupby("annee")["taux_co2"].mean()
    variation = (moy_an[annee_complete] - moy_an[premiere]) / moy_an[premiere] * 100

    st.markdown('<p class="surtitre">France · données RTE éCO2mix</p>', unsafe_allow_html=True)
    st.title("L'électricité française est-elle de plus en plus propre ?")
    st.markdown(
        f'<p class="chapeau">Chaque jour, RTE publie ce que la France produit comme électricité '
        f'et combien de CO₂ cela émet. Voici ce que disent {annee_complete - premiere + 1} ans de données.</p>',
        unsafe_allow_html=True,
    )

    # --- chiffres clés --------------------------------------------------------
    jour = pd.to_datetime(cles["date"]).strftime("%d/%m/%Y")
    st.markdown(
        '<div class="rangee">'
        + chiffre(f"CO₂ le {jour}", f'{cles["taux_co2"]:.0f} <span>g/kWh</span>', "moyenne de la journée")
        + chiffre("Part renouvelable", f'{cles["part_renouvelable"]:.0f} <span>%</span>', "éolien, solaire, hydraulique, bio")
        + chiffre("Consommation", f'{cles["consommation"] / 1000:.1f} <span>GW</span>', "puissance moyenne appelée")
        + chiffre(f"{premiere} → {annee_complete}", f'{variation:+.0f} <span>%</span>',
                  f"CO₂ moyen : {moy_an[premiere]:.0f} → {moy_an[annee_complete]:.0f} g/kWh", verte=variation < 0)
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- 1. évolution --------------------------------------------------------
    st.header("Le CO₂ jour après jour")
    evol = evol.set_index("date")
    lisse = evol["taux_co2"].rolling(30, center=True).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=evol.index, y=evol["taux_co2"], mode="lines", name="Chaque jour",
                             line=dict(color=GRIS, width=0.8), opacity=0.6,
                             hovertemplate="%{x|%d/%m/%Y} : %{y:.0f} g/kWh<extra></extra>"))
    fig.add_trace(go.Scatter(x=lisse.index, y=lisse, mode="lines", name="Moyenne sur 30 jours",
                             line=dict(color=VERT, width=2.5),
                             hovertemplate="%{x|%b %Y} : %{y:.0f} g/kWh<extra></extra>"))
    fig.update_yaxes(title="g de CO₂ par kWh", rangemode="tozero")
    afficher(habiller(fig, 400))
    pire = moy_an.idxmax()
    st.markdown(
        f'<p class="lecture">À lire : le pic de <b>{pire}</b> ({moy_an[pire]:.0f} g/kWh en moyenne) '
        f'correspond aux années où une partie du parc nucléaire était à l\'arrêt et où le gaz a pris le relais. '
        f'Depuis, la tendance repart nettement à la baisse.</p>',
        unsafe_allow_html=True,
    )

    # --- 2. production par source -------------------------------------------
    st.header("D'où vient l'électricité ?")
    prod["annee"] = prod["date"].dt.year
    cols = list(SOURCES)
    par_an = prod.groupby("annee")[cols].sum().clip(lower=0)
    parts = par_an.div(par_an.sum(axis=1), axis=0) * 100
    fig = go.Figure()
    for col in cols:
        nom, couleur = SOURCES[col]
        fig.add_trace(go.Bar(x=parts.index, y=parts[col], name=nom, marker_color=couleur,
                             hovertemplate=f"{nom} : %{{y:.1f}} %<extra>%{{x}}</extra>"))
    fig.update_layout(barmode="stack", bargap=0.25)
    fig.update_yaxes(title="% de la production", range=[0, 100])
    fig.update_xaxes(dtick=1)
    afficher(habiller(fig, 420))
    fossile = parts.loc[annee_complete, ["gaz", "fioul", "charbon"]].sum()
    st.markdown(
        f'<p class="lecture">En {annee_complete}, le nucléaire fait <b>{parts.loc[annee_complete, "nucleaire"]:.0f} %</b> '
        f'de la production et les énergies fossiles seulement <b>{fossile:.1f} %</b>. '
        f'C\'est ce petit reste de gaz et de charbon qui fait monter ou descendre le CO₂.</p>',
        unsafe_allow_html=True,
    )

    # --- 3. heure x jour -----------------------------------------------------
    st.header("Quand consommer l'électricité la plus propre ?")
    annees = sorted(heures["annee"].unique())
    choix = st.select_slider("Année", options=annees, value=annee_complete, key="annee_heures")
    h = heures[heures["annee"] == choix]
    grille = h.pivot_table(index="nom_jour", columns="heure", values="taux_co2").reindex(JOURS)
    fig = go.Figure(go.Heatmap(
        z=grille.values, x=[f"{c}h" for c in grille.columns], y=grille.index,
        colorscale=ECHELLE_FRANCE, xgap=2, ygap=2,
        colorbar=dict(title="g/kWh", thickness=10, outlinewidth=0),
        hovertemplate="%{y} à %{x} : %{z:.1f} g/kWh<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    afficher(habiller(fig, 320))
    mieux = h.loc[h["taux_co2"].idxmin()]
    moins = h.loc[h["taux_co2"].idxmax()]
    st.markdown(
        f'<p class="lecture">En {choix}, le meilleur moment est le <b>{mieux["nom_jour"].lower()} à {mieux["heure"]}h</b> '
        f'({mieux["taux_co2"]:.0f} g/kWh), le pire le <b>{moins["nom_jour"].lower()} à {moins["heure"]}h</b> '
        f'({moins["taux_co2"]:.0f} g/kWh). Le week-end et le milieu de journée, quand le solaire produit '
        f'et que l\'industrie tourne moins, sont les plus propres.</p>',
        unsafe_allow_html=True,
    )

    # --- 4. saisons ----------------------------------------------------------
    st.header("Les saisons")
    grille = mois.pivot_table(index="annee", columns="mois", values="taux_co2")
    fig = go.Figure(go.Heatmap(
        z=grille.values, x=MOIS, y=[str(a) for a in grille.index],
        colorscale=ECHELLE_FRANCE, xgap=2, ygap=2,
        colorbar=dict(title="g/kWh", thickness=10, outlinewidth=0),
        hovertemplate="%{x} %{y} : %{z:.1f} g/kWh<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", showgrid=False, type="category")
    afficher(habiller(fig, 420))
    saison = mois.groupby("mois")["taux_co2"].mean()
    st.markdown(
        f'<p class="lecture">En moyenne, <b>{MOIS_LONGS[saison.idxmin() - 1]}</b> est le mois le plus propre '
        f'({saison.min():.0f} g/kWh) et <b>{MOIS_LONGS[saison.idxmax() - 1]}</b> le plus carboné '
        f'({saison.max():.0f} g/kWh) : en hiver on chauffe, et on rallume des centrales à gaz.</p>',
        unsafe_allow_html=True,
    )
    st.markdown('<p class="source">Source : RTE, éCO2mix (données consolidées puis temps réel), via ODRÉ.</p>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page 2 : la France face à l'Europe
# ---------------------------------------------------------------------------

PAYS_EUROPE = {
    "ALB": "Albanie", "DEU": "Allemagne", "AUT": "Autriche", "BEL": "Belgique", "BIH": "Bosnie-Herzégovine",
    "BGR": "Bulgarie", "CYP": "Chypre", "HRV": "Croatie", "DNK": "Danemark", "ESP": "Espagne",
    "EST": "Estonie", "FIN": "Finlande", "FRA": "France", "GRC": "Grèce", "HUN": "Hongrie",
    "IRL": "Irlande", "ISL": "Islande", "ITA": "Italie", "LVA": "Lettonie", "LTU": "Lituanie",
    "LUX": "Luxembourg", "MKD": "Macédoine du Nord", "MLT": "Malte", "MDA": "Moldavie", "MNE": "Monténégro",
    "NOR": "Norvège", "NLD": "Pays-Bas", "POL": "Pologne", "PRT": "Portugal", "CZE": "Tchéquie",
    "ROU": "Roumanie", "GBR": "Royaume-Uni", "SRB": "Serbie", "SVK": "Slovaquie", "SVN": "Slovénie",
    "SWE": "Suède", "CHE": "Suisse", "UKR": "Ukraine", "OWID_KOS": "Kosovo",
}

ICONES = {  # petits pictogrammes en trait, dessinés à la main
    "nucleaire": '<circle cx="12" cy="12" r="2.2"/><ellipse cx="12" cy="12" rx="9" ry="3.6"/>'
                 '<ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(60 12 12)"/>'
                 '<ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(120 12 12)"/>',
    "hydraulique": '<path d="M12 3c3 4.5 6 8 6 11a6 6 0 0 1-12 0c0-3 3-6.5 6-11z"/>',
    "eolien": '<path d="M12 12V21M12 12l-1-8M12 12l7 4M12 12l-6.5 4.5"/><circle cx="12" cy="12" r="1.3"/>',
    "solaire": '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',
    "bioenergies": '<path d="M5 19c0-8 5-13 14-14-1 9-6 14-14 14zM5 19l7-7"/>',
    "gaz": '<path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-3 2-4 2-7 2 1 3 3 3 5"/>',
    "fioul": '<path d="M7 4h7l3 3v13H7zM10 4v4h4"/>',
    "charbon": '<path d="M4 18l3-7 5 2 3-6 5 11z"/>',
}


@st.cache_data
def donnees_carte(annee):
    co2 = pd.read_csv(PROPRE / "co2_pays_propre.csv")
    src = pd.read_csv(PROPRE / "sources_pays_propre.csv")
    co2 = co2[(co2["annee"] == annee) & co2["code"].isin(PAYS_EUROPE)]
    src = src[(src["annee"] == annee) & src["code"].isin(PAYS_EUROPE)].drop(columns=["pays", "annee"])
    df = co2.merge(src, on="code")
    df["nom"] = df["code"].map(PAYS_EUROPE)
    df["bioenergies"] = df["bioenergies"] + df["autres_renouvelables"]
    df["renouvelable"] = df[["hydraulique", "eolien", "solaire", "bioenergies"]].sum(axis=1)
    df["bas_carbone"] = df["renouvelable"] + df["nucleaire"]
    df["rang"] = df["taux_co2"].rank(method="min").astype(int)
    return df.sort_values("nom")


def panneau(ligne, total):
    lignes = ""
    for col, (nom, couleur) in SOURCES.items():
        part = ligne[col]
        lignes += (
            f'<div class="ligne-source"><svg viewBox="0 0 24 24" class="icone">{ICONES[col]}</svg>'
            f'<span>{nom}</span><div class="barre"><div style="width:{min(part, 100):.0f}%;background:{couleur}"></div></div>'
            f'<b>{part:.0f} %</b></div>'
        )
    return (
        f'<div class="panneau"><h2>{ligne["nom"]}</h2>'
        f'<p class="rang">{ligne["rang"]}<sup>e</sup> sur {total} pays</p>'
        f'<div class="grand-chiffre">{ligne["taux_co2"]:.0f}<span> g CO₂/kWh</span></div>'
        f'<div class="rangee petite">'
        f'<div class="case verte"><div class="case-titre">Bas carbone</div><div class="case-valeur">{ligne["bas_carbone"]:.0f} %</div></div>'
        f'<div class="case"><div class="case-titre">Renouvelable</div><div class="case-valeur">{ligne["renouvelable"]:.0f} %</div></div>'
        f'</div>{lignes}</div>'
    )


def page_europe():
    classement = lire("6_pays_classement")
    evolution = lire("7_pays_evolution_co2")
    sources = lire("8_pays_sources")
    annees = sorted(classement["annee"].unique())

    st.markdown('<p class="surtitre">Europe · données Ember / Our World in Data</p>', unsafe_allow_html=True)
    st.title("Qui produit l'électricité la plus propre en Europe ?")
    st.markdown(
        '<p class="chapeau">La France a-t-elle raison d\'être fière de son électricité ? '
        'On la compare aux autres pays européens, au meilleur et au moins bon élève de l\'Union.</p>',
        unsafe_allow_html=True,
    )
    annee = st.select_slider("Année", options=annees, value=annees[-1], key="annee_europe")

    # --- carte + panneau -----------------------------------------------------
    df = donnees_carte(annee)
    gauche, droite = st.columns([1.7, 1], gap="large")
    with gauche:
        carte = go.Figure(go.Choropleth(
            locations=df["code"].replace({"OWID_KOS": "XKX"}), z=df["taux_co2"], text=df["nom"],
            zmin=0, zmax=750, colorscale=ECHELLE_CARTE, marker_line_color="#FAF8F3", marker_line_width=0.8,
            colorbar=dict(title="g/kWh", thickness=10, len=0.6, outlinewidth=0),
            hovertemplate="<b>%{text}</b><br>%{z:.0f} g CO₂/kWh<extra></extra>",
        ))
        carte.update_geos(scope="europe", projection_type="azimuthal equal area",
                          lataxis_range=[35, 71], lonaxis_range=[-25, 40],
                          showland=True, landcolor="#E2DCCF", showcountries=False,
                          showcoastlines=False, showframe=False, bgcolor="rgba(0,0,0,0)")
        afficher(habiller(carte, 620))
    with droite:
        noms = list(df["nom"])
        nom = st.selectbox("Pays affiché", noms, index=noms.index("France"))
        st.markdown(panneau(df[df["nom"] == nom].iloc[0], len(df)), unsafe_allow_html=True)

    # --- classement ----------------------------------------------------------
    st.header("Le classement")
    c = classement[classement["annee"] == annee]
    defaut = list(c.loc[c["affiche_par_defaut"] == "oui", "pays"])
    choisis = st.multiselect("Pays comparés", sorted(c["pays"]), default=defaut)
    c = c[c["pays"].isin(choisis)].sort_values("taux_co2", ascending=False)
    moyenne = c["moyenne_ue"].iloc[0] if len(c) else classement.loc[classement["annee"] == annee, "moyenne_ue"].iloc[0]
    couleurs = [VERT if p == "France" else GRIS for p in c["pays"]]
    fig = go.Figure(go.Bar(
        x=c["taux_co2"], y=c["pays"], orientation="h", marker_color=couleurs,
        text=[f"{v:.0f}" for v in c["taux_co2"]], textposition="outside", cliponaxis=False,
        hovertemplate="%{y} : %{x:.0f} g/kWh<extra></extra>",
    ))
    fig.add_vline(x=moyenne, line_dash="dot", line_color=BRIQUE,
                  annotation_text=f"Moyenne UE : {moyenne:.0f}", annotation_position="top",
                  annotation_font_color=BRIQUE)
    fig.update_xaxes(title="g de CO₂ par kWh", gridcolor=TRAIT, showgrid=True)
    fig.update_yaxes(showgrid=False)
    habiller(fig, max(260, 42 * len(c) + 80))
    fig.update_layout(margin=dict(t=40))
    afficher(fig)
    fr = classement[(classement["annee"] == annee) & (classement["pays"] == "France")]
    if len(fr):
        fois = fr["moyenne_ue"].iloc[0] / fr["taux_co2"].iloc[0]
        st.markdown(f'<p class="lecture">En {annee}, l\'électricité française émet <b>{fois:.0f} fois moins</b> '
                    f'de CO₂ que la moyenne de l\'Union européenne.</p>', unsafe_allow_html=True)

    # --- évolution face au meilleur et au moins bon --------------------------
    st.header("Face au meilleur et au moins bon élève")
    e = evolution[evolution["annee_choisie"] == evolution["annee_choisie"].max()]
    styles = {
        "France": dict(color=VERT, width=3),
        "Meilleur": dict(color="#7FB8A4", width=2),
        "Moins bon": dict(color="#5C2E1A", width=2),
        "Moyenne": dict(color=BRIQUE, width=2, dash="dot"),
    }
    fig = go.Figure()
    for role, style in styles.items():
        s = e[e["role"] == role]
        if len(s):
            fig.add_trace(go.Scatter(x=s["annee"], y=s["taux_co2"], mode="lines+markers", name=s["pays"].iloc[0],
                                     line=style, marker=dict(size=5),
                                     hovertemplate="%{x} : %{y:.0f} g/kWh<extra>" + s["pays"].iloc[0] + "</extra>"))
    fig.update_yaxes(title="g de CO₂ par kWh", rangemode="tozero")
    fig.update_xaxes(dtick=1)
    afficher(habiller(fig, 400))

    # --- sources -------------------------------------------------------------
    st.header("Pourquoi de tels écarts ? Les sources de production")
    s = sources[sources["annee"] == annee].copy()
    s["bioenergies"] = s["bioenergies"] + s["autres_renouvelables"]
    fig = go.Figure()
    for col, (nom_src, couleur) in SOURCES.items():
        fig.add_trace(go.Bar(y=s["pays"], x=s[col], name=nom_src, orientation="h", marker_color=couleur,
                             hovertemplate=f"{nom_src} : %{{x:.1f}} %<extra>%{{y}}</extra>"))
    fig.update_layout(barmode="stack", bargap=0.35)
    fig.update_xaxes(title="% de la production", range=[0, 100], showgrid=True, gridcolor=TRAIT)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    afficher(habiller(fig, 300))
    st.markdown(
        '<p class="lecture">La Suède et la France ont une électricité presque sans carbone grâce au nucléaire '
        'et à l\'hydraulique ; la Pologne dépend encore beaucoup du charbon.</p>',
        unsafe_allow_html=True,
    )
    st.markdown('<p class="source">Source : Ember, via Our World in Data. Les émissions comptent tout le cycle '
                'de vie des centrales : les chiffres ne se comparent pas directement à ceux de RTE.</p>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Navigation entre les deux pages
# ---------------------------------------------------------------------------

navigation = st.navigation(
    [st.Page(page_france, title="La France", url_path="france", default=True),
     st.Page(page_europe, title="La France face à l'Europe", url_path="europe")],
    position="top",
)
navigation.run()