# ¡Brum brum!

Jeux de voitures pour enfants (espagnol / français), voix intégrées, hors ligne.

- Bouton de niveau sur l'accueil : 🐣 Petit (3 ans) / 🚀 Grand (4-5 ans, par défaut). En « Grand » : plus de choix, compter jusqu'à 10, memory à 4 paires, etc.
- 19 jeux : Couleurs, Compter, Véhicules, Ombres, Grand ou petit, Garages, Feu rouge, Lavage, Memory, Course, Plein, Bruits,
  + (4-5 ans) Additions, La suite (suites logiques), Qui manque ? (mémoire), Parking (nombres 1-10), Ranger (du plus petit au plus grand), Labyrinthe, Mélanges de couleurs.

## Modifier
Éditer `web/template.html`, puis `python3 web/tools/build.py` (piper + voix es-carlfm-x-low / fr-siwis-medium dans /tmp) → régénère `app/src/main/assets/index.html`.
