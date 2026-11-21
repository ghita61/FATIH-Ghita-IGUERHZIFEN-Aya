import sys
from pathlib import Path

import pandas as pd
import pytest

pytest.importorskip("streamlit")
pytest.importorskip("plotly")
from streamlit.testing.v1 import AppTest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import agent  # noqa: E402

APP = str(SRC / "app.py")


@pytest.fixture(autouse=True)
def vider_le_cache():
    import streamlit as st
    st.cache_data.clear()
    yield


def fake_forecast(start, end):
    idx = pd.date_range("2024-11-04", periods=96, freq="15min", tz="UTC", name="timestamp")
    return pd.DataFrame({
        "prod_pred": [10.0e6] * 48 + [0.0] * 48, "conso_pred": [5.0e6] * 96,
        "prod_real": [8.0e6] * 48 + [0.0] * 48, "conso_real": [5.0e6] * 96,
        "price": [50.0] * 96,
    }, index=idx)


def test_app_affiche_les_onglets(monkeypatch):
    real = agent.run_agent
    monkeypatch.setattr(agent, "run_agent", lambda s, e, **kw: real(s, e, forecast_fn=fake_forecast, **kw))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert [t.label for t in at.tabs] == ["Prévisions", "Décisions et indicateurs"]


def test_app_erreur_si_aucune_prevision(monkeypatch):
    monkeypatch.setattr(agent, "run_agent", lambda s, e, **kw: pd.DataFrame())
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert len(at.error) == 1