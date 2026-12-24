
## 2026-12-24 — Test (Module dev-only `feedback_log.txt` + `game_state.txt`)
Validation utilisateur reçue pour créer, qualifier (Unicorn + `selftest`) et installer sur `swkotor2.exe` Steam local (actuellement fermé) un module réversible *dev-only* séparé de `combat_log_all` :
1. `feedback_log.txt` : export `[HH:MM:SS] <msg>\r\n` des messages Feedback (`PT_FB_MSG_LIST` / `SendMessageToPC` action 374), reset au lancement et exclusion de `LoadCombatMsgList`.
2. `game_state.txt` : snapshot `key=value` réécrit en place ~4 fois/s (`FILE_SHARE_READ|WRITE`) exposant `tick`, `paused`, `combat`, `screen`, `leader_x_mm`/`y_mm`/`z_mm` (ou float), orientation `leader_ox_milli`/`oy_milli`, PV/PF et cible active si accessible.
