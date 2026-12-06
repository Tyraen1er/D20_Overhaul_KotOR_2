# Audit code — Refonte Droïdes (T3-M4, G0-T0, HK-47)

> Date : 2026-12-03 · Auteur : `Mod-Moteur` · Périmètre : working tree non commité (diffs `git` + `tools/build_droid_scripts.py` nouveau).
> Références : `nests/Equilibrage/content/spec_refonte_droides_2026-12-03.md` (spec validée) et `nests/Rédacteur-en-chef/content/textes_refonte_droides.md` (textes livrés).

## Méthode

- Lecture intégrale de `tools/build_droid_scripts.py` (1159 l.) et des diffs de `build_scripts.py` (+199), `build_items.py` (+386), `build_overhaul.py` (+330), `verify_overhaul.py` (+134).
- Croisement avec le cœur préexistant (`Ov_OnDamageHook`, `Ov_RefreshPassives`, `Ov_PartyTick6s`, `Ov_GetActiveCaracTree`, Écho des Liens, Peste) et avec `nwscript.nss` / scripts vanilla de `_reference/scripts/`.
- Vérifications exécutées : `tools/verify_overhaul.py` → `262 PASSED, 0 FAILED` ; mapping bouclier → sort relu depuis `chitin.key` ; comparaison champ à champ des 3 `.utc` générés vs vanilla.

## Verdict

Le **socle** (`.2da`, `.utc`, `dialog.tlk`, `.dlg`, peaux `ov_dh_*`, sorts `spells.2da`, dons uniques, auras, CA/immunité G0-T0) est **conforme à la spec** et passe la suite. La **couche scripts** (économie de charges + 9 capacités) contient en revanche **7 défauts bloquants** qui invalideront les tests en jeu : ils viennent presque tous d'une même racine, la **réutilisation de slots `LocalNumber` déjà pris par le cœur du mod** sur les mêmes objets, et du **propriétaire des `DelayCommand`** des scripts de la Console.

Légende : **B** = bloquant, **I** = important, **M** = mineur. `DS` = `tools/build_droid_scripts.py`, `BS` = `tools/build_scripts.py`, `BI` = `tools/build_items.py`, `BO` = `tools/build_overhaul.py`.

## 1. Bloquants

### B1 — Slot `LocalNumber 18` du droïde : hash de zone vs Spectre de la Force

- **Écrit** par la refonte : `Ov_DroidTick6s` stocke le hash de zone (`1..240`) dans `LocalNumber(oDroid, 18)` (DS L582, L599).
- **Lu** par le cœur sans garde : `if (GetLocalNumber(oTarget, 18) > 0) nTotalDodge += 25;` (BS L945, appliqué en `EffectMissChance`, BS L1110) et `int bSpectreKillCrit = (GetLocalNumber(oAtk, 18) >= 2);` (BS L1435).
- **Effets** : (a) chaque droïde a **+25 % d'esquive permanente** ; (b) la 1re attaque de chaque droïde après chaque heartbeat est un **critique garanti** (dégâts ×2, VFX poussée de Force) ; (c) ce critique écrit `18 = 1` (BS L1440), ce que le heartbeat interprète comme un **changement de zone** → **recharge complète des charges toutes les 6 s en combat** (DS L597–603), ce qui vide la règle « 0 régénération en combat » de son sens.

### B2 — Slot `LocalNumber 22` du droïde : tiers des capacités 5–8 vs garde-fou Spé Carac

