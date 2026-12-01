# Handoff — Équilibrage

## Session du 2026-12-01 — Tous les projets en attente (#1, #2, #3) traités, appliqués côté `Equilibrage` et transmis à `Organisateur`

1. **Projet #1 (Variante C3 — Armures CA/DEX, dons d'armure & pouvoirs)** : validé, appliqué dans `Armures.csv`, `WIP Feats.csv`, `Spé Pouvoirs.csv`, `dpr_data.json`, `dpr_check.py` et transmis à `Organisateur` (pipeline `Rédacteur-en-chef` → `Mod-Moteur` → `Distribution` lancé).
2. **Projets #2 & #3 (Variantes d'armures 6 caracs LS/DS + Harmonisation des prix `Cost == AddCost` + Cas Péragus)** : validés par l'utilisateur et appliqués côté `Equilibrage` :
   - `csv/fr/Kotor 2 - rééquilibrage - Armures items.csv` mis à jour : **20 ajouts/ajustements de stats** sur Bures et Armures de Tiers supérieur (Paliers 9–15+, zéro ajout paliers 1–8 → parité 24/24 `4 catégories × 6 caracs` en Neutre/LS-DS, scores Late `41–46`) + **54 prix harmonisés** en courbe monotone `100–25 000` cr (`Cost == AddCost`, alignement Zeison Sha / Jal Shey, correction 4 `Cost=0` et `a_heavy_07/15`).
   - `tools/dpr_check.py --reingest-gear` (`231` objets) & `--selftest` **OK**.
   - `documentation/equipement_etabli_et_armures.md` mis à jour et `choices.md` vidé (0 projet en attente).
   - Transmis à `Organisateur` via Trieste (`send_message`) pour orchestration de `Rédacteur-en-chef`, `Mod-Moteur` et `Distribution`.
