# DOSSIER DE LANCEMENT — SEMAINE 1

**Projet n° 38 : Agent de gestion de réseau électrique intelligent (Smart Grid)**

**Cours :** Développement et déploiement d'applications intelligentes  
**Binôme :** Ghita FATIH et Aya IGUERHZIFEN  
**Groupe :** G3-IADC  
**Date :** 9 novembre 2026

---

# Dossier de lancement – Projet 38

**Projet :** Agent de gestion de réseau électrique intelligent (Smart Grid)  
**Groupe :** G3-IADC

## Membres de l'équipe

| Membre | Nom complet | Responsabilités |
|---|---|---|
| Membre 1 | Ghita FATIH | Préparation du dataset et développement du modèle de prévision |
| Membre 2 | Aya IGUERHZIFEN | Développement de l'agent et des règles de décision |

Les deux membres participent à l'intégration de l'interface Streamlit,
aux tests globaux, à la documentation et à la présentation finale.

## Répartition des livrables

| Livrable | Rédacteur | Relecteur | Fichier |
|---|---|---|---|
| 1. Descriptif du projet | Ghita FATIH | Aya IGUERHZIFEN | `1-descriptif.md` |
| 2. Dataset | Ghita FATIH | Aya IGUERHZIFEN | `2-dataset.md` |
| 3. Maquette globale | Aya IGUERHZIFEN | Ghita FATIH | `3-maquette.md` |
| 4. Pipeline des tâches | Ghita FATIH (consolidation) | Aya IGUERHZIFEN | `4-pipeline.md` |

Chaque membre rédige ses propres tâches dans le pipeline.
Les livrables sont relus avant leur fusion sur la branche principale.

---

# 1. Descriptif du projet 

**Projet :** Agent de gestion de réseau électrique intelligent (Smart Grid)  
**Numéro :** 38  
**Groupe :** G3-IADC

**Rédacteur :** Ghita FATIH  
**Relecteur :** Aya IGUERHZIFEN  
**Fichier :** `docs/semaine1/1-descriptif.md`

## 1.1 Contexte et problème

L'intégration des énergies renouvelables dans les réseaux électriques rend l'équilibre entre production et consommation plus difficile. La production solaire dépend notamment des conditions météorologiques, tandis que la consommation varie selon les usages et les horaires. Sans anticipation, les gestionnaires risquent de ne pas identifier suffisamment tôt les périodes de surplus énergétique. Notre projet propose un agent intelligent qui prévoit la production et la consommation afin de recommander quand stocker l'énergie excédentaire.

## 1.2 Objectif

Développer un agent intelligent capable de prévoir la production solaire et la consommation électrique à court terme, puis de recommander automatiquement de stocker ou de ne pas stocker l'énergie selon le surplus ou le déficit prévu.

## 1.3 Utilisateurs cibles et scénario d'usage principal

Les utilisateurs ciblés sont les gestionnaires de réseaux électriques et de sites industriels intégrant des énergies renouvelables.

Scénario principal :
1. L'utilisateur ouvre l'application Streamlit.
2. Il sélectionne un site et une période de prévision.
3. L'agent charge les données historiques et les modèles entraînés.
4. Le modèle prédit la production solaire et la consommation électrique.
5. L'agent compare les deux prévisions et applique ses règles de décision.
6. L'interface affiche les courbes de prévision et les recommandations « Stocker » ou « Ne pas stocker ».
7. L'utilisateur consulte également les résultats réels et les indicateurs d'évaluation.

## 1.4 Fonctionnalités du MVP

| N° | Fonctionnalité | Ce que l'utilisateur voit ou obtient | Priorité |
|---|---|---|---|
| F1 | Prévision de la production solaire et de la consommation | Prévisions à intervalles de 15 minutes à partir du modèle Random Forest | Indispensable |
| F2 | Décision intelligente de stockage | Recommandation « Stocker » ou « Ne pas stocker » selon le surplus ou le déficit prévu | Indispensable |
| F3 | Visualisation interactive | Tableau de bord Streamlit avec graphiques Plotly présentant les prévisions, les valeurs réelles et les décisions | Indispensable |
| F4 | Évaluation des performances | MAE, RMSE et taux de décisions identiques à celles calculées avec les valeurs réelles | Indispensable |

## 1.5 Services et composants techniques

