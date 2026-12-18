"""
Changement de scène automatique pour OBS.

À charger dans OBS : Outils → Scripts → (+) → choisir ce fichier.

Fonctions fournies :
  1. Démarrage auto : au lancement du script, bascule vers une scène de départ
     (ex. « Écran d'attente ») après quelques secondes.
  2. Minuterie : bascule automatiquement d'une scène A vers une scène B
     après un nombre de minutes réglable (ex. passer de « Attente » à « Live »).
  3. Raccourci clavier : un hotkey « Basculer Attente / Live » configurable
     dans Paramètres → Raccourcis clavier.

Tous les réglages sont dans le panneau du script (pas besoin de coder).
"""

import obspython as obs

# Réglages (remplis depuis l'interface du script) ------------------------
scene_depart = ""
scene_cible = ""
delai_minutes = 5.0
activer_minuterie = False

_hotkey_id = obs.OBS_INVALID_HOTKEY_ID


def basculer_vers(nom_scene):
    """Change la scène active vers celle portant ce nom (si elle existe)."""
    if not nom_scene:
        return
    sources = obs.obs_frontend_get_scenes()
    if sources is not None:
        for src in sources:
            if obs.obs_source_get_name(src) == nom_scene:
                obs.obs_frontend_set_current_scene(src)
                break
        obs.source_list_release(sources)


def nom_scene_active():
    src = obs.obs_frontend_get_current_scene()
    if src is None:
        return ""
    nom = obs.obs_source_get_name(src)
    obs.obs_source_release(src)
    return nom


# --- Minuterie ----------------------------------------------------------
def _sur_minuterie():
    """Appelée une seule fois après le délai : bascule vers la scène cible."""
    basculer_vers(scene_cible)
    obs.remove_current_callback()  # minuterie à usage unique


def relancer_minuterie():
    obs.timer_remove(_sur_minuterie)
    if activer_minuterie and scene_cible and delai_minutes > 0:
        obs.timer_add(_sur_minuterie, int(delai_minutes * 60 * 1000))


# --- Raccourci clavier : basculer attente <-> live ----------------------
def _sur_hotkey(pressed):
    if not pressed:
        return
    actuelle = nom_scene_active()
    if actuelle == scene_depart:
        basculer_vers(scene_cible)
    else:
        basculer_vers(scene_depart)


# --- Callbacks OBS obligatoires -----------------------------------------
def script_description():
    return (
        "<b>Changement de scène automatique</b><br>"
        "Bascule automatiquement d'une scène à une autre après un délai, "
        "et fournit un raccourci clavier pour alterner Attente / Live.<br><br>"
        "Pensez à configurer le raccourci dans "
        "<i>Paramètres → Raccourcis clavier</i>."
    )


def script_properties():
    props = obs.obs_properties_create()

    # Listes déroulantes alimentées par les scènes existantes.
    liste_depart = obs.obs_properties_add_list(
        props, "scene_depart", "Scène de départ (attente)",
        obs.OBS_COMBO_TYPE_EDITABLE, obs.OBS_COMBO_FORMAT_STRING)
    liste_cible = obs.obs_properties_add_list(
        props, "scene_cible", "Scène cible (live)",
        obs.OBS_COMBO_TYPE_EDITABLE, obs.OBS_COMBO_FORMAT_STRING)

    scenes = obs.obs_frontend_get_scenes()
    if scenes is not None:
        for src in scenes:
            nom = obs.obs_source_get_name(src)
            obs.obs_property_list_add_string(liste_depart, nom, nom)
            obs.obs_property_list_add_string(liste_cible, nom, nom)
        obs.source_list_release(scenes)

    obs.obs_properties_add_bool(
        props, "activer_minuterie", "Basculer automatiquement après le délai")
    obs.obs_properties_add_float_slider(
        props, "delai_minutes", "Délai avant bascule (minutes)", 0.0, 120.0, 0.5)

    obs.obs_properties_add_button(
        props, "btn_depart", "➡ Aller à la scène de départ maintenant",
        lambda *a: basculer_vers(scene_depart))
    obs.obs_properties_add_button(
        props, "btn_cible", "➡ Aller à la scène live maintenant",
        lambda *a: basculer_vers(scene_cible))

    return props


def script_defaults(settings):
    obs.obs_data_set_default_double(settings, "delai_minutes", 5.0)
    obs.obs_data_set_default_bool(settings, "activer_minuterie", False)


def script_update(settings):
    global scene_depart, scene_cible, delai_minutes, activer_minuterie
    scene_depart = obs.obs_data_get_string(settings, "scene_depart")
    scene_cible = obs.obs_data_get_string(settings, "scene_cible")
    delai_minutes = obs.obs_data_get_double(settings, "delai_minutes")
    activer_minuterie = obs.obs_data_get_bool(settings, "activer_minuterie")
    relancer_minuterie()


def script_load(settings):
    global _hotkey_id
    _hotkey_id = obs.obs_hotkey_register_frontend(
        "auto_scene_toggle", "Basculer Attente / Live", _sur_hotkey)
    tableau = obs.obs_data_get_array(settings, "hotkey_toggle")
    obs.obs_hotkey_load(_hotkey_id, tableau)
    obs.obs_data_array_release(tableau)


def script_save(settings):
    tableau = obs.obs_hotkey_save(_hotkey_id)
    obs.obs_data_set_array(settings, "hotkey_toggle", tableau)
    obs.obs_data_array_release(tableau)


def script_unload():
    obs.timer_remove(_sur_minuterie)
