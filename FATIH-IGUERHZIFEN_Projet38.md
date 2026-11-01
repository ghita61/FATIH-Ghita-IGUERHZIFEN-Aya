# Fiche de cadrage du projet

**Cours** : Développement et déploiement d'applications intelligentes
**Projet d'agent IA en binôme**

---

## 1. Identification du binôme

| | Membre 1 | Membre 2 |
|---|---|---|
| Nom | FATIH | IGUERHZIFEN |
| Prénom | Ghita | Aya |
| Adresse courriel | ghita.fatih0@gmail.com | iguerhzifenaya@gmail.com |
| Groupe / Section | G3-IADC | G3-IADC |

---

## 2. Projet choisi

- **Numéro du projet** : 38
- **Intitulé du projet** : Agent de gestion de réseau électrique intelligent (smart grid)
- **Type** : ☐ Informatique (1 à 20)  ☒ Industriel (21 à 40)
- **Catégorie** : Énergie

---

## 3. Descriptif proposé

**Problème à résoudre**

Dans un réseau électrique qui intègre du solaire et de l'éolien, la production varie avec la météo tandis que la consommation varie avec les usages. Sans anticipation, il est difficile de savoir à quel moment l'énergie en surplus devrait être stockée plutôt que perdue.

**Utilisateurs cibles**

Les gestionnaires de réseaux ou de sites industriels qui doivent décider quand stocker l'énergie.

**Fonctionnalités principales de l'agent**