| Service ou composant | Rôle dans le projet | Technologie choisie | Pourquoi ce choix |
|---|---|---|---|
| Modèle ML | Prévoir la production et la consommation | Random Forest (Scikit-learn) | Modèle performant sur nos données et meilleur que les modèles de référence testés |
| Recherche ou mémoire | Charger les historiques nécessaires aux prévisions | Pandas et fichiers Parquet | Les séries temporelles sont directement exploitables sans base vectorielle |
| Outils appelés par l'agent | Prévision, accès aux données et règles de décision | Python, `forecast()` et `decision()` | Outils internes simples et adaptés au problème |
| API | Pas d'API externe nécessaire dans le MVP | FastAPI non retenu ; intégration Python directe | Streamlit peut appeler directement la fonction `run_agent()` |
| Interface | Afficher les prévisions et les décisions | Streamlit et Plotly | Création rapide d'un tableau de bord interactif |
| Conteneur et intégration continue | Garantir la reproductibilité et automatiser les tests | Docker et GitHub Actions | Faciliter l'exécution et vérifier automatiquement le code |

Aucun LLM, framework d'orchestration d'agents ou base vectorielle n'est utilisé. Le projet repose sur du Machine Learning classique et des règles déterministes.

## 1.6 Hors périmètre

- Simulation détaillée d'une batterie (capacité, état de charge et limites de puissance).
- Pilotage réel des équipements électriques.
- Optimisation par programmation linéaire.
- Apprentissage par renforcement.
- Détection d'anomalies.
- Coordination de plusieurs sites.
- Généralisation directe à des réseaux électriques d'autres pays.
- Utilisation d'un LLM pour expliquer les décisions.

## 1.7 Écart avec la fiche du catalogue

Le projet conserve les quatre fonctionnalités initialement prévues. Plusieurs précisions ont été ajoutées pendant le développement :

- Sélection d'un parc solaire et d'un point de consommation Liander pour construire un site simulé.
- Normalisation de la production solaire afin qu'elle représente 50 % de la consommation annuelle.
- Utilisation de Random Forest comme modèle final, car il a obtenu de meilleurs résultats que XGBoost et les modèles de référence.
- Ajout d'un mécanisme de repli vers une prévision de référence si le modèle échoue.
- Ajout d'une règle de sécurité : en l'absence de prévision fiable, l'agent recommande « Ne pas stocker ».
- Restriction de l'évaluation à la période du 1er octobre au 31 décembre 2024 pour éviter toute fuite de données.

Le périmètre reste volontairement limité à un système de recommandation : aucune batterie réelle n'est simulée ou pilotée.

---

# 2. Dataset

**Rédacteur :** Ghita FATIH  
**Relecteur :** Aya IGUERHZIFEN  
**Fichiers :** `docs/semaine1/2-dataset.md` et `data/sample/`

## 2.1 Description

