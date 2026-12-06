# Audit — Dégradé par palier (`L1 / L2 / L3`) & Fallback Scripté des Pouvoirs sous Armure

> Date : 2026-12-06 · Statut : **VALIDÉ & TRANSMIS À `Organisateur`** (`Spé Pouvoirs.csv` et `documentation/equipement_etabli_et_armures.md` mis à jour).
> Principe technique : **fallback dégradé en script** (`Ov_GetArmorTier(oCaster)` dans `k_sp1_generic.nss`) — si un joueur connaît un rang supérieur (ex. `L3`) mais porte une armure qui n'autorise que `L1` ou `L2`, le pouvoir reste lançable, applique automatiquement l'effet du rang autorisé et **rembourse instantanément la différence de PF** (`coût_lancé − coût_effectif`), avec avertissement explicite (armures autorisées/interdites par rang) dans chaque description.

---

## 1. Principe d'équilibrage

- **OUI au dégradé par palier** sur les lignées **offensives et de contrôle** qui passent naturellement du monocible (`L1`) au contrôle/cône (`L2`) puis à l'AoE massif (`L3`).
- **NON au dégradé en Armure lourde** sur les **buffs de survie, de stats de groupe, de soin et de *Vitesse***, afin de préserver intacte l'identité des 4 catégories d'armures (C3) et le contrat mathématique (`TTK ≥ 4 rds`, `TTD` Lourde déjà le plus haut du jeu).

---

## 2. Lignées retenues pour le dégradé par palier + fallback (9 lignées)

| # | Lignée | Actuel | **Proposition dégradée** | Impact contrat mathématique |
| :-: | :--- | :---: | :--- | :--- |
| 1 | ***Vitesse*** *(Pointe / Chevalier / Maître)* | L1–L2 Lég. / L3 Bure | **L1–L2 Légère · L3 Bure** *(+ **fallback L3→L2** en Légère)* | Supprime le piège UI sans donner `+1` atq/rd à l'Intermédiaire/Lourde. |
| 2 | ***Poussée / Tourbillon / Vague*** | Interm. | **L1 Lourde · L2–L3 Intermédiaire** | `L1` monocible (`= Niv` + stun 3 s) pur contrôle court ; AoE `L3` reste Interm. |
| 3 | ***Terreur / Horreur / Insanité*** | Légère | **L1 Lourde · L2 Intermédiaire · L3 Légère** | `L1` monocible `-4 Atq` (synergie *Bris de volonté* + *Corps de Force*) ; AoE reste Interm./Légère. |
| 4 | ***Blessure / Étouffement / Mise à mort*** | Bure | **L1–L2 Lourde · L3 Bure** *(variante stricte : L1 Lourde / L2 Interm. / L3 Bure)* | Exauce le fantasme « Vador » (`L2` monocible `1d6/Niv` + stun 6 s, 30 PF < DPR sabre) ; `L3` `1d8/Niv` sans cap reste Bure. |
| 5 | ***Étourdissement / Stase / Champ de stase*** | Bure | **L1 Lourde · L2 Intermédiaire · L3 Bure** | Miroir Lumineux monocible de *Terreur/Blessure* ; `L3` AoE `36 s` reste Bure. |
| 6 | ***Choc / Foudre / Tempête de Force*** | Bure | **L1 Intermédiaire · L2 Légère · L3 Bure** | Garde la foudre en magie interm./légère/bure (`L3` AoE sans cap reste Bure). |
| 7 | ***Étourdissement / Désact. / Destr. droïde*** | Interm. | **L1 Lourde · L2–L3 Intermédiaire** | `L1` monocible anti-droïde en Lourde ; AoE `5–6 m` reste Interm. |
| 8 | ***Lenteur / Affliction / Peste*** | Interm. | **L1 Lourde · L2–L3 Intermédiaire** | `L1` debuff monocible `-3` caracs en Lourde ; `-6/-9` + DD bonus restent Interm. |
| 9 | ***Cri de Force / amélioré / de maître*** | Légère | **L1 Intermédiaire · L2–L3 Légère** | `L1` étant déjà un cône `10 m`, il descend au max en Intermédiaire (jamais Lourde). |

---

## 3. Lignées à garder strictement verrouillées (statu quo)

- ***Méditation de combat*** (**Intermédiaire**) : `L1` donne `+mod. CHA` non plafonné au groupe (casserait l'équilibre avec *Juggernaut* + *Grâce twi'lek*).
- ***Barrière de Force*** & ***Résistance à l'énergie*** (**Intermédiaire**) : `RD 2/4/6` dédiée à l'Intermédiaire (s'empilerait sur `RD 9/-` + `15 %` imm. en Lourde).
- ***Talent de Force*** (**Légère**) : `+2/+3/+4` aux 6 caracs groupe — niche Légère/Bure.
- ***Aura / Bouclier / Armure de Force*** (**Bure**) : défense dédiée Bure.
- ***Absorption de vie / Champ / Festin*** (**Bure**) : vol de vie + dégâts = trop fort sur la survie Lourde.
- ***Guérison / Soins / Revitalisation*** (**Intermédiaire**) : soutien/soin dédié Intermédiaire/Bure.
- ***Suppression / Destruction*** (**Légère**), ***Subterfuge / Confusion*** (**Interm.**), ***Écrasement*** (**Légère**) : déjà calés.
