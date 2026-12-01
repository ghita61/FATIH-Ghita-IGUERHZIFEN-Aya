# Fiche de suivi, semaine 3

Projet : Agent de gestion de réseau électrique (smart grid), équipe de 2 étudiants.
Jalon prévu : **MVP complet, Docker et CI au vert**. Statut : **atteint**.

## 1. Rappel des objectifs de la semaine

Tâches T12 à T15 du pipeline : interface Streamlit, Docker et GitHub Actions, tests de bout en bout et nettoyage du dépôt.

## 2. Tâches réalisées

| ID | Tâche | Responsable | Statut | Preuve dans le dépôt |
| --- | --- | --- | --- | --- |
| T12 | Streamlit : période et courbes (écrans 1 et 2) | Aya | Terminée | `src/app.py` (barre latérale, période, onglet « Prévisions ») |
| T13 | Streamlit : décisions et indicateurs (écran 3) | Ghita | Terminée | `src/ui_decisions.py`, `tests/test_ui_decisions.py` |
| T14 | Docker et GitHub Actions | Ghita | Terminée | `Dockerfile`, `.dockerignore`, `.github/workflows/tests.yml` |
| T15 | Tests de bout en bout et nettoyage du dépôt | Aya (nettoyage : Ghita) | Terminée | `__pycache__` retiré du dépôt, tests de la chaîne complète |

Livrable ajouté : notebook `notebooks/02_random_forest_dataset.ipynb` demandé par le professeur (chargement, exploration avec graphiques, apprentissage d'un algorithme de la liste : la forêt aléatoire en régression), terminé cette semaine.

## 3. Ce que fait le MVP

- **Onglet « Prévisions » :** erreurs moyennes et courbes prévu contre réel pour la production et la consommation, sur la période choisie.
- **Onglet « Décisions et indicateurs » :** quatre indicateurs (pas analysés, part de « stocker », précision, rappel), chronologie des décisions sous forme de carte jour par heure avec comparaison aux décisions prises sur les valeurs réelles, tableau filtré sur « stocker ».
- **API :** `GET /decisions?start=&end=` renvoie prévisions et décisions en JSON (erreur 400 si la période est invalide, 503 si aucune prévision).
- **Règle de décision :** surplus prévu supérieur à un seuil : « stocker » ; sinon « ne pas stocker » ; règle optionnelle sur le prix.

## 4. Décisions prises

- Les modèles sont compressés (`joblib`, `compress=3`, sans perte) et suivis dans Git avec `data/processed/dataset.parquet`. Un clone neuf fonctionne sans réentraîner. Entraîner au démarrage a été rejeté : trop lent et risqué sur un hébergeur gratuit.
- Image Docker `python:3.11-slim` avec `libgomp1`, nécessaire à XGBoost sous Linux. Port 8501.
- GitHub Actions : Python 3.11, installation de `requirements.txt`, `pytest -q` à chaque push et à chaque pull request.
- La précision globale est gonflée par le déséquilibre des classes (environ 93 % de « ne pas stocker »). L'interface affiche donc aussi la précision et le rappel de « stocker », avec une note explicative.

## 5. Difficultés et solutions

| Difficulté | Solution |
| --- | --- |
| Les modèles pesaient 75 Mo et 44 Mo, trop pour le dépôt | Compression sans perte (mêmes prédictions) |
| Fichiers `__pycache__` poussés par erreur | Retirés du suivi Git et ajoutés à `.gitignore` |
| La liste de paquets du notebook et de l'application doit fonctionner sur Linux (Docker, CI) | `libgomp1` ajouté à l'image, liste de paquets sans versions |

## 6. Qualité

31 tests (règles, `run_agent`, `forecast`, application, API, indicateurs), le workflow passe au vert sur GitHub. Membre A a ensuite lancé le test de la chaîne complète (données, prévision, décision, application, API) et la vérification d'un clone neuf.

## 7. Prévu pour la semaine 4

Déploiement, tableau de résultats, analyse des limites, rapport, README, mise à jour de la fiche de cadrage, présentation et démonstration.

