# In-Game Texts (EN) — Droid Overhaul (T3-M4, G0-T0, HK-47)

> **Status**: Phase 1 Deliverable (`Traducteur-EN`) — mirror of [`textes_refonte_droides.md`](../../../csv/fr/textes_refonte_droides.md) (90 in-game blocks, synced 2026-12-06).
> **Mechanical source**: [`spec_refonte_droides_2026-12-03.md`](../../Equilibrage/content/spec_refonte_droides_2026-12-03.md) (validated Steps 1 to 6).
> **Editorial compliance**: all in-game text blocks (`text` fences) are **strictly Windows-1252 (CP1252) / pure ASCII** (`<=`, `>=`, `->`, ASCII `'` and `"`, hyphen `-`, d20 dice notation, canonical EN stat order `STR, DEX, CON, INT, WIS, CHA`, and zero references to any other feat).

---

## 1. Unique Droid Feats (3 feats x 3 tiers = 9 entries)

### 1.1 T3-M4 — Astromech Overclock (auto tiers: Lvl 1 / 10 / 18)

#### Astromech Overclock I
```text
[Mod D20-Overhaul]

Effects (Passive, T3-M4): Unlimited portable workbench accessible via dialogue; aura (+2 Repair and Computer Use for the main character); +1 DC to T3-M4's droid abilities.

Over the years spent aboard the Ebon Hawk and through countless emergency repairs, T3-M4 has accumulated far more tools than his factory specification allows. His internal compartments house a genuine makeshift workbench, while his technical assistance routines sharpen the precision of both his own subroutines and his companion's work.
```

#### Astromech Overclock II
```text
[Mod D20-Overhaul]

Effects (Passive, T3-M4): Unlimited portable workbench accessible via dialogue; aura (+4 Repair and Computer Use for the main character); +2 DC to T3-M4's droid abilities.

Pushing his auxiliary circuits well beyond the factory tolerances of the T3 series, the astromech recalibrates his own processors on the fly. His instant diagnostics guide every weld and computer intrusion, while his tactical pulses become markedly harder to resist.
```

#### Astromech Overclock III
```text
[Mod D20-Overhaul]

Effects (Passive, T3-M4): Unlimited portable workbench accessible via dialogue; aura (+6 Repair and Computer Use for the main character); +3 DC to T3-M4's droid abilities.

A masterpiece of jury-rigged engineering and unwavering loyalty, T3-M4 now operates as both a mobile workshop and a cutting-edge electronic warfare node. No digital lock or damaged system resists him for long, and his own combat modules run at peak output.
```

---

### 1.2 G0-T0 — Exchange Network (auto tiers: Lvl 1 / 10 / 18)

#### Exchange Network I
```text
[Mod D20-Overhaul]

Effects (Passive, G0-T0): Aura (+2 Security, Awareness, and Stealth for the main character); AC calculated using the higher of INT or DEX modifier (subject to armor Max DEX bonus); critical hit immunity for the entire party while G0-T0 is active.

Permanently linked to the Exchange's intelligence networks, G0-T0 watches over his associates like a strategic investment. His counter-espionage sensors anticipate every blind spot on the battlefield and compute each trajectory to prevent any fatal blow against the party.
```

#### Exchange Network II
```text
[Mod D20-Overhaul]

Effects (Passive, G0-T0): Aura (+4 Security, Awareness, and Stealth for the main character); AC calculated using the higher of INT or DEX modifier (subject to armor Max DEX bonus); critical hit immunity for the entire party while G0-T0 is active.

Linked to his encrypted Outer Rim relays, G0-T0 cross-references security codes, patrol profiles, and ballistic models in real time. His armored sphere pivots a fraction of a second before impact, while his cold warnings keep his associates out of reach of critical strikes.
```

#### Exchange Network III
```text
[Mod D20-Overhaul]

Effects (Passive, G0-T0): Aura (+6 Security, Awareness, and Stealth for the main character); AC calculated using the higher of INT or DEX modifier (subject to armor Max DEX bonus); critical hit immunity for the entire party while G0-T0 is active.

Unrivaled master of covert surveillance and risk management, G0-T0 turns every skirmish into an operation calculated down to the last credit. No security flaw escapes his analysis, pure intellect governs his evasion, and the entire party remains completely shielded from critical hits.
```