- `Ov_DroidSetCapTier` compacte les tiers des caps 5–8 (4 × 2 bits) dans `LocalNumber(oD, 22)` (DS L124–129).
- `Ov_GetActiveCaracTree` renvoie ce slot tel quel s'il est > 0 (BS L351–352), et `Ov_RefreshPassives` applique les branches `nTree == N` **sans vérifier le don** pour le palier I (BS L844–895, effet à L1235–1239).
- **Effets** (dès qu'un droïde apprend *Ancre* ou *Surcharge Optique*) : valeur 1 → +1 FOR ; 2 → +1 DEX et attaque de mêlée sur DEX ; 3 (Ancre III) → +1 CON et **RD énergie +7/+8** (`(CON+1)/2`) ; 4 → +1 INT ; 5 → +1 SAG et +SAG à l'attaque ; 6 → +1 CHA. Le hook de dégâts utilise aussi `nTree == 2` sans vérif (BS L1422).

### B3 — Slot `LocalNumber 23` du PJ : index de droïde actif vs Écho des Liens

- Écrit par `ov_drd_menu` (DS L666) et `ov_drd_lvl_chk` (DS L842) avec l'index `0..2` du droïde.
- Le cœur utilise `LocalNumber(oPC, 23)` pour le **tier d'Écho des Liens** : écrit au lancer (BS L3263), remis à 0 à expiration (BS L2579), lu en `> 0` (miroir des buffs, BS L3398), `== 1` (1 allié, BS L2545), `>= 3` (soins partagés, BS L1832, L2679).
- **Effets** : (a) ouvrir la Console avec un droïde en 2e ou 3e position écrit `1` ou `2` → le PJ **obtient le miroir de buffs d'Écho sans avoir le don** (permanent, tant que rien ne réécrit le slot) ; (b) un PJ avec Écho III se fait **rétrograder** à I ou II dès qu'il ouvre la Console ; (c) dans le hook de dégâts, `nBalTier = GetLocalNumber(oVictim, 23)` (BS L1503) est lu **pour toute victime, le PJ compris** : Écho II ou « droïde en 3e position » = Balise II sur le PJ (pénétration RD de `1 + Niv/5` contre lui), Écho III = Balise III (**+1 plage de critique pour les ennemis**) ; (d) à la mort du PJ avec Écho III, `Ov_OnDeathHook` remet le slot à 0 et colle une Balise III sur l'ennemi le plus proche (BS L1713–1720).

### B4 — Slot `LocalNumber 26` : capacité sélectionnée (PJ) et marqueur Peste (ennemis)

- `ov_drd_s{cap}` écrit la capacité choisie dans `LocalNumber(oPC, 26)` et **ne le remet jamais à 0** (DS L876–880). Le hook lit `nCutPen = (GetLocalNumber(oVictim, 26) == 1) ? 4 : 0` (BS L1506) pour toute victime : après avoir installé *Impulsion IEM*, le PJ est traité comme **débuffé par Rayon III (−4 RD)** → chaque coup ennemi lui inflige jusqu'à +2/+4 dégâts universels s'il porte une armure moyenne/lourde (plafond `nEstRD`).
- Côté ennemis, `26 = 1` est le **marqueur de Lenteur/Affliction/Peste** (BS L2842, remis à 0 en L2611/L2626, testé en L2597 pour la propagation). Une cible sous Peste est donc traitée comme « −4 RD » ; inversement un ennemi marqué par Rayon III est **exclu de la propagation de Peste**, et `Ov_DroidClearCutDebuff` efface le marqueur Peste à l'insu du pouvoir.

### B5 — Les `DelayCommand` de la Console appartiennent au terminal, détruit à la fermeture

- Les scripts d'action d'un nœud de dialogue s'exécutent avec `OBJECT_SELF` = le placeable propriétaire (confirmé par `a_compdlg.nss`, `a_destroy_self.nss`). Les capacités 3, 4 et 8 sont déclenchées depuis `ov_drd_conv.dlg`, donc `ov_drd_u3/u4/u8` tournent **sur `ov_drd_term`**, détruit dès la fin du dialogue (`EndConversation = ov_drd_end`).
- Une commande différée appartient à l'objet qui l'a programmée : elle est **perdue si l'objet est détruit**. Conséquences :
  - *Nanobots* I–III : `DelayCommand(3.0, Ov_DroidNanobotTick(...))` (DS L435) → **1 impulsion sur 4** ;
  - *Tourelle* I–III : `DelayCommand(3.0, Ov_DroidTurretTick(...))` (DS L466) → **1 salve unique**, la tourelle n'est **jamais détruite** (`DestroyObject` en fin de chaîne, DS L491) et l'explosion T3 n'a **jamais lieu** ;
  - *Dôme III* : `DelayCommand(fDur, Ov_DroidClearDomeReflect(oPM))` (DS L1132) → le `LocalBoolean 26` n'est **jamais remis à FALSE** → **renvoi 25 % permanent** sur chaque allié soigné une fois par un Dôme III.
- Les scripts hostiles (`u1/u2/u5/u6/u7/u9`, `OBJECT_SELF` = droïde) et les petits scripts qui utilisent `AssignCommand(oD, DelayCommand(...))` (`a_shld`, `a_lvl`, `lconf`) ne sont **pas** concernés.

### B6 — Boucles de récursion possibles dans `Ov_OnDamageHook`

- Le hook s'exécute pour **toute créature touchée** (`k_def_damage01` et `k_hen_damage01`, BS L1779–1780). Trois blocs de la refonte **réappliquent des dégâts scriptés depuis le hook de la victime** sur une condition qui reste vraie au retour :
  - pénétration RD Balise/Rayon : `nWantPen > 0` (BS L1508–1531) — condition **déterministe** ;
  - dés d'Attaque sournoise de Surcharge Optique : `LocalBoolean 27` (BS L1487–1499) — déterministe tant que le flag est levé ;
  - renvoi Dôme III : `LocalBoolean 26` (BS L1477–1483), avec un plancher `nRefl ≥ 1` qui n'atteint jamais 0.
- **Si** le moteur signale `OnDamaged (1006)` pour des dégâts appliqués par `EffectDamage` (comportement NWN, très probable sur Odyssey), chaque réentrée redéclenche le bloc : les deux premiers donnent une **boucle infinie jusqu'à la mort de la cible** (mort instantanée de tout ennemi à RD dès Balise II+, et de toute cible sous Surcharge Optique dès qu'un porteur d'Attaque sournoise touche), le troisième un **ping-pong allié ↔ allié** (tir ami) jusqu'à la mort de l'un des deux.
- Le cœur préexistant a le même motif (critique simulé) mais **probabiliste** (p = plage/20), donc borné en espérance : il ne prouvait rien. **À trancher avant tout test d'équilibrage** (question moteur posée à `Patch-Binaire`, testable par émulation).

### B7 — Transfert automatique de la Balise III : point de vue inversé

- `Ov_OnDeathHook` appelle `Ov_DroidFindEnemy(oDead, 18.0)` (BS L1716) : la recherche est faite **du point de vue de l'ennemi mort**, donc `GetIsEnemy(x, oDead)` est vrai pour **les membres du groupe** (sa cible d'attaque en premier, sinon la créature vivante la plus proche). La Balise III (−4 CA 18 s + slot `23 = 3` → +1 critique et pénétration RD **contre le groupe**) saute donc sur **un allié** à chaque mort d'une cible marquée.

