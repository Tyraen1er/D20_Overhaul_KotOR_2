# Changelog / Release Notes — KotOR 2 D20 Overhaul v1.2

---

## [FRANÇAIS] Notes de version v1.2

### Mise à jour d'une sauvegarde v1.1 existante — Classes à Respec en priorité

L'archive v1.2 embarque désormais l'utilitaire compagnon **`Kotor2_D20_Overhaul_Utilitaire.exe` (v1.0.1)**. Si vous poursuivez une sauvegarde commencée en v1.1, il est **fortement recommandé d'effectuer un Respec** sur les classes modifiées ci-dessous *(l'utilitaire crée automatiquement une sauvegarde de secours horodatée avant toute écriture et réinitialise le personnage du niveau 1 jusqu'à son niveau actuel sans toucher à son XP)* :

1. **Les 3 classes Jedi de base — `Gardien Jedi`, `Sentinelle Jedi`, `Consulaire Jedi`** *(PJ et compagnons convertis en Jedi)* :
   - **Pourquoi :** la v1.2 corrige `BUG-004` / `BUG-005` en supprimant les pouvoirs placés au niveau 1 (ignorés par le moteur du jeu) et en réétalonnant toute la distribution des pouvoirs sur les **niveaux 2 à 30** (`12 / 16 / 24` pouvoirs au total, zéro niveau vide). Un Respec permet de récupérer immédiatement tous les pouvoirs perdus sur une partie en cours.
2. **Les 3 compagnons Droïdes — `T3-M4`, `G0-T0`, `HK-47`** :
   - **Pourquoi :** la **Refonte Droïdes** revoit leurs classes, leurs points de compétences (`classes.2da` / `skills.2da`), leurs dons uniques automatiques et leur progression de modules. Un Respec réaligne proprement leurs compétences et dons avec la v1.2. *(Note : les 3 exemplaires d'`Interface Tactique Droïde` sont en revanche remis automatiquement dans votre inventaire, même sur une sauvegarde existante.)*

---

### Nouveautés majeures

- **Refonte complète des Droïdes (`T3-M4`, `G0-T0`, `HK-47`)** :
  - **3 dons uniques automatiques (3 paliers chacun)** :
    - *T3-M4 — Surcharge Astromécano I–III* : établi portatif illimité en dialogue, aura `+2/+4/+6` Réparation & Informatique pour le PJ, `+1/+2/+3` aux DD des capacités droïdes.
    - *G0-T0 — Réseau de l'Échange I–III* : aura `+2/+4/+6` Sécurité, Vigilance & Discrétion pour le PJ, CA calculée sur le meilleur modificateur entre INT et DEX (plafond DEX du blindage), immunité aux coups critiques pour tout le groupe tant que G0-T0 est actif.
    - *HK-47 — Protocole d'Assassinat I–III* : Attaque sournoise `+1d6/+2d6/+3d6`, aura `+2/+4/+6` Persuasion pour le PJ, micro-régénération (`+1` charge d'énergie sur coup critique confirmé).
  - **9 capacités droïdes à 3 Tiers** (coût fixe `1` charge, `DD = 10 + Niv. + mod. INT`, paliers Niv. 1 / 8 / 15) : *Impulsion IEM*, *Balise de Ciblage*, *Essaim de Nanobots*, *Déploiement de Tourelle* (`OV_Droid_Turret`), *Ancre Magnétique*, *Surcharge Optique*, *Décharge en Chaîne*, *Dôme de Déflection*, *Rayon Découpeur*.
  - **6 capacités hostiles directement accessibles sur le HUD ennemi** + **Console Tactique Droïde** (utilisable en combat comme hors combat) et dialogue de mise à jour des modules.
  - **Objet dédié `Interface Tactique Droïde`** (`ov_drd_console.uti`, emplacement bouclier droïde, non vendable, non achetable, non lootable) : **3 exemplaires** sont ajoutés automatiquement dans l'inventaire (un pour chaque droïde). Les **boucliers déflecteurs droïdes classiques** conservent intégralement leur rôle normal.
