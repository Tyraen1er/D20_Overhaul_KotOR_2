# Équipement, Établi, Cristal Personnel & Armures

> Sources opérationnelles : `csv/fr/` (*armes*, *Améliorations*, *Craft*, *Armures* et les 6 CSV d'équipement). En cas de divergence, les CSV font foi.

## 1. Armes, Établi & Cloisonnement des améliorations

- **Plafonds de dégâts moyens des upgrades d'armes** (226 pièces dans *Améliorations.csv*) : Early (`Niv. 1–10`, Mk I) **`+2`** · Mid (`Niv. 11–18`, Mk II) **`+5`** · Late (`Niv. 19+`, Mk III) **`+10`** *(pour une arme disposant de tous ses slots)*.
- **Verrou de niveau du Craft (`itemcreate.2da`)** : **`Mk I = Niv. 1 / Mk II = Niv. 10 / Mk III = Niv. 15 / Mk IV-T5 = Niv. 20`** (`1 / 10 / 18` sur lignées 3 tiers). Toutes les armes de base non-laser et **4 armures de base sobres** (`ov_a_robe_base`, `ov_a_light_base`, `ov_a_med_base`, `ov_a_heavy_base`, `-1 CA` sous le loot T1 propre, `60/80/120/160` cr, Rép. `2/3/4/5`) sont craftables dès le Niv. 1, avec prix harmonisés (`Cost = AddCost` : `25–100` cr / `1–5` comp en 1M ; `35–200` cr / `1–10` comp en 2M/Double/Répétition/Disrupteur). *Bâton Gaffi* retiré.
- **Hiérarchie des slots par famille (`UpgradeLevel`) & cloisonnement strict** *(1 seul slot à dégâts bruts réguliers par catégorie)* :
  - **Mêlée (`Poignée 1 < Lame 2 < Cellule 3`)** : *Mains nues* (0) · *Impact* (1 : Poignée) · *Traditionnelle* (2 : Poignée, Lame) · *Résonance* (3 : Poignée, Lame, Cellule).
    - *Poignée* : `+Atq` / `+CA` (`0` dégât) · *Lame* : `Acéré`, `Critiques massifs`, *On-Hit* scalés, `vs Droïdes` (`0` dégât brut) · ***Cellule*** *(Résonance seule)* : **seul slot à dégâts réguliers**.
  - **Distance (`Lunette 1 < Pack 2 < Chambrage 3`)** : *Tir Tactique* (1 : Lunette) · ***Tir d'Assaut* & *Tir Assassin*** (2 : Lunette, Pack) · *Tir Pénétrant* (3 : Lunette, Pack, Chambrage).
    - *Lunette* : `+Atq`, `Acéré`, ***On-Hit* scalés** (`0` dégât) · *Pack* : `Critiques massifs`, `Ion / vs Droïdes & Boucliers`, ou léger bonus constant (`+1..+3` max) · ***Chambrage*** *(Tir Pénétrant seul)* : **seul slot à gros dégâts bruts**.
  - **Sabre Laser** : *Émetteur* (`+CA`, Parade, ***On-Hit* scalés**, `0` dégât) · *Lentille* (`+Atq`, `Acéré`, `Critiques massifs`, `0` dégât) · ***Cellule*** (**seul slot à dégâts réguliers**) · *Cristaux ×2* (`+Caracs`, Régén PV/PF, `+Atq`, Parade, `vs Alignement/Droïdes`, `0` dégât brut générique).
- **Compensation des familles à 1–2 slots** : dés de base plus élevés, plage de critique élargie ou multiplicateur supérieur (ex. `Heavy_Blaster` `1d12`, `Hold_Out_Blaster` `1d6`, `Double sabre` `2d8`, `Lame wookiee` `1d10 20/×3`).
- **Armes nommées, loot, 6 reliques endgame & 5 armes T3 de maître** : retrait des dégâts gratuits sur les armes craftables Niv. 1 (`w_melee_03`, `w_melee_09`) ; plafond des bonus `.uti` de série par palier (**T1–14 : `+2`** · **T15–22 : `+1d4`/`+3`** · **T23–30 : `+1d6`/`+4`**) ; **6 reliques** (*Arg'garok*, *Épée de Freyyr*, *Bâton électrique géonosien*, *Blaster de Freedon Nadd* recalibré `+1d10` Énergie / `+4` Atq / `Acéré` / `Critiques massifs +1d8`, *Fusil auto zabrak*, *Fusil à répétition d'Ondéron*) à `ulvl = 0` (non modifiables) ; **5 armes T3 de maître** (`ov_w_dbl_t3`, `ov_w_ssw_t3`, `ov_w_vsw_t3`, `ov_w_bow_t3`, `ov_w_ion_t3` — établi Niv. 20 & boutiques endgame) pour couvrir les 5 sous-types dépourvus de T23–30 en vanilla.
- **Équipement (6 CSV : Casques, Implants, Gants, Ceintures, Brassards, Armures items)** : plafond strict **`+1 / +2`** par carac (max **`+3`** légendaire sur une stat unique), couverture des 6 caracs sur les 5 slots majeurs ET sur les **Bures + Armures de Tiers supérieur (Paliers 9–15+)** sans verrou LS/DS (parité Late Game `Score 41–46` / `Mod +15..+18` sur les 6 caracs), prix d'armures harmonisés en courbe monotone `100–25 000` cr (`Cost == AddCost`, Zeison Sha / Jal Shey alignées sur Légère), RD exactes via `iprp_resistcost.2da` (`2/3/4/6/12/-`).

## 2. Cristal personnel de l'Exilé

- **Stats (3 paliers, `0` dégât brut / `0` On-Hit / `0` save)** : **`+2/+1/0`** (`Niv. 1–14`), **`+4/+2/+1`** (`Niv. 15–21`), **`+6/+4/+2`** (`Niv. 22+`) sur `1re / 2e / 4 autres stats` (attribué auto sur les 2 meilleures stats de base, personnalisable via Kreia : `30 paires × 3 paliers = 90 .uti`).
- **Effets de multiclassage (2 cumulables max : Base + Prestige, quand monté dans le sabre tenu)** :
  - *Base* : **Gardien** (`+1 PV/niv` & `+1 Atq`) · **Sentinelle** (`+1 Atq/CA/Saves`) · **Consulaire** (`coût PF -10 %`).
  - *Prestige* : **Maître d'Armes** (`On-Hit +1 Atq & +1 CA` 2 rds, cap `+5`) · **Maraudeur** (`On-Hit` soin `+1 % PV max`) · **Jedi protecteur** (`+3` toutes compétences) · **Assassin** (`Critiques massifs +2d6` & `+1` plage) · **Maître Jedi** (`+2 DD` & durée buffs `+25 %`) · **Seigneur Sith** (`+2 DD` & `Régén PF +3`).

## 3. Armures, Défenses & Dégradé de Pouvoirs

| Catégorie | CA base | Plafond DEX | RD native (Phys & Én.) | Accès Établi (`UpgradeLevel`) |
| :--- | :---: | :---: | :---: | :--- |
| **Bure / Sans armure** | `0–1` | Illimité | `0` | `ulvl 0` (0 slot) |
| **Légère** *(dont Ubese & Zeison Sha / Jal Shey)* | **`5–6`** | **`+8` à `+10`** | `0` | **`ulvl 1`** (1 slot : 15 Sous-couches légères) |
| **Intermédiaire** | **`7–8`** | **`+4` à `+5`** | **`RD 2/-`** | **`ulvl 6`** (2 slots : 30 Sous-couches + **30 Sur-couches exclusives renforcées**) |
| **Lourde** | **`10–11`** | **`+0` à `+1`** | **`RD 4/-`** | **`ulvl 2`** (1 slot : 30 Sous-couches complètes) |

### Plafond d’esquive

La CA de base de l’armure et la DEX admise sont comptées séparément. Les bonus d’esquive de l’équipement, d’Ambidextrie, d’Armure Tactique et de la compensation d’Échani III s’additionnent dans un solde plafonné à +10 après malus. Deux émetteurs de +4 peuvent donc ne laisser que +2 à Ambidextrie III. La déflexion est une catégorie distincte qui conserve le plus fort effet positif et reste active contre un attaquant non perçu. [Diagnostic moteur](../../Mod-Moteur/documentation/pieges_pykotor_et_odyssey.md#L161).

Le correctif d’Échani III intégré au paquet local inclut la propriété 68 intrinsèque et les ajustements des sous-couches portant un marqueur. Une sous-couche déjà présente dans une ancienne sauvegarde peut manquer de ce marqueur. Son retrait et son remontage restent à vérifier en jeu. [Correctif et cas de contrôle](../../Mod-Moteur/content/correctif_d3_2026-12-26.md).

### Hiérarchie et spécialisations

- **Hiérarchie CA** : *Nue* = Légère (`14–15`) > Intermédiaire (`12`) > Lourde (`11`) · *Survie sans Barrière* = Bure < Légère < Intermédiaire + bouclier < Lourde · *TTK* = Bure (`+2` atq Vitesse L3) < Légère (`+1` atq Vitesse L2) < Intermédiaire ≈ Lourde.
- **Exception *Tenue de danse* (`Slave_Outfit` / `g_danceroutfit`, ID `100`)** : classée Sans armure (`0` CA, `0` RD, `0` slot, tous pouvoirs), utilise **`max(CHA, DEX)`** pour son bonus de carac à la CA.
- **Trois arbres d'armures (3 rangs — calibrage C3)** :
  - **Juggernaut** *(lourde)* : `RD 1/2/3/-` + immunité tous dégâts `5/10/15 %` *(cumul max avec native + Robustesse II = `RD 9/-` + upgrades + `15 %` imm.)*.
  - **Armure Tactique** *(interm.)* : `RD 1/2/3/-`, `+1/+2/+3 CA` ; R1 durée boucliers `+100 %` & furtivité sans ceinture ; R2 absorption boucliers `×1,5` & Course furtive ; R3 absorption boucliers `×2`.
  - **Esquive Balistique** *(légère)* : Esquive `10/20/25 %` + `+2/+3/+4 CA base` (ne relève pas le plafond DEX).
- **Dégradé de pouvoirs par palier (`forbiditemmask` + fallback scripté + remboursement instantané de PF)** : sur **10 lignées** (9 offensives/contrôle + *Vitesse* + *Méditation de combat*), si le rang possédé dépasse l'armure portée, le pouvoir reste lançable, rétrograde automatiquement vers le rang autorisé et **rembourse instantanément la différence de PF** (`coût_lancé − coût_effectif`).
  - **Bure** = tous (dont *Vitesse L3* `+2 atq/rd`, *Armure de Force*, *Champ de stase*, *Tempête*, *Mise à mort*, *Absorption de vie/Festin*).
  - **Légère** = *Vitesse L1–L2* (`+1 atq/rd`, fallback L3→L2), *Talent*, *Suppression/Destruction*, *Insanité L3*, *Cri L2–L3*, *Foudre L2*, *Méditation L3*, *Écrasement* + interm./lourde (**aucune exception Force-friendly** sur Ubese / Zeison Sha).
  - **Intermédiaire** = *Guérison/Soins*, *Revitalisation*, *Barrière* (`RD 2/4/6`), *Résist. Énergie* (`RD 2/4/6`), *Méditation L2*, *Tourbillon/Vague L2–L3*, *Horreur L2*, *Stase L2*, *Choc L1*, *Cri L1*, *Désact./Destr. droïde L2–L3*, *Affliction/Peste L2–L3*, *Subterfuge/Confusion*, *Spectre*, *Grâce LS* + lourde.
  - **Lourde** = *Corps de Force*, *Lancer de sabre*, *Résist./Imm. Force*, *Absorption*, *Parade/Renvoi*, *Contrôle respiration*, 5 ultimes de prestige + rangs d'ouverture : *Méditation L1*, *Poussée L1*, *Terreur L1*, *Blessure L1*, *Étouffement L2*, *Étourdissement L1*, *Étourdissement droïde L1*, *Lenteur L1*.
- ***Condition physique I–III*** : supprimé et fusionné dans les 3 arbres utilitaires *Infiltrateur / Sapeur / Émissaire I–II* (cf. [`classes_dons_et_pouvoirs.md`](classes_dons_et_pouvoirs.md) §5).
