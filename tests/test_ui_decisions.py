import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import ui_decisions as ui


def _df(decision, real):
    idx = pd.date_range("2024-11-04", periods=len(decision), freq="15min", tz="UTC")
    return pd.DataFrame({"decision": decision, "decision_real": real}, index=idx)


def test_compute_metrics_simple_case():
    df = _df(["stocker", "stocker", "ne pas stocker", "ne pas stocker"],
             ["stocker", "ne pas stocker", "stocker", "ne pas stocker"])
    m = ui.compute_metrics(df)
    assert m["steps"] == 4
    assert m["share"] == 0.5
    assert m["precision"] == 0.5
    assert m["recall"] == 0.5
    assert m["accuracy"] == 0.5


def test_compute_metrics_without_stocker_does_not_crash():
    df = _df(["ne pas stocker"] * 3, ["ne pas stocker"] * 3)
    m = ui.compute_metrics(df)
    assert m["precision"] is None
    assert m["recall"] is None
    assert m["share"] == 0