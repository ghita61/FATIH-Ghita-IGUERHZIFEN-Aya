import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent import NE_PAS_STOCKER, STOCKER, evaluate, run_agent


def fake_forecast(start, end):
    """Fausse prévision : 4 pas de 15 minutes (surplus, déficit, égalité, surplus)."""
    idx = pd.date_range("2024-11-04 12:00", periods=4, freq="15min", tz="UTC", name="timestamp")
    return pd.DataFrame({
        "prod_pred": [10.0, 1.0, 5.0, 8.0],
        "conso_pred": [5.0, 5.0, 5.0, 2.0],
        "prod_real": [10.0, 10.0, 1.0, 8.0],
        "conso_real": [5.0, 5.0, 5.0, 2.0],
        "price": [50.0, 50.0, 50.0, 50.0],
    }, index=idx)


def test_run_agent_decisions():
    res = run_agent("2024-11-04", "2024-11-04", forecast_fn=fake_forecast)
    assert list(res["decision"]) == [STOCKER, NE_PAS_STOCKER, NE_PAS_STOCKER, STOCKER]
    assert list(res["decision_real"]) == [STOCKER, STOCKER, NE_PAS_STOCKER, STOCKER]
    for c in ["prod_pred", "conso_pred", "prod_real", "conso_real", "price"]:
        assert c in res.columns


def test_run_agent_evaluate_compatible():
    res = run_agent("2024-11-04", "2024-11-04", forecast_fn=fake_forecast)
    m = evaluate(res)
    assert m["n"] == 4 and m["accuracy"] == 0.75


def test_prevision_manquante_ne_pas_stocker():
    def f(start, end):
        df = fake_forecast(start, end)
        df.loc[df.index[0], "prod_pred"] = np.nan
        df.loc[df.index[3], "conso_pred"] = np.nan
        return df
    res = run_agent("2024-11-04", "2024-11-04", forecast_fn=f)
    assert res["decision"].iloc[0] == NE_PAS_STOCKER
    assert res["decision"].iloc[3] == NE_PAS_STOCKER


def test_forecast_en_erreur_ne_plante_pas(caplog):
    def f(start, end):
        raise RuntimeError("modèle introuvable")
    with caplog.at_level(logging.ERROR, logger="agent"):
        res = run_agent("2024-11-04", "2024-11-04", forecast_fn=f)
    assert len(res) == 0 and "decision" in res.columns
    assert any("forecast" in r.message for r in caplog.records)


def test_forecast_vide(caplog):
    with caplog.at_level(logging.ERROR, logger="agent"):
        res = run_agent("2024-11-04", "2024-11-04", forecast_fn=lambda s, e: fake_forecast(s, e).iloc[0:0])
    assert len(res) == 0


def test_colonnes_manquantes(caplog):
    with caplog.at_level(logging.ERROR, logger="agent"):
        res = run_agent("2024-11-04", "2024-11-04", forecast_fn=lambda s, e: fake_forecast(s, e).drop(columns="price"))
    assert len(res) == 0
    assert any("manquantes" in r.message for r in caplog.records)


@pytest.mark.parametrize("start,end", [
    ("2024-09-30", "2024-10-05"),   # avant la période de test
    ("2024-12-01", "2025-01-02"),   # après la période de test
    ("2024-11-10", "2024-11-04"),   # start après end
])
def test_periode_invalide(start, end):
    with pytest.raises(ValueError):
        run_agent(start, end, forecast_fn=fake_forecast)


def test_log_ecrit(caplog):
    with caplog.at_level(logging.INFO, logger="agent"):
        run_agent("2024-11-04", "2024-11-04", forecast_fn=fake_forecast)
    text = " ".join(r.message for r in caplog.records)
    assert "stocker" in text and "identiques" in text


def test_chaine_complete_vraie_prevision():
    """Test de bout en bout avec le vrai forecast() (nécessite les modèles et dataset.parquet)."""
    try:
        from forecast import forecast  # noqa: F401
        res = run_agent("2024-11-04", "2024-11-04")
    except Exception as e:  # modèles absents chez celui qui lance les tests
        pytest.skip(f"chaîne complète non disponible : {e}")
    if len(res) == 0:
        pytest.skip("forecast() n'a rien renvoyé (modèles absents ?)")
    assert set(res["decision"]) <= {STOCKER, NE_PAS_STOCKER}
    assert len(res) == 96  # une journée de 15 minutes
