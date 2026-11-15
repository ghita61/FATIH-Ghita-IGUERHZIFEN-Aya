# Livrable 1 : descriptif du projet mis à jour

Rédacteur : FATIH Ghita   Relecteur : IGUERHZIFEN Aya   Fichier : `docs/semaine1/1-descriptif.md`

## 1.1 Contexte et problème

Un réseau électrique qui intègre du solaire doit équilibrer une production qui varie avec la météo et une consommation qui varie avec les usages. Les gestionnaires de réseau ou de site (micro-réseau, site industriel) doivent décider quand stocker l'énergie en surplus plutôt que de la perdre. Aujourd'hui, ces décisions se prennent souvent de façon réactive, une fois le surplus ou le déficit constaté, ou avec des règles fixes et l'expérience d'un opérateur, sans anticipation chiffrée.

## 1.2 Objectif

Prévoir la production solaire et la consommation d'un site pour une période donnée, recommander à chaque pas de 15 minutes de stocker ou non l'énergie, et mesurer la qualité de ces recommandations.

## 1.3 Utilisateurs cibles et scénario d'usage principal

Utilisateur : un gestionnaire de réseau ou de site chargé d'équilibrer production et consommation. L'agent ne pilote aucun équipement : il recommande, l'utilisateur décide.

1. Le gestionnaire ouvre l'interface web.
2. Il choisit une période (entre le 2024-10-01 et le 2024-12-31) et, s'il le souhaite, un surplus minimum et un prix maximum.
3. Il lance l'agent.
4. L'agent prévoit la production et la consommation, applique les règles de décision et écrit un journal.
5. L'interface affiche les courbes prévues et réelles, la chronologie des décisions « stocker » / « ne pas stocker » et les indicateurs de qualité (part de « stocker », précision, rappel).

## 1.4 Fonctionnalités du MVP

| N° | Fonctionnalité | Ce que l'utilisateur voit ou obtient | Priorité |
| --- | --- | --- | --- |
| F1 | Prévoir la production et la consommation | Courbes prévues et réelles sur la période choisie, avec l'erreur de prévision (MAE, RMSE) | Indispensable |
| F2 | Décider de stocker ou non | Une décision par pas de 15 minutes, avec le surplus ou déficit prévu et le prix | Indispensable |
| F3 | Visualiser et évaluer | Une page web avec courbes, chronologie des décisions, précision et rappel, accessible aussi par une API | Indispensable |

## 1.5 Services et composants techniques

| Service ou composant | Rôle dans le projet | Technologie choisie | Pourquoi ce choix |
| --- | --- | --- | --- |
| Modèle (LLM ou ML) | Prévoir production et consommation | ML classique : Random Forest (scikit-learn), comparé à XGBoost | Données tabulaires d'un an (environ 35 000 lignes), modèles légers et plus précis que la référence simple ; aucun LLM n'est utilisé |
| Recherche ou mémoire | Garder l'historique récent de mesures | Fichier Parquet lu avec pandas, valeurs passées (veille, semaine précédente) comme variables, journal `logs/agent.log` | Pas de RAG ni de base vectorielle car il n'y a pas de dialogue ; pas de mémoire à long terme |
| Outils appelés par l'agent | Prévision, règles de décision, accès aux données | Fonctions Python internes (`forecast`, règles de décision) | Pas d'API externe, comportement reproductible et testable |
| API | Exposer l'agent à l'interface | FastAPI (`GET /decisions?start=...&end=...`) | Séparer l'interface de l'agent et pouvoir tester l'agent par requête |
| Interface | Choisir la période et voir les résultats | Streamlit + Plotly | Application web rapide à construire, avec graphiques interactifs |
| Conteneur et intégration continue | Reproduire l'environnement et lancer les tests | Docker, GitHub Actions | Même environnement sur toutes les machines, tests `pytest` à chaque modification |

## 1.6 Hors périmètre

- Simulation de batterie (capacité, état de charge, limites de puissance).
- Optimisation par programmation linéaire et estimation des coûts.
- Détection d'anomalies.
- Coordination de plusieurs sites, pilotage de matériel réel (MQTT, Modbus), apprentissage par renforcement.
- LLM et agents conversationnels.
- Prévision en temps réel et données marocaines : l'agent travaille sur la période du 2024-10-01 au 2024-12-31 du jeu de données néerlandais.



