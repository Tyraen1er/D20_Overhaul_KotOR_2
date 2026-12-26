# Handoff — Traducteur-EN (2026-12-26)

- **Lot D3 EN appliqué et vérifié** :
  - `csv/en/Kotor 2 - Rebalancing - Feats.csv` (`MOD_AMBIDEXTRY_1`–`3`, `MOD_ECHANI_3` — colonne mécanique + `Description (mod)`, 330×9, 0 erreur CP1252).
  - `docs/en/02_feats_stances_and_specializations.md`, `docs/en/03_armor_and_defenses.md`, `docs/en/BUILD_CHEATSHEET.md`.
- **Refonte portable des critiques EN appliquée (`CRIT-1`/`CRIT-2` clos Option A)** :
  - 5 guides EN mis à jour en parité stricte FR/EN (dégâts critiques *Unstoppable* ignorant la RD, encadré critique en jeu, double critique aux poings nus sans arme ni gants) :
    - `docs/en/README.md`
    - `docs/en/02_feats_stances_and_specializations.md`
    - `docs/en/06_weapons_workbench_and_crystal.md`
    - `docs/en/07_combat_and_enemies.md`
    - `docs/en/BUILD_CHEATSHEET.md`
  - Relais EN CP1252 transmis à `Mod-Moteur` (`nests/Mod-Moteur/inbox.md`) pour les 74 `.uti` hors CSV : `Critical: <range>, x<mult>`, `Massive Criticals: +<dice>` (17 armes fixes + 9 cristaux), `Massive Criticals: +<dice> (with component installed)` (48 armes à emplacement variable), et feedback `[D20-Overhaul] Critical hit!` / `[D20-Overhaul] Critical confirmation failed.`.
  - `Distribution` notifié dans `nests/Distribution/inbox.md` ; `inbox.md` vidé et `plan.md` mis à jour.
- **Contrôle `tools/verify_coherence.py`** : 49 PASSED, 4 FAILED (uniquement les 4 PDF FR/EN à régénérer par `Distribution`).
