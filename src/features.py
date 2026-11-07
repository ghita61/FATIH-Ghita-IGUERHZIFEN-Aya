import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "dataset.parquet"

TARGETS = ["prod", "conso"]


def load_data():
    return pd.read_parquet(DATA)


def build_features(df):
    df = df.copy()

    # Calendar features in local Dutch time (usage follows local time, not UTC)
    local = df.index.tz_convert("Europe/Amsterdam")
    df["hour"] = local.hour + local.minute / 60
    df["weekday"] = local.weekday
    df["month"] = local.month
    df["is_weekend"] = (local.weekday >= 5).astype(int)

    # Past values: same time yesterday and same time last week
    for t in TARGETS:
        df[f"{t}_lag_1d"] = df[t].shift(96)        # 96 steps of 15 min = 1 day
        df[f"{t}_lag_7d"] = df[t].shift(96 * 7)    # 7 days

    return df.dropna()   # drops the first week, which has no lag values

FEATURES = {
    "prod": ["solar_temperature_2m", "solar_cloud_cover", "solar_wind_speed_10m",
             "solar_shortwave_radiation", "hour", "month", "prod_lag_1d", "prod_lag_7d"],
    "conso": ["conso_temperature_2m", "conso_cloud_cover", "conso_wind_speed_10m",
              "conso_shortwave_radiation", "price", "hour", "weekday", "month",
              "is_weekend", "conso_lag_1d", "conso_lag_7d"],
}