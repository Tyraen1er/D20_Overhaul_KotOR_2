# Proposition de Game Design — Identité & Refonte des Droïdes (`DRX` & `DRC`)

> Date : 2026-12-01 · Statut : **PROPOSITION À ARBITRER** (aucun CSV ni fichier moteur modifié).
> Suite à l'audit [`audit_classes_droides_2026-12-01.md`](audit_classes_droides_2026-12-01.md).

---

## 1. Philosophie

- **Interdire les 6 Spécialisations de Caractéristique organiques** (*Gamorréen*, *Echanis*, *Zabrak*, *Gand*, *Ithorienne*, *Twi'lek*) aux droïdes (`drx_list = 4`, `drc_list = 4`).
- Les remplacer par **3 arbres de Spécialisation Droïde** (mutuellement exclusifs, paliers `Niv. 1 / 8 / 15`, ouverts à `DRX` et `DRC`), couvrant les 3 rôles clés : **Soutien/Tactique**, **Tank/Châssis**, **Combat/DPS**.
- Donner à **T3-M4**, **HK-47** et **G0-T0** un **don unique signature** renforçant leur identité narrative et tactique.
- Corriger le socle cassé de `DRX` (`classes.2da`, `featgain.2da`, `feat.2da`, `skills.2da`) et aligner les blindages droïdes (`baseitems.2da` 66/67/68) sur C3.

---

## 2. Socle technique (`DRX` / `DRC` & Blindages)

- **`DRX` (T3-M4 / G0-T0)** :
  - `skillpointbase` : **`1 → 4`** · Compétences de classe : **`4/8 → 6/8`** *(vrai maître technique du groupe)*.
  - Budget de dons Niv. 1–30 (`featgain.2da`) : **`11 → 16`** *(aligné sur `DRC` / Éclaireur)*.
  - `feat.2da` : débloquer les **Actifs de combat à distance R2–R3** (*Tir rapide*, *Décharge*, *Tir de sniper*) et **Spé d'armes distance R3** (Niv. 15+).
- **Blindages droïdes (`baseitems.2da` 66/67/68)** alignés sur C3 :
  - Léger (`66`) : `CA 5, DEX +10, RD 0` · Moyen (`67`) : `CA 7, DEX +5, RD 2/-` · Lourd (`68`) : `CA 10, DEX +1, RD 4/-`.

---

## 3. Les 3 Arbres de Spécialisation Droïde (mutuellement exclusifs, `Niv. 1 / 8 / 15`)

| Arbre Droïde | Rang I (Niv. 1) | Rang II (Niv. 8) | Rang III (Niv. 15) |
| :--- | :--- | :--- | :--- |
| **Protocole Tactique** *(Support / Compétences)* | `+1 INT` · `+2` compétences tech. · **Aura alliés** `+1 Atq & +1` saves | `+2 INT` · **Atq & Dég distance sur `INT`** *(si `INT > DEX`)* · **Aura** `+2 Atq / +2` saves | `+3 INT` · **Grenades/gadgets** rayon `6 m`, perce *Esquive Totale*, `50 %` non-conso · **Aura** `+3 Atq / +3` saves / `+2 CA` |
| **Châssis Forteresse** *(Tank / Bouclier)* | `+1 CON` · `RD 2/-` · Durée boucliers droïdes `+100 %` | `+2 CON` · `RD 4/-` · Absorption boucliers `×1,5` · `+2 CA` | `+3 CON` · `RD 6/-` · Absorption boucliers `×2` · `Immunité +15 %` · `+4 CA` |
| **Processeur de Combat** *(DPS / Précision)* | `+1 DEX` · `+2 Atq` · Aucun malus tir en mêlée | `+2 DEX` · **`+1` attaque/round** main directrice *(compense 0 Vitesse)* | `+3 DEX` · `+1` plage de critique · `Critiques massifs +1d8` · `+2` dégâts/coup |

---

## 4. Dons uniques par droïde (identités individuelles)

- **T3-M4 — *Surcharge Astromécano*** *(auto Niv. 1 / 10 / 18)* :
  - Établi portatif + **Auto-réparation** (`+1 / +2 / +3 % PV max/round` en combat) + **Efficacité des trousses de réparation `+25 %`** + **Gadgets droïdes** (bras de choc / brouilleur) scalés sur `Niv + Mod. INT`.
- **HK-47 — *Protocole d'Assassinat I–III*** *(renforcement de son don existant Niv. 1 / 11 / 17)* :
  - **`+1 / +2 / +3` Atq** + **`+2 / +4 / +6` dégâts** contre organiques/Jedi + **Attaque sournoise `+1d6 / +2d6 / +3d6`** (synergie directe *Fusil disrupteur* + *Tir Assassin*).
- **G0-T0 — *Réseau de l'Échange*** *(auto Niv. 1 / 10 / 18)* :
  - **Camouflage + Course furtive** + `DROID_TRICK` / `DROID_CONFUSION` auto + **Embuscade tactique** : sortie de furtivité inflige `+2d6` et `-4 CA / -4 Saves` pendant 2 rounds (sans save vs droïdes, Vol vs organiques).

---

## 5. Impact estimé en Late Game (Niv. 26)

| Droïde & Build | Actuel (DPR / TTK / TTD) | **Avec Refonte (DPR / TTK / TTD)** |
| :--- | :---: | :---: |
| **T3-M4** — *Protocole Tactique III* (Support) | `27,6` / `23,5 r` / `7,5 r` | **`~70` / `~9 r` / `~11 r`** + **Aura `+3 Atq/+3 Saves/+2 CA` groupe** |
| **T3-M4** — *Processeur de Combat III* (DPS) | `17,0` / `38,3 r` / `7,5 r` | **`~110` / `~5,9 r` / `~10 r`** |
| **T3-M4 / G0-T0** — *Châssis Forteresse III* (Tank) | `17–28` / `24–38 r` / `7,5 r` | **`~60` / `~10,5 r` / `~15 r`** (`RD 12 + 15 % imm + bouclier ×2`) |
| **HK-47** — *Processeur III + Assassinat III* | `60,4` / `10,8 r` / `9,1 r` | **`~135` / `~4,8 r` / `~12 r`** |
