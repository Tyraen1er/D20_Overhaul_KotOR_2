# Méthodologie — Capacités Actives Droïdes & Console Tactique (`CONVERSATION_TYPE_COMPUTER`)

> Validé en jeu sur T3-M4 (10 passes de tests, hors combat et en plein combat). Complète [`architecture_odyssey_et_limites.md`](architecture_odyssey_et_limites.md) (§ 4).

## 1. Architecture hybride retenue

Sans patch binaire dans `swkotor2.exe` (qui bloque en dur les PF et le HUD Pouvoirs sur les droïdes même avec `spellcaster = 1`), la méthode fiable pour doter les droïdes (T3-M4, HK-47, G0-T0) de capacités actives avec pool de charges partagées repose sur **deux canaux complémentaires** :

1. **Capacités offensives → Peau invisible `INVENTORY_SLOT_CARMOUR` (`base_item = 84`)** :
   - Propriétés `Cast Spell` (`property_name = 10`, `usertype = 4`, `category = 0x8000`, `hostilesetting = 1`, `range = M`, `exclusion = 0x00`, `iprp_chargecost` `5` = `2_Charges/Use`, `6` = `1_Charge/Use`).
   - Apparaissent nativement dans le **2e slot au-dessus d'un ennemi** (à côté du Bras électrique / armes droïde) sans consommer aucun emplacement d'équipement visible.
   - Pool de charges géré par variantes `.uti` (`charges = 1..N`) échangées hors combat dans `INVENTORY_SLOT_CARMOUR` via `ActionEquipItem(oNew, INVENTORY_SLOT_CARMOUR, TRUE)`.
   - Suppression silencieuse de l'ancienne peau : **`DestroyObject(oCur, 0.0, TRUE, 0.0, 1)`** (`nHideFeedback = 1` élimine toute notification « Objet perdu »).

