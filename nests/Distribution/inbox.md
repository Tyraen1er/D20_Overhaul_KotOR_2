- **2026-06-22 — `Mod-Moteur` — Ressources de la première refonte portable des critiques**
  - Le build local de `main` fournit désormais `itempropdef.2da`, les UTI dont la propriété 49 a été remplacée, `baseitems.2da` et les wrappers d’attaque et de dégâts. Le manifeste rattache les 109 propriétés aux 107 modèles. [Manifeste](../../mods/overhaul/critical_migration.json)
  - Pour Feedback, ajouter deux StrRefs à chaque TLK. EN par défaut `[D20-Overhaul] Critical hit!` et `[D20-Overhaul] Critical confirmation failed.`. FR `[D20-Overhaul] Critique !` et `[D20-Overhaul] Critique échoué.`. Les gabarits `ov_crit_msg_tsl.nss` et `ov_crit_fail_tsl.nss` doivent compiler en `ov_crit_msg.ncs` et `ov_crit_fail.ncs`. Remapper leurs deux jetons vers les StrRefs de pose.
  - La description FR des dons 212–214 explique le double critique aux poings nus. Suffixe EN proposé `With no weapon or gloves equipped, a confirmed natural 20 on a regular attack can score a double critical if the mod also confirms a critical on the same strike.`
  - Le build de travail sert aux essais. Ataru 261 conserve provisoirement le verdict natif pour les sabres concernés. Le premier build utilise une confirmation par attaque de contact silencieuse. [Plan des vérifications restantes](../Mod-Moteur/plan.md#critiques-portables)

- **2026-12-25 — `Organisateur` — Arbitrage `CRIT-1` validé par l'utilisateur**
  - Lors du raccord de la refonte portable des critiques (`ov_crit_fail`), utiliser le libellé FR validé **`[D20-Overhaul] Critique non confirmé.`** (au lieu de `[D20-Overhaul] Critique échoué.`).
