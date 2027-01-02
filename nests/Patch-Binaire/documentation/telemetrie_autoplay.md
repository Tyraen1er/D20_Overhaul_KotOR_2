# Télémétrie native pour Kotor2-autoplay

## Bulles temporaires

Sur l’original Windows Steam 817494, construire avec `--patch combat_log_all --patch telemetry_dev_v5_bubbles`. Cette variante reprend la v5 installée et en conserve `game_state.txt`, `menu_state.txt` et les messages Feedback ordinaires. L’injecteur refuse de la combiner avec une autre variante de télémétrie.

Chaque passage au rendu natif d’une bulle `CSWGuiBarkBubble` ajoute immédiatement une ligne `[HH:MM:SS] [BULLE] texte` à `feedback_log.txt`. Le fichier garde les octets CP1252 et le séparateur `CRLF`. Un retour chariot ou un saut de ligne dans le contenu devient un espace. Le texte vient du moteur après substitution des jetons et avant mise en page. Les répétitions sont conservées et le relevé ne dépend ni d’une action du pilote ni d’une capture. Le tampon est dimensionné à partir du texte natif pour conserver les longues bulles. Une erreur d’allocation ou d’écriture peut empêcher l’export de l’événement. Le rendu natif continue.

**Ancre Windows**. Dans `CSWGuiBarkBubble::SetBark` (`0x008BDF50`), le `CALL` à `0x008BE0B3` remet le `CExoString` résolu à `CGuiText::SetText` (`0x00416E30`) pour `LBL_BARKTEXT`. Le trampoline préserve registres, drapeaux, `LastError`, argument et retour. Les symboles macOS recoupent les chemins `CGuiInGame::ShowBarkBubble`, `CClientExoAppInternal::BarkString`, `CSWSDialog::BarkOneLine` et `BarkString` côté NWScript. L’origine d’une bulle est indifférente dès qu’elle emprunte ce composant. Les textes rendus dans d’autres composants, dont `CSWGuiFloatyText`, restent hors de cet export.

**Qualification hors jeu**. `pilotdr.dlg` dans `001EBO_dlg.erf` contient une entrée `75005` atteinte par un lien initial conditionnel. Les 235 octets de l’entrée du TLK français ont traversé le point d’appel en émulation et correspondent au contenu exporté, avec la normalisation prévue. Les tests couvrent aussi un texte de plus de 10 000 octets, les répétitions identiques, les écritures courtes et l’échec d’allocation. L’émulation ne confirme pas le déclenchement dans une partie. Le premier relevé en jeu doit comparer la bulle près de la soute et des bulles déclenchées par d’autres événements.