- **Capsule fumigène tactique (`ov_smoke_gren` — Option B)** :
  - Nouveau consommable sur soi fabricable au laboratoire chimique (`chemicalcreate.2da`, recharge `30 s` par personnage) : déploie un nuage de fumée pendant **6 s** qui confère l'invisibilité, rompt le ciblage des ennemis qui vous poursuivent et ouvre les cibles aux Attaques sournoises (dissipée dès la première attaque).
  - **Bonus furtivité :** si le personnage porte un générateur de furtivité ou peut se camoufler par la Force sans ceinture, déclenche également l'**Embuscade furtive** pendant `6 s` (`+50` à l'attaque, coup critique confirmé garanti).
- **Refonte de la distribution des pouvoirs des classes Jedi (`BUG-004` / `BUG-005`)** :
  - Réétalonnage complet de `classpowergain.2da` : la ligne `1` (niveau 1) passe à `0` et les totaux de pouvoirs (`12` Gardien, `16` Sentinelle, `24` Consulaire) sont répartis proprement entre les **niveaux 2 et 30** sans aucun niveau vide ni perte à la création / conversion.
- **Scanner tactique (0 PF) & Polish VFX/Sons** :
  - Finalisation du **Scanner tactique** (pouvoir hostile sans coût de PF, réservé au PJ, affichant PV, CA, esquive, RD, résistances et immunités de la cible ; compilation dynamique `[CompileList]` compatible avec tout `dialog.tlk` FR/EN/moddé).
  - Polish des effets visuels et sonores de **Cicatrice de Force** et du **Scanner tactique**.
- **Utilitaire compagnon (`Kotor2_D20_Overhaul_Utilitaire.exe` v1.0.1)** :
  - Inclus à la racine de l'archive : conversion de sauvegarde bidirectionnelle **Vanilla (TSLRCM) ↔ D20-Overhaul**, **Respec complet** niveau 1 → niveau cible sans toucher à l'XP (renommage et multiclassage libres), sauvegarde de secours horodatée automatique, interface bilingue EN/FR (PySide6 / Qt Widgets, LGPLv3).

### Correctifs & Packaging (depuis v1.1)

