# Architecture Moteur Odyssey — Moddable vs Hardcodé & Notes d'Implémentation

> Complète [`pieges_pykotor_et_odyssey.md`](pieges_pykotor_et_odyssey.md) (qui couvre les 5 patchs `.venv` de `pykotor` et les pièges d'exécution en jeu).

## 1. Codé en dur dans `swkotor2.exe` (invariants & contournements)

1. **Effets des dons passifs vanilla** (Duel, TWF, Weapon Focus/Spec, Finesse, Robustesse…) : contournés en masquant les dons vanilla (`allclassescanuse = "0"`, `*_list = "4"`) et en recréant les dons custom (`ID 245+`) avec effets scriptés.
2. **Formules des attaques actives** (Déluge, Attaque en puissance, Coup critique, Décharge, Tir rapide, Sniper) : non modifiables.
3. **Multiplicateur de caractéristique par configuration** : en mêlée `1,0× / 0,5× / 1,5× FOR` ; à distance **`0×` en vanilla**. Tout écart (`150 % DEX` en `1M`/`2M`, `100 %/50 % DEX` en Ambidextrie, `150 %/50 % DEX` en `HC`, `165/185/200 % DEX` ou `215/235/250 % FOR` via *Arme Lourde*, `INT` via *Gand II*) s'injecte en différentiel dans `Ov_RefreshPassives()` via `k_def_*` / `k_hen_*`.
4. **Résolution des critiques.** `OnDamaged` reçoit la source et les montants de dégâts. Le moteur conserve le résultat critique dans la fiche native de la frappe. Pour certains effets de spécialisation, `Ov_OnDamageHook` lance donc son propre dé. [Traitement des dégâts critiques dans le mod](../documentation.md#chaîne-de-compilation-et-de-test)
5. **Attaque manquée** (`hooks 1001–1012`). Le moteur n’expose aucun événement dédié. Pour *Sérénité Ithorienne III* (`MOD_MATUKAI_SAG_3`), `Ov_OnAttackedHook` lit `GetLastAttacker` et `GetTotalDamageDealt()`. Avec des dégâts lus à zéro et un modificateur de Sagesse positif, il applique ce montant à l’attaquant en dégâts directs contondants. [Vérification en jeu](../choices.md#riposte-de-sérénité-ithorienne-iii)
6. **Sauvegardes internes au moteur** (`iprp_onhit` natifs) : aucun hook — les punitions sur sauvegarde réussie (*Sérénité Ithorienne II*, `MOD_MATUKAI_SAG_2`) ne couvrent que les sauvegardes scriptées (pouvoirs dans `k_inc_force.nss`, grenades dans `k_sup_grenade.nss`).
7. **Effets NWScript inexistants** : pas de `EffectDamageReductionDecrease` ; pas d'interception du lancement d'un pouvoir faute de PF (→ *Résilience Zabrak II* / `MOD_KRAITH_CON_2` implémenté par conversion périodique en heartbeat) ; pas de `RemoveFeat` / `RemoveSpell` / baisse de niveau (→ respec externalisé dans le nid `Utilitaire`).
8. **Limite d'emplacements à l'établi (`swkotor2.exe`)** : table `4 × 6` codée en dur (`0x4ca630`, `0x5a70e8`) — Sabres = 6 slots (`BTN_UPGRADE31..36_LS`), Distance/Mêlée = 3 slots, Armures = **2 slots max** (`Slot 0 = upgradetype 10` Sur-couche, `Slot 1 = upgradetype 11` Sous-couche ; `BTN_UPGRADE33` masqué à `0x4cb070`).

## 2. Leviers `.2da` validés

- **`UpgradeLevel` (`0x4cbcd0`)** : le moteur vérifie `upgrade.UpgradeLevel <= item.UpgradeLevel`.
  - *Armures* : Bure `0` · Légère `1` (15 sous-couches) · Lourde `2` (30 sous-couches) · Intermédiaire `6` (30 sous-couches + 30 sur-couches exclusives calées à `ulvl 6`).
  - *Armes* : Mêlée (`Poignée 1 < Lame 2 < Cellule 3`) · Distance (`Lunette 1 < Pack 2 < Chambrage 3`).
- **`forbiditemmask` & `itemtype`** : `0x01` = AC4 (38), `0x02` = AC5 (39), `0x04` = AC6 (40), `0x08` = AC7 (41), `0x10` = AC8 (42), `0x20` = AC9 (43). C'est `itemtype` (`31`/`32` = légère, `38` = bure) qui pilote le grisé natif des pouvoirs indépendamment de `bodyvar` (d'où `Armor_Zeison_Sha` ligne `102` à `itemtype = 31`). `requireitemmask` existe pour des pouvoirs exclusifs aux armures.
- **`feat.2da` & `classes.2da`** :
  - `exclusion` ne bloque **pas** la sélection au level-up → mutualité des 6 Spé Carac gérée par garde-fou scripté `LocalNumber 22`.
  - Lignes utiles : *Condition physique* `13/21/22` · *Esquive Totale* `125` · *Course furtive* `197` · *Camouflage personnel* `201` (seul don de furtivité actif sous armure, contrairement à `97/141/142`).
  - Formule PF max (`classes.2da`) : `Σ (forcedie + mod. SAG + mod. CHA)` avec `forcedie` = Gardien `4`, Sentinelle/Maître d'Armes/Maraudeur `6`, Consulaire/Protecteur/Assassin `8`, Maître Jedi/Seigneur Sith `10`.
- **`baseitems.2da` (`104..123`, Gamorréen II)** : `equipableslots = 0x00030` + `weaponwield = 2` (mêlée) ou `4` (distance, jamais `5`) + `weaponsize = 3` + `reqfeat0 = MOD_GAMORREAN_2` (complété par `Use_Limitation_Feat` prop `57` sur les 69 jumeaux `ov1m_*.uti`). Les repeating ont `weaponwield = 6 ≠ 3`.
- **`forceshields.2da` & `iprp_resistcost.2da`** : lignes dupliquées `amount ×1,5 / ×2` dans `forceshields.2da` pour *Armure Tactique II–III* (Variante C3, + `×1,25` Affranchi II dans `k_sup_bands.nss`) ; lignes `7..11` ajoutées à `iprp_resistcost.2da` pour les RD exactes `2/3/4/6/12/-`.

## 3. Leviers scripts & ennemis

- **Wrappers passifs/dégâts** : `k_def_heartbt01`, `k_hen_heartbt01`, `k_def_attacked01`, `k_hen_attacked01`, `k_def_damage01`, `k_hen_damage01` (jamais de recompilation de `k_ai_master.ncs`). Tous les bonus de CA custom additionnés dans **un seul `EffectACIncrease(nTotalAC, AC_DODGE_BONUS)`**.
- **Fonctions NWScript vérifiées** : `GetCurrentForcePoints`, `EffectDamageForcePoints`/`EffectHealForcePoints`, `GetSpellBaseForcePointCost`, `IsStealthed`, `GetMaxForcePoints`, `EffectRegenerate`, `EffectMissChance(int)` (1 seul paramètre en K2), `EffectDamageImmunityIncrease`, `GetTotalDamageDealt`, `GiveXPToCreature`, `EffectSkillIncrease`, `EffectDamageShield`.
- **Ennemis (`build_enemies.py` & `ov_inc_core.nss`)** : peaux marqueurs (`ov_hide_soldier`, `ov_hide_mando_*`, `ov_hide_beast_*`, `ov_hide_assn`, Sith) + scaling continu en script sur `Niv. PJ` + équipement réel (armures/bures/boucliers) dans les `.utc` + `autobalance.2da`.

## 4. Limites HUD & capacités actives des Droïdes (vérifiées en jeu sur T3-M4)

- **Pouvoirs de Force / Spéciaux (`usertype = 1/2`)** : bloqués en dur dans `swkotor2.exe` sur les droïdes, **même** avec `classes.2da` (`spellcaster = 1, forcedie = 6`) et `SetBonusForcePoints` (0 PF, aucun slot HUD, aucun onglet Pouvoirs).
- **Dons actifs (`feat.2da`, 1er slot Attaque)** : 6 familles codées en dur par ID dans `swkotor2.exe`, `spellid` ignoré, aucun hook `OnFeatUsed`.
- **Manœuvres / Formes (`usertype = 6`, bas-gauche)** : visibles si `forcefriendly = 22..32`, mais `0 PF` uniquement, `impactscript` non appelé, `IsFormActive` hardcodé aux 11 IDs vanilla `258..268` (partagés avec le PJ) et `SetCurrentForm(0)` ne les désactive pas.
- **Peau invisible `INVENTORY_SLOT_CARMOUR` (`base_item = 84`, `usertype = 4`)** :
  - **Offensif (`category = 0x8000`, `hostile = 1`)** : 100 % fonctionnel dans le 2e slot au-dessus d'un ennemi (0 emplacement d'équipement consommé, charges par combat + recharge hors combat `+1/round` silencieuse via `DestroyObject(..., nHideFeedback = 1)`), sans compteur numérique sur l'icône (`FloatingTextStringOnCreature` no-op en K2).
  - **Bénéfique / Soin (`hostile = 0`)** : invisible depuis `base_item = 84` (les slots bas-gauche filtrent par `baseitem` : `56` Kit réparation, `75` Bouclier droïde, `54` Stimulant).
- **Bouclier droïde (`base_item = 75`, `INVENTORY_SLOT_BELT`)** : le slot HUD Bouclier ne lit que la **1re** propriété `Cast Spell` (pas de défilement).
- **Menus détournés depuis un `Cast Spell`** :
  - *Fenêtre de loot (`container_p.gui`)* : s'ouvre toujours sur « Prendre » (Prendre tout / Échanger / Annuler, impossible de cliquer 1 item directement ni de filtrer « Donner »).
  - *Boutique (`OpenStore` à `0` cr, `can_buy = False`)* : 100 % fonctionnelle en combat (pause auto, sélection directe + compteur de charges, exécution via `DelayCommand(0.1, ...)` à la fermeture), mais casse l'immersion.
  - *Terminal informatique (`CONVERSATION_TYPE_COMPUTER` / `ov_t3_conv.dlg`)* : **fonctionnel** (zéro caméra cinématique, choix directs numérotés, compteur `<CUSTOM...>`), **piège** : exige `Delay = 0`, `VO_ID = ""` et de vrais StrRefs `dialog.tlk` (sinon écran vide bloquant). Couleur de texte globale dans `computer_p.gui` uniquement (pas de balises de couleur inline).
- **Kits dédiés (`base_item = 56` + `Use_Limitation_Feat` + `SetItemStackSize`)** : 100 % fonctionnels (compteur natif, recharge silencieuse `+1/round`, exclusifs à un droïde), mais 1 entrée par capacité dans le slot Trousses bas-gauche → inutilisable au-delà de 1–2 capacités (sature le slot avec les kits/stimulants vanilla).
- **`BarkString(oCreature, nStrRef)`** : fonctionne en KotOR 2 (contrairement à `FloatingTextStringOnCreature` qui est no-op), bulle non bloquante mais assez large.
- **Barre de Force portrait (`PB_FORCE1/2/3` dans `mipc2*_p.gui`)** : contrôles uniques partagés entre tous les membres (impossible de colorer différemment Droïdes vs Jedi sans patch binaire).
