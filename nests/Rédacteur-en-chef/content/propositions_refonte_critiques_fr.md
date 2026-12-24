# Propositions éditoriales FR — Refonte portable des coups critiques

*Date : 2026-12-17 — Nid : `Rédacteur-en-chef`*
*Statut : propositions FR prêtes pour validation utilisateur et coordination avec `Mod-Moteur` / `Traducteur-EN`.*

---

## 1. Fiches d'armes & améliorations en jeu (compensation `critthreat = 0` et propriété 49 neutralisée)

### Constat d'audit FR
- **`csv/fr/Kotor 2 - rééquilibrage - Améliorations.csv`** : les **39** lignes portant *Coups critiques plus importants* mentionnent **déjà** ce bonus en texte clair dans leur colonne `Description (mod)` (ex. `• Coups critiques plus importants +1d4`). Aucun oubli dans ce CSV.
- **Fiches d'armes en jeu (`.uti` générés par `Mod-Moteur`)** : la mise à `0` de `critthreat` dans `baseitems.2da` et la neutralisation de la propriété 49 sur 98 `.uti` suppriment les lignes automatiques du moteur. Il faut donc les rendre visibles dans l'encadré récapitulatif ajouté en fin de description d'arme.

### Format proposé pour l'encadré d'arme en jeu (100 % CP1252, notation en dés)
```text
Famille : <Famille>
Maniement : <Maniement>
Critique : <plage>, x<mult>
Critiques massifs : +<dés>
```
- Exemples :
  - `Critique : 19-20, x2`
  - `Critique : 20, x3`
  - `Critiques massifs : +1d8` *(ligne affichée uniquement si l'arme possède un bonus de critiques massifs neutralisé)*
- **Contrainte CP1252** : utiliser `x` (ASCII) et `-` (tiret simple), jamais `×` ni `–`.
- **Harmonisation terminologique (optionnelle)** : `Améliorations.csv` utilise le libellé vanilla `Coups critiques plus importants +XdY`, tandis que les guides FR emploient `Critiques massifs +XdY`. Les deux sont compréhensibles ; on peut soit conserver `Coups critiques plus importants` dans `Améliorations.csv` (zéro diff CSV inutile), soit uniformiser partout sur `Critiques massifs`.

---

## 2. Dégâts critiques *Imparables* (ignorent la RD)

### Formulations prêtes pour les guides FR
- **`docs/README.md` (Règles de base modifiées)** :
  > - **Refonte des coups critiques (dégâts Imparables)** : les dégâts bonus d'un coup critique confirmé sont infligés en dégâts **Imparables**, qui **ignorent la Réduction de Dégâts (RD)** — garantissant l'impact complet de vos critiques même contre les boss, les bêtes et les armures lourdes. La plage critique, le multiplicateur et les éventuels bonus de *Critiques massifs* restent affichés dans l'encadré récapitulatif de chaque arme en jeu.
- **`docs/06_armes_ameliorations_et_cristal.md` (point 4 de *Nouvelles règles générales de maniement*)** :
  > 4. **Chaque arme indique ses catégories, son maniement et son profil critique en jeu**
  >    - La description de toute arme conserve son texte d'origine suivi d'un encadré récapitulatif indiquant sa **famille** (`Famille : …`), son **maniement** (`Une main (1M)`, `Arme Lourde (2M)`, `Haute Cadence (2M, -5 CA)`, ou variante 1M), son **profil critique** (`Critique : 19-20, x2`, etc.) et, le cas échéant, son bonus de **Critiques massifs** (`Critiques massifs : +1d8`).
  > 5. **Coups critiques Imparables (ignorent la RD)**
  >    - Lorsqu'un coup critique est confirmé, la vague de dégâts critiques bonus est de type **Imparable** : elle **ignore totalement la Réduction de Dégâts (RD)** de la cible afin de préserver l'impact des builds critiques contre les boss, les bêtes et les porteurs d'armures lourdes.
- **`docs/07_combat_et_ennemis.md` (ajout d'un repère tactique sous *Rythme des combats & Boss*)** :
  > - **Coups critiques vs RD :** les dégâts bonus d'un coup critique confirmé étant **Imparables** (ils ignorent la RD), les builds orientés critiques (*Duel*, *Tir Assassin*, *Acéré*, *Critiques massifs*) restent pleinement efficaces face aux boss et aux bêtes à forte RD.
- **`docs/MEMENTO_BUILDS.md` (ligne synthétique dans *Règles clés de build*)** :
  > - **Coups critiques :** dégâts bonus **Imparables** *(ignorent la RD)* ; plage, multiplicateur et *Critiques massifs* indiqués dans l'encadré de chaque arme.

---

## 3. « Feature » combat à mains nues (double critique sur 20 naturel)

### Formulations prêtes pour les guides FR
- **`docs/README.md` (puce *Mains nues*)** :
  > - **Mains nues comptées comme une arme à une main & double critique martial** : combattre à mains nues profite nativement des règles d'une arme 1M seule (`150 % FOR` en mêlée et compatibilité avec la posture *Duel*) et possède une particularité martiale propre : sur un **20 naturel**, un critique naturel peut se cumuler avec un critique du système pour une frappe dévastatrice.
- **`docs/02_dons_postures_et_specialisations.md` (encadré *Et le combat à mains nues ?*, L61–62)** :
  > **Et le combat à mains nues ?**
  > Les poings appartiennent à la famille **Arme d'Impact** (et profitent donc de *Spécialisation Arme d'Impact I–III* et du Renversement). Le style mains nues s'appuie en plus sur la posture **Duel** (les poings comptent comme une arme 1M), la progression automatique **Spécialiste mains nues I–III** (`+1d4 / +2d4 / +3d4` aux Niv. 4 / 12 / 19 ou Prestige 4), les gants dédiés et, si vous le souhaitez, l'arbre de caractéristique **Sérénité Ithorienne**.
  > **Particularité martiale :** le combat à mains nues peut cumuler un **critique naturel sur un 20** et un **critique du système** sur un même coup — une spécificité qui récompense les artistes martiaux par des pointes de dégâts fulgurantes.
- **`docs/06_armes_ameliorations_et_cristal.md` (ligne Mains nues du tableau Mêlée)** :
  > `19-20, ×2` *(double critique possible sur 20 naturel)*
- **`docs/MEMENTO_BUILDS.md` (ligne 1M seule / Mains nues, L19)** :
  > - **1M seule / Mains nues :** `150 % FOR` (mêlée) ou `150 % DEX` (distance) — compatible *Duel* ; mains nues : cumul critique naturel + critique système possible sur un **20 naturel**.

---

## 4. Feedback en jeu FR

| Événement | Formulation proposée | Avis éditorial FR (CP1252) |
| :--- | :--- | :--- |
| Critique confirmé | `[D20-Overhaul] Critique !` | **Validé tel quel** — clair, percutant, 100 % CP1252, espace fine/normale avant `!` conforme. |
| Confirmation ratée | `[D20-Overhaul] Critique non confirmé.` *(recommandé)*<br>ou `[D20-Overhaul] Critique échoué.` | **Préférence pour `Critique non confirmé.`** : évite de laisser croire que l'attaque entière a raté alors que le coup normal touche bien ; 100 % CP1252. `Critique échoué.` reste acceptable si la brièveté prime. |
