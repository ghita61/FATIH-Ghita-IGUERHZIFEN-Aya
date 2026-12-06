@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo L'environnement Python est absent. Lancez d'abord setup_env.bat.
  pause
  exit /b 1
)
rem Evite la question "email" de Streamlit au premier lancement
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
  if not exist "%USERPROFILE%\.streamlit" mkdir "%USERPROFILE%\.streamlit"
  > "%USERPROFILE%\.streamlit\credentials.toml" echo [general]
  >> "%USERPROFILE%\.streamlit\credentials.toml" echo email = ""
)
echo Demarrage de l'application, une page va s'ouvrir dans le navigateur (http://localhost:8501).
echo Fermez cette fenetre pour arreter l'application.
".venv\Scripts\python.exe" -m streamlit run src\app.py --browser.gatherUsageStats false
