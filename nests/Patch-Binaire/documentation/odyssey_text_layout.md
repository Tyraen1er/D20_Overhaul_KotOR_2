# Rendu texte d'Odyssey et contrôles du HUD — notes de rétro-ingénierie

À lire dès qu'on touche à la géométrie, aux couleurs ou aux contrôles du mini-journal HUD
(`combat_log_hud`). Tout est vérifié par désassemblage Capstone de `swkotor2.exe.orig`
(Steam Aspyr `1.0.2`) et par mesures sur captures 2560×1600, sauf mentions contraires.

## 1. Chaîne de rendu d'un `CGuiLabel`

- `CGuiLabel` = objet de `0x148` o : `+0x04` Rect `{left, top, width, height}` (unités = pixels
  réels), `+0x48` drapeaux (bit 1 = visible), `+0x60` primitive cadre/fond, `+0xD8` objet de
  rendu texte, `+0xF0` `CGuiText`. Constructeur `0x419740`.
- Objet de rendu texte **embarqué** à `label+0xD8` (le rendu fait `add ecx, 0xd8`, ce n'est pas un
  pointeur ; ctor `0x4171A0`) : `+0x04` Rect, `+0x0C` largeur, `+0x10` hauteur,
  **`+0x14` sprite de texte = champ direct `[label+0xEC]`**, `+0x18` = le `CGuiText`
  (`label+0xF0`). Le ctor appelle `0x417070(cguitext, this)` qui pose `[CGuiText+0x50] = this`
  (`0x417089`) et **crée déjà un sprite** (texte vide, Rect 0×0 jusqu'au premier rendu).
- `CGuiText` (`label+0xF0`) : `+0x00` `CExoString`, `+0x1C` couleur RGB, `+0x38` alignement
  (`& 0x3F`), `+0x3C` `CResRef` police, `+0x50` propriétaire. API : `SetText` `0x416E30` (pose le
  texte dans le sprite puis **recalcule sa mise en page de façon synchrone** si le sprite et son
  Rect sont non nuls), `SetFont` `0x416DE0` (copie le resref puis charge la police), `SetAlignment`
  `0x416FA0`, `SetColor` `0x417010`. Toutes `__thiscall`, `ret 4`.
- Rendu du label (fonction finissant en `0x419B25`) : `0x417340(label+0xD8, &rect, label+0xF0, 1.0)`
  **libère et recrée le sprite à chaque image** avec le Rect courant. Ce Rect est l'**intersection**
  (`0x40E360`) de l'étendue et d'un Rect de découpage : pas de marge de bordure, mais il peut être
  un peu plus étroit que l'étendue ; deux labels de même étendue ont même largeur de coupe et même
  origine de texte.
- Sprite de texte (classe vtable `0x98C0CC`, ctor `0x479CA0`, tailles 0x60) : `+0x54` échelle,
  `+0x5A` alignement (byte), **`+0x48` tableau `int lens[]`** (longueur de chaque ligne mise en
  page ; négatif = coupure sur trait d'union), **`+0x4C` nombre de lignes**. Mise en page
  `0x47AF30` (vtable[19]) : coupe aux espaces / traits d'union quand la largeur cumulée dépasse le
  Rect, les lignes vides comptent, un `\n` final ne crée pas de ligne, plafond 100 lignes.
  Rendu `0x47B500` (vtable[31]).

## 2. Ancrage vertical du texte (alignement `& 0x38`)

- `0x08` = haut : la première ligne part de `rect.top`. Les lignes dont le haut dépasse
  `rect.bottom` ne sont **pas dessinées** (coupure propre, pas de débordement).
- `0x20` = bas : le moteur ancre un bloc de `N × fontheight×100×échelle` px sur `rect.bottom`, mais
  dessine avec un pas réel plus grand et un décalage de glyphe → **la dernière ligne pend toujours
  sous le cadre**. Mesuré (alignement `0x21`, police `ov_hudfont`, 2560×1600) :
  `haut du premier glyphe = bas_du_cadre − N×23 + 15`, pas `24.0` px → dernier glyphe à
  `bas_du_cadre + N − 9`. C'est la cause du « grand vide en haut + débordement en bas » ; aucun
  réglage de `top`/`height` ne peut la corriger.
- `0x10` = milieu : centre `N×23` px dans la hauteur (asymétrique du même fait).

Retenu : **alignement haut-gauche (`0x09`) sur les deux couches**, hauteur du cadre ajustée à
`24·N + 16` px (à 1600 p), exprimée en fraction de `screen_h` (`[pInGame+0x10]`).

## 3. Géométrie mesurée (2560×1600, `ov_hudfont`)

| grandeur | valeur | fraction de `screen_h` |
|---|---|---|
| pas de ligne | 24.0 px | 3/200 |
| haut de capitale sous le haut du Rect | 15 px | — |
| descendantes / accents sous la ligne | 12 px | — |
| avance d'un caractère | `(lr.u − ul.u)×256×1,414 + 0,25` px | — |

L'échelle texte `+0x54` vaut ≈1,414 en X ; l'ancre bas utilise 23 px par ligne (= 0,115×100×2).
Le mécanisme exact de l'échelle n'est pas élucidé : les constantes sont valides à 1600 p et
supposées proportionnelles à `screen_h` ailleurs (à recalibrer avec `content/measure_hud.py`).

## 4. Contrôles du HUD utilisés (`CSWGuiInGame`)

| offset | nom GUI | rôle vanilla | usage patch |
|---|---|---|---|
| `+0x596C` | `LBL_MAPBORDER` | cadre minimap (Rect en `+0x04`) | ancrage du cadre |
| `+0x6F54` | `LBL_CMBTMODEMSG` | texte dynamique du bandeau du haut (« Se met à portée de combat ») | **non utilisé** |
| `+0x709C` | `LBL_CMBTMSGBG` | togglé visible/caché avec le bandeau, aucun fond visible | **couche arrière** (blanc, assombrie par le fond du cadre) |
| `+0x71E4` | (sans nom, texte statique StrRef 48972 « Mode combat activé ») | bandeau « combat actif », style cloné de `+0x6F54` à l'init | **cadre + couche avant** (cyan) |

- Les quatre sont des `CGuiLabel` embarqués (même ctor). Leurs membres ne sont référencés que par
  l'init (`0x747210`), le destructeur (`0x74AD90`) et des bascules de visibilité : `0x752E10`
  (combat actif : montre `+0x709C`/`+0x71E4`, cache `+0x6F54`), `0x752EA0` (inverse), `0x74E910`
  (masquage du HUD à l'ouverture d'un menu : cache `+0x6F54` et `+0x709C`).
  **Rien dans vanilla n'écrit le texte ni l'étendue de `+0x709C` après l'init.**
- Ordre de dessin observé (captures tours 27–28) : `+0x709C` et `+0x6F54` sont dessinés
  **avant** le fond translucide de `+0x71E4`, le texte propre de `+0x71E4` **après**. Un texte
  posé sur `+0x709C` dans le Rect de `+0x71E4` ressort donc assombri (≈70 %).
- `+0x6F54` est repris par le moteur pour ses messages de combat : ne pas l'utiliser comme couche.
- Le hook par frame est sur `CSWGuiInGame::Update(float)` `0x74C320` (vtable, aucun appelant
  direct) : on peut y appeler `SetText`/`SetExtent`.

## 5. Fichier police `Override/ov_hudfontb.tpc`

Format `.fnt` binaire de KotOR II (pas un TPC) : en-tête, texture, puis une section texte :
`numchars 256`, `fontheight`, `baselineheight`, `texturewidth 2.56`, `spacingR`, `spacingB`,
`caretindent`, `upperleftcoords 256` (u0 v0 0 par caractère), `lowerrightcoords 256` (u1 v1 0).
Parseur TXI des polices `0x424F60` : `+4 fontheight`, `+8 baselineheight`, `+0xC texturewidth`,
`+0x10 spacingR`, `+0x14 caretindent`, `+0x18` table upperleft, `+0x24` table lowerright.
Le build Aspyr force un suffixe `b` au resref (`0x413CE0`) : `ov_hudfont` → `ov_hudfontb`.
`ov_hudfont` = `dialogfont10x10b` avec `fontheight`/`baselineheight` 0.160 → 0.115.

## 6. Tester sans lancer le jeu

- `content/emu_hud_test.py` : émule (Unicorn) les stubs `combat_log_hud` générés avec de faux
  objets moteur et une reproduction de la mise en page `0x47AF30`, sur les vraies lignes de
  `combat_log.txt`. Vérifie F/D contre une référence Python, le Rect, les drapeaux, le fondu, et
  les débordements de tampons.
- `content/measure_hud.py` : mesure sur une capture (Pillow) le cadre rouge, les lignes de texte
  (pas, haut/bas) et les écarts haut/bas. Servira à recalibrer le §3 si la résolution change.
- Dépendances hors `.venv` : `unicorn`, `pillow` (ou `K2_PYLIBS=<dossier>` pointant vers un
  `pip --target`).
