# Documentation — Architecture & Organisation du Projet

## 1. Topologie des nids (mise à jour le 17/12/2026)

Le projet est structuré en **10 nids** (1 méta-nid d'architecture + 8 nids opérationnels aux frontières strictes + 1 nid de secours transverse), chacun encadré dans son `intent.md` par une sous-section `### File permissions` (`EDIT` / `READ-ONLY` en refus par défaut) :

- **[Organisateur](intent.md)** : architecture des fichiers du dépôt (`tools/paths.py`, `README.md`, `.gitignore`, `.trieste-nests/`, dossiers), cohérence globale des nids et règles transverses.
- **[Mod-Moteur](../Mod-Moteur/intent.md)** : chef développeur du mod — implémentation Odyssey/NWScript, générateurs Python (`build_overhaul.py`, `build_items.py`, `build_scripts.py`, `build_droid_scripts.py`, `build_enemies.py`), extraction (`k2mod.py`, `extract_*.py`), correctifs `.venv` de `pykotor` et suite de vérification (`verify_overhaul.py`). Ne touche pas au packaging `installer/`/`dist/`/PDF ni à l'édition binaire de `swkotor2.exe`.
- **[Patch-Binaire](../Patch-Binaire/intent.md)** : reverse engineering et édition binaire ciblée de `swkotor2.exe` (offsets, patchs reproductibles et réversibles sur les éléments hardcodés du moteur, sans jamais versionner `swkotor2.exe`).
- **[Utilitaire](../Utilitaire/intent.md)** : dev externe — outils compagnons hors-jeu (`tools/utilitaire/`, propriété exclusive y compris `i18n.py` : convertisseur `Vanilla ↔ Overhaul`, assistant Respec `.exe`, réparation de descriptions en sauvegarde).
- **[Equilibrage](../Equilibrage/intent.md)** : game design chiffré, scripts de test et d'audit (`balance.py`, `balance.toml`, `dpr_check.py`, `dpr_data.json`, `dpr_review.py`, `k2balance.py`, `actives_audit.py`, `force_audit.py`, `economy_audit.py`, `companions_audit.py`, `companions_builds_sim.py`, `rapports_inbox.py`, `build_craft_csv.py`), viabilité des changements et colonnes mécaniques des 12 CSV FR (`csv/fr/`).
- **[Rédacteur-en-chef](../Rédacteur-en-chef/intent.md)** : rédacteur & gardien du lore Star Wars / KotOR (langue française) — colonnes éditoriales des CSV FR, `csv/fr/textes_refonte_droides.md`, cohérence narrative et guides joueur Markdown FR (`docs/*.md` hors `HOW_TO_TRANSLATE.md`). Aucun accès au code Python du mod/installateur/utilitaire, aucune traduction EN ni packaging.
- **[Traducteur-EN](../Traducteur-EN/intent.md)** : localisation anglaise complète — parité stricte EN depuis les sources FR validées : 12 CSV `csv/en/`, guides `docs/en/*.md`, `docs/HOW_TO_TRANSLATE.md`, et livrables de chaînes EN dans `nests/Traducteur-EN/content/` transmis via `inbox.md` à `Distribution` et `Utilitaire`.
- **[Distribution](../Distribution/intent.md)** : responsable du produit fini — gère la chaîne de fabrication sans fouiller ni modifier le code interne du mod : génération des PDF (`tools/build_pdf.py`, `docs/*.pdf`), assemblage de l'installateur TSLPatcher (`tools/build_installer.py` en propriété exclusive, `installer/`), contrôle systématique de cohérence pré-release (`tools/verify_coherence.py`) et zippage final (`dist/`).
- **[Retours-Utilisateurs](../Retours-Utilisateurs/intent.md)** : filtre & vitrine communauté — juge la pertinence des retours joueurs avec l'utilisateur (sans accès au code `tools/`, `mods/` ni `_reference/`), dispatche les tâches validées dans les `inbox.md` des autres nids et prépare les textes publics (changelogs, pages NexusMods/DeadlyStream, annonces, réponses).
- **[Backup-LLM](../Backup-LLM/intent.md)** : nid de secours transverse — lorsque les autres nids sont désactivés faute de quota principal, hérite dynamiquement des permissions `EDIT`/`READ-ONLY` de l'`intent.md` du nid repris (à l'exclusion de tous les `intent.md` et `choices.md`, verrouillés en `READ-ONLY`).

### Frontières clés anti-collision

