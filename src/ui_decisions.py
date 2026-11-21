import pandas as pd
import plotly.graph_objects as go
import streamlit as st

STOCKER = "stocker"


def _is_stocker(series):
    """True where the decision is 'stocker' (works with text or booleans)."""
    if series.dtype == bool:
        return series
    return series.astype(str).str.strip().str.lower() == STOCKER


def compute_metrics(df):
    """Share of 'stocker', precision and recall of the agent vs the real decisions."""
    agent = _is_stocker(df["decision"])
    real = _is_stocker(df["decision_real"])
    tp = int((agent & real).sum())
    fp = int((agent & ~real).sum())
    fn = int((~agent & real).sum())
    n = len(df)
    return {
        "steps": n,
        "share": float(agent.mean()) if n else 0.0,
        "precision": tp / (tp + fp) if (tp + fp) else None,
        "recall": tp / (tp + fn) if (tp + fn) else None,
        "accuracy": float((agent == real).mean()) if n else None,
    }


def _fmt(x, pct=False):
    if x is None:
        return "n/a"
    return f"{x:.1%}" if pct else f"{x:.2f}"


def _timeline(df, compare):
    agent = _is_stocker(df["decision"])
    if compare:
        real = _is_stocker(df["decision_real"])
        # 0 = ne pas stocker, 1 = stocker correct, 2 = stocker à tort, 3 = surplus manqué
        code = (agent & real) * 1 + (agent & ~real) * 2 + (~agent & real) * 3
        colors = ["#c4c7c5", "#43a047", "#ef6c00", "#d93025"]
    else:
        code = agent.astype(int)
        colors = ["#c4c7c5", "#43a047"]

    grid = pd.DataFrame({
        "day": df.index.strftime("%Y-%m-%d"),
        "time": df.index.strftime("%H:%M"),
        "code": code.to_numpy(),
    }).pivot_table(index="day", columns="time", values="code", aggfunc="max")

    k = len(colors)
    scale = []
    for i, c in enumerate(colors):
        scale += [[i / k, c], [(i + 1) / k, c]]

    fig = go.Figure(go.Heatmap(
        z=grid.values, x=list(grid.columns), y=list(grid.index),
        zmin=0, zmax=k - 1, colorscale=scale, showscale=False, ygap=1,
    ))
    fig.update_layout(
        height=min(700, max(260, 14 * len(grid) + 100)),
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(type="category", tickmode="array", tickvals=list(grid.columns[::12])),
        yaxis=dict(type="category", autorange="reversed"),
    )
    return fig


def render(df):
    if df is None or df.empty:
        st.info("Aucune donnée à afficher : lancez l'agent.")
        return

    m = compute_metrics(df)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pas de temps analysés", f"{m['steps']:,}".replace(",", " "))
    c2.metric("Part de « stocker »", _fmt(m["share"], pct=True))
    c3.metric("Précision de « stocker »", _fmt(m["precision"]))
    c4.metric("Rappel de « stocker »", _fmt(m["recall"]))
    st.caption(
        "Précision : parmi les « stocker » recommandés, part où il y avait vraiment un surplus. "
        "Rappel : parmi les vrais surplus, part détectée par l'agent. "
        f"Exactitude globale : {_fmt(m['accuracy'], pct=True)}, élevée surtout parce que la "
        "plupart des pas de temps sont « ne pas stocker »."
    )

    st.subheader("Décisions de l'agent (une case = 15 minutes)")
    compare = st.checkbox("Comparer avec les décisions prises avec les valeurs réelles")
    st.plotly_chart(_timeline(df, compare))
    if compare:
        st.caption("🟩 stocker à raison · 🟧 stocker à tort · 🟥 surplus manqué · ⬜ ne pas stocker")
    else:
        st.caption("🟩 stocker · ⬜ ne pas stocker")

    st.subheader("Détail des décisions")
    only_stock = st.checkbox("Afficher seulement « stocker »", value=True)
    view = pd.DataFrame({
        "Horodatage": df.index.strftime("%d/%m %H:%M"),
        "Production prévue": df["prod_pred"].round(0).to_numpy(),
        "Consommation prévue": df["conso_pred"].round(0).to_numpy(),
        "Écart prévu (prod − conso)": (df["prod_pred"] - df["conso_pred"]).round(0).to_numpy(),
        "Décision": df["decision"].to_numpy(),
        "Prix (€/MWh)": df["price"].round(1).to_numpy(),
    })
    if only_stock:
        view = view[_is_stocker(df["decision"]).to_numpy()]
    st.dataframe(view, hide_index=True)