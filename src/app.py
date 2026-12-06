"""Interface Streamlit : choix de la période, prévisions, décisions.

Lancer :  streamlit run src/app.py

Répartition :
- ce fichier (membre 2) : barre latérale, choix de la période, onglet "Prévisions" ;
- src/ui_decisions.py (membre 1) : onglet "Décisions et indicateurs", avec une fonction
  render(df) appelée d'ici. df = tableau renvoyé par run_agent() (voir "Colonnes" plus bas).

Colonnes de df : index timestamp (UTC), prod_pred, conso_pred, prod_real, conso_real,
price, decision, decision_real.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import agent
from agent import PERIOD_END, PERIOD_START

DEFAULT_START = pd.Timestamp("2024-11-04")
DEFAULT_END = pd.Timestamp("2024-11-10")
UNIT = 1e6  # on affiche les valeurs en millions d'unités relatives

# Apparence : mêmes couleurs que dans le rapport (réel en gris, prévision en couleur).
REAL_COLOR = "#80868b"
FORECAST_COLORS = {"prod_pred": "#ef6c00", "conso_pred": "#1a73e8"}
GRID_COLOR = "rgba(128, 128, 128, 0.18)"

# Styles qui fonctionnent en thème clair comme en thème sombre (fonds et bordures semi-transparents).
CSS = """
<style>
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1400px; }
#MainMenu, footer { visibility: hidden; }

h1 { font-weight: 700; letter-spacing: -0.01em; margin-bottom: 0.2rem; }
[data-testid="stCaptionContainer"] { opacity: 0.8; }

[data-testid="stSidebar"] { border-right: 1px solid rgba(128, 128, 128, 0.2); }
[data-testid="stSidebar"] h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 0.4rem; }

[data-testid="stMetric"] {
    background: rgba(128, 128, 128, 0.07);
    border: 1px solid rgba(128, 128, 128, 0.22);
    border-radius: 12px;
    padding: 14px 18px;
}
[data-testid="stMetricLabel"] { opacity: 0.75; }
[data-testid="stMetricValue"] { font-weight: 700; }

.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid rgba(128, 128, 128, 0.25); }
.stTabs [data-baseweb="tab"] { padding: 10px 20px; font-weight: 600; }

[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 12px; }
</style>
"""


def inject_style():
    st.markdown(CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner="Calcul des prévisions et des décisions...")
def load_decisions(start, end, min_surplus, max_price):
    """Appelle run_agent (mis en cache : le même choix n'est pas recalculé)."""
    return agent.run_agent(start, end, min_surplus=min_surplus, max_price=max_price)


def sidebar():
    st.sidebar.header("Paramètres")
    picked = st.sidebar.date_input(
        "Période",
        value=(DEFAULT_START.date(), DEFAULT_END.date()),
        min_value=PERIOD_START.date(),
        max_value=PERIOD_END.date(),
        help="Du 2024-10-01 au 2024-12-31 (période de test du modèle).",
    )
    # pendant que l'utilisateur choisit, date_input ne renvoie qu'une date : on attend la 2e
    start, end = (picked if isinstance(picked, (tuple, list)) and len(picked) == 2 else (None, None))
    margin = st.sidebar.slider(
        "Marge de sécurité (millions)", 0.0, 10.0, 0.0, 0.5,
        help="On ne stocke que si le surplus prévu dépasse cette marge.",
    )
    use_price = st.sidebar.checkbox("Règle de prix")
    max_price = None
    if use_price:
        max_price = st.sidebar.number_input(
            "Prix maximum (EUR/MWh)", min_value=0.0, value=150.0, step=10.0,
            help="Au-dessus de ce prix, on ne stocke pas.",
        )
    st.sidebar.divider()
    st.sidebar.caption("Données : Liander 2024 Energy Forecasting Benchmark (OpenSTEF), CC BY 4.0.")
    return start, end, margin * UNIT, max_price


def forecast_chart(df, pred, real, title):
    x = df.index
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=df[real] / UNIT, name="Réel", mode="lines",
                             line=dict(color=REAL_COLOR, width=1.6)))
    fig.add_trace(go.Scatter(x=x, y=df[pred] / UNIT, name="Prévision", mode="lines",
                             line=dict(color=FORECAST_COLORS.get(pred, "#1a73e8"), width=1.6, dash="dot")))
    fig.update_layout(title=dict(text=title, x=0, xanchor="left", font=dict(size=16)),
                      yaxis_title="millions (unités relatives)",
                      legend=dict(orientation="h", y=-0.2), margin=dict(l=10, r=10, t=50, b=10), height=330,
                      hovermode="x unified")
    fig.update_xaxes(showgrid=True, gridcolor=GRID_COLOR)
    fig.update_yaxes(showgrid=True, gridcolor=GRID_COLOR, zeroline=False)
    return fig


def tab_previsions(df):
    mae_prod = (df["prod_pred"] - df["prod_real"]).abs().mean()
    mae_conso = (df["conso_pred"] - df["conso_real"]).abs().mean()
    c1, c2, c3 = st.columns(3)
    c1.metric("Lignes (pas de 15 min)", f"{len(df):,}".replace(",", " "))
    c2.metric("Erreur moyenne production", f"{mae_prod / UNIT:.2f} M")
    c3.metric("Erreur moyenne consommation", f"{mae_conso / UNIT:.2f} M")
    with st.container(border=True):
        st.plotly_chart(forecast_chart(df, "prod_pred", "prod_real", "Production : prévision et réel"))
    with st.container(border=True):
        st.plotly_chart(forecast_chart(df, "conso_pred", "conso_real", "Consommation : prévision et réel"))


def tab_decisions(df):
    try:
        import ui_decisions
    except ImportError:
        st.info("Onglet à venir : il sera fourni par src/ui_decisions.py (fonction render(df)).")
        return
    ui_decisions.render(df)


def main():
    st.set_page_config(page_title="Smart Grid : stocker ou non", page_icon="⚡", layout="wide")
    inject_style()
    st.title("Smart Grid : faut-il stocker ?")
    st.caption("Prévision de la production solaire et de la consommation, puis décision simple : "
               "surplus prévu = stocker, sinon ne pas stocker.")
    picked = sidebar()
    start, end, margin, max_price = picked
    if start is None or end is None:
        st.warning("Choisis une date de début et une date de fin.")
        return
    df = load_decisions(str(start), str(end), margin, max_price)
    if len(df) == 0:
        st.error("Aucune prévision disponible pour cette période. Voir logs/agent.log.")
        return
    t1, t2 = st.tabs(["Prévisions", "Décisions et indicateurs"])
    with t1:
        tab_previsions(df)
    with t2:
        tab_decisions(df)


main()