---

### 1.3 HK-47 — Assassination Protocol (auto tiers: Lvl 1 / 11 / 17)

#### Assassination Protocol I
```text
[Mod D20-Overhaul]

Effects (Passive, HK-47): Sneak Attack +1d6; aura (+2 Persuade for the main character); micro-regeneration (+1 energy charge on a confirmed critical hit, max 1 time per combat, without exceeding max reserve).

Assembled to serve as both protocol translator and high-precision assassin, HK-47 wields diplomatic etiquette with a chilling politeness that smooths over many negotiations. In the field, his intimate grasp of organic anatomy lets him exploit the slightest opening and siphon a usable power surge whenever he lands a devastating shot.
```

#### Assassination Protocol II
```text
[Mod D20-Overhaul]

Effects (Passive, HK-47): Sneak Attack +2d6; aura (+4 Persuade for the main character); micro-regeneration (+1 energy charge on a confirmed critical hit, max 1 time per combat, rising to 2 times from Lvl 12, without exceeding max reserve).

HK-47's combat routines grow sharper as memories of past hunts resurface. His menacing presence weighs heavily on any parley, his shots systematically target the vital organs of caught-off-guard foes, and his capacitors recycle the energy unleashed by a critical hit even more efficiently.
```

#### Assassination Protocol III
```text
[Mod D20-Overhaul]

Effects (Passive, HK-47): Sneak Attack +3d6; aura (+6 Persuade for the main character); micro-regeneration (+1 energy charge on a confirmed critical hit, max 2 times per combat, rising to 3 times from Lvl 22, without exceeding max reserve).

An assassin-protocol unit operating at full potential, HK-47 embodies the perfect synthesis of intimidating diplomacy and methodical elimination. Every blind spot becomes a death sentence for his targets, and every critical shot feeds directly into his tactical reserves to prolong the carnage.
```

---

## 2. Droid Abilities (9 abilities x 3 Tiers = 27 entries)

> **Shared mechanical reminder**: flat cost of **`1 charge`** (regardless of Tier) · **`DC = 10 + Droid Level + INT mod`** · `1 round = 3 s` · unlock tiers **`Lvl 1 / 8 / 15`**.
> **Short button names**: designed for the Tactical Console and Level-Up Upgrade Dialogue (`<= 28` characters).

---

### 2.1 EMP Pulse / Shield Breaker

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
EMP Pulse I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 1 target (15 m range). Destroys active shield with no saving throw. Deals 1d6 + 1d4/2 Lvl Ion damage (Reflex half) + 40% of the shattered shield's maximum capacity as pure Ion damage (no save).

A focused electromagnetic discharge implodes the target's shield generator, turning its own stored energy against its bearer.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
EMP Pulse II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 6 m radius (15 m range). Destroys all active shields in the area with no saving throw. Deals 1d6 + 1d4/2 Lvl Ion damage (Reflex half) + 60% of each shattered shield's maximum capacity as pure Ion damage (no save).

The EMP wave sweeps across an entire squad, blowing out deflector fields in unison in a shower of crackling arcs.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
EMP Pulse III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 6 m radius (15 m range). Destroys all active shields with no save. Deals 1d6 + 1d4/2 Lvl Ion damage (Reflex half) + 80% of each shattered shield's maximum capacity (capped at 100 bonus damage, no save). Targets whose shields shatter and droids: stunned for 6 s (Fortitude negates).

