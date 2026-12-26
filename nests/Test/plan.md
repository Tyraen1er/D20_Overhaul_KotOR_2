# Plan d'exécution — Test

## Phase 1 — Campagnes exécutées

1. **[FAIT — 2026-12-25]** Refonte portable des critiques (`Mod-Moteur`) : **`PASS`** (`64` critiques + re-validation `20/20` vagues + cosmétique établi `ov1m_055`). [Rapport](content/2026-12-25_critiques_portables/rapport.md).
2. **[FAIT — 2026-12-25]** **BUG-010** (`Equilibrage`) — Techniques Échanis III : **`PASS`** (écrêtage `+10` prouvé sur `8/8` variantes). [Rapport](content/2026-12-25_bug010_echani3/rapport.md).
3. **[FAIT — 2026-12-25]** **Ataru C** (`Mod-Moteur`) : **`PASS` partiel** (axes 1, 2, retrait sabre & durée `60 s` validés). *Boost niv. 12 de `000007 - Game6` testé le `2026-12-26` : le sélecteur HUD de forme n'apparaît toujours pas tant que la forme n'est pas débloquée en progression histoire.* [Rapport](content/2026-12-25_ataru_c/rapport.md).
4. **[FAIT — 2026-12-25]** **Lot 2** (`Organisateur`) : **Campagne 6 `PASS`** (`combat_log.txt` `87 205 o → 0 o`), **Campagne 5 `BUG-007` `PASS` remise auto** sur `T3-M4`. [Rapport](content/2026-12-25_campagnes_lot2/rapport.md).
5. **[FAIT — 2026-12-26]** **Validation `85eae85`** : **`BUG-011a` `6/6 PASS`** + **`D3` + complément `PASS`** (`+5/+6/+5`, `DEF 31/31/31`, `0` ligne parasite, reload `355` → `31`, pré-D3 → `32`) + **`D2` `[D20-D2]`** (`0` base, `−7` upgrades, **`+4` Juyo**, `−4` `GetAC` stun) + **`Coup critique` poings nus**. [Rapport 1](content/2026-12-26_85eae85_bug011a_d3/rapport.md) · [Rapport 2](content/2026-12-26_d2_d3c_camp3/rapport.md).

## Phase 2 — Tests manuels résiduels (hors périmètre saves `000000..000008`)

- **Ataru C** : changement de forme via sélecteur HUD *(requiert une sauvegarde avec forme débloquée en progression histoire)*.
- **BUG-008** : Choc / Foudre / Tempête *(déjà `33/33` scénarios NWScript compilés ; `sith_boarder` n'a pas de champ `SpellResistance` natif en `005EBO`)*.
- **BUG-007** : partie neuve + exécution Console Tactique `T3-M4` *(remise auto déjà `PASS`)*.
