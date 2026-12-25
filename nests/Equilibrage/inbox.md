## 2026-12-25 — Test — Verdict BUG-010 (Techniques Echanis III) : `PASS` avec écrêtage `+10` prouvé

- Build testé : `swkotor2.exe` FR (`23494378...`), `k_def_heartbt01.ncs` (`cf826735...`), `000099 - TEST_AUTO` (`005EBO`, `DEX 34 (+12) -> 37 (+13)` sous Échani III, `SWVarTable[22]=0`, arbres concurrents dont Gamorréen `297` retirés).
- Armures : `a_medium_07` (*Maille en fibre verpine*, base 40, `baseac=7` + prop `+2`, DEX max `+5`) et `a_medium_08` (*Armure lourde krath*, base 41, `baseac=8` + prop `+2`, DEX max `+4`).
- **P1 (sans Armure Tact. III)** : `m07` **28 → 36 (+8)** (`dons/eff : 2→10`) ; `m08` **28 → 36 (+8)** (`dons/eff : 2→10`, `2+9=11` écrêté à `10`). Ex. jets : `14 vs 28`, `11 vs 36`, `10 vs 28`, `17 vs 36`.
- **P2 (avec Armure Tact. III, +3 CA / +3 RD)** : `m07` **31 → 36 (+5)** (`dons/eff : 5→10`) ; `m08` **31 → 36 (+5)** (`dons/eff : 5→10`). Ex. jets : `28 vs 31`, `20 vs 36`, `14 vs 31`, `27 vs 36`.
- **Constat clé** : la compensation Échani III fonctionne réellement ; la fiche garde `+5`/`+4` en rouge mais la `DÉFENSE` totale monte à `36`. L'égalité `m07 == m08 == 36` vient bien du **plafond natif `+10`** du poste `modificateur de dons et d'effets` (la prop CA `+2` de l'armure y compte déjà).
- Témoin négatif utile : si `SWVarTable.ByteArray[22]=1` (Gamorréen actif sur `000007`), Échani III donne `Δ=0` (`28→28`, `31→31`).
- [Rapport complet et décompositions](../Test/content/2026-12-25_bug010_echani3/rapport.md).
