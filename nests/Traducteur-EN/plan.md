# Plan d'exécution — Traducteur-EN

## Refonte portable des critiques (en attente des sources FR finales de `Rédacteur-en-chef`)

1. Synchroniser `docs/en/*.md` (`06_weapons_workbench_and_crystal.md`, `07_combat_and_enemies.md`, `02_feats_stances_and_specializations.md`, `BUILD_CHEATSHEET.md`, `README.md`) en parité stricte avec les ajouts FR de `Rédacteur-en-chef` :
   - Visibilité en jeu suite à `critthreat = 0` et à la neutralisation de la propriété native 49 (*Massive Criticals*) sur 98 `.uti`.
   - Nouvelle règle : vague de dégâts critiques *Unstoppable* (ignore la RD).
   - Comportement à mains nues (*unarmed* double-crit potential) présenté comme une *feature*.
2. Synchroniser les lignes concernées de `csv/en/` (`Weapons.csv`, `Feats.csv`, `Upgrades.csv` selon les edits FR) en vérifiant le CP1252 strict.
3. Confirmer les chaînes EN de feedback (`[D20-Overhaul] Critical hit!` et `[D20-Overhaul] Critical confirmation failed.`) et toute autre chaîne TLK EN éventuelle dans `nests/Traducteur-EN/content/`, puis notifier `Distribution` via `inbox.md`.
4. Exécuter `tools/verify_coherence.py` et mettre à jour le nid (sans `git commit`/`git push`).
