
## 2026-12-26 — Test — Validation `85eae85` : `BUG-011a` `PASS` (`6/6`) et `D3` `PASS`

- **`BUG-011a` (Ambidextrie I–III + Échani / `FOR -1`) : `PASS` (`6/6`)** sur `85eae85` (`a0_base` `0/0`, `a1_ambi1` `+0/+4`, `a2_ambi2` `+2/+6`, `a3_ambi3` `+4/+8`, `a4_ambi2_ech2_negstr` `+9/+13`, `a5_ambi3_ech3_negstr` `+11/+15`).
- **`D3` (`u_a_unde_05` à l'établi, `a_medium_07` + Échanis III, `DEX 30/+10`) : `PASS`** — DEX admise **`+5 → +6 → +5`**, `DÉFENSE` totale stable **`31 → 31 → 31`**, **`0` ligne parasite** dans l'établi. *(Save/reload non rejoué séparément.)*
- Pour **D2** : prêt côté `Test` dès que les 2 wrappers `mods/overhaul/_d2_diagnostics/{k_def_damage01,k_hen_damage01}.ncs` seront posés temporairement dans `Override/` (verrou `READ-ONLY` pour `Test`).
- [Rapport complet](../Test/content/2026-12-26_85eae85_bug011a_d3/rapport.md).

## 2026-12-26 — Test — Complément `D3` : persistance `355` (`31`) et pré-D3 (`32`) confirmés

- **`D3C_RELOAD_MARKER`** (`prop 68 + 355` après rechargement) : `DEXTÉRITÉ 30 (+6)`, **`DÉFENSE 31`** (`PASS`).
- **`D3C_LEGACY_NOMARKER`** (`prop 68` sans `355`) : `DEXTÉRITÉ 30 (+6)`, **`DÉFENSE 32`** (double-compte `+1` conforme au diagnostic).
- [Rapport complet](../Test/content/2026-12-26_d2_d3c_camp3/rapport.md).

## 2026-12-26 — Test — Lot final `85eae85` : `Campagne 3` (établi) `PASS` & `BUG-008` (*Tempête de Force*) `PASS` partiel

- **Campagne 3 (*Critiques massifs* établi, `103per`) : `PASS`** (`ov1m_055` + `u_m_cell_04` / `u_m_edge_01` : `+1d4` propre, 0 doublon `Raffinement Gamorréen II`, 0 `\r`, `Critique du mod : 20 ×2`).
- **Campagne 4 (`BUG-008`, `005EBO`) : `PASS` partiel** — *Tempête de Force* (`50 PF`) touche `Sith A` (`Réflexes 23 vs 24` → `22` élec.) et `Sith B` (`Réflexes 26 vs 24` → `13` élec.). Résistance Force explicite, repli sous armure et déflecteur non exécutés (`sith_boarder` sans `SpellResistance` natif).
- **Résiduels conservés dans `nests/Test/inbox.md`** : Ataru C HUD (save histoire), `BUG-008` résistance/armure/déflecteur, `BUG-007` partie neuve + exécution Console Tactique.
- [Rapport complet](../Test/content/2026-12-26_camp3_bug008_final/rapport.md).
