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
- **Statut** : `Déployé`
- **Configuration joueur** : TSLRCM + K2CP + High Quality Blasters + D20-Overhaul (Sentinelle → Maître d'armes, Voie INT 18 INT / 14 CHA, rang 2+ INT + don Armes lourdes, Fusil à répétition lourd + Tir rapide)
- **Citation joueur** :
  > "That being said the ranged damage buffs seem to keep just kind of falling off for me. What I mean is the modifier for damage just stops working randomly making me lose about 10 damage per shot on a heavy repeater with rapid fire, a massive downgrade on a hilarious combo. The to hit always works, just the damage glitches. I also picked up the heavy weapons perk and same deal with the damage."
- **Symptômes** :
  1. Les bonus de **dégâts à distance** de la **Voie de l'Intelligence** (rang 2+) et du don **Armes lourdes (Heavy Weapons)** cessent de s'appliquer de façon aléatoire (~10 dégâts perdus par tir sur un fusil à répétition lourd).
  2. Le bonus au **toucher (to-hit)** continue de fonctionner normalement ; seul le modificateur de **dégâts** saute.
- **Nids concernés** : `Mod-Moteur` (diagnostic + fix), `Distribution` (empaquetage).
- **Version du fix** : `v1.1` (`dist/KotOR2_D20_Overhaul_v1.1.zip`)
- **Notes** :
  1. **Armes lourdes (`Heavy Weapons`)** : comportement normal (non bug) — le *Heavy Repeating Blaster* (`baseitem == 24`) appartient à la catégorie **Haute Cadence (`High-Rate`)**, pas **Arme Lourde**.
  2. **Perte des dégâts Voie INT** : résolu et validé en jeu sur `combat_log.txt` (`verify_overhaul.py` = `246 PASSED`, `verify_coherence.py` = `48 PASSED`). `Ov_RefreshPassives()`, *Méditation de combat* et le bug vanilla Obsidian `FORCE_POWER_INSPIRE_FOLLOWERS_VI` (`k_inc_force.nss`) découpent désormais tout `EffectDamageIncrease` / `EffectDamageDecrease` en tranches `<= 5` (`DAMAGE_BONUS_1..5`).

### BUG-003 — Absence de VFX et d'icône/flèche sur le portrait pour les pouvoirs de RD et Méditation de combat
- **Date de signalement** : 2026-12-02
- **Statut** : `Déployé`
- **Configuration joueur** : TSLRCM + K2CP + High Quality Blasters + D20-Overhaul
- **Citation joueur** :
  > "I'm running the community patch so I don't know for sure if its this mod doing it, but I'm getting no visuals on the damage reduction powers or battle meditation. I know battle meditation is working because I can check to hit and damage, but the others I just have to take on faith. If you don't want visual effects could they at least show as an arrow on the portrait?"
- **Symptômes** :
  1. Aucun effet visuel (`VFX`) visible sur les pouvoirs de réduction de dégâts ni sur Méditation de combat.
  2. Aucune flèche/icône de buff sur le portrait pour confirmer que le pouvoir est actif.
- **Nids concernés** : `Mod-Moteur` (fix appliqué), `Distribution` (empaquetage).
- **Version du fix** : `v1.1` (`dist/KotOR2_D20_Overhaul_v1.1.zip`)
- **Notes** : Option A appliquée et validée par `Mod-Moteur` (2026-12-02) dans `tools/build_scripts.py` (`ov_inc_powers.nss`, compilé dans `k_sp1_generic.ncs`) + contrôle de non-régression dans `tools/verify_overhaul.py` : restauration de `SetEffectIcon(...)` (flèches de buff sur les portraits) et des VFX vanilla courts/instantanés sur les 7 familles de buffs (*Barrière de Force I–III*, *Résistance à l'Énergie I–III*, *Méditation de combat I–III*, *Talent de Force I–III*, *Grâce du Côté Lumineux*, *Cicatrice de Force I–III*, *Stigmate de Force I–III*). Empaqueté dans `v1.1`.

### BUG-004 — Exilé Gardien : les pouvoirs de Force du niveau 1 ne sont jamais accordés
- **Date de signalement** : 2026-12-04
- **Statut** : `Déployé`
- **Décision utilisateur (2026-12-06)** : **Option B** — `ligne 1 = 0` pour les 3 classes Jedi de base (`jgd`, `jsn`, `jcn`) ; le quota `12 / 16 / 24` est réparti intégralement sur les niveaux `2..30` en garantissant **0 niveau vide** (couvre aussi BUG-005). Implémenté et vérifié par `Mod-Moteur` (`273 PASSED, 0 FAILED`), empaqueté dans `v1.2` (`dist/KotOR2_D20_Overhaul_v1.2.zip`).
- **Configuration joueur** : TSLRCM + K2CP + D20-Overhaul **1.1.a** (a priori `dist/KotOR2_D20_Overhaul_v1.1.zip` du 03/12/2026), Gardien
- **Citation joueur** :
  > "since the Exile doesn't get Force powers at level one, they're kind of missing on the two initial powers (Handmaiden and Bao Dur don't seem to have that problem)."
- **Symptômes** :
  1. L'Exilé Gardien ne reçoit aucun pouvoir de Force à son niveau 1.
  2. La Servante et Bao-Dur (Gardiens) reçoivent bien leurs deux pouvoirs initiaux.
- **Nids concernés** : `Equilibrage` (budget de pouvoirs), `Mod-Moteur` (`classpowergain.2da`, `verify_overhaul.py`), `Rédacteur-en-chef` et `Traducteur-EN` (guides), `Distribution`.
- **Version du fix** : aucune.
- **Notes** (diagnostic `Backup-GLM`, 2026-12-04) :
  1. **Cause racine confirmée** : `build_classpowergain()` dans `tools/build_overhaul.py` place 2 des 12 pouvoirs du Gardien dans la ligne 1 de `classpowergain.2da` (2 sur 24 chez le Consulaire, 1 sur 16 chez le Sentinelle). Or le moteur n'accorde **jamais** de pouvoir à choisir au niveau 1 du personnage, à sa création : cette ligne ne sert qu'aux compagnons qui deviennent Jedi après le niveau 1. D'où l'écart observé avec la Servante et Bao-Dur.
  2. En vanilla, la ligne 1 valait aussi 2 mais toutes les lignes suivantes valaient au moins 1 : la perte passait inaperçue. Avec la répartition du mod (Gardien : lignes 1, 3, 6, 10, 13…), l'Exilé reçoit **10 pouvoirs au niveau 30 au lieu de 12** (22 au lieu de 24 chez le Consulaire, 15 au lieu de 16 chez le Sentinelle).
  3. La règle moteur est déjà connue du dépôt : `tools/utilitaire/kotor2_utilitaire/rules/reconstructor.py` (`power_quota`, qui renvoie 0 au niveau 1 pour le personnage joueur). Elle n'est pas documentée dans `Mod-Moteur`, et `verify_overhaul.py` contrôle au contraire que la ligne 1 vaut 2.
  4. Tables identiques dans la 1.1.a et dans l'état de développement du 04/12/2026 (générateur inchangé depuis `b195b39`).
  5. Sources externes concordantes : notes de partie d'elkripper.com (2023 et 2025 : « the game doesn't actually let you select any ») et liseuse `kotor2-planner`, vérifiée sur sauvegardes réelles (« No Force power picks at level 1, then classpowergain.2da »).

### BUG-005 — Level-up bloqué au niveau 12 (Gardien) : notification de la forme Makashi non cliquable
- **Date de signalement** : 2026-12-04
- **Statut** : `Déployé`
- **Décision utilisateur (2026-12-06)** : résolu conjointement avec BUG-004 en garantissant **0 niveau vide** (`don + pouvoir >= 1` à chaque niveau `2..30`, dont les niveaux de formes 11–14). Implémenté et vérifié par `Mod-Moteur` (`273 PASSED, 0 FAILED`), empaqueté dans `v1.2` (`dist/KotOR2_D20_Overhaul_v1.2.zip`).
- **Configuration joueur** : idem BUG-004, Gardien
- **Citation joueur** :
  > "Also, at level I think 12, I couldn't level up: there were two notifications, one of a feat, which I clicked, one of getting the Makashi form, that I couldn't click. Had to auto level up that one time."
- **Symptômes** :
  1. Au niveau 12, l'écran de montée de niveau affiche une notification de don (cliquable) et une notification d'apprentissage de la forme de sabre Makashi (non cliquable).
  2. La montée de niveau manuelle ne se termine pas ; le niveau automatique passe.
- **Nids concernés** : `Mod-Moteur` (reproduction en jeu, diagnostic de l'interface), `Equilibrage` (même table que BUG-004), `Patch-Binaire` si la logique de l'écran doit être lisée dans l'exécutable.
- **Version du fix** : aucune.
- **Notes** (diagnostic `Backup-GLM`, 2026-12-04, partiel) :
  1. **Déclencheur identifié, comportement vanilla** : le jeu apprend automatiquement une forme par niveau de 11 à 14, dans un ordre propre à la classe (Shii-Cho au niveau 11 pour tous, puis Makashi, Soresu et Canalisation de la Force). Chez un Gardien, Makashi tombe au niveau 12 (StrategyWiki ; aucune table `.2da` du jeu ne porte ce calendrier, il est codé dans l'exécutable). Le mod ne modifie pas ces pouvoirs (`spells.2da` #258 à #268 identiques à la base).
  2. **Ce que le mod change à ce niveau** : un Gardien du mod n'y a rien à choisir (`featgain.2da` : 0 don ; `classpowergain.2da` : 0 pouvoir) et y reçoit deux dons automatiques (`FORCE_JUMP_MASTERY`, comme en vanilla, et `UNARMED_SPECIALIST_II`, que le mod a déplacé du niveau 6 au niveau 12). En vanilla, il garde 1 pouvoir à choisir à chaque niveau : la situation « forme apprise et rien à choisir » n'existe pas.
  3. **Hypothèse à confirmer en jeu** : la notification d'un pouvoir gagné automatiquement ne peut pas être validée quand la montée de niveau ne comporte ni don ni pouvoir à choisir. Prédiction : blocage au niveau 12 chez le Gardien seulement, au 13 chez le Sentinelle et au 14 chez le Consulaire (seuls niveaux d'une forme sans aucun choix dans les tables du mod), ce qui correspond au signalement unique du joueur. Test discriminant : mettre `1` dans la ligne 12 de la colonne `jgd` et refaire un passage 11 → 12 en manuel.
  4. La cause exacte côté interface n'est pas établie : la logique de l'écran de montée de niveau est dans `swkotor2.exe`.

### BUG-006 — Sentinelle Jedi : port d'armure intermédiaire bloqué malgré le don
- **Date d'inscription** : 2026-12-12
- **Statut** : `Déployé`
- **Configuration joueur** : Sentinelle Jedi. Version du mod et autres mods inconnus.
- **Citation joueur** :
  > Won't allow me to wear medium armor even though i have the feat for it. if i also take light armor feat both are allowed however.
- **Second signalement (2026-12-21)** :
  > "Hey enjoying the mod only about 2hrs deep. I'm not sure if its a bug or not, but I noticed that I had medium armor as a Sentinel and not Light. This forbade me from wearing a medium armor piece when crafted. I used the KSE to add light armor too and it fixed it, but was also wondering if not being able to wear medium armor at the start was intended or a bug. Thank you!"
- **Diagnostic** : la v1.3 découple les dons dans `feat.2da`, mais les armures intermédiaires demandent encore les dons 6 et 5 dans `baseitems.2da`. Les armures lourdes demandent encore les dons 4, 5 et 6.
- **Correctif** : `build_baseitems` exige uniquement le don de la catégorie sur les lignes 40–43. Le build et les contrôles vérifient également les armures légères et l'absence de prérequis sur les blindages droïdes.
- **Vérification** : build `299 PASSED, 0 FAILED`. Les tables corrigées ont été contrôlées après une installation de test FR et EN via PyKotor. [Contrôle en jeu à effectuer](../../Mod-Moteur/choices.md#port-darmure-intermédiaire).
- **Version du correctif** — `v1.3.3` (`dist/KotOR2_D20_Overhaul_v1.3.3.zip`, tag `1.3.3` poussé le 2026-12-21).

### BUG-007 — T3-M4 : interface tactique de droïde absente après Peragus
- **Date d'inscription** : 2026-12-12
- **Statut** : `Corrigé (non déployé)`
- **Configuration joueur** : nouvelle partie avec le mod. Version du mod et autres mods inconnus.
- **Citation joueur** :
  > I've started a fresh game with this mod. Didn't receive tactical interface for the droids, so T3 can't use his special abilities. Already completed Peragus and still did not receive it.
- **Diagnostic** : l'archive v1.3 contient l'interface et ses scripts. Le script pouvait enregistrer la remise comme terminée malgré un échec de création. Le déclencheur du cas joueur reste à confirmer.
- **Correctif compilé** : le tick de groupe vérifie la présence des interfaces et retente leur remise si nécessaire. Sur une sauvegarde déjà marquée, il complète les exemplaires requis par les droïdes actifs.
- **Candidat final validé le 2026-12-14** — Le ZIP reprend la v1.3 publiée (`84f07a4`) et modifie uniquement sept scripts `.ncs` pour BUG-007. Les poses TSLPatcher FR et EN sur copies de TSLRCM ont réussi sans erreur ni avertissement. Les sept scripts posés correspondent au candidat. Contrôles de cohérence **54/54**. [Rapport de Distribution](../../Distribution/content/controle_bug007_2026-12-14.md).
- **Scénarios automatisés** — **60/60** sur le bytecode effectivement installé, à raison de 15 scénarios pour chacun des deux heartbeats dans chacune des deux langues. Ils couvrent notamment la partie neuve, la reprise d’une sauvegarde déjà marquée, les échecs de création et l’absence de doublons avec des interfaces déjà équipées.
- **Essai manuel en jeu en attente** — Vérifier la remise des interfaces, équiper T3-M4, ouvrir sa Console Tactique et utiliser une de ses capacités en jeu. [Essais de Mod-Moteur](../../Mod-Moteur/choices.md#interfaces-tactiques-des-droïdes).
- **Déploiement** — Candidat local. Version de déploiement à renseigner après publication.

### BUG-008 — Choc, Foudre et Tempête ignorent la résistance à la Force

- **Date de diagnostic** — 2026-12-16. L’audit fait suite au retour joueur sur l’efficacité de Foudre jusqu’à Telos en Difficile.
- **Statut** — `Corrigé (non déployé)`.
- **Version vérifiée** — 1.3.1, pose Steam FR sous TSLRCM. Le script installé concorde avec le bytecode livré.
- **Diagnostic** — Sur ces trois pouvoirs, le script rejoint directement le jet de Réflexes, puis les dégâts électriques, en sautant le contrôle vanilla `ResistForce` par cible. Réflexes, Esquive Totale et les défenses contre les dégâts électriques s’appliquent toujours.
- **Correctif du 2026-12-17** — Mod-Moteur a rétabli le contrôle de résistance à la Force pour chaque cible dans le build de travail, au rang effectif après repli sous armure. Une cible qui résiste reçoit le retour visuel d’origine, puis le lancer de zone poursuit son parcours.
- **Vérification automatisée** — Le script compilé passe 33 scénarios avec les actions du moteur simulées, en monocible et en zone. Mod-Moteur rapporte 321 contrôles généraux réussis. [Rapport technique](../../Mod-Moteur/content/correctif_bug008_2026-12-17.md)
- **Vérification en jeu en attente** — Contrôler les jets natifs, le retour visuel de résistance et l’absorption par un déflecteur sur une copie de jeu.
- **Coordination** — Compte rendu déposé le 2026-12-17. [Inbox d’Organisateur](../../Organisateur/inbox.md)

### BUG-009 — CTD systématique à l'entrée du Tombeau de Freedon Nadd (Dxun `411dxn`)
- **Date de signalement** : 2026-12-21
- **Statut** : `Déployé`
- **Configuration joueur** : TSLRCM + K2CP + D20-Overhaul uniquement. Groupe : Servante (leader), Atton, T3-M4.
- **Citation joueur** :
  > "I don't know if the issue is related to this mod or not, but I have encountered a stable CTD in the tomb of Freedon Nadd. When I enter the tomb and the cutscene shows sith officer running forward, the game crashes to desktop, reloading earlier saves doesn't help. I don't use anything else aside from this mod, restored content mod and the community patch. The party composition is handmaiden (leader), Atton and T3. I thought the restored content mod was the culprit but I couldn't find any info about this issue."
- **Cause & correctif** : incompatibilité de robe Sith (`a_robe_09`) équipée sur `sith_warrior.utc` et `sith_warrior001.utc` dans `411dxn`, étendue en règle générale sur 14 `.utc` (2 `sith_warrior*` de Dxun + 12 autres Dark Jedi / Sith Apprentice).
- **Version du correctif** : `v1.3.4` (`dist/KotOR2_D20_Overhaul_v1.3.4.zip`, tag `1.3.4` poussé le 2026-12-21).

### BUG-010 — Techniques Echanis III (Echani Precision 3) : plafond de DEX des armures non supprimé
- **Date de signalement** : 2026-12-24
- **Statut** : `Corrigé (non déployé)`
- **Configuration joueur** : PJ avec modificateur de DEX `+12` et *Techniques Echanis III*.
- **Citation joueur** :
  > "echani precision 3 doesn't seem to be working as intended. Have +12 dex bonus and any light armor gives me higher defense. Also tried with 2 different medium armors one with 9 defense 5 max dex, one with 10 def 4 max dex both give same defense."
- **Symptômes** :
  1. Avec `+12` de modificateur de DEX et *Techniques Echanis III*, les armures légères donnent toujours plus de Défense que les armures intermédiaires.
  2. Deux armures intermédiaires (`CA 9 / DEX max +5` vs `CA 10 / DEX max +4`) donnent exactement la même Défense finale (`14`), ce qui prouve que le plafond de DEX de l'armure reste appliqué au lieu d'être supprimé.
- **Diagnostic (`Test` & `Equilibrage`, 2026-12-25)** : la compensation fonctionne en jeu (`a_medium_07` et `a_medium_08` passent de 28 à 36 CA), mais elle passe par le poste « dons et effets » qui est plafonné nativement à **+10** par le moteur Odyssey. Avec `+12/+13` DEX (et d'autres bonus d'armure/dons), les deux armures atteignent ce plafond de `+10`, d'où la CA finale identique.
- **Correctif** : mécanique conservée ; description en jeu (`MOD_ECHANI_3`), guides FR/EN et 4 PDF mis à jour sur `main` pour expliquer la compensation dans la limite du plafond moteur de `+10` partagé par les dons et effets. Le lot **D3** (plafond effectif propriété 68 intrinsèque + sous-couche + plafond partagé `+10` documenté) est implémenté et assemblé localement sur `main` le 2026-12-26.
- **Nids concernés** : `Test` (reproduction), `Equilibrage` (audit), `Mod-Moteur` (lot D3), `Rédacteur-en-chef` & `Traducteur-EN` (descriptions/guides), `Distribution` (PDF/installateur).
- **Version du correctif** : sur `main` (assemblé localement le 2026-12-26, en attente de tag / publication).

### BUG-011 — Ambidextrie + Techniques Echanis : malus main gauche `-10` conservé et modificateur de FOR négatif encore appliqué
- **Date de signalement** : 2026-12-24
- **Statut** : `Corrigé (non déployé)`
- **Configuration joueur** : *Ambidextrie II* + *Techniques Echanis* (FOR avec modificateur `-1`), 2 vibrolames identiques.
- **Citation joueur** :
  > "I have noticed that dual wielding is seemingly not working properly with echani techniques. I have the second dual wielding feat (ambidexterity) I'm using two vibroblades. I am *listed* as having a +13 to hit with my offhand, but nevertheless, this is what the log shows:
  >
  > [Player] fails with attack on Mercenary. Miss with 27 vs defense 30 for damage 0
  >
  > Attack breakdown: offhand 27 = roll 14 + base 10 + dual wield penalty - 10 + strength mod -1 + effect bonus 14.
  >
  > It seems as though strength mod is still being applied (as the difference prior to the feat applying vs after is equal to my dex bonus, not my dex bonus +1) though the description says dex mod replaces strength mod instead of being added on top
  >
  > Also, the difference between my mainhand and off hand is 6 despite using the same weapon and balanced only giving a +2, which seems... not right
  >
  > In the latter case, I think that applying the first vanilla two weapon fighting feat to the first ambidexterity feat's effects should solve any discrepancy, but then I don't know much about Kotor 2 modding, I have to assume making the effects apply via script was done for a reason"
- **Symptômes** :
  1. **Malus main gauche `-10` non réduit** : avec *Ambidextrie II* et deux vibrolames, le journal de combat affiche encore `dual wield penalty -10` sur la main gauche et un écart de **6 points** entre main droite et main gauche (au lieu de `-4 / -4` attendu).
  2. **Modificateur de FOR négatif non compensé par *Techniques Echanis*** : le journal applique `strength mod -1` et le delta apporté par *Techniques Echanis* correspond à `+DEX` au lieu de `+(DEX - FOR)` (il manque `+1` lorsque `mod. FOR = -1`).
- **Correctif (`main`, 2026-12-25)** : **BUG-011a** implémenté et validé par `Mod-Moteur` — *Ambidextrie I–III* applique désormais un bonus d'attaque par main droite/gauche de **`+0/+4`, `+2/+6`, `+4/+8`** (cumul validé en émulation Odyssey avec *Techniques Echanis* et FOR négative). Également reportés sur `main` : `1.3.2` (Visas `003EBO`) et `1.3.6` (`ov_scan_use_en.ncs`). `Distribution` a raccordé `ov_scan_use_en.ncs` dans `tools/build_installer.py` et régénéré les 4 PDF + `dist/` (`verify_overhaul.py` `336/336`, `verify_coherence.py` `53/53`).
- **Nids concernés** : `Organisateur` (orchestration), `Mod-Moteur` (correctif + émulation), `Distribution` (PDF/installateur).
- **Version du correctif** : sur `main` (en attente de tag / publication).

### BUG-012 — Ambidextrie III : le bonus de Défense (`+6 CA`) ne se cumule pas avec les bonus de Défense des armes/améliorations
- **Date de signalement** : 2026-12-26
- **Statut** : `Ouvert`
- **Configuration joueur** : *Ambidextrie III* (`+6 CA`) avec différentes paires d'armes (dont deux sabres laser donnant `+4` Défense chacun via améliorations). Tests faits en retirant/remettant les dons via KSE.
- **Citation joueur** :
  > "Defense bonuses from things like weapon upgrades don't appear to stack with the bonus from ambidexterity. I've tested by removing and readding the feats with KSE and switching weapons, and no matter what weapons I wield, if I have ambidexterity at max, I get +6 to defense (even when wielding lightsabers that give +4 each though I think the offhand doesn't give the full bonus intentionally since when I don't have ambidexterity they give me a +6 but other weapons don't). This seems possibly unintended, or like something that should be noted in the manual, that ambidexterity bonus doesn't stack with weapon defense bonuses"
- **Symptômes** :
  1. Sans *Ambidextrie*, deux sabres laser à `+4` Défense donnent `+6` Défense au total.
  2. Avec *Ambidextrie III* (`+6 CA`), la Défense bonus reste bloquée à **`+6`** quelle que soit l'arme (pas de cumul avec les `+4` des sabres).
- **Diagnostic (`Mod-Moteur`, 2026-12-26)** : **le cumul fonctionne dans le mod**, dans la limite du **plafond moteur commun de `+10`** du compteur d'esquive (même limite que BUG-010). L'émulation (dans les deux ordres et après changement d'arme) donne : deux sabres avec émetteur `+4` chacun → `+8` sans *Ambidextrie* et **`+10`** avec *Ambidextrie III* ; armes à `+6` total → `+6` sans et **`+10`** avec *Ambidextrie III*. Le **`+6` fixe** rapporté par le joueur n'est pas reproduit et nécessiterait sa sauvegarde + la liste exacte de ses améliorations/dons pour être expliqué. Règle consignée dans [pieges_pykotor_et_odyssey.md](../../Mod-Moteur/documentation/pieges_pykotor_et_odyssey.md#L161) pour documentation dans le manuel.
- **Diagnostic provisoire (`Equilibrage`, 2026-12-26)** : si le joueur rapporte un **gain** sur une base qui consomme déjà `+4` d'esquive, les deux `+4` seuls, *Ambidextrie III* seule et l'ensemble donnent tous `+6` de gain et `+10` au total — à distinguer d'un **total affiché** de `+6`. Si un relevé devient disponible, conserver la CA totale de référence avec deux armes neutres sans don et les autres effets inchangés. ([Comparaisons et variantes](../../Equilibrage/content/arbitrages_2026-12-26.md).)
- **Nids concernés** : `Mod-Moteur` (diagnostiqué), `Equilibrage` (diagnostic provisoire), `Rédacteur-en-chef` / `Traducteur-EN` (mention du plafond `+10` dans le manuel si souhaitée).
- **Version du correctif** : aucun correctif code requis (limitation moteur `+10` ; en attente de sauvegarde/relevé si le `+6` fixe persiste).
