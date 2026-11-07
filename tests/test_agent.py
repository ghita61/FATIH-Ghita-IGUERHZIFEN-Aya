import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent import NE_PAS_STOCKER, STOCKER, add_decisions, decide, evaluate


def test_surplus_stocker():
    assert decide(10, 5) == STOCKER


def test_deficit_ne_pas_stocker():
    assert decide(5, 10) == NE_PAS_STOCKER


def test_egalite_ne_pas_stocker():
    assert decide(5, 5) == NE_PAS_STOCKER


def test_production_nulle():
    assert decide(0, 2.3e7) == NE_PAS_STOCKER


def test_marge_min_surplus():
    assert decide(10, 9, min_surplus=2) == NE_PAS_STOCKER
    assert decide(12, 9, min_surplus=2) == STOCKER


def test_marge_negative_refusee():
    with pytest.raises(ValueError):
        decide(10, 5, min_surplus=-1)


def test_regle_prix():
    assert decide(10, 5, price=200, max_price=150) == NE_PAS_STOCKER
    assert decide(10, 5, price=100, max_price=150) == STOCKER
    with pytest.raises(ValueError):
        decide(10, 5, max_price=150)


def test_series_garde_index():
    prod = pd.Series([10, 1, 5], index=[7, 8, 9])
    conso = pd.Series([5, 2, 5], index=[7, 8, 9])
    res = decide(prod, conso)
    assert list(res.index) == [7, 8, 9]
    assert list(res) == [STOCKER, NE_PAS_STOCKER, NE_PAS_STOCKER]


def test_evaluate():
    df = pd.DataFrame({
        "prod_pred": [10, 10, 1, 1], "conso_pred": [5, 5, 5, 5],
        "prod_real": [10, 1, 10, 1], "conso_real": [5, 5, 5, 5],
        "price": [50.0] * 4,
    })
    m = evaluate(add_decisions(df))
    assert (m["vrais_stocker"], m["faux_stocker"], m["stocker_manques"], m["vrais_ne_pas_stocker"]) == (1, 1, 1, 1)
    assert m["accuracy"] == 0.5
    assert m["precision_stocker"] == 0.5 and m["recall_stocker"] == 0.5
    assert m["energie_surplus_capturee"] == 5 and m["energie_surplus_reel"] == 10