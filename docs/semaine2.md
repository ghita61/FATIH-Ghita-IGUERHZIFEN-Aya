# Fiche de suivi, semaine 2

Projet : Agent de gestion de réseau électrique (smart grid), équipe de 2 étudiants.
Jalon prévu : **agent exposé par l'API, premiers tests**. Statut : **atteint**.

## 1. Rappel des objectifs de la semaine

Tâches T7 à T11 du pipeline : modèles de prévision, fonction `forecast`, `run_agent`, évaluation des décisions, API.

## 2. Tâches réalisées

| ID | Tâche | Responsable | Statut | Preuve dans le dépôt |
| --- | --- | --- | --- | --- |
| T7 | Modèles Random Forest et XGBoost (production, consommation) | Ghita | Terminée | `src/train.py`, `models/*.joblib` |
| T8 | `forecast(start, end)` avec repli sur la référence | Ghita | Terminée | `src/forecast.py`, `tests/test_forecast.py` |
| T9 | `run_agent(start, end)` avec journal et décision par défaut | Aya | Terminée | `src/agent.py`, `tests/test_run_agent.py`, `logs/agent.log` |
| T10 | Évaluation des décisions | Aya | Terminée | `python src/agent.py` : exactitude, précision, rappel |
| T11 | API FastAPI `GET /decisions` | Aya | Terminée | `src/api.py`, `tests/test_api.py` |

## 3. Résultats mesurés

Période de test : du 1er octobre au 31 décembre 2024, soit 8 832 pas de 15 minutes. Les modèles sont entraînés sur 25 632 lignes (8 janvier au 30 septembre).

| Cible | Référence (meilleure) | MAE référence | MAE Random Forest | RMSE référence | RMSE Random Forest |
| --- | --- | --- | --- | --- | --- |
| Production | même heure la veille | 2,77e6 | 1,80e6 | 7,48e6 | 4,88e6 |
| Consommation | même heure la semaine précédente | 1,92e6 | 1,35e6 | 2,67e6 | 1,96e6 |

La forêt aléatoire bat XGBoost et les références sur les deux cibles (environ 35 % d'erreur en moins pour la production et 30 % pour la consommation).

Décisions de l'agent sur les 8 832 pas : 604 « stocker », exactitude 0,971, précision de « stocker » 0,728, rappel 0,821.

## 4. Décisions prises

- Random Forest retenu : 200 arbres, `min_samples_leaf=5`. Prévisions de production ramenées à 0 si elles sont négatives.
- L'agent est limité à la période de test, car les modèles ont déjà vu les données plus anciennes à l'entraînement.
- Pas de mémoire à long terme : l'agent n'utilise que le passé récent (valeurs de la veille et de la semaine précédente) et son journal.
- Interface entre le modèle et les règles : `forecast()` renvoie 5 colonnes (`prod_pred`, `conso_pred`, `prod_real`, `conso_real`, `price`).

## 5. Difficultés et solutions

| Difficulté | Solution |
| --- | --- |
| La production est surestimée les jours nuageux qui suivent un jour ensoleillé (par exemple le 6 novembre 2024 dans les données : environ 44e6 prévus contre 6e6 réels) | Hypothèse testée : retirer les valeurs de la veille. Résultat pire (MAE de 1,80e6 à 3,17e6), donc elles sont conservées. Limite retenue pour le rapport |
| `requirements.txt` généré avec `pip freeze` ne s'installait pas sur la machine de Membre A (versions de Python différentes, paquets propres à Windows) | Liste de paquets sans versions |

## 6. Qualité

22 tests passent (règles, `run_agent`, `forecast`, chaîne complète avec la vraie fonction `forecast()`). Les journaux de l'agent s'écrivent dans `logs/agent.log`.

## 7. Prévu pour la semaine 3

Interface Streamlit (courbes, puis décisions et indicateurs), Docker, GitHub Actions, tests de bout en bout et nettoyage du dépôt.

