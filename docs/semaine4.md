# Fiche de suivi, semaine 4

Projet : Agent de gestion de réseau électrique (smart grid), équipe de 2 étudiants.
Jalon prévu : **résultats mesurés, code gelé, soutenance**. Statut : **en cours**.

## 1. Rappel des objectifs de la semaine

Tâches T16 à T19 du pipeline : résultats et limites, déploiement, rapport et README, présentation et démonstration.

## 2. État des tâches

| ID | Tâche | Responsable | Statut actuel | Preuve ou critère de fin |
| --- | --- | --- | --- | --- |
| T17 | Déploiement de l'application | Ghita | Terminée | Application sur Streamlit Community Cloud, adresse et commandes de lancement dans le README (`https://fatih-ghita-iguerhzifen-aya-cp5annv9drttqgmhhtxrsd.streamlit.app/`) |
| T16 | Résultats mesurés et analyse des limites | Ghita et Aya | En cours | Tableau (MAE, RMSE, précision, rappel) et analyse de la surestimation les jours nuageux |
| T18 | Rapport final et README | Ghita | À faire | Rapport et README relus par les deux membres |
| T19 | Présentation et démonstration | Aya | À faire | Démonstration répétée une fois de bout en bout sans erreur |

Le déploiement devait être fait par Membre A. Membre B l'a pris en charge pour équilibrer la charge, car Membre A avait terminé le test de la chaîne complète.

## 3. Résultats disponibles pour le rapport

| Cible | Modèle | MAE | RMSE |
| --- | --- | --- | --- |
| Production | Même heure la veille | 2,77e6 | 7,48e6 |
| Production | Random Forest | 1,80e6 | 4,88e6 |
| Consommation | Même heure la semaine précédente | 1,92e6 | 2,67e6 |
| Consommation | Random Forest | 1,35e6 | 1,96e6 |

Décisions de l'agent (8 832 pas) : exactitude 0,971, précision de « stocker » 0,728, rappel de « stocker » 0,821, 604 pas « stocker ».

Ces chiffres doivent être vérifiés contre la sortie finale de `python src/train.py` et de `python src/agent.py` avant le gel du code.

## 4. Limites à documenter dans le rapport

- Les données viennent d'un réseau néerlandais et couvrent une seule année (2024) : le modèle n'est pas transférable tel quel à un autre pays.
- La production du parc solaire est normalisée et anonymisée par Liander. Elle a été remise à l'échelle pour couvrir 50 % de la consommation annuelle : ce sont des valeurs relatives.
- Production et consommation viennent de deux points différents du réseau, combinés en un site simulé.
- La production est parfois surestimée les jours nuageux qui suivent un jour ensoleillé, et l'agent peut alors recommander « stocker » sans surplus réel.
- La précision globale de l'agent est gonflée par le déséquilibre des classes (environ 93 % de « ne pas stocker ») : il faut lire la précision et le rappel de « stocker ».
- Les données sont statiques : l'agent rejoue une période passée, il ne reçoit pas de mesures en direct.
- Hors périmètre : simulation de batterie, détection d'anomalies, LLM, plusieurs sites.

## 5. Répartition pour la fin du projet

- **Membre B :** résultats, limites, rapport complet, README du dépôt, mise à jour de la fiche de cadrage.
- **Membre A :** présentation et démonstration (avec capture d'écran de secours si le lien tombe).
- **Ensemble :** relecture croisée (chaque membre relit le travail de l'autre, vérification que les chiffres du rapport et des diapositives sont identiques), une répétition complète de la démonstration.

## 6. Risques

| Risque | Parade |
| --- | --- |
| Le lien de démonstration ne s'ouvre pas le jour de la soutenance | Lancer l'application en local avec la commande du README, ou utiliser les captures d'écran |
| Chiffres différents entre le rapport et la présentation | Un seul tableau de résultats, copié dans les deux |
| Le dépôt est privé et le professeur n'a pas accès | Le professeur est déjà collaborateur |

