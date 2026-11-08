"""Agent de décision : stocker ou ne pas stocker.

Règle : surplus prévu (production > consommation) -> "stocker",
sinon -> "ne pas stocker". Règle de prix optionnelle (désactivée par défaut).

Usage :
  python src/agent.py [start end]        -> run_agent via forecast() (modèles requis)
  python src/agent.py --parquet [chemin] -> évaluation directe de predictions.parquet
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STOCKER = "stocker"
NE_PAS_STOCKER = "ne pas stocker"

PERIOD_START = pd.Timestamp("2024-10-01")
PERIOD_END = pd.Timestamp("2024-12-31")
FORECAST_COLUMNS = ["prod_pred", "conso_pred", "prod_real", "conso_real", "price"]

logger = logging.getLogger("agent")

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
    # un NaN (prévision absente) donne False : on ne stocke pas
    with np.errstate(invalid="ignore"):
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
    if "timestamp" not in df.columns:  # train.py peut enregistrer timestamp comme index
        df = df.reset_index().rename(columns={df.index.name or "index": "timestamp"})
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
    pred_col = "decision_pred" if "decision_pred" in df.columns else "decision"
    p = df[pred_col] == STOCKER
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


def _empty_result():
    cols = FORECAST_COLUMNS + ["decision", "decision_real"]
    return pd.DataFrame(columns=cols)


def run_agent(start, end, min_surplus=0.0, max_price=None, forecast_fn=None):
    """Point d'entrée de l'agent : prévision -> règles -> tableau de décisions + log.

    - start, end : bornes de la période, dans 2024-10-01 .. 2024-12-31 (période de test).
    - forecast_fn : fonction forecast(start, end) (par défaut celle de src/forecast.py).
    Retourne un DataFrame avec les colonnes de forecast() + decision (prévu)
    + decision_real (décision avec les valeurs réelles, pour l'évaluation).
    S'il n'y a aucune prévision, la décision est "ne pas stocker".
    """
    start_ts, end_ts = pd.Timestamp(start), pd.Timestamp(end)
    if start_ts > end_ts:
        raise ValueError(f"start ({start}) doit être avant end ({end})")
    if start_ts < PERIOD_START or end_ts > PERIOD_END:
        raise ValueError(
            f"Période autorisée : {PERIOD_START.date()} à {PERIOD_END.date()} "
            "(les modèles ont vu les données d'avant pendant l'entraînement)"
        )
    logger.info("Agent lancé pour %s -> %s (min_surplus=%s, max_price=%s)", start, end, min_surplus, max_price)

    try:
        if forecast_fn is None:
            from forecast import forecast as forecast_fn  # import tardif : le reste marche sans modèles
        df = forecast_fn(start, end)
    except Exception:
        logger.exception("Échec de forecast(%s, %s) : aucune prévision, décision = 'ne pas stocker'", start, end)
        return _empty_result()

    if df is None or len(df) == 0:
        logger.error("forecast() n'a renvoyé aucune ligne pour %s -> %s", start, end)
        return _empty_result()

    missing = [c for c in FORECAST_COLUMNS if c not in df.columns]
    if missing:
        logger.error("Colonnes manquantes dans la prévision : %s", missing)
        return _empty_result()

    out = df.copy()
    n_missing = int(out[["prod_pred", "conso_pred"]].isna().any(axis=1).sum())
    if n_missing:
        logger.warning("%d lignes sans prévision : décision = 'ne pas stocker'", n_missing)

    out["decision"] = decide(out["prod_pred"], out["conso_pred"], out["price"],
                             min_surplus=min_surplus, max_price=max_price)
    out["decision_real"] = decide(out["prod_real"], out["conso_real"], out["price"],
                                  min_surplus=min_surplus, max_price=max_price)

    n_stock = int((out["decision"] == STOCKER).sum())
    match = float((out["decision"] == out["decision_real"]).mean())
    logger.info("%d lignes : %d 'stocker', %d 'ne pas stocker'", len(out), n_stock, len(out) - n_stock)
    logger.info("Décisions identiques à celles prises avec le réel : %.1f%%", 100 * match)
    return out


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


def setup_logging():
    log_dir = Path(__file__).resolve().parents[1] / "logs"
    log_dir.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(log_dir / "agent.log", encoding="utf-8")],
    )


if __name__ == "__main__":
    setup_logging()
    if len(sys.argv) > 1 and sys.argv[1] == "--parquet":
        main(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_PATH)  # ancienne version : lit predictions.parquet
    else:
        start = sys.argv[1] if len(sys.argv) > 1 else "2024-10-01"
        end = sys.argv[2] if len(sys.argv) > 2 else "2024-12-31"
        res = run_agent(start, end)
        if len(res):
            m = evaluate(res)
            print(f"Lignes : {m['n']} | Accuracy : {m['accuracy']:.3f} | "
                  f"Précision stocker : {m['precision_stocker']:.3f} | Rappel stocker : {m['recall_stocker']:.3f}")
        else:
            print("Aucune prévision : voir logs/agent.log")
