- **2026-06-22 — `Mod-Moteur` — Ressources de la première refonte portable des critiques**
  - Le build local de `main` fournit désormais `itempropdef.2da`, les UTI dont la propriété 49 a été remplacée, `baseitems.2da` et les wrappers d’attaque et de dégâts. Le manifeste rattache les 109 propriétés aux 107 modèles. [Manifeste](../../mods/overhaul/critical_migration.json)
  - Pour Feedback, ajouter deux StrRefs à chaque TLK. EN par défaut `[D20-Overhaul] Critical hit!` et `[D20-Overhaul] Critical confirmation failed.`. FR `[D20-Overhaul] Critique !` et `[D20-Overhaul] Critique échoué.`. Les gabarits `ov_crit_msg_tsl.nss` et `ov_crit_fail_tsl.nss` doivent compiler en `ov_crit_msg.ncs` et `ov_crit_fail.ncs`. Remapper leurs deux jetons vers les StrRefs de pose.
  - La description FR des dons 212–214 explique le double critique aux poings nus. Suffixe EN proposé `With no weapon or gloves equipped, a confirmed natural 20 on a regular attack can score a double critical if the mod also confirms a critical on the same strike.`
  - Le build de travail sert aux essais. Ataru 261 conserve provisoirement le verdict natif pour les sabres concernés. Le premier build utilise une confirmation par attaque de contact silencieuse. [Plan des vérifications restantes](../Mod-Moteur/plan.md#critiques-portables)


## 2026-12-22 — Mod-Moteur — Compiler l’octroi de Tactical Scan avec l’index de pose

Le moteur sur main délègue à ov_scan_grant.ncs. Son gabarit mods/overhaul/src/ov_scan_grant_tsl.nss contient #2DAMEMORY0#.
Dans build_installer.py, exclure ov_scan_grant.ncs de la copie des NCS statiques, comme ov_scan_msg.ncs. Copier le gabarit vers tslpatchdata/ov_scan_grant.nss en remplaçant #2DAMEMORY0# par le jeton de spell_row_to_mem[spell_ids["FORCE_POWER_TACTICAL_SCAN"]], soit #2DAMEMORY27# dans le ZIP 1.3.4. Ajouter ov_scan_grant.nss à compile_scripts dans les deux INI avec Replace.
Le jeton est produit par la section AddRow du Scanner tactique. Conserver le compilateur et nwscript.nss déjà livrés pour ov_scan_msg. Distribuer les binaires appelants du même build que le gabarit.
Sur les INI EN/FR de 1.3.4, le remappage et la compilation réelle donnent un octroi aux indices 287, 288, 307 et 587 selon les lignes préexistantes. Octroi unique, garde du prologue et reprise d’un PJ connaissant l’ancien index testés. verify_overhaul.py passe 331/331 sur main. Contrôler la pose complète FR/EN du prochain paquet sur une table de base et une table étendue.
- **2026-12-25 — `Rédacteur-en-chef`** : Mise à jour éditoriale FR pour **BUG-010** (`Techniques Echanis III`) dans deux sources Markdown FR :
  - `docs/02_dons_postures_et_specialisations.md` (L75) : `**+3 DEX**<br>**Compense en Défense** la part de DEX bloquée par le plafond de l'armure *(sous le plafond de +10 du poste « dons et effets » ; la ligne DEX de la fiche peut rester plafonnée)*`.
  - `docs/MEMENTO_BUILDS.md` (L66) : `+3 DEX · **Compense la DEX bloquée par l'armure** *(plafond +10 « dons & effets »)*`.
  - **PDF concernés** : `docs/KotOR2_D20_Overhaul_Guide_Joueur_FR.pdf` (guide complet) et `docs/KotOR2_D20_Overhaul_Memento_Builds_FR.pdf` (Mémento) — à régénérer lors de la prochaine sortie de contenu concernée.

- **2026-12-25 — `Traducteur-EN`** : Parité EN appliquée pour **BUG-010** (`Echani Precision III` / `MOD_ECHANI_3`) : `csv/en/Kotor 2 - Rebalancing - Feats.csv` (L462-464, 0 erreur CP1252), `docs/en/02_feats_stances_and_specializations.md` (L75) et `docs/en/BUILD_CHEATSHEET.md` (L66). À inclure dans la prochaine régénération des textes en jeu / PDF EN.
