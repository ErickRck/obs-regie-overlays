#!/bin/bash
# Double-cliquez pour démarrer le serveur ACCESSIBLE DEPUIS LE RÉSEAU LOCAL.
# Un mot de passe sera affiché dans la fenêtre (à saisir sur les autres ordinateurs).
cd "$(dirname "$0")"
echo "Démarrage du serveur en mode réseau..."
python3 serveur.py --reseau
