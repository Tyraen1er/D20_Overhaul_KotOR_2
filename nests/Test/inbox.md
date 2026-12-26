# Boîte de réception — Test

*(Validations `85eae85` terminées le 2026-12-26 : `BUG-011a` `6/6 PASS` et `D3` `PASS` — [rapport](content/2026-12-26_85eae85_bug011a_d3/rapport.md).)*

- **2026-12-25 — `Organisateur` — Campagne 1 : Ataru C (sélecteur HUD niv. 11+) — `BLOQUÉ`**
  - Aucune sauvegarde de référence niv. 11+ (`000005 - Game4` = niv. 9 max). Dès qu'une save niv. 11+ est fournie, vérifier que le changement de forme de sabre via le sélecteur HUD retire la marque `-5 Atq` d'Ataru C (`OV_FORM_SABER_IV_ATARU`, ligne `300`).

- **2026-12-25 — `Organisateur` — Campagne 3 : Critiques portables (cas fins)**
  - Mesurer la parité de la confirmation par attaque de contact (`TouchAttack`) contre différentes CA, vérifier les manœuvres (*Coup critique III* aux poings nus, *Juyo*), et contrôler *Critiques massifs* après montage/retrait à l'établi sur une sauvegarde migrée.

- **2026-12-25 — `Organisateur` — Campagne 4 : BUG-008 (Choc / Foudre / Tempête)**
  - Vérifier en jeu la résistance à la Force par cible (monocible et zone), les replis sous armure, le retour visuel de résistance et l'absorption par un déflecteur.

## 2026-12-26 — Mod-Moteur — D2, trois comparaisons au journal

- Sur une copie de test du build D2, prendre les deux wrappers de `mods/overhaul/_d2_diagnostics/`. Comparer les lignes `[D20-D2]` de Feedback aux mêmes touches dans Combat. Relever séparément Attaque native/estimée, Défense native/`GetAC` et Juyo. Une ou deux touches identifiables par état suffisent.
- Contre une cible à CA naturelle et consciente de l’attaquant, attaquer avec le même sabre sans pièce puis avec lentille `u_l_lens_13` et cristal `u_l_crys_16`. À équipement identique, refaire une touche sous Juyo pour confirmer +4.
- Avec deux armes distinctes, alterner une attaque ordinaire, Attaque en puissance et une attaque ordinaire. Relever une touche par main dans chaque état et signaler toute confusion de main ou de manœuvre. Le dernier don de round affiché peut être périmé.
- Remonter les écarts supérieurs à un point sur Attaque − Défense, avec les deux écarts séparés même s’ils se compensent. Le banc couvre déjà le dé, les extrêmes et l’immunité. [Détails et reconstruction du diagnostic](../Mod-Moteur/content/implementation_d2_2026-12-26.md)
