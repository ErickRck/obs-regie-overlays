#!/usr/bin/env python3
"""
Mini-serveur pour les overlays OBS (église / podcast).

- Aucune dépendance externe : uniquement la bibliothèque standard de Python.
- Sert un panneau de contrôle (dashboard) + les overlays HTML.
- Garde en mémoire l'état courant (compte à rebours, bandeau nom, verset, PiP)
  et le sauvegarde dans etat.json pour le retrouver au redémarrage.

Lancement :
    python3 serveur.py
puis ouvrir http://localhost:8910 dans un navigateur (panneau de contrôle).
Dans OBS, ajouter des « Sources navigateur » pointant vers :
    http://localhost:8910/countdown.html
    http://localhost:8910/lower-third.html
    http://localhost:8910/verset.html
    http://localhost:8910/pip.html
"""

import argparse
import base64
import json
import os
import re
import secrets
import socket
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = 8910
TAILLE_MAX_UPLOAD = 25 * 1024 * 1024  # 25 Mo par image
DOSSIER = os.path.dirname(os.path.abspath(__file__))
DOSSIER_PUBLIC = os.path.join(DOSSIER, "public")
DOSSIER_UPLOADS = os.path.join(DOSSIER, "uploads")
DOSSIER_BACKUPS = os.path.join(DOSSIER, "backups")
FICHIER_CONFIG = os.path.join(DOSSIER, "config.json")
# Bibles : tout fichier « bible*.json » du dossier est une version disponible.
# (bible-lsg.json = LSG complète déposée ; bible.json = extrait de démo.)
_cache_versions = {}   # nom_fichier -> {"id", "version", "mtime"}


def _label_fichier(nom):
    """Nom de version déduit du fichier : bible-kjv.json -> « KJV »."""
    base = re.sub(r"\.json$", "", nom)
    base = re.sub(r"^bible-?", "", base)
    return base.upper() if base else "Bible"


def lister_bibles():
    """Liste les versions de Bible disponibles (fichiers bible*.json), triées."""
    versions = []
    for nom in sorted(os.listdir(DOSSIER)):
        if not re.match(r"^bible.*\.json$", nom):
            continue
        chemin = os.path.join(DOSSIER, nom)
        try:
            mtime = os.path.getmtime(chemin)
        except OSError:
            continue
        cache = _cache_versions.get(nom)
        if not cache or cache["mtime"] != mtime:
            label = _label_fichier(nom)
            try:
                with open(chemin, encoding="utf-8") as f:
                    d = json.load(f)
                if isinstance(d, dict):
                    label = d.get("version") or d.get("Version") or d.get("Abbreviation") or label
            except (json.JSONDecodeError, OSError):
                pass
            cache = {"id": nom, "version": label, "mtime": mtime}
            _cache_versions[nom] = cache
        versions.append({"id": cache["id"], "version": cache["version"]})
    return versions


def chemin_bible(version_id):
    """Chemin d'un fichier Bible, en validant l'id contre la liste connue (anti-traversée)."""
    ids = {v["id"] for v in lister_bibles()}
    if version_id and version_id in ids:
        return os.path.join(DOSSIER, version_id)
    # Par défaut : la plus complète si présente, sinon la première.
    for prefere in ("bible-lsg.json", "bible.json"):
        if prefere in ids:
            return os.path.join(DOSSIER, prefere)
    return os.path.join(DOSSIER, next(iter(ids))) if ids else None

# Réglages réseau / sécurité (définis au démarrage dans main()).
MOT_DE_PASSE = ""      # code d'accès au panneau (actif seulement en mode réseau)
AUTH_REQUISE = False   # True si on exige le mot de passe (mode --reseau)
FICHIER_ETAT = os.path.join(DOSSIER, "etat.json")

