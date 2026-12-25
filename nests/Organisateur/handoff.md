# Handoff — Boucle complète Critiques portables (PASS en jeu)

- **Gouvernance & inbox traitée** :
  - `nests/Organisateur/inbox.md` intégralement traité et vidé.
  - Permissions télémétrie (`feedback_log.txt`, `feedback_log.previous-*.bak`, `game_state.txt`, `Override/ov_hudfontb.tpc`) ajoutées dans `nests/Patch-Binaire/intent.md` et `nests/Test/intent.md`.
  - Relevés chiffrés en jeu (`TouchAttack` vs `NaturalAC`/`DEX`, mains nues vs gants, Ataru `261`) transmis à `nests/Equilibrage/inbox.md`.
- **Pipeline de correction et re-validation en jeu (`Patch-Binaire` → `Mod-Moteur` → `Test`) : PASS** :
  1. `Patch-Binaire` a identifié dans `swkotor2.exe` la cause exacte du double comptage (`GetTotalDamageDealt()` additionnait `m_pLastDamageList[0..13]` + `[14]`) et fourni la formule 100 % portable `m[14] = GetTotalDamageDealt() - sum(GetDamageDealtByType(1<<i) for i=0..13)`.
  2. `Mod-Moteur` a implémenté `Ov_GetRealDamageDealt()` dans `tools/build_scripts.py`, passé la vague critique à `DAMAGE_TYPE_UNIVERSAL (8)`, corrigé les 2 bugs cosmétiques établi dans `tools/build_items.py` (doublon `Raffinement Gamorréen II` sur les 72 `ov1m_*.uti`, normalisation `\r` → `\n` sur les 789 `.uti`), validé `verify_overhaul.py` (`332 PASSED, 0 FAILED`) et `verifier_critiques.py` (`10/10`), et redéployé sur Steam `D:`.
  3. `Test` a re-validé en jeu sur `000099 - TEST_AUTO` (**`PASS`**, `20/20` vagues critiques exactes, résidu strictement `0` sur `10/10` sans Critiques massifs, PV `422==422` et `454==454`, cosmétique établi OK ; note mineure : `DAMAGE_TYPE_UNIVERSAL (8)` continue d'afficher `acide` en FR dans `combat_log.txt` sans impact sur les dégâts/PV). Rapport complet : `nests/Test/content/2026-12-25_critiques_portables/rapport.md`.
- **État propre** : `swkotor2.exe` fermé (`window: null`), sauvegardes `000000..000008` intactes, `000099 - TEST_AUTO` réinitialisé, aucun `git commit` effectué.
