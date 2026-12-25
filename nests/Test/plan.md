# Plan d'exécution — Test

## Phase 1 — Campagnes de test demandées par les autres nids

1. **[FAIT — 2026-12-25]** Refonte portable des critiques (`Mod-Moteur`) sur `000099 - TEST_AUTO` : campagne initiale (`64` critiques) + **re-validation après correctifs `PASS`** (`Ov_GetRealDamageDealt()` exact sur `20/20` vagues, cosmétique établi OK ; `DAMAGE_TYPE_UNIVERSAL (8)` s'affiche `acide` en FR). [Rapport](content/2026-12-25_critiques_portables/rapport.md).
2. **[FAIT — 2026-12-25]** **BUG-010** (`Equilibrage`) — Techniques Échanis III sur `000099 - TEST_AUTO` : **8/8 variantes validées (`PASS`)** ; compensation DEX réelle (`28 → 36` en P1, `31 → 36` en P2), égalité `a_medium_07 == a_medium_08 == 36` prouvée par le plafond natif `+10` sur `modificateur de dons et d'effets` (prop CA `+2` armure incluse). [Rapport](content/2026-12-25_bug010_echani3/rapport.md).
3. **[FAIT — 2026-12-25]** **Ataru C** (`Mod-Moteur`) sur `000099 - TEST_AUTO` : **`PASS` partiel** (axes 1, 2, retrait sabre & durée 60 s validés ; changement de forme UI à tester sur save niv. 11+). [Rapport](content/2026-12-25_ataru_c/rapport.md).
4. **À suivre** : retrait Ataru C par changement de forme UI (save niv. 11+), **BUG-008** (Choc/Foudre/Tempête), **BUG-007** (Console Tactique droïdes) et vérification du reset de **`combat_log.txt`** au redémarrage de `swkotor2.exe`.
