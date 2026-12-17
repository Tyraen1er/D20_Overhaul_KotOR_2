# Menace critique et OnDamaged dans KotOR II Steam Aspyr

> **Archive.** La refonte des critiques et des attaques a été annulée le 14 décembre 2026.

## Binaire et méthode

Steam Aspyr Remaster Windows, AppID `208580`, build Steam local `817494`, version fichier `1.0.2`, PE32 x86, ImageBase `0x00400000`, horodatage PE `2015-09-23 19:41:17 UTC`. La copie temporaire en lecture seule vient du backup `swkotor2.exe.orig` (6 588 416 octets, SHA-256 `7751F7D8B06C63A21EACBEF6E5DED6CB4F497FA960CCA6A6CF645552701DC04F`). L’exécutable installé avec les modules de journal a une empreinte distincte `37F02D1277AE15EE6AA9D33C23183E06057027AA2AD8878C2D0FA20D4866CD7E`.

Désassemblage Capstone, références aux chaînes et aux tables de saut, puis émulation Unicorn de 16 cas de la routine native, sur l’image de la copie en mémoire. L’émulation fixe les jets, l’équipement, le bonus d’attaque et la défense et neutralise la parade et l’immunité. Les adresses du rapport sont des VA. Dans ce build, pour les adresses citées de `.text`, l’offset fichier vaut `VA − 0x400C00`.

## Menace, confirmation et dégâts

Le chargeur lit `critthreat` à `0x006D5CB0` et stocke son octet à `baseItem+0x1E` à `0x006D5D17` (offset fichier `0x002D5117`, octets `88 51 1E`). Il stocke séparément `crithitmult` à `baseItem+0x1F` à `0x006D5D81`. Le lecteur 2DA `0x0071BCF0` restitue l’entier zéro et le chargeur le copie tel quel.

La routine serveur `0x006E0B10` récupère le résultat de la frappe en cours dans le round, jette le d20, traite la parade et évalue la touche. Le 1 naturel rate à `0x006E0D3F`. Le 20 naturel passe le test de touche même si le total est inférieur à la défense et pose le drapeau de touche automatique `frappe+0xD8` (`0x006E0D61` à `0x006E0D74`). Sur le chemin ordinaire, ce drapeau est indépendant du résultat `frappe+0x5C`. Sur un 20 sans menace, ce résultat vaut **1** (touche), avec le drapeau automatique actif. Le code **3** a notamment son propre chemin de touche forcée à `0x006E0CA1`.

### Seuil de menace

`0x006E0DA0` appelle `0x006AFA60`, qui sélectionne l’objet d’attaque, récupère sa ligne via `0x006D5200` et lit la largeur de base `W` à `0x006AFB71`. Le type de l’arme principale détermine si une frappe secondaire sélectionne la main gauche ou conserve l’arme principale à deux lames. La fonction renvoie `21 − W × (1 + acéré + rang)` à `0x006AFC54`. `acéré` vaut 1 si la recherche de la propriété 28 réussit (`0x006AFB87` à `0x006AFB9F`). Le rang vaut 1, 2 ou 3 pour la manœuvre effectivement enregistrée dans `frappe+0x64`. La table à `0x006AFC64` associe Coup critique aux dons 8/19/81 et Tir de sniper aux dons 31/20/77. En attaque ordinaire le rang vaut 0. Acéré et le rang ajoutent chacun des multiples de la largeur **de base**. Avec `W = 0`, le seuil de cette fonction reste 21 dans chaque combinaison.

| Cas | Stade et effet | Ancre |
|---|---|---|
| Soresu, forme III (260) | Ajoute 1 au seuil seulement s’il est inférieur à 20. Un seuil de 21 reste 21. | `0x006E0DB4`–`0x006E0DD5` |
| Ataru, forme IV (261) | Retire 1 au seuil s’il est supérieur à 1. **21 devient 20**. | `0x006E0DE6`–`0x006E0E07` |
| Juyo, forme VII (264) | Ajoute 4 au total de confirmation, après l’entrée en menace. | `0x006E0E5C`–`0x006E0E77` |
| Shien, forme V (262) | Ajoute 1 au multiplicateur de dégâts utilisé si le critique est confirmé. | `0x006AFE5B`–`0x006AFE6A` |

Ces branches de forme appellent `0x005763E0`, qui exige un sabre principal de type 8, 9 ou 10 (`0x00615C99`–`0x00615CAB`). Le test final est `d20 initial >= seuil effectif` à `0x006E0E19` (fichier `0x002E0219`, octets `3B 55 C8 0F 8C 73 01 00 00`). Le chemin du 20 naturel arrive à cette même comparaison. Au seuil effectif 21, le moteur saute le jet de confirmation et conserve une touche simple.

**Mains nues.** La même routine de seuil retombe sur l’objet du slot des gants (`0x8`) à `0x006AFB2B` si la sélection de l’arme échoue. Elle prend sa ligne 2DA si l’objet existe. En l’absence d’arme et de gants, `0x006AFB3E` impose une largeur de base de **1**, soit un seuil de 20 en attaque normale. La ligne vanilla et TSLRCM `45 Gauntlets` a une cellule de menace vide. Le lecteur du 2DA binaire initialise l’entier à 0 avant la conversion à `0x0071BD81`, et le chargeur conserve cet octet. Avec cette ligne et ce chemin, les gants donnent le seuil de base 21. La routine du multiplicateur part séparément de ×2 à `0x006AFCD9` en l’absence d’arme sélectionnée. L’émulation vérifie le chemin sans gants et le chemin avec un objet du slot des gants de largeur 0.

### Confirmation et application du multiplicateur