## 2. Importants

- **I1 — Multiplication des chaînes de réessai** : `ov_drd_lvl_chk` se re-programme toutes les 0,5 s (écran ouvert) ou 1 s (dialogue actif) (DS L831–840) sans garde, tandis que le heartbeat en lance une nouvelle toutes les 6 s. Pendant un écran de niveau, N chaînes s'accumulent et tireront toutes à la fermeture (créations/destructions de terminaux en rafale). Fonctionnel mais coûteux et fragile.
- **I2 — Tourelle : écart à la spec** : `ov_drd_turret` est cloné de `ov_gam_term` (lui-même cloné de `plc_invis`, BI L927) → **invisible**, `plot = False` mais sans PV/CA ni apparence → **indestructible et non ciblable** (spec : PV `20+5×Niv`, CA `12+Niv/2`, « explose à destruction »). Les salves T2/T3 utilisent une **sphère** de 12 m, pas un **cône 60°** (DS L449).
- **I3 — Surcharge Optique** : « perd son DEX à la CA » applique `EffectACDecrease(mod DEX brut)` sans tenir compte du plafond DEX de l'armure (DS L1030–1033) → sur-pénalise les cibles en armure lourde. Quand DEX ≤ 0 et T1, l'effet porteur est un vrai `EffectSkillDecrease(AWARENESS, 1)` (DS L1031).
- **I4 — Micro-régénération HK-47** : déclenchée par un **jet `d20` indépendant** sur la plage de base (BS L1545), pas par le critique effectivement infligé (critique simulé = autre jet sur `nExtraThreat` ; critique moteur indétectable). Ignore le +1 de plage de la Balise III.
- **I5 — Impulsion IEM** : le bonus « 50/75/100 % du bouclier brisé » est une **estimation** `40 + 3×Niv` (DS L314), pas la valeur restante réelle (non lisible en NWScript) ; la suppression retire **toute** `DAMAGE_RESISTANCE` temporaire (les RD permanentes du bundle `Ov_RefreshPassives` sont protégées par le filtre `TEMPORARY`).
- **I6 — Textes** : les 9 dons uniques et les 6 en-têtes de terminal dans `dialog.tlk` sont les **versions d'avant l'audit** de `Rédacteur-en-chef` (BO L716–758, L1339–1408 : anachronisme Taris/Péragus, spoiler G0-T0, anciennes formulations) — cf. `inbox.md`. Les écrans **« charges insuffisantes »**, les **libellés de fermeture par droïde** et les **messages de confirmation d'installation** du livrable (§3, §4) ne sont **pas implémentés** (remplacés par un unique `[Déconnexion]` et une boucle).
- **I7 — Persistance de l'état des droïdes** : tout l'état (tiers, charges, points) vit dans des variables locales **de la créature**. À valider en jeu : survit-il à un **échange de groupe** (re-création du compagnon par le roster) et à un **chargement de sauvegarde** ? Sinon le bit d'initialisation retombe, les tiers sont remis à 0 et les points réattribués.
- **I8 — Dépendances de build** : `build_overhaul.py` lit `nests/Rédacteur-en-chef/content/textes_refonte_droides.md` (BO L1416, `assert`) — une entrée de build hors de `csv/` ; et s'appuie sur `_reference/2da/effecticon_tslrcm.2da` et `_reference/2da/skills_tslrcm.2da` **non suivis par git** → build cassé sur un clone propre.

