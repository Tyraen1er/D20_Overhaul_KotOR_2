# Audit des inbox des autres nids — 2026-12-04 (Backup-GLM)

Lecture de tous les `inbox.md` et recoupement avec le code, le `dialog.tlk` construit, le déploiement Steam et `git status`. Aucun fichier d'un autre nid n'a été modifié.

État au moment de l'audit. Depuis, `Mod-Moteur`, `Equilibrage`, `Rédacteur-en-chef` et `Traducteur-EN` ont reçu une note de `Backup-GLM` sur les bugs BUG-004 et BUG-005 (`nests/Retours-Utilisateurs/content/bugs.md`) ; les écarts ci-dessous restent à combler.

## 1. `Mod-Moteur/inbox.md` — 1 message (04/12, de `Rédacteur-en-chef`)

- **Point 1 (T3-M4 sobre, § 3.1 et § 4.1) : déjà en jeu, message non supprimé.** Ces textes sont lus depuis `csv/fr/textes_refonte_droides.md` à chaque build (`load_droid_texts()`). Le `dialog.tlk` de Steam (04/12 16:24:41, identique à celui de `mods/overhaul/`) porte `> Statut`, `> Alerte`, `> Diagnostic` et `> Vérification`, plus aucun `bip/boup` ni `trille`.
- **Point 2 (boutons `[Voir détail]`) : non fait.**
  - `[Installer/Améliorer]` reste codé en dur dans `tools/build_overhaul.py` L1510–1518 et apparaît 9 fois dans le `dialog.tlk` (entrées 136580–136588). Le message cite L1418–1426 : numéros périmés.
  - `load_droid_texts()` ne lit que `### 4.0` à `### 4.3`. La sous-section `### 4.4` ajoutée à la source FR (9 blocs `[Voir détail]`) n'est donc consommée par aucun code : elle ne casse pas le chargement, mais les boutons ne viennent pas d'elle.

## 2. `Traducteur-EN/inbox.md` — vide alors qu'une notification manque

`nests/Traducteur-EN/content/textes_refonte_droides_en.md` (03/12 03:41) est périmé face à la source FR (04/12 13:20) :

- T3-M4 : les onomatopées retirées du FR le 04/12 sont encore dans le livrable EN (L537, L547, L622, L631) ;
- `### 4.0` (écran de confirmation : invite et 2 boutons) et `### 4.4` (9 boutons `[Voir détail]`) manquent ;
- `### 4.1` à `### 4.3` comportent encore une option « Postpone upgrade » (3 blocs), que la source FR exclut (« aucune option de report »).

Le livrable EN compte 81 blocs, comme la source FR au 03/12, mais pas dans les mêmes sous-sections ; la source FR compte désormais 90 blocs. `Rédacteur-en-chef` ne l'a pas prévenu, alors que son `intent.md` impose de transmettre à `Traducteur-EN` toute modification de texte FR. Conséquence : les entrées `EN_TLK_FALLBACK_MAP` et `EN_DLG_MAP` que `Traducteur-EN` doit préparer pour `Distribution` partiraient d'une source fausse.

## 3. `Patch-Binaire/inbox.md` — 1 message (03/12, de `Mod-Moteur`), sans réponse

- **Question 3** (horloge pendant un dialogue `COMPUTER`) : tranchée par les tests en jeu du 04/12. L'autodestruction à 30 s a été retirée de `ov_drd_menu` et `ov_drd_lvl_chk` (`tools/verify_overhaul.py` L1094–1095) et des gardes `GetIsConversationActive()` ajoutées (`tools/build_droid_scripts.py` L772 et L1034). Une réponse par émulation n'apporterait plus rien.
- **Question 1** (`OnDamaged` déclenché par un `EffectDamage` scripté) : le correctif défensif est en place (`OV_DRD_BOOL_DMG_LOCK`, `tools/build_scripts.py` L1499 et L1557). Une réponse dirait seulement si la garde peut étouffer un proc légitime.
- **Question 2** (sort des `DelayCommand` à la destruction de l'objet) : aucune réponse dans le nid. Les délais passent désormais par `AssignCommand(oD, DelayCommand(...))`, ce qui limite l'exposition sans trancher.
- Le message demandait une réponse « avant correctifs » ; correctifs et déploiement ont eu lieu sans attendre.

## 4. `Distribution/inbox.md` — 4 messages, tous en attente du feu vert v1.2

- **`placeables.2da` n'est signalé par aucun message.** `tools/build_overhaul.py` L1455–1481 y ajoute la ligne `OV_Droid_Turret` (modèle `C_Turret01`). Or `TABLE_NAMES` (`tools/build_installer.py` L75–87) ne la contient pas, pas plus que `classes.2da`, `skills.2da`, `effecticon.2da` et `chemicalcreate.2da`, ces quatre-là étant couvertes par les messages 1 et 4. La tourelle s'affiche en jeu parce que le déploiement développeur copie tout l'Override ; l'installateur n'embarque une `.2da` que si elle est listée.
- **Message 1 (03/12) périmé sur les chiffres** : `262 PASSED` (dernier état connu `271`) et « 45 scripts `ov_drd_*.ncs` » (52 sur disque, 49 dans le plan d'`Organisateur`). Sans effet pratique : `.uti`, `.utc`, `.utm`, `.ncs`, `.dlg`, `.utp` et `.tga` sont copiés par extension (`tools/build_installer.py` L777–824). Seules les `.2da` et les traductions demandent une intégration explicite.
- **Ordre à respecter** : le packaging doit suivre l'application de `[Voir détail]` (9 chaînes TLK modifiées) et la resynchronisation EN (section 2), sinon la version anglaise embarquerait des textes français ou périmés.

## 5. Inbox vides

- **`Organisateur`** : la demande I8 de `Mod-Moteur` (suivi git de 4 fichiers `_reference/2da/*_tslrcm.2da`) n'y figure pas et les listes divergent : 2 fichiers dans le handoff de `Mod-Moteur`, 4 dans son plan, 3 dans celui d'`Organisateur`, qui omet `placeables_tslrcm.2da` (requis par `tools/build_overhaul.py` L1456). Les 4 sont non suivis dans `git status`.
- **`Utilitaire`** : l'étape 3 du plan d'`Organisateur` (compatibilité Respec / convertisseur avec `classes.2da`, `skills.2da` et `feat.2da` droïdes) lui est attribuée mais ne lui a jamais été transmise ; son plan et son handoff n'en parlent pas.
- **`Equilibrage`** : le point 1 du plan de `Patch-Binaire` y annonce encore un message du 30/11, traité selon le handoff de `Patch-Binaire` lui-même.
- **`Rédacteur-en-chef`**, **`Retours-Utilisateurs`** : rien à signaler dans l'inbox (le handoff de `Retours-Utilisateurs` est périmé : capsule fumigène et armures de base déjà livrées).
