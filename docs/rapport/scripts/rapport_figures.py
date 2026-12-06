"""Produit les figures et le tableau du rapport a partir des vraies decisions de l'agent.

Usage (depuis la racine du depot, environnement active) :
    python docs/rapport/scripts/rapport_figures.py

Sortie, dans docs/rapport/ :
    figures/prevision-semaine.pdf   courbes reel / prevu, 4 au 10 novembre 2024
    figures/matrice-decisions.pdf   matrice de confusion des decisions
    tables/extrait-test.tex         dix cas du jeu de test (annexe)

Option : --input fichier.parquet pour lire un tableau deja calcule
(colonnes prod_pred, conso_pred, prod_real, conso_real, price, decision, decision_real).
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAPPORT = Path(__file__).resolve().parents[1]
RACINE = Path(__file__).resolve().parents[3]
START, END = "2024-10-01", "2024-12-31"

ap = argparse.ArgumentParser()
ap.add_argument("--input", help="tableau deja calcule (parquet)")
args = ap.parse_args()

if args.input:
    df = pd.read_parquet(args.input)
else:
    sys.path.insert(0, str(RACINE))
    sys.path.insert(0, str(RACINE / "src"))
    try:
        from src.agent import run_agent
    except ImportError:
        from agent import run_agent
    df = run_agent(START, END)

df = df.copy()
df.index = pd.DatetimeIndex(df.index)
if df.index.tz is None:
    df.index = df.index.tz_localize("UTC")
need = ["prod_pred", "conso_pred", "prod_real", "conso_real", "decision", "decision_real"]
missing = [c for c in need if c not in df.columns]
if missing:
    sys.exit(f"Colonnes manquantes : {missing}")

(RAPPORT / "figures").mkdir(exist_ok=True)
(RAPPORT / "tables").mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})

pred_s = df["decision"].eq("stocker")
ref_s = df["decision_real"].eq("stocker")
tp, fp = int((pred_s & ref_s).sum()), int((pred_s & ~ref_s).sum())
fn, tn = int((~pred_s & ref_s).sum()), int((~pred_s & ~ref_s).sum())
n = len(df)
print(f"pas={n} stocker={int(pred_s.sum())} TP={tp} FP={fp} FN={fn} TN={tn}")
print(f"exactitude={(tp + tn) / n:.3f} precision={tp / max(tp + fp, 1):.3f} rappel={tp / max(tp + fn, 1):.3f}")

# --- Figure 1 : une semaine reel / prevu
sem = df.loc["2024-11-04":"2024-11-10 23:59"]
fig, axes = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
for ax, cible, coul, titre in [(axes[0], "prod", "#ef6c00", "Production"),
                               (axes[1], "conso", "#1a73e8", "Consommation")]:
    ax.plot(sem.index, sem[f"{cible}_real"] / 1e6, color="#5f6368", lw=1.2, label="réel")
    ax.plot(sem.index, sem[f"{cible}_pred"] / 1e6, color=coul, lw=1.2, label="prévu")
    ax.set_ylabel(titre + r" ($10^6$)")
    ax.legend(loc="upper right", ncol=2)
axes[1].tick_params(axis="x", rotation=30)
fig.tight_layout()
fig.savefig(RAPPORT / "figures" / "prevision-semaine.pdf")
plt.close(fig)

# --- Figure 2 : matrice de confusion (lignes = reference, colonnes = agent)
mat = np.array([[tp, fn], [fp, tn]])
fig, ax = plt.subplots(figsize=(4.2, 3.6))
ax.imshow(mat, cmap="Blues")
ax.grid(False)
ax.set_xticks([0, 1], ["stocker", "ne pas stocker"])
ax.set_yticks([0, 1], ["stocker", "ne pas stocker"], rotation=90, va="center")
ax.set_xlabel("décision de l'agent")
ax.set_ylabel("décision de référence")
for i in range(2):
    for j in range(2):
        ax.text(j, i, f"{mat[i, j]:,}".replace(",", " "), ha="center", va="center",
                color="white" if mat[i, j] > mat.max() / 2 else "black", fontsize=11)
fig.tight_layout()
fig.savefig(RAPPORT / "figures" / "matrice-decisions.pdf")
plt.close(fig)

# --- Tableau : dix cas representatifs (4 TP, 3 FP, 2 FN, 1 TN de nuit)
loc = df.index.tz_convert("Europe/Amsterdam")
df["surplus"] = df["prod_pred"] - df["conso_pred"]
df["erreur_prod"] = (df["prod_pred"] - df["prod_real"]).abs()


def pick(mask, k, key, asc=False):
    sub = df[mask].sort_values(key, ascending=asc)
    if len(sub) == 0:
        return sub
    pos = np.linspace(0, len(sub) - 1, num=min(k, len(sub))).round().astype(int)
    return sub.iloc[pos]


nuit = pd.Series(loc.hour < 5, index=df.index)
parts = [
    pick(pred_s & ref_s, 4, "surplus"),
    pick(pred_s & ~ref_s, 3, "erreur_prod", asc=False),
    pick(~pred_s & ref_s, 2, "surplus", asc=False),
    pick(~pred_s & ~ref_s & nuit, 1, "surplus"),
]
cas = pd.concat(parts).sort_index()


def fmt(x):
    return f"{x / 1e6:.1f}".replace(".", "{,}")


lignes = []
for ts, r in cas.iterrows():
    t = ts.tz_convert("Europe/Amsterdam").strftime("%d/%m %H:%M")
    ok = "oui" if r["decision"] == r["decision_real"] else "non"
    lignes.append(f"{t} & ${fmt(r['prod_pred'])}$ & ${fmt(r['prod_real'])}$ & ${fmt(r['conso_pred'])}$ & "
                  f"${fmt(r['conso_real'])}$ & {r['decision_real']} & {r['decision']} & {ok} \\\\")
tex = ("\\small\n\\begin{tabular}{lrrrrllc}\n\\toprule\n"
       "\\textbf{Instant} & \\textbf{Prod. prév.} & \\textbf{Prod. réelle} & \\textbf{Conso. prév.} & "
       "\\textbf{Conso. réelle} & \\textbf{Attendue} & \\textbf{Obtenue} & \\textbf{Juste} \\\\\n\\midrule\n"
       + "\n".join(lignes) + "\n\\bottomrule\n\\end{tabular}\n")
(RAPPORT / "tables" / "extrait-test.tex").write_text(tex, encoding="utf-8")
print("ecrit : figures/prevision-semaine.pdf, figures/matrice-decisions.pdf, tables/extrait-test.tex")