1. **Prévoir** la production solaire/éolienne et la consommation pour les prochaines heures, avec un modèle de Machine Learning (Random Forest ou XGBoost).
2. **Décider**, à chaque pas de 15 minutes, de stocker ou non l'énergie, selon l'écart prévu entre production et consommation (et éventuellement le prix de l'électricité).
3. **Visualiser** les prévisions et les décisions dans une interface Streamlit.
4. **Évaluer** la qualité des prévisions et des décisions en les comparant aux mesures réelles et à une référence simple.

**Périmètre retenu pour le cours**

| Inclus dans le projet | Exclu du projet (hors périmètre) |
|---|---|
| Prévision de la production et de la consommation (ML) | Simulation de batterie (capacité, état de charge, limites de puissance) |
| Décision par règles simples : stocker / ne pas stocker | Optimisation par programmation linéaire |
| Interface Streamlit + Plotly | Détection d'anomalies |
| Évaluation (MAE, RMSE, qualité des décisions) | Coordination multi-sites, pilotage de matériel réel (MQTT, Modbus), apprentissage par renforcement |

---

## 4. Dataset

| Élément | Réponse |
|---|---|
| Nom du fichier CSV joint ou lien | Liander 2024 Short Term Energy Forecasting Benchmark. Lien : https://huggingface.co/datasets/OpenSTEF/liander2024-energy-forecasting-benchmark (dataset trop volumineux pour être joint, fourni par lien) |
| Source (site, organisme, génération propre) | Hugging Face, publié par OpenSTEF. Mesures de charge du gestionnaire de réseau néerlandais Liander, météo OpenMeteo, prix day-ahead ENTSO-E, profils de consommation Energiedatawijzer |
| Taille approximative (lignes, colonnes, Mo) | 650 Mo au total. 55 points du réseau, un fichier par point. Environ 3 à 6 millions de valeurs au total (selon la fiche du dataset). Pour un point : une année complète (2024) au pas de 15 minutes, soit environ 35 000 lignes (estimation) |
| Licence ou conditions d'utilisation | CC BY 4.0 (attribution obligatoire). Les mesures Liander sont soumises à un avertissement spécifique (https://www.liander.nl/over-ons/open-data/disclaimer). Météo OpenMeteo et prix ENTSO-E en CC BY 4.0. Profils Energiedatawijzer : pas de licence, mais permission accordée pour ce dataset |
| Format des données (CSV, JSON, PDF, logs, images) | Parquet (un fichier par point du réseau), lisible avec `pandas.read_parquet`. Conversion en CSV possible si nécessaire |

**Description des colonnes ou champs principaux**

| Colonne / Champ | Type | Description | Exemple de valeur |
|---|---|---|---|
| timestamp | datetime (UTC) | Horodatage de la mesure, pas de 15 minutes | 2024-06-15 12:00:00+00:00 |
| load | float64 | Puissance active en watts (W). Selon le type de point : consommation (mv_feeder, transformer, station_installation) ou production (solar_park, wind_park) | À compléter après lecture d'un fichier |
| available_at | datetime (UTC) | Moment où la donnée est disponible (simule les délais réels) | À compléter |
| temperature_2m | float32 | Température de l'air à 2 m (°C) | À compléter |
| cloud_cover | float32 | Couverture nuageuse (%) | À compléter |
| wind_speed_10m | float32 | Vitesse du vent à 10 m (km/h) | À compléter |
| shortwave_radiation | float32 | Rayonnement solaire (W/m²), utile pour la production solaire | À compléter |
| price (fichier EPEX.parquet) | float64 | Prix day-ahead de l'électricité aux Pays-Bas (€/MWh) | À compléter |

Les autres variables météo disponibles sont : humidité relative, pression, direction du vent, rayonnements direct, diffus et normal direct, et vitesse du vent à 80 m (prévisions). Le fichier `profiles.parquet` contient 15 profils de consommation types, et `liander2024_targets.yaml` décrit les 55 points (nom, type, coordonnées approximatives).

**Si les données sont générées ou simulées, décrivez la méthode :**

Sans objet : les données sont réelles et aucune donnée n'est générée. Précisions à noter : les mesures des parcs solaires et éoliens sont normalisées et anonymisées par Liander, et la météo et les prix, disponibles à l'heure, sont interpolés au pas de 15 minutes. Comme production et consommation proviennent de points différents du réseau, nous associerons un point de production (solar_park) et un point de consommation pour former un site simulé.

---

## 5. Proposition de maquette

### 5.1 Interface et flux d'interaction

**Type d'interface** : ☒ Application web  ☐ Interface en ligne de commande  ☐ API  ☐ Chatbot (Slack, Teams, etc.)  ☒ Tableau de bord  ☐ Autre :

**Écrans ou étapes principales**

| Écran / Étape | Ce que l'utilisateur fait (entrée) | Ce que l'agent renvoie (sortie) |
|---|---|---|
| 1. Sélection | Choisit un site (point du réseau), une date et un horizon de prévision | Résumé des données du site sélectionné |
| 2. Prévisions | Consulte les courbes | Graphique Plotly : production et consommation prévues, comparées aux valeurs réelles |
| 3. Décisions | Consulte la chronologie des décisions | Pour chaque pas de 15 minutes : « Stocker » ou « Ne pas stocker », avec l'écart prévu production − consommation (et le prix) |

**Lien ou fichier de la maquette** : À joindre (capture d'écran, croquis ou lien Figma)

### 5.2 Schéma d'architecture de l'agent

```mermaid
flowchart TD
    U[Utilisateur] --> UI[Interface Streamlit + Plotly]
    UI --> A[Agent : boucle prévoir puis décider]
    A --> F[Modèle de prévision : Random Forest / XGBoost]
    F --> D[(Dataset Liander : consommation, production, météo, prix)]
    A --> R[Règles de décision : surplus ou déficit]
    R --> UI
```

**Explication du schéma**

L'utilisateur choisit un site et une période dans l'interface Streamlit. L'agent charge les données correspondantes du dataset et demande au modèle de prévision d'estimer la production et la consommation à venir. Il applique ensuite les règles de décision : si la production prévue dépasse la consommation prévue, il recommande de stocker le surplus ; sinon, il recommande de ne pas stocker. Les prévisions et les décisions sont renvoyées à l'interface, qui les affiche sous forme de graphiques. Aucun LLM ni base vectorielle n'est nécessaire dans cette version.

---

## 6. Technologies et outils

### 6.1 Développement

| Catégorie | Outil ou technologie choisi | Justification du choix |
|---|---|---|
| Langage de programmation | Python | Standard pour la science des données et le Machine Learning, avec un large écosystème |
| Framework d'agents | Aucun pour l'instant : agent écrit en Python (boucle prévoir puis décider) | Les décisions reposent sur des règles simples ; un framework ajouterait de la complexité sans bénéfice.|
| Modèle LLM (fournisseur et modèle) | Non utilisé dans le cœur du projet | Les prévisions relèvent du ML classique et les décisions de règles. Un LLM ne serait envisagé que pour expliquer les décisions en langage naturel (optionnel) |
| Base vectorielle (si RAG) | Non applicable | Pas de RAG dans ce projet |
| Bibliothèques principales | Pandas, NumPy, Scikit-learn, XGBoost (facultatif), Plotly, Streamlit | Préparation des données, modèles de prévision, graphiques et interface |
| Outils de test | Jupyter Notebook pour les expériences, pytest pour les tests unitaires | Explorer et valider rapidement, puis automatiser les vérifications |
| Gestion de version | Git + GitHub | Suivi des modifications et travail en binôme |

### 6.2 Déploiement

| Catégorie | Outil ou technologie choisi | Justification du choix |
|---|---|---|
| Conteneurisation | Docker | Environnement reproductible pour exécuter l'application sur n'importe quelle machine |
| Hébergement | Exécution locale, ou Streamlit Community Cloud | Gratuit et suffisant pour un prototype |
| CI/CD | GitHub Actions | Lance automatiquement les tests à chaque modification du dépôt |
| Monitoring et journalisation | Module `logging` de Python | Suivre les erreurs et les décisions prises, sans outil lourd |
| Gestion des secrets et clés API | Variables d'environnement (fichier `.env` non versionné) si nécessaire | Aucune clé API n'est requise a priori (données publiques, pas de LLM) |
| Exposition de l'application | Interface web Streamlit | Accès direct depuis un navigateur, sans développement front-end séparé |

---

## 7. Répartition des tâches et calendrier

*Les dates sont exprimées en semaines (S1 = première semaine). À convertir en dates réelles et à répartir entre les deux membres.*

| Étape | Responsable (Membre 1 / Membre 2 / Les deux) | Date de début | Date de fin | Livrable |
|---|---|---|---|---|
| Cadrage et choix des données | À définir | S1 | S1 | Cette fiche |
| Préparation du dataset | À définir | S1 | S2 | Données nettoyées et notebook d'exploration |
| Développement du cœur de l'agent | À définir | S2 | S4 | Modèle de prévision et règles de décision stocker / ne pas stocker |
| Intégration des outils et de la mémoire | À définir | S4 | S5 | Agent complet reliant prévisions et décisions (pas de mémoire à long terme prévue) |
| Interface utilisateur | À définir | S5 | S6 | Application Streamlit |
| Tests et évaluation | À définir | S5 | S6 | Résultats MAE / RMSE et qualité des décisions |
| Conteneurisation et déploiement | À définir | S6 | S7 | Image Docker et application accessible |
| Documentation et présentation | À définir | S6 | S7 | README et présentation finale |

---

## 8. Questionnaire de cadrage

### Compréhension du besoin

**Q1. Quel problème concret votre agent résout-il, et comment ce problème est-il traité aujourd'hui sans agent IA ?**

Le problème est de savoir quand stocker l'énergie renouvelable en surplus, alors que la production solaire ou éolienne dépend de la météo et que la consommation dépend des usages. Sans agent IA, ces décisions se prennent souvent de façon réactive, c'est-à-dire une fois que le surplus ou le déficit est déjà constaté, ou à partir de règles fixes et de l'expérience d'un opérateur. Notre agent apporte de l'anticipation : il estime à l'avance la production et la consommation, et recommande une action avant que la situation ne se présente.

**Q2. Qui est l'utilisateur final de votre agent, et comment interagit-il avec lui au quotidien ?**

L'utilisateur final est un gestionnaire de réseau ou de site (micro-réseau, site industriel) chargé d'équilibrer production et consommation. Il ouvre l'interface web, choisit un site et une période, puis consulte les courbes de prévision et la liste des décisions recommandées (stocker ou ne pas stocker). L'agent ne pilote aucun équipement : il fournit des recommandations que l'utilisateur peut suivre ou non.

**Q3. Quelle valeur ajoutée apporte l'agent par rapport à une solution classique (script, règles fixes, recherche manuelle) ?**

Une règle fixe ne tient pas compte de ce qui va se passer : elle réagit à la situation présente. Notre agent s'appuie sur un modèle entraîné sur l'historique, la météo et l'heure pour prévoir la production et la consommation à venir, ce qui permet de décider à l'avance. La valeur ajoutée se mesure en comparant les prévisions du modèle à une référence simple (par exemple « même valeur qu'hier à la même heure ») et la qualité des décisions à celles qui auraient été prises avec les valeurs réelles.

### Raisonnement et comportement de l'agent

**Q4. Quelles sont les entrées de l'agent et quelles sorties produit-il ? Donnez un exemple complet d'interaction.**

Les entrées sont l'historique de consommation et de production, la météo, l'heure et le prix de l'électricité, plus le site et la période choisis par l'utilisateur. Les sorties sont les prévisions de production et de consommation, et une décision (« Stocker » ou « Ne pas stocker ») pour chaque pas de 15 minutes. Exemple illustratif : l'utilisateur sélectionne un site pour une journée ensoleillée. À 12h30, le modèle prévoit une production de 120 kW et une consommation de 80 kW. L'agent calcule un surplus de 40 kW et recommande « Stocker ». À 20h00, la production prévue est de 10 kW pour 90 kW de consommation : le déficit conduit à « Ne pas stocker ». L'interface affiche ces courbes et cette chronologie de décisions.

**Q5. Quelles décisions l'agent prend-il de façon autonome, et quels outils externes appelle-t-il pour y parvenir (recherche, base de données, exécution de code, API) ?**

L'agent décide seul, à chaque pas de 15 minutes, de recommander ou non le stockage, en comparant la production et la consommation prévues. Il peut tenir compte du prix de l'électricité, par exemple pour ne pas stocker un surplus faible quand le prix est élevé. Ses « outils » sont internes : le modèle de prévision et l'accès aux données du dataset. Il n'appelle pas d'API externe ni de moteur de recherche.

**Q6. Quel type de mémoire votre agent utilise-t-il (contexte de conversation, mémoire à long terme, base vectorielle) et pourquoi ?**

L'agent n'a pas de mémoire de conversation ni de base vectorielle, car il n'y a pas de dialogue. Sa seule « mémoire » est l'historique récent de mesures (valeurs passées de consommation, de production et de météo) fourni au modèle de prévision comme variables d'entrée. Ce choix suffit pour des séries temporelles et garde le projet simple.

### Données

**Q7. Décrivez la qualité de vos données : valeurs manquantes, bruit, déséquilibre, biais potentiels. Quelles étapes de préparation sont prévues ?**

Ce sont des mesures réelles de capteurs, donc des valeurs manquantes, des valeurs aberrantes ou du bruit sont possibles et seront à vérifier après téléchargement. Les 55 points du réseau sont hétérogènes (consommation, parcs solaires, parcs éoliens), ce qui exige de les traiter séparément ou de choisir un sous-ensemble. Les étapes prévues sont : nettoyage et traitement des valeurs manquantes, alignement des pas de 15 minutes, jointure avec la météo et les prix, création de variables temporelles (heure, jour de la semaine) et de valeurs passées, puis séparation chronologique entre entraînement et test pour éviter de « tricher » avec le futur.

**Q8. Quelles sont les limites de votre dataset, et comment ces limites influencent-elles les résultats attendus de l'agent ?**

Le dataset ne contient pas de données de batterie, et nous avons choisi de ne pas simuler de batterie : l'agent recommande donc de stocker ou non, sans calculer l'état de charge ni les limites de capacité. Les données viennent du réseau néerlandais, avec un climat, des usages et des prix différents d'autres pays comme le Maroc, donc le modèle ne se généralise pas directement à une autre région sans réentraînement. Enfin, la période couverte est limitée, ce qui peut réduire la précision sur des situations rares (événements météo exceptionnels).

### Architecture et choix techniques

**Q9. Justifiez le choix de votre framework d'agents et de votre modèle LLM. Quelles alternatives avez-vous écartées et pourquoi ?**

Nous n'utilisons ni framework d'agents ni LLM dans le cœur du projet, car le problème se résout avec de la prévision (Random Forest ou XGBoost) et des règles de décision, plus fiables et plus faciles à expliquer. Nous avons écarté les frameworks d'orchestration de type LangChain ou LangGraph, qui ajouteraient de la complexité sans améliorer les décisions. Nous avons aussi écarté l'optimisation par programmation linéaire avec simulation de batterie, jugée trop complexe pour ce projet, ainsi que l'apprentissage par renforcement, difficile à rendre fiable. Si l'enseignant exige un LLM, nous pourrions l'ajouter pour expliquer les décisions en langage naturel.

**Q10. Comment votre architecture gère-t-elle les erreurs (outil indisponible, réponse du LLM incohérente, données manquantes) ?**

Pour les données manquantes, nous les complétons (par exemple par interpolation) ou nous ignorons les pas de temps concernés, en le signalant à l'utilisateur. Si le modèle de prévision est indisponible ou échoue, l'agent peut se rabattre sur une prévision de référence simple (valeur de la veille à la même heure). En l'absence de prévision fiable, la décision par défaut est « Ne pas stocker », qui est la plus prudente. Les erreurs sont enregistrées via la journalisation Python. Il n'y a pas de LLM, donc pas de risque de réponse incohérente de ce côté.

### Déploiement

**Q11. Décrivez l'environnement de déploiement cible. Comment un utilisateur accède-t-il à l'agent une fois déployé ?**

L'application Streamlit sera empaquetée dans un conteneur Docker et pourra s'exécuter en local ou sur un hébergement gratuit comme Streamlit Community Cloud. L'utilisateur y accède depuis un navigateur web via une URL, sans rien installer. Le modèle de prévision sera entraîné au préalable et chargé au démarrage de l'application.

**Q12. Quels sont les coûts d'exploitation attendus (appels au LLM, hébergement, stockage) et comment comptez-vous les maîtriser ? Que se passe-t-il si le nombre d'utilisateurs augmente ?**

Les coûts sont très faibles : pas d'appel à un LLM, donc pas de coût par requête, et un hébergement gratuit ou local suffit pour un prototype. Le dataset (environ 650 Mo) et des modèles légers comme Random Forest ou XGBoost restent gérables sur un ordinateur portable. Si le nombre d'utilisateurs augmente, nous pourrions précalculer les prévisions plutôt que de les recalculer à chaque visite, et déployer plusieurs instances du conteneur Docker.

### Évaluation

**Q13. Quelles métriques utiliserez-vous pour évaluer votre agent (exactitude, pertinence des réponses, temps de réponse, taux de résolution) et quel est votre critère de réussite ?**

Pour les prévisions, nous utiliserons la MAE et la RMSE, calculées sur des données de test chronologiques et comparées à une référence simple (valeur d'hier à la même heure). Pour les décisions, nous mesurerons la part des décisions identiques à celles qu'aurait prises l'agent avec les valeurs réelles. Le temps de réponse de l'interface sera aussi observé. Le critère de réussite est que le modèle fasse mieux que la référence simple et que le taux de bonnes décisions soit élevé ; le seuil exact sera fixé après les premiers résultats.

**Q14. Quels tests prévoyez-vous (tests unitaires, scénarios de bout en bout, jeu de questions de référence) et comment seront-ils automatisés ?**

Nous prévoyons des tests unitaires avec pytest sur la règle de décision (surplus donne « Stocker », déficit donne « Ne pas stocker », cas d'égalité) et sur les fonctions de préparation des données. Un scénario de bout en bout sur une journée d'exemple vérifiera la chaîne complète : données, prévision, décision, affichage. Ces tests seront lancés automatiquement à chaque modification du dépôt grâce à GitHub Actions.

### Risques

**Q15. Identifiez les principaux risques de votre projet (hallucinations, sécurité, fuite de données, éthique, dépendance aux API externes) et décrivez les mesures prévues pour chacun.**

Le risque principal est l'erreur de prévision, qui conduit à une mauvaise recommandation : nous la mesurons avec la MAE et la RMSE et nous la comparons à une référence simple. Un second risque est la fuite d'information du futur vers l'entraînement, évitée par une séparation chronologique des données. Le biais géographique (données néerlandaises) est signalé comme limite de généralisation. La dépendance à une source externe est limitée en conservant une copie locale du dataset. Les hallucinations ne s'appliquent pas, faute de LLM. Les données sont publiques, donc le risque de fuite de données personnelles est faible. Sur le plan éthique, l'agent ne fait que recommander et ne pilote aucun équipement réel.

---

## 9. Liste de vérification avant de remettre

- [ ] Le fichier est nommé selon la convention `NomBinome_ProjetXX.md`
- [ ] Les informations des deux membres et le groupe sont renseignés
- [ ] Le numéro et l'intitulé du projet correspondent exactement à la liste officielle
- [ ] Le descriptif fait entre 150 et 300 mots et précise le périmètre
- [ ] Le dataset est joint (CSV) ou le lien est fonctionnel, avec description des colonnes
- [ ] La maquette est incluse (lien ou image) ainsi que le schéma d'architecture
- [ ] Les deux tableaux de technologies (développement et déploiement) sont remplis avec justifications
- [ ] La répartition des tâches et le calendrier sont complétés
- [ ] Les 15 questions ont reçu une réponse détaillée
- [ ] Le document a été relu par les deux membres du binôme
