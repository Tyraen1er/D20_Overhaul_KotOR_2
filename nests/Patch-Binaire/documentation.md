# Documentation — Édition Binaire de `swkotor2.exe`

## Environnement local

- **Profil de l’injecteur** Steam Aspyr Remaster `1.0.2`, build Steam `817494`, PE32 x86 `ImageBase=0x00400000`, `ASLR=False`, `6 588 416` octets. L’empreinte d’origine des audits est `7751F7D8B06C63A21EACBEF6E5DED6CB4F497FA960CCA6A6CF645552701DC04F`. Les mêmes signatures et ancres ont été vérifiées sur l’empreinte source locale `6A522E71631DCEE93467BD2010F3B23D9145326E1E2E89305F13AB104DBBFFEF`. Les deux empreintes sont enregistrées dans `content/k2_injector.py`.
- **Copie Steam Autoplay sur Fixe-RTX3080, 2 janvier 2027**. `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (`6 621 184` o) contient `combat_log_all` et `telemetry_dev_v5_bubbles` avec l’identité du leader (31 167 / 32 768 o dans `.ovpatch`). SHA-256 installé `912FBB6DC0C3661044A9E77A91CA31BA5BFE7E324EBB00437384F37D482DE194`. La v5 Bulles précédente est sauvegardée dans `swkotor2.exe.bak.20270102_103453_068`, SHA-256 vérifié `150B70F3D1B5660F5AECC664A70CD65826DC256552B1A6F7EE5D68F02D1A2F05`. L’original `swkotor2.exe.orig` (`6A522E71…`) a été vérifié avant et après. Jeu et campagne arrêtés pendant la pose. Les quatre suites passent hors jeu.
- **Police du mini-journal** `Override/ov_hudfontb.tpc` (`76 677` o), SHA-256 `842086C3972259A7BBF332EA1044C288056D2757AC143CB312CE1CD25F2516D2`. Extraite de `dialogfont10x10b` dans `TexturePacks/swpc_tex_gui.erf` local avec `pykotor` : seules `fontheight` et `baselineheight` dans le TXI intégré passent de `0.160000` à `0.115000`. Le HUD a été testé en émulation avec les largeurs de cette police et des lignes de combat FR de test.
- **Espace PE** : `.text` (`VA=0x00401000`, `VSize=0x5846a8`, `RSize=0x584800`) n'a que `0x158` (344 octets) de padding libre. En revanche, la table des en-têtes PE dispose de **352 octets libres** (40 requis), ce qui permet d'ajouter proprement une section exécutable/RW `.ovpatch` (`VA=0x00ab9000`).
- **Environnement** : `.venv\Scripts\python.exe` (Python 3.14 + `pykotor`). Aucun compilateur C/C++ installé localement → injection pure Python PE32 sans dépendance externe (`k2_injector.py` et `combat_log_patches.py` restent 100 % stdlib). Les dépendances des outils de test/vérification du nid sont déclarées dans `content/requirements-dev.txt` (`capstone`, `unicorn`, `pillow`).

[Versions publiées de KotOR II](documentation/versions_executables.md) recense les éditions, builds et manifestes à consulter avant de porter un patch sur un autre exécutable.

## Outil d'injection binaire (`content/k2_injector.py` + `content/combat_log_patches.py`)

Socle réversible et sûr pour `swkotor2.exe` :
- `inspect` : vérifie SHA-256, sections PE32, espace d'en-tête, imports IAT utiles au logging et ancres connues.
- `scan --pattern "..."` : recherche de signatures d'octets avec wildcards `??` dans `.text`.
- `apply --patch <id|combat_log_all> [--dry-run]` : vérifie le SHA-256 + chaque signature d'octets avant écriture, crée la section `.ovpatch` (`PatchArena`), backup `.orig` + horodaté.
- `restore` : restaure `swkotor2.exe.orig` avec vérification SHA-256.
- `selftest` : valide la chaîne sur copie temporaire (ajout `.ovpatch`, cinq modules, vérification Capstone des stubs x86, IAT, rejet sur signature invalide, backup/restore). Lancer avec `--exe <jeu>\swkotor2.exe.orig`.

Pour une installation locale validée par l’utilisateur, construire et contrôler `combat_log_all` sur une copie de l’exécutable d’origine reconnu avec le jeu fermé. Sauvegarder l’EXE en place et, lors d’un changement du reset, le journal existant. Remplacer l’EXE local avec le candidat vérifié et enregistrer le nouveau SHA-256 dans la section Environnement local.

### Recherche de signatures pour un portage

`scan` recherche dans `.text` sur toute empreinte PE32 lisible. `apply` utilise les adresses du profil enregistré et vérifie les octets au site de patch. Pour un autre build, masquer les déplacements relatifs susceptibles de varier, puis départager les résultats par la fonction englobante et les cibles d’appel. Avant d’ajouter l’empreinte au registre, vérifier aussi les routines appelées par les stubs, les imports et les offsets de structures dont ils dépendent. Tester le candidat sur copie.

Sur la copie Steam `.orig` `6A522E71…`, `6a 40` donne 70 résultats et le motif contextualisé de l’initialisation `6a 40 6a 10 8b 45 cc` n’en donne qu’un (`0x007BD0FB`). Une signature masquée autour de l’appel de restauration du journal donne deux résultats. Décoder leurs cibles distingue l’appel à `AddCombatMessage` (`0x005FCE4B → 0x007BE1B0`). L’appel de restauration est aussi retrouvé dans l’exécutable patché.

### Modules journal de combat implémentés (`content/combat_log_patches.py`, FR, Steam Aspyr `1.0.2`)

1. **`combat_log_history`** (`64 -> 512` entrées) : patch `CSWGuiManager` ctor (`0x7bd0ce/eb/fb`, `0x404 -> 0x2004`), `AddCombatMessage` (`0x7be1d1/e8`, `0x40 -> 0x200`), `CSWGuiInGameMessages` ctor (`0x7585d8/fe/60e/673`, `0x7004 -> 0x38004`, boucle init `0x40 -> 0x200`).
2. **`combat_log_export`** (`combat_log.txt`) — Le point d’entrée PE mène à un stub avant l’entrée CRT d’origine `0x91D5A2`. Le stub résout le chemin depuis l’EXE, ouvre le fichier avec `OPEN_ALWAYS`, copie un journal existant dans `combat_log.previous-<FILETIME>-<PID>.bak`, puis le vide via `SetEndOfFile` sur le même handle. Il garde ce handle pour les ajouts `[HH:MM:SS] <msg>\r\n` et le flush via le dispatcher `0x7be25f`. Dans `LoadCombatMsgList`, le `CALL` à `0x5FCE4B` restaure `PT_COM_MSG_LIST` via `AddCombatMessage`. Le dispatcher reconnaît l’adresse de retour `0x5FCE50` dans `[ebp+4]` et saute uniquement le callback d’export. L’enrichissement, le HUD et l’insertion dans l’historique suivent le chemin ordinaire. En cas d’échec d’ouverture, de sauvegarde ou de troncature, le handle d’export reste nul pour le lancement et les autres callbacks du journal continuent. `CopyFileA` refuse de remplacer une sauvegarde existante.
3. **`combat_log_colors`** (11 catégories RGB FR dans `LB_COMBAT`) : hook `0x759c89` dans `CSWGuiInGameMessages::SetCombatMessages` (**après** `item->SetHighlight(0)` à `0x759c87 -> 0x419be0`, qui sinon réinitialise la couleur par défaut — bug vanilla qui rendait `LB_COMBAT` monochrome) → Or (Critique), Vert émeraude (Kill), Vert clair (Touche), Rouge (Raté/`" rate "`/`"Miss :"`), Cyan (Parade), Violet (RD/Rés/Immunité), Orange (Sournoise), Saumon (Dégâts infligés), Jaune (Sauvegarde Réflexes/Vigueur/Volonté), Bleu Force (Force), Gris-bleu (Décomposition).
4. **`combat_log_enrich`** (préfixes FR) : hook slot 0 du dispatcher `0x7be25f` → préfixe `[CRIT] `, `[RATÉ] `, `[PARADE] `, `[RD/RÉS] `, `[SOURN.] `, `[FORCE] `, `[KILL] `, `[SAUV.] ` via l'allocateur `CExoString` natif (`0x733570` / `0x7337c0` / `0x733780`), anti-double-préfixe sur `'['`.
5. **`combat_log_hud`** (mini-journal sous la minimap, 5 événements, fade-out 8 s) — deux `CGuiLabel` natifs :
   - `+0x71e4` = cadre (bordure rouge + fond translucide) **et** couche avant : texte **cyan KotOR** `(0.25, 0.90, 1.00)` ; alpha 0.96.
   - `+0x709c` = couche arrière, dessinée **sous** le fond du cadre : texte **blanc pur**, ressort assombri (≈70 %). Jamais réécrite par le moteur (seulement masquée/affichée par lui).
   - Alternance **par événement** (`seq & 1`) : chaque événement garde sa couleur en défilant ; plus de préfixes `>` / `-`.
   - Alignement **haut-gauche** (`0x09`) sur les deux couches → la ligne *k* est au même *y* sur les deux, quelle que soit la hauteur. Principe : une seule mise en page moteur sur le texte complet (`SetText(FULL)` sur `+0x71e4`, relue dans le sprite de texte **`[label+0xEC]`** : `lens[]` `+0x48`, compte `+0x4c`), puis chaque ligne est redistribuée à sa couche (`fn_hud_relayout`). Sprite absent ou dimensionné sur un autre Rect (bandeau vanilla, 0×0 avant le premier rendu) : 1 ligne par événement + `hud_dirty`, le hook par frame relance le relayout à l'image suivante.
   - Rect commun : `left = map.left + 10`, `top = map.bottom − 44`, `width = max(360, 26 %) − 20`, **hauteur = N × pas + marges** (`24·N + 16` px à 1600 p, en fractions de `screen_h`) : le cadre épouse le texte, plus de vide ni de débordement.
   - Hook par frame sur `CSWGuiInGame::Update` `0x74c320` : relayout si `hud_dirty` ; visible 0–8 s, fondu 8–9,5 s, masqué ensuite **et tant que `hud_tick == 0`** (le moteur peut réafficher ces contrôles) ; repose le Rect de référence si une couche a été déplacée.
   - Tout le modèle moteur derrière ces choix (ancrage du texte, ordre de dessin, rôles des contrôles, format de police) : [`documentation/odyssey_text_layout.md`](documentation/odyssey_text_layout.md). À lire avant de toucher à la géométrie.

### Module télémétrie dev-only (`content/telemetry_dev_patches.py`, patch `telemetry_dev`)

Séparé de `combat_log_all`, combinable (`--patch combat_log_all --patch telemetry_dev`) ou applicable seul :
- **Démarrage PE chaîné (`stub_telemetry_startup`)** : résout `<dossier_exe>\feedback_log.txt` (`OPEN_ALWAYS` + `SetEndOfFile`, `FILE_SHARE_READ|WRITE`) et `game_state.txt` (`CREATE_ALWAYS`, `FILE_SHARE_READ|WRITE`), préserve `GetLastError()` puis saute vers l’entrée précédente (`stub_combat_log_startup` ou CRT `0x91D5A2`).
- **`feedback_log.txt`** : hook `0x007BE139` dans `CSWGuiManager::AddFeedbackMessage` (`0x007BE090`), exclut la restauration de sauvegarde (`LoadCombatMsgList` `0x005FCB87` → retour `0x005FCB8C`), formate `[HH:MM:SS] <msg>\r\n` + flush (capture notamment `SendMessageToPC` / paquet Feedback sous-type 9).
- **`game_state.txt` (v3, tampon 4 096 o)** : hook `CSWGuiInGame::Update` (`0x0074C320`, chaîné avec `stub_hud_fade_tick` si présent), throttlé à 200 ms via `GetTickCount`, réécrit en place (`SetFilePointer(0)` + `WriteFile` + `SetEndOfFile` + `FlushFileBuffers`). Résolution client → serveur native (les OID clients diffèrent des OID serveurs par le bit 31) : leader via `CClientExoApp::GetPlayerCreature` (`0x73F450`) → `CSWCCreature::GetServerCreature` (`0x77D800`), cible via `CClientExoApp::GetObjectById` (`0x73F4D0`) → `CSWCObject::GetServerObject` (`0x7F2540`) → `AsSWObject`, compagnons slots 1–2 via `CSWPartyTable::GetCreatureByIndex` (`0x5FF2C0`, table embarquée en `pServerInt+0x1F0B4`, tag en `CSWSObject+0x18`), dialogue/terminal via `CSWGuiManager` (`pClientInt+0x40` : `pGuiDialog` `+0x40` / `pGuiComputer` `+0x44` testés par `CGuiManager::IsPanelOpen` `0x410800`, texte `+0x2BB0`, réponses `+0x70` / `+0x164+i*0x148` conditionnées par `+0x27A8 & 2`, locuteur `+0x190`/`+0x140`).
- **Clés `key=value`** : 26 clés v2 conservées (`tick`, `ingame`, `paused`, `pause_mask`, `solo`, `hud_visible`, `hud_bar_active`, `gui_panels`, `module`, `leader_valid`, `combat`, `leader_x_mm`, `leader_y_mm`, `leader_z_mm`, `leader_ox_milli`, `leader_oy_milli`, `leader_hp`, `leader_hp_max`, `leader_fp`, `leader_fp_max`, `target_valid`, `target_x_mm`, `target_y_mm`, `target_hp`, `target_hp_max`, `target_name`) + v3 (`ingame=1`) : `party_count`, `party{1,2}_{valid,name,hp,hp_max,fp,fp_max,x_mm,y_mm,combat}`, `dlg_active`, `dlg_speaker`, `dlg_text`, `dlg_reply_count`, `dlg_reply_1..9`.
- **Test hors jeu** : `content/emu_telemetry_test.py` (Unicorn) couvre le chaînage PE/HUD, `feedback_log.txt` (live + exclusion chargement), `game_state.txt` (écran de chargement, état complet v2+v3 avec 2 compagnons, dialogue `dialog_p` en attente vocale puis avec réponses, terminal `computer_p` borné à 9 réponses, throttling 200 ms, troncature en place, pointeurs nuls) et l’échec d’ouverture de fichier.
- Le [test d'intégration du pilote](../Test/content/test_telemetry.py) avec `--exe <jeu>\swkotor2.exe.orig` consomme directement les fichiers de l'émulation. Les 25 clés correspondent au cas avec leader et cible. Les groupes absents sont omis et le chargement peut n'émettre que quatre clés.

### Variante v4 et menus hors HUD

`telemetry_dev_v4` est une option exclusive de `telemetry_dev`. La v4 complète `game_state.txt` et produit `menu_state.txt` depuis le gestionnaire commun des menus, accessible pendant la création du personnage. [Construction sur copie, contrat pour le pilote, repères natifs et qualification restante](documentation/telemetrie_autoplay.md)

`telemetry_dev_v5` ajoute le cap caméra d’exploration et l’identité de la créature contrôlée. Les deux relevés passent par le cycle GUI commun. [Cap caméra](documentation/telemetrie_autoplay.md#cap-caméra-v5), [identité du personnage contrôlé](documentation/telemetrie_autoplay.md#identité-du-personnage-contrôlé)

`telemetry_dev_v5_bubbles` ajoute les événements `[BULLE]` au fichier `feedback_log.txt`. Le hook intervient sur le texte résolu par le moteur avant la mise en page de `CSWGuiBarkBubble`. [Contrat, ancre et essais](documentation/telemetrie_autoplay.md#bulles-temporaires)

### Tests hors jeu

- `emu_hud_test.py --exe "<jeu>\swkotor2.exe.orig"` lit la police et le journal à côté de cet original. Moins de neuf entrées exploitables après un reset du journal déclenchent un complément synthétique en mémoire, annoncé dans la sortie. Le jeu et le journal restent intacts.
- `content/emu_log_export_test.py` (Unicorn) lance deux images PE neuves sur le même journal temporaire. Vérifie la copie et le reset avant le CRT, trois chargements par lancement dont un lot de 512 lignes, l’historique natif et la remise au callback HUD. Vérifie aussi l’écriture de nouvelles lignes de texte identique, la création d’un journal absent et les échecs d’ouverture, de copie ou de troncature.
- `content/emu_hud_test.py` (Unicorn) : émule les stubs `combat_log_hud` avec de faux objets moteur et une reproduction de la mise en page d'Odyssey, sur les vraies lignes de `combat_log.txt` ; vérifie les deux couches contre une référence Python, le Rect, les drapeaux, le fondu, le garde-fou et les débordements de tampons. **À lancer après toute modification du module HUD**, avant `selftest` et l'installation.
- `content/measure_hud.py` (Pillow) : mesure une capture (cadre, lignes, pas, vide haut / débordement bas). Sert à recalibrer `HUD_*` si la résolution ou la police change.
- Installation des dépendances de test sur tout poste (dans le `.venv` du projet) : `.\.venv\Scripts\python.exe -m pip install -r nests\Patch-Binaire\content\requirements-dev.txt`. Les deux scripts tournent ensuite directement sans variable d'environnement (`K2_PYLIBS` reste acceptée en repli si besoin).

### Pièges connus

- Alignement bas (`0x21`) : le moteur ancre `N × fontheight` mais dessine avec un pas plus grand et un décalage de glyphe → la dernière ligne pend toujours sous le cadre ; aucun réglage de `top`/`height` ne le corrige (trois itérations perdues là-dessus).
- `+0x6f54` (`LBL_CMBTMODEMSG`) est repris par le moteur pour ses messages de combat et cachée à l'ouverture des menus : ne pas l'utiliser comme couche.
- Les lignes vides d'un texte comptent pour une ligne entière dans la mise en page ; un `\n` final n'en crée pas.
- L'objet de rendu texte est **embarqué** en `label+0xD8` (`add ecx, 0xd8` dans le rendu) : le sprite est le champ direct `[label+0xEC]`, pas `[[label+0xD8]+0x14]` (qui lit le vtable → adresses de fonction → plantage immédiat, build `4F674600`).
- Le Rect du sprite de texte est une **intersection** (`0x40E360`), il peut être un peu plus étroit que l'étendue : comparer avec une tolérance (`HUD_SPRITE_WIDTH_TOLERANCE`).
- Toute locale du stub relue sur un chemin conditionnel doit être initialisée sur tous les chemins (`L_LENS` non initialisé dans le repli = pointeur de déchet de pile). L'émulateur empoisonne désormais la pile sous `esp` pour les révéler.

### Imports IAT `KERNEL32.dll` disponibles directement (Steam Aspyr `1.0.2`)

- `FlushFileBuffers` : `0x0098608c`
- `SetFilePointer` : `0x00986090`
- `WriteFile` : `0x009860a8`
- `GetTickCount` : `0x009860c4`
- `CloseHandle` : `0x009860e0`
- `GetLocalTime` : `0x00986140`
- `CreateFileA` : `0x00986210`

## Audit du système de journal de combat

### Côté binaire (`swkotor2.exe` — Steam Aspyr `1.0.2`)

- **Interface GUI (`CSWGuiInGameMessages`)** : écran `messages_p` (`0x757df8`), init `0x757c40`, liste de combat `LB_COMBAT` (`0x757ecb`), onglets `BTN_COMBAT` (`0x75827b`), `BTN_FEEDBACK` (`0x758235`).
- **Persistance / structures mémoire** : deux listes distinctes — `PT_COM_MSG_LIST` (`MSG`, `TYPE`, `COOR` — typo native pour *COLOR*) et `PT_FB_MSG_LIST` (`MSG`, `TYPE`, `COLOR`) — sérialisées dans `SaveCombatMsgList` (`0x5fb1a0`, xrefs `0x5fbc63` / `0x5fba88`) et `LoadCombatMsgList` (`0x5fbf60`, xrefs `0x5fcd16` / `0x5fca52`).
- **Formatage des lignes de combat** : regroupé dans un seul bloc contigu **`0x00823000`–`0x00829000`** via des StrRefs `dialog.tlk` :
  - `0x8232b8` : `42042` (`<CUSTOM0> <CUSTOM1> son attaque contre <CUSTOM2>`)
  - `0x82368e` : `42119` (`<CUSTOM0> : <CUSTOM1> contre une défense de <CUSTOM2> : <CUSTOM3> points de dégâts.`)
  - `0x824531` : `42146` (`Décomposition de l'attaque : ...`)
  - `0x825b53` : `42148` (`Décomposition du critique possible : ...`)
  - `0x826c68` : `42155` (`bonus aux dégâts : <CUSTOM0>`)
  - `0x826dbf` : `113780` (`dégâts d'effet divers <CUSTOM0>`)
  - `0x826f16` : `42156` (`dégâts d'attaque sournoise : <CUSTOM0>`)
  - `0x827499` : `42386` (`Critique : x<CUSTOM0>, pour un total de`)
  - `0x82759c` : `42150` (`Décomposition des dégâts : <CUSTOM0> = <CUSTOM1>`)
  - `0x828216` : `42419` (`+ bonus de base à l'attaque : <CUSTOM0>`)
  - `0x82838c` : `42417` (`Décomposition de la parade : ...`)
