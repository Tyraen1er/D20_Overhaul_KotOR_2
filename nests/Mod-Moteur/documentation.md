# Documentation — Moteur Odyssey, Scripts & Pipeline de Build

## Chaîne de compilation et de test

Toutes les commandes s'exécutent depuis la racine du projet avec `.venv\Scripts\python.exe` :

1. `tools/build_overhaul.py` : génère les `.2da` modifiés (`feat.2da`, `spells.2da`, `baseitems.2da`, `classes.2da`, `skills.2da`, `itemcreate.2da`, `itemcreatemira.2da`, `featgain.2da`, `classpowergain.2da`, `autobalance.2da`, `forceshields.2da`, `iprp_resistcost.2da`, `upgrade.2da`), les 18 icônes custom de dons `.tga` 32-bit depuis `assets/icones_dons/` (`if_gamorrean01..03`, `if_echani01..03`, `if_zabrak01..03`, `if_gand01..03`, `if_ithorian01..03`, `if_twilek01..03`) et `dialog.tlk` FR dans `mods/overhaul/` + tables d'IDs (`feat_ids.json`, `spell_ids.json`, `baseitem_1m_map.json`).
2. `tools/build_items.py` (+ `tools/weapon_taxonomy.py`) : génère les `.uti` rééquilibrés (équipements, 224 armes avec bloc minimaliste `[Mod D20-Overhaul]` Famille/Maniement FR/EN dont 5 armes T3 de maître `ov_w_*_t3`, 106 armures/bures dont 4 armures de base craftables Niv. 1 `ov_a_*_base` avec texte FR/EN préservé + bloc `[Mod D20-Overhaul]` Catégorie/RD/Force + Propriétés notables, 226 améliorations, 90 cristaux de l'Exilé, 72 jumeaux 1M `ov1m_*.uti` + `gamorrean_swap_map.json`), 6 boutiques marchands endgame TSLRCM (`.utm`), le système d'Adaptateur Gamorréen (`ov_gam_adapt.uti`, `ov_gam_term.utp`, `ov_gam_conv.dlg`), la Capsule fumigène tactique (`ov_smoke_gren.uti`) et les assets de la **Refonte Droïdes** (`p_t3m4/p_g0t0/p_hk47.utc`, module dédié `ov_drd_console.uti` Plot=1 / 3× remis au PJ, 63 peaux `ov_dh_01..63.uti`, `ov_drd_term/lterm/turret.utp`, `ov_drd_conv.dlg`, `ov_drd_lvl.dlg` ; les 7 boucliers déflecteurs vanilla restent intacts).
3. `tools/build_scripts.py` (+ `tools/build_droid_scripts.py`) : génère et compile les scripts NWScript (`ov_inc_core.nss`, `ov_inc_droids.nss`, `ov_inc_powers.nss`, `ov_inc_gamswap.nss`, 54 scripts `ov_drd_*.ncs` de la Refonte Droïdes, `ov_smoke_use.ncs`, scan tactique 0 PF PJ uniquement `ov_scan_use.ncs` + wrapper 4 lignes `ov_scan_msg.ncs` / `src/ov_scan_msg_tsl.nss` pour `[CompileList]` TSLPatcher, wrappers `k_def_*`/`k_hen_*`, `k_sp1_generic.ncs`, `k_sup_bands.ncs`, `k_sup_grenade.ncs`, `a_q_cryst_change.ncs`, `c_q_cryst_change.ncs`) via `nwnnsscomp.exe` dans `mods/overhaul/_compile_stage/`.
4. `tools/build_enemies.py` : applique l'habillage et les profils aux templates `.utc` ennemis.
5. `tools/verify_overhaul.py` : exécute les 273 tests de non-régression (affiche `ALL CHECKS PASSED 100%!`, code de sortie `0` si tout passe, `1` en cas d'échec).
6. `tools/install_to_game.py` : déploie dans le dossier Steam local pour test en jeu rapide.

## Références techniques essentielles (`documentation/`)

- **Correctifs `.venv` (`pykotor`) & pièges d'exécution en jeu** → lire [`documentation/pieges_pykotor_et_odyssey.md`](documentation/pieges_pykotor_et_odyssey.md) avant toute intervention sur `.venv`, `pykotor`, les `.2da` ou les scripts NWScript.
- **Ce qui est moddable vs hardcodé dans `swkotor2.exe` (offsets établi, `UpgradeLevel`, `forbiditemmask`, hooks `1005`/`1006`, `classes.2da`, leviers ennemis, limites HUD Droïdes)** → lire [`documentation/architecture_odyssey_et_limites.md`](documentation/architecture_odyssey_et_limites.md).
- **Méthodologie capacités actives Droïdes & Console Tactique (`CONVERSATION_TYPE_COMPUTER`, peau `CARMOUR`, charges/regen, pièges `.dlg`)** → lire [`documentation/capacites_droides_et_terminal.md`](documentation/capacites_droides_et_terminal.md) avant d'implémenter des pouvoirs de droïdes.
- **Variables locales NWScript (registre des slots) & pièges avérés de la Refonte Droïdes** → lire [`documentation/variables_locales_et_pieges_droides.md`](documentation/variables_locales_et_pieges_droides.md) avant d'ajouter une `LocalNumber`/`LocalBoolean` ou un `DelayCommand` dans un script de dialogue.
- Chemins centralisés du dépôt : `tools/paths.py` (utilisé par les scripts de build).
- Ressources vanilla extraites : `_reference/scripts/` (638 `.nss`), `_reference/2da/`, `_reference/tlk/dialog.tlk.bak` et `_reference/assets_kotor/icones_dons/` (233 icônes PNG de dons).
- Assets personnels du mod : `assets/icones_dons/` (`ASSETS_FEAT_ICONS_DIR` dans `tools/paths.py`, sources PNG des icônes custom à convertir en `.tga`/`.tpc` pour le jeu).