# État par défaut ---------------------------------------------------------
ETAT_DEFAUT = {
    "countdown": {
        "visible": True,
        "titre": "Le culte commence dans",
        "message_fin": "Bienvenue !",
        "cible_ms": None,          # horodatage (ms) de la fin du compte à rebours
    },
    "lowerthird": {
        "visible": False,
        "nom": "Pasteur Bruno Kalenda",
        "sous_titre": "Église Évangélique Espérance en Dieu",
    },
    "verset": {
        "visible": False,
        "reference": "",    # référence version principale (ex. « Jean 3:16 »)
        "texte": "",        # texte version principale (affiché en haut)
        "reference2": "",   # référence version secondaire (ex. « John 3:16 »)
        "texte2": "",       # texte version secondaire (affiché en bas, si présent)
        "liste": [],        # bibliothèque / passage : [{reference, texte, reference2, texte2}, ...]
        "index": 0,         # position courante dans la liste (pour Précédent/Suivant)
        "v1": "",           # version principale choisie (id fichier) — mémorisée
        "v2": "",           # version secondaire choisie ("" = aucune) — mémorisée
    },
    "affiche": {
        "visible": False,
        "url": "",           # image actuellement affichée (dans /uploads/)
        "ajustement": "contain",  # "contain" (affiche entière) ou "cover" (plein cadre)
        "bibliotheque": [],  # images importées : [{id, nom, url}, ...]
        "diaporama": False,  # défilement automatique des images de la bibliothèque
        "intervalle": 8,     # secondes entre deux images (mode diaporama)
    },
    "horloge": {
        "visible": False,
        "mode": "heure",       # "heure" (horloge) ou "chrono" (minuteur de segment)
        "secondes": True,       # afficher les secondes (mode heure)
        "position": "haut-droite",  # coin de l'écran
        "chrono_base_ms": 0,    # temps déjà écoulé accumulé (en pause)
        "chrono_depart_ms": None,  # timestamp de démarrage (null = en pause)
    },
    "logo": {
        "visible": False,
        "url": "",             # image du logo (choisie dans la bibliothèque)
        "position": "haut-gauche",
        "taille": 12,          # hauteur en % de l'écran
        "opacite": 90,         # opacité en %
    },
    "qr": {
        "visible": False,
        "contenu": "https://esperanceendieu.org",  # URL ou texte encodé dans le QR
        "legende": "Scannez-moi",
        "position": "bas-droite",
        "taille": 240,         # taille du QR en pixels
    },
    "chant": {
        "visible": False,
        "titre": "",         # titre du chant (affiché discrètement)
        "slide": "",         # texte de la diapo actuellement affichée
        "slides": [],        # diapos du chant courant (strophes / refrains)
        "index": 0,
        "bibliotheque": [],  # chants enregistrés : [{titre, slides:[...]}]
    },
    "ticker": {
        "visible": True,
        "texte": (
            "Bienvenue à l'Église Évangélique Espérance en Dieu   ✦   "
            "Cultes : Dimanche 08h30 · Mercredi & Vendredi 16h30 · Dévotion matinale 06h00 (lun–ven)   ✦   "
            "N° 07, Av. Mwaya Fatuma, Golf Plateau (annexe) — Lubumbashi, RDC   ✦   "
            "Contact : +243 99 70 39 783 · +243 85 44 04 339   ✦   "
            "centre.esperanceendieu@gmail.com   ✦   "
            "Une communauté de foi, d'espérance et d'amour"
        ),
        "titre": "INFOS",          # petite étiquette à gauche du bandeau
        "vitesse": 90,              # vitesse de défilement en pixels/seconde
    },
    "pip": {
        "couleur_bord": "#8c1c33",
        "epaisseur": 4,
        "rayon": 16,
        "ombre": True,
        "label": "",
    },
}

_verrou = threading.Lock()

NB_BACKUPS_MAX = 30           # on garde les 30 dernières sauvegardes
INTERVALLE_BACKUP = 600       # une sauvegarde horodatée au plus toutes les 10 min
_dernier_backup = 0.0         # horodatage de la dernière sauvegarde (monotonic)


def _lire_json(chemin):
    """Lit un JSON ; renvoie le dict ou None si illisible/corrompu."""
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def _fusionner_defauts(donnees):
    """Complète les données chargées avec les valeurs par défaut manquantes."""
    etat = {k: dict(v) for k, v in ETAT_DEFAUT.items()}
    for section, valeurs in (donnees or {}).items():
        if section in etat and isinstance(valeurs, dict):
            etat[section].update(valeurs)
    return etat