- **Repères HUD cible (lecture seule)** : `mipc28x6_p` (`0x74796e`), `LBL_NAME` (`0x742455`), `LBL_NAMEBG` (`0x742492`), `LBL_HEALTHBG` (`0x7424ce`), `TooltipDelay Sec` (`0x796e4a/f02/f73`).

### Feedback et export

`SendMessageToPC` (action 374) passe par le paquet Feedback de sous-type 9. L’export de `combat_log.txt` suit `AddCombatMessage`.

### Audit `GetTotalDamageDealt()` / `GetDamageDealtByType()` (25 déc. 2026)

Dans `swkotor2.exe` (Aspyr `1.0.2`), `CSWSObject::m_pLastDamageList[15]` (`[obj+0x18C]`) stocke les types `0..13` (`1<<0..1<<13`) **et** le total réel en slot `14` (`0x4000`, seul montant retiré des PV en `0x00595B1D`). Sur une attaque d’arme, `GetWeaponDamage` (`0x006AEF48`) écrit le dé d’arme brut dans son slot `0..13`, puis `ResolveDamage` (`0x006E16A8`) écrit le total complet dans le slot `14`. `GetTotalDamageDealt` (`0x00689810`) somme `0..14` (double-comptant `0..13`), alors que `GetDamageDealtByType` (`0x0067B230`) borne `nType < 0x4000` (`0..13`). La base exacte en NWScript pur est donc `GetTotalDamageDealt() - sum_{i=0..13} max(0, GetDamageDealtByType(1 << i))`. `DAMAGE_TYPE_UNIVERSAL` (`8`) contourne la RD (`& 0x4007 == 0` en `0x00595CC8`) et les boucliers, et affiche StrRef `1422` (`<CUSTOM0> contondants`, pas `acide` qui est `16`/StrRef `1440`).

