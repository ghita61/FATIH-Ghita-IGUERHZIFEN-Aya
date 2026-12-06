# Installateur Windows (Inno Setup)

Produit `output/SmartGrid_Setup.exe` : installe l'application dans `%LOCALAPPDATA%\SmartGrid`
(sans droits administrateur), crée un environnement Python, installe `requirements.txt`
et ajoute un raccourci dans le menu Démarrer et sur le Bureau.

## Fabriquer l'installateur (sur Windows)
1. Installer Inno Setup 6 : https://jrsoftware.org/isinfo.php
2. Ouvrir `installer/smartgrid.iss`, puis menu Build > Compile.
3. Le fichier `installer/output/SmartGrid_Setup.exe` est créé.

## Utiliser l'installateur
Prérequis sur l'ordinateur cible : Python 3.10 ou plus récent (python.org, case « Add Python to PATH »)
et une connexion Internet pendant l'installation (téléchargement des bibliothèques).
Double-cliquer sur `SmartGrid_Setup.exe`, puis lancer « Smart Grid » depuis le raccourci.

## Important
Ne pas ajouter `installer/output/` à Git : l'exécutable pèse plus de 100 Mo (modèles inclus),
ce qui dépasse la limite de GitHub. Le fournir à part (lien de partage, release GitHub).
