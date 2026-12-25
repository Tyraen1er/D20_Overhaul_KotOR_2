# Handoff — Session du 25/12/2026

## Ce qui a été fait

- **BUG-010 — Mise à jour de la description FR en jeu de `Techniques Echanis III` (`MOD_ECHANI_3`)** (demande explicite de l'utilisateur) :
  - Mise à jour de la colonne éditoriale `Description (mod)` dans `csv/fr/Kotor 2 - rééquilibrage - Feats.csv` (L462–464, vérifiée CSV 9 colonnes et 100 % CP1252 ; colonne mécanique `Changement (mod)` non modifiée) : conserve `+3 DEX`, remplace « supprime le plafond de DEX des armures » par la règle constatée (compensation en Défense de la part de DEX bloquée par le plafond de l'armure, sous le plafond de `+10` du poste « dons et effets » partagé avec les autres bonus de CA issus de dons/effets/propriétés d'équipement, CA de base et DEX autorisée comptées séparément, ligne DEX de la fiche pouvant rester plafonnée alors que la Défense totale augmente), et ajuste minimalement la fin du lore (« en préservant l'essentiel de vos réflexes »).
  - Alignement cohérent des guides FR (`docs/02_dons_postures_et_specialisations.md` L75, `docs/MEMENTO_BUILDS.md` L66) et du brouillon `content/textes_ambiance_spe_carac.md`.
  - Relais déposés via `inbox.md` vers `Traducteur-EN` (parité EN), `Mod-Moteur` (reconstruction `.tlk` FR), `Distribution` (PDF guide complet + Mémento FR) et `Equilibrage` (rappel colonne `Changement (mod)` laissée intacte).

## État pour la suite

- `plan.md` et `choices.md` conservent les points ouverts de la refonte portable des critiques (`[CRIT-1]`, `[CRIT-2]`). `inbox.md` contient encore un message d'`Equilibrage` du 17/12 sur la formulation du double critique aux poings nus (à intégrer lors de la passe critiques). Aucun commit/push effectué.
