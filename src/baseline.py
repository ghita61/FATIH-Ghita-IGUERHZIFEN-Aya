import numpy as np
from features import load_data, build_features, TARGETS


def mae(y, p):
    return float(np.mean(np.abs(y - p)))


def rmse(y, p):
    return float(np.sqrt(np.mean((y - p) ** 2)))


df = build_features(load_data())
train = df.loc[:"2024-09-30"]
test = df.loc["2024-10-01":]
print("train:", train.shape, "test:", test.shape)

for t in TARGETS:
    y = test[t]
    for lag in ["lag_1d", "lag_7d"]:
        p = test[f"{t}_{lag}"]
        print(f"{t:6} baseline {lag}: MAE={mae(y, p):.3e}  RMSE={rmse(y, p):.3e}  MAE/mean={mae(y, p) / y.mean():.1%}")