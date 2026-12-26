# 1. Core Foundation, Classes & Calculation Rules

## Class Progression (Lvl 1 → 30)

| Family / Class | Powers (Lvl 30) | Feats (Lvl 30) | Free Armor Prof. (Lvl 1) | Feat Access *(selectable)* & *Auto* Bonuses |
| :--- | :---: | :---: | :--- | :--- |
| **Guardian** / *Weapon Master* / *Marauder* | **12** *(Lvl 2–30)* | **22** | **Heavy** | **Access:** Weapon Spec III *(prestige)*, Stances III |
| **Sentinel** / *Jedi Watchman* / *Assassin* | **16** *(Lvl 2–30)* | **18** | **Medium** | **Access:** Total Evasion *(prestige, Lvl 15)*, Stances III |
| **Consular** / *Jedi Master* / *Sith Lord* | **24** *(Lvl 2–30)* | **15** | **Light** | **Access:** Force Awakening II–III · *Stances III excl. Dueling locked* |
| **Soldier** *(Mandalore, Handmaiden)* | — | Companion | **Light + Med. + Heavy** | **Auto:** 3 armor profs *(Lvl 1)* · **Access:** Weapon Spec III *(Lvl 15)* |
| **Tech Specialist** *(Bao-Dur)* | — | Companion | **Medium** | **Access:** Weapon Spec III *(Lvl 15)* |
| **Scout / Scoundrel** *(Mira, Atton, Hanharr)* | — | Companion | **Light** | **Access:** Weapon Spec III *(Lvl 15)* · **Auto:** *Total Evasion* *(Scout Lvl 6: Mira, Hanharr)* |
| **T3-M4** / **G0-T0** (*ExpertDroid* shared) | **15** / **12** abil. | **11** | Droid Plating | **Auto:** 5/5 droid skills (`4→5` / `5` pts/lvl) · **Access:** Ranged Spec II |
| **HK-47** (*CombatDroid*) | **9** abil. | **16** | Droid Plating | **Auto:** 3/5 skills (*Demo, Awar, Rep*; `3` pts/lvl) · **Access:** Ranged Spec III |

## Core Build Rules (Active from Lvl 1)

- **Weapon Handling & Damage Multipliers (without feats):**
  - **Single 1H / Unarmed:** `150% STR` (melee) or `150% DEX` (ranged) — compatible with *Dueling*; **bare fists (no weapon or gloves)**: confirmed natural critical can stack with a mod critical on the same strike.
  - **Dual-Wield (1H + 1H):** `100% / 50%` STR (melee) or DEX (ranged), `-6 / -10` penalty (`-4 / -10` if balanced).
  - **Heavy Weapon (`2H`):** `200% STR` (melee) or `150% DEX` (ranged), 1 base attack.
  - **High-Rate (`HR` — double-bladed & repeating blasters):** `150% / 50%` STR or DEX, **native `-5 AC` penalty** (no two-weapon attack penalty).
- **Critical Hits:** bonus damage is **Unstoppable** *(bypasses DR)*; threat range, multiplier, and *Massive Criticals* are shown in each weapon's in-game summary block.
- **No Armor Proficiency Cascade:** unlocking any other category costs **1 single feat** (all organic classes). All **3 armor feat trees** are open to **all organic classes**.
- **Stealth & Ambush:** 1st attack within **6 s** of leaving stealth = **`+50` Atk** + **guaranteed confirmed critical** (total damage doubled, including Sneak Attack). Mid-combat: ***Tactical Smoke Canister*** (Lab, *Demolitions 8*, `300 cr`, `30 s` cd) → `6 s` invisibility + aggro drop, and re-triggers Ambush with a stealth field generator or *Force Wraith*.
- **Scaling DCs:** Grenades `10 + Lvl + INT` · Darts/Rockets `12 + Lvl + INT` · **Placed Mines** `16–20 + Lvl + INT` *(Minor→Devastating; pre-placed vanilla)* · Weapon on-hit effects `3/5/7/9 + Lvl + Attr`.
- **Level Gates:**
  - **Core martial feats & 4 Stances:** `Lvl 1 / 4 / 8`.
  - **Major trees** *(Attr Specs, Weapon Specs, Armor, Force Awakening)*: `Lvl 1 / 8 / 15` *(Extend Power: Lvl 1)*.
  - **Workbench (upgrades / shields / rockets):** `Mk I: Lvl 1` · `Mk II: Lvl 10` · `Mk III: Lvl 15` *(or `18` on 3-tier lines)* · `Mk IV / V: Lvl 20`. All base non-saber weapons + 4 plain base armors craftable at Lvl 1; 5 Masterwork T3 weapons at Lvl 20.
