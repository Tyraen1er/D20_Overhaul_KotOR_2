# Système de Comparaison des Builds — Compagnons (KotOR 2 D20-Overhaul)

> **Statut** : Phase 1 — Référentiel des builds (Mono-classe vs Multiclassage) & Archétypes RPG.
> **Phase 2 (à venir)** : Script de simulation automatisée (`tools/companions_builds_sim.py` consommant [`companion_builds.json`](companion_builds.json)) pour calculer **DPR**, **TTP/TTK**, **TTL/TTD**, ratio survie `TTL/TTP`, taux de proc CC/débuff et autonomie sur les paliers Early (`Niv. 8`), Mid (`Niv. 16`) et Late (`Niv. 26`).

---

## 1. Taxonomie des Archétypes RPG (adaptée à l'Overhaul)

Chaque compagnon est évalué sur **8 archétypes RPG** couvrant l'ensemble des mécaniques du mod (4 postures, 8 familles d'armes, 6 Spé Carac, 3 arbres d'armures, dégradé de pouvoirs, embuscade furtive, grenades/mines et refonte droïdes) :

| Code | Archétype RPG | Rôle en combat & leviers mécaniques clés dans l'Overhaul |
| :--- | :--- | :--- |
| **TANK** | **Tank / Frontliner** | Encaisse boss et escouades : CA haute, RD (*Juggernaut*, *Armure Tactique* + boucliers ×2, *Résilience Zabrak*, *Barrière*), *Esquive Balistique* (`25 %`), *Sérénité Ithorienne* (CA sur SAG + riposte), PV d10/d12 + *Robustesse III*. |
| **BRU** | **Bruiser / Off-Tank** | Hybride mêlée résistant + pression soutenue : armure Interm./Lourde ou Légère+Esquive, posture *Arme Lourde* / *Haute Cadence* / *Duel*, capable de tenir la ligne sans sacrifier le DPR. |
| **DPS-M** | **DPS Mêlée** | Dégâts soutenus au corps-à-corps : *Ambidextrie* / *Arme Lourde* / *Haute Cadence*, *Vitesse L2/L3*, *Déluge* / *Puissance*, *Techniques Echanis* (DEX) ou *Raffinement Gamorréen* (FOR). |
| **DPS-D** | **DPS Distance** | Dégâts soutenus à distance : *Tir d'Assaut III* (`+1 atq/rd`), *Tir Pénétrant III* (`+5 dég` + Chambrage), *Tir de précision I–III*, *DEX* ou *Chasseur de prime Gand II* (`INT`). |
| **ASS** | **Assassin / Burst** | Pics de dégâts explosifs : *Attaque sournoise*, *Tir Assassin* (`+2d6`, crit `+1×`), *Embuscade furtive* + *Capsule fumigène*, *Coup critique* / *Duel* (plage crit), *Protocole d'Assassinat* (HK-47). |
| **CC** | **Contrôle / Débuff** | Neutralise ou affaiblit les ennemis : pouvoirs CC (*Stase*, *Insanité*, *Vague*, *Éveil Pénétrant*), procs d'armes (*Tir Tactique* stun, *Impact* renversement, *Résonance* `-8 Atq/Dég`, *Traditionnelle* `-CA`, *Laser* `-4 saves`), grenades/mines *Gand III*, capacités droïdes (*IEM*, *Ancre Magnétique*, *Surcharge Optique*). |
| **SUP** | **Soutien / Buff** | Amplifie et maintient le groupe : *Méditation de combat*, *Guérison/Revitalisation*, *Grâce twi'lek* (`+CHA` saves/CA groupe), *Lien de Force* (Kreia), *Dôme de Déflection*, *Essaim de Nanobots*, *Balise de Ciblage*, *Réseau de l'Échange* (immunité crits), *Émissaire II* (Injecteur). |
| **SKM** | **Skill Monkey** | Couverture artisanat & exploration (*Réparation, Informatique, Démolition, Sécurité, Vigilance, Discrétion, Persuasion, Premiers secours*) : `3–4` pts comp/niv, `5–6` comp. de classe, arbres *Infiltrateur / Sapeur / Émissaire*, auras droïdes. |

### Métriques cibles pour la Phase 2 (Script de viabilité)