| Rubrique | Réponse |
|---|---|
| Nom et source | Liander 2024 Short Term Energy Forecasting Benchmark – [Hugging Face](https://huggingface.co/datasets/OpenSTEF/liander2024-energy-forecasting-benchmark) |
| Producteur ou propriétaire | OpenSTEF, avec des mesures du gestionnaire de réseau néerlandais Liander |
| Volume | Environ 650 Mo, 55 points du réseau, environ 35 136 lignes par point pour une année complète au pas de 15 minutes |
| Format et structure | Fichiers Parquet. Variables principales : timestamp, load, available_at, température, couverture nuageuse, vitesse du vent, rayonnement solaire et prix de l'électricité |
| Langue et période | Données numériques, période du 01/01/2024 au 31/12/2024 |
| Licence et droits d'usage | CC BY 4.0 pour le dataset, avec avertissement spécifique Liander et conditions particulières pour certains profils |
| Données personnelles | Aucune donnée personnelle identifiée. Les mesures de production sont normalisées et anonymisées |
| Emplacement des données complètes | Hugging Face et copie locale dans `data/raw/`. Les fichiers volumineux ne sont pas versionnés sur GitHub |

### Points sélectionnés

- Production : parc solaire « Within 15 kilometers of Zutphen_normalized ».
- Consommation : transformateur « OS Apeldoorn ».

Ces deux points sont associés pour construire un site énergétique simulé.

### Variables principales utilisées

| Variable | Description |
|---|---|
| timestamp | Date et heure de la mesure en UTC |
| prod | Production solaire |
| conso | Consommation électrique |
| temperature_2m | Température à 2 mètres |
| cloud_cover | Couverture nuageuse |
| wind_speed_10m | Vitesse du vent |
| shortwave_radiation | Rayonnement solaire |
| price | Prix day-ahead de l'électricité |

Le fichier préparé contient 35 136 lignes et 11 colonnes.

## 2.2 Qualité constatée sur l'échantillon

L'exploration des données a révélé :

- Trois valeurs manquantes dans chaque fichier de charge, corrigées par interpolation.
- Des valeurs négatives dans les mesures brutes de production et de consommation, corrigées par changement de signe.
- Une anomalie de consommation le 16 septembre 2024 entre environ 06 h 45 et 11 h 15. Les valeurs ont été remplacées par la moyenne des mêmes créneaux une semaine avant et une semaine après.
- Des valeurs faibles de consommation pendant les week-ends et jours fériés néerlandais. Ces valeurs ont été conservées car elles correspondent à un comportement réel.
- Des données météo et des prix horaires interpolés au pas de 15 minutes.

Après nettoyage, le dataset fusionné contient 35 136 lignes sans valeurs manquantes.

La production solaire étant normalisée et anonymisée, elle a été redimensionnée pour représenter 50 % de la consommation annuelle. Il s'agit d'une hypothèse de simulation.

## 2.3 Justification

| Fonctionnalité | Données utilisées | En quoi elles suffisent |
|---|---|---|
| F1 – Prévision | Historique de production, consommation, météo, prix et variables temporelles | Les données permettent d'entraîner les modèles Random Forest et de prédire les valeurs futures |
| F2 – Décision | Production et consommation prédites | Leur différence permet d'identifier les périodes de surplus ou de déficit |
| F3 – Visualisation | Prévisions, mesures réelles, prix et décisions | Ces données permettent de construire les graphiques et la chronologie des recommandations |
| F4 – Évaluation | Valeurs prédites et valeurs réelles | Elles permettent de calculer MAE, RMSE et la qualité des décisions |

## 2.4 Alternative de repli

En cas d'indisponibilité du dataset Liander, nous utiliserons les données publiques de consommation et de production disponibles sur Open Power System Data (OPSD) :

https://data.open-power-system-data.org/

Cette alternative permet de conserver des séries temporelles énergétiques réelles. Cependant, elle peut entraîner une perte de cohérence entre les données de production, de consommation et de météo, ainsi qu'une adaptation nécessaire des variables et des modèles.

Une autre solution temporaire consiste à générer des données synthétiques pour tester les règles de décision et l'interface. Ces données ne permettront toutefois pas d'évaluer sérieusement la précision des prévisions.

## 2.5 Jeu de test

Le jeu de test repose sur la période du 1er octobre au 31 décembre 2024, soit 8 832 observations au pas de 15 minutes.

Les données ont été séparées chronologiquement :

- Entraînement : 1er janvier au 30 septembre 2024.
- Test : 1er octobre au 31 décembre 2024.

Le jeu de test sera utilisé pour mesurer :

- MAE et RMSE de la production.
- MAE et RMSE de la consommation.
- Pourcentage de décisions identiques à celles prises avec les valeurs réelles.
- Précision et rappel de la recommandation « Stocker ».

Les réponses attendues sont calculées à partir des valeurs réelles et des règles de décision définies par l'équipe.

Les premiers résultats obtenus :

| Indicateur | Production | Consommation |
|---|---:|---:|
| MAE du modèle | 1.804 × 10⁶ | 1.347 × 10⁶ |
| RMSE du modèle | 4.878 × 10⁶ | 1.964 × 10⁶ |
| MAE de référence | 2.77 × 10⁶ | 1.92 × 10⁶ |

Pour les décisions, l'agent obtient 97,1 % de décisions identiques à celles calculées avec les valeurs réelles sur les 8 832 observations.

Le jeu de test est donc déjà disponible et exploité dans les premiers essais du projet.
---

# 3. Maquette globale

**Rédacteur :** Aya IGUERHZIFEN  
**Relecteur :** Ghita FATIH  
**Fichiers :** `docs/semaine1/3-maquette.md` et `docs/semaine1/img/`

## 3.1 Schéma d'architecture

```mermaid
flowchart TD
    U[Utilisateur / Gestionnaire énergétique]
    UI[Interface Streamlit + Plotly]
    AG[Agent Python : run_agent]
    FC[Module de prévision : forecast]
    ML[Modèles Random Forest]
    DB[(Dataset préparé : dataset.parquet)]
    DEC[Règles de décision]
    OUT[Résultats : predictions.parquet]
    LOG[Journalisation Python]
    TEST[Évaluation : MAE, RMSE et qualité des décisions]

    U -->|Choix du site et de la période| UI
    UI -->|Appel run_agent| AG
    AG --> FC
    FC --> DB
    FC --> ML
    ML --> FC
    FC -->|Prévisions et valeurs réelles| AG
    AG --> DEC
    DEC -->|Décision Stocker / Ne pas stocker| OUT
    AG --> LOG
    OUT --> TEST
    OUT --> UI
    UI -->|Graphiques et recommandations| U
```

## 3.2 Légende du schéma

| Composant | Rôle | Fonctionnalité |
|---|---|---|
| Interface Streamlit | Permet de choisir le site et la période | F3 |
| Module forecast | Charge les données, construit les variables et réalise les prévisions | F1 |
| Modèles Random Forest | Prévoient la production et la consommation | F1 |
| Dataset Parquet | Fournit les données historiques et météorologiques | F1 |
| Agent run_agent | Coordonne les prévisions et les décisions | F2 |
| Règles de décision | Compare la production et la consommation prévues | F2 |
| Fichier de résultats | Stocke les prévisions et les décisions | F2, F3 |
| Module logging | Enregistre les erreurs et les décisions | F2 |
| Module d'évaluation | Calcule les métriques de performance | F4 |
| Plotly | Affiche les graphiques interactifs | F3 |

## 3.3 Maquette des écrans

L'application comporte trois écrans principaux.

| Écran | Image | Fonctionnalités affichées | Action principale |
|---|---|---|---|
| 1. Sélection du site | `img/ecran1-selection.png` | Choix du site, date et période | Sélectionner une période |
| 2. Prévisions énergétiques | `img/ecran2-previsions.png` | Courbes de production et consommation prévues et réelles | Consulter les prévisions |
| 3. Décisions de stockage | `img/ecran3-decisions.png` | Chronologie des décisions et surplus/déficit prévu | Consulter les recommandations |

Les captures seront ajoutées dans le dossier `docs/semaine1/img/` lors de la réalisation de l'interface Streamlit.

## 3.4 Parcours utilisateur

1. L'utilisateur ouvre l'application Streamlit.
2. Il arrive sur l'écran de sélection et choisit un site et une période.
3. Il lance l'analyse.
4. L'agent appelle `run_agent(start, end)`.
5. Le module `forecast()` charge les modèles Random Forest et les données préparées.
6. Les prévisions de production et de consommation sont calculées.
7. L'agent applique les règles de décision pour chaque pas de 15 minutes.
8. L'écran des prévisions affiche les courbes réelles et prédites.
9. L'écran des décisions affiche les recommandations « Stocker » ou « Ne pas stocker ».
10. Les résultats sont évalués à l'aide des valeurs réelles et des métriques de performance.
---

# 4. Pipeline des tâches prévues

**Consolidateur :** Ghita FATIH  
**Relecteur :** Aya IGUERHZIFEN  
**Fichier :** `docs/semaine1/4-pipeline.md`

## 4.1 Liste des tâches

| ID | Tâche | Fonctionnalité | Responsable | Dépend de | Semaine | Terminée quand ? |
|---|---|---|---|---|---|---|
| T1 | Créer le dépôt, les dossiers et l'environnement Python | Infrastructure | Ghita | Aucune | 1 | Structure du projet créée et environnement fonctionnel |
| T2 | Télécharger, explorer et nettoyer les données Liander | F1 | Ghita | T1 | 1 | Dataset nettoyé de 35 136 lignes sans valeurs manquantes |
| T3 | Construire les variables et entraîner les modèles de prévision | F1 | Ghita | T2 | 1-2 | Modèles Random Forest entraînés et sauvegardés dans `models/` |
| T4 | Développer `forecast(start, end)` et son mécanisme de repli | F1 | Ghita | T3 | 2 | Fonction retournant les 5 colonnes attendues avec prévision de référence en cas d'échec |
| T5 | Développer les règles de décision de stockage | F2 | Aya | T3 | 2 | Fonction de décision testée avec les cas de surplus et de déficit |
| T6 | Développer `run_agent(start, end)` et la journalisation | F2 | Aya | T4, T5 | 2 | Agent fonctionnel avec gestion des erreurs et journalisation |
| T7 | Réaliser les tests unitaires et le test de bout en bout | F1, F2, F4 | Ghita et Aya | T4, T6 | 2-3 | Tests pytest réussis sur la prévision, les décisions et l'intégration |
| T8 | Développer le tableau de bord Streamlit et les graphiques Plotly | F3 | Ghita et Aya | T6 | 3 | Interface fonctionnelle affichant prévisions et décisions |
| T9 | Ajouter l'évaluation des performances | F4 | Ghita et Aya | T7 | 3 | MAE, RMSE et qualité des décisions affichés |
| T10 | Configurer GitHub Actions et Docker | Infrastructure | Ghita et Aya | T7, T8 | 3 | Tests automatisés réussis et application exécutable avec Docker |
| T11 | Finaliser la documentation et la présentation | Toutes | Ghita et Aya | T8, T9, T10 | 4 | README complet et présentation prête |

### État d'avancement au 8 novembre 2026

| Tâche | État |
|---|---|
| T1 – Dépôt et environnement | Terminée |
| T2 – Préparation du dataset | Terminée |
| T3 – Entraînement des modèles | Terminée |
| T4 – Fonction forecast() | Terminée |
| T5 – Règles de décision | Terminée |
| T6 – Fonction run_agent() | Terminée |
| T7 – Tests unitaires et intégration | Terminée : 22 tests réussis |
| T8 – Interface Streamlit | À faire |
| T9 – Affichage de l'évaluation | À faire dans l'interface |
| T10 – Docker et GitHub Actions | À faire |
| T11 – Documentation et présentation | À faire |

## 4.2 Jalons hebdomadaires

| Semaine | Jalon démontrable | Tâches qui y mènent |
|---|---|---|
| 1 | Dossier de lancement fusionné, environnement prêt et dataset nettoyé | T1, T2 |
| 2 | Modèles entraînés, agent fonctionnel et tests de la chaîne de prévision/décision réussis | T3, T4, T5, T6, T7 |
| 3 | MVP complet avec interface Streamlit, évaluation, Docker et CI | T8, T9, T10 |
| 4 | Résultats mesurés, code finalisé, documentation et soutenance | T11 |

## 4.3 Vue chronologique

```mermaid
gantt
    dateFormat YYYY-MM-DD
    title Pipeline du projet Smart Grid

    section Semaine 1
    T1 Dépôt et environnement       :done, t1, 2026-11-02, 2d
    T2 Préparation du dataset       :done, t2, after t1, 3d

    section Semaine 2
    T3 Entraînement des modèles     :done, t3, 2026-11-06, 2d
    T4 Développement forecast       :done, t4, 2026-11-07, 2d
    T5 Règles de décision           :done, t5, 2026-11-07, 2d
    T6 Intégration run_agent        :done, t6, 2026-11-08, 1d
    T7 Tests pytest                 :done, t7, 2026-11-08, 1d

    section Semaine 3
    T8 Interface Streamlit          :t8, 2026-11-09, 3d
    T9 Evaluation des performances  :t9, after t8, 1d
    T10 Docker et GitHub Actions    :t10, 2026-11-12, 2d

    section Semaine 4
    T11 Documentation et soutenance :t11, 2026-11-16, 3d
```

## 4.4 Chemin critique et charge

### Chemin critique

La chaîne principale est :

T1 → T2 → T3 → T4 → T6 → T7 → T8 → T9 → T10 → T11

Un retard dans la préparation des données, les prévisions ou l'intégration de l'agent peut décaler le développement de l'interface et l'évaluation finale.

### Charge par membre

| Membre | Responsabilités | Charge estimée |
|---|---|---|
| Ghita FATIH | Préparation du dataset, création des variables, entraînement des modèles, développement de `forecast()`, tests de prévision, participation à l'interface et au déploiement | 8 jours |
| Aya IGUERHZIFEN | Règles de décision, développement de `run_agent()`, gestion des erreurs, journalisation, tests de l'agent, participation à l'interface et au déploiement | 8 jours |

La charge est estimée en jours de travail effectif. Les tâches communes sont réparties entre les deux membres.

### Avancement technique et résultats obtenus

Le travail réalisé a déjà permis d'obtenir les résultats suivants :

**Préparation des données :**
- Dataset fusionné de 35 136 lignes et 11 colonnes.
- Période couverte : 1er janvier au 31 décembre 2024.
- Pas temporel de 15 minutes.
- Aucune valeur manquante après nettoyage.
- Production et consommation corrigées et alignées.

**Modèles de prévision :**

Le modèle Random Forest a obtenu les meilleurs résultats par rapport à XGBoost et aux références simples.

| Cible | Modèle | MAE | RMSE |
|---|---|---:|---:|
| Production | Random Forest | 1.804 × 10⁶ | 4.878 × 10⁶ |
| Consommation | Random Forest | 1.347 × 10⁶ | 1.964 × 10⁶ |

**Agent de décision :**
- Fonction `run_agent(start, end)` développée dans `src/agent.py`.
- Fonction de prévision appelée automatiquement.
- Recommandations « Stocker » et « Ne pas stocker ».
- Recommandation prudente « Ne pas stocker » en cas d'absence de prévision.
- Journalisation dans `logs/agent.log`.
- 22 tests pytest réussis, dont un test de bout en bout.

**Résultats de l'agent sur la période de test :**

| Indicateur | Résultat |
|---|---:|
| Nombre de décisions | 8 832 |
| Décisions « Stocker » | 604 |
| Décisions identiques à la référence réelle | 97,1 % |
| Précision de la classe « Stocker » | 72,8 % |
| Rappel de la classe « Stocker » | 82,1 % |

Une limite identifiée concerne la surestimation de la production solaire pendant certaines journées nuageuses suivant une journée ensoleillée. Cette limite sera documentée et prise en compte dans l'évaluation finale.

**Travaux restants :**
- Développer l'interface Streamlit.
- Afficher les graphiques avec Plotly.
- Intégrer les indicateurs de performance.
- Configurer GitHub Actions.
- Finaliser Docker.
- Compléter le README et préparer la soutenance.

Les tâches déjà réalisées sont identifiées comme terminées dans le tableau et le diagramme Gantt. Les tâches restantes seront suivies à l'aide d'issues GitHub.


## Décision de l'enseignant

| Critère | Type | Respecté | Commentaire |
|---|---|---|---|
| Données accessibles et échantillon présent | Bloquant | À vérifier | Dataset public identifié ; échantillon à ajouter |
| MVP réaliste en quatre semaines | Bloquant | Oui, sous réserve | Quatre fonctionnalités limitées et clairement définies |
| Livrables répartis avec rédacteur et relecteur distincts | Bloquant | Oui | Répartition croisée entre Ghita et Aya |
| Licence et données personnelles traitées | Bloquant | À vérifier | Conditions spécifiques des sources à confirmer |
| Architecture cohérente avec les fonctionnalités | À améliorer | Oui | Architecture Python, ML, règles et Streamlit |
| Écrans couvrant tout le MVP | À améliorer | Oui, sur le plan fonctionnel | Trois écrans définis ; images à ajouter |
| Tâches courtes, critères vérifiables et charge équilibrée | À améliorer | Oui | Charge estimée de 8 et 9 jours |
| Alternative de repli et jeu de test définis | À améliorer | Oui | Open Power System Data et 20 cas de test |

**Décision :** ☐ Validé  ☐ À reprendre  ☐ Refusé

**Date et visa :** ....................................................

---

## Conclusion

Ce projet vise à développer un agent intelligent de gestion énergétique capable d'anticiper les variations de production et de consommation électriques grâce au Machine Learning.

L'association d'un modèle de prévision, de règles de décision explicites et d'une interface interactive permettra de fournir des recommandations de stockage compréhensibles et évaluables.

Le projet repose sur des données réelles du benchmark Liander 2024 et privilégie une architecture simple, explicable et réalisable dans le délai de quatre semaines.

Le développement sera effectué conjointement par Ghita FATIH et Aya IGUERHZIFEN, avec une répartition équilibrée des tâches et une validation croisée des livrables.