- **Workbench (only 1 flat damage slot per weapon):** Melee = **Power Cell** · Ranged = **Firing Chamber** · Lightsaber = **Energy Cell**.
- **Story Companion Exceptions (Lvl 15+):** **Kreia** = *Jedi Master* (*Force Awakening III*) · **Visas** = *Sith Assassin* (*Total Evasion*) · **Handmaiden** = `+10%` melee evasion (replaces *Battle Precognition*).

<!-- PAGEBREAK -->

# 2. Stances, Weapon Specializations & Attributes

## The 4 Combat Stances (`Lvl 1 / 4 / 8`)

| Stance | Weapons | Base (no feat) | Tier I (Lvl 1) | Tier II (Lvl 4) | Tier III (Lvl 8) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Dueling** | Single 1H / Unarmed | `150%` STR / DEX | `+2` Atk, Crit `+1` | `+4` Atk, Crit `+2` | `+6` Atk, Crit `+3` *(all)* |
| **Ambidexterity** | 2 weapons (1H+1H) | `100/50%`, `-6/-10` | `-6/-6`, `+2 dodge AC` | `-4/-4`, `+4 dodge AC` | `-2/-2`, `+6 dodge AC` *(non-Force)* |
| **Heavy Weapon** | `2H` weapons | `200%` STR / `150%` DEX | `+1` Atk, `215%` / `165%` | `+2` Atk, `235%` / `185%` | `+3` Atk, `250%` / `200%` *(non-Force)* |
| **High-Rate** | Double / Repeating (`HR`) | `150/50%`, `-5 AC` | `+1/+1` Dmg, `-3 AC` | `+2/+2` Dmg, `-2 AC` | `+3/+3` Dmg, `-1 AC` *(non-Force)* |

> **Dodge AC capped at `+10`:** dodge bonuses (*Ambidexterity*, *Echani Techniques III*, defensive emitters, armor AC properties…) share a **`+10`** max pool; base armor AC and allowed DEX remain counted separately.

> **Overhauled Saber Form — Ataru (Form IV):** **`-2` AC**, **`-4` bolt deflection**, **crit range `+1`**, and **`-5` Atk** *(no save, `10 rds / 60 s`)* on **1 active target only** across all bearers *(transferred on target switch, removed on form change or lightsaber unequip; opening shot from a ranged attacker unaffected)*.

## The 8 Weapon Specialization Families (`Lvl 1 / 8 / 15`)

> **Tier I (all families):** **`+2` Attack and `+2` Damage**. **DC:** `10 + Lvl + Attr` (on crit threat range) or `5 + Lvl + Attr` (per hit).

| Family | Included Weapons | Tier II (Lvl 8+) | Tier III (Lvl 15+) |
| :--- | :--- | :--- | :--- |
| **Impact Weapons** | Unarmed, Stun baton, Quarterstaff, Force pike | **Knockdown** 1 rd *(Fort, DC 10+, crit/20)* | Knockdown **2 rounds** |
| **Traditional Weapons** | Swords, Double-bladed, Gam. axe, Wookiee blade | **Armor Break:** `-3 AC` 2 rds *(Fort, DC 5+)* | **Stacks**, duration **+1 round** |
| **Resonance Weapons** | Vibroblade, Vibrosword, Double vibrosword | **Rattle:** `-4` Atk/Dmg 1 rd *(Ref, DC 5+)* | **Stacks** (`-2`/proc, cap `-8`), refreshed |
| **Laser Weapons** | Short saber, Lightsaber, Double lightsaber | **Will Break:** `-4` saves 2 rds *(Will, DC 5+)* | **No saving throw** |
| **Assault Fire** | Blaster pistol, Carbine, Repeating blaster | **No melee range penalty** | **`+1` attack/round** (main hand) |
| **Penetrating Fire** | Heavy blaster, Rifle, Bowcaster, Heavy rep. | **Knockback 3 m** *(Fort, DC 5+, max 1/rd)* | **`+5` flat Damage** / shot |
| **Tactical Fire** | Ion & Sonic pistols / rifles | **Stun** 1 rd *(Fort, DC 10+, crit/20, +droids)* | Stun **2 rounds** |
| **Assassin Fire** | Hold-out blaster, Disruptor pistol & rifle | **Sneak Attack `+2d6`** *(even without class)* | **Crit multiplier `+1`** (`×2→×3`) |

