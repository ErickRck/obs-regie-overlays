#!/bin/bash
# Double-cliquez sur ce fichier pour démarrer le serveur d'overlays.
# (Sur macOS : clic droit → Ouvrir la première fois si un avertissement s'affiche.)
cd "$(dirname "$0")"
echo "Démarrage du serveur d'overlays OBS..."
python3 serveur.py
