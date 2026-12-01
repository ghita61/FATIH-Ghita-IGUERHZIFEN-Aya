# Agent intelligent de gestion d'un réseau électrique (Smart Grid)

## 1. Présentation du projet

Ce projet consiste à développer un agent intelligent capable de **prévoir la production d'énergie renouvelable (solaire/éolien) et la consommation électrique**, puis de **recommander une décision** : stocker l'énergie en surplus, ou ne pas stocker / utiliser l'énergie disponible.

Exemple : si la production solaire prévue est supérieure à la consommation prévue, l'agent recommande de **stocker** le surplus. Si la consommation prévue dépasse la production, l'agent recommande de **ne pas stocker** et d'utiliser l'énergie stockée ou le réseau.

> Le projet reste volontairement simple : il n'y a **pas de simulation détaillée de batterie** (capacité, état de charge, limites de puissance). L'agent produit uniquement des recommandations à partir des prévisions.

## 2. Objectifs

- Prévoir la **production** solaire/éolienne.
- Prévoir la **consommation** électrique.
- Décider, pour chaque pas de temps, s'il faut **stocker** ou **ne pas stocker** l'énergie.
- Visualiser les prévisions et les décisions dans une interface simple.

## 3. Est-ce du Machine Learning ?

Oui, en partie. Le projet se divise en deux blocs :

| Bloc | Méthode | Rôle |
|---|---|---|
| Prévision | Machine Learning (Random Forest ou XGBoost) | Prévoir la consommation et la production à partir de l'historique, de l'heure et de la météo |
| Décision | Règles simples (surplus / déficit, éventuellement prix de l'électricité) | Recommander de stocker ou non |

Il n'est pas nécessaire d'entraîner un modèle d'IA pour chaque fonction : seule la prévision utilise le Machine Learning.

## 4. Dataset

**Liander 2024 Energy Forecasting Benchmark** (Hugging Face, OpenSTEF)

- Lien : https://huggingface.co/datasets/OpenSTEF/liander2024-energy-forecasting-benchmark
- Mesures électriques de 55 points du réseau néerlandais, enregistrées toutes les 15 minutes.
- Contient : consommation, parcs solaires et éoliens, données météo, prix de l'électricité.
- Taille indicative : environ 650 Mo.

**Pourquoi ce dataset ?**
- Il correspond directement à la prévision énergétique d'un réseau électrique.
- Il couvre plusieurs sites au lieu d'une seule maison.
- Il fournit la météo, utile pour prévoir la production renouvelable.
- Il fournit les prix de l'électricité, utiles pour affiner la décision.

## 5. Fonctionnement de l'agent

```
Données historiques (consommation, production, météo, prix)
        │
        ▼
Modèle de prévision (production + consommation)
        │
        ▼
Agent de décision (règles : surplus ou déficit ?)
        │
        ▼
Recommandation : STOCKER / NE PAS STOCKER
```

**Règle de décision de base :**

| Situation prévue | Décision |
|---|---|
| Production > consommation (surplus) | Stocker le surplus |
| Production < consommation (déficit) | Ne pas stocker, utiliser l'énergie stockée ou le réseau |
| Surplus faible et prix élevé (option) | Ne pas stocker, valoriser directement |


## 6. Fonctionnalités à programmer

1. **Prévoir** : calculer la consommation et la production attendues pour les prochaines heures.
2. **Décider** : recommander de stocker ou non l'énergie.
3. **Visualiser** : afficher les prévisions et les décisions.

## 7. Outils utilisés

| Outil | Utilité |
|---|---|
| Python | Langage principal |
| Jupyter Notebook | Exploration des données et tests des modèles |
| Pandas + NumPy | Nettoyage et préparation des données |
| Scikit-learn | Modèles de prévision |
| XGBoost (facultatif) | Améliorer les prévisions |
| Streamlit + Plotly | Interface avec graphiques et résultats |

## 8. Évaluation

- **Qualité des prévisions** : MAE et RMSE entre valeurs prévues et réelles, comparées à une référence simple (par exemple « même valeur qu'hier à la même heure »).
- **Qualité des décisions** : comparer les décisions de l'agent à celles qu'on aurait prises avec les valeurs réelles (taux de bonnes décisions).

## 9. Structure possible du dépôt (peut toujours changer)

```
.
├── README.md
├── data/               # données téléchargées (non versionnées)
├── notebooks/          # exploration et entraînement des modèles
├── src/
│   ├── forecasting.py  # prévision production / consommation
│   └── agent.py        # règles de décision stocker / ne pas stocker
├── app.py              # interface Streamlit
└── requirements.txt
```

## 10. Résultat attendu

Un prototype simulé capable de prévoir la production et la consommation, de recommander de stocker ou non l'énergie, et d'afficher le tout dans une interface graphique.

## 11. Pistes d'amélioration (hors périmètre actuel)

- Optimisation par programmation linéaire (Pyomo, OR-Tools).
- Détection d'anomalies (Isolation Forest).

## Lancer l'application

### Option 1 : en local
```bash
pip install -r requirements.txt
streamlit run src/app.py
```
L'application s'ouvre sur http://localhost:8501.

### Option 2 : avec Docker
```bash
docker build -t smartgrid .
docker run -p 8501:8501 smartgrid
```
Puis ouvrir http://localhost:8501.

### API (optionnel)
```bash
uvicorn src.api:app --reload
```
Les décisions sont disponibles sur `GET /decisions?start=...&end=...`.

### Tests
```bash
pytest -q
```


## Démo en ligne

L'application est déployée sur Streamlit Community Cloud : https://fatih-ghita-iguerhzifen-aya-cp5annv9drttqgmhhtxrsd.streamlit.app/