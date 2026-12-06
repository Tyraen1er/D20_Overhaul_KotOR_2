# Changelog / Release Notes — KotOR 2 D20 Overhaul v1.3

---

## [FRANÇAIS] Notes de version v1.3

### Nouveautés majeures

- **Ports d'armure sans cascade & 3 arbres d'armures ouverts à toutes les classes organiques** :
  - Les dons *Port d'armure légère*, *Port d'armure intermédiaire* et *Port d'armure lourde* n'imposent plus de prérequis en cascade : un personnage peut directement investir dans le port d'armure qui correspond à son build.
  - Les **3 arbres de spécialisation d'armure** (Armure légère, intermédiaire et lourde) sont désormais accessibles à **toutes les classes organiques** (Jedi, Sith et compagnons organiques), ouvrant de nouveaux archétypes hybrides.
- **9 lignées de pouvoirs de Force graduels par armure (avec remboursement PF)** :
  - Les restrictions de Force sous armure deviennent graduelles sur **9 lignées de pouvoirs** selon la catégorie d'armure portée (Légère / Intermédiaire / Lourde), avec **remboursement automatique des points de Force (PF)** lorsqu'un pouvoir est bloqué par l'armure.
  - Reformulation claire et homogène (Option A) des descriptions de pouvoirs en jeu et dans le Guide Joueur (`docs/04_pouvoirs_de_la_force.md`).
- **2 nouveaux PDF « Mémento Builds » (6 pages A4, FR & EN)** :
  - L'archive embarque désormais **`KotOR2_D20_Overhaul_Memento_Builds_FR.pdf`** et **`KotOR2_D20_Overhaul_Build_Cheatsheet_EN.pdf`** (référence rapide de 6 pages A4 chacun) aux côtés des 2 Guides complets FR/EN.
- **Logo d'écran d'accueil `D20 OVERHAUL V. 1.3`** :
  - Nouveau logo de menu principal **`kotor2logo.tga`** affichant `D20 OVERHAUL V. 1.3` sous le logo TSLRCM, permettant de confirmer d'un coup d'œil la bonne installation et la version active du mod.
- **Nettoyage complet de la balise `[Mod D20-Overhaul]` en jeu** :
  - Suppression de l'ancien préfixe `[Mod D20-Overhaul]` dans tous les textes en jeu (TLK, descriptions d'objets `.uti`, dons, pouvoirs, capacités droïdes) pour une intégration visuelle parfaitement native.

### Mise à jour d'une sauvegarde v1.2 existante (Respec)

- Les sauvegardes v1.2 restent compatibles. Si vous souhaitez réallouer vos dons pour profiter des **ports d'armure sans cascade** ou débloquer un **arbre d'armure** sur une classe organique déjà montée en niveau, utilisez la fonction **Respec** de **`Kotor2_D20_Overhaul_Utilitaire.exe`** (inclus à la racine de l'archive, avec sauvegarde de secours horodatée automatique).

### Packaging & Qualité v1.3

- **Installateur TSLPatcher v1.3 :** 16 tables `.2da`, **347 chaînes TLK bilingues EN/FR (0 fallback FR)**, `kotor2logo.tga` inclus, 146 patchs `[GFFList]` dynamiques, 4 PDF FR/EN et `Kotor2_D20_Overhaul_Utilitaire.exe` v1.0.1.
- **Contrôles automatisés :** `verify_overhaul.py` (**280 PASSED, 0 FAILED**) & `verify_coherence.py` (**54 PASSED, 0 FAILED**).

---

## [ENGLISH] Release Notes v1.3

### Major Features

- **Non-Cascading Armor Proficiencies & All 3 Armor Trees Open to Every Organic Class**:
  - *Armor Proficiency: Light*, *Medium*, and *Heavy* no longer require cascading prerequisites: characters can directly pick the armor proficiency matching their build.
  - All **3 armor specialization trees** (Light, Medium, and Heavy) are now accessible to **every organic class** (Jedi, Sith, and organic companions), enabling new hybrid archetypes.
- **9 Gradual Armor-Restricted Force Power Lines (with Automatic FP Refund)**:
  - Armor Force restrictions are now graduated across **9 Force power lines** by armor tier (Light / Medium / Heavy), with **automatic Force Point (FP) refund** whenever a cast is blocked by armor.
  - Clean, consistent Option A wording across all in-game Force power descriptions and the Player Guide (`docs/en/04_force_powers.md`).
- **2 New 6-Page "Build Cheatsheet" PDFs (EN & FR)**:
  - The release archive now bundles **`KotOR2_D20_Overhaul_Build_Cheatsheet_EN.pdf`** and **`KotOR2_D20_Overhaul_Memento_Builds_FR.pdf`** (compact 6-page A4 quick reference sheets) alongside the 2 complete Player Guides.
- **Main Menu Logo `D20 OVERHAUL V. 1.3`**:
  - New main menu logo **`kotor2logo.tga`** displaying `D20 OVERHAUL V. 1.3` beneath the TSLRCM banner, confirming installation and active mod version at a glance.
- **Complete Removal of the In-Game `[Mod D20-Overhaul]` Tag**:
  - Stripped the legacy `[Mod D20-Overhaul]` prefix from all in-game text (TLK entries, `.uti` item descriptions, feats, powers, and droid abilities) for a seamless native UI look.

### Updating an Existing v1.2 Save (Respec)

- Existing v1.2 saves remain compatible. If you want to reallocate feats on an ongoing character to take advantage of **non-cascading armor proficiencies** or unlock one of the **3 armor specialization trees**, run a **Respec** using **`Kotor2_D20_Overhaul_Utilitaire.exe`** (bundled at the root of the archive, with automatic timestamped backups).

### Packaging & QA v1.3

- **TSLPatcher v1.3 Installer:** 16 `.2da` tables, **347 bilingual EN/FR TLK strings (0 FR fallback)**, `kotor2logo.tga` bundled, 146 dynamic `[GFFList]` patches, 4 FR/EN PDFs, and `Kotor2_D20_Overhaul_Utilitaire.exe` v1.0.1.
- **Automated Verification:** `verify_overhaul.py` (**280 PASSED, 0 FAILED**) & `verify_coherence.py` (**54 PASSED, 0 FAILED**).
