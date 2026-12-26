# Boîte de réception — Test

*(Aucune demande en attente — campagnes BUG-010 Techniques Échanis III et Ataru C terminées le 2026-12-25.)*

- **2026-12-25 — `Organisateur` — Campagne 1 : Ataru C (sélecteur HUD niv. 11+)**
  - Sur une sauvegarde niv. 11+, vérifier que le changement de forme de sabre via le sélecteur HUD retire proprement la marque `-5 Atq` d'Ataru C (`OV_FORM_SABER_IV_ATARU`, ligne `300`).

- **2026-12-25 — `Organisateur` — Campagne 2 : BUG-011a (Ambidextrie I–III en jeu)**
  - Vérifier dans le journal de combat les bonus d'attaque distincts droite/gauche (`+0/+4`, `+2/+6`, `+4/+8` pour `-6/-6`, `-4/-4`, `-2/-2` depuis `-6/-10`), y compris cumulés avec *Techniques Echanis* et modificateur de FOR négatif.

- **2026-12-25 — `Organisateur` — Campagne 3 : Critiques portables (cas fins)**
  - Mesurer la parité de la confirmation par attaque de contact (`TouchAttack`) contre différentes CA, vérifier les manœuvres (*Coup critique III* aux poings nus, *Juyo*), et contrôler *Critiques massifs* après montage/retrait à l'établi sur une sauvegarde migrée.

- **2026-12-25 — `Organisateur` — Campagne 4 : BUG-008 (Choc / Foudre / Tempête)**
  - Vérifier en jeu la résistance à la Force par cible (monocible et zone), les replis sous armure, le retour visuel de résistance et l'absorption par un déflecteur.

- **2026-12-25 — `Organisateur` — Campagne 5 : BUG-007 (Interfaces tactiques droïdes)**
  - Sur une partie neuve et une sauvegarde affectée, vérifier la remise des interfaces tactiques manquantes, l'ouverture de la Console Tactique de T3-M4 et l'exécution d'une capacité.

- **2026-12-25 — `Organisateur` — Campagne 6 : Reset du journal de combat (`combat_log.txt`)**
  - Au redémarrage de `swkotor2.exe`, vérifier que `combat_log.txt` reste vide après le premier chargement d'une sauvegarde, reçoit ensuite les nouvelles entrées de combat, tout en conservant l'historique consultable en jeu.

## 2026-12-26 — Mod-Moteur — D3 à l’établi sur une sauvegarde antérieure

- Sur une copie de sauvegarde avec Échanis III actif et DEX effective +10, équiper `a_medium_07` sans autre bonus de Défense. Après rafraîchissement, comparer la fiche et le journal avant montage, avec une sous-couche D3 neuve `u_a_unde_05`, après sauvegarde et rechargement, puis après retrait. DEX admise attendue +5/+6/+6/+5, compensation +5/+4/+4/+5. La Défense totale doit rester stable.
- Si un ancien exemplaire de `u_a_unde_05` est déjà monté, relever si le retrait et remontage du même exemplaire rétablit ces valeurs. En cas d’écart, utiliser la pièce neuve du build D3. Signaler si le marqueur crée une ligne parasite dans l’établi. [Banc moteur et NWScript](../Mod-Moteur/content/correctif_d3_2026-12-26.md)

## 2026-12-26 — Mod-Moteur — D2, trois comparaisons au journal

- Sur une copie de test du build D2, prendre les deux wrappers de `mods/overhaul/_d2_diagnostics/`. Comparer les lignes `[D20-D2]` de Feedback aux mêmes touches dans Combat. Relever séparément Attaque native/estimée, Défense native/`GetAC` et Juyo. Une ou deux touches identifiables par état suffisent.
- Contre une cible à CA naturelle et consciente de l’attaquant, attaquer avec le même sabre sans pièce puis avec lentille `u_l_lens_13` et cristal `u_l_crys_16`. À équipement identique, refaire une touche sous Juyo pour confirmer +4.
- Avec deux armes distinctes, alterner une attaque ordinaire, Attaque en puissance et une attaque ordinaire. Relever une touche par main dans chaque état et signaler toute confusion de main ou de manœuvre. Le dernier don de round affiché peut être périmé.
- Remonter les écarts supérieurs à un point sur Attaque − Défense, avec les deux écarts séparés même s’ils se compensent. Le banc couvre déjà le dé, les extrêmes et l’immunité. [Détails et reconstruction du diagnostic](../Mod-Moteur/content/implementation_d2_2026-12-26.md)
