"""Test de bout en bout : vrai forecast() -> règle -> API -> page Streamlit, sur une journée.

Nécessite les modèles et dataset.parquet (versionnés dans le dépôt depuis le 21 novembre).
"""
import datetime
import sys
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import agent  # noqa: E402
import api  # noqa: E402

DAY = "2024-11-06"  # un jour nuageux après un jour ensoleillé (production surestimée)


@pytest.fixture(autouse=True)
def vider_le_cache():
    import streamlit as st
    st.cache_data.clear()
    yield


@pytest.fixture(scope="module")
def resultat():
    return agent.run_agent(DAY, DAY)


def test_agent_chaine_complete(resultat):
    df = resultat
    assert len(df) == 96, "une journée = 96 pas de 15 minutes (forecast() a-t-il échoué ? voir les logs)"
    assert df[["prod_pred", "conso_pred", "prod_real", "conso_real", "price"]].notna().all().all()
    assert (df["prod_pred"] >= 0).all()
    assert set(df["decision"]) <= {agent.STOCKER, agent.NE_PAS_STOCKER}
    assert (df["decision"] == agent.decide(df["prod_pred"], df["conso_pred"], df["price"])).all()


def test_marge_reduit_les_stocker(resultat):
    avec_marge = agent.run_agent(DAY, DAY, min_surplus=5e6)
    assert (avec_marge["decision"] == agent.STOCKER).sum() <= (resultat["decision"] == agent.STOCKER).sum()


def test_api_donne_les_memes_decisions(resultat):
    r = TestClient(api.app).get("/decisions", params={"start": DAY, "end": DAY})
    assert r.status_code == 200
    body = r.json()
    assert body["n"] == len(resultat)
    assert body["n_stocker"] == int((resultat["decision"] == agent.STOCKER).sum())
    assert [d["decision"] for d in body["decisions"]] == list(resultat["decision"])


def test_page_streamlit_sur_la_meme_journee():
    jour = datetime.date.fromisoformat(DAY)
    at = AppTest.from_file(str(SRC / "app.py"), default_timeout=60).run()
    at.sidebar.date_input[0].set_value((jour, jour)).run()
    assert not at.exception
    assert [t.label for t in at.tabs] == ["Prévisions", "Décisions et indicateurs"]
    assert len(at.error) == 0