// Utilitaires partagés par les overlays.
// Interroge l'état du serveur et appelle un callback quand il change.

const API = "/api/state";

// Récupère l'état toutes les 500 ms et appelle onEtat(etat) à chaque fois.
function suivreEtat(onEtat, intervalle = 500) {
  async function boucle() {
    try {
      const rep = await fetch(API, { cache: "no-store" });
      if (rep.ok) onEtat(await rep.json());
    } catch (e) {
      // serveur momentanément indisponible : on réessaie au prochain tour
    }
  }
  boucle();
  setInterval(boucle, intervalle);
}

// Affiche/masque un élément avec une transition douce (classe .visible).
function basculer(el, visible) {
  el.classList.toggle("visible", !!visible);
}
