import sys
from pathlib import Path

import pandas as pd
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import agent  # noqa: E402
import api  # noqa: E402

client = TestClient(api.app)


def fake_forecast(start, end):
    idx = pd.date_range("2024-11-04 12:00", periods=4, freq="15min", tz="UTC", name="timestamp")
    return pd.DataFrame({
        "prod_pred": [10.0, 1.0, 5.0, 8.0], "conso_pred": [5.0, 5.0, 5.0, 2.0],
        "prod_real": [10.0, 10.0, 1.0, 8.0], "conso_real": [5.0, 5.0, 5.0, 2.0],
        "price": [50.0] * 4,
    }, index=idx)


@pytest.fixture
def faux_agent(monkeypatch):
    real = agent.run_agent
    monkeypatch.setattr(agent, "run_agent", lambda s, e, **kw: real(s, e, forecast_fn=fake_forecast, **kw))


def test_decisions_ok(faux_agent):
    r = client.get("/decisions", params={"start": "2024-11-04", "end": "2024-11-04"})
    assert r.status_code == 200
    body = r.json()
    assert body["n"] == 4 and body["n_stocker"] == 2 and body["part_stocker"] == 0.5
    assert body["decisions"][0]["decision"] == "stocker"
    assert body["decisions"][1]["decision"] == "ne pas stocker"
    assert "timestamp" in body["decisions"][0]


def test_periode_invalide_400(faux_agent):
    r = client.get("/decisions", params={"start": "2023-01-01", "end": "2023-01-05"})
    assert r.status_code == 400


def test_parametre_manquant_422():
    assert client.get("/decisions").status_code == 422


def test_aucune_prevision_503(monkeypatch):
    monkeypatch.setattr(agent, "run_agent", lambda s, e, **kw: pd.DataFrame())
    r = client.get("/decisions", params={"start": "2024-11-04", "end": "2024-11-04"})
    assert r.status_code == 503


def test_marge(faux_agent):
    r = client.get("/decisions", params={"start": "2024-11-04", "end": "2024-11-04", "min_surplus": 6})
    assert r.json()["n_stocker"] == 0  # surplus de 5 et 6 : pas au-dessus de 6