def charger_etat():
    # 1) Fichier principal.
    donnees = _lire_json(FICHIER_ETAT) if os.path.exists(FICHIER_ETAT) else None
    if donnees is not None:
        return _fusionner_defauts(donnees)
    # 2) Fichier principal absent/corrompu : on restaure la sauvegarde la plus récente valide.
    if os.path.isdir(DOSSIER_BACKUPS):
        for nom in sorted(os.listdir(DOSSIER_BACKUPS), reverse=True):
            donnees = _lire_json(os.path.join(DOSSIER_BACKUPS, nom))
            if donnees is not None:
                print(f"  ↻ État restauré depuis la sauvegarde : {nom}")
                return _fusionner_defauts(donnees)
    # 3) Rien de récupérable : valeurs par défaut.
    return {k: dict(v) for k, v in ETAT_DEFAUT.items()}


def _ecrire_json_atomique(chemin, obj):
    """Écrit via un fichier temporaire puis remplace : jamais de fichier à moitié écrit."""
    tmp = chemin + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, chemin)   # remplacement atomique


def _faire_backup(etat):
    """Copie horodatée dans backups/, en ne gardant que les plus récentes."""
    try:
        os.makedirs(DOSSIER_BACKUPS, exist_ok=True)
        horodatage = datetime.now().strftime("%Y%m%d-%H%M%S")
        _ecrire_json_atomique(os.path.join(DOSSIER_BACKUPS, f"etat-{horodatage}.json"), etat)
        sauvegardes = sorted(n for n in os.listdir(DOSSIER_BACKUPS)
                             if n.startswith("etat-") and n.endswith(".json"))
        for vieille in sauvegardes[:-NB_BACKUPS_MAX]:
            try:
                os.remove(os.path.join(DOSSIER_BACKUPS, vieille))
            except OSError:
                pass
    except OSError:
        pass


def sauver_etat(etat):
    global _dernier_backup
    try:
        _ecrire_json_atomique(FICHIER_ETAT, etat)
    except OSError:
        return
    # Sauvegarde horodatée, au plus une fois par intervalle (évite de saturer le disque).
    maintenant = time.monotonic()
    if maintenant - _dernier_backup >= INTERVALLE_BACKUP:
        _dernier_backup = maintenant
        _faire_backup(etat)


ETAT = charger_etat()

TYPES_MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}

