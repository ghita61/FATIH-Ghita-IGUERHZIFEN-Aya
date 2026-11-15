# Livrable 2 : dataset

Rédacteur : IGUERHZIFEN Aya   Relecteur : FATIH Ghita  Fichiers : `docs/semaine1/2-dataset.md` + `data/sample/`

## 2.1 Description

| Rubrique | Réponse |
| --- | --- |
| Nom et source (lien) | Liander 2024 Short Term Energy Forecasting Benchmark, Hugging Face : https://huggingface.co/datasets/OpenSTEF/liander2024-energy-forecasting-benchmark |
| Producteur ou propriétaire | OpenSTEF (compilation). Mesures de charge du gestionnaire de réseau néerlandais Liander, météo OpenMeteo, prix day-ahead ENTSO-E |
| Volume | 650 Mo au total, 55 points du réseau (un fichier Parquet par point). Utilisé : 2 points (1 parc solaire, 1 transformateur) + les prix, soit 35 136 lignes après fusion (une année à 15 minutes) |
| Format et structure | Parquet. Colonnes principales : `timestamp` (UTC), `load` (W, négatif dans les fichiers bruts), variables météo (`temperature_2m`, `cloud_cover`, `wind_speed_10m`, `shortwave_radiation`), prix `EPEX_NL` (€/MWh). Table fusionnée : 11 colonnes (`prod`, `conso`, 8 colonnes météo, `price`) |
| Langue et période couverte | Données numériques (pas de langue). Du 2024-01-01 au 2024-12-31, pas de 15 minutes, Pays-Bas |
| Licence et droits d'usage | CC BY 4.0 (attribution obligatoire). Les mesures Liander ont un avertissement spécifique (https://www.liander.nl/over-ons/open-data/disclaimer). Usage dans un projet de cours compatible avec ces conditions |
| Données personnelles ou sensibles | Aucune : mesures de points du réseau, parcs solaires et éoliens anonymisés et normalisés par Liander |
| Emplacement des données complètes | Hugging Face. Seuls les fichiers utiles sont téléchargés dans `data/raw/`, la table fusionnée est dans `data/processed/dataset.parquet`. Ces dossiers ne sont pas versionnés dans Git. Un échantillon est dans `data/sample/` |

Points choisis : parc solaire « Within 15 kilometers of Zutphen » (production) et transformateur « OS Apeldoorn » (consommation). Ils appartiennent à des points différents du réseau et sont combinés en un site simulé.

## 2.2 Qualité constatée sur l'échantillon

- **Valeurs manquantes :** 3 valeurs de charge manquantes dans chaque fichier de charge, comblées par interpolation (trous jusqu'à 1 heure). La météo et les prix n'ont aucune valeur manquante. Aucune ligne supprimée : 35 136 lignes avant et après nettoyage.
- **Panne de consommation :** le 2024-09-16, de 06:45 à 11:15 environ, la consommation est nulle ou très basse. Ces valeurs sont remplacées par la moyenne des mêmes heures une semaine avant et une semaine après.
- **Signe des valeurs :** production et consommation sont stockées avec un signe négatif dans les fichiers bruts. La production est rendue positive (valeurs négatives ramenées à 0), la consommation est convertie en valeur absolue.
- **Production normalisée :** les données des parcs solaires sont normalisées et anonymisées. Pour obtenir un site cohérent, la production est mise à l'échelle pour couvrir 50 % de la consommation annuelle (hypothèse de conception, paramètre `COVERAGE`).
- **Consommation basse les week-ends et jours fériés :** 185 lignes sont sous 50 % de la médiane, toutes sur des week-ends ou jours fériés néerlandais. C'est un comportement réel, conservé, et le modèle utilise le jour de la semaine.
- **Déséquilibre :** environ 93 % des pas de temps de la période de test sont « ne pas stocker » (nuits, hiver), ce qui oblige à regarder la précision et le rappel plutôt que l'exactitude seule.
- **Limites :** une seule année de données, météo et prix interpolés au pas de 15 minutes (disponibles à l'heure).

## 2.3 Justification

| Fonctionnalité | Données utilisées | En quoi elles suffisent |
| --- | --- | --- |
| F1 Prévoir | Production et consommation, météo (rayonnement, nuages, vent, température), prix, calendrier | Elles permettent d'entraîner les modèles et de mesurer l'erreur contre les mesures réelles (période de test chronologique) |
| F2 Décider | Prévisions de production et de consommation, prix, valeurs réelles | La comparaison prévu − prévu donne la décision, la comparaison avec le réel donne la décision de référence pour évaluer |
| F3 Visualiser | Mêmes tables (prévisions, réel, décisions) | Chaque période choisie par l'utilisateur est affichée à partir de ces tables |

## 2.4 Alternative de repli

- **Copie locale :** la table fusionnée `data/processed/dataset.parquet` et l'échantillon de `data/sample/` ne dépendent plus de Hugging Face une fois créés.
- **Autre source publique :** Open Power System Data, série temporelle de charge, éolien, solaire et prix pour des pays européens (https://data.open-power-system-data.org/time_series/, lien vérifié). Ce qu'on perd : des années plus anciennes (jusqu'en 2020 environ), une résolution surtout horaire, des valeurs nationales au lieu de points individuels du réseau, et des modèles à réentraîner.

## 2.5 Jeu de test

- **Taille et origine :** les 8 832 pas de 15 minutes du 2024-10-01 au 2024-12-31, séparés chronologiquement de l'entraînement (janvier à septembre) pour que les modèles ne voient jamais ces données.
- **Réponses attendues :** les mesures réelles de production et de consommation, et la décision calculée avec ces valeurs réelles. Elles ne sont pas rédigées à la main : elles viennent des mesures.
- **Indicateurs :** MAE et RMSE comparées à une référence simple (même heure la veille ou la semaine précédente), puis exactitude, précision et rappel de « stocker ».

## Échantillon dans le dépôt

`data/sample/dataset_sample.csv` : une semaine (2024-11-04 au 2024-11-10), 672 lignes, 11 colonnes, environ 100 Ko.

