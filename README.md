# 🎥 Overlays OBS (cultes, conférences & podcasts)

Boîte à outils simple pour vos directs : compte à rebours, bandeau nom, versets
bibliques (multi-versions), paroles de chants, bande d'info, affiches, horloge,
logo, QR code, cadre picture-in-picture et changement de scène automatique.
Interface **français / anglais**. Aucune donnée n'est pré-remplie : vous saisissez
votre propre contenu.

Fonctionne sur **macOS et Windows**. Il faut seulement Python (déjà présent sur
macOS ; sur Windows, à installer une fois depuis python.org) et OBS.
Un autre ordinateur qui veut juste **piloter** le panneau n'a besoin que d'un
navigateur — rien à installer (voir « Piloter depuis un autre ordinateur »).

---

## 🚀 Démarrage en 3 étapes

### 1. Lancer le serveur des overlays
- **macOS** : double-cliquez sur **`start.command`**.
  > La première fois, macOS peut bloquer : **clic droit → Ouvrir → Ouvrir**.
- **Windows** : double-cliquez sur **`start.bat`**.
  > Nécessite Python (python.org). Rien d'autre à installer.

Une fenêtre s'ouvre et affiche les adresses à utiliser. **Laissez-la ouverte**
pendant tout le direct.

### 2. Ouvrir le panneau de contrôle
Dans votre navigateur, allez sur **http://localhost:8910**
C'est depuis cette page que vous pilotez tout en direct.

### 3. Ajouter les overlays dans OBS
Dans OBS, pour chaque overlay voulu :
**Sources → ➕ → Source navigateur → Créer**, puis collez l'URL :

| Overlay | URL | Taille conseillée |
|---------|-----|-------------------|
| Compte à rebours | `http://localhost:8910/countdown.html` | 1920 × 1080 |
| Bandeau nom | `http://localhost:8910/lower-third.html` | 1920 × 1080 |
| Verset biblique | `http://localhost:8910/verset.html` | 1920 × 1080 |
| Paroles de chants | `http://localhost:8910/chant.html` | 1920 × 1080 |
| Bande d'info déroulante | `http://localhost:8910/ticker.html` | 1920 × 1080 |
| Affiche / Orateur du jour | `http://localhost:8910/affiche.html` | 1920 × 1080 |
| Horloge / Minuteur | `http://localhost:8910/horloge.html` | 1920 × 1080 |
| Logo / Filigrane | `http://localhost:8910/logo.html` | 1920 × 1080 |
| QR code | `http://localhost:8910/qr.html` | 1920 × 1080 |
| Cadre PiP | `http://localhost:8910/pip.html` | taille de la vignette |

