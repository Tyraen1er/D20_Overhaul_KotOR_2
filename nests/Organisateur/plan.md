# Plan d'exécution — Organisateur

## TODO — Redesign & finalisation sur `main` (prochain tag groupé : refonte critiques + correctifs)

> **Règle impérative (« Pas touche au binaire »)** : 100 % portable (`.2da`, objets, NWScript). Aucun patch binaire requis pour le mod. Tout ce qui suit est à intégrer sur `main` dans le même futur tag de release.

### 1. Redesigns requis face aux limites moteur Odyssey
- [x] **Redesign de *Techniques Echanis III* (BUG-010) & Lot D3 Défense** — `Equilibrage` → `Mod-Moteur` → `Rédacteur-en-chef` → `Traducteur-EN` → `Distribution` *(implémenté et assemblé localement le 26/12/2026 : Ambidextrie `+2/+4/+6` et Échanis III dans le poste d'esquive partagé plafonné à `+10`, plafond de DEX effectif intégrant propriété 68 intrinsèque + sous-couche montée, `Feats.csv` + guides FR/EN + 4 PDF + `dist/` synchronisés, `verify_overhaul.py` `344/344`, `verify_coherence.py` `53/53` ; seul le contrôle en jeu à l'établi après sauvegarde/rechargement reste en file dans `Test/inbox.md` pour le poste `D:\`)*
- [ ] **Finalisation d'*Ataru C* (`OV_FORM_SABER_IV_ATARU`, ligne `300` remplaçant la forme `261`)** — **Décision utilisateur actée le 25/12/2026**
  - **Valeurs retenues** : `−2` CA générale, `−4` en parade de tirs, `+1` menace scriptée, `−5` Attaque sur **une seule cible active** tous porteurs confondus, **10 rounds (60 s)**. Prototype validé en jeu ([rapport](../Test/content/2026-12-25_ataru_c/rapport.md)).
  - **Terminé le 25/12/2026** : retrait des traces `[D20-Ataru]` (`Mod-Moteur`, `verify_overhaul.py` `333/333`), textes FR définitifs et guides FR (`Rédacteur-en-chef`), parité EN (`Traducteur-EN`), synchro TLK FR `136748`/`111626` (`Mod-Moteur`), intégration TSLPatcher (6 `.ncs`, `spells.2da` 261/300, `TLK_ATARU_DESC` FR/EN) et régénération des 4 PDF + `dist/` (`Distribution`).
  - **Seul reste à faire** : recette finale sur une sauvegarde niv. 11+ par `Test` (retrait de la marque au changement de forme via le sélecteur HUD).

### 2. Correctifs regroupés sur `main` pour la prochaine release
- [x] **BUG-011a — *Ambidextrie I–III* (malus main gauche `-10` / écart main droite–gauche)** — `Mod-Moteur` *(implémenté le 25/12/2026 : compensations droite/gauche `+0/+4`, `+2/+6`, `+4/+8`, cumul validé en émulation Odyssey avec Techniques Echanis et FOR négative ; `verify_overhaul.py` `336/336`)*
- [x] **Reports sur `main` des 2 hotfixes de la lignée `1.3.x`** — `Mod-Moteur` & `Distribution` *(intégrés le 25/12/2026 : `1.3.2` Visas `003EBO` dans `k_hen_damage01`, `1.3.6` `ov_scan_use_en.ncs` avec `!SaveAs=ov_scan_use.ncs` en EN dans `tools/build_installer.py`, 4 PDF + `dist/` régénérés, `verify_overhaul.py` `336/336`, `verify_coherence.py` `53/53`)*

### 3. Finalisation & tests de la refonte portable des critiques (déjà prototypée sur `main`)
- [x] **Validation en jeu du prototype NWScript** — `Mod-Moteur` & `Test` *(validé `PASS` le 25/12/2026 après correctif `Ov_GetRealDamageDealt()` : 20/20 vagues exactes, résidu `0` sur 10/10 sans Critiques massifs, PV `422==422` et `454==454`, établi `ov1m_055` et descriptions FR sans `\r` vérifiés — [rapport](../Test/content/2026-12-25_critiques_portables/rapport.md))*
- [x] **Arbitrages & passe éditoriale FR → EN** — `Rédacteur-en-chef` → `Traducteur-EN` → `Mod-Moteur` *(terminé le 26/12/2026 : `CRIT-1`/`CRIT-2` clos, 5 guides FR et 5 guides EN mis à jour, 74 UTI hors CSV régénérées avec libellés FR/EN Critiques massifs, `verify_overhaul.py` `346/346`)*
- [x] **Confirmation explicite D2** — `Mod-Moteur` *(implémenté le 26/12/2026 : `d20 + Attaque estimée + Juyo +4 >= GetAC(cible)`, `CRIT-3` clos, 19 scénarios + 120 jets, bilan déposé à `Equilibrage` et 3 contrôles en jeu déposés à `Test`)*
- [ ] **Migration de sauvegarde (107 modèles / 109 propriétés Critiques massifs)** — `Utilitaire`
  - Script `massive_criticals.py` validé (18 tests + migration synthétique 107 modèles / 109 propriétés idempotente) ; exécution sur ta sauvegarde réelle `000004 - Game3` (avec backup horodaté) réservée au gel de la release.

### 4. Assemblage & release finale — `Distribution` → `Organisateur`
- [x] **Assemblage local complet sur `main`** — `Distribution` & `Utilitaire` *(terminé le 26/12/2026 : `Kotor2_D20_Overhaul_Utilitaire.exe` recompilé et inclus, `ov_crit_msg.nss`/`ov_crit_fail.nss` dans `[CompileList]` EN/FR, 4 PDF + `dist/` reconstruits, CRC OK sur 1 275 entrées, `verify_overhaul.py` `346/346`, `verify_coherence.py` `53/53`)*
- [ ] **Finalisation du tag de release** *(après tests en jeu sur le poste `D:\` et choix du numéro de version)* : monter `MOD_VERSION` dans `tools/paths.py`, régénérer logo + `dist/`, puis créer et pousser le tag de release.

## Suivi — Mise en route des tests automatisés en jeu (`Patch-Binaire` → `Test`)

- [x] **`Patch-Binaire`** : appliquer les patchs locaux de confort (`combat_log_all` + `ov_hudfontb.tpc`) sur `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (`6A522E71…`) puis notifier `Test`. *(Terminé le 24/12/2026 — `swkotor2.exe` SHA-256 `6749BED2…`, `ov_hudfontb.tpc` posé, émulation & selftest OK.)*
- [x] **`Test` (Phase 0 / 0.5)** : socle complet validé en jeu (`kotor2_driver_server.py` `:8081`, télémétrie `telemetry_dev` v2, `validate_phase05.py --live` PASS en 52 s, `local_player.py` + Basalt Vision PASS, `manuel_jeu_llm.md` v1.5).
- [x] **`Test` (Phase 1 — campagne initiale critiques portables)** : terminée (`PASS AVEC ANOMALIE MOTEUR MAJEURE`, 64/64 critiques + 9 échecs + migration + établi — rapport `nests/Test/content/2026-12-25_critiques_portables/rapport.md`).
- [x] **Correction & re-test critiques portables (`Patch-Binaire` → `Mod-Moteur` → `Test`)** :
  1. [x] `Patch-Binaire` : audit `GetTotalDamageDealt()` vs `GetDamageDealtByType()` terminé (`m_pLastDamageList[14] = GetTotalDamageDealt() - sum(GetDamageDealtByType(1<<i) for i=0..13)` ; `DAMAGE_TYPE_UNIVERSAL=8` contourne RD/boucliers et évite `acide` en FR).
  2. [x] `Mod-Moteur` : `Ov_GetRealDamageDealt()` (`m_pLastDamageList[14]`), passage à `DAMAGE_TYPE_UNIVERSAL (8)` (`contondants`), suppression du doublon `Raffinement Gamorréen II` sur les 72 `ov1m_*.uti`, normalisation `\r` → `\n` (0 `\r` sur 789 `.uti`), `verify_overhaul.py` `332/332`, `verifier_critiques.py` `10/10`, redéployé sur Steam `D:`.
  3. [x] `Test` : re-validation ciblée **PASS** (`20/20` vagues critiques exactes, résidu `0` sur `10/10` sans Critiques massifs, cosmétique établi OK ; `DAMAGE_TYPE_UNIVERSAL (8)` affiche toujours `acide` en FR sans impact sur les dégâts/PV).