## Questions moteur de la refonte Droïdes

Un `EffectDamage` scripté peut relancer `ScriptDamaged` dans les conditions ordinaires de notification. Pour les wrappers concernés, le garde anti-réentrance couvre donc aussi les dégâts secondaires. Le signal utilisateur `1006` est émis par `k_ai_master` si le drapeau d’IA correspondant est actif. [Chemin natif et script de dégâts](content/critique_natif_aspyr_2026-12-14.md#action-725-et-événement-de-dégâts)

Mod-Moteur tient les règles de durée et de destruction des terminaux, notamment l’annulation des `DelayCommand` de l’objet détruit et la poursuite de leurs délais pendant le dialogue informatique. [Règles moteur de Mod-Moteur](../Mod-Moteur/documentation/variables_locales_et_pieges_droides.md)

## Archives de la refonte des critiques et des attaques

Chantier clôturé le 14 décembre 2026. Les relevés d’Aspyr sont conservés à leur emplacement d’origine.

- [Menace native, confirmation et action NWScript 725](content/critique_natif_aspyr_2026-12-14.md)
- [Déclencheurs et propriétés NWScript](content/critique_natif_suivi_nwscript_2026-12-14.md)
- [Affichage à l’inventaire et à l’établi, attribution de la frappe](content/critique_affichage_et_impact_aspyr_2026-12-14.md)

## Faisabilité des correctifs Aspyr multi-OS

[Audit sur les exécutables fournis](content/audit_faisabilite_multi_os_2026-12-24.md) pour les empreintes exactes, les deux plafonds de Défense, les ancres de confirmation et les conditions de distribution. Le GOG analysé est Aspyr. Le moteur Steam macOS est `KOTOR2sub`, en deux tranches Intel. Le plafond de Défense est qualifié en émulation isolée sur les cinq images moteur. La pose en jeu et le pont d’impact critique restent à qualifier selon la décision du nid.

## Faisabilité des raccourcis caméra

Relevé statique sur l’original Windows Steam Aspyr 817494, SHA-256 `6A522E71…`.

- **Entrées**. `DirectInput8Create` est importé à `0x00986000`. Le chargement de `Keymapping` référence `ICPC` à `0x0078785C` et `ICFreeLook` à `0x00787B99`. `Ctrl` est déjà associé au regard libre et `U` à l’équipement dans la configuration par défaut. Pour `Ctrl+U`, intercepter l’appui sur `U` avec le modificateur dans le chemin du jeu et consommer cet événement avant l’action ordinaire. Vérifier la priorité avec le regard libre quand `Ctrl` est pressé en premier. [Manuel PC, commandes par défaut](https://cdn.akamai.steamstatic.com/steam/apps/208580/manuals/KOTORII_Manual.pdf#page=4)
- **Caméra**. La table de la VM associe l’action NWScript 45, `SetCameraFacing`, à `0x00690D70` par l’écriture à `0x006687A0`. Le gestionnaire relaie une orientation absolue par un événement natif `0x16`. Pour un quart de tour relatif, partir de l’orientation de la caméra active. Le cycle `CSWCameraOnAStick` (`0x007DE200`) appelle `0x007E1710` à `0x007DE33D`. Cette routine lit et met à jour des vecteurs via l’objet caméra en `+0x10`, puis remet à zéro ses deux champs d’entrée angulaire `+0x100` et `+0x104`. C’est un point de départ pour retrouver la pose et la rotation natives. Le point d’appel, les unités et la persistance du quart de tour au recalcul de la caméra restent à vérifier.

La lecture de la pose est disponible dans la v5. Pour une future commande, les symboles macOS identifient `CSWCModule::TurnCamera(float, float)` et `CSWCameraOnAStick::CameraFreeStyleControl(float)`. Il reste à qualifier leurs conditions d’appel Windows, la persistance d’un pas de 45° après recalcul et le contexte d’entrée qui peut le déclencher une fois par appui. [Cap caméra v5](documentation/telemetrie_autoplay.md#cap-caméra-v5)

## Règles d'hygiène binaire

- Ne jamais modifier `swkotor2.exe` sans backup préalable + vérification exacte des octets attendus à l'offset ciblé.
- Distinguer clairement les offsets par build (Steam Aspyr Remaster `1.0.2` vs Steam Legacy `1.0b` vs GOG) si plusieurs exécutables doivent être supportés.
- Coordonner avec `Organisateur` si `content/k2_injector.py` doit être promu dans `tools/`.