- **DPR** (*Damage Per Round*) : dégâts nets moyens/round contre boss étalon (`Niv. 8 RD 2`, `Niv. 16 RD 5`, `Niv. 26 RD 8`).
- **TTP / TTK** (*Time To Perish / Time To Kill*) : nombre de rounds nécessaires pour abattre le boss étalon (contrat mathématique PJ : `5–10 rds`, aucun `< 4 rds` ; pour un compagnon seul sans bonus Exilé, la zone saine Late se situe autour de `6–13 rds` selon l'archétype).
- **TTL / TTD** (*Time To Live / Time To Die*) : rounds de survie face au boss étalon ET face à l'escouade d'élites (`3× Set_3`).
- **Ratio survie (`TTL / TTP`)** : indice de viabilité autonome (`>= 1,0×` pour Tank/Bruiser, `0,7–1,2×` pour DPS pur).
- **Utilité / Soutien** : score qualitatif & chiffré en Phase 2 (proba de proc CC/débuff, réduction de dégâts apportée au groupe, couverture des 8 compétences à Niv. 26).

---

## 2. Vue panoramique des 12 Compagnons

> Légende d'affinité par archétype : **`★★★`** Naturel / Optimal · **`★★☆`** Solide / Viable · **`★☆☆`** Niche · **`—`** Inadapté.
> Les 5 compagnons en **gras** dans la colonne Multiclassage sont **convertibles en Jedi** ; les 7 autres sont **mono-classe** (limite moteur KotOR 2).

| Compagnon | Classe initiale (Niv.) | Multiclassage | TANK | BRU | DPS-M | DPS-D | ASS | CC | SUP | SKM |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Atton Rand** | Voyou `SCD` (3) | **SCD → Sentinelle `JSN`** | — | ★☆☆ | ★★☆ | ★★★ | ★★★ | ★★☆ | ★☆☆ | ★★★ |
| **Bao-Dur** | Technicien `TEC` (6) | **TEC → Gardien `JGD`** | ★★☆ | ★★★ | ★★☆ | ★☆☆ | — | ★★☆ | ★☆☆ | ★★★ |
| **Servante** *(PJ H)* | Soldat `SOL` (6) | **SOL → Gardien `JGD`** | ★★★ | ★★★ | ★★★ | ★☆☆ | ★☆☆ | ★★☆ | ★☆☆ | — |
| **Disciple** *(PJ F)* | Soldat `SOL` (6) | **SOL → Consulaire `JCN`** | ★★☆ | ★★☆ | ★★☆ | ★★☆ | — | ★★★ | ★★★ | ★☆☆ |
| **Mira** *(LS/N)* | Éclaireur `SCT` (6) | **SCT → Sentinelle `JSN`** | — | ★☆☆ | ★★☆ | ★★★ | ★★☆ | ★★★ | ★★☆ | ★★★ |
| **Kreia** | Consulaire `JCN` (3) | *Non multiclassable* | ★☆☆ | — | ★☆☆ | — | — | ★★★ | ★★★ | ★★☆ |
| **Visas Marr** | Sentinelle `JSN` (6) | *Non multiclassable* | ★★☆ | ★★★ | ★★★ | ★☆☆ | ★★★ | ★★☆ | ★★☆ | ★★☆ |
| **Mandalore** | Soldat `SOL` (5) | *Non multiclassable* | ★★★ | ★★★ | ★★☆ | ★★★ | — | ★☆☆ | — | ★☆☆ |
| **Hanharr** *(DS)* | Éclaireur `SCT` (4) | *Non multiclassable* | ★☆☆ | ★★☆ | ★★★ | ★☆☆ | ★☆☆ | ★★☆ | — | ★★☆ |
| **T3-M4** | Droïde Expert `DRX` (3) | *Non multiclassable* | — | — | — | ★☆☆ | — | ★★★ | ★★★ | ★★★ |
| **G0-T0** | Droïde Expert `DRX` (6) | *Non multiclassable* | ★☆☆ | — | — | ★☆☆ | — | ★★★ | ★★★ | ★★★ |
| **HK-47** | Droïde Combat `DRC` (6) | *Non multiclassable* | ★☆☆ | ★☆☆ | — | ★★★ | ★★★ | ★★☆ | ★☆☆ | ★☆☆ |

---

## 3. Compagnons convertibles en Jedi (Sans vs Avec Multiclassage)

### 3.1 Atton Rand (`SCD` → `JSN`)

- **Base `.utc` (Niv. 3)** : `FOR 12, DEX 16, CON 14, INT 10, SAG 10, CHA 12` · Voyou (`d6`, `4` pts comp/niv, `5` comp. de classe : *Démo, Disc, Vig, Pers, Sécu*, `11` dons N1–30).
- **Traits uniques** : *Attaque sournoise* (`+1d6` tous les 2 niv. impairs de Voyou, jusqu'à `+10d6` au Niv. 19), *Chance du voyou* (`+2/+4/+6` CA), *Esprit* (se relève tant qu'un allié est debout).
- **Impact du multiclassage (`SCD → JSN`)** :
  - **Seuils clés** : `SCD 7 / JSN 19` (Sournoise `+4d6`, maximise pouvoirs & dons `~16` dons / `~12` pouvoirs) ou `SCD 11 / JSN 15` (Sournoise `+6d6`, `~14` dons / `~10` pouvoirs).
  - **Gains** : PV `d6 → d8`, budget de dons `11 → 15–16`, accès **pouvoirs de CC** (*Insanité*, *Stase*) pour déclencher ses **propres** Attaques sournoises sans dépendre d'un autre Jedi, *Vitesse L2* en Légère (`+1 atq/rd`), immunité Peur/Stun/Paralysie, `6` comp. de classe (ajoute *Informatique* et *Premiers secours*).
  - **Pertes** : plafond d'*Attaque sournoise* (`+10d6 → +4d6/+6d6`) et paliers tardifs de *Chance du voyou*.

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons & Pouvoirs clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `atton_mono_gunslinger` | **Sans multi** (`SCD 26`) | **ASS / DPS-D / SKM** | *Ambidextrie III* · 2× Pistolets Disrupteurs (*Tir Assassin III*) | *Techniques Echanis* (non utile dist.) → **Grâce twi'lek** ou **Résilience Zabrak** (ou 0 Spé Carac faute de dons : budget 11 dons très serré !) · **Légère** + *Esquive Balistique III* | *Ambidextrie III*, *Tir Assassin III* (`+2d6` sournoise cumulée, crit `+1×`), *Tir rapide III*, *Esquive Balistique III*, *Capsule fumigène* (auto-sournoise). **Point de vigilance Phase 2** : asphyxie à `11` dons. |
| `atton_mono_sniper_gand` | **Sans multi** (`SCD 26`) | **ASS / CC / SKM** | *Duel III* · Pistolet Disrupteur 1M (*Tir Assassin III*) | *Chasseur de prime Gand III* (`INT` → Atq/Dég dist. + grenades) · **Légère** | *Duel III* (plage crit), *Tir Assassin III*, *Coup critique III*, *Gand III* (grenades étourdissantes pour auto-sournoise + compétences). |
| `atton_multi_jedi_gunslinger` | **Avec multi** (`SCD 7 / JSN 19`) | **DPS-D / ASS / CC** | *Ambidextrie III* · 2× Pistolets Blaster (*Tir d'Assaut III*) | *Résilience Zabrak* ou *Esquive Balistique III* · **Légère** (`Vitesse L2` `+1 atq/rd`, `Insanité L3`) | *Ambidextrie III*, *Tir d'Assaut III* (`+1 atq/rd`, 0 malus mêlée), *Décharge d'énergie III*, *Tir de précision III*, *Esquive Balistique III*. Pouvoirs : *Vitesse L2*, *Insanité L3* (auto-sournoise), *Barrière*. |
| `atton_multi_shadow_saber` | **Avec multi** (`SCD 11 / JSN 15`) | **ASS / DPS-M / SKM** | *Ambidextrie III* · 2× Sabres (*Laser III*) | *Techniques Echanis III* (`DEX` Atq/Dég mêlée + 0 plafond DEX) · **Légère** ou **Intermédiaire** (*Armure Tactique II* furtivité sans ceinture + course furtive) | *Ambidextrie III*, *Laser III* (`-4` saves sans save → garantit *Insanité*/*Stase*), *Déluge III*, *Echani III*. Pouvoirs : *Stase L2*, *Insanité L3*, *Vitesse L2*. |

---

### 3.2 Bao-Dur (`TEC` → `JGD`)

- **Base `.utc` (Niv. 6)** : `FOR 14, DEX 10, CON 14, INT 15, SAG 14, CHA 10` · Technicien (`d6`, `4` pts comp/niv, `5` comp. de classe : *Info, Démo, Vig, Rép, Sécu*, `11` dons N1–30).
- **Traits uniques & restrictions** : *Brise-bouclier* (bras répulseur), *Spécialiste mains nues I–II* natif, **ne peut jamais porter de bure Jedi** (armures uniquement !).
- **Impact du multiclassage (`TEC → JGD`)** :
  - **Seuil clé** : `TEC 6 / JGD 20` (conversion dès que possible pour sortir du `d6` / `11` dons).
  - **Gains** : PV `d6 → d10`, budget de dons **`11 → 19–20`** (sort de l'asphyxie totale du Technicien pur), Port Armure Lourde gratuit, `~10` pouvoirs (exploitables sous Armure Intermédiaire/Lourde grâce au dégradé de pouvoirs : *Barrière*, *Corps de Force*, *Guérison*, *Vague*, *Lancer de sabre*).
  - **Pertes** : pts de compétences/niv (`4 → 1`, donc il garde son socle Skill Monkey via `INT 15+` + ses 6 premiers niveaux de Technicien, ou *Sapeur/Infiltrateur*).
  - *Note `choices.md`* : projet en réserve pour renforcer Bao-Dur non-Jedi (dons/perks exclusifs non-Jedi) — la Phase 2 chiffrera exactement l'écart `TEC 26` vs `TEC 6 / JGD 20`.

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons & Pouvoirs clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `baodur_mono_unarmed_bruiser` | **Sans multi** (`TEC 26`) | **BRU / CC / SKM** | *Duel III* · Mains nues (*Impact III* + *Spé mains nues III*) | *Raffinement Gamorréen III* (`FOR`, `+½ FOR` compétences) ou *Résilience Zabrak III* (`RD`) · **Intermédiaire** (*Armure Tactique III*) | *Duel III*, *Impact III* (renversement 2t), *Attaque en puissance III*, *Armure Tactique III* (boucliers ×2 pour compenser d6 PV). **Point de vigilance Phase 2** : seulement `11` dons + `d6` PV. |
| `baodur_mono_sapeur_gand` | **Sans multi** (`TEC 26`) | **CC / DPS-D / SKM** | *Arme Lourde III* · Fusil Ion/Sonique (*Tir Tactique III*) ou Fusil Blaster (*Tir Pénétrant III*) | *Chasseur de prime Gand III* (`INT` Atq/Dég dist. + grenades rayon 6m `50%` éco) · **Intermédiaire** (*Armure Tactique II*) | *Arme Lourde III*, *Tir Tactique III* (stun 2t), *Gand III*, *Sapeur II* (Grenade tactique), *Robustesse III*. |
| `baodur_multi_juggernaut_saber` | **Avec multi** (`TEC 6 / JGD 20`) | **TANK / BRU / SKM** | *Arme Lourde III* (ou *Haute Cadence III*) · Double Sabre / Sabre 2M (*Laser III*) | *Résilience Zabrak III* (`RD +½ CON`, saves `+CON`, transfusion PV→PF) · **Lourde** (*Juggernaut III* : `RD 9/-` + `15%` imm.) | *Arme Lourde III*, *Laser III*, *Attaque en puissance III*, *Juggernaut III*, *Zabrak III*, *Robustesse III*. Pouvoirs (Lourde) : *Corps de Force*, *Lancer de sabre*, *Résist./Imm. Force*, *Poussée L1*. |
| `baodur_multi_tactical_monk` | **Avec multi** (`TEC 6 / JGD 20`) | **BRU / CC / SKM** | *Duel III* · Mains nues (*Impact III* + *Spé mains nues III*) | *Sérénité Ithorienne III* (`+SAG` Atq, CA sur SAG, riposte sur esquive/save) · **Intermédiaire** (*Armure Tactique III*) | *Duel III*, *Impact III*, *Déluge III*, *Ithorienne III*, *Armure Tactique III*, *Robustesse III*. Pouvoirs (Interm.) : *Barrière L3*, *Guérison*, *Vague L3*, *Stase L2*. |

---

### 3.3 La Servante / Brianna (`SOL` → `JGD`) *(PJ homme)*

- **Base `.utc` (Niv. 6)** : `FOR 14, DEX 16, CON 14, INT 10, SAG 10, CHA 14` · Soldat (`d10`, `1` pt comp/niv, `3` comp. de classe, **`23` dons N1–30**).
- **Traits uniques** : *Frappe Echani I–III*, *Spécialiste mains nues I–II*, tous ports d'armures (Lég/Interm/Lourde) natifs.
- **Impact du multiclassage (`SOL → JGD`)** :
  - **Seuil clé** : `SOL 6 / JGD 20` (immédiat : `d10` conservé, budget de dons quasi identique `23 → 22`).
  - **Gains** : `~10` pouvoirs (*Vitesse L2/L3*, *Barrière*, *Corps de Force*, *Guérison*), accès Sabre Laser + *Spé Laser*, parade de tirs laser.
  - **Pertes** : quasi nulles (`1` don max sur N1–30), ce qui rend la conversion Jedi objectivement très forte, sauf si on veut un build 100 % martial sans Force (RP / défi).

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons & Pouvoirs clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `handmaiden_mono_echani_monk` | **Sans multi** (`SOL 26`) | **BRU / CC / TANK** | *Duel III* · Mains nues (*Impact III* + *Spé mains nues III*) ou Bâton (*Impact III*) | *Techniques Echanis III* (`DEX` Atq/Dég + 0 plafond DEX) · **Légère** (*Esquive Balistique III*) | *Duel III*, *Impact III* (renversement 2t), *Déluge III*, *Echani III*, *Esquive Balistique III*, *Robustesse III* (surplus de dons → *Émissaire II* Injecteur). |
| `handmaiden_mono_juggernaut_2h` | **Sans multi** (`SOL 26`) | **TANK / DPS-M** | *Arme Lourde III* · Lame wookiee / Épée double (*Traditionnelle III*) ou Vibro-épée (*Résonance III*) | *Raffinement Gamorréen III* (`FOR`, imm. mental) ou *Résilience Zabrak III* · **Lourde** (*Juggernaut III*) | *Arme Lourde III*, *Résonance III* (`-8 Atq/Dég` sur le boss), *Attaque en puissance III*, *Juggernaut III*, *Zabrak III*, *Robustesse III*. |
| `handmaiden_multi_jedi_blademaster` | **Avec multi** (`SOL 6 / JGD 20`) | **DPS-M / BRU** | *Haute Cadence III* (Double Sabre) ou *Ambidextrie III* (2× Sabres) (*Laser III*) | *Techniques Echanis III* (`DEX`) · **Légère** (*Esquive Balistique III*) ou **Bure** | *Haute Cadence III*, *Laser III*, *Déluge III*, *Echani III*, *Esquive Balistique III*, *Robustesse III*. Pouvoirs : *Vitesse L2* (Légère) ou *L3* (Bure), *Barrière*, *Guérison*. |
| `handmaiden_multi_paladin_tank` | **Avec multi** (`SOL 6 / JGD 20`) | **TANK / SUP** | *Duel III* · Sabre 1M (*Laser III*) | *Grâce twi'lek III* (`CHA 14` base → saves groupe `+CHA`, CA `+CHA`) · **Lourde** (*Juggernaut III*) | *Duel III*, *Laser III*, *Juggernaut III*, *Grâce twi'lek III*, *Robustesse III*. Pouvoirs (Lourde) : *Corps de Force*, *Résist./Imm. Force*, *Méditation L1*. |

---

### 3.4 Le Disciple / Mical (`SOL` → `JCN`) *(PJ femme)*

- **Base `.utc` (Niv. 6)** : `FOR 14, DEX 16, CON 14, INT 10, SAG 10, CHA 14` · Soldat (`d10`, `1` pt comp/niv, `3` comp. de classe, `23` dons N1–30).
- **Traits uniques** : seul compagnon qui convertit un châssis **Soldat `d10` (3 armures)** en **Consulaire Jedi (`24` pouvoirs N1–30, +DD *Concentration de Force*)**.
- **Impact du multiclassage (`SOL → JCN`)** :
  - **Seuil clé** : `SOL 6 / JCN 20` (immédiat pour maximiser la réserve de pouvoirs et *Concentration de Force*).
  - **Gains** : `~18` pouvoirs de Force, *Concentration de Force* (`+4 DD`), accès *Éveil de Force R1–R2* (Consulaire), transformation radicale en **Contrôleur / Soutien** tout en gardant les ports d'armures et les `6×d10` PV initiaux.
  - **Pertes** : PV futurs `d10 → d6` (moyenne `~d7` sur 26 niveaux), budget de dons `23 → 17–18` (largement suffisant).

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons & Pouvoirs clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `disciple_mono_heavy_trooper` | **Sans multi** (`SOL 26`) | **TANK / DPS-D** | *Arme Lourde III* · Fusil Blaster / Arbalète (*Tir Pénétrant III*) | *Résilience Zabrak III* (`RD`, saves `+CON`) · **Lourde** (*Juggernaut III*) | *Arme Lourde III*, *Tir Pénétrant III* (`+5 dég`, repousse 3m), *Décharge d'énergie III*, *Tir de précision III*, *Juggernaut III*, *Zabrak III*, *Robustesse III*. |
| `disciple_mono_duelist_leader` | **Sans multi** (`SOL 26`) | **BRU / SUP** | *Ambidextrie III* · 2× Vibrolames (*Résonance III*) | *Grâce twi'lek III* (`CHA 14` → saves groupe & CA `+CHA`) · **Intermédiaire** (*Armure Tactique III*) | *Ambidextrie III*, *Résonance III* (`-8 Atq/Dég`), *Déluge III*, *Armure Tactique III*, *Grâce twi'lek III*, *Robustesse III*. |
| `disciple_multi_force_controller` | **Avec multi** (`SOL 6 / JCN 20`) | **CC / SUP** | *Duel III* · Sabre 1M (*Laser III* `-4` saves) | *Grâce twi'lek III* (`CHA` → DD pouvoirs + saves groupe + CA) · **Bure** (tous pouvoirs) | *Éveil de Force : Pénétrant II + Amplifié II + Prolongé*, *Laser III*, *Grâce twi'lek III*, *Robustesse III*. Pouvoirs : *Insanité L3*, *Champ de stase*, *Tempête*, *Méditation de combat L3*, *Guérison*. |
| `disciple_multi_armored_cleric` | **Avec multi** (`SOL 6 / JCN 20`) | **SUP / TANK / CC** | *Duel III* · Sabre 1M (*Laser III*) | *Résilience Zabrak III* (`RD`, transfusion PV→PF, saves `+CON`) · **Intermédiaire** (*Armure Tactique III*) | *Armure Tactique III* (boucliers ×2), *Zabrak III*, *Éveil Pénétrant II + Prolongé*, *Robustesse III*. Pouvoirs (Interm.) : *Barrière L3*, *Guérison/Revitalisation*, *Vague L3*, *Stase L2*, *Méditation L2*. |

---

### 3.5 Mira (`SCT` → `JSN`) *(Côté Lumineux / Neutre)*

- **Base `.utc` (Niv. 6)** : `FOR 10, DEX 16, CON 12, INT 14, SAG 11, CHA 10` · Éclaireur (`d8`, `3` pts comp/niv, `5` comp. de classe : *Info, Démo, Vig, Rép, Premiers secours*, `16` dons N1–30).
- **Traits uniques** : *Éclaireuse* (ne déclenche jamais les mines), *Esquive Totale* (`EVASION` natif), *Lance-poignet* (fléchettes & roquettes DD `12 + Niv + INT`), *Ciblage I–II*, *Tir de précision I*.
- **Impact du multiclassage (`SCT → JSN`)** :
  - **Seuil clé** : `SCT 6 / JSN 20` (ou `SCT 7` pour *Ciblage III* si souhaité, mais `SCT 6` suffit pour garder tous ses dons signatures).
  - **Gains** : `~13` pouvoirs (*Vitesse L2* en Légère = `+1 atq/rd` à distance ! + *Barrière*, *Insanité*, *Stase*), `+1–2` dons (`16 → 17–18`), immunité Peur/Stun/Paralysie, ajoute *Discrétion, Sécurité, Persuasion* en classe.
  - **Pertes** : quasi nulles (`d8` identique, `3` pts comp/niv identique, garde *Esquive Totale* + *Lance-poignet* + *Éclaireuse*).

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons & Pouvoirs clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `mira_mono_rocket_gand` | **Sans multi** (`SCT 26`) | **CC / DPS-D / SKM** | *Ambidextrie III* · 2× Pistolets (*Tir d'Assaut III*) ou *Tir Tactique III* + **Lance-poignet** | *Chasseur de prime Gand III* (`INT 14+` → Atq/Dég dist. + grenades/roquettes DD `12+Niv+INT` + `50%` non-conso) · **Légère** (*Esquive Balistique III*) | *Ambidextrie III*, *Tir d'Assaut III* (`+1 atq/rd`), *Gand III*, *Tir de précision III*, *Sapeur II* (Grenade tactique), *Esquive Balistique III*, *Robustesse III*. |
| `mira_mono_sharpshooter` | **Sans multi** (`SCT 26`) | **DPS-D / ASS / SKM** | *Arme Lourde III* · Fusil Disrupteur (*Tir Assassin III*) ou Fusil Blaster (*Tir Pénétrant III*) | *Résilience Zabrak* (survie) ou *Gand II* · **Légère** (*Esquive Balistique III*) | *Arme Lourde III*, *Tir Assassin III* (`+2d6` sournoise, crit `+1×`), *Coup critique III*, *Tir de précision III*, *Esquive Balistique III*, *Robustesse III*. |
| `mira_multi_jedi_gunslinger` | **Avec multi** (`SCT 6 / JSN 20`) | **DPS-D / CC / SKM** | *Ambidextrie III* · 2× Pistolets Blaster (*Tir d'Assaut III*) | *Chasseur de prime Gand III* (`INT` dist. + Lance-poignet + compétences) · **Légère** (*Esquive Balistique III*) | *Ambidextrie III*, *Tir d'Assaut III*, *Décharge d'énergie III*, *Tir de précision III*, *Gand III*, *Esquive Balistique III*. Pouvoirs : *Vitesse L2* (`+1 atq/rd`), *Insanité L3*, *Barrière*. |
| `mira_multi_echani_sentinel` | **Avec multi** (`SCT 6 / JSN 20`) | **DPS-M / ASS / SKM** | *Ambidextrie III* · 2× Sabres (*Laser III*) | *Techniques Echanis III* (`DEX 16` → Atq/Dég mêlée + 0 plafond DEX) · **Légère** (*Esquive Balistique III*) | *Ambidextrie III*, *Laser III*, *Déluge III*, *Echani III*, *Esquive Balistique III*, *Robustesse III*. Pouvoirs : *Vitesse L2*, *Stase L2*, *Guérison*. |

---

## 4. Compagnons mono-classe (Non multiclassables — Variantes d'archétypes)

> Ces 7 compagnons **ne peuvent pas se multiclasser** dans KotOR 2. Pour chacun, le système propose **2 à 3 builds mono-classe distincts** afin de comparer leurs meilleurs archétypes RPG en Phase 2.

### 4.1 Kreia (`JCN` pure — Non multiclassable)

- **Base `.utc` (Niv. 3)** : `FOR 10, DEX 16, CON 16, INT 14, SAG 16, CHA 12` · Consulaire (`d6`, `2` pts comp/niv, `4` comp. de classe, `15` dons & **`24` pouvoirs** N1–30).
- **Traits uniques & restrictions** : **1 seule main** (`1M` uniquement, impossible de porter 2 armes ou arme 2M), **Lien de Force** (partage ses buffs personnels avec l'Exilé : *Vitesse*, *Barrière*, *Armure de Force*, *Talent* !), accès **R3 Maître Jedi (*Éveil de Force* Amplifié III / Pénétrant III)** dès Niv. 15+ dans l'Overhaul.

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons & Pouvoirs clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kreia_mono_force_sage` | **Mono** (`JCN 26`) | **CC / SUP** | *Duel I* · Sabre 1M (stat stick cristaux SAG/CHA/PF) | *Sérénité Ithorienne III* (`SAG 16+` → CA sur SAG, saves `+½ SAG`, riposte) · **Bure** | *Éveil de Force : Pénétrant III + Amplifié III + Prolongé* (durée buffs `×2` partagés par *Lien de Force* !), *Ithorienne III*, *Robustesse III*. Pouvoirs : *Vitesse L3*, *Armure de Force*, *Méditation L3*, *Insanité L3*, *Champ de stase*, *Tempête*, *Guérison*. |
| `kreia_mono_bond_support` | **Mono** (`JCN 26`) | **SUP / CC / SKM** | *Duel III* · Sabre 1M (*Laser III* `-4` saves) | *Grâce twi'lek III* (`+CHA` saves groupe & CA) · **Bure** | *Éveil Pénétrant III + Prolongé*, *Grâce twi'lek III*, *Duel III*, *Laser III*, *Émissaire II*. Pouvoirs : *Vitesse L3*, *Barrière L3*, *Méditation L3*, *Guérison/Revitalisation*, *Affliction/Peste*. |

---

### 4.2 Visas Marr (`JSN` pure — Non multiclassable)

- **Base `.utc` (Niv. 6)** : `FOR 12, DEX 18, CON 12, INT 10, SAG 12, CHA 15` · Sentinelle (`d8`, `3` pts comp/niv, `6` comp. de classe, `18` dons & `16` pouvoirs N1–30).
- **Traits uniques** : `DEX 18` + `CHA 15` de départ, *Vision de Force*, accès **R3 Assassin Sith (*Armure Tactique III*, *Esquive Balistique III*, *Esquive Totale*)** dès Niv. 15+ dans l'Overhaul.

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons & Pouvoirs clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `visas_mono_sith_assassin` | **Mono** (`JSN 26`) | **DPS-M / ASS** | *Ambidextrie III* · 2× Sabres (*Laser III*) | *Techniques Echanis III* (`DEX 18+` → Atq/Dég mêlée + 0 plafond DEX) · **Légère** (*Esquive Balistique III* + *Esquive Totale*) | *Ambidextrie III*, *Laser III*, *Déluge III*, *Echani III*, *Esquive Balistique III*, *Esquive Totale*, *Robustesse III*. Pouvoirs : *Vitesse L2*, *Insanité L3*, *Barrière*. |
| `visas_mono_tactical_duelist` | **Mono** (`JSN 26`) | **BRU / CC / SUP** | *Duel III* (ou *Haute Cadence III* Double Sabre) · Sabre (*Laser III*) | *Grâce twi'lek III* (`CHA 15+` → saves groupe & CA `+CHA`) · **Intermédiaire** (*Armure Tactique III* boucliers ×2 + furtivité sans ceinture) | *Duel III*, *Laser III*, *Coup critique III*, *Armure Tactique III*, *Grâce twi'lek III*, *Esquive Totale*, *Robustesse III*. Pouvoirs : *Barrière L3*, *Guérison*, *Vague L3*, *Stase L2*. |

---

### 4.3 Mandalore / Canderous Ordo (`SOL` pur — Non multiclassable)

- **Base `.utc` (Niv. 5)** : `FOR 15, DEX 12, CON 15, INT 12, SAG 12, CHA 12` · Soldat (`d10`, `1` pt comp/niv, `3` comp. de classe, **`23` dons N1–30**).
- **Traits uniques & restrictions** : **Armure lourde mandalorienne verrouillée** (`a_heavy_x01`, `CA 10–11, DEX +0/+1, RD 4/-`, Sous-couche complète), régénération passive (`+4` PV), *Implants modulables*, *Courage mandalorien*.
- *Note `choices.md`* : projet en réserve pour enrichir ses outils tactiques actifs (son DPR/TTD pur est déjà très solide : `66,0 DPR / TTD 16,1 r` en Late).

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `mandalore_mono_heavy_gunner` | **Mono** (`SOL 26`) | **TANK / DPS-D** | *Arme Lourde III* · Blaster Lourd à Répétition / Fusil (*Tir Pénétrant III*) ou *Tir d'Assaut III* | *Résilience Zabrak III* (`RD +½ CON`, saves `+CON`) · **Lourde verrouillée** (*Juggernaut III* : `RD 9/-` + `15%` imm.) | *Arme Lourde III*, *Tir Pénétrant III* (`+5 dég`, repousse 3m), *Décharge d'énergie III*, *Tir de précision III*, *Juggernaut III*, *Zabrak III*, *Robustesse III*, *Sapeur II*. |
| `mandalore_mono_melee_juggernaut` | **Mono** (`SOL 26`) | **TANK / BRU / DPS-M** | *Arme Lourde III* · Vibro-épée (*Résonance III*) ou Lame wookiee (*Traditionnelle III*) | *Raffinement Gamorréen III* (`FOR 15+`, imm. mental, Adaptateur) · **Lourde verrouillée** (*Juggernaut III*) | *Arme Lourde III*, *Résonance III* (`-8 Atq/Dég` sur boss), *Attaque en puissance III*, *Juggernaut III*, *Gamorréen III*, *Robustesse III*, *Émissaire II* (Injecteur). |

---

### 4.4 Hanharr (`SCT` pur — Non multiclassable) *(Côté Obscur)*

- **Base `.utc` (Niv. 4)** : `FOR 20, DEX 13, CON 20, INT 10, SAG 12, CHA 8` · Éclaireur (`d8`, `3` pts comp/niv, `5` comp. de classe, `16` dons N1–30).
- **Traits uniques & restrictions** : **0 armure** (ne peut porter ni armure ni bure, 0 arbre d'armure !), *Rage wookiee I–III* (`+FOR`, immunité mental/peur, mais `-CA`), *Robustesse wookiee* (`+2 PV/niv`, RD).
- *Note `choices.md`* : décrochage défensif identifié en Late (`57,0 DPR / TTD 5,2 r`, ratio `0,46×`) → la Phase 2 permettra de quantifier exactement l'apport de *Zabrak III* vs *Gamorréen III* vs *Ithorienne III* avant toute refonte.

| ID Build | Mode | Archétype | Posture & Arme | Spé Carac & Armure | Dons clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hanharr_mono_berserker_2h` | **Mono** (`SCT 26`) | **DPS-M / CC** | *Arme Lourde III* · Lame wookiee / Épée de Freyyr (*Traditionnelle III*) ou *Résonance III* | *Raffinement Gamorréen III* (`FOR 20+` → `250% FOR` en Arme Lourde III ! + imm. mental) · **Sans armure** | *Arme Lourde III*, *Traditionnelle III* (`-3 CA` cumulable) ou *Résonance III* (`-8 Atq/Dég` pour survivre), *Attaque en puissance III*, *Gamorréen III*, *Robustesse III*. |
| `hanharr_mono_zabrak_bruiser` | **Mono** (`SCT 26`) | **BRU / DPS-M** | *Ambidextrie III* (ou *Haute Cadence III*) · 2× Vibro-épées (*Résonance III*) | *Résilience Zabrak III* (`CON 20+` → grosse `RD +½ CON` + saves `+CON`, compense l'absence d'armure !) · **Sans armure** | *Ambidextrie III* (`+6 CA` précieux sans armure !), *Résonance III* (`-8 Atq/Dég` sur le boss), *Déluge III*, *Zabrak III*, *Robustesse III*. |

---

### 4.5 T3-M4 (`DRX` pur — Non multiclassable) *(Refonte Droïdes)*

- **Base `.utc` (Niv. 3)** : `FOR 8, DEX 14, CON 14, INT 17, SAG 12, CHA 11` · Droïde Expert (`d8`, `3` pts comp/niv → `5/5` skills dès INT 18 N4, `11` dons, **`15` capacités droïdes** N1–30).
- **Traits uniques** : *Surcharge Astromécano* (Établi illimité en dialogue, aura PJ `+2/+4/+6` Réparation & Informatique, `+1/+2/+3` aux DD de ses capacités droïdes), réserve **`3 → 4 → 5` charges** (`DD = 10 + Niv + INT + 1/2/3`), **pas de Spé Carac organiques**.

| ID Build | Mode | Archétype | Posture & Arme | Blindage | Dons & Capacités Droïdes clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `t3m4_mono_tactical_support` | **Mono** (`DRX 26`) | **SKM / SUP / CC** | *Duel III* · Pistolet Ion/Sonique (*Tir Tactique III*) | **Blindage Lourd** (`CA 10, DEX +1, RD 4/-`) | *Duel III* (plage crit pour proc stun), *Tir Tactique III* (stun 2t), *Robustesse III*, *Infiltrateur II* / *Sapeur II*. Capacités (`5` charges) : *Dôme de Déflection III*, *Essaim de Nanobots III*, *Balise de Ciblage III*, *Impulsion IEM III*, *Ancre Magnétique III*. |
| `t3m4_mono_turret_controller` | **Mono** (`DRX 26`) | **CC / DPS-D / SKM** | *Ambidextrie III* · 2× Pistolets Blaster (*Tir d'Assaut II/III*) | **Blindage Moyen** (`CA 7, DEX +5, RD 2/-`) | *Ambidextrie III*, *Tir d'Assaut*, *Tir de précision III*, *Robustesse III*. Capacités (`5` charges) : *Déploiement de Tourelle III* (Gatling cône + explosion), *Décharge en Chaîne III*, *Surcharge Optique III*, *Rayon Découpeur III*. |

---

### 4.6 G0-T0 (`DRX` pur — Non multiclassable) *(Refonte Droïdes)*

- **Base `.utc` (Niv. 6)** : `FOR 8, DEX 14, CON 16, INT 18, SAG 12, CHA 12` · Droïde Expert (`d8`, `5/5` skills exacts dès N6 à INT 18, `11` dons, **`12` capacités droïdes** N1–30).
- **Traits uniques** : *Réseau de l'Échange* (aura PJ `+2/+4/+6` Sécurité, Vigilance & Discrétion ; **CA sur `max(INT, DEX)`** ; **Immunité aux coups critiques pour tout le groupe**), camouflage personnel, immunité aux mines, réserve **`2 → 3 → 4` charges**, **pas de Spé Carac organiques**.

| ID Build | Mode | Archétype | Posture & Arme | Blindage | Dons & Capacités Droïdes clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `g0t0_mono_aegis_controller` | **Mono** (`DRX 26`) | **SUP / CC / SKM** | *Duel III* · Pistolet Ion/Sonique (*Tir Tactique III*) | **Blindage Léger** (`CA 5, DEX/INT +10` → CA énorme grâce à `max(INT, DEX)` !) | *Duel III*, *Tir Tactique III*, *Robustesse III*, *Infiltrateur II* (Cellule déflectrice). Capacités (`4` charges) : *Dôme de Déflection III*, *Balise de Ciblage III*, *Surcharge Optique III*, *Impulsion IEM III*, *Ancre Magnétique III* + **Immunité crits groupe** passive. |
| `g0t0_mono_saboteur_gunner` | **Mono** (`DRX 26`) | **CC / DPS-D / SKM** | *Ambidextrie III* · 2× Pistolets Disrupteurs (*Tir Assassin*) ou Blaster (*Tir d'Assaut*) | **Blindage Moyen** (`CA 7, DEX/INT +5, RD 2/-`) | *Ambidextrie III*, *Tir de précision III*, *Sapeur II*, *Robustesse III*. Capacités (`4` charges) : *Déploiement de Tourelle III*, *Décharge en Chaîne III*, *Rayon Découpeur III*, *Essaim de Nanobots III*. |

---

### 4.7 HK-47 (`DRC` pur — Non multiclassable) *(Refonte Droïdes)*

- **Base `.utc` (Niv. 6)** : `FOR 12, DEX 16, CON 14, INT 14, SAG 10, CHA 14` · Droïde de Combat (**`d12` PV**, `2` pts comp/niv, `3/5` skills : *Démo, Vig, Rép*, **`16` dons**, **`9` capacités droïdes** N1–30).
- **Traits uniques** : *Protocole d'Assassinat* (**Attaque sournoise `+1d6/+2d6/+3d6`**, aura PJ `+2/+4/+6` Persuasion, **`+1` charge sur coup critique confirmé** [max `1/2/3×` par combat]), réserve **`1 → 2 → 3` charges**, **pas de Spé Carac organiques**.

| ID Build | Mode | Archétype | Posture & Arme | Blindage | Dons & Capacités Droïdes clés (Niv. 26) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hk47_mono_crit_assassin` | **Mono** (`DRC 26`) | **ASS / DPS-D** | *Arme Lourde III* · Fusil Disrupteur (*Tir Assassin III* : `+2d6` sournoise cumulée = **`+5d6`**, crit `+1×`) | **Blindage Léger** (`CA 5, DEX +10`) ou **Moyen** (`CA 7, DEX +5, RD 2/-`) | *Arme Lourde III*, *Tir Assassin III*, *Coup critique III* (alimente la recharge de charges sur crit !), *Tir de précision III*, *Robustesse III*. Capacités (`3` charges + jusqu'à `+3` sur crits) : *Balise de Ciblage III*, *Rayon Découpeur III*, *Surcharge Optique III*. |
| `hk47_mono_heavy_repeater` | **Mono** (`DRC 26`) | **DPS-D / BRU** | *Arme Lourde III* · Fusil Blaster / Arbalète (*Tir Pénétrant III* `+5 dég` + Chambrage) | **Blindage Lourd** (`CA 10, DEX +1, RD 4/-`, combiné au `d12` PV) | *Arme Lourde III*, *Tir Pénétrant III*, *Décharge d'énergie III*, *Tir de précision III*, *Robustesse III*. Capacités : *Déploiement de Tourelle III*, *Dôme de Déflection III*, *Impulsion IEM III*. |

---

## 5. Synthèse des 34 Builds prêts pour la simulation (Phase 2)

Le catalogue machine-readable correspondant est enregistré dans [`companion_builds.json`](companion_builds.json) (**34 builds** couvrant les **12 compagnons** : `20` builds pour les 5 convertibles [`10` Mono + `10` Multi] et `14` builds pour les 7 mono-classe).

### Points clés que le script Phase 2 devra arbitrer / mesurer

1. **Écart Mono-classe vs Multiclassage** sur les 5 convertibles :
   - **Bao-Dur (`TEC 26` vs `TEC 6 / JGD 20`)** et **Atton (`SCD 26` vs `SCD 7–11 / JSN 15–19`)** : quantifier précisément l'impact du plafond à `11` dons + `d6` PV en mono-classe.
   - **Servante & Disciple (`SOL 26` vs `SOL 6 / JGD|JCN 20`)** et **Mira (`SCT 26` vs `SCT 6 / JSN 20`)** : mesurer si le mono-classe conserve une niche réelle (ex. *Juggernaut* pur ou *Gand III* pur) face à l'apport de *Vitesse* et des pouvoirs.
2. **Viabilité des non-Jedi organiques** (**Mandalore**, **Hanharr**, **Bao-Dur non-Jedi**) face aux Jedi compagnons (**Servante**, **Visas**, **Kreia**) et aux Droïdes refondus (**HK-47**, **T3-M4**, **G0-T0**) — alimentera directement la décision en réserve dans `choices.md`.
3. **Équilibre des archétypes** : vérifier que chaque rôle (`TANK`, `BRU`, `DPS-M`, `DPS-D`, `ASS`, `CC`, `SUP`, `SKM`) dispose d'au moins 2 compagnons crédibles côté Lumineux comme côté Obscur (en tenant compte des paires exclusives `Servante/Disciple` et `Mira/Hanharr`).
