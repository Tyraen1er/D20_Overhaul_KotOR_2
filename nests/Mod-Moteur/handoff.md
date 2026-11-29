# Handoff — Session du 28/11/2026

## Ce qui a été fait

- `tools/verify_overhaul.py` (renommé depuis `verify_passes123.py` par `Organisateur`) : ajout de `import sys` et `sys.exit(1)` dans la branche `if errors:` afin que la suite renvoie `1` en cas d'échec et `0` à 100 %. Validé par exécution (`187 PASSED, 0 FAILED`, `EXIT_CODE=0`).
- `choices.md` : projet en réserve sur le code de sortie retiré (résolu).
- `documentation.md` et `nests/Distribution/documentation.md` : comportement du code de sortie (`0` / `1`) mis à jour.
- Extraction des 233 icônes vanilla de dons (`swpc_tex_gui.erf` + `_reference/2da/feat.2da`, toutes en `32×32` PNG RGBA) dans `asset_KotOR/` à la racine du dépôt (demande ponctuelle de l'utilisateur pour création de nouvelles icônes).
- Liaison des 6 icônes custom (`assets/icones_dons/*.png`) dans `tools/build_overhaul.py` (`CUSTOM_FEAT_ICONS` + `build_custom_feat_icons()` : conversion stdlib PNG → `.tga` 32-bit BGRA non compressé `desc=0x08` dans `mods/overhaul/Override/`, `MOD_GAMORREAN_1..3` → `if_gamorrean01..03`, `MOD_ECHANI_1..3` → `if_echani01..03`). `mods/overhaul/` régénéré, `tools/verify_overhaul.py` étendu et vert (`189 PASSED, 0 FAILED`), et `Distribution` notifié via `nests/Distribution/inbox.md` pour ajouter `".tga"` dans `tools/build_installer.py` et resynchroniser `installer/` + `dist/`.
- Étude de faisabilité + prototype de test en jeu (`ov_scan_test`) **validé** (`DisplayMessageBox` avec StrRef `<CUSTOM9010>\n<CUSTOM9011>` + pause auto + 0 round depuis l'Inventaire). Découverte documentée dans `documentation/pieges_pykotor_et_odyssey.md`, `Retours-Utilisateurs` sollicité pour la réponse EN au joueur, point placé en réserve dans `choices.md` en attente du retour joueur, et dossier Steam nettoyé (`ov_scan_test.*` supprimés + réinstallation propre via `tools/install_to_game.py`).
- Bug `uti.additional_cost` → `uti.add_cost` corrigé dans `tools/build_items.py` (`ov_gam_adapt.uti` à `0/0`, `w_melee_ww_base` à `150/150`, `w_brifle_hr_base` à `200/200`) + harmonisation `Cost == AddCost` des 13 armes de base craftables Niv. 1 (`100`/`150`/`200` cr, répercutée sur les miroirs `ov1m_*.uti`). `mods/overhaul/` régénéré (`build_items.py`), 3 nouveaux tests ajoutés dans `tools/verify_overhaul.py` (`192 PASSED, 0 FAILED`), et `Distribution` notifié via `nests/Distribution/inbox.md`.
- Étape 2/4 (spécialisations de caractéristique & 18 icônes custom) : `CUSTOM_FEAT_ICONS` étendu aux 18 dons dans `tools/build_overhaul.py` (`if_gamorrean/echani/zabrak/gand/ithorian/twilek 01..03.tga`, labels techniques `MOD_*` conservés), `mods/overhaul/` reconstruit (`feat.2da` + `dialog.tlk` + 18 `.tga`), `tools/verify_overhaul.py` étendu aux 18 `.tga` et 18 noms FR (`193 PASSED, 0 FAILED`), et mentions Krayt/Matukai/Nomi mises à jour dans `nests/Mod-Moteur/` (`intent.md`, `plan.md`, `documentation.md`, `documentation/`).

## État pour la suite

- `plan.md` : restent la *Tenue de danse* (`max(CHA, DEX)` sur la CA dans `Ov_RefreshPassives()`) et le test moteur T3 (*Sérénité Ithorienne III*). `mods/overhaul/` est prêt pour l'étape `Distribution`.