**Reproductibilité**. Depuis l’original `6A522E71…`, la v5 de `11acf23` combinée redonne l’empreinte de la pose précédant les bulles, `734C36F0C6843543A4B0913AD049158A0E54AA7076DEED4D819B1FACA721FC96`. La première pose avec les bulles donne `150B70F3D1B5660F5AECC664A70CD65826DC256552B1A6F7EE5D68F02D1A2F05`. [Reconstruction de la version actuelle](#identité-du-personnage-contrôlé)

## Identité du personnage contrôlé

Dans `game_state.txt`, avec `telemetry_version=5`, les deux modules `telemetry_dev_v5` et `telemetry_dev_v5_bubbles` ajoutent deux clés facultatives au même relevé que `leader_valid`. Les champs sont omis lorsque le leader client ou sa créature serveur ne se résolvent pas, notamment pendant un chargement. Chaque clé a aussi sa propre condition.

| Clé | Contrat |
| --- | --- |
| `leader_tag` | Tag moteur non vide de la créature serveur contrôlée, lu à `CSWSObject+0x18` comme `party1_name` et `party2_name`. Même format texte borné à 63 octets que les tags des compagnons. |
| `leader_id` | OID client non signé en décimal, dans le même espace que `target_id`. Le bit 31 natif est conservé. Un OID dont la valeur sans ce bit est `0` ou `0x7F000000` est omis. L’OID désigne l’objet moteur courant dans le relevé. |

`CClientExoApp::GetPlayerCreature` (`0x0073F450` → `0x0078CEE0`) utilise l’OID en `CClientExoAppInternal+0x20` pour résoudre la créature et vérifier son cache. `GetPlayerCreatureId` (`0x0073F470`) renvoie ce même OID. Le tag provient du résultat serveur de `GetServerCreature`, déjà utilisé par les statistiques du leader.

Le test hors jeu exécute la résolution native du joueur au-dessus d’une table d’objets simulée. Il fait passer le contrôle de `t3m4` à `atton`, vérifie l’OID client en décimal, puis couvre les tags vides, les OID sentinelles, l’absence de créature serveur et un chargement après un relevé valide.

Les quatre variantes d’injection sont reproductibles sur l’original `6A522E71…`. La v3 et la v4 sont identiques à leur reconstruction d’avant ce changement. En combinaison avec `combat_log_all`, la v5 avec ces champs donne `C2DDC2FA8FA21F2E14841A74677547A49BED5944A2A4455AB912D5CE15F16D8F` et la variante avec bulles donne `912FBB6DC0C3661044A9E77A91CA31BA5BFE7E324EBB00437384F37D482DE194`.

## Cap caméra v5

Sur une copie de l’original Windows Steam Aspyr 817494, appliquer `--patch combat_log_all --patch telemetry_dev_v5` dans cet ordre. Le module s’applique aussi seul. Choisir une seule variante de télémétrie. L’injecteur reconstruit le candidat depuis l’original vérifié. [Empreinte de la v5 de référence](#bulles-temporaires)

`game_state.txt` annonce `telemetry_version=5`. Il reprend les champs de la v4 et ajoute les deux suivants. Le format de `menu_state.txt` reste `menu_version=1`. Les deux fichiers sont échantillonnés dans le même cycle GUI (~200 ms) et portent le même `tick` lors d’une écriture complète. `feedback_log.txt` conserve son format.

| Clé | Contrat |
| --- | --- |
| `camera_valid` | Toujours `0` ou `1` dans un relevé v5 complet. La valeur `1` signale un cap d’exploration exploitable. |
| `camera_yaw_mrad` | Présente uniquement si `camera_valid=1`. Entier signé issu de `1000 × atan2(Y, X)`, arrondi par le moteur x87, dans `[-3142, 3142]`. `X` et `Y` sont les axes monde utilisés par `leader_ox_milli` et `leader_oy_milli`. `+X` vaut `0`, `+Y` environ `1571`, `−Y` environ `−1571`. `−X` est à la coupure de `±π`. Calculer les différences d’angle modulo `2π`. |

Vérifier que `snapshot_tick` termine le relevé et correspond à `tick`. Écarter un état si son tick ne progresse plus alors qu’une observation fraîche est attendue. Une vidéo qui suspend la boucle GUI peut suspendre les deux fichiers. Un lecteur ayant déjà reçu un cap doit l’oublier au premier relevé invalide ou périmé. Ci-dessous, un extrait simulé d’un relevé valide vers `+Y`.

```ini
camera_valid=1
camera_yaw_mrad=1571
snapshot_tick=4200
```

**Cadence corrigée.** La première v5 du commit `14fc5c0` (`5E4ACFB9…`) utilisait le traitement des entrées en `0x410AA0` (méthode de panneau `+0x3C`). Les mesures pouvaient rester figées sans frappe. Le client appelle la mise à jour des panneaux en `0x7836E5` (méthode `+0x38` pour les deux listes). La v5 corrigée y récupère le gestionnaire en `[ebp-0x1C]` et rejoue les six octets de retour. Le test démarre maintenant à l’entrée de cette fonction avec un temps de trame et vérifie que les deux ticks progressent sans entrée sur un menu immobile. La v4 historique garde ses octets de référence.

**Source native.** Sur Windows, `CClientExoApp::GetModuleCamera` (`0x0073F490` → `0x00781810`) résout `pClientInt+0x18` puis `pModule+0x40`. Le cycle commun `CGuiManager::Update` (`0x00411870`, épilogue `0x00411A71`) prélève la pose et permet d’émettre un relevé invalide même en l’absence du HUD actif. `Camera::GetOrientation` (`0x0047EF40`) lit le quaternion monde en `Camera+0xB4`, ordre `w,x,y,z`. `Camera::MouseDir` (`0x00480700`) transforme le rayon central local `(0,0,-1)` par ce quaternion. Sa projection horizontale vaut `X = -2(wy+xz)` et `Y = 2(wx-yz)`. Le test compare la mesure à cette routine Windows émulée à partir du bloc de transformation.

**Périmètre de validité.** La caméra doit avoir une scène et un comportement actif `CSWCameraOnAStick`. Le HUD ou sa barre d’action doit être le panneau actif. Le module doit être chargé, le leader présent et le masque de pause nul. Un dialogue, un terminal, un modèle de caméra animé (`CSWCModule::IsCameraAnimated`, `0x007F6C40`) ou une vidéo Bink active (`pClientInt+0x130` → lecteur interne `+0x30`) invalident la mesure. Une pose non finie, un quaternion hors de la tolérance de norme ou une vue quasi verticale produisent `camera_valid=0`. Les raccourcis ±45° et le cap absolu restent à qualifier. Les modes de caméra alternatifs et le comportement en jeu sur cette édition restent à observer.

## Construire le candidat

`telemetry_dev` sélectionne la v3 et `telemetry_dev_v4` sélectionne la v4 issue de `821c0a0`, avec le relevé des menus de cette session. Utiliser une seule variante. L’injecteur refuse la combinaison avec le code 2 avant toute écriture. Construire depuis l’original reconnu et conserver l’ordre du journal puis de la télémétrie pour chaîner les hooks du point d’entrée et du HUD.

```powershell
$injecteur = 'nests/Patch-Binaire/content/k2_injector.py'
$copie = 'nests/Patch-Binaire/content/.local/swkotor2-v4.exe'
Copy-Item -LiteralPath 'nests/Patch-Binaire/content/.local/swkotor2.exe.orig' -Destination $copie
.\.venv\Scripts\python.exe -B $injecteur --exe $copie apply --patch combat_log_all --patch telemetry_dev_v4 --dry-run
.\.venv\Scripts\python.exe -B $injecteur --exe $copie apply --patch combat_log_all --patch telemetry_dev_v4
```

Le [candidat local](../content/.local/swkotor2-v4.exe) utilise 29 856 des 32 768 octets de `.ovpatch`. SHA-256 `8CFAD5A33707E344744D0AE305E30AF7F2F6D5580DBDEF593709E6BE519D3864` à partir de l’original Steam 817494 `6A522E71631DCEE93467BD2010F3B23D9145326E1E2E89305F13AB104DBBFFEF`. La reconstruction v3 combinée redonne l’empreinte `8773379564F223F433909E5A763BE19C6AAA3E49EDFDD57ABEFD12E90FE2FE35` de la pose documentée sur Fixe-RTX3080.

## Lire les relevés

Les fichiers vivent à côté de l’exécutable qui les produit. Découper chaque ligne au premier signe `=`. Les lignes se terminent par CRLF. Le moteur fournit les textes dans son encodage local, CP1252 sur l’installation française. Les CR et LF internes deviennent des espaces.

En v4, exiger un `snapshot_tick` terminal suivi de CRLF, égal au premier `tick`. Utiliser l’âge de ce tick dans la session courante (`GetTickCount`, entier non signé sur 32 bits). Réessayer une lecture incohérente. L’écriture en place permet au lecteur de se trouver entre deux opérations. Un tick qui cesse d’avancer rend le relevé inutilisable même si sa structure est valide. Les deux fichiers sont échantillonnés indépendamment, environ toutes les 200 ms quand le hook correspondant tourne. Utiliser Vision si le relevé est ancien ou incomplet, si l’écran est inconnu ou si une mesure nécessaire manque.

### `game_state.txt` v4

Les clés v3 et le format du journal Feedback restent disponibles. Le tampon d’état est de 5 120 octets.

| Clé v4 | Sémantique |
|---|---|
| `telemetry_version` | `4`, y compris quand `ingame=0`. |
| `unpaused_samples` | Compteur de relevés en branche `ingame=1` dont le masque natif est exactement zéro. Absent hors de cette branche. Il se cumule durant le processus. Un masque non nul avec `paused=0` ne l’incrémente pas. |
| `target_id` | OID client non signé lu sur le HUD et résolu jusqu’à un objet serveur, uniquement si `target_valid=1`. |
| `target_tag` | Tag natif de l’objet serveur courant (`CSWSObject+0x18`), limité à 63 octets. Omis si nul ou vide. |
| `dlg_kind` | `1` pour `dialog_p`, `2` pour `computer_p`, absent sans dialogue actif. Le compteur de réponses peut rester à zéro pendant la voix. |
| `snapshot_tick` | Dernière ligne du relevé. Reprend `tick`. |

`target_id` est un identifiant d’instance. `CSWCObject::GetServerObject` (`0x7F2540`) convertit l’OID avant la recherche serveur (`0x51C8B0` → `0x539D30`). Le tag peut servir d’indice sémantique avec le module courant, mais plusieurs objets peuvent partager le même tag. L’identité d’une même instance après chargement ou changement de module reste à établir.

### `menu_state.txt` v1

Export de la v4 indépendant du HUD, sur la distribution des entrées en `0x410FA9`. Les appels du moteur à `0x410AA0` incluent la gestion des ressources de création de personnage. Le stub prend le `this` en `[ebp-0x68]` après la purge des panneaux fermés, puis rejoue les dix octets de l’épilogue. Il sélectionne le dernier panneau éligible (`flags+0x48`, bit 2) de la pile modale `+0x94/+0x98`, puis de la liste générale `+0x88/+0x8C`, selon la priorité lue en `0x411170`. Il identifie le type par la vtable de ce build et relit les objets au moment de l’échantillon.

- `menu_screen` donne le type du panneau. `none` indique l’absence de panneau éligible, `unknown` un panneau qui ne figure pas dans la table ou une liste incohérente. Les fenêtres modales priment sur les données du panneau sous-jacent. Les écrans reconnus comprennent le HUD, la création et la montée de niveau, l’inventaire, l’équipement, les cartes, le journal, les dialogues, les conteneurs et plusieurs écrans de transition. La table complète est dans [telemetry_menu_patches.py](../content/telemetry_menu_patches.py).
- Pour `skchrgen_p` et `abchrgen_p`, `menu_points` vient du budget natif. `menu_focus_index` est l’indice de la ligne sélectionnée, à partir de zéro, omis si hors plage. `menu_row_count` et `menu_row_N_*` décrivent les lignes, numérotées à partir de 1. Chaque ligne donne l’identifiant, le libellé, la valeur et les bornes établies. La portée du focus est la sélection de ligne. Le survol et le focus clavier des autres contrôles restent à vérifier.
- `control_<TAG>_enabled` vaut 1 lorsque le contrôle est visible et que son drapeau de désactivation est clair, selon le test natif `0x418D20`. Le `TAG` correspond au nom du contrôle dans la ressource GUI. Les boutons de navigation et de confirmation exposent aussi leur libellé. Les libellés de ligne viennent du `CGuiLabel` à `+0xF0`, ceux des boutons du `CGuiText` à `+0x178`. Les chaînes sont bornées à 64 et 40 octets respectivement.
- `message_box` expose `menu_alert_text` (512 octets maximum) depuis le `CGuiText` à `+0x168`, alimenté par `0x75BD50`, ainsi que les boutons OK et Annuler. Le même type de panneau peut porter d’autres messages du moteur.
- `container_p` expose `menu_object_id` quand l’OID client de son contenu est renseigné. `0x7CACD3` initialise le panneau via `0x8B29E0`, qui stocke l’OID en `+0x68` avant de le résoudre côté serveur. La clé disparaît dès que ce panneau cesse d’être sélectionné.

Les compétences utilisent le budget en `+0x4CE8`, l’indice en `+0x4CEC`, et les rangs du personnage en `[panel+0x68]->[+0x310]->[+0x90]`. Le plancher de récupération est en `+0x4CF0` quand le bit 0 de `+0x4CF8` est actif. Le plafond de rang reprend le calcul natif de `0x90FDCA` à `0x90FDFB`, niveau + 3 pour une compétence de classe et moitié entière sinon. Les drapeaux de contrôle portent les restrictions supplémentaires propres à chaque écran. Les lignes sont omises si les données nécessaires aux rangs et aux bornes manquent.

Les attributs utilisent le budget en `+0x4848`, les six valeurs à partir de `+0x484C` et l’indice en `+0x487C`. Les bornes de création sont 8 et 18, d’après les gestionnaires moins/plus `0x912840` et `0x912D40`. Avec `+0x4880` non nul, la borne basse est reprise du tableau à partir de `+0x4864`. La borne haute de ce mode est omise.

### Exemples simulés

Extrait d’un écran d’attributs. Le relevé complet contient les six lignes.

```text
tick=1000
menu_version=1
menu_screen=abchrgen_p
menu_title=Attributs
menu_points=3
menu_focus_index=0
menu_row_count=6
control_BTN_ACCEPT_enabled=1
control_BTN_ACCEPT_label=Valider
menu_row_1_id=str
menu_row_1_label=Force
control_STR_POINTS_BTN_enabled=1
control_STR_PLUS_BTN_enabled=1
control_STR_MINUS_BTN_enabled=0
menu_row_1_value=14
menu_row_1_min=8
menu_row_1_max=18
```

Relevé complet après l’ouverture d’un conteneur.

```text
tick=1200
menu_version=1
menu_screen=container_p
menu_object_id=2147491842
snapshot_tick=1200
```

Relevé complet quand aucun panneau n’est éligible.

```text
tick=1600
menu_version=1
menu_screen=none
snapshot_tick=1600
```

## Signaux à qualifier

- `interaction_result` attend une corrélation entre une action, l’objet concerné et une issue moteur. Le panneau de conteneur et les dialogues établissent seulement l’interface observée. Relever les chemins d’ouverture ordinaire, de refus/verrouillage, d’annulation et de changement de cible pendant l’exécution pour trouver une source qui distingue ces issues.
- `quest_revision` attend un périmètre de révision vérifié. Les chemins client `0x82BC1B` et `0x82C77A` appellent `0x84AC70`, qui cherche le plot par nom (`entrée+0x18`), applique des mises à jour partielles via `0x6D0A40` ou insère une entrée via `0x6D2CF0`. `0x84B190` intervient aussi lors d’une fusion, et `0x84A7E0` réordonne les entrées. Compter l’un de ces appels mélangerait des opérations différentes. Mesurer un changement d’étape, un doublon de paquet, un chargement de sauvegarde et un changement de module avant de choisir la source.

## Qualification

Sur l’original Steam 817494, `selftest`, `emu_log_export_test.py`, `emu_hud_test.py` et `emu_telemetry_test.py` passent. La télémétrie est vérifiée avec le journal et sans journal. L’émulation couvre l’absence de HUD, le masque de pause, les dialogues et terminaux, les changements de panneau, la fenêtre modale, les écritures courtes et la disparition des champs de l’état précédent. Capstone décode les 28 stubs du candidat complet. La restauration d’une copie ramène au SHA-256 d’origine.

Sur Fixe-RTX3080, observer le candidat sur copie lors d’une création complète puis d’une montée de niveau. Vérifier les libellés localisés, les boutons à budget épuisé, les bornes, le focus au clavier et à la manette et le texte de plusieurs alertes. Relever la cadence et l’ordre des écrans sous pause, pendant une transition et au retour au HUD. Valider aussi les ouvertures de conteneur, le journal de combat et la cohérence des OID face aux changements de module et de sauvegarde. Ces contrôles restent à faire en jeu.
