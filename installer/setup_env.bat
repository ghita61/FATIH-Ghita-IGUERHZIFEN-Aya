@echo off
cd /d "%~dp0"
echo Creation de l'environnement Python...
where py >nul 2>nul && (py -3 -m venv .venv) || (python -m venv .venv)
if not exist ".venv\Scripts\python.exe" (
  echo ERREUR : impossible de creer l'environnement Python. Verifiez que Python 3.10+ est installe.
  pause
  exit /b 1
)
echo Installation des bibliotheques (cela peut prendre plusieurs minutes)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo ERREUR : l'installation des bibliotheques a echoue. Verifiez la connexion Internet puis relancez setup_env.bat.
  pause
  exit /b 1
)
echo Installation terminee.
exit /b 0
