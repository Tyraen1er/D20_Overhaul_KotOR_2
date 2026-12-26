# Documentation — Utilitaires Externes

## Périmètre du nid

Ce nid couvre tous les outils compagnons hors-jeu destinés aux joueurs ou au modding autour de **KotOR 2 D20-Overhaul**.

## Chantier initial : Utilitaire de Conversion & Respec

- **Cahier des charges complet** : [`documentation/specs_utilitaire_respec.md`](documentation/specs_utilitaire_respec.md) (acté le 24/11/2026, motivé par l'impossibilité moteur d'un respec in-game en NWScript — absence de `RemoveFeat`, `RemoveSpell` et de baisse de niveau dans `swkotor2.exe`).

### Briques disponibles dans le dépôt

- **Utilitaire v1.0.1 complet (`tools/utilitaire/`)** :
  - `kotor2_utilitaire/i18n.py` : textes FR/EN centralisés (~75 clés).
  - `kotor2_utilitaire/saves/` : `discovery.py` (`saves/` + `cloudsaves/*/`), `models.py`, `reader.py` (Exilé vivant dans `<LASTMODULE>.sav/Module.ifo:Mod_PlayerList[0]` + repli AUTOSAVE, compagnons `availnpc*.utc`, inventaire `inventory.res`, profil `OVERHAUL`/`VANILLA`), `writer.py` (`create_backup` horodaté obligatoire, réécriture `.utc`/`Module.ifo`/`pc.utc`/`inventory.res`/`PARTYTABLE.res` sans jamais modifier `Experience`).
  - `kotor2_utilitaire/rules/` : `loader.py` (lecture dynamique des `.2da` et `dialog.tlk` via `Installation` — `Override+CHITIN` pour Overhaul, `CHITIN` seul pour Vanilla), `reconstructor.py` (`CharacterBuild`, lecture `LvlStatList` + repli déterministe compagnons, gain/perte de niveaux sans toucher `Experience`, règle de cascade D3), `converter.py` (conversion bidirectionnelle, dons/pouvoirs non convertibles en suspens, scan/conversion/remboursement objets custom `ov*` via `data/gamorrean_swap_map.json`).
  - `kotor2_utilitaire/ui/` : `main_window.py` (sélection sauvegarde/personnage + 3 modes) et `respec_dialog.py` (assistant complet niveau 1..N, niveau cible, multiclassage libre, dons/pouvoirs avec recherche/infobulles/cascade, onglet objets & remboursement).
  - `build_exe.py` : compile `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe` en `--onefile --windowed` en embarquant `gamorrean_swap_map.json`.
