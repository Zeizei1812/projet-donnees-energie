import hashlib
import hmac
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Watt propre", layout="wide")

DOSSIER = Path(__file__).parent
RACINE = DOSSIER.parent
STATS = RACINE / "data" / "stats"
PROPRE = RACINE / "data" / "processed"

st.markdown(f"<style>{(DOSSIER / 'style.css').read_text()}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Couleurs « Watt propre » et habillage commun des graphiques
# ---------------------------------------------------------------------------

VERT = "#0E4D3A"        # vert forêt
CITRON = "#D7F36B"      # vert citron (autocollants)
SAUGE = "#8FB9A4"       # vert doux (valeurs moyennes)
ORANGE = "#E8743B"      # à éviter
ENCRE = "#10231B"       # texte
GRIS = "#5A6A62"        # texte secondaire
TRAIT = "#E3E9E5"       # lignes fines

ECHELLE_CARTE = [  # du plus propre au plus carboné, de 0 à 750 g/kWh
    [0, "#0E4D3A"], [0.13, "#3E8E63"], [0.27, "#B9DD6A"],
    [0.47, "#F2B34B"], [0.67, "#E8743B"], [1, "#7A2E12"],
]
ECHELLE_FRANCE = [[0, "#0E4D3A"], [0.35, "#8FB9A4"], [0.6, "#D7F36B"], [1, "#E8743B"]]

SOURCES = {  # nom affiché, couleur
    "nucleaire": ("Nucléaire", "#A98BC7"),
    "hydraulique": ("Hydraulique", "#2F7FA8"),
    "eolien": ("Éolien", "#8FB9A4"),
    "solaire": ("Solaire", "#F2C94C"),
    "bioenergies": ("Bioénergies", "#5E8C3A"),
    "gaz": ("Gaz", "#E8743B"),
    "fioul": ("Fioul", "#8B5E3C"),
    "charbon": ("Charbon", "#2B2B2B"),
}

MOIS = ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin",
        "Juil.", "Août", "Sept.", "Oct.", "Nov.", "Déc."]
