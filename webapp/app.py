import pandas as pd
import plotly.express as px
import streamlit as st

st.title("L'électricité française est-elle de plus en plus propre ?")

donnees = pd.read_csv("data/processed/eco2mix_par_jour.csv", parse_dates=["date"])

figure = px.line(donnees, x="date", y="taux_co2_moyen",
                 labels={"date": "", "taux_co2_moyen": "g de CO₂ par kWh"})
st.plotly_chart(figure)

st.caption("Source : RTE éCO2mix")