# Livrable 4 : pipeline des tâches prévues

Consolidateur : IGUERHZIFEN Aya   Relecteur : FATIH Ghita   Fichier : `docs/semaine1/4-pipeline.md`



## 4.1 Liste des tâches

| ID | Tâche | Fonctionnalité | Responsable | Dépend de | Semaine | Terminée quand ? (critère vérifiable) |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Dépôt GitHub, branches et environnement (1 j) | Transversal | les deux | | 1 | Les deux membres ont cloné le dépôt, créé leur environnement et lancé `python -c "import pandas, sklearn"` sans erreur |
| T2 | Récupération et préparation des données Liander (2 j) | F1 | Ghita | T1 | 1 | `data/processed/dataset.parquet` créé (35 136 lignes, 11 colonnes, aucune valeur manquante) et échantillon d'une semaine dans `data/sample/` |
| T3 | Prévision de référence et variables (1 j) | F1 | Ghita | T2 | 1 | MAE et RMSE de la référence (même heure la veille et la semaine précédente) calculées sur le test du 2024-10-01 au 2024-12-31 |
| T4 | Règles de décision stocker / ne pas stocker (2 j) | F2 | Aya | T1 | 1 | La fonction de décision (surplus minimum et prix maximum en option) existe et ses tests unitaires passent |
| T5 | Rédaction des livrables 1 et 3 (2 j) | Transversal | les deux | T1 | 1 | Pull requests ouvertes et approuvées par le relecteur |
| T6 | Rédaction des livrables 2 et 4 (2 j) | Transversal | les deux | T2, T3 | 1 | Pull requests ouvertes et approuvées par le relecteur |
| T7 | Modèles Random Forest et XGBoost pour production et consommation (2 j) | F1 | Ghita | T3 | 2 | Les modèles retenus ont une MAE et une RMSE inférieures à la référence sur le test ; modèles sauvegardés dans `models/` |
| T8 | Fonction `forecast(start, end)` avec repli sur la référence (1 j) | F1 | Ghita | T7 | 2 | `forecast` renvoie 5 colonnes (`prod_pred`, `conso_pred`, `prod_real`, `conso_real`, `price`) et un test vérifie le repli quand un modèle manque |
| T9 | `run_agent(start, end)` avec journal et décision par défaut (2 j) | F2 | Aya | T4, T8 | 2 | `run_agent` renvoie le tableau avec une colonne `decision`, répond « ne pas stocker » sans prévision, écrit `logs/agent.log` ; le test de bout en bout passe |
| T10 | Évaluation des décisions (1 j) | F2 | les deux | T9 | 2 | Exactitude, précision et rappel de « stocker » calculés sur les 8 832 pas du test |
| T11 | API FastAPI `GET /decisions` (1 j) | F3 | les deux | T9 | 2 | `/decisions?start=...&end=...` renvoie prévisions et décisions en JSON ; un test d'API passe |
| T12 | Interface Streamlit : période et courbes (2 j) | F3 | les deux | T11 | 3 | Les écrans 1 et 2 de la maquette s'affichent pour une période choisie |
| T13 | Interface Streamlit : décisions et indicateurs (2 j) | F3 | les deux | T10, T12 | 3 | L'écran 3 affiche la chronologie des décisions, la part de « stocker », la précision et le rappel |
| T14 | Docker et GitHub Actions (2 j) | Transversal | ? | T11 | 3 | `docker build` et `docker run` démarrent l'application ; le workflow lance `pytest` et passe au vert sur la branche principale |
| T15 | Tests de bout en bout et nettoyage du dépôt (1 j) | Transversal | ? | T12, T13 | 3 | `pytest` passe ; plus de fichiers `__pycache__` dans le dépôt ; `requirements.txt` s'installe sur les deux machines |
| T16 | Résultats mesurés et analyse des limites (2 j) | Transversal | ? | T13, T14 | 4 | Tableau de résultats (MAE, RMSE, précision, rappel) et analyse de la surestimation les jours nuageux dans le rapport |
| T17 | Déploiement de l'application (2 j) | Transversal | ? | T14, T15 | 4 | Application accessible par une adresse web ou lancée par une commande documentée dans le README |
| T18 | Rapport final et README (2 j) | Transversal | ? | T16 | 4 | Rapport et README relus par les deux membres |
| T19 | Présentation et démonstration (2 j) | Transversal | ? | T16, T17 | 4 | Démonstration répétée une fois de bout en bout sans erreur |

## 4.2 Jalons hebdomadaires

| Semaine | Jalon démontrable | Tâches qui y mènent |
| --- | --- | --- |
| 1 | Dossier de lancement fusionné, prototype en script | T1 à T6 : données prêtes, référence calculée, règles de décision écrites |
| 2 | Agent exposé par l'API, premiers tests | T7 à T11 : modèles, `forecast`, `run_agent`, évaluation, API |
| 3 | MVP complet, Docker et CI au vert | T12 à T15 : interface, Docker, GitHub Actions, tests de bout en bout |
| 4 | Résultats mesurés, code gelé, soutenance | T16 à T19 : résultats, déploiement, rapport, présentation |

## 4.3 Vue chronologique

```mermaid
gantt
    dateFormat YYYY-MM-DD
    title Pipeline du projet Smart Grid
    section Semaine 1
    T1 Dépôt et environnement        :t1, 2026-11-09, 1d
    T2 Données Liander               :t2, 2026-11-10, 2d
    T3 Référence de prévision        :t3, 2026-11-12, 1d
    T4 Règles de décision            :t4, 2026-11-10, 2d
    T5 Livrables 1 et 3              :t5, 2026-11-12, 2d
    T6 Livrables 2 et 4              :t6, 2026-11-13, 2d
    section Semaine 2
    T7 Modèles RF et XGBoost         :t7, 2026-11-16, 2d
    T8 Fonction forecast             :t8, 2026-11-18, 1d
    T9 run_agent et journal          :t9, 2026-11-19, 2d
    T10 Évaluation des décisions     :t10, 2026-11-21, 1d
    T11 API FastAPI                  :t11, 2026-11-22, 1d
    section Semaine 3
    T12 Streamlit courbes            :t12, 2026-11-23, 2d
    T14 Docker et CI                 :t14, 2026-11-23, 2d
    T13 Streamlit décisions          :t13, 2026-11-25, 2d
    T15 Tests et nettoyage           :t15, 2026-11-27, 1d
    section Semaine 4
    T16 Résultats et limites         :t16, 2026-11-30, 2d
    T17 Déploiement                  :t17, 2026-11-30, 2d
    T18 Rapport et README            :t18, 2026-12-02, 2d
    T19 Présentation et démo         :t19, 2026-12-02, 2d
```

## 4.4 Chemin critique et charge

- Chaîne de tâches dont le moindre retard décale la soutenance : T2, T3, T7, T8, T9, T11, T12, T13, T15, T17, T19.
- Charge par membre (jours de tâches) : Membre A 16 jours (T1, T4, T5, T9, T10, T11, T12, T15, T17, T19), Membre B 16 jours (T2, T3, T6, T7, T8, T13, T14, T16, T18). Écart : 0 jour.
- Le MVP est complet le 27 novembre (fin de T15), donc avant la fin de la semaine 3.

