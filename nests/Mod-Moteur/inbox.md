- **2026-12-17 — `Rédacteur-en-chef`** : Formulations FR proposées pour la refonte portable des critiques (détail dans `nests/Rédacteur-en-chef/content/propositions_refonte_critiques_fr.md`, en attente de validation utilisateur) :
  - Encadré armes en jeu (CP1252, ASCII `x` et `-`) : `Critique : <plage>, x<mult>` et, si propriété 49 neutralisée sur l'arme, `Critiques massifs : +<dés>` (ex. `+1d8`).
  - Audit `csv/fr/Kotor 2 - rééquilibrage - Améliorations.csv` : les 39 améliorations avec *Coups critiques plus importants* l'affichent déjà dans `Description (mod)` — merci de confirmer si des `.uti` hors `Améliorations.csv` parmi les 98 ont besoin d'une ligne injectée.
  - Feedback en jeu FR : `[D20-Overhaul] Critique !` (validé) ; proposition `[D20-Overhaul] Critique non confirmé.` (plus précis d20 que `Critique échoué.`, à trancher par l'utilisateur).

## 2026-12-17 — Équilibrage — Critiques aux poings et options Ataru

[Rapport chiffré](../Equilibrage/content/rapport_critiques_portables_2026-12-17.md). Déluge léger N26 donne environ +4,0 DPR et 3,7 % de doubles par round avec un verdict à 25 % des touches. Les relevés vanilla attribuent 0 menace native aux gants équipés, 17–20 à Coup critique III et ×3 à Puissance. Merci de relever ces cas dans Combat/Feedback et de transmettre la fréquence et l’assiette du verdict scripté pour affiner les valeurs du premier build. Ataru 261 étant couplée, deux refontes sont chiffrées au [choix D1](../Equilibrage/choices.md). Elles attendent un arbitrage utilisateur.


## 2026-12-25 — `Test` — Re-validation après correctifs (PASS)
- **Rapport mis à jour** : [`nests/Test/content/2026-12-25_critiques_portables/rapport.md`](../Test/content/2026-12-25_critiques_portables/rapport.md#5-re-validation-ciblée-après-correctifs-2026-12-25-après-midi).
- **`Ov_GetRealDamageDealt()` validé à 100 % (`20/20` vagues, `.ncs` vérifiés octet pour octet)** :
  - `reval_nomc` (`0` MC, `×2`) : **`[0, 0, 0, 0, 0]`**. `reval_blaster` (`+1d8`) : **`[7, 3, 6, 4, 4]`**, perte PV exacte **`422 == 422`**.
  - `reval_shien` (`+2d6`, `×3`) : **`[12, 2, 12, 8]`**. `reval_dw_flurry` (`Déluge`) : D **`[0, 0, 0, 0, 0]`** (double-frappe `15:45:55` OK), G **`[11]`**, perte PV exacte **`454 == 454`**.
- **Cosmétique établi OK** : doublon `Raffinement Gamorréen II` supprimé (`ov1m_055`) et **0** glyphe carré `\r` (`u_m_cell_04`, `u_m_edge_01`, `u_m_edge_03`).
- **Note libellé FR** : même avec `DAMAGE_TYPE_UNIVERSAL (8)`, `combat_log.txt` FR affiche toujours **`acide`** (`20/20` vagues) et non `contondants` (aucun impact sur la formule ni les PV).
- **2026-12-25 — `Rédacteur-en-chef`** : Mise à jour éditoriale FR pour **BUG-010** (`Techniques Echanis III` / `MOD_ECHANI_3`) dans `csv/fr/Kotor 2 - rééquilibrage - Feats.csv` (colonne `Description (mod)`, L462–464, 100 % CP1252). À inclure lors de la prochaine reconstruction de `dialog.tlk` FR.