Si une touche franchit le seuil, `0x006E0E39` tire un second d20. La comparaison `second d20 + bonus d’attaque (+4 sous Juyo) >= défense` à `0x006E0E80` ne comporte pas d’exception de 1 ou de 20 naturel. En cas de succès, la routine teste aussi l’immunité critique (type 31, `0x006E0EDC`). Seul le chemin sans cette immunité écrit **2** dans `frappe+0x5C` à `0x006E0F74` (fichier `0x002E0374`, octets `C6 41 5C 02`). Une confirmation ratée ou une immunité laisse une touche simple.

Le multiplicateur suit `0x006AFCD0` et lit `crithitmult` à `0x006AFDBA`. Chaque rang d’Attaque en puissance ou de Décharge (28/17/83 et 29/18/82) ajoute 1 à `0x006AFE28`. Shien peut ajouter 1 à `0x006AFE64`. Le calcul des dés de dégâts d’arme teste le résultat 2 à `0x00582C66` et répète le jet de dés selon le multiplicateur à `0x00582CDB`. Un multiplicateur effectif **×1** donne un seul jet pour ces dés, tout en conservant le résultat critique 2. `critthreat = 0` agit en amont sur la menace. Les dégâts secondaires suivent leurs propres calculs.

Le [relevé de Mod-Moteur](../../Mod-Moteur/content/test_critiques_natifs/protocole.md) concorde avec le chemin ordinaire. Le 20 du pistolet touche automatiquement sans confirmation, et le 19 de la vibrolame Acérée ne menace pas. Les lignes réexportées au chargement sont exclues. L’émulation couvre aussi le 20 avec Acéré et les manœuvres, ainsi que le 20 sous Ataru qui confirme avec un multiplicateur effectif de 1.

## Action 725 et événement de dégâts

| Étape | Lecture du binaire |
|---|---|
| Résultat natif | `0x006E0B69` sélectionne la fiche de la frappe courante par index dans le round. `0x006E0F74` écrit 2 dans l’octet `frappe+0x5C`. Ce résultat est disponible au calcul de dégâts. |
| Acheminement | `0x006E06EA` itère sur les fiches du round et `0x006E071A` transmet la fiche au gestionnaire d’événement. Les dégâts sont transmis par un effet distinct de type `0x26`, avec auteur et montants par type. Voir la copie des montants à `0x006E0835` et la mise en file à `0x006E089E`, puis l’application à `0x0056F089`. L’autre branche d’acheminement à `0x006DDB00` associe aussi des événements distincts à la fiche et aux effets (`0x006DDC11`, `0x006DE030`). |
| Application à la cible | Le type `0x26` est associé à `0x005959E0` par `0x00593AAB`. L’auteur de l’effet est écrit à `cible+0x184` à `0x00595D95`, et les montants sont écrits à `0x00595EE3`. `GetLastDamager` lit `cible+0x184` à `0x00681F14`. |
| Script de dégâts | `0x005966D0` exécute le slot 4 de la cible, chargé sous le nom `ScriptDamaged` à `0x005732D3`. Le wrapper vanilla `k_def_damage01.nss` lance `k_ai_master`. Celui-ci émet le signal utilisateur 1006 si `SW_FLAG_EVENT_ON_DAMAGED` est actif. [Script de la cible](../../../_reference/scripts/k_def_damage01.nss#L13) · [Émission du signal](../../../_reference/scripts/k_ai_master.nss#L360) |
| Action 725 | La table VM installe `725 × 4 = 0xB54` → `0x00681B80` à `0x006676F2` (fichier `0x00266AF2`). Le gestionnaire résout la créature passée en paramètre et renvoie le dword `attaquant+0x5A0` chargé à `0x00681BD5` (fichier `0x00280FD5`, octets `8B 91 A0 05 00 00`). Un objet sans créature résolue donne 0. La routine consulte uniquement ce dword. |

Le résultat **par frappe** est écrit avant l’application des dégâts et le callback. Pour le dword lu par l’action 725, aucune écriture directe ni copie depuis `frappe+0x5C` n’a été retrouvée sur les chemins examinés. La recherche des références au déplacement littéral `0x5A0` dans `.text` trouve ce lecteur, des références à des structures étrangères au combat et des coïncidences d’octets. La publication éventuelle via un accès indirect et la valeur typique du dword sur un objet réel restent à mesurer. Le champ `attaquant+0x594`, effectivement écrit à `0x006DF1D0`, reçoit le **don** de `frappe+0x64`. Il passe à `+0x598` à `0x0058F75E` et correspond à l’action 724.

`EffectDamage` construit aussi un effet de type `0x26` (`0x00673542`). `ApplyEffectToObject` peut l’appliquer via `0x0066D97A` et rejoindre le même callback avec la même créature comme source, suivant les conditions normales de notification. La source et les montants visibles dans le callback ne fournissent aucun identifiant de la fiche de combat correspondante. Le moteur conserve plusieurs fiches natives par round. L’action 725 ne prend ni cible, ni index de frappe, ni contexte d’événement.

**Conséquence pour Duel.** `GetLastAttackResult(GetLastDamager()) == ATTACK_RESULT_CRITICAL_HIT` ne permet pas de supprimer avec certitude le jet supplémentaire pour le critique natif de l’impact courant. Un éventuel 2 lu chez l’attaquant ne suffit pas à l’associer à cet impact, en particulier lors de frappes multiples ou de dégâts secondaires scriptés. La valeur concrète de l’action 725 sur une créature valide reste à vérifier en jeu. Les branches d’attaques à résultat imposé et les sélections d’armes naturelles de créatures n’ont pas été auditées intégralement.
