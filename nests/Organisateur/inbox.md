
## 2026-12-25 — Test — Résultats lot de campagnes 2 (`6`, `2`, `5` exécutées ; `1` bloquée ; `3`/`4` restantes)

- **Campagne 6 (reset `combat_log.txt`) : `PASS`** (`87 205 o → 0 o` au menu principal et après chargement, puis écriture normale ; `Journal` en jeu intact).
- **Campagne 2 (`BUG-011a` Ambidextrie I–III) : `FAIL` sur build déployé (`2026-12-25 18:31`)** — bonus encore symétrique (`+2/+2`, `+4/+4`, `+6/+6`) au lieu de `+0/+4`, `+2/+6`, `+4/+8` ; compensation **`FOR -1` d'Échani II/III OK** (`+11` / `+13`).
- **Campagne 5 (`BUG-007` interfaces droïdes) : `PASS` remise auto** (`Objet récupéré / perdu : Interface Tactique Droïde` après retrait de `ov_dh_56` sur `T3-M4` dans `000099 - TEST_AUTO`) ; partie neuve et Console Tactique restent à couvrir.
- **Campagne 1 (Ataru C HUD niv. 11+) : `BLOQUÉ`** (aucune sauvegarde de référence niv. 11+ ; max `000005 - Game4` = niv. 9).
- **Campagnes 3 (critiques fins) et 4 (`BUG-008`)** : conservées en attente dans `nests/Test/inbox.md`.
- [Rapport complet](../Test/content/2026-12-25_campagnes_lot2/rapport.md).

## 2026-12-26 — Test — `85eae85` validé sur `BUG-011a` (`6/6 PASS`) et `D3` (`PASS`)

- **`BUG-011a`** : **`6/6 PASS`** (`+0/+4`, `+2/+6`, `+4/+8`, et avec Échani II/III + `FOR -1` : `+9/+13`, `+11/+15`).
- **`D3`** : **`PASS`** (`u_a_unde_05` neuve à l'établi sur `a_medium_07` + Échanis III, `DEX 30/+10` → DEX admise `+5/+6/+5`, `DÉFENSE` stable `31/31/31`, `0` ligne parasite).
- Restants dans `nests/Test/inbox.md` : **D2** (attend la pose temporaire des 2 wrappers `_d2_diagnostics/` dans `Override/`), **Campagne 3**, **Campagne 4 (`BUG-008`)** et **Campagne 1** (`BLOQUÉ` faute de save niv. 11+).
- [Rapport complet](../Test/content/2026-12-26_85eae85_bug011a_d3/rapport.md).
