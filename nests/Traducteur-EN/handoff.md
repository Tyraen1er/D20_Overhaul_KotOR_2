# Handoff — Traducteur-EN (2026-12-17)

- **Audit EN prêt pour la refonte portable des critiques (`main`, post-`c02504b`)** :
  - **`Rédacteur-en-chef` (`tri-rd6nkxvk`)** est encore en cours d'exécution sur les sources FR ; la traduction/synchronisation EN attend ses formulations FR finales afin de garantir une parité stricte.
  - **Feedback EN validé (100 % ASCII / CP1252 strict)** :
    - `[D20-Overhaul] Critical hit!`
    - `[D20-Overhaul] Critical confirmation failed.`
  - **Passages EN identifiés à synchroniser dès livraison FR** :
    - `docs/en/06_weapons_workbench_and_crystal.md` : L16-L17 (visibilité en jeu sur fiches d'armes suite à `critthreat = 0` et neutralisation propriété native 49 *Massive Criticals* sur 98 `.uti`), L21-L64 (catalogue / note *Unstoppable* + *Unarmed* double-crit), L81-L92 (rôles *Edge*/*Power Pack*/*Lens*/*Crystals* pour *Keen* & *Massive Criticals*).
    - `docs/en/07_combat_and_enemies.md` : section/encadré résolution des coups critiques (*Unstoppable* bypasses DR, confirmation, feedback `[D20-Overhaul] ...`, *feature* mains nues).
    - `docs/en/02_feats_stances_and_specializations.md` : L61-L62 (*What about Unarmed Combat?* — potentiel double-crit), L27 (*Dueling*) et L59 (*Assassin Fire*).
    - `docs/en/BUILD_CHEATSHEET.md` : L18-L26 (*Core Build Rules*), L193-L199 (Établi).
    - `docs/en/README.md` : synthèse si mise à jour côté FR.
    - `csv/en/` : `Weapons.csv` (L25 *Unarmed*, L17/L22 *Hold-out*, etc.), `Feats.csv` (`UNARMED_SPECIALIST_I-III` L211-L213, `MOD_DUEL_1-3` L251-L253, `MOD_SPEC_ASSASSIN_3` L281), `Upgrades.csv` (les ~40 descriptions *Massive Criticals* contiennent déjà la mention `• Massive Criticals +...` en CP1252 valide).
- **Travaux antérieurs de la session** : `choices.md` vidé (parité CSV armes & 12 CSV vérifiée), `inbox.md` traité (parité EN *Total Evasion* confirmée + correctif CP1252 `→` -> `->` sur `EVASION` L126 de `Feats.csv`, `Distribution` notifié).