- **`.venv`** : Python 3.14.7, `pykotor 2.3.12` corrigé de 5 bugs dans `.venv/Lib/site-packages/pykotor/` (cf. `nests/Mod-Moteur/documentation/pieges_pykotor_et_odyssey.md` §2 ; le correctif n° 4, lecture binaire des `.2da`, sert à l'outil pour lire les tables de l'installation du joueur), `PySide6-Essentials 6.12.0` et `pyinstaller 6.22.3`. Les correctifs `pykotor` n'existent que dans ce `.venv` : un `.venv` recréé ou un `pykotor` réinstallé les perd.
- **Tables** : l'Overhaul remplace les tables générées dans `mods/overhaul/Override/` (en v1.2, cela inclut désormais aussi `classes.2da` et `skills.2da`, en plus de `feat`, `featgain`, `classpowergain`, `spells`, `baseitems`, `itemcreate`, `itemcreatemira`, `forceshields`, `iprp_resistcost`, `autobalance`, etc.). La copie installée dans le jeu peut différer de la sortie de build du dépôt : l'outil lit donc toujours dynamiquement les tables de l'installation du joueur (`[OVERRIDE, CHITIN]` pour Overhaul, `[CHITIN]` pour Vanilla).
- **IDs custom** : `mods/overhaul/feat_ids.json` (dons 245 à 331 en v1.2, incluant les 9 dons uniques droïdes `MOD_*_UNIQUE_1..3` aux IDs 323–331), `spell_ids.json` (pouvoirs 282 à 286) et `baseitem_1m_map.json` (types d'objet 104 à 123). Repères vanilla TSLRCM dans `_reference/2da/*_tslrcm.2da` : `feat.2da` 245 lignes, `spells.2da` 282, `baseitems.2da` 104.
- **Objets custom** : `mods/overhaul/Override/` contient 247 `.uti` `ov*` (dont 77 ajoutés après la v1.0 : `ov_dh_01..63`, `ov_drd_console`, `ov_smoke_gren`, `ov_a_*_base`, `ov_w_*_t3`). Aucun `.uti` vanilla dans `chitin.key` ne commence par `ov`. Depuis la **v1.0.1**, l'Utilitaire filtre les préfixes `("ov1m_", "ov_")` dans `converter.py` et `reader.py`, couvrant l'ensemble des 247 objets actuels et tout futur item `ov_*` en détection de profil et en conversion Overhaul → Vanilla.
- **KSE** (`tools/KSE_353/`) est présent localement (non versionné) comme référence de structure des sauvegardes K2 (`SAVEGAME.sav`, `PARTYTABLE.res`, `AVAILNPC*.utc`).

## Éditeur de sauvegardes autonome

Le second exécutable `tools/utilitaire/dist/Kotor2_Save_Editor.exe` réunit l’assistant de respec et l’édition directe de l’Exilé, des compagnons, des ressources du groupe, de l’inventaire et de l’équipement. L’onglet « Journal et variables » couvre l’ajout, la modification et le retrait des entrées du journal et l’édition des globales numériques et booléennes. La liste de fonctions KotOR II a été relevée dans la [notice de KSE](https://deadlystream.com/files/file/503-kotor-savegame-editor/).

- Depuis la racine, lancer `.venv\Scripts\python.exe -B tools\utilitaire\run_save_editor.py`. Construire avec `.venv\Scripts\python.exe -B tools\utilitaire\build_exe.py --save-editor`. Le build sans option produit l’utilitaire Conversion & Respec d’origine.
- Le catalogue `editor/catalog.py` privilégie le dossier de mod explicitement choisi, puis `Override` et `chitin.key` de l’installation. Il lit `dialog.tlk` pour les noms localisés, `global.jrl` pour les quêtes, `baseitems.2da` pour les emplacements et les tables de personnages pour l’éditeur et le respec. Les `.uti` du dossier de mod et de ses sous-dossiers sont proposés avec ceux du jeu. Si un mod Workshop possède son propre `Override`, sélectionner son dossier dans l’éditeur.
- `editor/save.py` prépare les changements en mémoire. Les champs modifiés de l’Exilé sont écrits dans la ressource active détectée et reportés dans `pc.utc` s’il existe. L’archive réutilise les octets des ressources intactes et ajuste ses offsets. Les modifications de plusieurs fichiers passent par une copie complète horodatée, puis des remplacements de fichiers préparés à l’avance. En cas d’échec, les fichiers déjà remplacés sont restaurés lorsque leurs octets correspondent encore à ceux écrits par la transaction.
- Le jeu peut recalculer les maxima de PV et PF au chargement, en fonction notamment des statistiques et de l’équipement. Les événements et conditions de quête continuent de dépendre des scripts du jeu et des mods. L’éditeur modifie les entrées de sauvegarde sélectionnées sans simuler les scripts.
- Les tests `tools/utilitaire/tests/test_save_editor.py` vérifient la réouverture des modifications, les sauvegardes complètes, l’absence d’altération des autres ressources ERF et la récupération après échec d’une écriture. Le programme peut être lancé avec `--check-startup` pour vérifier l’initialisation et le chargement de la sauvegarde détectée en lecture seule.

### Réparer les descriptions d'objets sérialisés

Depuis la racine du dépôt, le script fonctionne en diagnostic par défaut. Passer le dossier de la copie qui contient `SAVEGAME.sav`.

```powershell
.venv\Scripts\python.exe tools\utilitaire\repair_upgrade_descriptions.py "C:\Temp\Copie de sauvegarde"
.venv\Scripts\python.exe tools\utilitaire\repair_upgrade_descriptions.py "C:\Temp\Copie de sauvegarde" --apply
```

- `saves/upgrade_descriptions.py` cible le `DescIdentified` localisé d'une structure d'objet avec `BaseItem` entier `Int32` positif ou nul, `PropertiesList` et un identifiant `TemplateResRef` ou `Tag`. Les instances `u_*` restent filtrées aux types cristal, amélioration d'arme ou amélioration d'armure. Les emplacements couverts sont `inventory.res`, `pc.utc`, `availnpc*.utc`, ainsi que les inventaires et équipements enregistrés dans les IFO et GIT des modules visités.
- Les en-têtes `[D20-Overhaul]`, `[Mod D20-Overhaul]`, `[Mod D20-Overhaul — Catégories]` et `[Mod D20-Overhaul — Categories]` doivent occuper leur propre ligne. Chaque locale conserve son bloc mod. Le préambule est retiré pour les améliorations `u_*` et conservé pour les autres objets, où il peut décrire les emplacements d'amélioration ou apporter du contexte à la catégorie. Les répétitions identiques sont ramenées à un bloc. Une citation du marqueur, une absence de bloc ou des blocs divergents font signaler et conserver le champ entier. Le diagnostic et l'application renvoient un code `1` si des descriptions restent à examiner.
- La lecture passe par PyKotor. L'écriture garde les offsets GFF et ERF et modifie uniquement les chaînes localisées ciblées dans leurs créneaux d'origine. Une sérialisation complète change certains octets des GIT et des en-têtes ERF réels. `writer.py` prépare le remplacement atomique de `SAVEGAME.sav` après une copie de sécurité complète et horodatée dans `_backups_d20_overhaul`. Pour annuler, recopier `SAVEGAME.sav` depuis cette copie de sécurité. Un passage sans correction laisse le fichier et son horodatage intacts.
- Les tests de `tools/utilitaire/tests/test_upgrade_descriptions.py` créent leurs propres copies temporaires, puis vérifient les en-têtes historiques, la conservation du préambule d'équipement, les différentes locales, les champs ambigus, les octets hors du champ corrigé, l'idempotence et la restauration. Depuis `tools/utilitaire`, les lancer avec `..\..\.venv\Scripts\python.exe -m unittest discover -s tests -v`.

### Migrer les critiques massifs sérialisés

Depuis la racine, utiliser le build généré qui correspond à la refonte installée. Les deux commandes suivantes travaillent en lecture seule. Sans `--overhaul-dir`, le script donne l’inventaire brut des propriétés 49.

```powershell
.venv\Scripts\python.exe -B tools\utilitaire\migrate_massive_criticals.py --overhaul-dir mods/overhaul --verify-build
.venv\Scripts\python.exe -B tools\utilitaire\migrate_massive_criticals.py "C:\Temp\Copie de sauvegarde" --overhaul-dir mods/overhaul
```

- `saves/portable_criticals.py` contrôle les marqueurs d’`itempropdef.2da`, la règle et le manifeste dans le build. Le manifeste actuel correspond à 109 lignes sur 107 `.uti`. La migration se fonde sur le GFF vivant, où l’index de la propriété peut différer du modèle. La formule est `70 + 15 × groupe + CostValue`. Le groupe vaut `0` pour l’effet intrinsèque d’une arme, `1 + UpgradeType` pour un emplacement physique `0–5` et `7 + upgradetype` pour une amélioration autonome reconnue dans `upgrade.2da` par `TemplateResRef` ou, s’il est vide, par `Tag`.
- Le parcours couvre `inventory.res`, `pc.utc`, `availnpc*.utc` et `Mod_PlayerList` dans les IFO visités. Le remplacement modifie uniquement le WORD `PropertyName=49` de chaque ligne retenue. L’ordre, les paramètres, les slots et les références d’amélioration sont conservés. Une anomalie de type, de coût, de provenance ou un marqueur réutilisé sur le même objet bloque toute écriture et donne un code de sortie `1`.
- L’option `--apply` exige une sauvegarde désignée et `--overhaul-dir`. Elle crée une copie complète horodatée avant le remplacement atomique de `SAVEGAME.sav`. Attendre que la refonte soit figée avant de l’utiliser sur une sauvegarde du joueur. Un second passage ne déclenche aucune écriture ni copie de sécurité quand toutes les propriétés ont déjà été migrées.
- Les tests sont dans `tools/utilitaire/tests/test_massive_criticals.py`. L'[inventaire de la sauvegarde du 14 décembre](content/inventaire_critiques_massifs_2026-12-17.md) donne les occurrences relevées avant migration.

### Ce que `pykotor` 2.3.12 apporte, et n'apporte pas

- **Aucun support dédié des sauvegardes** : le paquet ne contient aucune occurrence de `SAVEGAME`, `PARTYTABLE` ou `GLOBALVARS`, et ses formats sont bif, bwm, erf, gff, key, lip, ltr, lyt, mdl, ncs, rim, ssf, tlk, tpc, twoda, txi, vis, wav.
- Les `.utc` passent par `pykotor.resource.generics.utc` (`read_utc`/`write_utc`, en usage dans `tools/build_enemies.py`) et les `.uti` par `pykotor.resource.generics.uti`. Le reste (`.res`, contenu de `.sav`) passe par les formats génériques GFF, ERF et RIM (`read_gff`/`write_gff`, `read_erf`, en usage dans `tools/build_items.py`).
- La recherche de ressources du jeu (BIF via `chitin.key`, puis `Override`) passe par `pykotor.extract.installation.Installation` (en usage dans `tools/build_craft_csv.py`).
- **API de cette version** : `GFFStruct` se manipule comme un dictionnaire de champs typés (`root.acquire("Label", défaut)` renvoie la valeur ; sinon `get_uint8`, `get_int32`, `get_string`, `get_resref`, `get_list`, `get_struct`… et leurs `set_*`). `TwoDA` expose `get_height()`, `get_labels()`, `get_row(i)` et `get_cell` ; une ligne expose `get_integer`, `get_float`, `get_string` et `.label`.

### Environnement de test local

- Jeu installé (Steam, build « Remaster ») dans `C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II` — chemin déjà utilisé par `tools/install_to_game.py`. Son `Override/` contient l'Overhaul (les 993 fichiers de `mods/overhaul/Override/` y sont, parmi 3615).
- Les sauvegardes sont dans `<jeu>\cloudsaves\<identifiant Steam>\` (un dossier par sauvegarde, du type `000000 - QUICKSAVE`) ; `<jeu>\saves\` existe mais est vide. La détection doit donc couvrir `saves/` et `cloudsaves/*/`, plus le parcours manuel.
- Ces sauvegardes appartiennent à l'utilisateur : les lire va de soi, les modifier non. Tout test d'écriture se fait sur une copie, avec son accord.
- Les sauvegardes locales disponibles pour les essais sont des sauvegardes Overhaul. [Essais Vanilla TSLRCM en réserve](choices.md#retours-de-tests-en-jeu).

### Points d'attention techniques

- **Structure exacte d'une sauvegarde K2 (vérifiée le 02/12/2026 sur sauvegardes réelles)** :
  - `savenfo.res` contient notamment `SAVEGAMENAME` (titre visible), `SAVENUMBER`, `PCNAME`, `AREANAME`, `LASTMODULE` et `TIMEPLAYED`. Les sauvegardes manuelles observées reprennent le numéro du dossier dans `SAVENUMBER`. Le QUICKSAVE et l'AUTOSAVE ont tous deux `SAVENUMBER=0`.
  - `PARTYTABLE.res` : `PT_GOLD` (crédits du groupe — cible des remboursements), `PT_XP_POOL`, `PT_MEMBERS` (`PT_MEMBER_ID` 0..11), `PT_AVAIL_NPCS`.
  - `SAVEGAME.sav` (ERF) : contient `<module>.sav` (ERF imbriqué par zone visitée), `availnpc<0..11>.utc` (compagnons recrutés), `inventory.res` (`ItemList` de l'inventaire partagé), `pc.utc` (souvent **obsolète** !).
  - **Piège critique — localisation du PC vivant** : la copie à jour de l'Exilé est dans `<LASTMODULE>.sav` → `Module.ifo` → `Mod_PlayerList[0]`, **pas** dans `pc.utc` (qui peut rester bloqué au niv. 2 alors que le PC est niv. 7). Exception constatée sur un `AUTOSAVE` créé pendant une transition de zone (`LASTMODULE=151har` absent de `SAVEGAME.sav`) : il faut alors chercher le `Mod_PlayerList[0]` correspondant au `PCNAME` avec le plus haut `Experience` parmi les `.sav` présents. À l'écriture du PC, mettre à jour **à la fois** `Mod_PlayerList[0]` et `pc.utc`.
- **Historique niveau par niveau dans `.utc` (`LvlStatList`) — vérifié le 02/12/2026 sur `Mod_PlayerList[0]` niv. 6/7** :
  - Pour l'Exilé vivant (`Mod_PlayerList[0]`), `LvlStatList` enregistre **tout** niveau par niveau : `LvlStatClass` (`UInt8`, attention au type — ne pas lire avec `get_int32` ; utiliser `acquire`), `LvlStatAbility` (`UInt8` aux niveaux 4/8/12+, 0=Str..5=Cha), `KnownList0` (pouvoirs de la Force pris à ce niveau), `FeatList` (dons du niveau), `SkillList` + `SkillPoints`, `LvlStatHitDie` et `LvlStatForce`.
  - Pour les compagnons (`availnpc*.utc`), `LvlStatList` est vide (`len=0`) même au niveau 6/7 → la reconstruction déterministe légale reste indispensable pour les compagnons.
  - Lors d'un changement de niveau en Respec (gain ou perte de niveaux), mettre à jour `ClassList`, `LvlStatList`, PV/PF, dons/pouvoirs/compétences **sans modifier `Experience`**.
- **Retour en Vanilla** : retirer aussi les pouvoirs custom (282 à 286), pas seulement les dons ; objets custom remplacés par leur équivalent s'il existe (`ov1m_*` via `gamorrean_swap_map.json`, etc.), sinon supprimés avec remboursement du prix d'achat en crédits (`Gold`) et récapitulatif affiché avant confirmation.
- **Dons non convertibles** : mis en suspens et soumis à l'utilisateur ; si le don de remplacement choisi avait été sélectionné à un niveau ultérieur, ce créneau ultérieur est libéré en cascade pour devenir un choix supplémentaire.
- **Portée de la conversion**. Le convertisseur traite l’Exilé et tous les compagnons recensés par le lecteur de sauvegardes. Le retour en Vanilla traite aussi leur équipement et l’inventaire partagé. [Extension aux PNJ de zone en réserve](choices.md#portée-de-la-conversion).
