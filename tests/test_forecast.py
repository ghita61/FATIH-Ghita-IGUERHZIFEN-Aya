import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import forecast as fc

COLUMNS = ["prod_pred", "conso_pred", "prod_real", "conso_real", "price"]


def test_forecast_returns_expected_columns():
    out = fc.forecast("2024-11-04", "2024-11-05")
    assert list(out.columns) == COLUMNS
    assert len(out) > 0
    assert out["prod_pred"].min() >= 0        # production is never negative


def test_forecast_falls_back_to_baseline_when_model_fails(monkeypatch):
    def broken(target):
        raise FileNotFoundError("no model")

    monkeypatch.setattr(fc, "_load_model", broken)   # simulate a missing model
    out = fc.forecast("2024-11-04", "2024-11-05")
    assert list(out.columns) == COLUMNS
    assert out["conso_pred"].notna().all()