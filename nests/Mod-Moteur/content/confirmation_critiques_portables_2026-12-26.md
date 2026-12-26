# Confirmation des critiques portables

Cet audit décrit le moteur et le prototype au jet de contact avant D2. [Implémentation D2 et contrôles](implementation_d2_2026-12-26.md)

## Règle native

Sur Steam Windows Aspyr d’origine, `ResolveAttackRoll` calcule le bonus de la frappe (`0x6E0C12` → `0x6A93A0`) et la Défense face à l’attaquant (`0x6E0C5E` → `0x6A5110`, mode ordinaire). Il les réutilise à la confirmation. Le second d20 reçoit +4 avec Juyo et un sabre principal valide. Le total confirme s’il atteint la Défense. Les jets 1 et 20 ont leur valeur normale. Le moteur vérifie ensuite l’immunité critique. [Audit du verdict natif](../../Patch-Binaire/content/critique_natif_aspyr_2026-12-14.md#confirmation-et-application-du-multiplicateur)

Les instructions originales du bloc `0x6E0E50`–`0x6E0E89` ont été exécutées en mémoire pour les 20 faces de chaque cas. Le test fixe le bonus et la Défense en entrée et simule le résultat du contrôle de sabre. Il couvre le jet de confirmation après une menace acquise.

| Bonus d’Attaque | Défense | Forme et arme | Jet minimal | Confirmations |
|---:|---:|---|---:|---:|
| +24 | 34 | Sans Juyo | 10 | 55 % |
| +24 | 34 | Juyo et sabre principal | 6 | 75 % |
| +24 | 34 | Juyo sans sabre principal | 10 | 55 % |
| +15 | 36 | Sans Juyo | 21 | 0 % |
| +16 | 36 | Sans Juyo | 20 | 5 % |
| +35 | 36 | Sans Juyo | 1 | 100 % |

## Ce que les scripts peuvent lire

| Donnée | Accès et limite |
|---|---|
| Défense générique | L’action 116 `GetAC` appelle `0x57E530` à `0x679D76`. Elle inclut la CA naturelle (`0x57E818` → `0x6BAD60`), la DEX et les autres postes génériques. Le second argument est dépilé et ignoré. La Défense effective peut différer selon l’attaquant, notamment quand la cible perd sa DEX ou son esquive. |
| Arme et main | L’événement d’attaque choisit l’objet à partir du slot de la frappe et le publie sur l’attaquant. Lire `GetLastWeaponUsed` dès `OnAttacked` permet d’identifier la main pour deux armes distinctes. Une arme double peut produire deux frappes sous le même identifiant. Le slot d’origine et la clé qui relierait la notification d’attaque à ses dégâts restent internes. |
| Manœuvre | `GetLastAttackType` identifie certains cas sur la cible. `GetLastAttackMode` lit la catégorie stockée sur la cible (`0x56F812` écrit `+0x192`, `0x681ADC` le lit), sans restituer le don et le rang exacts. `GetLastCombatFeatUsed` lit un champ de round côté attaquant, qui peut rester périmé après une attaque ordinaire. Ces valeurs servent au diagnostic. |
| Bonus d’Attaque de la frappe | Le bonus interne utilise le slot et la fiche de la frappe. L’API donne les niveaux, les modificateurs de caractéristiques et les dons. `GetItemHasItemProperty` donne un booléen et les accesseurs d’effets n’exposent pas le montant d’un bonus d’Attaque. `GetLastAttackResult` lit un champ de résultat, sans total ni index de frappe. |
| Juyo | `IsFormActive(oAttacker, FORM_SABER_VII_JUYO)` et le sabre en main directrice permettent de calculer le +4. Le relever à `OnAttacked` avec l’arme permet de réduire le risque de lire une forme changée, sous la même réserve de rapprochement. |

[Événement et arme](../../Patch-Binaire/content/critique_affichage_et_impact_aspyr_2026-12-14.md#données-accessibles-à-mod-moteur-au-moment-du-combat) · [Données exportées à l’impact](../../Patch-Binaire/content/critique_natif_suivi_nwscript_2026-12-14.md#détection-dun-critique-confirmé-par-impact) · [Déclarations NWScript](../../../_reference/scripts/nwscript.nss#L2625)

## Écart du jet de contact avant D2

`TouchAttackMelee` et `TouchAttackRanged` calculent un bonus de contact (`0x671216` ou `0x671245`) et appellent la Défense face à l’attaquant avec le mode contact (`0x67127C`). Ce mode saute les contributions au bloc `0x6A53E6`–`0x6A5484`, dont la CA naturelle et celles d’armure et de bouclier de ce bloc. Le jet principal de contact rate sur 1 et touche sur 20. Sur 20, le contact peut faire son propre second jet, mais le prototype compte les deux résultats positifs comme une confirmation. Il ne reproduit ni la comparaison ni le +4 de Juyo du critique d’arme. Le chemin de contact passe aussi par la routine de parade de tirs.

Avec un bonus artificiellement identique de +24 et une cible à 34 CA dont 10 sautées en contact, le bloc de comparaison donne **95 % au contact contre 55 % à la confirmation native**. Hors parade de tirs, le bloc de contact donne aussi 5 % et 95 % aux deux extrêmes où la confirmation native donne 0 % et 100 %. Il s’agit d’une comparaison à bonus fixé. Le jeu peut calculer un autre bonus de contact pour la même frappe d’origine.

## Approximation proposée

Remplacer le jet de contact dans un prototype par `d20() + attaque_estimee + bonus_juyo >= GetAC(cible)`. La règle du dé, le seuil inclusif et la CA naturelle sont alors respectés en situation ordinaire. Mesurer l’approximation contre le **bonus d’Attaque et la Défense inscrits dans la ligne de la frappe** du journal. Contrôler les immunités et les critiques garantis par les chemins existants. La menace et les dégâts sortent du périmètre de cette mesure.

- Construire le bonus à partir de la progression de classe, de la caractéristique native, des contributions connues du mod et de la main identifiée. Les 17 classes renseignées dans le `classes.2da` généré utilisent `CLS_ATK_1`, à +1 par niveau de 1 à 50 dans la table locale. Partager les calculs des passifs connus. Quand Échanis ajoute déjà DEX − FOR au bonus d’Attaque, partir de la FOR en mêlée et ajouter ce delta une fois. Vérifier les cas de Finesse avant de retenir un calcul. Les valeurs d’équipement et les effets lus uniquement comme booléens ne doivent pas être imputés à un montant arbitraire.
- Mesurer d’abord l’attaque ordinaire avec une arme puis deux armes distinctes, et séparer les mains. Chaque point d’erreur sur l’écart Attaque − Défense déplace le taux de 5 points dans la zone non saturée. Isoler ensuite les manœuvres, l’arme double et les bonus contextuels avant d’élargir la couverture. Une lecture « dernier don utilisé » à elle seule ne suffit pas pour appliquer un correctif de manœuvre à une frappe.
- Pour comparer le prototype en jeu, un même journal suffit avec trois cas ciblés. Attaque ordinaire sur une cible à CA naturelle élevée, même cas sous Juyo avec sabre, puis alternance attaque ordinaire et manœuvre à deux armes. Relever les entrées natives et les entrées estimées sur chaque frappe. Recalculer le taux à partir des écarts entiers évite d’accumuler des centaines d’essais aléatoires. Le diagnostic moteur est déjà établi par les sources et l’émulation.
