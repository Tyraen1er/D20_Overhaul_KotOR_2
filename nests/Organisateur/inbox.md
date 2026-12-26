
## 2026-12-26 — Test — Complément `D3` `PASS` & synthèse finale `D2` (`85eae85`)

- **Complément `D3` (`103per`, `a_medium_07` + Échanis III, `DEX 30/+10`)** :
  - **Rechargement avec marqueur `355`** : `DEXTÉRITÉ 30 (+6)`, **`DÉFENSE 31`** (`PASS`, persistance confirmée).
  - **Exemplaire pré-D3 sans marqueur `355`** : `DEXTÉRITÉ 30 (+6)`, **`DÉFENSE 32`** (double-compte `+1` confirmé ; remplacement par pièce D3 requis).
- **D2 (`[D20-D2]`)** : base exacte `Atk 13 == 13` / `Def 28 == 28` ; bonus montés `+4/+3` → écart **`−7`** exact (`20` vs `13`) ; **Juyo `+4`** confirmé ; écart `−4` sur `GetAC` sur coup étourdissant (`24` vs `28`).
- **`Coup critique` poings nus** : étourdissement confirmé (`last feat 8`).
- [Rapport complet](../Test/content/2026-12-26_d2_d3c_camp3/rapport.md).

## 2026-12-26 — Test — Lot final `85eae85` : `Campagne 3` (établi) `PASS` & `BUG-008` (*Tempête de Force*) `PASS` partiel

- **Campagne 3 (*Critiques massifs* établi, `103per`) : `PASS`** (`ov1m_055` + `u_m_cell_04` / `u_m_edge_01` propres, 0 `\r`, 0 doublon).
- **Campagne 4 (`BUG-008`, `005EBO`) : `PASS` partiel** — *Tempête de Force* (`50 PF`) validée sur `Sith A` (`23 vs 24` → `22` élec.) et `Sith B` (`26 vs 24` → `13` élec.). Restent en jeu : cible avec résistance à la Force, repli sous armure, déflecteur.
- **Résiduels toujours ouverts dans `nests/Test/inbox.md`** : Ataru C HUD (save histoire), `BUG-008` (résistance/armure/déflecteur), `BUG-007` (Console Tactique + partie neuve).
- [Rapport complet](../Test/content/2026-12-26_camp3_bug008_final/rapport.md).

## 2026-12-26 — Patch-Binaire
- `telemetry_dev` v3 développé dans `nests/Patch-Binaire/content/telemetry_dev_patches.py` (buffer `GS_BUF_CAPACITY` 1024 -> 4096 o, `.ovpatch` 32 Ko, 26 clés v2 conservées à l'identique, zéro commit/push).
- Clés ajoutées (`ingame=1`) — Équipe : `party_count`, `party1_valid`, `party1_name`, `party1_hp`, `party1_hp_max`, `party1_fp`, `party1_fp_max`, `party1_x_mm`, `party1_y_mm`, `party1_combat`, `party2_valid`, `party2_name`, `party2_hp`, `party2_hp_max`, `party2_fp`, `party2_fp_max`, `party2_x_mm`, `party2_y_mm`, `party2_combat`.
- Clés ajoutées (`ingame=1`) — Dialogue / Terminal (`dialog_p` + `computer_p`) : `dlg_active`, `dlg_speaker`, `dlg_text`, `dlg_reply_count`, `dlg_reply_1`..`dlg_reply_9` (selon `dlg_reply_count`).
- Validation OK : `k2_injector.py selftest` (Capstone 26 stubs x86 à 100 %), `emu_telemetry_test.py` (Unicorn v3 complet + pointeurs nuls), `emu_log_export_test.py` et `emu_hud_test.py`.
- Pose locale effectuée (jeu fermé, backup `swkotor2.exe.bak.20261226_191846`) sur `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (`6 621 184` o).
- Nouveau SHA-256 : `8773379564F223F433909E5A763BE19C6AAA3E49EDFDD57ABEFD12E90FE2FE35` (`.ovpatch` 16 808 / 32 768 o).