> Tous les textes (bandeau nom, bande d'info, versets…) se saisissent depuis le
> panneau — rien n'est pré-rempli.

> 💡 Laissez la case « fond transparent » cochée (par défaut). La vidéo
> apparaît derrière l'overlay.

---

## 🎛️ Utilisation pendant le direct

Tout se pilote depuis **http://localhost:8910** :

- **⏱️ Compte à rebours** — réglez la durée (ex. 5 min), cliquez *Démarrer*.
  À la fin, le message « Bienvenue ! » s'affiche. Boutons *Afficher / Masquer*.
- **🏷️ Bandeau nom** — tapez le nom + sous-titre, *Mettre à jour*, puis
  *Afficher* quand l'orateur parle, *Masquer* ensuite.
- **📖 Verset (mode EasyWorship)** — dans *Chercher un passage*, tapez une
  référence : un **verset** (`Jean 3:16`), une **plage** (`Jean 3:16-20`) ou un
  **chapitre entier** (`Psaume 23`, `Jean 3`). Chaque verset devient une diapo :
  *Charger*, puis **défilez verset par verset** avec **◀ Précédent / Suivant ▶**
  ou les **flèches ← →** (ou en cliquant dans la liste). Chaque diapo affiche sa
  référence (ex. « Jean 3:16 »). On peut aussi saisir un texte à la main, ou
  coller un passage libre via *Importer un passage* (une ligne = `Réf | Texte`).
  **Deux versions** : choisissez une *version principale* (affichée en haut) et,
  si vous voulez, une *version secondaire* (affichée en dessous). Le passage est
  chargé dans les deux d'un coup, et la 2ᵉ version suit le défilement. Chaque
  version montre **sa propre référence** (ex. « Jean 3:16 » / « John 3:16 »). La
  **LSG** est pré-sélectionnée par défaut, et votre choix de versions est
  **mémorisé** (retrouvé au redémarrage).
- **🔳 QR code** — affiche un QR vers votre site, votre chaîne YouTube ou la page
  de dons, avec une légende. *(La génération de l'image nécessite une connexion
  internet.)*
- **🎵 Paroles de chants** — tapez le titre et les paroles (une **ligne vide**
  sépare chaque diapo), *Charger ce chant*, puis avancez avec **Diapo préc. /
  suiv.** (ou les flèches ← →). *Enregistrer* garde le chant dans la bibliothèque
  pour le recharger plus tard.
- **📰 Bande d'info** — bandeau déroulant en bas d'écran (annonces, horaires,
  contacts…). Séparez vos messages par «&nbsp;✦&nbsp;» et réglez la vitesse en
  px/seconde.
- **🖼️ Affiche / Orateur du jour** — *Importez* une ou plusieurs images
  (affiches paysage, visuel de l'orateur). Elles s'ajoutent à la **bibliothèque**
  (vignettes) ; cliquez sur l'une pour l'afficher, puis *Afficher*. Choisissez
  *Affiche entière* (sans rognage) ou *Plein cadre*. Cochez **Diaporama
  automatique** pour les faire défiler toutes seules (intervalle réglable).
  Les images importées sont conservées dans le dossier `uploads/`.
- **⏱️ Horloge / Minuteur** — affiche l'heure dans un coin, ou un **minuteur de
  segment** (chronomètre) avec *Démarrer / Pause / Zéro* — pratique pour minuter
  un podcast. Position et secondes réglables.
- **🏷️ Logo / Filigrane** — un logo permanent dans un coin. Importez l'image via
  « Affiche / Orateur », puis choisissez-la ici ; réglez la position, la taille
  et l'opacité.
- **🖼️ Cadre PiP** — réglez couleur, épaisseur, coins arrondis, étiquette.
  Dans OBS, placez votre caméra/invité **derrière** cette source, à la bonne taille.

Les changements sont **instantanés** dans OBS (mise à jour toutes les ½ seconde).

### Confort de régie
- **👁️ Aperçu** : en haut du panneau, une vignette montre le rendu **exactement
  comme à l'antenne** (tous les overlays superposés), sans ouvrir OBS.
- **🛑 Tout masquer** : le bouton rouge en haut (ou la touche **Échap**) cache
  tous les overlays d'un coup.
- **⌨️ Raccourcis** : **Échap** = tout masquer ; **← / →** = diapo de chant ou
  verset précédent/suivant.
- **📱 Téléphone/tablette** : le panneau s'adapte aux petits écrans (gros boutons
  tactiles) pour piloter depuis la scène via le réseau.

---

## 🌐 Piloter depuis un autre ordinateur (réseau local)

Vous pouvez laisser ce Mac faire tourner le serveur + OBS, et piloter le panneau
depuis un autre ordinateur du **même réseau Wi-Fi/LAN**.

1. Double-cliquez sur **`demarrer-reseau.command`** (macOS) ou
   **`demarrer-reseau.bat`** (Windows), au lieu du lanceur normal.
2. La fenêtre affiche l'adresse à utiliser et un **mot de passe** :
   ```
   Depuis un autre PC : http://10.56.206.138:8910   (même réseau)
   🔑 MOT DE PASSE DU PANNEAU : 1234
   ```
3. Si macOS demande d'**autoriser les connexions entrantes** → cliquez *Autoriser*.
4. Sur l'autre ordinateur, ouvrez cette adresse et saisissez le mot de passe.

**Changer le mot de passe** (il est retenu dans `config.json`) :
```
python3 serveur.py --reseau --mdp VOTRECODE
```

> - Les **overlays** (ce qui s'affiche dans OBS) restent libres ; seul le
>   **panneau de contrôle** demande le mot de passe.
> - Fonctionne uniquement sur le réseau local, pas depuis Internet.
> - L'adresse IP peut changer après un redémarrage de la box : relisez-la dans
>   la fenêtre au démarrage.

## 🔀 Changement de scène automatique (script OBS)

Ce module s'installe directement dans OBS (pas besoin du serveur) :

1. OBS → **Outils → Scripts → ➕**
2. Choisissez `obs-scripts/auto_scene_switch.py`
3. Dans le panneau à droite :
   - **Scène de départ** = votre écran d'attente
   - **Scène cible** = votre scène « live »
   - Cochez *Basculer automatiquement* et réglez le délai (ex. 5 min)
4. (Optionnel) **Paramètres → Raccourcis clavier** → cherchez
   *« Basculer Attente / Live »* pour alterner d'une touche.

> ⚠️ OBS doit avoir le support Python activé
> (**Outils → Scripts → onglet Python Settings**). Si besoin, pointez vers
> votre dossier Python.

---

## 📁 Contenu du projet

```
obs-plugins/
├── start.command / .bat     ← démarrer (mode local) — macOS / Windows
├── demarrer-reseau.command / .bat ← démarrer en mode réseau — macOS / Windows
├── serveur.py               ← mini-serveur (overlays + panneau)
├── bible.json               ← versets (extrait LSG ; remplaçable par une Bible complète)
├── etat.json                ← données sauvegardées (créé automatiquement)
├── config.json              ← mot de passe réseau (créé automatiquement)
├── backups/                 ← sauvegardes horodatées (créé automatiquement)
├── public/
│   ├── dashboard.html        ← panneau de contrôle (style dashboard admin du site)
│   ├── countdown.html        ← overlay compte à rebours
│   ├── lower-third.html      ← overlay bandeau nom
│   ├── verset.html           ← overlay verset
│   ├── chant.html            ← overlay paroles de chants
│   ├── ticker.html           ← overlay bande d'info déroulante
│   ├── affiche.html          ← overlay affiche / orateur du jour
│   ├── horloge.html          ← overlay horloge / minuteur
│   ├── logo.html             ← overlay logo / filigrane
│   ├── qr.html               ← overlay QR code
│   ├── pip.html              ← overlay cadre PiP
│   ├── style.css             ← styles des overlays
│   └── common.js             ← logique partagée
├── uploads/                  ← images importées (créé automatiquement)
└── obs-scripts/
    └── auto_scene_switch.py  ← script OBS changement de scène
```

## 💾 Vos données sont conservées
Tout ce que vous saisissez (versets, liste/passage, bande d'info, affiches,
réglages) est enregistré dans `etat.json` **à chaque modification** et rechargé
au démarrage — **rien n'est perdu au redémarrage**. Les images importées restent
dans `uploads/`.

En plus, pour votre tranquillité :
- **Écriture sécurisée** : le fichier n'est jamais écrit à moitié, même en cas
  de coupure de courant.
- **Sauvegardes automatiques** : des copies horodatées sont gardées dans
  `backups/` (les 30 dernières). Si `etat.json` était endommagé, la dernière
  sauvegarde valide est **restaurée automatiquement** au démarrage.
- **Sauvegarde manuelle** : il suffit de copier le dossier `obs-plugins` entier.

## 📖 Charger une Bible complète (recherche par référence)

Le projet contient un fichier **`bible.json`** avec seulement **quelques versets
de démonstration** (Louis Segond 1910). Pour chercher n'importe quel verset,
remplacez-le par une Bible complète au **même format** :

```json
{
  "version": "Louis Segond 1910",
  "livres": {
    "Jean":    { "3": { "16": "Car Dieu a tant aimé le monde…" } },
    "Psaumes": { "23": { "1": "L'Éternel est mon berger…", "2": "…" } }
  }
}
```

- Structure : `livres` → **nom du livre** → **numéro de chapitre** → **numéro de
  verset** → texte.
- La **Louis Segond 1910** est dans le domaine public ; on en trouve des versions
  JSON librement en ligne.
- **Deux formats sont reconnus automatiquement** : celui ci-dessus
  (`livres → chapitre → verset`), **et** le format `Testaments → Books → Chapters
  → Verses` (clé `Text`) — c'est celui du fichier **`bible-lsg.json`** déjà
  présent (LSG complète, 66 livres).
- Le serveur utilise en priorité `bible-lsg.json` (Bible complète) s'il est là,
  sinon l'extrait `bible.json`. Le gros fichier `bible-lsg.json` n'est pas
  versionné dans git (c'est une donnée locale) ; `bible.json` reste comme secours.
- Les abréviations (`Jn`, `Ps`, `Mt`…) et les accents sont gérés automatiquement.
- Sans Bible, la **saisie manuelle** du texte reste toujours possible.

### Plusieurs versions (affichage à deux traductions)
Déposez autant de fichiers nommés **`bible-….json`** que vous voulez (ex.
`bible-lsg.json`, `bible-kjv.json`, `bible-s21.json`). Chacun apparaît dans les
menus *version principale* et *version secondaire* de la carte Verset. Le nom
affiché vient du champ `version` / `Abbreviation` du fichier, sinon du nom de
fichier (`bible-kjv.json` → « KJV »).

**Trois formats sont reconnus automatiquement** : `livres → chap → verset`,
`Testaments → Books → Chapters → Verses`, et une **liste de 66 livres**
`{ "name", "chapters": [[v1, v2, …], …] }` (format de la KJV).

**Même langue ou langue différente** : la version secondaire est alignée par nom
de livre si c'est la même langue, sinon **par position** du livre (les 66 livres
dans l'ordre canonique). Vous pouvez donc afficher par ex. **LSG (français) en
haut et KJV (anglais) en bas** — testé. *(Prérequis : des Bibles complètes à 66
livres dans l'ordre standard.)*

## 🌍 Langue & personnalisation
- **Français / anglais** : sélecteur **FR/EN** en haut à droite du panneau (ou dans
  la carte **Réglages**). Le choix est mémorisé.
- **Organisation** : dans la carte **Réglages**, saisissez le nom de votre
  organisation — il s'affiche en sous-titre de la barre latérale (vide par défaut).

## 🎨 Personnaliser les couleurs
Ouvrez `public/style.css`, section `:root` en haut : modifiez `--accent`
(bordeaux), `--accent-clair`, `--bleu` ou la police `--police`.

## ❓ Problèmes fréquents
- **L'overlay reste blanc / vide dans OBS** → vérifiez que la fenêtre
  `start.command` est bien ouverte, puis clic droit sur la source →
  *Actualiser*.
- **Rien ne change quand je clique** → rechargez http://localhost:8910 et
  vérifiez que le serveur tourne toujours.
- **Les polices ne se chargent pas** → une connexion internet est nécessaire
  pour Poppins (Google Fonts).
