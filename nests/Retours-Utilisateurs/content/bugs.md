# Registre des bugs utilisateurs

Suivi des bugs signalés par les joueurs jusqu'au déploiement du correctif.

## Statuts
- `Ouvert` : signalé, en attente de diagnostic / correction.
- `En cours` : pris en charge par un nid technique (`Mod-Moteur`, `Distribution`, `Utilitaire`, etc.).
- `Corrigé (non déployé)` : fix validé dans le dépôt, en attente de release.
- `Déployé` : inclus dans une version publiée.
- `Hors périmètre / Vanilla` : confirmé non causé par D20-Overhaul (ex. bug Vanilla/TSLRCM/K2CP ou conflit externe).

---

## Liste des bugs

### BUG-001 — Cristal personnel (Name Crystal) impossible à équiper + dialogue Kreia bloqué
- **Date de signalement** : 2026-12-01
- **Statut** : `Déployé`
- **Configuration joueur** : TSLRCM + K2CP + D20-Overhaul
- **Citation joueur** :
  > "i got my crystal before assembling my lightsaber, and can't equip it into my lightsaber and kreia keeps saying remove it from your lightsaber, despite not having it equipped in my lightsaber
  > TSLRCM + K2CP installed."
- **Symptômes** :
  1. Le joueur a obtenu son cristal personnel (grotte de Dantooine) **avant** d'assembler son sabre laser.
  2. Impossible d'équiper le cristal personnel dans le sabre laser une fois assemblé.
  3. Kreia répète en boucle de retirer le cristal du sabre laser, alors qu'il n'y est pas équipé.
- **Nids concernés** : `Organisateur` (orchestration), `Mod-Moteur` (diagnostic + fix), `Distribution` (empaquetage).
- **Version du fix** : `v1.1` (`dist/KotOR2_D20_Overhaul_v1.1.zip`)
- **Notes** : 0 conflit avec TSLRCM + K2CP. Causes racines corrigées :
  1. Les 90 cristaux `ov_crys_*` manquants dans `upgrade.2da` (ajoutés avec `ExclusiveColumn=template`).
  2. `c_q_cryst_change.ncs` vanilla cherchait `qcrystal_X_Y` au lieu de `ov_crys_*` (corrigé par script compilé).
  3. Bonus corrigé : débordement `uint8` de `000_Quest_Crystal` au Tier 3 (`101..207`).
  - Récupération **100 % automatique sur sauvegardes existantes** dès installation de `v1.1`.

### BUG-002 — Bonus de dégâts à distance (Voie INT + Armes lourdes) disparaît aléatoirement
- **Date de signalement** : 2026-12-02
- **Statut** : `En cours` (transmis à `Mod-Moteur`)
- **Configuration joueur** : TSLRCM + K2CP + High Quality Blasters + D20-Overhaul (Sentinelle → Maître d'armes, Voie INT 18 INT / 14 CHA, rang 2+ INT + don Armes lourdes, Fusil à répétition lourd + Tir rapide)
- **Citation joueur** :
  > "That being said the ranged damage buffs seem to keep just kind of falling off for me. What I mean is the modifier for damage just stops working randomly making me lose about 10 damage per shot on a heavy repeater with rapid fire, a massive downgrade on a hilarious combo. The to hit always works, just the damage glitches. I also picked up the heavy weapons perk and same deal with the damage."
- **Symptômes** :
  1. Les bonus de **dégâts à distance** de la **Voie de l'Intelligence** (rang 2+) et du don **Armes lourdes (Heavy Weapons)** cessent de s'appliquer de façon aléatoire (~10 dégâts perdus par tir sur un fusil à répétition lourd).
  2. Le bonus au **toucher (to-hit)** continue de fonctionner normalement ; seul le modificateur de **dégâts** saute.
- **Nids concernés** : `Mod-Moteur` (diagnostic + fix).
- **Version du fix** : *à renseigner*
- **Notes** : Diagnostic `Mod-Moteur` (2026-12-02) :
  1. **Armes lourdes (`Heavy Weapons`)** : comportement normal (non bug) — le *Heavy Repeating Blaster* (`baseitem == 24`) appartient à la catégorie **Haute Cadence (`High-Rate`)**, pas **Arme Lourde** (déjà clarifié récemment par la ligne `Wielding: High-Rate`).
  2. **Perte aléatoire des ~10 dégâts Voie INT (alors que le toucher reste actif)** : `EffectAttackIncrease` et `EffectDamageIncrease(nTotalDmg, DAMAGE_TYPE_UNIVERSAL)` étant dans le même `eBundle`, le bug vient spécifiquement de `EffectDamageIncrease`. **Suspect n° 1 (très probable)** : collision non-cumulative sur `DAMAGE_TYPE_UNIVERSAL` avec **Méditation de combat** (que le joueur utilise justement !), Inspiration des compagnons ou Stimulants de combat. **Suspect n° 2** : seuil numérique `> 10..15` sur `EffectDamageIncrease` à distance.
  - Repro en jeu et correction mises en attente dans `Mod-Moteur/choices.md` (demande utilisateur du 2026-12-02).

### BUG-003 — Absence de VFX et d'icône/flèche sur le portrait pour les pouvoirs de RD et Méditation de combat
- **Date de signalement** : 2026-12-02
- **Statut** : `Corrigé (non déployé)` *(en attente de prochaine release)*
- **Configuration joueur** : TSLRCM + K2CP + High Quality Blasters + D20-Overhaul
- **Citation joueur** :
  > "I'm running the community patch so I don't know for sure if its this mod doing it, but I'm getting no visuals on the damage reduction powers or battle meditation. I know battle meditation is working because I can check to hit and damage, but the others I just have to take on faith. If you don't want visual effects could they at least show as an arrow on the portrait?"
- **Symptômes** :
  1. Aucun effet visuel (`VFX`) visible sur les pouvoirs de réduction de dégâts ni sur Méditation de combat.
  2. Aucune flèche/icône de buff sur le portrait pour confirmer que le pouvoir est actif.
- **Nids concernés** : `Mod-Moteur` (fix appliqué), `Distribution` (prochaine release).
- **Version du fix** : *prochaine release*
- **Notes** : Option A appliquée et validée par `Mod-Moteur` (2026-12-02) dans `tools/build_scripts.py` (`ov_inc_powers.nss`) + contrôle de non-régression dans `tools/verify_overhaul.py` : restauration de `SetEffectIcon(...)` et des VFX vanilla courts/instantanés sur Barrière de Force I–III, Résistance à l'Énergie I–III, Méditation de combat I–III, Talent de Force I–III, Grâce du Côté Lumineux, Cicatrice de Force I–III et Stigmate de Force I–III.
