# 3. Armor, Shields & Defenses

[← Previous: Feats & Specializations](02_feats_stances_and_specializations.md) | [Introduction](README.md) | [Next: Force Powers →](04_force_powers.md)

---

## A Clear Identity for Every Armor Category

In vanilla KotOR 2, wearing armor as a Jedi was almost always a trap: it blocked most Force powers while providing less Defense than simple robes with high Dexterity.

**D20 Overhaul** gives **every armor category** a distinct role through **native Damage Reduction (DR)**, updated Defense and Max DEX caps, tailored workbench slots, and **three dedicated armor feat trees**.

| Category | Base AC *(before → after)* | Max DEX *(before → after)* | Native DR *(Physical & Energy)* | Workbench Upgrade Slots | Allowed Force Powers |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Robes & Clothing** *(Unarmored)* | `0` *(unchanged)* | Unlimited *(except restrictive robes +5)* | **0** | None *(0 slots)* | **All powers** *(defense relies on temporary buffs: Force Armor, Speed, Valor)* |
| **Light Armor** | `4–5` → **`5–6`** | `+4/+5` → **`+8 to +10`** | **0** | **1 slot**: Light Underlay only *(15 pieces)* | Light-compatible powers *(allows **Speed T1–T2** [`+1 atk/rd`] & Valor; blocks Speed T3, Force Armor, Stasis, Storm, Kill, Drain Life)* |
| **Medium Armor** | `6–7` → **`7–8`** | `+2/+3` → **`+4 to +5`** | **DR `2/-`** | **2 slots**: Full Underlay *(same as Heavy)* + **exclusive reinforced Overlay** *(30 pieces)* | Medium-compatible powers *(Heal, Revitalize, Barrier, Energy Resistance, Plague, Push/Wave, Battle Meditation, Enlightenment…)* |
| **Heavy Armor** | `8–9` → **`10–11`** | `0/+1` → **`+0 to +1`** | **DR `4/-`** | **1 slot**: Full Underlay *(30 pieces)* | Heavy-compatible powers *(Force Body, Throw Lightsaber, Force Resistance, Drain Force, Deflection, Prestige Ultimates)* |

> **Free Starting Armor Proficiencies (Level 1):** Jedi classes now start with armor proficiencies automatically — **Jedi Guardian** (*Light, Medium, and Heavy*), **Jedi Sentinel** (*Light and Medium*), and **Jedi Consular** (*Light*).

> **No More Light Armor Exceptions:** **Armored Flight Suits (Ubese)** and **Zeison Sha / Jal Shey Armors** no longer bypass Force power restrictions as they did in vanilla — they now follow the exact same rules as all other Light Armors.

> **Dancer's Outfit (`Slave_Outfit`):** this unarmored outfit has a unique exception — it applies your **Charisma (CHA) modifier** to AC instead of Dexterity *(when CHA > DEX)*, while allowing all Force powers.

> **Droid Plating** (T3-M4, G0-T0, HK-47): aligned with the same defensive tiers as organic armor — **Light Plating** (**`AC 5`**, **`DEX +10`** cap, `DR 0`), **Medium Plating** (**`AC 7`**, **`DEX +5`** cap, **`DR 2/-`**), and **Heavy Plating** (**`AC 10`**, **`DEX +1`** cap, **`DR 4/-`**).

> **In-game tagging:** every armor and robe preserves its vanilla description followed by a `[Mod D20-Overhaul]` block stating its category, native DR, and allowed Force power tier.

> **Level-1 Craftable Base Armors:** so you never have to rely on early-game loot RNG, **4 plain base armors** (one per category: *Simple Exile Robe*, *Standard Light Suit*, *Standard Medium Armor*, *Standard Heavy Armor*) are craftable at the workbench from **Level 1** (*Repair 2–5*, `60`–`160` cr). The three armored pieces have `-1 AC` compared to standard models (the robe remains `AC 0`) while keeping the native DR and full upgrade slots of their category.

---

## Why Does Medium Armor Have Exclusive Upgrades?