## The 6 Attribute Specializations (`Lvl 1 / 8 / 15` — organic, 1 active tree only)

| Tree (Attr.) | Tier I (Lvl 1+) | Tier II (Lvl 8+) | Tier III (Lvl 15+) |
| :--- | :--- | :--- | :--- |
| **Gamorrean Refinement** *(STR)* | `+1 STR` · `+1/2 STR mod` to **all skills** | `+2 STR` · **Gamorrean Adapter** *(portable workbench + converts 2H/HR ↔ 1H)* | `+3 STR` · **Immunity to Mind-Affecting** |
| **Echani Techniques** *(DEX)* | `+1 DEX` · **DEX replaces STR** for melee attack | `+2 DEX` · **DEX replaces STR** for melee damage | `+3 DEX` · **Compensates blocked DEX** *(effective armor/underlay cap, dodge AC under `+10`)* |
| **Zabrak Resilience** *(CON)* | `+1 CON` · **`DR +1/2 CON mod`** *(rounded up)* | `+2 CON` · **Transfusion** (`5% VP → 5% FP` / 6 s if FP < 50%, stops at 75% VP) | `+3 CON` · **`+CON mod` to all saving throws** |
| **Gand Findsman** *(INT)* | `+1 INT` · Grenade/mine dmg **`+5%`/Demo rank** | `+2 INT` · **INT replaces DEX** for ranged attack & damage | `+3 INT` · Grenades **6 m radius**, pierces *Total Evasion*, **50% non-consume** |
| **Ithorian Serenity** *(WIS)* | `+1 WIS` · **Adds `WIS mod`** to attack *(on top)* | `+2 WIS` · Saves **`+1/2 WIS mod`** · save success = `WIS mod` dmg to attacker | `+3 WIS` · **WIS replaces DEX** for AC · enemy miss = `WIS mod` dmg |
| **Twi'lek Grace** *(CHA)* | `+1 CHA` · **Companions earn 100% XP** | `+2 CHA` · **Party: `+CHA mod`** to all saves | `+3 CHA` · **AC `+CHA mod`** |

<!-- PAGEBREAK -->

# 3. Armor, Force Awakening & Feat Access Matrix

## The 4 Armor Categories (+ Aligned Droid Plating)

