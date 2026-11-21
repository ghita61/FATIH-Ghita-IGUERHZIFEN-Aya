import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor

from features import ROOT, FEATURES, load_data, build_features

BEST_BASELINE = {"prod": "prod_lag_1d", "conso": "conso_lag_7d"}

MODELS = {
    "RandomForest": lambda: RandomForestRegressor(
        n_estimators=200, min_samples_leaf=5, n_jobs=-1, random_state=42),
    "XGBoost": lambda: XGBRegressor(
        n_estimators=400, learning_rate=0.05, max_depth=6,
        subsample=0.8, colsample_bytree=0.8, n_jobs=-1, random_state=42),
}


def mae(y, p):
    return float(np.mean(np.abs(y - p)))


def rmse(y, p):
    return float(np.sqrt(np.mean((y - p) ** 2)))


df = build_features(load_data())
train = df.loc[:"2024-09-30"]
test = df.loc["2024-10-01":]

(ROOT / "models").mkdir(exist_ok=True)
preds = {}

for t in ["prod", "conso"]:
    X_train, y_train = train[FEATURES[t]], train[t]
    X_test, y_test = test[FEATURES[t]], test[t]

    base = test[BEST_BASELINE[t]]
    print(f"\n{t}")
    print(f"  {'baseline':13} MAE={mae(y_test, base):.3e}  RMSE={rmse(y_test, base):.3e}")

    best_name, best_mae, best_model, best_pred = None, np.inf, None, None
    for name, make in MODELS.items():
        model = make()
        model.fit(X_train, y_train)
        p = model.predict(X_test)
        if t == "prod":
            p = np.clip(p, 0, None)   # production cannot be negative
        score = mae(y_test, p)
        print(f"  {name:13} MAE={score:.3e}  RMSE={rmse(y_test, p):.3e}")
        if score < best_mae:
            best_name, best_mae, best_model, best_pred = name, score, model, p

    print("  best:", best_name)
    joblib.dump(best_model, ROOT / "models" / f"{t}_{best_name}.joblib", compress=3)
    preds[t] = best_pred

# File for the decision rules (format agreed in PROGRESS.md)
out = test[["prod", "conso", "price"]].rename(columns={"prod": "prod_real", "conso": "conso_real"})
out["prod_pred"] = preds["prod"]
out["conso_pred"] = preds["conso"]
out = out[["prod_pred", "conso_pred", "prod_real", "conso_real", "price"]]
out.index.name = "timestamp"
out.reset_index().to_parquet(ROOT / "data" / "processed" / "predictions.parquet", index=False)
print("\nsaved predictions:", out.shape)