## 3. Mineurs

- `SendMessageToPC` de débogage dans `Ov_DroidSpendCharge` (DS L235) et `ov_drd_lconf` (DS L802).
- Jeton `<CUSTOM9022>` utilisé pour le nom du droïde (`ov_drd_menu`, DS L671) **et** pour les points de module (`ov_drd_lvl_chk`, DS L843).
- `Ov_DroidSyncOffHide` (DS L200–225) et l'auto-équipement de la console (DS L586–593) **recréent un objet à chaque heartbeat** si l'équipement échoue (pas de test `GetItemPossessedBy`) ; le slot ceinture ne peut jamais rester vide.
- Hash de zone : collisions possibles (≈ 1/240 entre deux zones) → pas de recharge dans ce cas.
- *Rayon Découpeur* : non interrompu par étourdissement/chute (spec : « interrompu si stun/knockdown ») ; le droïde peut continuer à attaquer pendant la canalisation (immobilisation = vitesse −99).
- *Ancre* : `JumpToLocation(lC)` envoie tous les ennemis au même point.
- Terminal détruit après 30 s de jeu (DS L682, L854) : vérifier que l'horloge est bien figée pendant le long dialogue de mise à jour.
- `.utc` : les nouvelles stats ne s'appliquent qu'aux recrutements neufs (hypothèse : le roster conserve les caractéristiques d'un compagnon déjà créé).
- Les effets `EffectACDecrease` de Balise/Rayon ne sont pas `SupernaturalEffect` : ils ne se cumulent pas avec d'autres baisses de CA du même type (à confirmer).

## 4. Vérifié conforme

- Économie : coût 1 charge, réserves `3/4/5`, `2/3/4`, `1/2/3` aux paliers 1/8/16, `0` en combat hors micro-regen, `+1/15 s` hors combat (accumulateur 6 s), recharge sur transition (hors B1).
- Budgets Niv. 30 : 15 / 12 / 9 (`Ov_DroidExpectedPts`), paliers de tiers Niv. 1/8/15, `DD = 10 + Niv + INT (+1/2/3 T3-M4)`.
- Chiffrage des 27 tiers : formules de dés, durées, rayons, sauvegardes et paliers conformes (hors écarts I2/I3/I4/I5).
- Dons uniques : paliers 1/10/18 (T3, G0-T0) et 1/11/17 (HK-47), auras PJ, établi T3-M4, CA G0-T0 sur `max(INT, DEX)` plafonnée, immunité critique de groupe, Attaque sournoise `1d6/2d6/3d6` via `FEAT_SNEAK_ATTACK_*` (60..69, `59 + nSD` correct).
- `.utc` : exactement les 6 caractéristiques de la spec, **aucun champ perdu** ; pykotor ajoute 6–7 champs neutres (`Morale*` 0, `Portrait` vide, `Save*` 0, `WillNotRender` 0) et `PortraitId` est préservé.
- `.2da` : `classes` (`skillpointbase` 2/3), `skills` (`drx_class` 5/5, `drc_class` 3/5, `droidcanuse` 0), `baseitems` 66/67/68, `feat.2da` (Spé Carac et `MOD_ARMOR_*_1` réservées aux organiques, `CLASS_SKILL_DEMOLITIONS` masqué), `effecticon` 114..119, 6 sorts hostiles (`usertype 4`, `0x8000`, `hostilesetting 1`) et la console (`0x1808`).
- Boucliers : mapping `Ov_DroidGetShieldSpellId` relu depuis `chitin.key` — 7/7 exacts ; propriété console en 1re position.
- `.dlg` : 3/7 et 30/11 nœuds, `Delay = 0`, `VO_ID` vide, StrRefs réels, liens et conditionnels cohérents (2 étapes, `Retour` fonctionnel).
- Registre NWScript : `LocalBoolean` index 20–63, `LocalNumber` index 12–28 / valeur 0–255 (plages respectées).
