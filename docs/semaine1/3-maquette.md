# Livrable 3 : maquette globale

Rédacteur : FATIH Ghita   Relecteur : IGUERHZIFEN Aya   Fichiers : `docs/semaine1/3-maquette.md` + `docs/semaine1/img/`

## 3.1 Schéma d'architecture

```mermaid
flowchart LR
    U["Utilisateur"] --> UI["Interface Streamlit"]
    UI -->|"période"| API["API FastAPI /decisions"]
    API --> A["Agent run_agent"]
    A --> F["forecast : modèles Random Forest"]
    F --> D[("Données Parquet")]
    F --> M[("Modèles joblib")]
    A --> R["Règles de décision : surplus ou déficit"]
    A --> L[("Journal logs/agent.log")]
    A -->|"prévisions + décisions"| API
    API --> UI
```

Parcours d'une requête : l'utilisateur choisit une période dans Streamlit, l'API appelle l'agent, l'agent demande les prévisions à `forecast` (qui lit les données et les modèles), applique les règles de décision, écrit le journal, puis renvoie le tableau prévisions et décisions que l'interface affiche.

## 3.2 Légende du schéma

| Composant | Rôle | Fonctionnalité servie |
| --- | --- | --- |
| Interface Streamlit | Saisie de la période, affichage des courbes, décisions et indicateurs | F3 |
| API FastAPI `/decisions` | Reçoit la période, renvoie prévisions et décisions en JSON | F3 |
| Agent `run_agent` | Orchestre prévision, décision et journal, gère les erreurs (« ne pas stocker » par défaut) | F2 |
| `forecast` + modèles Random Forest | Prévoit production et consommation, repli sur la référence simple si un modèle manque | F1 |
| Données Parquet | Historique de production, consommation, météo et prix | F1 |
| Modèles joblib | Modèles entraînés (production, consommation) | F1 |
| Règles de décision | Surplus prévu : « stocker » ; déficit : « ne pas stocker » (surplus minimum et prix maximum en option) | F2 |
| Journal `logs/agent.log` | Trace des décisions et des erreurs | F2 |

## 3.3 Maquette des écrans

| Écran | Image | Fonctionnalités affichées | Action principale de l'utilisateur |
| --- | --- | --- | --- |
| 1. Sélection de la période | `img/ecran1-selection.png` | Explication de l'agent, paramètres (période, surplus minimum, prix maximum) | Choisir la période et cliquer sur « Lancer l'agent » |
| 2. Prévisions | `img/ecran2-previsions.png` | F1 : courbes de production et de consommation, prévues et réelles, erreur MAE et RMSE | Comparer prévu et réel sur la période |
| 3. Décisions et indicateurs | `img/ecran3-decisions.png` | F2 et F3 : chronologie « stocker » / « ne pas stocker », part de « stocker », précision, rappel, tableau détaillé | Parcourir les décisions et juger leur qualité |

![Écran 1](img/ecran1-selection.png)

![Écran 2](img/ecran2-previsions.png)

![Écran 3](img/ecran3-decisions.png)

Les valeurs affichées sur les maquettes sont illustratives.

## 3.4 Parcours utilisateur

Écran 1 : l'utilisateur règle la période et lance l'agent, puis l'écran 2 (onglet « Prévisions ») affiche les courbes prévues et réelles. Il passe à l'écran 3 (onglet « Décisions et indicateurs ») pour voir les décisions et les indicateurs. S'il change de période, il revient à l'écran 1 et relance l'agent.