MOIS_LONGS = ["janvier", "février", "mars", "avril", "mai", "juin",
              "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def habiller(fig, hauteur=380, haut=10):
    """Même style pour tous les graphiques : fond blanc, police DM Sans, grille légère."""
    fig.update_layout(
        height=hauteur,
        margin=dict(l=10, r=10, t=haut, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", size=13, color=ENCRE),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None, traceorder="normal"),
        hoverlabel=dict(bgcolor="white", font_family="DM Sans"),
    )
    fig.update_xaxes(showgrid=False, linecolor=TRAIT)
    fig.update_yaxes(gridcolor=TRAIT, zeroline=False)
    return fig


def afficher(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def lecture(texte):
    """Petite phrase « À lire » sous un graphique."""
    html(f'<p class="lecture"><span>À lire</span>{texte}</p>')


def lire(nom):
    return pd.read_csv(STATS / f"{nom}.csv")


def verdict(g):
    if g <= 20:
        return "très propre"
    if g <= 40:
        return "plutôt propre"
    if g <= 60:
        return "moyenne"
    return "carbonée"


# ---------------------------------------------------------------------------
# Page 1 : pour vous (le consommateur)
# ---------------------------------------------------------------------------

def page_vous():
    cles = lire("1_france_chiffres_cles").iloc[0]
    evol = lire("2_france_evolution_co2")
    heures = lire("4_france_co2_par_heure_et_jour")
    mois = lire("5_france_co2_par_mois")

    derniere = pd.to_datetime(evol["date"]).max()
    annee = derniere.year if (derniere.month, derniere.day) == (12, 31) else derniere.year - 1

    # --- grande bande d'accueil ---------------------------------------------------
    html(
        '<section class="hero">'
        '<p class="marque">Watt <span>propre</span></p>'
        '<h1 class="fun autocollant">Branchez-vous<br><em class="ligne2">au bon moment</em></h1>'
        '<p class="hero-texte">L\'électricité française n\'est pas aussi propre à toute heure. '
        'Découvrez quand l\'utiliser pour polluer moins, sans rien changer à votre confort.</p>'
        '</section>'
    )

    # --- aujourd'hui ------------------------------------------------------------
    jour = pd.to_datetime(cles["date"])
    g = cles["taux_co2"]
    html(
        '<div class="aujourdhui">'
        f'<div><p class="surtitre">Le {jour.day} {MOIS_LONGS[jour.month - 1]} {jour.year}</p>'
        f'<h2 class="fun">Aujourd\'hui,<br>c\'est <span class="surligne">{verdict(g)}</span></h2></div>'
        f'<div class="grand-chiffre"><span class="fun">{g:.0f}</span>'
        '<span>grammes de CO₂<br>par kWh consommé</span></div>'
        '</div>'
        f'<p class="petit">Part renouvelable ce jour-là : <b>{cles["part_renouvelable"]:.0f} %</b> · '
        f'consommation moyenne : <b>{cles["consommation"] / 1000:.1f} GW</b></p>'
    )

    # --- le bon créneau -----------------------------------------------------------
    html('<h3 class="fun">Le bon créneau</h3>')
    gauche, droite = st.columns([1, 2])
    with gauche:
        quand = st.segmented_control("Jours", ["En semaine", "Le week-end"], default="Le week-end",
                                     label_visibility="collapsed")
    with droite:
        html(f'<p class="legende">CO₂ moyen heure par heure en {annee} · '
             f'<b style="color:{VERT}">■ propre</b> &nbsp; <b style="color:{ORANGE}">■ à éviter</b></p>')
    h = heures[heures["annee"] == annee]
    week_end = (quand or "Le week-end") == "Le week-end"
    sel = h[h["jour"] >= 6] if week_end else h[h["jour"] <= 5]
    par_heure = sel.groupby("heure")["taux_co2"].mean()
    bas, haut = par_heure.quantile(0.3), par_heure.quantile(0.75)
    couleurs = [VERT if v <= bas else ORANGE if v >= haut else SAUGE for v in par_heure]
    fig = go.Figure(go.Bar(x=[f"{i}h" for i in par_heure.index], y=par_heure.values, marker_color=couleurs,
                           marker_cornerradius=6, hovertemplate="%{x} : %{y:.1f} g/kWh<extra></extra>"))
    meilleure, pire = par_heure.idxmin(), par_heure.idxmax()
    for heure, texte, fond_, bord, couleur in [
        (meilleure, f"TOP : {meilleure}H", CITRON, ENCRE, ENCRE),
        (pire, f"À ÉVITER : {pire}H", "white", ORANGE, ORANGE),
    ]:
        fig.add_annotation(x=f"{heure}h", y=par_heure[heure], text=f"<b>{texte}</b>", showarrow=False,
                           yshift=26, bgcolor=fond_, bordercolor=bord, borderwidth=2, borderpad=6,
                           font=dict(family="Bowlby One, Impact, sans-serif", size=14, color=couleur))
    fig.update_yaxes(range=[par_heure.min() * 0.6, par_heure.max() * 1.25], title="g CO₂/kWh")
    afficher(habiller(fig, 340, 20))
    lecture(f'{"Le week-end" if week_end else "En semaine"}, en {annee}, l\'électricité la plus propre arrive vers '
            f'<b>{meilleure}h</b> ({par_heure[meilleure]:.1f} g/kWh) et la plus carbonée vers <b>{pire}h</b> '
            f'({par_heure[pire]:.1f} g/kWh). Les barres vertes sont les heures à privilégier.')

    # --- 3 réflexes ------------------------------------------------------------------
    mieux = h.loc[h["taux_co2"].idxmin()]
    moins = h.loc[h["taux_co2"].idxmax()]
    soir = h[(h["jour"] <= 5) & h["heure"].between(19, 22)]["taux_co2"].mean()
    saison = mois.groupby("mois")["taux_co2"].mean()
    rapport = moins["taux_co2"] / mieux["taux_co2"]
    html(
        '<span class="etiquette">Vos gestes</span>'
        '<h3 class="fun sans-marge">3 réflexes qui changent tout</h3><div class="reflexes">'
        '<div><span class="fun numero">1</span>'
        f'<p class="titre-reflexe">Machines à laver : visez le {mieux["nom_jour"].lower()} à {mieux["heure"]}h</p>'
        f'<p>En {annee}, c\'est le moment le plus propre de la semaine : {mieux["taux_co2"]:.0f} g/kWh, '
        f'{rapport:.1f} fois moins que le {moins["nom_jour"].lower()} à {moins["heure"]}h.</p></div>'
        '<div><span class="fun numero">2</span>'
        '<p class="titre-reflexe">Le soir, en semaine, on patiente</p>'
        f'<p>Entre 19h et 22h, tout le monde rentre et le CO₂ grimpe ({soir:.0f} g/kWh en moyenne). '
        'Décalez plutôt au lendemain midi.</p></div>'
        '<div><span class="fun numero">3</span>'
        f'<p class="titre-reflexe">Les gros usages ? En {MOIS_LONGS[saison.idxmin() - 1]}</p>'
        f'<p>C\'est en moyenne le mois le plus propre ({saison.min():.0f} g/kWh), '
        f'{MOIS_LONGS[saison.idxmax() - 1]} le plus carboné ({saison.max():.0f} g/kWh).</p></div>'
        '</div>'
    )
    html('<p class="source">Source : RTE, éCO2mix, via ODRÉ.</p>')


# ---------------------------------------------------------------------------
# Page 2 : la France
# ---------------------------------------------------------------------------

def page_france():
    evol = lire("2_france_evolution_co2")
    prod = lire("3_france_production_par_source")
    mois = lire("5_france_co2_par_mois")

    evol["date"] = pd.to_datetime(evol["date"])
    prod["date"] = pd.to_datetime(prod["date"])
    derniere = evol["date"].max()
    annee = derniere.year if (derniere.month, derniere.day) == (12, 31) else derniere.year - 1
    premiere = int(mois["annee"].min())
    moy_an = mois.groupby("annee")["taux_co2"].mean().loc[:annee]
    variation = (moy_an[annee] - moy_an[premiere]) / moy_an[premiere] * 100

    prod["annee"] = prod["date"].dt.year
    cols = list(SOURCES)
    par_an = prod.groupby("annee")[cols].sum().clip(lower=0)
    parts = par_an.div(par_an.sum(axis=1), axis=0) * 100
    fossile = parts.loc[annee, ["gaz", "fioul", "charbon"]].sum()
    pires = sorted(moy_an[moy_an >= moy_an.quantile(0.75)].index)   # les années les plus carbonées

    html(
        '<section class="bande">'
        '<p class="surtitre citron">La France</p>'
        f'<h1 class="fun autocollant">{"Moins" if variation < 0 else "Plus"} {abs(variation):.0f} %'
        f'<br><em class="ligne2">en {annee - premiere} ans</em></h1>'
        f'<p class="bande-texte">C\'est l\'évolution du CO₂ émis par notre électricité entre {premiere} et {annee} : '
        f'de {moy_an[premiere]:.0f} à {moy_an[annee]:.0f} grammes par kWh.</p>'
        f'<p class="bande-texte"><span class="etiquette">Le saviez-vous ?</span><br>En {annee}, le nucléaire fait '
        f'{parts.loc[annee, "nucleaire"]:.0f} % de notre électricité, et gaz, fioul et charbon seulement '
        f'{fossile:.1f} %. Les années les plus carbonées ({", ".join(map(str, pires))}) sont celles où des réacteurs '
        'étaient à l\'arrêt et où le gaz a pris le relais.</p>'
        '</section>'
    )

    # --- CO2 par année ----------------------------------------------------------------
    html('<h3 class="fun">Le CO₂ année après année</h3>')
    seuil = moy_an.quantile(0.75)
    fig = go.Figure(go.Bar(
        x=moy_an.index.astype(str), y=moy_an.values, marker_cornerradius=6,
        marker_color=[ORANGE if v >= seuil else VERT for v in moy_an.values],
        text=[f"{v:.0f}" for v in moy_an.values], textposition="outside", cliponaxis=False,
        hovertemplate="%{x} : %{y:.0f} g/kWh<extra></extra>",
    ))
    fig.update_yaxes(title="g CO₂/kWh", rangemode="tozero")
    afficher(habiller(fig, 340, 20))
    lecture(f'Chaque barre est la moyenne d\'une année. En orange, les années les plus carbonées. '
            f'Depuis {moy_an.idxmax()}, pire année ({moy_an.max():.0f} g/kWh), le CO₂ a été divisé par '
            f'<b>{moy_an.max() / moy_an[annee]:.1f}</b>.')

    # --- jour après jour --------------------------------------------------------------
    html('<h3 class="fun">Jour après jour</h3>')
    serie = evol.set_index("date")["taux_co2"]
    lisse = serie.rolling(30, center=True).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=serie.index, y=serie, mode="lines", name="Chaque jour",
                             line=dict(color="#C9D5CE", width=0.8),
                             hovertemplate="%{x|%d/%m/%Y} : %{y:.0f} g/kWh<extra></extra>"))
    fig.add_trace(go.Scatter(x=lisse.index, y=lisse, mode="lines", name="Moyenne sur 30 jours",
                             line=dict(color=VERT, width=2.5),
                             hovertemplate="%{x|%b %Y} : %{y:.0f} g/kWh<extra></extra>"))
    fig.update_yaxes(title="g CO₂/kWh", rangemode="tozero")
    afficher(habiller(fig, 380))
    lecture('En gris, chaque jour ; en vert, la tendance lissée sur un mois. Les pics reviennent chaque hiver : '
            'on chauffe plus et on rallume des centrales à gaz.')

    # --- d'où vient l'électricité -----------------------------------------------------
    html('<h3 class="fun">D\'où vient l\'électricité ?</h3>')
    fig = go.Figure()
    for col in cols:
        nom, couleur = SOURCES[col]
        fig.add_trace(go.Bar(x=parts.index, y=parts[col], name=nom, marker_color=couleur,
                             hovertemplate=f"{nom} : %{{y:.1f}} %<extra>%{{x}}</extra>"))
    fig.update_layout(barmode="stack", bargap=0.3)
    fig.update_yaxes(title="% de la production", range=[0, 100])
    fig.update_xaxes(dtick=1)
    afficher(habiller(fig, 400))
    renouv = parts.loc[annee, ["hydraulique", "eolien", "solaire", "bioenergies"]].sum()
    renouv0 = parts.loc[premiere, ["hydraulique", "eolien", "solaire", "bioenergies"]].sum()
    lecture(f'Le violet du nucléaire domine chaque année. Les renouvelables passent de <b>{renouv0:.0f} %</b> en '
            f'{premiere} à <b>{renouv:.0f} %</b> en {annee}, pendant que le gaz et le charbon reculent.')

    # --- saisons ------------------------------------------------------------------------
    html('<h3 class="fun">Les saisons</h3>')
    grille = mois.pivot_table(index="annee", columns="mois", values="taux_co2")
    fig = go.Figure(go.Heatmap(
        z=grille.values, x=MOIS, y=[str(a) for a in grille.index], colorscale=ECHELLE_FRANCE,
        xgap=3, ygap=3, colorbar=dict(title="g/kWh", thickness=10, outlinewidth=0),
        hovertemplate="%{x} %{y} : %{z:.1f} g/kWh<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", showgrid=False, type="category")
    afficher(habiller(fig, 420))
    saison = mois.groupby("mois")["taux_co2"].mean()
    lecture(f'Une ligne par année, une case par mois : plus c\'est vert foncé, plus c\'est propre. '
            f'En moyenne, <b>{MOIS_LONGS[saison.idxmin() - 1]}</b> est le mois le plus propre et '
            f'<b>{MOIS_LONGS[saison.idxmax() - 1]}</b> le plus carboné.')
    html('<p class="source">Source : RTE, éCO2mix (données consolidées puis temps réel), via ODRÉ.</p>')


# ---------------------------------------------------------------------------
# Page 3 : le monde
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

ICONES = {  # petits pictogrammes en trait
    "nucleaire": '<circle cx="12" cy="12" r="2.2"/><ellipse cx="12" cy="12" rx="9" ry="3.6"/>'
                 '<ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(60 12 12)"/>'
                 '<ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(120 12 12)"/>',
    "hydraulique": '<path d="M12 3c3 4.5 6 8 6 11a6 6 0 0 1-12 0c0-3 3-6.5 6-11z"/>',
    "eolien": '<path d="M12 12V21M12 12l-1-8M12 12l7 4M12 12l-6.5 4.5"/><circle cx="12" cy="12" r="1.3"/>',
    "solaire": '<circle cx="12" cy="12" r="4"/>'
               '<path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',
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
            f'<span>{nom}</span><div class="barre">'
            f'<div style="width:{min(part, 100):.0f}%;background:{couleur}"></div></div>'
            f'<b>{part:.0f} %</b></div>'
        )
    return (
        f'<div class="panneau"><p class="surtitre">{ligne["rang"]}<sup>e</sup> sur {total} pays d\'Europe</p>'
        f'<h2 class="fun">{ligne["nom"]}</h2>'
        f'<div class="grand-chiffre"><span class="fun">{ligne["taux_co2"]:.0f}</span>'
        '<span>g de CO₂<br>par kWh</span></div>'
        f'<p class="petit">Bas carbone : <b>{ligne["bas_carbone"]:.0f} %</b> · '
        f'renouvelable : <b>{ligne["renouvelable"]:.0f} %</b></p>{lignes}</div>'
    )


def page_monde():
    classement = lire("6_pays_classement")
    evolution = lire("7_pays_evolution_co2")
    sources = lire("8_pays_sources")
    annees = sorted(classement["annee"].unique())

    html('<p class="surtitre">Le monde</p>')
    zone_titre = st.empty()   # rempli plus bas, une fois l'année choisie
    annee = st.select_slider("Année", options=annees, value=annees[-1], key="annee_monde")
    html('<p class="note-source"><span class="etiquette petite">Bon à savoir</span> Tous les chiffres de cette page '
         'viennent d\'une même source (Ember), calculés de la même façon pour chaque pays : on peut donc les comparer '
         'entre eux. Ils comptent tout le cycle de vie des centrales (construction comprise), '
         'c\'est pourquoi la France y est un peu plus haut que dans les chiffres de RTE des autres pages. '
         'On ne mélange simplement pas les deux.</p>')

    c = classement[classement["annee"] == annee].sort_values("taux_co2")
    moyenne = c["moyenne_ue"].iloc[0]
    rang_fr = int((c["taux_co2"] < c.loc[c["pays"] == "France", "taux_co2"].iloc[0]).sum()) + 1
    devant = ", ".join(c["pays"].iloc[:rang_fr - 1]) or "personne"
    rang_txt = "1ʳᵉ" if rang_fr == 1 else f"{rang_fr}ᵉ"
    mieux_txt = ("personne ne fait mieux" if rang_fr == 1 else
                 f"seule la {devant} fait mieux" if rang_fr == 2 and devant == "Suède" else
                 f"seuls {devant} font mieux")
    zone_titre.markdown(
        f'<h1 class="fun">La France, <span class="vert">{rang_txt} de l\'UE</span></h1>'
        f'<p class="chapeau">En {annee}, parmi les 27 pays de l\'Union européenne et le Royaume-Uni, {mieux_txt}. '
        f'Moyenne de l\'Union : {moyenne:.0f} g de CO₂ par kWh.</p>',
        unsafe_allow_html=True,
    )

    # --- carte + panneau --------------------------------------------------------------
    df = donnees_carte(annee)
    gauche, droite = st.columns([1.7, 1], gap="large")
    with gauche:
        carte = go.Figure(go.Choropleth(
            locations=df["code"].replace({"OWID_KOS": "XKX"}), z=df["taux_co2"], text=df["nom"],
            zmin=0, zmax=750, colorscale=ECHELLE_CARTE, marker_line_color="white", marker_line_width=0.8,
            colorbar=dict(title="g/kWh", thickness=10, len=0.6, outlinewidth=0),
            hovertemplate="<b>%{text}</b><br>%{z:.0f} g CO₂/kWh<extra></extra>",
        ))
        carte.update_geos(scope="europe", projection_type="azimuthal equal area",
                          lataxis_range=[35, 71], lonaxis_range=[-25, 40],
                          showland=True, landcolor="#EEF2EF", showcountries=False,
                          showcoastlines=False, showframe=False, bgcolor="rgba(0,0,0,0)")
        afficher(habiller(carte, 600))
        lecture('Plus un pays est vert foncé, plus son électricité est propre. Passez la souris sur un pays, '
                'ou choisissez-le à droite pour voir d\'où vient son électricité.')
    with droite:
        noms = list(df["nom"])
        nom = st.selectbox("Choisissez un pays", noms, index=noms.index("France"), key="choix_pays")
        html(panneau(df[df["nom"] == nom].iloc[0], len(df)))

    # --- classement + autocollant ---------------------------------------------------
    html('<h3 class="fun">Le classement</h3>')
    defaut = list(c.loc[c["affiche_par_defaut"] == "oui", "pays"])
    choisis = st.multiselect("Pays comparés", sorted(c["pays"]), default=defaut)
    gauche, droite = st.columns([2.2, 1], gap="large")
    with gauche:
        cc = c[c["pays"].isin(choisis)].sort_values("taux_co2", ascending=False)
        couleurs = [VERT if p == "France" else ORANGE if v > moyenne else SAUGE
                    for p, v in zip(cc["pays"], cc["taux_co2"], strict=True)]
        fig = go.Figure(go.Bar(
            x=cc["taux_co2"], y=cc["pays"], orientation="h", marker_color=couleurs, marker_cornerradius=8,
            text=[f"{v:.0f}" for v in cc["taux_co2"]], textposition="outside", cliponaxis=False,
            hovertemplate="%{y} : %{x:.0f} g/kWh<extra></extra>",
        ))
        fig.add_vline(x=moyenne, line_dash="dot", line_color=GRIS,
                      annotation_text=f"Moyenne UE : {moyenne:.0f}", annotation_position="top",
                      annotation_font_color=GRIS)
        fig.update_xaxes(title="g CO₂/kWh", gridcolor=TRAIT, showgrid=True)
        fig.update_yaxes(showgrid=False)
        afficher(habiller(fig, max(260, 42 * len(cc) + 80), 40))
        lecture(f'Le pointillé est la moyenne de l\'Union européenne ({moyenne:.0f} g/kWh). En orange, les pays '
                'au-dessus de la moyenne ; la France est en vert foncé. Ajoutez ou retirez des pays au-dessus.')
    with droite:
        e = evolution[(evolution["annee_choisie"] == annee) & (evolution["annee"] == annee)].set_index("role")
        if {"France", "Moins bon"} <= set(e.index):
            fois = e.loc["Moins bon", "taux_co2"] / e.loc["France", "taux_co2"]
            html(
                f'<div class="sticker-bloc"><span class="fun sticker">{fois:.0f}×</span>'
                f'<p class="titre-reflexe">Un kWh en {e.loc["Moins bon", "pays"]} émet {fois:.0f} fois plus de CO₂ '
                'qu\'un kWh français.</p></div>'
            )

    # --- évolution face au meilleur et au moins bon (suit le curseur) ----------------
    html('<h3 class="fun">Face au meilleur et au moins bon élève</h3>')
    e = evolution[evolution["annee_choisie"] == annee]
    styles = {
        "France": dict(color=VERT, width=3.5),
        "Meilleur": dict(color=SAUGE, width=2.5),
        "Moins bon": dict(color=ORANGE, width=2.5),
        "Moyenne": dict(color=GRIS, width=2, dash="dot"),
    }
    fig = go.Figure()
    for role, style in styles.items():
        s = e[e["role"] == role]
        if len(s):
            fig.add_trace(go.Scatter(x=s["annee"], y=s["taux_co2"], mode="lines+markers", name=s["pays"].iloc[0],
                                     line=style, marker=dict(size=6),
                                     hovertemplate="%{x} : %{y:.0f} g/kWh<extra>" + s["pays"].iloc[0] + "</extra>"))
    fig.add_vline(x=annee, line_dash="dot", line_color=GRIS, annotation_text=str(annee),
                  annotation_position="top")
    fig.update_yaxes(title="g CO₂/kWh", rangemode="tozero")
    fig.update_xaxes(dtick=1)
    afficher(habiller(fig, 400, 40))
    v = e[e["annee"] == annee].set_index("role")["taux_co2"]
    if {"France", "Meilleur", "Moins bon", "Moyenne"} <= set(v.index):
        lecture(f'En {annee} : France <b>{v["France"]:.0f}</b>, Suède {v["Meilleur"]:.0f}, moyenne de l\'UE '
                f'{v["Moyenne"]:.0f} et Pologne {v["Moins bon"]:.0f} g/kWh. La France et la Suède restent '
                'tout en bas, loin devant les autres ; la Pologne baisse mais part de très haut.')

    # --- sources --------------------------------------------------------------------
    html('<h3 class="fun">Pourquoi de tels écarts ?</h3>')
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
    sp = s.set_index("pays")
    if {"France", "Suède", "Pologne"} <= set(sp.index):
        lecture('Chaque barre fait 100 % de la production. '
                f'Nucléaire en France ({sp.loc["France", "nucleaire"]:.0f} %), '
                f'hydraulique et nucléaire en Suède, charbon en Pologne ({sp.loc["Pologne", "charbon"]:.0f} %) : '
                'c\'est le charbon qui fait exploser le CO₂.')
    html('<p class="source">Source : Ember, via Our World in Data.</p>')


# ---------------------------------------------------------------------------
# Mot de passe de la version bêta
# Le code ne contient pas le mot de passe, seulement son empreinte (hash SHA-256) :
# on peut calculer l'empreinte à partir du mot de passe, mais pas retrouver le mot de passe
# à partir de l'empreinte. Pour changer de mot de passe, remplacer l'empreinte par le résultat de :
#   python3 -c "import hashlib; print(hashlib.sha256('nouveau-mot-de-passe'.encode()).hexdigest())"
# ---------------------------------------------------------------------------

EMPREINTE_MOT_DE_PASSE = "a9e4bb04b2be3897aa31e459f6aad429a897e7096c3b0c71b33a3cca5456165e"


def verifier_mot_de_passe():
    if st.session_state.get("connecte"):
        return

    html('<div class="connexion">'
         '<svg class="eclair" viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>'
         '<p class="marque">Watt <span>propre</span></p>'
         '<span class="etiquette">Psst… le mot de passe ?</span>'
         '<h1 class="fun autocollant">Pas de mot de passe,<br><em class="ligne2">pas de watts</em></h1>'
         '<p class="chapeau">Entrez le mot de passe pour découvrir quand votre électricité est la plus propre.</p>'
         '</div>')
    with st.form("connexion"):
        saisi = st.text_input("Mot de passe", type="password", placeholder="••••••••")
        valider = st.form_submit_button("C'est parti", icon=":material/bolt:")
    if valider:
        empreinte = hashlib.sha256(saisi.encode()).hexdigest()       # accents compris
        if hmac.compare_digest(empreinte, EMPREINTE_MOT_DE_PASSE):       # comparaison sûre
            st.session_state["connecte"] = True
            st.rerun()
        st.error("Raté ! Ce n'est pas le bon mot de passe.")
    st.stop()


verifier_mot_de_passe()


# ---------------------------------------------------------------------------
# Navigation entre les trois pages
# ---------------------------------------------------------------------------

navigation = st.navigation(
    [st.Page(page_vous, title="Pour vous", icon=":material/bolt:", url_path="pour-vous", default=True),
     st.Page(page_france, title="La France", icon=":material/location_on:", url_path="france"),
     st.Page(page_monde, title="Le monde", icon=":material/public:", url_path="monde")],
    position="top",
)
navigation.run()
