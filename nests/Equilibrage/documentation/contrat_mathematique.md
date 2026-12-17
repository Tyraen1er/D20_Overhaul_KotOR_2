# Contrat Mathématique, Formules & Invariants de Design

> Outils associés : `tools/dpr_check.py`, `tools/dpr_data.json`, `tools/dpr_review.py` (dernier rapport : [`../content/dpr_review_2026-11-26.md`](../content/dpr_review_2026-11-26.md)).

## 1. Cibles DPR nets & durées de boss (TTK)

Le combat de boss dure **au moins 10 rounds**. L’Exilé doit tenir **au moins 5 rounds sans soin**. Une durée de 20 rounds ou plus satisfait le critère de durée. Le budget de DPR net pour une cible fixe est `PV du boss / 10` au maximum.

Le TTK estime les rounds nécessaires pour vaincre la cible. Le TTD estime l’autonomie à partir des PV de départ, des boucliers et des défenses modélisés. Les deux critères sont indépendants. Par exemple, un TTK de 20 rounds et un TTD de 5 rounds satisfont les seuils, avec des soins ou de la protection à prévoir pour soutenir le combat au-delà de cette autonomie.

### Repères historiques par posture

Ces plages servent à comparer les anciennes simulations par posture. Le verdict actuel utilise les deux minima ci-dessus.

| Phase (Boss étalon) | Duel (`1M`) | Ambidextrie (`2A`) | Arme Lourde (`2M`) | Haute Cadence (`HC`) |
| :--- | :---: | :---: | :---: | :---: |
| **EARLY** — Niv. 8 (120 PV, CA 20, **RD 2**) | 11–23 DPR (5–11 rds) | 9–18 DPR (7–14 rds) | 14–26 DPR (5–8 rds) | 17–30 DPR (4–7 rds) |
| **MID** — Niv. 16 (280 PV étalon DPR / ~380–420 PV réels, CA 29, **RD 5**) | 26–67 DPR (4–11 rds) | 23–65 DPR (4–12 rds) | 36–66 DPR (4–8 rds) | 36–81 DPR (3,5–8 rds) |
| **LATE** — Niv. 26 (650 PV, CA 44, **RD 8**) | 55–140 DPR (5–12 rds) | 49–150 DPR (4–13 rds) | 86–186 DPR (3,5–8 rds) | 61–170 DPR (4–11 rds) |

**Survie Late de référence** (`Déluge 3` + `Robustesse 3`) : Bure `TTD/TTK = 1,51×` (`8,0r / 5,3r`) · Légère + *Esquive Balistique* `1,51×` (`14,3r / 9,5r`) · Intermédiaire + *Armure Tactique* `1,17×` sur 1 bouclier `100×3` (`1,55×` sur 2) · Lourde + *Juggernaut* `1,54×` (`17,2r / 11,2r`).

## 2. Formules de DD, procs & embuscade furtive

- **Spécialisations d'arme** : `DD = 10 + Niv + Mod Carac directrice` si le proc dépend de la plage de critique (`plage/20`), **`5 + Niv + Mod Carac directrice`** s'il s'applique à chaque coup.
- **Grenades** : `DD = 10 + Niv + Mod INT` (cible ≥ `40 %` sur Vigueur élite `Set_3` à INT 14).
- **Mines posées par le groupe** (`nDemoSkill > 0` dans `k_trp_generic.nss`) : **`DD = (15 + Tier) + Niv + Mod INT`** (`16 / 17 / 18 / 19 / 20 + Niv + Mod INT` pour *Faible → Dévastatrice*, soit `+6` à `+10` vs grenades ; bug vanilla `DD 15` fixe corrigé sur *Mine aveuglante*, jet initial de Vigueur ajouté sur *Mine à gaz* ; les mines pré-placées des niveaux `nDemoSkill == 0` gardent `15 / 20 / 25 / 30 / 35`).
- **Fléchettes & Roquettes spécialisées** : `DD = 12 + Niv + Mod INT`.
- **Effets *On-Hit* d'armes** : table graduée `3 / 5 / 7 / 9 + Niv + Mod Carac directrice de l'arme` (`FOR/DEX` mêlée, `DEX/INT` distance).
- **Embuscade furtive** : la première attaque portée depuis la furtivité (fenêtre `6,0 s` après sortie) touche quasi automatiquement (`+50 Atq`) et double la totalité des dégâts (Attaque sournoise incluse) pour simuler un critique confirmé. Accessible aussi en combat via la **Capsule fumigène tactique** (`ov_smoke_gren`, Laboratoire, Démolition `8`, `300` cr, cooldown `30 s`, consommable sur soi : Invisibilité `6 s` + drop d'aggro + sournoise native pour tous ; Embuscade `6 s` réservée si générateur de furtivité équipé ou *Spectre de la Force*, exclue de *Gand III*).
- **Axe distance / mêlée** : parité de viabilité par chemins asymétriques (`DEX` à distance, `INT` via Gand II ; la mêlée paie l'approche/défense, la distance paie boucliers et déflexion).

## 3. Garde-fous de conception (décisions écartées à ne pas rouvrir sans raison forte)

- **Pas de branche Mains nues dédiée** (*Arts Martiaux* supprimé) : une seule série par caractéristique, et l'identité mains nues est déjà portée par Impact + Duel + Spécialiste mains nues R1–R3 + Sérénité Ithorienne.
- **Pas de Chambrage sur *Tir d'Assaut*** : combiné au `+1 atq/rd` de Spé III, le Chambrage écraserait *Tir Pénétrant*.
- **Pas de cumul de deux postures via *Gamorréen II*** (*Amb + HC* ou *Amb + Arme Lourde* fait chuter le TTK sous 4 rounds) ; l'arme `HC 1M` en main droite garde `+1 atq/rd` (`0` CA) mais rien en main gauche.
- **Pas d'exception d'armures « Force-friendly »** : *Ubese* et *Zeison Sha / Jal Shey* suivent les restrictions des armures légères standard ; seules les bures autorisent tous les pouvoirs.
- **Pas de cap global d'immunité aux dégâts** à ce stade (révisable uniquement sur retours joueurs concrets).
- **Stims & bug XP de récupération de mines conservés vanilla** : les stims gardent leurs gros bonus vanilla pour justifier leur usage ; ne jamais corriger le comportement vanilla « poser une mine + changer de zone + revenir + récupérer sa mine = gain d'XP ».
- **Principes transverses** : ordre canonique `FOR, DEX, CON, INT, SAG, CHA` ; notation en dés d20 (`1d6`, `2d8`) ; *« les synergies doivent être trouvées, pas décrites »*.
