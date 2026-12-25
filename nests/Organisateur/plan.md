# Plan d'exécution — Organisateur

## TODO — Redesign & finalisation sur `main` (prochain tag groupé : refonte critiques + correctifs)

> **Règle impérative (« Pas touche au binaire »)** : 100 % portable (`.2da`, objets, NWScript). Aucun patch binaire requis pour le mod. Tout ce qui suit est à intégrer sur `main` dans le même futur tag de release.

### 1. Redesigns requis face aux limites moteur Odyssey
- [x] **Redesign de *Techniques Echanis III* (BUG-010)** — `Equilibrage` → `Mod-Moteur` → `Rédacteur-en-chef` / `Traducteur-EN` → `Test` *(implémenté, validé en jeu le 25/12/2026 et synchro CSV/guides FR+EN terminée ; reste la régénération PDF/paquet par `Distribution` à l'étape 4)*
- [ ] **Finalisation d'*Ataru C* (`OV_FORM_SABER_IV_ATARU`, ligne `300` remplaçant la forme `261`)** — **Décision utilisateur actée le 25/12/2026**
  - **Valeurs retenues** : `−2` CA générale, `−4` en parade de tirs, `+1` menace scriptée, `−5` Attaque sur **une seule cible active** tous porteurs confondus, **10 rounds (60 s)**. Prototype validé en jeu ([rapport](../Test/content/2026-12-25_ataru_c/rapport.md)).
  - **Terminé le 25/12/2026** : retrait des traces `[D20-Ataru]` (`Mod-Moteur`, `verify_overhaul.py` `333/333`), textes FR définitifs et guides FR (`Rédacteur-en-chef`), parité EN (`Traducteur-EN`), synchro TLK FR `136748`/`111626` (`Mod-Moteur`), intégration TSLPatcher (6 `.ncs`, `spells.2da` 261/300, `TLK_ATARU_DESC` FR/EN) et régénération des 4 PDF + `dist/` (`Distribution`).
  - **Seul reste à faire** : recette finale sur une sauvegarde niv. 11+ par `Test` (retrait de la marque au changement de forme via le sélecteur HUD).

### 2. Correctifs à regrouper sur `main` dans le même tag
- [ ] **BUG-011a — *Ambidextrie* (malus main gauche `-10` / écart main droite–gauche)** — `Mod-Moteur`
  - Appliquer des bonus d'attaque distincts par main (`ATTACK_BONUS_ONHAND` / `ATTACK_BONUS_OFFHAND`) dans `Ov_RefreshPassives` (`tools/build_scripts.py`), ex. `+2` droite / `+6` gauche au rang II pour retrouver `-4 / -4` avant le bonus `+2` d'arme équilibrée à droite (vérifier les rangs I, II et III). *(Note : BUG-011b FOR négative est déjà correct dans le bytecode.)*
- [ ] **Reporter sur `main` les 2 hotfixes de la lignée `1.3.x` absents de `main`** — `Mod-Moteur` & `Distribution`
  - **`1.3.2` (`c1def06`)** : branche TSLRCM du duel d'entraînement de Visas sur l'Ebon Hawk (`003EBO`, `003_Visas_Trn_Won = 1` + `k_trainend(200)`) dans `k_hen_damage01` (`tools/build_scripts.py`).
  - **`1.3.6` (`af15688`)** : localisation EN du résultat de *Tactical Scan* (`ov_scan_use_en.ncs` dans `tools/build_scripts.py` + `!SaveAs=ov_scan_use.ncs` dans `tools/build_installer.py`).
  - *(Déjà présents sur `main` : BUG-006 `baseitems.2da`, BUG-007 interfaces droïdes, BUG-008 résistance Force Foudre, BUG-009 règle générale robes Sith `build_enemies.py`, `1.3.5` `ov_scan_grant` dynamique.)*

### 3. Finalisation & tests de la refonte portable des critiques (déjà prototypée sur `main`)
- [x] **Validation en jeu du prototype NWScript** — `Mod-Moteur` & `Test` *(validé `PASS` le 25/12/2026 après correctif `Ov_GetRealDamageDealt()` : 20/20 vagues exactes, résidu `0` sur 10/10 sans Critiques massifs, PV `422==422` et `454==454`, établi `ov1m_055` et descriptions FR sans `\r` vérifiés — [rapport](../Test/content/2026-12-25_critiques_portables/rapport.md))*
- [ ] **Arbitrages & passe éditoriale FR → EN** — `Rédacteur-en-chef` → `Traducteur-EN`
  - Appliquer les choix `CRIT-1` (Feedback FR : `[D20-Overhaul] Critique non confirmé.` vs `Critique échoué.`) et `CRIT-2` (terminologie `Améliorations.csv`), mettre à jour les guides FR (`docs/*.md`) puis la parité EN (`docs/en/*.md`, `csv/en/` en CP1252 strict).
- [ ] **Migration de sauvegarde (107 modèles / 109 propriétés Critiques massifs)** — `Utilitaire`
  - Exécuter `tools/utilitaire/kotor2_utilitaire/saves/massive_criticals.py` sur la sauvegarde la plus récente (`000004 - Game3`, avec backup horodaté) une fois la refonte figée.

### 4. Assemblage & release finale — `Distribution` → `Organisateur`
- [ ] Mettre à jour `MOD_VERSION` dans `tools/paths.py`, raccorder dans `tools/build_installer.py` les ressources critiques (`ov_crit_msg`/`ov_crit_fail`, `itempropdef.2da`, `ov_scan_use_en.ncs`, `ov_scan_grant.nss`), régénérer `dist/KotOR2_D20_Overhaul/` (4 PDF + installateur décompressé) et le `.zip` final.
- [ ] Valider `verify_overhaul.py` (`0 FAILED`), `verify_coherence.py` (`0 FAILED`) et `dpr_check.py --selftest`, puis créer et pousser le tag de release.

## Suivi — Mise en route des tests automatisés en jeu (`Patch-Binaire` → `Test`)

- [x] **`Patch-Binaire`** : appliquer les patchs locaux de confort (`combat_log_all` + `ov_hudfontb.tpc`) sur `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (`6A522E71…`) puis notifier `Test`. *(Terminé le 24/12/2026 — `swkotor2.exe` SHA-256 `6749BED2…`, `ov_hudfontb.tpc` posé, émulation & selftest OK.)*
- [x] **`Test` (Phase 0 / 0.5)** : socle complet validé en jeu (`kotor2_driver_server.py` `:8081`, télémétrie `telemetry_dev` v2, `validate_phase05.py --live` PASS en 52 s, `local_player.py` + Basalt Vision PASS, `manuel_jeu_llm.md` v1.5).
- [x] **`Test` (Phase 1 — campagne initiale critiques portables)** : terminée (`PASS AVEC ANOMALIE MOTEUR MAJEURE`, 64/64 critiques + 9 échecs + migration + établi — rapport `nests/Test/content/2026-12-25_critiques_portables/rapport.md`).
- [x] **Correction & re-test critiques portables (`Patch-Binaire` → `Mod-Moteur` → `Test`)** :
  1. [x] `Patch-Binaire` : audit `GetTotalDamageDealt()` vs `GetDamageDealtByType()` terminé (`m_pLastDamageList[14] = GetTotalDamageDealt() - sum(GetDamageDealtByType(1<<i) for i=0..13)` ; `DAMAGE_TYPE_UNIVERSAL=8` contourne RD/boucliers et évite `acide` en FR).
  2. [x] `Mod-Moteur` : `Ov_GetRealDamageDealt()` (`m_pLastDamageList[14]`), passage à `DAMAGE_TYPE_UNIVERSAL (8)` (`contondants`), suppression du doublon `Raffinement Gamorréen II` sur les 72 `ov1m_*.uti`, normalisation `\r` → `\n` (0 `\r` sur 789 `.uti`), `verify_overhaul.py` `332/332`, `verifier_critiques.py` `10/10`, redéployé sur Steam `D:`.
  3. [x] `Test` : re-validation ciblée **PASS** (`20/20` vagues critiques exactes, résidu `0` sur `10/10` sans Critiques massifs, cosmétique établi OK ; `DAMAGE_TYPE_UNIVERSAL (8)` affiche toujours `acide` en FR sans impact sur les dégâts/PV).
