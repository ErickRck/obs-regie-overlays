@echo off
REM Double-cliquez pour demarrer le serveur ACCESSIBLE DEPUIS LE RESEAU LOCAL.
REM Un mot de passe sera affiche dans la fenetre (a saisir sur les autres ordinateurs).
cd /d "%~dp0"
echo Demarrage du serveur en mode reseau...
where py >nul 2>nul
if %errorlevel%==0 (
  py serveur.py --reseau
) else (
  python serveur.py --reseau
)
pause