A military-grade ionic overload that vaporizes shields, turns most of their maximum charge back on them, and locks overloaded targets and enemy droids in place.
```

---

### 2.2 Targeting Beacon

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Targeting Beacon I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 1 target (18 m range, no save), duration 12 s (4 rounds). Entire party gains +2 Attack against the marked target.

A telemetry beam locks onto the opponent's movements and continuously relays their coordinates to the party's weapons.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Targeting Beacon II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 1 target (18 m range, no save), duration 15 s (5 rounds). Entire party gains +3 Attack and ignores 50% DR against the marked target (does not stack with other DR reductions; highest applies, capped at the target's actual DR).

Military ballistic algorithms map armor seams and structural weak points, guiding every strike straight through the target's defenses.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Targeting Beacon III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 1 target (18 m range, no save), duration 18 s (6 rounds). Entire party gains +4 Attack, ignores 75% DR (does not stack with other DR reductions; highest applies, capped at the target's actual DR), and gains +1 threat range against the target. If the target dies, the beacon automatically transfers to the nearest enemy.

An autonomous tactical lock that exposes every vital flaw and jumps instantly to the next threat the moment its prey falls.
```

---

### 2.3 Nanobot Swarm

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Nanobot Swarm I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Self, duration 12 s (4 pulses, 1 every 3 s). Repairs 3 + Lvl/2 VP per pulse and purges Stun and Disable.

A cloud of maintenance micro-drones deploys across the droid's chassis, welding damaged plating and resetting locked circuits.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Nanobot Swarm II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Party (6 m radius), duration 12 s (4 pulses, 1 every 3 s). Heals/repairs 3 + Lvl/2 VP per pulse (+ INT mod on the 1st pulse) and purges Poison, Stun, and Fear.

Medical and mechanical nanobots disperse around the party, sealing organic wounds and burned circuits alike while neutralizing toxins and neural shock.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Nanobot Swarm III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Party (6 m radius), duration 12 s (4 pulses, 1 every 3 s). Heals/repairs 4 + Lvl/2 VP per pulse (+ INT mod on the 1st pulse), purges Poison, Stun, and Fear, and grants 6 s immunity to those effects. Organic enemies (6 m): Fortitude or Poisoned for 12 s (1d6 + Lvl/4 damage/pulse, -2 Attack and saves).

A cutting-edge dual-purpose swarm: restorative and immunizing for allies, it injects a corrosive neurotoxin into any organic foe entering its perimeter.
```

---

### 2.4 Deploy Turret

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Deploy Turret I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Deploys an autonomous light laser fire-support turret (untargetable) for 18 s (max 1 active, no friendly fire). 1 single-target shot/round (15 m range, Attack Lvl + INT mod): 1d6 + Lvl/3 Energy damage.

The droid deploys a light autonomous fire-support turret that locks onto hostile targets without ever endangering the party.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Deploy Turret II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Deploys an autonomous Gatling fire-support turret (untargetable) for 18 s (max 1 active, no friendly fire). Multi-target burst/round sweeping up to 3 enemies within an 8 m radius (Attack Lvl + INT mod): 1d8 + Lvl/3 Energy damage.

An autonomous rotary-barrel support platform that sweeps an entire sector with sustained fire to shatter enemy formations.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Deploy Turret III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Deploys an autonomous explosive Gatling fire-support turret (untargetable) for 18 s (max 1 active, no friendly fire). Multi-target burst/round sweeping up to 4 enemies within an 8 m radius (Attack Lvl + INT mod): 1d10 + Lvl/2 Energy damage. Explodes when its duration ends (5 m radius): 1d6/2 Lvl Fire/Energy damage (Reflex half) and Slowed -50% for 6 s (Fortitude negates).

A heavy autonomous support battery fitted with an end-of-cycle charge: after raking the front line with energy bursts, its unstable power cell detonates right in the middle of enemy ranks.
```

---

### 2.5 Magnetic Anchor

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Magnetic Anchor I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 6 m radius (15 m range). Pulls enemies toward the center (Fortitude negates pull) and deals 1d4/3 Lvl Bludgeoning damage.

A gravito-magnetic projector opens a brutal gravity well that rips foes out of cover and slams them into one another.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Magnetic Anchor II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 6 m radius (15 m range). Pulls enemies toward the center, deals 1d4/3 Lvl Bludgeoning damage, and immobilizes them for 6 s (2 rounds) on a failed Fortitude save (slowed 3 s on a successful save).

