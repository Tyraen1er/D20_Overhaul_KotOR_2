# Documentation — Édition Binaire de `swkotor2.exe`

## Environnement local

- **Exécutable installé** : `C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (Steam Aspyr Remaster, version `1.0.2`, PE32 x86 `ImageBase=0x00400000`, `ASLR=False`, `6 588 416` octets, SHA-256 `7751F7D8B06C63A21EACBEF6E5DED6CB4F497FA960CCA6A6CF645552701DC04F`).
- **Espace PE** : `.text` (`VA=0x00401000`, `VSize=0x5846a8`, `RSize=0x584800`) n'a que `0x158` (344 octets) de padding libre. En revanche, la table des en-têtes PE dispose de **352 octets libres** (40 requis), ce qui permet d'ajouter proprement une section exécutable/RW `.ovpatch` (`VA=0x00ab9000`).
- **Environnement** : `.venv\Scripts\python.exe` (Python 3.14 + `pykotor`). Aucun compilateur C/C++ installé localement → injection pure Python PE32 sans dépendance externe (`k2_injector.py` et `combat_log_patches.py` restent 100 % stdlib). Les dépendances des outils de test/vérification du nid sont déclarées dans `content/requirements-dev.txt` (`capstone`, `unicorn`, `pillow`).

## Outil d'injection binaire (`content/k2_injector.py` + `content/combat_log_patches.py`)

Socle réversible et sûr pour `swkotor2.exe` :
- `inspect` : vérifie SHA-256, sections PE32, espace d'en-tête, imports IAT utiles au logging et ancres connues.
- `scan --pattern "..."` : recherche de signatures d'octets avec wildcards `??` dans `.text`.
- `apply --patch <id|combat_log_all> [--dry-run]` : vérifie le SHA-256 + chaque signature d'octets avant écriture, crée la section `.ovpatch` (`PatchArena`), backup `.orig` + horodaté.
- `restore` : restaure `swkotor2.exe.orig` avec vérification SHA-256.
- `selftest` : valide toute la chaîne (ajout `.ovpatch`, 5 modules journal de combat, vérification Capstone à 100 % des 12 stubs x86 générés, IAT, rejet sur signature invalide, backup/restore) sur une copie temporaire sans toucher au vrai binaire. Lancer avec `--exe <jeu>\swkotor2.exe.orig` (le build patché n'est pas dans `KNOWN_BUILDS`).

Procédure d'installation sur le poste de dev : jeu fermé → `restore` → `selftest` (sur `.orig`) → `apply --patch combat_log_all` → noter le nouveau SHA-256 dans le handoff.

### Modules journal de combat implémentés (`content/combat_log_patches.py`, FR, Steam Aspyr `1.0.2`)

1. **`combat_log_history`** (`64 -> 512` entrées) : patch `CSWGuiManager` ctor (`0x7bd0ce/eb/fb`, `0x404 -> 0x2004`), `AddCombatMessage` (`0x7be1d1/e8`, `0x40 -> 0x200`), `CSWGuiInGameMessages` ctor (`0x7585d8/fe/60e/673`, `0x7004 -> 0x38004`, boucle init `0x40 -> 0x200`).
2. **`combat_log_export`** (`combat_log.txt`) : hook via dispatcher partagé `0x7be25f` → écrit `[HH:MM:SS] <msg>\r\n` + `FlushFileBuffers` via IAT `KERNEL32.dll`.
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

### Tests hors jeu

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

### Côté mod / scripts (`Mod-Moteur`)

- Aucun script D20-Overhaul n'appelle `SendMessageToPC` actuellement ; seuls `DisplayFeedBackText` (`k_inc_force.nss`, IDs `0/1/2`) et les effets natifs du moteur écrivent dans le journal.
- Contournements D20-Overhaul visibles dans le journal (voir `Mod-Moteur` & `Retours-Utilisateurs`) : le critique confirmé en embuscade furtive génère une **2e ligne de dégâts** via `AssignCommand(oAtk, ApplyEffectToObject(..., EffectDamage(...)))` ; les RD/immunités s'appuient sur les mentions natives « Résisté » / « Réduction des dégâts ».

## Autres éléments hardcodés déjà recensés

Voir [`../Mod-Moteur/documentation/architecture_odyssey_et_limites.md`](../Mod-Moteur/documentation/architecture_odyssey_et_limites.md) (établi `0x5a70e8` / `0x4ca630` / `0x4cb070` / `0x4cbcd0`, dons passifs vanilla, formules d'attaques actives, multiplicateur `0×` à distance, détection de critique dans `OnDamage`, `feat.2da` / `featgain.2da`).

## Règles d'hygiène binaire

- Ne jamais modifier `swkotor2.exe` sans backup préalable + vérification exacte des octets attendus à l'offset ciblé.
- Distinguer clairement les offsets par build (Steam Aspyr Remaster `1.0.2` vs Steam Legacy `1.0b` vs GOG) si plusieurs exécutables doivent être supportés.
- Coordonner avec `Organisateur` si `content/k2_injector.py` doit être promu dans `tools/`.
