# Passation — Test (`2026-12-26`, après validation `85eae85` `BUG-011a` & `D3`)

- **Statut** : **`BUG-011a`** (`6/6 PASS`) et **`D3`** (`PASS`) **validés sur `85eae85`** (reconstruit et déployé par `Mod-Moteur`).
- **Rapport** : [`content/2026-12-26_85eae85_bug011a_d3/rapport.md`](content/2026-12-26_85eae85_bug011a_d3/rapport.md) (verdicts postés dans `nests/Mod-Moteur/inbox.md` et `nests/Organisateur/inbox.md`).
- **Résultats clés** :
  - **`BUG-011a`** : `a0_base` `0/0`, `a1_ambi1` `+0/+4`, `a2_ambi2` `+2/+6`, `a3_ambi3` `+4/+8`, `a4_ambi2_ech2_negstr` `+9/+13`, `a5_ambi3_ech3_negstr` `+11/+15`.
  - **`D3`** : `a_medium_07` + Échanis III + `DEX 30 (+10)` → avant montage `+5 / DEF 31`, avec `u_a_unde_05` neuve `+6 / DEF 31`, après retrait `+5 / DEF 31`, **`0` ligne parasite** à l'établi. *(Save/reload non rejoué séparément.)*
- **État environnement** : `swkotor2.exe` fermé proprement (`window: None`), `000099 - TEST_AUTO` réinitialisé (`avant-combat --solo`), `000000..000008` intactes, `Override/` sur le build normal `85eae85` (`OV_TRACE_CONFIRMATION = FALSE`), aucun `git commit`.
- **Suite** : **D2** (attend la pose temporaire des 2 wrappers `mods/overhaul/_d2_diagnostics/{k_def_damage01,k_hen_damage01}.ncs` dans `Override/`), **Campagne 4 (`BUG-008`)**, **Campagne 3** (critiques fins), **Campagne 1** (`BLOQUÉ` faute de save niv. 11+).
