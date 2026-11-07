import logging
import pandas as pd
import joblib

from features import ROOT, FEATURES, load_data, build_features

log = logging.getLogger(__name__)

# If a model fails, copy the same time yesterday / last week instead
BASELINE = {"prod": "prod_lag_1d", "conso": "conso_lag_7d"}


def _load_model(target):
    files = list((ROOT / "models").glob(f"{target}_*.joblib"))
    if not files:
        raise FileNotFoundError(f"no saved model for {target}")
    return joblib.load(files[0])


def forecast(start, end):
    """Forecasts between two dates, for example forecast("2024-11-04", "2024-11-10")."""
    if pd.Timestamp(start, tz="UTC") < pd.Timestamp("2024-10-01", tz="UTC"):
        log.warning("start is before the test period: the models saw this data in training")

    df = build_features(load_data()).loc[start:end]
    out = df[["prod", "conso", "price"]].rename(
        columns={"prod": "prod_real", "conso": "conso_real"})

    for target in ["prod", "conso"]:
        try:
            pred = _load_model(target).predict(df[FEATURES[target]])
        except Exception as e:
            log.warning("model for %s failed (%s), using the baseline", target, e)
            pred = df[BASELINE[target]].to_numpy()
        if target == "prod":
            pred = pred.clip(min=0)      # production cannot be negative
        out[f"{target}_pred"] = pred

    return out[["prod_pred", "conso_pred", "prod_real", "conso_real", "price"]]


if __name__ == "__main__":
    print(forecast("2024-11-04", "2024-11-10").head())