| Category | Base AC | Max DEX | Native DR | Workbench Slots | Role & Force Powers |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Robes & Clothing** | `0` | Unlimited *(or +5)* | `0` | 0 | **All powers** *(Dancer's Outfit: CHA to AC if CHA > DEX)* |
| **Light Armor** | **`5–6`** | **`+8 to +10`** | `0` | 1 *(Light Underlay)* | Mobility · *Speed T1–T2*, *Valor*, *Insanity T3*, *Scream T2–T3*, *Lightning T2* |
| **Medium Armor** | **`7–8`** | **`+4 to +5`** | **`DR 2/-`** | **2** *(Underlay + **Excl. Overlay**)* | Versatility & Shields · *Heal, Barrier, Battle Med., Wave/Plague T2–T3…* |
| **Heavy Armor** | **`10–11`** | **`+0 to +1`** | **`DR 4/-`** | 1 *(Full Underlay)* | Pure Tank · *Force Body, Throw Saber, Prestige, Wound/Choke T1–T2, T1 control* |
| **Droid Plating** | `5 / 7 / 10` | `+10 / +5 / +1` | `0 / 2 / 4` | — | Aligned with Light / Medium / Heavy Armor |

## The 3 Armor Feat Trees (`Lvl 1 / 8 / 15` — open to all organic classes)

| Tree (required armor) | Tier I (Lvl 1+) | Tier II (Lvl 8+) | Tier III (Lvl 15+) |
| :--- | :--- | :--- | :--- |
| **Ballistic Evasion** *(Light)* | `+10%` evasion, `+2 AC` | `+20%` evasion, `+3 AC` | `+25%` evasion, `+4 AC` |
| **Tactical Armor** *(Medium)* | `DR 1/-`, `+1 AC`, shield dur. `×2`, **belt-free stealth** | `DR 2/-`, `+2 AC`, shield absorb `×1.5`, **Stealth Run** | `DR 3/-`, `+3 AC`, shield absorb **`×2`** |
| **Juggernaut** *(Heavy)* | `DR 1/-`, all-damage immunity `+5%` | `DR 2/-`, all-damage immunity `+10%` | `DR 3/-`, all-damage immunity `+15%` |

## Force Awakening & Total Evasion

| Feat | Tiers | Access | Effect |
| :--- | :---: | :--- | :--- |
| **Empower Power** | 3 | T1: Jedi/Sith · T2: Cons./Master/Lord · T3: Master/Lord/Kreia | Offensive power damage **`+15% / +30% / +50%`** *(cost `+2 / +4 / +6 FP`)* |
| **Penetrate Power** | 3 | Same as *Empower Power* | **`+2 / +4 / +6` to DC** of offensive and control powers |
| **Extend Power** | 1 | All Jedi / Sith (Lvl 1+) | **Duration `×2`** of all Force buffs |
| **Total Evasion** | 1 | *Jedi Watchman, Sith Assassin, Visas* (Lvl 15+) · *Mira & Hanharr auto (Scout Lvl 6)* | AoE Reflex: **0 damage** on save, **½ damage** on fail *(enemy Jedi/Sith Lvl 20+ have it too)* |

## Quick Tier II & III Access Matrix

| Tree | Tier II (`Lvl 4+` or `8+`) | Tier III (`Lvl 8+` or `15+`) |
| :--- | :--- | :--- |
| **Attr Specs (6) & Armor (3)** | All organic classes | All organic classes |
| **Stance: Dueling** | All classes | All classes |
| **Stances: Ambidexterity / Heavy / HR** | All classes | **All except Consular, Jedi Master & Sith Lord** |
| **Weapon Specializations (8)** | Guardian, Sentinel, prestiges + non-Jedi | **Weapon Master, Marauder** + non-Jedi (Lvl 15+) *(T3/G0-T0: T2 max)* |
| **Force Awakening** *(Emp. / Pen.)* | **Consular, Jedi Master, Sith Lord** | **Jedi Master, Sith Lord, Kreia** (Lvl 15+) |
| **Utilities** *(Infiltrator, Sapper, Emissary)* | **T2 (Lvl 10+):** all classes *(Emissary: organic only)* | — |

## Utility Feats (`Lvl 1 / 10`) & Out-of-Combat QoL (`Lvl 4+`)

| Feat | Tier I *(Lvl 1+)* | Tier II *(Lvl 10+)* |
| :--- | :--- | :--- |
| **Infiltrator** *(all)* | Comp., Sec., Stealth class + `+2` · `+2` Ref | `+4` skills · `+4` Ref · **Deflector Cell** *(inf., `60 s` cd, `24 s`: abs. `10+(3×Lvl)/2` En.)* |
| **Sapper** *(all)* | Rep., Awar., Demo class + `+2` · `+2` Fort | `+4` skills · `+4` Fort · **Tactical Grenade** *(inf., `45 s` cd, `4 m`: `(Lvl/2)d4` Pierc., Ref ½, `-2` Ref `6 s`)* |
| **Emissary** *(organic)* | Pers., Treat class + `+3` · `+2` Will | `+5` skills · `+4` Will · **Field Injector** *(inf., `60 s` cd, `24 s`, 0 heal: `+(1+Lvl/10)` 6 attrs)* |

<!-- PAGEBREAK -->

# 4. Force Powers, Prestige & Exile's Crystal

## Force Powers — Armor Restrictions & FP Costs (`T1 / T2 / T3`)

> **10 gradual lines (bold below):** if your armor is too heavy for the cast tier, **the highest allowed tier triggers automatically and extra FP are refunded instantaneously**. All **T3** tiers scale without dice caps up to Lvl 30.

| Max Armor | Powers (FP Cost `T1/T2/T3`) & Key Changes |
| :--- | :--- |
| **Robes only** *(fixed)* | • *Force Aura / Shield / Armor* (`15/25/35`): `+2/+4/+6` AC & saves, 20 s.<br>• *Drain Life / Death Field / **Death Feast*** (`20/40/55`): `1d3/Lvl` 100% heal (Fort ½); T3 excess → temp VP 24 s. |
| **Light** *(fixed)* | • *Force Valor* (`15/30/45`): `+2/+3/+4` all 6 attrs (party) + Poison imm. T2–T3.<br>• *Force Suppression / Breach* (`20/35`) · *Force Crush* (`60`, DS): `1d8/Lvl` pure + immo 6 s (Fort ½). |
| **Medium** *(fixed)* | • *Force Barrier* & *Energy Resistance* (`15/25/35`): **DR `2/4/6`** self only, 60 s.<br>• *Cure / Heal* (`20/35/50`) · *Revitalize* (`35/50/65`: `10/20/30%` VP) · *Mind Trick/Confusion* (`15/35`).<br>• *Force Enlightenment* (`50`, LS): instant, 3 max buffs *(Speed capped at `+1 atk` in armor)*. |
| **Heavy** *(fixed)* | • *Force Body* (`0`): pay `50/40/30%` VP + **`+2/+4/+6` DC** in armor · *Deflection/Redirection* (`0`, `+2/+4` ranged AC).<br>• *Throw Lightsaber* (`15/30`): `1d4/Lvl` auto-hit (T1 Knockdown Fort, T2 3 targets ignores DR).<br>• *Drain Force* (`5/10/15`: drains `15/30/45 + Lvl` FP, ½ as dmg vs Jedi/Sith) · *Force Resistance/Immunity* (`20/35`). |
| **Gradual: Robes (T3)** | • ***Speed*** (`15/30/45`): **Light (T1–T2)** `+1 atk` / **Robes (T3)** `+2 atk`.<br>• ***Wound / Choke / Kill*** (`15/30/45`): **Heavy (T1–T2)** / **Robes (T3)** — `1d4/1d6/1d8/Lvl` + stun 6 s T2–T3 (Fort ½).<br>• ***Stun / Stasis / Stasis Field*** (`15/30/50`): **Heavy (T1)** / **Med. (T2)** / **Robes (T3)** — T3 36 s, Fort `-3` DC/rd.<br>• ***Shock / Lightning / Storm*** (`15/30/50`): **Med. (T1)** / **Light (T2)** / **Robes (T3)** — `1d6/Lvl`, Reflex ½, 0 FP drain. |
| **Gradual: Light (T3)** | • ***Battle Meditation*** (`20/35/50`): **Heavy (T1)** / **Med. (T2)** / **Light (T3)** — T1 saves `±½ CHA` (`10 m`, 20 s), T2 `+CHA` Atk (`15 m`), T3 `+½ CHA` Dmg (`30 s`).<br>• ***Fear / Horror / Insanity*** (`15/25/45`): **Heavy (T1)** / **Med. (T2)** / **Light (T3)** — `-4/-6/-8` Atk + `Lvl`/rd, 24 s (Will: 6 s).<br>• ***Force Scream*** (`15/25/40`): **Med. (T1)** / **Light (T2–T3)** — `1d3/1d4/1d4/Lvl` + `-2/-4/-6` attrs (Will ½). |
| **Gradual: Med. (T3)** | • ***Push / Whirlwind / Wave*** (`15/25/40`): **Heavy (T1)** / **Med. (T2–T3)** — T3 AoE Whirlwind 6 m 12 s (`2×Lvl`, Ref ½).<br>• ***Slow / Affliction / Plague*** (`15/25/35`): **Heavy (T1)** / **Med. (T2–T3)** — Contagious disease 42 s, `-3/-6/-9` attrs, Fort/6 s.<br>• ***Stun / Disable / Destroy Droid*** (`10/20/35`): **Heavy (T1)** / **Med. (T2–T3)**. |

## The 6 Prestige Powers (auto Prestige Lvl 1 / 5 / 9) & Exile's Crystal

| Prestige Class | Prestige Power (T1 / T2 / T3) | Exile's Crystal Bonus *(stacks with Base Class)* |
| :--- | :--- | :--- |
| **Jedi Weapon Master** | **Force Scar** *(Heavy, `20/30/40` FP, 30 s)*: `+2/4/6%` VP/rd, `+1/2/3` saves, Fear/Stun imm. (T2), Para (T3) | On hit: `+1` Atk & `+1` AC (2 rds, stacks `+5`) |
| **Sith Marauder** | **Force Stigma** *(Heavy, `20/30/40` FP, 30 s)*: `+2/4/6` STR/DEX, `+1` atk/rd, Stasis/Para imm. (`-5%` VP/rd, stop ≤ 25%) | On hit: heal `+1%` max VP |
| **Jedi Watchman** | **Unbound from the Force** *(Heavy, Passive)*: `+1` / 8 ranks on 4 skill pairs (cap `+3/5/7`), T2 `+25%` cons., T3 Force Res `15+Lvl` | `+3` to all skills |
| **Sith Assassin** | **Force Wraith** *(Med., Passive)*: `+4/8/12` Stealth, T1 belt-free stealth, T2 ambush `+2d6`+Stun, T3 kill → crit + `25%` evas. | Massive Criticals `+2d6`, crit threat `+1` |
| **Jedi Master** | **Echo of Bonds** *(Heavy, `25/35/45` FP)*: shares self buffs (T1 ally, T2 party, T3 + healing, ignores armor limits) | `+2` power DC, buff duration `+25%` |
| **Sith Lord** | **Force Rend** *(Heavy, `25/35/45` FP, 45 s, 15 m)*: `-2/-4/-6` Atk, Saves & AC to enemies *(Will negates)* | `+2` power DC, FP Regen `+3` |

> **Exile's Crystal:** scaling stats *(customizable via Kreia)*: **Lvl 1–14** `+2/+1` · **Lvl 15–21** `+4/+2/+1` · **Lvl 22+** `+6/+4/+2`. **Base Class:** *Guardian* `+1 VP/Lvl, +1 Atk` · *Sentinel* `+1 Atk/AC/Saves` · *Consular* `-10% FP cost`.

<!-- PAGEBREAK -->

# 5. Droids — T3-M4, G0-T0 & HK-47

## Unique Feats (Auto), Energy Economy & Interface

| Droid | Unique Feat *(auto tiers)* | Max Reserve *(L1/8/16)* | Unique Feat Effects |
| :--- | :--- | :---: | :--- |
| **T3-M4** | **Astromech Overclock I–III** *(Lvl 1 / 10 / 18)* | **`3 → 4 → 5`** | Unlimited portable workbench in dialogue · PC Aura **`+2/+4/+6` Repair & Comp.** · **`+1/+2/+3` DC** droid abilities |
| **G0-T0** | **Exchange Network I–III** *(Lvl 1 / 10 / 18)* | **`2 → 3 → 4`** | PC Aura **`+2/+4/+6` Sec., Awar. & Stealth** · **AC from `max(INT, DEX)`** *(plating cap)* · **Party crit immunity** |
| **HK-47** | **Assassination Protocol I–III** *(Lvl 1 / 11 / 17)* | **`1 → 2 → 3`** | **Sneak Attack `+1d6/+2d6/+3d6`** · PC Aura **`+2/+4/+6` Persuade** · **`+1` charge on confirmed crit** *(1/2/3× combat, L1/12/22)* |

- **Usage:** equip **`Droid Tactical Interface`** (3 free unsellable copies added to your inventory) in the droid shield slot (standard deflector shields remain unchanged). Automatic level-up upgrade (2-step `[View details]` → `[Confirm installation]`).
- **Energy:** **`1` charge / use** (T1/T2/T3) · **`0` regen in combat** *(excl. HK-47 crit)* · **`+1` charge / 15 s out of combat** · **full recharge** on area transition. **`DC = 10 + Droid Lvl + INT mod`** *(+ `+1/+2/+3` T3-M4)* · `1 round = 3 s`.

## The 9 Droid Abilities × 3 Tiers (`Lvl 1 / 8 / 15`)

| # | Ability | Tier I *(Lvl 1+)* | Tier II *(Lvl 8+)* | Tier III *(Lvl 15+)* |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **EMP Pulse** | 1 target (`15 m`). Shatters shield + `1d6+1d4/2 Lvl` Ion *(Ref ½)* + **`40%`** max shield pure. | `6 m` AoE. Shatters all shields + `1d6+1d4/2 Lvl` *(Ref ½)* + **`60%`** max shield pure. | `6 m` AoE, **`80%`** max shield *(cap `100`)*. Shattered & droids: **Stun `6 s`** *(Fort)*. |
| 2 | **Targeting Beacon** *(18 m, 0 save)* | `12 s`. Party **`+2` Atk**. | `15 s`. Party **`+3` Atk** + **ignores `50%` DR** *(non-stack., cap DR)*. | `18 s`. **`+4` Atk** + **ignores `75%` DR** + **`+1` crit.** + **auto-transfer** on death. |
| 3 | **Nanobot Swarm** *(`12 s`, 4×/`3 s`)* | Self: **`3+Lvl/2`** VP/tick + purges stun/disable. | Party `6 m`: **`3+Lvl/2`** (+INT t1) + purges Poison/Stun/Fear. | Party `6 m`: **`4+Lvl/2`** (+INT t1) + `6 s` imm. Org. foes: Fort or **Poison `12 s`** (`1d6+Lvl/4`, `-2` Atk/Saves). |
| 4 | **Deploy Turret** *(`18 s`, untargetable, 0 FF)* | Single-target laser (`15 m`, Atk `Lvl+INT`): **`1d6+Lvl/3`** Energy. | Gatling: burst up to **`3` foes (`8 m`)**: **`1d8+Lvl/3`** Energy. | Explosive Gatling: **`4` foes (`8 m`)** **`1d10+Lvl/2`** + **end blast `5 m`** `1d6/2 Lvl` *(Ref ½)* & `-50%` spd `6 s` *(Fort)*. |
| 5 | **Magnetic Anchor** *(`15 m`)* | `6 m`. Pulls *(Fort)* + `1d4/3 Lvl` Bludgeoning. | `6 m`. Pull + dmg + **immo `6 s`** *(Fort: slowed `3 s`)*. | `8 m`. Pull + **immo `9 s`** + **`-4` Ref** *(on save: `-2` Ref `6 s`)*. |
| 6 | **Optical Overload** *(`6 m`, `12 m`, Ref)* | `6 s`: **Flat-footed** *(Sneak Attack even from front)*. | `9 s`: **Flat-footed** + **`-4` Atk**. | `9 s`: **Flat-footed** + **`-6` Atk** *(on save: `-2` Atk `6 s`)*. |
| 7 | **Chain Discharge** *(`15 m`, `6 m` jump, Ref ½)* | +`2` jumps (3 max). `1d6/2 Lvl` Elec. (`+50%` vs droids). | +`3` jumps (4 max). `1d6/2 Lvl+INT` (`+50%` droids/heavy) + **interrupts**. | +`4` jumps (5 max). `1d8/2 Lvl+INT` + **interrupts** + **Stun `3 s`** *(Fort)*. |
| 8 | **Deflection Dome** *(Energy/Sabers/Elec/Fire/Ion)* | `4 m`, `15 s`. Absorbs **`20+2×Lvl`** / ally *(not physical)*. | Party `10 m`, `18 s`. Absorbs **`30+3×Lvl`** / ally. | Party `12 m`, `21 s`. Absorbs **`40+4×Lvl`** + **reflects `25%`** energy dmg *(melee & ranged)*. |
| 9 | **Cutting Beam** *(`12 m`, `9 s`/3 rds, immo `-4` AC, 0 save)* | `1d6/2 Lvl` Plasma / rd × 3. | **Ignores `50%` DR** *(non-stack.)*: `1d6 / 1d8 / 1d10` / 2 Lvl. | **Ignores `50%` DR**: `(1d6/1d8/1d12)/2 Lvl + INT`. Full 3 rds: **`-4` AC & `-4` DR `12 s`**. |

<!-- PAGEBREAK -->

# 6. Workbench, Upgrades & Enemy Profiles

## Workbench Slot Roles *(only 1 flat damage slot per weapon)*

> **Crafting gates:** `Mk I: Lvl 1` · `Mk II: Lvl 10` · `Mk III: Lvl 15` *(or `18` on 3-tier lines)* · `Mk IV / V: Lvl 20`. Upgrade damage caps: **`+2`** early · **`+5`** mid · **`+10`** late game.

| Category | Upgrade Slot | Strict Role & Available Bonuses |
| :--- | :--- | :--- |
| **Melee** | **Grip** | `+Attack`, `+AC`, or `+Saves` *(zero flat damage)* |
| **Melee** | **Edge** | `Keen` (crit threat ×2), `Massive Criticals`, **on-hit effects** *(Slow, Stun, Para)*, `vs Droids` *(zero regular damage)* |
| **Melee** | **Power Cell** | **Only slot for regular flat damage in melee** *(Slashing, Energy, Ion, Sonic)* |
| **Ranged** | **Scope** | `+Attack`, `Keen`, **on-hit effects** *(Stun, Slow)* *(zero flat damage)* |
| **Ranged** | **Power Pack** | `Massive Criticals`, `Ion / vs Droids`, or light flat energy (`+1` to `+3` max) |
| **Ranged** | **Firing Chamber** | **Only slot for heavy flat damage** *(up to `+5` / `+1d6`)* and accuracy |
| **Lightsaber** | **Emitter** | `+AC`, `Blaster Bolt Deflection`, **on-hit effects** *(Stun, Horror)* *(zero flat damage)* |
| **Lightsaber** | **Lens** | `+Attack`, `Keen`, `Massive Criticals`, `Blaster Bolt Deflection` *(zero regular damage)* |
| **Lightsaber** | **Energy Cell** | **Only slot for regular flat damage on sabers** *(Energy, Electrical, Ion)* |
| **Lightsaber** | **Crystals (×2)** | `+Attributes`, `VP/FP Regen`, `+Atk`, `+AC`, `Deflection`, `Keen`, `vs Alignment/Droids`, on-hit effects *(0 generic damage)* |
| **Armor** | **Underlays (30)** | **Light:** 15 common (*Environmental, Biorestorative, Armorweave*) · **Med./Heavy:** +15 armored (*Strengthening, Flexible, Durasteel*) |
| **Armor** | **Overlays (30)** | **Exclusive to Medium Armor** *(8 lines T1→T4: cross-immunities, saves, stealth, CC immunities, defense)* |

## Defensive Profiles of the 6 Enemy Families & Bosses *(scaling with your Level)*

> **Tactical Scan (free, `0 FP`, all classes/armor, PC only):** 3rd slot above an enemy — displays **VP, AC, evasion, DR, resistances & immunities** while pausing the game (1 round in combat).

| Family / Target | Key Defenses *(scaling)* | Weaknesses | Recommended Counters |
| :--- | :--- | :--- | :--- |
| **Bosses & Sub-Bosses** | **Passive all-damage DR:** `1 + 0.25 × Lvl` *(cap **`DR 8`**)* · Target pace `5–10 rds` | No scripted phases | *Armor Break*, *Beacon/Cutting Beam* (droids), *Throw Saber II*, *Force Crush* |
| **Sith & Dark Jedi** | **Force Res:** `10 + 1.40 × Lvl` · **Will:** `+1` to `+6` · **Total Evasion** at **Lvl 20+** · *Drain Force* | `0` DR · Average Fort | Direct saber/blaster damage, **Fortitude** powers (*Plague, Stasis*), *Force Breach*, *Penetrate Power* |
| **Soldiers & Mercs** | Light/Med. armor (`DR 2/-`) · **Energy/Fire Res:** `5% + 1%/Lvl` *(cap `35%`)* · Elite shields | Low Will · Phys/Ion/Sonic | Physical melee, shield-breaker grenades/EMP, mind powers (*Insanity*) |
| **Mandalorians** | Heavy armor (`DR 4/-`) · **Energy/Fire Res:** `30% + 1.5%/Lvl` *(cap **`75%`**)* · Stims | **`0` Force Res** · Low Will · Phys/Ion | Force powers (*Storm, Insanity, Stasis*), **physical** weapons (*Armor Break*), Ion/Sonic |
| **Beasts & Creatures** | **Physical DR only:** `1 + 0.50 × Lvl` *(cap **`DR 15/-`**)* · High Fort · Fear imm. (apex) | **Very low Will** · **`0` Energy/Elec/Fire DR** | **Lightsabers, blasters**, *Lightning/Storm*, Fire/Plasma, *Beast Confusion* |
| **Droids** | Mechanical immunities *(Mind, Poison, Drain)* · Elite shields | **Ion & Electrical** | Ion weapons/grenades, *Destroy Droid*, *Lightning*, *EMP Pulse / Chain Discharge* |
| **Sith Assassins** | Stealth + *Uncanny Dodge* · **Evasion:** `10% + 0.5%/Lvl` *(cap `25%`)* · **Ref:** `+1` to `+5` | Low VP, `0` DR · **Low Fort** | **Fortitude** powers (*Plague, Stasis*), direct damage & crowd control |