The magnetic tension stays locked to the floor after impact, pinning targets caught in the field to deliver them to the party's attacks.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Magnetic Anchor III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 8 m radius (15 m range). Pulls enemies toward the center, deals 1d4/3 Lvl Bludgeoning damage, immobilizes them for 9 s (3 rounds), and inflicts -4 Reflex on a failed Fortitude save (on a successful save: -2 Reflex for 6 s).

A gravity generator crushes a wide zone under an intense containment field, pinning the enemy and stripping away any hope of evasion.
```

---

### 2.6 Optical Overload

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Optical Overload I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 6 m radius (12 m range), duration 6 s (2 rounds). Failed Reflex save: target is flat-footed (loses DEX bonus to AC and becomes vulnerable to Sneak Attack, even from the front).

A broad-spectrum strobe flash overwhelms organic retinas and photoreceptors alike, leaving targets disoriented and wide open.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Optical Overload II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 6 m radius (12 m range), duration 9 s (3 rounds). Failed Reflex save: target is flat-footed (loses DEX bonus to AC, vulnerable to Sneak Attack, even from the front) and suffers -4 Attack.

The luminous pulse is paired with infrared and acoustic jamming that wrecks all offensive coordination among blinded foes.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Optical Overload III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 6 m radius (12 m range), duration 9 s (3 rounds). Failed Reflex save: target is flat-footed (loses DEX bonus to AC, vulnerable to Sneak Attack, even from the front) and suffers -6 Attack. Successful Reflex save: -2 Attack for 6 s.

A blinding photonic detonation so intense that even fighters who manage to avert their eyes suffer lingering targeting interference.
```

---

### 2.7 Chain Discharge

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Chain Discharge I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 15 m range, 6 m jump (primary target + 2 jumps, 3 targets max). Deals 1d6/2 Lvl Electrical damage (+50% vs droids). Reflex half.

A high-voltage arc leaps from the droid's emitter and jumps from foe to foe, especially devastating against metallic chassis.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Chain Discharge II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 15 m range, 6 m jump (primary target + 3 jumps, 4 targets max). Deals 1d6/2 Lvl + INT mod Electrical damage (+50% vs droids and heavy armor) and interrupts current action. Reflex half.

The overvolted discharge uses every durasteel plate as a conductor, cutting short enemy castings, shots, and maneuvers.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Chain Discharge III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 15 m range, 6 m jump (primary target + 4 jumps, 5 targets max). Deals 1d8/2 Lvl + INT mod Electrical damage (+50% vs droids and heavy armor), interrupts current action, and stuns for 3 s (Fortitude negates stun). Reflex half.

An industrial surge bolt that tears across an entire enemy line, frying servomotors and locking targets rigid in its path.
```

---

### 2.8 Deflection Dome

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Deflection Dome I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Droid and allies within 4 m radius, duration 15 s. Absorbs 20 + 2 x Lvl Energy (blasters and lightsabers), Electrical, Fire, and Ion damage per ally (no effect against physical damage).

The droid projects a close-range energy screen designed to dissipate blaster fire, lightsaber strikes, and elemental discharges aimed at nearby companions.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Deflection Dome II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Entire party (10 m radius), duration 18 s. Absorbs 30 + 3 x Lvl Energy (blasters and lightsabers), Electrical, Fire, and Ion damage per ally (no effect against physical damage).

The deflector field expands into a tactical bubble covering the whole party, capable of absorbing blasters, lightsabers, and energy discharges without faltering.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Deflection Dome III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: Entire party (12 m radius), duration 21 s. Absorbs 40 + 4 x Lvl Energy (blasters and lightsabers), Electrical, Fire, and Ion damage per ally (no effect against physical damage) and reflects 25% of energy damage taken back to the attacker (melee and ranged).

A reverse-polarized military shield that protects the entire squad from energy and elemental assaults while reflecting a fraction of each strike back at the attacker, in melee and at range.
```

---

### 2.9 Cutting Beam

#### Tier I (Lvl 1)
- **Short name (button)**:
```text
Cutting Beam I
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 1 target (12 m range), channeled 9 s (3 rounds), no saving throw. Deals 1d6/2 Lvl Plasma damage per round. The droid is immobilized and suffers -4 AC while channeling.

An industrial plasma torch repurposed into a precision weapon: the droid stabilizes in place and holds an incandescent beam on its target.
```

