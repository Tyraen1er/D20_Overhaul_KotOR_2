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

- **2026-12-26 — `Organisateur` — Mise à jour & compléments des tests en attente (pré-release `1.4`)**
  - **D2 (priorité 1)** : faire poser temporairement les 2 wrappers `mods/overhaul/_d2_diagnostics/{k_def_damage01.ncs,k_hen_damage01.ncs}` dans `D:\...\Override\` par `Mod-Moteur`, exécuter les 3 comparaisons `[D20-D2]` (arme nue vs `u_l_lens_13`+`u_l_crys_16`, Juyo `+4`, 2 armes attaque ordinaire / Puissance / ordinaire), puis restaurer les `.ncs` standards.
  - **Campagne 4 (`BUG-008`, priorité 2)** : Choc / Foudre / Tempête (résistance à la Force monocible & zone, replis sous armure, retour visuel, déflecteur).
  - **Campagne 3 (actualisée post-D2)** : oublier l'ancien contrôle `TouchAttack` (remplacé par D2) ; vérifier uniquement *Coup critique III* aux poings nus vs gants, et montage/retrait *Critiques massifs* à l'établi sur une copie de sauvegarde migrée.
  - **Complément D3 (non rejoué)** : sur la copie jetable `000099 - TEST_AUTO` (sans toucher aux sauvegardes perso), vérifier la persistance de `u_a_unde_05` après **sauvegarde → rechargement**, et tester le comportement d'un ancien exemplaire pré-D3 de `u_a_unde_05` retiré puis remonté.
  - **Complément Campagne 5 (`BUG-007`)** : vérifier sur une **partie neuve** la remise des interfaces tactiques, puis équiper `T3-M4`, ouvrir sa Console Tactique et exécuter une capacité.
  - **Campagne 1 (Ataru C HUD niv. 11+)** : reste `BLOQUÉ` tant qu'aucune sauvegarde niv. 11+ n'est fournie (ou préparée sur `000099 - TEST_AUTO`).