Medium armor is designed around a distinct identity as **tactical, high-tech battle gear**: while Light armor prioritizes agility and Heavy armor focuses on raw plating, Medium armor's modular frame accommodates two complementary components. At the workbench, each category upgrades differently:
- **Light Armor (1 slot — Light Underlay)**: access to the **15 light underlays** (*Environmental*, *Biorestorative*, *Armorweave*).
- **Heavy Armor (1 slot — Full Underlay)**: access to all **30 underlays** (*common* + *Strengthening STR/CON*, *Flexible Max DEX*, *Durasteel Physical*).
- **Medium Armor (2 slots — Full Underlay + exclusive reinforced Overlay)**: without needing any feat, Medium armor shares **all 30 underlays with Heavy armor** and adds exclusive access to **30 reinforced overlays** (*8 lines* combining cross-resistances/immunities, saves, stealth, crowd-control immunities, and defensive reinforcements). It is the ultimate versatile, modular armor!

---

## The 3 Armor Feat Trees

Each armor category now has its own **3-tier feat tree** (Levels 1, 8, and 15). Bonuses apply whenever you wear armor of the matching category.

### 1. Ballistic Evasion *(Light Armor — Mobility & Evasion)*
*Ideal for agile duelists and scouts who rely on avoiding incoming hits altogether.*

| Tier | Prerequisites | Effect |
| :---: | :--- | :--- |
| **Ballistic Evasion I** | Lvl 1+, Light Armor Proficiency | **`+10%` evasion**, **`+2 AC`** |
| **Ballistic Evasion II** | Lvl 8+, Tier I, Guardian / Sentinel / prestiges *(or Soldier/Scout/Scoundrel)* | **`+20%` evasion**, **`+3 AC`** |
| **Ballistic Evasion III** | Lvl 15+, Tier II, Weapon Master / Marauder / Watchman / Assassin *(or Soldier/Scout/Scoundrel Lvl 15+; Visas Lvl 15+)* | **`+25%` evasion**, **`+4 AC`** |

### 2. Tactical Armor *(Medium Armor — Shields & Stealth)*
*Ideal for engineers, hybrids, and stealth builds: supercharges energy shields and enables belt-free stealth in Medium armor.*

| Tier | Prerequisites | Effect |
| :---: | :--- | :--- |
| **Tactical Armor I** | Lvl 1+, Medium Armor Proficiency | **`DR 1/-`**, **`+1 AC`**, **shield duration `+100%`**, **stealth without a stealth belt** *(while in Medium armor)* |
| **Tactical Armor II** | Lvl 8+, Tier I, Sentinel / Watchman / Assassin *(or Scout/Scoundrel/Tech Specialist)* | **`DR 2/-`**, **`+2 AC`**, **shield absorption `+50%` (`×1.5`)**, grants **Stealth Run** *(while in Medium armor)* |
| **Tactical Armor III** | Lvl 15+, Tier II, Watchman / Assassin *(or Scout/Scoundrel/Tech Specialist Lvl 15+; Visas Lvl 15+)* | **`DR 3/-`**, **`+3 AC`**, **shield absorption doubled (`×2`)** |

### 3. Juggernaut *(Heavy Armor — Pure Tank)*
*Ideal for frontline bruisers who want to shrug off punishment.*

| Tier | Prerequisites | Effect |
| :---: | :--- | :--- |
| **Juggernaut I** | Lvl 1+, Heavy Armor Proficiency | **`DR 1/-`**, **`+5%` immunity to all damage** |
| **Juggernaut II** | Lvl 8+, Tier I, Guardian / Weapon Master / Marauder *(or Soldier)* | **`DR 2/-`**, **`+10%` immunity to all damage** |
| **Juggernaut III** | Lvl 15+, Tier II, Weapon Master / Marauder *(or Soldier Lvl 15+)* | **`DR 3/-`**, **`+15%` immunity to all damage** |

> **How much can a Juggernaut soak?**
> Combining native Heavy Armor DR (`4/-`), *Juggernaut III* (`3/-`), and *Improved Toughness* (`2/-`) gives **`DR 9/-` + `15%` immunity to all damage** (with no artificial cap on gear resistances). Against squads of regular enemies, you become virtually indestructible!

---

[← Previous: Feats & Specializations](02_feats_stances_and_specializations.md) | [Introduction](README.md) | [Next: Force Powers →](04_force_powers.md)