#### Tier II (Lvl 8)
- **Short name (button)**:
```text
Cutting Beam II
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 1 target (12 m range), channeled 9 s (3 rounds), no save, ignores 50% DR (does not stack with other DR reductions; highest applies, capped at the target's actual DR). Progressive Overheat: Round 1 = 1d6/2 Lvl, Round 2 = 1d8/2 Lvl, Round 3 = 1d10/2 Lvl Plasma damage. The droid is immobilized and suffers -4 AC while channeling.

Thermal regulators are deliberately bypassed: the longer the beam stays locked onto the target, the hotter the plasma burns through armor plating.
```

#### Tier III (Lvl 15)
- **Short name (button)**:
```text
Cutting Beam III
```
- **In-game description**:
```text
[Mod D20-Overhaul - Droid Ability | Cost: 1 charge]

Effects: 1 target (12 m range), channeled 9 s (3 rounds), no save, ignores 50% DR (does not stack with other DR reductions; highest applies, capped at the target's actual DR). Armor Melt: Round 1 = 1d6/2 Lvl + INT mod, Round 2 = 1d8/2 Lvl + INT mod, Round 3 = 1d12/2 Lvl + INT mod Plasma damage. If all 3 rounds are channeled to completion: -4 AC and -4 DR on the target for 12 s (no save, does not stack with other DR reductions, capped at the target's actual DR). The droid is immobilized and suffers -4 AC while channeling.

A full-power thermal lance capable of slicing through a starship bulkhead: sustained to the end, it melts enemy armor and leaves the target gravely exposed.
```

---

## 3. Tactical Consoles — Field / Combat (`CONVERSATION_TYPE_COMPUTER`)

> **Dynamic tokens**: `<CUSTOM9020>` = remaining charges · `<CUSTOM9021>` = max reserve.
> **Editorial requirement**: the active droid (`[T3-M4]`, `[G0-T0]`, `[HK-47]`) is explicitly named on the first line of every screen.

### 3.1 Tactical Console — T3-M4

- **Console header (normal)**:
```text
[T3-M4] ASTROMECH TACTICAL CONSOLE
Energy Reserve: <CUSTOM9020> / <CUSTOM9021> charges

> Status: auxiliary systems online, capacitors operational.
Select tactical subroutine to execute (cost: 1 charge):
```

- **"Insufficient charges" message**:
```text
[T3-M4] ASTROMECH TACTICAL CONSOLE
Energy Reserve: <CUSTOM9020> / <CUSTOM9021> charges

> Alert: power cells depleted.
No tactical subroutine available. Automatic recharge out of combat.
```

- **Cancel / close option**:
```text
[Close T3-M4's tactical console]
```

---

### 3.2 Tactical Console — G0-T0

- **Console header (normal)**:
```text
[G0-T0] TACTICAL INTERFACE - EXCHANGE NETWORK
Energy Reserve: <CUSTOM9020> / <CUSTOM9021> charges

"Very well. I assume you require competent intervention to protect my investment. My control modules are operational."
Select G0-T0's tactical directive (cost: 1 charge):
```

- **"Insufficient charges" message**:
```text
[G0-T0] TACTICAL INTERFACE - EXCHANGE NETWORK
Energy Reserve: <CUSTOM9020> / <CUSTOM9021> charges

"Power allocation exhausted. Even the Exchange's resources have short-term limits. Wait until this engagement concludes so my cells may replenish."
```

- **Cancel / close option**:
```text
[Close G0-T0's tactical interface]
```

---

### 3.3 Tactical Console — HK-47

- **Console header (normal)**:
```text
[HK-47] ASSASSINATION PROTOCOL CONSOLE
Energy Reserve: <CUSTOM9020> / <CUSTOM9021> charges

"Statement: Capacitors charged and ready to reduce these meatbags to smoking ash, Master. Query: Which instrument of destruction shall I have the honor of deploying?"
Select HK-47's protocol to activate (cost: 1 charge):
```