EXT_IMAGES_OK = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def charger_config():
    if os.path.exists(FICHIER_CONFIG):
        try:
            with open(FICHIER_CONFIG, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def sauver_config(cfg):
    try:
        with open(FICHIER_CONFIG, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def ip_locale():
    """Devine l'adresse IP de ce Mac sur le réseau local (sans rien envoyer)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def nom_fichier_sur(nom):
    """Nettoie un nom de fichier (retire chemins et caractères douteux)."""
    base = os.path.basename(nom or "image")
    base = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return base[:80] or "image"


def prochain_id(bibliotheque):
    return (max((m.get("id", 0) for m in bibliotheque), default=0) + 1)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # silencieux

    def _envoyer_json(self, obj, code=200):
        corps = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(corps)

    def _servir_fichier(self, chemin_rel):
        if chemin_rel in ("", "/"):
            chemin_rel = "dashboard.html"
        chemin_rel = chemin_rel.lstrip("/")
        chemin = os.path.normpath(os.path.join(DOSSIER_PUBLIC, chemin_rel))
        # Empêche de sortir du dossier public
        if not chemin.startswith(DOSSIER_PUBLIC) or not os.path.isfile(chemin):
            self.send_error(404, "Fichier introuvable")
            return
        ext = os.path.splitext(chemin)[1].lower()
        with open(chemin, "rb") as f:
            corps = f.read()
        self.send_response(200)
        self.send_header("Content-Type", TYPES_MIME.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def _servir_upload(self, chemin_rel):
        chemin_rel = chemin_rel[len("/uploads/"):].lstrip("/")
        chemin = os.path.normpath(os.path.join(DOSSIER_UPLOADS, chemin_rel))
        if not chemin.startswith(DOSSIER_UPLOADS) or not os.path.isfile(chemin):
            self.send_error(404, "Image introuvable")
            return
        ext = os.path.splitext(chemin)[1].lower()
        with open(chemin, "rb") as f:
            corps = f.read()
        self.send_response(200)
        self.send_header("Content-Type", TYPES_MIME.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def _lire_corps_json(self):
        longueur = int(self.headers.get("Content-Length", 0))
        if longueur > TAILLE_MAX_UPLOAD + 2 * 1024 * 1024:
            return None
        brut = self.rfile.read(longueur) if longueur else b"{}"
        try:
            return json.loads(brut.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None

    def _auth_ok(self):
        """Vrai si l'écriture est autorisée (mot de passe correct, ou pas requis)."""
        if not AUTH_REQUISE:
            return True
        return secrets.compare_digest(self.headers.get("X-Auth", ""), MOT_DE_PASSE)

    def do_GET(self):
        if self.path.startswith("/api/state"):
            with _verrou:
                self._envoyer_json(ETAT)
            return
        if self.path.startswith("/api/config"):
            # Indique au panneau s'il doit demander un mot de passe.
            self._envoyer_json({"auth_requise": AUTH_REQUISE})
            return
        if self.path.startswith("/api/bibles"):
            # Liste des versions disponibles.
            self._envoyer_json({"versions": lister_bibles()})
            return
        if self.path.startswith("/api/bible"):
            # Sert une version précise (?v=nom) ou la version par défaut.
            params = parse_qs(urlparse(self.path).query)
            version_id = params.get("v", [None])[0]
            fichier = chemin_bible(version_id)
            if fichier and os.path.isfile(fichier):
                with open(fichier, "rb") as f:
                    corps = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(corps)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(corps)
            else:
                self._envoyer_json({"disponible": False})
            return
        chemin = self.path.split("?", 1)[0]
        if chemin.startswith("/uploads/"):
            self._servir_upload(chemin)
            return
        self._servir_fichier(chemin)

    def do_POST(self):
        if self.path.startswith("/api/login"):
            donnees = self._lire_corps_json() or {}
            ok = (not AUTH_REQUISE) or secrets.compare_digest(
                str(donnees.get("mdp", "")), MOT_DE_PASSE)
            self._envoyer_json({"ok": ok}, 200 if ok else 401)
            return
        # Toutes les écritures ci-dessous exigent l'authentification.
        if not self._auth_ok():
            self._envoyer_json({"ok": False, "erreur": "Mot de passe requis"}, 401)
            return
        if self.path.startswith("/api/upload"):
            self._traiter_upload()
            return
        if self.path.startswith("/api/delete-media"):
            self._traiter_suppression()
            return
        if not self.path.startswith("/api/update"):
            self.send_error(404)
            return
        maj = self._lire_corps_json()
        if maj is None:
            self._envoyer_json({"ok": False, "erreur": "JSON invalide"}, 400)
            return
        with _verrou:
            for section, valeurs in maj.items():
                if section in ETAT and isinstance(valeurs, dict):
                    ETAT[section].update(valeurs)
            sauver_etat(ETAT)
            self._envoyer_json({"ok": True, "etat": ETAT})

    def _traiter_upload(self):
        """Reçoit {nom, data} (data = base64 de l'image), sauvegarde le fichier."""
        donnees = self._lire_corps_json()
        if not donnees or "data" not in donnees:
            self._envoyer_json({"ok": False, "erreur": "Données manquantes"}, 400)
            return
        nom = nom_fichier_sur(donnees.get("nom", "image.png"))
        ext = os.path.splitext(nom)[1].lower()
        if ext not in EXT_IMAGES_OK:
            self._envoyer_json({"ok": False, "erreur": "Format d'image non pris en charge"}, 400)
            return
        try:
            octets = base64.b64decode(donnees["data"], validate=True)
        except Exception:
            self._envoyer_json({"ok": False, "erreur": "Image illisible"}, 400)
            return
        if len(octets) > TAILLE_MAX_UPLOAD:
            self._envoyer_json({"ok": False, "erreur": "Image trop lourde (max 25 Mo)"}, 400)
            return
        os.makedirs(DOSSIER_UPLOADS, exist_ok=True)
        with _verrou:
            biblio = ETAT["affiche"]["bibliotheque"]
            mid = prochain_id(biblio)
            fichier = f"{mid}-{nom}"
            with open(os.path.join(DOSSIER_UPLOADS, fichier), "wb") as f:
                f.write(octets)
            media = {"id": mid, "nom": nom, "url": f"/uploads/{fichier}"}
            biblio.append(media)
            sauver_etat(ETAT)
            self._envoyer_json({"ok": True, "media": media, "etat": ETAT})

    def _traiter_suppression(self):
        donnees = self._lire_corps_json()
        if not donnees or "id" not in donnees:
            self._envoyer_json({"ok": False, "erreur": "id manquant"}, 400)
            return
        with _verrou:
            biblio = ETAT["affiche"]["bibliotheque"]
            cible = next((m for m in biblio if m.get("id") == donnees["id"]), None)
            if cible:
                # Supprime le fichier sur le disque (en restant dans /uploads).
                nom_f = os.path.basename(cible["url"])
                chemin = os.path.normpath(os.path.join(DOSSIER_UPLOADS, nom_f))
                if chemin.startswith(DOSSIER_UPLOADS) and os.path.isfile(chemin):
                    try:
                        os.remove(chemin)
                    except OSError:
                        pass
                biblio.remove(cible)
                if ETAT["affiche"]["url"] == cible["url"]:
                    ETAT["affiche"]["url"] = ""
                    ETAT["affiche"]["visible"] = False
                sauver_etat(ETAT)
            self._envoyer_json({"ok": True, "etat": ETAT})

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Auth")
        self.end_headers()


def configurer(args):
    """Prépare les réglages réseau / mot de passe à partir des options."""
    global MOT_DE_PASSE, AUTH_REQUISE, PORT
    PORT = args.port
    if not args.reseau:
        return "127.0.0.1"   # mode local : rien d'autre à faire

    AUTH_REQUISE = not args.sans_mdp
    if AUTH_REQUISE:
        cfg = charger_config()
        if args.mdp:                       # mot de passe fourni en option
            MOT_DE_PASSE = str(args.mdp)
            cfg["mot_de_passe"] = MOT_DE_PASSE
            sauver_config(cfg)
        elif cfg.get("mot_de_passe"):      # déjà enregistré
            MOT_DE_PASSE = str(cfg["mot_de_passe"])
        else:                              # premier lancement : on en génère un
            MOT_DE_PASSE = str(secrets.randbelow(9000) + 1000)  # code à 4 chiffres
            cfg["mot_de_passe"] = MOT_DE_PASSE
            sauver_config(cfg)
    return "0.0.0.0"


def main():
    import sys
    try:
        sys.stdout.reconfigure(line_buffering=True)  # affiche la bannière/mot de passe sans délai
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description="Serveur d'overlays OBS (église / podcast)")
    parser.add_argument("--reseau", action="store_true",
                        help="rend le panneau accessible depuis les autres ordinateurs du réseau local")
    parser.add_argument("--port", type=int, default=PORT, help=f"port d'écoute (défaut {PORT})")
    parser.add_argument("--mdp", help="définit/change le mot de passe du panneau (mode réseau)")
    parser.add_argument("--sans-mdp", action="store_true",
                        help="mode réseau SANS mot de passe (déconseillé)")
    args = parser.parse_args()

    hote = configurer(args)
    serveur = ThreadingHTTPServer((hote, PORT), Handler)

    print("=" * 64)
    print("  Serveur d'overlays OBS démarré !")
    print("=" * 64)
    print(f"  Sur ce Mac           : http://localhost:{PORT}")
    if args.reseau:
        ip = ip_locale()
        print(f"  Depuis un autre PC   : http://{ip}:{PORT}   (même réseau)")
        if AUTH_REQUISE:
            print()
            print(f"  🔑 MOT DE PASSE DU PANNEAU : {MOT_DE_PASSE}")
            print("     (modifiable avec : python3 serveur.py --reseau --mdp VOTRECODE)")
        else:
            print("  ⚠️  Accès réseau SANS mot de passe.")
        print()
        print("  ⚠️  Si macOS demande d'autoriser les connexions entrantes : cliquez « Autoriser ».")
    else:
        print("  (Mode local. Pour ouvrir au réseau : python3 serveur.py --reseau)")
    print()
    print("  À ajouter dans OBS comme « Sources navigateur » :")
    for nom in ("countdown", "lower-third", "verset", "ticker", "affiche",
                "chant", "horloge", "logo", "qr", "pip"):
        print(f"    http://localhost:{PORT}/{nom}.html")
    print()
    print("  (Laissez cette fenêtre ouverte pendant vos directs. Arrêt : Ctrl+C)")
    print("=" * 64)
    with _verrou:
        try:
            _ecrire_json_atomique(FICHIER_ETAT, ETAT)  # répare etat.json s'il était corrompu
        except OSError:
            pass
        _faire_backup(ETAT)   # snapshot de sécurité à chaque démarrage
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur. À bientôt !")
        serveur.shutdown()


if __name__ == "__main__":
    main()