2. **Capacités non hostiles (Soins, Buffs, Boucliers, Séquences de commande) → Console Tactique (`CONVERSATION_TYPE_COMPUTER`)** :
   - **Déclencheur** : propriété `Cast Spell` (`usertype = 4`, `category = 0x1808`, `itemtargeting = 1`, `cost_value = 13` = `Unlimited_Use`) sur un objet `Droid_Shield` (`base_item = 75`, équipé en `INVENTORY_SLOT_BELT`).
   - **Attention** : le slot HUD Bouclier ne lit que la **1re** propriété `Cast Spell` (pas de défilement) ; si le droïde conserve un bouclier déflecteur, son activation peut être intégrée comme option dans la Console Tactique.
   - **Ouverture** : l'`impactscript` crée un placeable terminal invisible (`appearance_id = 54`, `useable = False`, `plot = True`, `min1_hp = True`, `Conversation = <dlg>`) à `GetLocation(oCaster)`, fixe le token `<CUSTOM9020>` (charges restantes), puis ouvre le dialogue :
     ```nwscript
     object oLead = GetPartyMemberByIndex(0);
     if (!GetIsObjectValid(oLead)) oLead = oCaster;
     object oTerm = CreateObject(OBJECT_TYPE_PLACEABLE, "ov_t3_term", GetLocation(oCaster), FALSE);
     if (GetIsObjectValid(oTerm))
     {
         AssignCommand(oTerm, DelayCommand(0.05, ActionStartConversation(oLead, "", FALSE, CONVERSATION_TYPE_COMPUTER, TRUE)));
         DelayCommand(30.0, DestroyObject(oTerm, 0.0, TRUE, 0.0, 1));
     }
     ```
   - **Comportement validé en jeu** : fonctionne **hors combat ET en plein combat**, met le jeu en pause, aucune caméra cinématique, choix directs numérotés (`1..N`, clic ou clavier), et supporte nativement des **séquences multi-étapes** (ex. mini-jeux de codes de commande `1-3-4-5` avec nœuds d'échec/fallback).
   - **Nettoyage** : `EndConversation` et `EndConverAbort` pointent vers un script qui détruit le terminal invisible (`DestroyObject(oTerm, 0.0, TRUE, 0.0, 1)`).

## 2. Pool de charges partagées, choix au level-up & synchronisation

- **Choix au level-up** : via l'onglet **Dons** (`feat.2da`, colonnes `drx_list` / `drc_list` / `hk47` / `g0t0`).
  - *Pouvoirs non hostiles* : débloqués dynamiquement dans la Console Tactique par `GetHasFeat(OV_DROID_*, oDroid)` dans les `StartingConditional()` (aucune limite de nombre, zéro `.uti` supplémentaire).
  - *Pouvoirs offensifs* : `k_hen_heartbt01` équipe la peau `INVENTORY_SLOT_CARMOUR` correspondant au masque de dons offensifs possédés × charges restantes (très léger tant que ≤ 3 pouvoirs offensifs par droïde, car $2^k \times N_{\text{charges}}$ mini-`.uti`).
- **Stockage & synchronisation bidirectionnelle** : unique variable `LocalNumber(oDroid, <slot>)` (plage sûre `12..28`) partagée entre les deux canaux :
  - *Tir offensif (`impactscript`)* → décrémente `LocalNumber` (la Console Tactique lit aussitôt la nouvelle valeur).
  - *Sous-programme Console Tactique* → décrémente `LocalNumber` **et** rééquipe silencieusement la peau `CARMOUR` au nouveau niveau de charges (`nHideFeedback = 1`).
- **Affichage dans le terminal** : `SetCustomToken(9020, IntToString(nBat))` avant `ActionStartConversation`, lu par `<CUSTOM9020>` dans l'en-tête du `.dlg`.
- **Filtrage par coût** : conditionnels `StartingConditional()` sur les liens `RepliesList` (ex. `GetLocalNumber(oDroid, <slot>) >= 2` pour masquer une capacité coûtant 2 charges si insuffisant).
- **Régénération `+1 / round (6 s)` hors combat** : dans `k_hen_heartbt01.ncs`, vérifier `!GetIsInCombat(oDroid)` sous garde-fou strict **`if (OBJECT_SELF == GetPartyMemberByIndex(0))`** (garantit exactement 1 tick toutes les 6 s, sans multiplication par le nombre de compagnons).

## 3. Pièges critiques du `.dlg` Terminal (`CONVERSATION_TYPE_COMPUTER`)

Chaque piège ci-dessous provoque un **écran terminal vide bloquant** (Alt+F4 obligatoire) s'il n'est pas respecté :

1. **`GFFList._structs.append(...)` obligatoire dans `pykotor`** : ne jamais appeler `GFFList.append(struct)`, qui ignore le struct passé et insère un struct vide.
2. **`Delay = 0` obligatoire** sur les nœuds `EntryList` et `ReplyList` d'un dialogue `COMPUTER` (ne pas laisser `4294967295` / `0xFFFFFFFF`, qui bloque en attente d'un fichier audio).
3. **`VO_ID = ""`** sur la racine du `.dlg` (ne pas hériter `"benc99"` de `000_medstation.dlg`).
4. **Vrais StrRefs `dialog.tlk`** (`LocalizedString(strref)`) sur les `Text` de `EntryList` et `ReplyList` (les sous-chaînes embarquées `stringref = -1` échouent sur un terminal appelé sur T3-M4).
5. **Cloner un `.dlg` terminal validé** (`ov_gam_conv.dlg` ou `000_medstation.dlg`) et passer `""` en 2e argument d'`ActionStartConversation` (le `.utp` porte le resref du `.dlg`, comme `a_compdlg.nss`).
6. **Cache RAM de KotOR 2** : tout `.dlg` modifié dans `Override/` exige un **redémarrage complet** de `swkotor2.exe` pour être relu.

## 4. Retours visuels & couleurs

- **Couleurs dans le terminal** : pas de balises inline dans `dialog.tlk` ; la couleur globale est dans `computer_p.gui` (partagé par tous les terminaux du jeu) ; `ComputerType = 1` dans le `.dlg` bascule vers le thème terminal alternatif monochrome.
- **Feedback non bloquant en combat** : `BarkString(oCreature, nStrRef)` avec `<CUSTOM...>` fonctionne en KotOR 2 (contrairement à `FloatingTextStringOnCreature` qui est no-op), mais la bulle est assez large.
