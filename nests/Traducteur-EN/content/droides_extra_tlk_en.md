# Extra TLK / DLG Strings (EN) — Droid Overhaul & Tactical Smoke Canister (v1.2)

> **Purpose**: Companion to [`textes_refonte_droides_en.md`](textes_refonte_droides_en.md) (90 blocks) for `Distribution` (`tools/build_installer.py` -> `EN_TLK_FALLBACK_MAP`).
> **Coverage**: 100% of all `tlk.add(...)` strings in `tools/build_overhaul.py` outside the 90 blocks, verified **strictly CP1252 / pure ASCII** for **0 FR fallback** in `append_en.tlk`.
> **Note on composite confirmation screens (`TLK_DROID_CONF_{1..9}_{1..3}`, 27 entries)**: built by `build_overhaul.py` as `f"[{short_name}]\n\n{desc_txt}\n\n{lvl_invite}"` — pair FR/EN automatically from `csv/fr/textes_refonte_droides.md` and `nests/Traducteur-EN/content/textes_refonte_droides_en.md`.

```python
EN_TLK_V12_EXTRA: dict[str, str] = {
    # 1. Unique Droid Feat Names (build_overhaul.py L834-842)
    "Surcharge Astromécano I": "Astromech Overclock I",
    "Surcharge Astromécano II": "Astromech Overclock II",
    "Surcharge Astromécano III": "Astromech Overclock III",
    "Réseau de l'Échange I": "Exchange Network I",
    "Réseau de l'Échange II": "Exchange Network II",
    "Réseau de l'Échange III": "Exchange Network III",
    "Protocole d'Assassinat I": "Assassination Protocol I",
    "Protocole d'Assassinat II": "Assassination Protocol II",
    "Protocole d'Assassinat III": "Assassination Protocol III",

    # 2. Tactical Console Spell (ITEM_ABILITY_DROID_CONSOLE, build_overhaul.py L1311-1317)
    "Console Tactique Droïde": "Droid Tactical Console",
    "[Mod D20-Overhaul — Refonte Droïdes]\nOuvre la Console Tactique du droïde actif (accessible en combat et hors combat) pour déclencher ses sous-programmes tactiques, activer son bouclier déflecteur ou installer ses modules de niveau.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n"
        "Opens the active droid's Tactical Console (usable in and out of combat) to trigger "
        "tactical subroutines, activate its deflector shield, or install level-up modules."
    ),

    # 3. 6 Hostile Droid HUD Abilities (DROID_CAP_*, build_overhaul.py L1338-1393)
    "Impulsion IEM": "EMP Pulse",
    "[Mod D20-Overhaul — Refonte Droïdes]\nSurcharge et brise instantanément les boucliers ennemis tout en infligeant des dégâts ioniques. Coût : 1 charge.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n"
        "Overloads and instantly shatters enemy shields while dealing Ion damage. Cost: 1 charge."
    ),
    "Balise de Ciblage": "Targeting Beacon",
    "[Mod D20-Overhaul — Refonte Droïdes]\nMarque la cible ennemie (-2/-3/-4 CA) et expose ses points faibles pour tout le groupe. Coût : 1 charge.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n"
        "Marks the enemy target (-2/-3/-4 AC) and exposes its weak points for the entire party. Cost: 1 charge."
    ),
    "Ancre Magnétique": "Magnetic Anchor",
    "[Mod D20-Overhaul — Refonte Droïdes]\nAttraction gravitationnelle groupant les ennemis en zone tout en les ralentissant ou les immobilisant. Coût : 1 charge.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n"
        "Gravitational pull that groups enemies in an area while slowing or immobilizing them. Cost: 1 charge."
    ),
    "Surcharge Optique": "Optical Overload",
    "[Mod D20-Overhaul — Refonte Droïdes]\nFlash aveuglant prenant les ennemis au dépourvu (déclenche les Attaques sournoises) et pénalisant leur attaque. Coût : 1 charge.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n"
        "Blinding flash that catches enemies flat-footed (enables Sneak Attacks) and penalizes their Attack. Cost: 1 charge."
    ),
    "Décharge en Chaîne": "Chain Discharge",
    "[Mod D20-Overhaul — Refonte Droïdes]\nArc électrique rebondissant sur plusieurs ennemis (+50 % sur droïdes et armures lourdes). Coût : 1 charge.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n"
        "Electrical arc jumping across multiple enemies (+50% vs. droids and heavy armor). Cost: 1 charge."
    ),
    "Rayon Découpeur": "Cutting Beam",
    "[Mod D20-Overhaul — Refonte Droïdes]\nFaisceau plasma canalisé sur 3 rounds sans jet de sauvegarde (le droïde s'immobilise et subit -4 CA). Coût : 1 charge.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n"
        "Channeled plasma beam over 3 rounds with no saving throw (droid is immobilized and suffers -4 AC). Cost: 1 charge."
    ),

    # 4. Extra effecticon.2da Names (build_overhaul.py L1477-1478)
    "Dôme de Déflection": "Deflection Dome",
    "Essaim de Nanobots": "Nanobot Swarm",

    # 5. Placeables & Dedicated Console Item (build_overhaul.py L1533-1542)
    "Tourelle d'appui tactique": "Tactical Support Turret",
    "Interface Tactique Droïde": "Droid Tactical Interface",
    "[Mod D20-Overhaul - Refonte Droïdes]\n\nModule d'interface tactique dédié (emplacement de bouclier droïde, non vendable). Permet d'ouvrir la Console Tactique du droïde pour activer ses capacités de soutien et gérer ses modules, en combat comme hors combat.\n\nTrois exemplaires sont fournis automatiquement dans l'inventaire (un pour T3-M4, G0-T0 et HK-47). Les boucliers déflecteurs droïdes classiques restent pleinement utilisables dans leur rôle normal.": (
        "[Mod D20-Overhaul - Droid Overhaul]\n\n"
        "Dedicated tactical interface module (droid shield slot, unsellable). Opens the droid's Tactical Console "
        "to activate its support abilities and manage its modules, both in and out of combat.\n\n"
        "Three copies are automatically added to your inventory (one for T3-M4, G0-T0, and HK-47). "
        "Standard droid deflector shields remain fully usable in their normal role."
    ),

    # 6. Tactical Console & Level-Up Action Buttons (build_overhaul.py L1545-1547)
    "[Mise à jour] Attribuer mes points de module en attente": "[Upgrade] Spend pending module points",
    "[T3-M4] Ouvrir l'établi portatif (Surcharge Astromécano)": "[T3-M4] Open portable workbench (Astromech Overclock)",
    "[Continuer]": "[Continue]",

    # 7. Tactical Console Ability Buttons TLK_DROID_U1..U9 (build_overhaul.py L1547-1555)
    "[1 chg] Impulsion IEM / Brise-Bouclier (15 m, détruit boucliers + ion)": "[1 chg] EMP Pulse / Shield Breaker (15 m, shatters shields + ion)",
    "[1 chg] Balise de Ciblage (18 m, +Atq groupe / ignore RD / crit)": "[1 chg] Targeting Beacon (18 m, party +Atk / ignores DR / crit)",
    "[1 chg] Essaim de Nanobots (12 s, soin/réparation + purge / poison T3)": "[1 chg] Nanobot Swarm (12 s, heal/repair + purge / T3 poison)",
    "[1 chg] Déploiement de Tourelle (18 s, 0 tir allié, salves auto)": "[1 chg] Deploy Turret (18 s, no friendly fire, auto bursts)",
    "[1 chg] Ancre Magnétique (15 m, attraction zone + immobilisation)": "[1 chg] Magnetic Anchor (15 m, AoE pull + immobilize)",
    "[1 chg] Surcharge Optique (12 m, zone 6 m, Pris au dépourvu + malus Atq)": "[1 chg] Optical Overload (12 m, 6 m AoE, Flat-footed + Atk penalty)",
    "[1 chg] Décharge en Chaîne (15 m, rebonds élec. +50 % droïdes/lourd)": "[1 chg] Chain Discharge (15 m, elec. jumps +50% droids/heavy)",
    "[1 chg] Dôme de Déflection (bouclier d'énergie allié + renvoi T3)": "[1 chg] Deflection Dome (ally energy shield + T3 reflect)",
    "[1 chg] Rayon Découpeur (12 m, canalisé 9 s, plasma + fusion armure T3)": "[1 chg] Cutting Beam (12 m, channeled 9 s, plasma + T3 armor melt)",

    # 8. Tactical Smoke Canister (OV_SP_SMOKE_GREN, build_overhaul.py L1437-1451)
    "Capsule fumigène tactique": "Tactical Smoke Canister",
    "[Mod D20-Overhaul]\n\nConsommable sur soi (recharge : 30 s par personnage).\nDéploie un nuage de fumée dense pendant 6 s : confère l'invisibilité, rompt le ciblage des ennemis qui vous poursuivent et ouvre la cible aux attaques sournoises (l'invisibilité se dissipe dès votre première attaque).\nBonus furtivité : si vous portez un générateur de furtivité ou pouvez vous camoufler sans ceinture grâce à la Force, déclenche également l'Embuscade furtive pendant 6 s (+50 à l'attaque, coup critique confirmé garanti).\n\nPrisée des éclaireurs de la République comme des agents clandestins de la Bordure Extérieure, cette capsule libère instantanément un écran d'aérosols opaques et de paillettes thermiques qui aveugle les capteurs comme les regards. En une fraction de seconde, l'utilisateur s'efface du champ de bataille pour rompre le contact ou préparer une frappe décisive.": (
        "[Mod D20-Overhaul]\n\n"
        "Self-consumable (cooldown: 30 s per character).\n"
        "Deploys a dense smoke cloud for 6 s: grants invisibility, breaks targeting from pursuing enemies, "
        "and opens targets to Sneak Attacks (invisibility ends upon your first attack).\n"
        "Stealth bonus: if you wear a stealth field generator or can cloak without a belt through the Force, "
        "also triggers Stealth Ambush for 6 s (+50 Attack, guaranteed confirmed critical hit).\n\n"
        "Favored by Republic scouts and Outer Rim covert operatives alike, this canister instantaneously releases "
        "a screen of opaque aerosols and thermal chaff that blinds sensors and eyes alike. In a split second, "
        "the user vanishes from the battlefield to break contact or line up a decisive strike."
    ),
}
```
