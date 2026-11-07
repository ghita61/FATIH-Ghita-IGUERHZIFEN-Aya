"""Agent de décision : stocker ou ne pas stocker.

Règle : surplus prévu (production > consommation) -> "stocker",
sinon -> "ne pas stocker". Règle de prix optionnelle (désactivée par défaut).

Usage : python src/agent.py [chemin/vers/predictions.parquet]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STOCKER = "stocker"
NE_PAS_STOCKER = "ne pas stocker"

DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "predictions.parquet"


def decide(prod, conso, price=None, min_surplus=0.0, max_price=None):
    """Décision pour une valeur (ou un tableau / une Series) de production et de consommation.

    - surplus = prod - conso ; on stocke si surplus > min_surplus
      (min_surplus >= 0 sert de marge de sécurité, même unité que prod/conso).
    - règle de prix optionnelle : si max_price est donné et que price > max_price,
      on ne stocke pas (l'énergie se vend mieux sur le marché).

    Retourne une chaîne si les entrées sont scalaires, sinon une pd.Series / np.ndarray de chaînes.
    """
    if min_surplus < 0:
        raise ValueError("min_surplus doit être >= 0")
    prod_a = np.asarray(prod, dtype=float)
    conso_a = np.asarray(conso, dtype=float)
    store = (prod_a - conso_a) > min_surplus
    if max_price is not None:
        if price is None:
            raise ValueError("price est requis quand max_price est donné")
        store = store & ~(np.asarray(price, dtype=float) > max_price)
    out = np.where(store, STOCKER, NE_PAS_STOCKER)
    if out.ndim == 0:
        return str(out)
    if isinstance(prod, pd.Series):
        return pd.Series(out, index=prod.index)
    return out


def load_predictions(path=DEFAULT_PATH):
    df = pd.read_parquet(path)
    required = {"timestamp", "prod_pred", "conso_pred", "prod_real", "conso_real", "price"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans {path}: {sorted(missing)}")
    return df


def add_decisions(df, **kwargs):
    """Ajoute decision_pred (basée sur les prévisions) et decision_real (basée sur le réel)."""
    out = df.copy()
    out["decision_pred"] = decide(out["prod_pred"], out["conso_pred"], out["price"], **kwargs)
    out["decision_real"] = decide(out["prod_real"], out["conso_real"], out["price"], **kwargs)
    return out


def evaluate(df):
    """Compare decision_pred à decision_real (la référence)."""
    p = df["decision_pred"] == STOCKER
    r = df["decision_real"] == STOCKER
    tp, fp = int((p & r).sum()), int((p & ~r).sum())
    fn, tn = int((~p & r).sum()), int((~p & ~r).sum())
    n = len(df)
    real_surplus = (df["prod_real"] - df["conso_real"]).clip(lower=0)
    return {
        "n": n,
        "accuracy": (tp + tn) / n,
        "accuracy_always_no": (~r).mean(),  # repère : toujours "ne pas stocker"
        "precision_stocker": tp / (tp + fp) if tp + fp else float("nan"),
        "recall_stocker": tp / (tp + fn) if tp + fn else float("nan"),
        "vrais_stocker": tp,
        "faux_stocker": fp,  # on stocke alors qu'il n'y a pas de surplus réel
        "stocker_manques": fn,  # surplus réel manqué
        "vrais_ne_pas_stocker": tn,
        "energie_surplus_reel": float(real_surplus.sum()),
        "energie_surplus_capturee": float(real_surplus[p].sum()),
    }


def main(path=DEFAULT_PATH):
    df = add_decisions(load_predictions(path))
    m = evaluate(df)
    print(f"Lignes : {m['n']}")
    print(f"Accuracy : {m['accuracy']:.3f} (repère 'toujours ne pas stocker' : {m['accuracy_always_no']:.3f})")
    print(f"Précision 'stocker' : {m['precision_stocker']:.3f} | Rappel 'stocker' : {m['recall_stocker']:.3f}")
    print(f"Vrais stocker {m['vrais_stocker']} | Faux stocker {m['faux_stocker']} | "
          f"Stocker manqués {m['stocker_manques']} | Vrais ne pas stocker {m['vrais_ne_pas_stocker']}")
    if m["energie_surplus_reel"]:
        print(f"Surplus réel capturé : {m['energie_surplus_capturee'] / m['energie_surplus_reel']:.1%}")
    return df, m


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH)

