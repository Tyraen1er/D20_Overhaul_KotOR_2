# Variables locales NWScript — registre des slots & pièges de la Refonte Droïdes

> Établi le 03/12/2026 lors de l'audit [`../content/audit_refonte_droides_2026-12-03.md`](../content/audit_refonte_droides_2026-12-03.md) et mis à jour après application des correctifs B1–B7 & I1. Complète [`pieges_pykotor_et_odyssey.md`](pieges_pykotor_et_odyssey.md).

## 1. Règles moteur (source : `nwscript.nss` L5145–5164, vérifié en jeu)

- `LocalBoolean` : index **20–63** (44 drapeaux). `LocalNumber` : index **12–28** (17 slots), valeur **0–255**. Les deux espaces sont **distincts** (`LocalBoolean 21` et `LocalNumber 21` coexistent).
- Les wrappers `k_def_*` / `k_hen_*` font tourner `Ov_OnDamageHook`, `Ov_OnDeathHook`, `Ov_RefreshPassives` et `Ov_PartyTick6s` pour **toute créature** (PJ, compagnons, ennemis). Toute lecture de variable sur `oVictim` / `oAtk` / `oDead` **doit vérifier le camp** (`Ov_IsPartyMember`) avant d'interpréter un slot.
- Les scripts d'action d'un nœud de dialogue s'exécutent avec `OBJECT_SELF` = **le propriétaire du dialogue** (le placeable terminal), cf. `a_compdlg.nss`. Un `DelayCommand` appartient à l'objet qui l'a programmé et est **perdu quand cet objet est détruit**. Pour toute durée, passer par `AssignCommand(oDroid, DelayCommand(...))`.
- **Horloge `DelayCommand` en dialogue `CONVERSATION_TYPE_COMPUTER` (confirmé en jeu le 04/12/2026)** : l'horloge continue d'avancer pendant le dialogue. Ne **jamais** programmer de `DelayCommand(30.0, DestroyObject(oTerm))` sur un terminal temporaire (sinon il s'autodétruit en plein dialogue après 30 s) ; s'appuyer exclusivement sur `EndConversation` / `EndConverAbort` (`ov_drd_end`, `ov_drd_lend`, `ov_gam_end`) et le nettoyage `GetObjectByTag` avant création.
- **Niveau réel du droïde (`Ov_DroidGetLevel`)** : toujours lire le niveau pris via `GetLevelByPosition(1, oD) + GetLevelByPosition(2, oD) + GetLevelByPosition(3, oD)` et **jamais** `GetHitDice(oD)` (qui reflète le niveau attendu par l'XP accumulée avant le passage de niveau).
- `ActionEquipItem(oItem, slot, bInstant = TRUE)` : le 3e argument évite la file d'actions (utilisé pour la peau `CARMOUR`). Vérifier `GetItemPossessedBy` avant `CreateItemOnObject` pour éviter l'accumulation si l'équipement échoue.
- **Remise de l'interface tactique**. Le tick de groupe compte les interfaces en inventaire et en ceinture avant de compléter les trois exemplaires initiaux. Le drapeau 29 n'est enregistré qu'une fois cette remise réussie. Sur une sauvegarde déjà marquée, le tick fournit uniquement les exemplaires manquants aux droïdes actifs, en tenant compte des réserves en inventaire.
- Dégâts scriptés depuis `OnDamaged` : garde anti-réentrance obligatoire via `GetDamageDealtByType(DAMAGE_TYPE_UNIVERSAL)` + drapeau `LocalBoolean` court (`OV_DRD_BOOL_DMG_LOCK` = 24, `0.05 s`) et `GetIsEnemy(oAtk, oVictim)` sur le renvoi Dôme III.
- Tous les slots droïdes sont définis par constantes `OV_DRD_*` dans `ov_inc_droids.nss` (vérifié automatiquement par `verify_overhaul.py` : aucun numéro brut autorisé).

## 2. Registre `LocalNumber` (12–28) — état post-correctifs (0 collisions)

Légende : **C** = cœur (`ov_inc_core`), **D** = refonte droïdes (`ov_inc_droids`).

| Slot | PJ | Compagnon droïde | Ennemi / toute créature |
| :-: | :--- | :--- | :--- |
| 12 | `OV_DRD_PC_ACTIVE_IDX` : index droïde actif (D) | `OV_DRD_SLOT_CHARGES` : charges actuelles (D) | — |
| 13 | index utilisateur Adaptateur Gamorréen (C) | `OV_DRD_SLOT_LAST_LVL` : dernier niveau traité (D) | — |
| 14 | état Gardien / cristal (C) | `OV_DRD_SLOT_POINTS` : points de module en attente (D) | — |
| 15 | `OV_DRD_PC_SELECTED_CAP` : cap sélectionnée level-up, remis à 0 (D) | `OV_DRD_SLOT_HK_REGEN` : compteur micro-regen crit HK-47 (D) | flag stim Mandalorien (C, ennemis) |
| 16 | créneau horaire `Ov_PartyTick6s` (C) | `OV_DRD_SLOT_REGEN_ACC` : accumulateur regen 15 s (D) | — |
| 17 | jeton Spectre (C) | jeton Spectre (C) | jeton Spectre `oKiller` (C) |
| 18 | Spectre : esquive/critique (C) | Spectre : esquive/critique (C) | Spectre `oAtk` (C) |
| 19 | — | — | jeton Mutilation (C) |
| 20 | — | — | jeton Bris d'armure (C) |
| 21 | cumul Maître d'Armes (C) | `OV_DRD_SLOT_CAPS_1_4` : tiers caps 1–4, 4 × 2 bits (D) | — |
| 22 | cache arbre Spé Carac (C) | cache arbre Spé Carac (C) | cache arbre (C) |
| 23 | tier Écho des Liens (C) | `OV_DRD_SLOT_CAPS_5_8` : tiers caps 5–8, 4 × 2 bits (D) | — |
| 24 | cumul Maître d'Armes (C) | `OV_DRD_SLOT_CAP9_INIT` : tier cap 9 (bits 0–1) + bit init 4 (D) | — |
| 25 | — | — | cumul Bris d'armure III (C) |
| 26 | — | `OV_DRD_SLOT_AREA_HASH` : hash de zone (D) | marqueur Lenteur/Peste (C) |
| 27 | — | — | cumul Mutilation III (C) |
| 28 | — | — | verrou Pénétrant II (C) |

## 3. Registre `LocalBoolean` (20–63) — état post-correctifs

| Slot | Constante | Objet | Usage |
| :-: | :--- | :--- | :--- |
| 20 | `OV_DRD_BOOL_BALISE_B0` | ennemi | bit 0 du tier Balise de Ciblage (D) |
| 21 | — / `OV_DRD_BOOL_BALISE_B1` | PJ (C) / ennemi (D) | migration Adaptateur Gamorréen sur PJ (C) ; bit 1 du tier Balise sur ennemi (D, protégé par `!Ov_IsPartyMember`) |
| 22 | `OV_DRD_BOOL_CUT_DEBUFF` | ennemi | flag Rayon Découpeur T3 −4 RD (D, protégé par `!Ov_IsPartyMember`) |
| 23 | `OV_DRD_BOOL_LVL_PEND` | droïde | verrou chaîne unique `ov_drd_lvl_chk` (D) |
| 24 | `OV_DRD_BOOL_DMG_LOCK` | ennemi | garde anti-réentrance 0,05 s procs dégâts droïdes dans `Ov_OnDamageHook` (D) |
| 25 | `OV_BOOL_SMOKE_CD` | toute créature | cooldown 30 s par personnage de `ov_smoke_gren` (Capsule fumigène tactique, C) |
| 26 | `OV_DRD_BOOL_DOME_REFL` | allié | renvoi 25 % Dôme III (D, protégé par `Ov_IsPartyMember` + `GetIsEnemy`, délai sur `oD`) |
| 27 | `OV_DRD_BOOL_OPTIC_FF` | ennemi | Pris au dépourvu de Surcharge Optique (D, protégé par `!Ov_IsPartyMember`) |
| 28 | — | PJ | garde anti-réentrance pop-up scan (C) |
| 29 | `OV_BOOL_DRD_CONSOLES_GIVEN` | PJ | remise initiale des 3 interfaces `ov_drd_console` terminée (C) |
| 30 | `OV_BOOL_INFIL_CD` | toute créature | cooldown 60 s par personnage de `ov_u_shield` (Cellule déflectrice portable, Infiltrateur II, C) |
| 31 | `OV_BOOL_SAPPER_CD` | toute créature | cooldown 45 s par personnage de `ov_u_gren` (Grenade tactique rechargeable, Sapeur II, C) |
| 32 | `OV_BOOL_EMISS_CD` | toute créature | cooldown 60 s par personnage de `ov_u_stim` (Injecteur de terrain, Émissaire II, C) |
| 33 | `OV_BOOL_WEAPON_IMPACT_TARGET` | victime | notification d’attaque en attente de dégâts, expirée après 0,1 s |
| 34 | `OV_BOOL_WEAPON_IMPACT_ATTACKER` | attaquant | autre extrémité de la notification, expirée après 0,1 s |
| 35 | `OV_BOOL_DAMAGE_FROM_HOOK` | victime | garde de réentrée pendant l’application des dégâts produits par le hook |
| 36 | `OV_BOOL_ATARU_MARKED` | ennemi | marque unique Ataru C (−5 Attaque, 60 s, tous porteurs confondus) |
| 37 | `OV_BOOL_ATARU_ACTIVE` | membre groupe | cache état actif Ataru C (forme 300 + sabre main directrice) pour rafraîchissement instantané |

## 4. Slots libres connus

- **Droïde** : `LocalNumber` tous occupés (`12–16, 21, 23, 24, 26` droïdes ; `17, 18, 22` cœur ; `19, 20, 25, 27, 28` victime). Utiliser `LocalBoolean 25, 38–63`.
- **PJ** : `LocalNumber 19, 20, 25, 26, 27, 28` ; `LocalBoolean 20, 22–27, 38–63`.
- **Ennemi** : `LocalNumber 12, 13, 14, 16, 21, 23, 24` ; `LocalBoolean 25, 28–29, 38–63`.
- Toute nouvelle variable **doit être ajoutée à ce registre** dans la même session.