- **Code du mod et produit fini** : `Mod-Moteur` code et génère `mods/overhaul/` et maintient `verify_overhaul.py`. `Distribution` assure la chaîne de génération finale et produit `installer/` et `dist/` (sans `-f`, avec `verify_overhaul.py` en contrôle seul).
- **Guides PDF et `tools/build_pdf.py`** : consulter les responsabilités éditoriales dans [l’intention de Rédacteur-en-chef](../Rédacteur-en-chef/intent.md#working-rules) et la génération des livrables dans [l’intention de Distribution](../Distribution/intent.md#working-rules).
- **Textes & Lore FR vs Traduction EN (`Rédacteur-en-chef` vs `Traducteur-EN`)** : `Rédacteur-en-chef` est la source de vérité en français (plume, lore, descriptions FR, guides FR) ; `Traducteur-EN` maintient la parité anglaise (`csv/en/`, `docs/en/`, `HOW_TO_TRANSLATE.md`, textes EN de l'installateur et de `Utilitaire`).
- **Textes & Lore vs Mécaniques (`Rédacteur-en-chef` vs `Equilibrage`)** : `Equilibrage` gouverne les valeurs chiffrées et tests de builds ; `Rédacteur-en-chef` gouverne la plume, le lore, les descriptions et les guides Markdown FR.
- **Architecture vs Retours (`Organisateur` vs `Retours-Utilisateurs`)** : `Organisateur` gère la structure du dépôt et des nids ; `Retours-Utilisateurs` évalue et route les retours joueurs.
- **Gouvernance des permissions fichiers (`### File permissions`)** : chaque `intent.md` applique le refus par défaut (*deny-by-default* en lecture, recherche et écriture). Le verrou `READ-ONLY` sur `nests/*/intent.md` prime toujours ; `nests/*/inbox.md` est limité à l'ajout de message ; aucun fichier `.py` n'est co-édité (hors CSS/typographie de `tools/build_pdf.py`) ; une clause *Exécution boîte noire* autorise le processus Python d'une commande CLI permise à lire ses entrées internes sans autoriser l'agent LLM à ouvrir les fichiers hors de sa liste. [Rapport d'audit détaillé](content/audit_permissions_nids_2026-12-17.md)

## 2. Architecture assainie du dépôt

- **Racine (2 fichiers)** : `README.md` (vitrine GitHub et carte du dépôt) et `.gitignore` (ignore `logs/*.log`, `mods/overhaul/`, `installer/backup/`, `.venv/`, `tools/KSE_353/`). `.trieste-nests/` (mise en page visuelle du canevas Trieste : positions, liens, couleurs, emojis — sans aucune conversation) est suivi dans Git.
- **`csv/fr/` & `csv/en/`** : 12 CSV français (couche utilisateur) et 12 CSV anglais (`Kotor 2 - Rebalancing - *.csv`).
- **`assets/`** : assets personnels du mod (sources graphiques custom, dont `assets/icones_dons/` : 18 icônes de dons custom — `echani01..03`, `gamorrean01..03`, `gand01..03`, `ithorian01..03`, `twilek01..03`, `zabrak01..03`), distincts des ressources vanilla de `_reference/assets_kotor/`.
- **`tools/`** : `paths.py` (source unique des chemins du dépôt) + 22 scripts actifs (dont `weapon_taxonomy.py`, `verify_coherence.py` et les 3 scripts d'audit d'`Equilibrage`) + futur paquet `tools/utilitaire/` (acté le 28/11/2026, partageant le `.venv` commun pour embarquer les 5 patchs `pykotor` sans duplication) + `KSE_353/` (ignoré).
- **`docs/`** : guides joueur FR (`docs/*.md`), EN (`docs/en/*.md`), PDF générés, `HOW_TO_TRANSLATE.md` et `docs/assets/D20 Overhaul Thumbnail.jpg`.
- **`mods/`** : uniquement `mods/overhaul/` (sortie de build ignorée + 4 mappings `.json` suivis par Git). Les anciens bacs à sable Jalon 0 ont été supprimés.
- **`installer/` & `dist/`** : installateur TSLPatcher EN/FR et archive `v1.0`.
- **`_reference/`** : ressources vanilla (`2da/`, `scripts/`, `tlk/dialog.tlk.bak` + `feat.2da.bak`, `assets_kotor/icones_dons/` avec les 233 icônes PNG de dons, `autres_mods/` avec `nwnnsscomp.exe` et `TSLPatcher.exe`), analyses extraites (`analyses_kotor/`, dont `tableau_ennemis.md` généré par `tools/extract_enemies.py`) et synthèses JdR unifiées (`jdr/`).
- **`nests/`** *(suivi dans Git)* : les 6 nids contenant leurs documents de référence modulaires sans doublon :
  - `Equilibrage/documentation/` : 4 fiches courtes (`classes_dons_et_pouvoirs.md`, `equipement_etabli_et_armures.md`, `ennemis_et_boss.md`, `contrat_mathematique.md`) + rapport `content/dpr_review_2026-11-26.md`.
  - `Mod-Moteur/documentation/` : `pieges_pykotor_et_odyssey.md` et `architecture_odyssey_et_limites.md`.
  - `Utilitaire/documentation/` : `specs_utilitaire_respec.md`.

## 3. Invariants techniques

- **Chemins centralisés** : `tools/paths.py` définit `BASE_TLK`, `CSV_FR_DIR`, `CSV_EN_DIR`, `REF_2DA`, `REF_ANALYSES_KOTOR`, `REF_JDR`, `TABLEAU_ENNEMIS_MD`, `OUT_MOD`, `OVR_DIR`, `INSTALLER_DIR`, `DIST_DIR`.
- **Environnement `.venv` critique** : `pykotor 2.3.12` contient 5 patchs locaux dans `.venv/Lib/site-packages/pykotor/` — ne jamais le recréer sans réappliquer ces correctifs (cf. `nests/Mod-Moteur/documentation/pieges_pykotor_et_odyssey.md`). En cas de reconstruction, inclure aussi `nests/Patch-Binaire/content/requirements-dev.txt` (`capstone`, `unicorn`, `pillow`).
