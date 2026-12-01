# Handoff — Équilibrage

## Session du 2026-12-01 — Variante C3 (Armures CA/DEX, dons d'armure & pouvoirs) validée, appliquée côté `Equilibrage` et transmise à `Organisateur`

- **Fait (validé par l'utilisateur)** :
  1. Projet en attente #1 (Armures CA + DEX, cas Jal Shey `4/+16`) traité, simulé ([`content/audit_armures_ca_dex_2026-12-01.md`](content/audit_armures_ca_dex_2026-12-01.md), [`content/proposition_option_c_armures_2026-12-01.md`](content/proposition_option_c_armures_2026-12-01.md)) et retiré de `choices.md`.
  2. **Variante C3 appliquée dans le périmètre `Equilibrage`** :
     - `csv/fr/Kotor 2 - rééquilibrage - Armures.csv` : Légère `5/+10` & `6/+8`, Intermédiaire `7/+5` & `8/+4`, Lourde `10/+1` & `11/+0`.
     - `csv/fr/Kotor 2 - rééquilibrage - WIP Feats.csv` : *Esquive Balistique* `+2/+3/+4 CA` & `10/20/25 %`, *Armure Tactique* `RD 1/2/3` & boucliers `×1/×1,5/×2`, *Juggernaut* `RD 1/2/3` & `5/10/15 %` immunité.
     - `csv/fr/Kotor 2 - rééquilibrage - Spé Pouvoirs.csv` : *Vitesse* L1–L2 autorisée en Armure légère (`+1 atq/rd`) et L3 Bure uniquement (`+2 atq/rd`) ; *Barrière* & *Résist. Énergie* `RD 2/4/6`.
     - `tools/dpr_data.json` & `tools/dpr_check.py` mis à jour (`--selftest` **OK**).
     - `documentation/equipement_etabli_et_armures.md` & `classes_dons_et_pouvoirs.md` mis à jour.
  3. **Transmis à `Organisateur`** via Trieste (`send_message`) pour coordination de `Rédacteur-en-chef`, `Mod-Moteur` et `Distribution`.
- **Reste dans `choices.md` (`Projects on hold`)** :
  - Projet #2 : créer plus de variantes d'armures pour tous les builds (LS/DS, 6 caracs) en respectant le lore.
  - Projet #3 : vérifier l'équilibrage loot/achat (cas *Armure de conseiller Jal Shey* trouvée sur Péragus).
