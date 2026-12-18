@echo off
REM Double-cliquez sur ce fichier pour demarrer le serveur (mode local, ce PC seulement).
cd /d "%~dp0"
echo Demarrage du serveur d'overlays OBS...
where py >nul 2>nul
if %errorlevel%==0 (
  py serveur.py
) else (
  python serveur.py
)
pause