- **"Insufficient charges" message**:
```text
[HK-47] ASSASSINATION PROTOCOL CONSOLE
Energy Reserve: <CUSTOM9020> / <CUSTOM9021> charges

"Exasperation: My auxiliary cells are dry, Master. I shall either need to land a particularly satisfying critical hit on a meatbag, or wait for a lull to recharge."
```

- **Cancel / close option**:
```text
[Close HK-47's console]
```

---

## 4. Upgrade Dialogues — Level-up (`CONVERSATION_TYPE_COMPUTER`)

> **Dynamic token**: `<CUSTOM9022>` = remaining module points to install.
> **Trigger**: opens automatically upon leaving the level-up screen whenever a party droid has at least 1 module point (`<CUSTOM9022> >= 1`). Selection is **mandatory** (no postpone option).
> **2-step flow**:
> 1. **Step 1 (Ability list)**: custom droid header (`4.1` to `4.3`) + list of eligible modules/Tiers.
> 2. **Step 2 (Confirmation screen)**: full description of the selected Tier (read automatically from the 27 `#### Tier I/II/III` blocks in Section 2), followed by the confirmation prompt and the 2 buttons below (`4.0`).

### 4.0 Step 2 — Module Confirmation Screen (shared across all 3 droids)

- **Confirmation prompt (below the Tier description)**:
```text
Confirm installation of this module?
```

- **Confirm button**:
```text
[Confirm installation]
```

- **Back button**:
```text
[Back to ability list]
```

---

### 4.1 Firmware Upgrade — T3-M4

- **Upgrade header (Step 1)**:
```text
[T3-M4] FIRMWARE & MODULE UPGRADE
Available module points: <CUSTOM9022>

> Diagnostic: auxiliary memory cleared, expansion ports recalibrated.
Select a module to view its details before installation on T3-M4:
```

- **Installation confirmation message**:
```text
[T3-M4] FIRMWARE & MODULE UPGRADE

> Verification: installation complete, nominal integrity.
The new module is now integrated into T3-M4's Tactical Console.
```

---

### 4.2 Firmware Upgrade — G0-T0

- **Upgrade header (Step 1)**:
```text
[G0-T0] PROTOCOL DOWNLOAD - EXCHANGE NETWORK
Available module points: <CUSTOM9022>

"Analysis of our recent operations justifies releasing additional hardware credits. I have opened a secure channel to my servers to integrate new subroutines."
Select a tactical module to view its details before activation on G0-T0:
```

- **Installation confirmation message**:
```text
[G0-T0] PROTOCOL DOWNLOAD - EXCHANGE NETWORK

"Protocol compiled and encrypted. That is a far more profitable investment than most of your recent decisions. Module available in my tactical interface."
```

---

### 4.3 Firmware Upgrade — HK-47

- **Upgrade header (Step 1)**:
```text
[HK-47] ASSASSINATION ROUTINE UNLOCK
Available module points: <CUSTOM9022>

"Exclamation: Splendid news, Master! My memory cores have just unlocked a fresh batch of lethal routines. Query: Which new method of terminating our enemies do you wish to inspect?"
Select a module or higher tier to view its details before installation on HK-47:
```

- **Installation confirmation message**:
```text
[HK-47] ASSASSINATION ROUTINE UNLOCK

"Satisfaction: Subroutine compiled and armed, Master. I am positively eager to test it on the first meatbag foolish enough to cross our path."
```

---

### 4.4 Ability List Buttons (Step 1, shared across all 3 droids)

> **UX**: replace `[Install/Upgrade]` with `[View details]` so the player knows clicking only opens the preview (Step 2) before any confirmation.

```text
[View details] 1. EMP Pulse / Shield Breaker
```
```text
[View details] 2. Targeting Beacon
```
```text
[View details] 3. Nanobot Swarm
```
```text
[View details] 4. Deploy Turret
```
```text
[View details] 5. Magnetic Anchor
```
```text
[View details] 6. Optical Overload
```
```text
[View details] 7. Chain Discharge
```
```text
[View details] 8. Deflection Dome
```
```text
[View details] 9. Cutting Beam
```
