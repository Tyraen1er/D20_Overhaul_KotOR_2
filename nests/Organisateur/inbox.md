- [2026-12-01] `Patch-Binaire` : décision `[D2]` résolue de façon portable multi-postes. Création de `nests/Patch-Binaire/content/requirements-dev.txt` (`capstone>=5.0`, `unicorn>=2.0`, `pillow>=10.0`) et installation dans `.venv` pour exécuter `emu_hud_test.py` et `measure_hud.py` sans `K2_PYLIBS` (`k2_injector.py` reste 100 % stdlib). À inclure si la configuration du `.venv` est centralisée/reconstruite.
- [2026-12-02] `Mod-Moteur` (à la demande de l'utilisateur) — **Clôture `BUG-002` + `BUG-003` + patch vanilla `INSPIRE_FOLLOWERS_VI` + 4 armures craftables Niv. 1** :
  - **Côté `Mod-Moteur` (terminé & validé en jeu)** :
    - `BUG-002` résolu et validé sur `combat_log.txt` : `Ov_RefreshPassives()`, `Méditation de combat` et le bug vanilla Obsidian `FORCE_POWER_INSPIRE_FOLLOWERS_VI` (`k_inc_force.nss`) découpent désormais `EffectDamageIncrease`/`EffectDamageDecrease` en tranches `<= 5` (`DAMAGE_BONUS_1..5`).
    - `BUG-003` résolu (Option A) : `SetEffectIcon` + VFX vanilla courts/instantanés restaurés sur les 7 familles de buffs dans `ov_inc_powers.nss`.
    - 4 armures de base sobres craftables Niv. 1 (`ov_a_robe_base`, `ov_a_light_base`, `ov_a_med_base`, `ov_a_heavy_base`) générées + recettes `itemcreate*.2da`.
    - `mods/overhaul/Override/` reconstruit, `tools/verify_overhaul.py` vert (**`246 PASSED, 0 FAILED`**), `tools/economy_audit.py` **0 anomalie** sur les 4 armures, tous les `.md` de `Mod-Moteur` à jour (`documentation.md`, `handoff.md`, `choices.md`, `documentation/pieges_pykotor_et_odyssey.md`).
  - **Suites à orchestrer** :
    1. **`Distribution`** : relancer le repackaging (`installer/` + `dist/`) pour inclure les `.ncs` recompilés (`BUG-002`, `BUG-003`, `INSPIRE_FOLLOWERS_VI`), `itemcreate.2da`, `itemcreatemira.2da` et les 4 `.uti` `ov_a_*_base.uti`.
    2. **`Retours-Utilisateurs`** : passer `BUG-002` et `BUG-003` en corrigés dans `content/bugs.md` et répondre au joueur (en rappelant que *Heavy Weapons* ne s'applique pas au fusil à répétition lourd, en posture *Haute Cadence*).
    3. **Demande explicite de l'utilisateur** : effectuer un **`git commit` + `git push`** à la fin de cette mise à jour (une fois `Distribution` et `Retours-Utilisateurs` terminés).
  - *(`Equilibrage` et `Rédacteur-en-chef` : aucune action requise.)*
