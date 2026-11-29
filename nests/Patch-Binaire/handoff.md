# Handoff — Patch-Binaire

## Session courante
- Mesuré au pixel près sur le screenshot `20261129190538_1.jpg` la vraie cause des deux écarts simultanés (grand vide de `63` px en haut + débordement de `11` px en bas) : le contrôle `+0x71e4` (`LBL_CMBTACTIVE`) possède un **décalage vertical interne de `+57` px** par rapport à `+0x709c` (`LBL_CMBTMSGBG`).
- Compensé directement sur `txt_rect` : **`top -= 52`**, `height -= 16`, `left += 10`, `width -= 20` (remonte tout le bloc texte de `58` px pour remplir le haut du cadre et rentrer proprement la ligne basse à l'intérieur du bord rouge).
- Restauré `swkotor2.exe.orig`, validé `selftest` Capstone (11/11 stubs OK) et ré-appliqué `combat_log_all` (SHA-256 `A6F127EC...`).

## En attente
- Vérification en jeu du centrage vertical parfait après compensation `top -= 52`.
