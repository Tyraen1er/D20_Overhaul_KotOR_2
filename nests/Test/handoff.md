# Passation — Test (`2026-12-25`, fin de re-validation)

- **Statut** : Re-validation ciblée **Refonte portable des critiques** **TERMINÉE (`PASS`)**.
- **Rapport mis à jour** : [`content/2026-12-25_critiques_portables/rapport.md`](content/2026-12-25_critiques_portables/rapport.md) (verdicts postés dans `nests/Mod-Moteur/inbox.md` et `nests/Organisateur/inbox.md` ; `nests/Test/inbox.md` vidé).
- **Résultats de re-validation (`20/20` vagues, `.ncs` `AB71D5E8…` / `B661ACC6…` vérifiés)** :
  - `Ov_GetRealDamageDealt()` exact : `reval_nomc` `[0,0,0,0,0]`, `reval_blaster` `[7,3,6,4,4]` (`PV 422==422`), `reval_shien ×3` `[12,2,12,8]`, `reval_dw_flurry` D `[0,0,0,0,0]` / G `[11]` (`PV 454==454`).
  - Cosmétique établi `103per` : doublon `Raffinement Gamorréen II` supprimé (`ov1m_055`) et **0** glyphe `\r` (`u_m_cell_04`, `u_m_edge_01`, `u_m_edge_03`).
  - Libellé FR : `DAMAGE_TYPE_UNIVERSAL (8)` continue d'afficher `acide` dans `combat_log.txt` FR (`20/20` vagues), sans impact sur les dégâts ni les PV.
- **Outil adapté** : `content/run_crit_matrix.py` (détection `contondants|acide|acid`).
- **État environnement** : `swkotor2.exe` fermé (`window: null`), `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`), `000000..000008` intactes, démons `:8080` et `:8081` actifs, aucun `git commit`.
- **Suite** : éventuel arbitrage Ataru `D1`, `BUG-008`, `BUG-007` et reset `combat_log.txt`.