- **Équipement & Artisanat :** ajout des **4 armures de base craftables Niv. 1** (`ov_a_*_base`), Lot 3 armes T3 et 6 boutiques marchands `.utm`.
- **Correctifs de stabilité :** `BUG-001` (`upgrade.2da` en append-only avec `ExclusiveColumn=template` pour le cristal personnel `ov_crys_*`), `BUG-002` (scripts de combat et compagnons), `BUG-003` (VFX des buffs `k_sp1_generic.ncs`) et `INSPIRE_FOLLOWERS_VI`.
- **Installateur TSLPatcher v1.2 & Documentation :** 16 tables `.2da`, **344 chaînes TLK bilingues EN/FR (0 fallback FR)**, patchs `[GFFList]` dynamiques (`StrRef` + `2DAMEMORY` sur dialogues droïdes, placeables et items custom), et **Guides Joueur PDF FR & EN** entièrement mis à jour (incluant la présentation de l'utilitaire et la recommandation de Respec).

---

## [ENGLISH] Release Notes v1.2

### Updating an Existing v1.1 Save — Priority Classes to Respec

The v1.2 release bundles the companion tool **`Kotor2_D20_Overhaul_Utilitaire.exe` (v1.0.1)**. If you are continuing an existing v1.1 playthrough, it is **strongly recommended to run a Respec** on the modified classes below *(the tool automatically creates a timestamped backup before writing and resets any character from Level 1 up to their current level without touching their XP)*:

1. **All 3 Base Jedi Classes — `Jedi Guardian`, `Jedi Sentinel`, `Jedi Consular`** *(Exile and Jedi-converted companions)*:
   - **Why:** v1.2 fixes `BUG-004` / `BUG-005` by removing powers placed at Level 1 (which the KotOR 2 engine ignored) and redistributing the full power budgets across **Levels 2–30** (`12 / 16 / 24` powers total, zero empty levels). Running a Respec lets ongoing saves immediately recover all missed powers.
2. **All 3 Droid Companions — `T3-M4`, `G0-T0`, `HK-47`**:
   - **Why:** the **Droid Overhaul** reworks their class tables, skill points (`classes.2da` / `skills.2da`), automatic unique feats, and module progression. Running a Respec cleanly aligns their skills and feats with v1.2. *(Note: the 3 copies of `Droid Tactical Interface` are automatically added to your inventory even on existing saves.)*

---

### Major Features

- **Full Droid Overhaul (`T3-M4`, `G0-T0`, `HK-47`)**:
  - **3 automatic unique feats (3 tiers each)**:
    - *T3-M4 — Astromech Overclock I–III*: unlimited portable workbench via dialogue, `+2/+4/+6` Repair & Computer Use aura for the main character, `+1/+2/+3` DC to droid abilities.
    - *G0-T0 — Exchange Network I–III*: `+2/+4/+6` Security, Awareness & Stealth aura for the main character, AC calculated from the higher of INT or DEX modifier (subject to armor Max DEX), critical hit immunity for the entire party while G0-T0 is active.
    - *HK-47 — Assassination Protocol I–III*: `+1d6/+2d6/+3d6` Sneak Attack, `+2/+4/+6` Persuade aura for the main character, micro-regeneration (`+1` energy charge on confirmed critical hit).
  - **9 droid abilities with 3 Tiers each** (flat `1` charge cost, `DC = 10 + Lvl + INT mod`, unlock tiers Lvl 1 / 8 / 15): *EMP Pulse*, *Targeting Beacon*, *Nanobot Swarm*, *Deploy Turret* (`OV_Droid_Turret`), *Magnetic Anchor*, *Optical Overload*, *Chain Discharge*, *Deflection Dome*, *Cutting Beam*.
  - **6 hostile abilities directly accessible on the enemy HUD** + **Droid Tactical Console** (usable both in and out of combat) and module upgrade dialogue.
  - **Dedicated `Droid Tactical Interface` item** (`ov_drd_console.uti`, droid shield slot, unsellable, unbuyable, unlootable): **3 copies** are automatically added to your inventory (one for each droid). **Standard droid deflector shields** remain completely intact in their normal role.
- **Tactical Smoke Canister (`ov_smoke_gren` — Option B)**:
  - New self-consumable craftable at the chemical lab (`chemicalcreate.2da`, `30 s` cooldown per character): deploys a dense smoke cloud for **6 s** granting invisibility, breaking targeting from pursuing enemies, and opening targets to Sneak Attacks (ends on your first attack).
  - **Stealth bonus:** if wearing a stealth field generator or able to cloak through the Force without a belt, also triggers **Stealth Ambush** for `6 s` (`+50` Attack, guaranteed confirmed critical hit).
- **Jedi Class Force Power Distribution Overhaul (`BUG-004` / `BUG-005`)**:
  - Full rework of `classpowergain.2da`: Row `1` (Level 1) is set to `0` and the full base Jedi power budgets (`12` Guardian, `16` Sentinel, `24` Consular) are cleanly distributed across **Levels 2–30** with zero empty levels and no lost powers at creation or Jedi conversion.
- **Tactical Scan (0 FP) & VFX/Audio Polish**:
  - Finalized **Tactical Scan** (hostile 0 FP power, player character only, displaying enemy Vitality, AC, evasion, DR, resistances, and immunities; dynamically compiled via `[CompileList]` for any EN/FR/modded `dialog.tlk`).
  - Visual and audio polish for **Force Scar** and **Tactical Scan**.
- **Companion Utility (`Kotor2_D20_Overhaul_Utilitaire.exe` v1.0.1)**:
  - Bundled at the root of the archive: two-way **Vanilla (TSLRCM) <-> D20-Overhaul** savegame conversion, full **Level 1 Respec** up to target level without touching XP (free renaming and multiclassing), automatic timestamped backups, bilingual EN/FR interface (PySide6 / Qt Widgets, LGPLv3).

### Fixes & Packaging (since v1.1)

- **Equipment & Crafting:** added **4 craftable Level 1 base armors** (`ov_a_*_base`), Batch 3 T3 weapons, and 6 merchant stores (`.utm`).
- **Stability Fixes:** `BUG-001` (`upgrade.2da` append-only with `ExclusiveColumn=template` for the Exile's personal crystal `ov_crys_*`), `BUG-002` (combat & companion scripts), `BUG-003` (buff VFX in `k_sp1_generic.ncs`), and `INSPIRE_FOLLOWERS_VI`.
- **TSLPatcher v1.2 Installer & Guides:** 16 `.2da` tables, **344 bilingual EN/FR TLK strings (0 FR fallback)**, dynamic `[GFFList]` patches (`StrRef` + `2DAMEMORY` for droid dialogues, placeables, and custom items), and updated **FR & EN Player Guides (PDF)** including the companion utility overview and Respec recommendation.
