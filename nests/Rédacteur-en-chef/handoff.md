# Handoff — Session du 03–06/12/2026

## Ce qui a été fait

- **Refonte Droïdes — Phase 1 (`csv/fr/textes_refonte_droides.md`)** : `90` blocs `text` CP1252 strict (`0` erreur) — 3 dons uniques × 3 paliers, 9 capacités × 3 Tiers (valeurs finales D1/D2/D3), 3 Consoles Tactiques, 3 Dialogues de Mise à jour (2 étapes sans report, `[Voir détail]`, T3-M4 technique sobre sans onomatopées).
- **Capsule fumigène tactique (`ov_smoke_gren`)** : description en jeu FR CP1252 livrée + guides FR mis à jour (`docs/06_armes_ameliorations_et_cristal.md`, `docs/07_combat_et_ennemis.md`, `docs/README.md`).
- **06/12 — Passe guides joueur FR v1.2 (Refonte Droïdes + BUG-004)** :
  - `docs/01_classes_et_progression.md` : retrait de `(+2 au Niv. 1)` sur le Gardien Jedi + précision de répartition des pouvoirs sur les niveaux `2..30` sans niveau vide (`12 / 16 / 24` inchangés).
  - `docs/02_dons_postures_et_specialisations.md` : précision que les 6 Spécialisations de Caractéristique sont réservées aux classes organiques (hors droïdes).
  - `docs/03_armures_et_defenses.md` : blindages droïdes C3 documentés (`CA 5 / DEX +10`, `CA 7 / DEX +5 / RD 2/-`, `CA 10 / DEX +1 / RD 4/-`).
  - `docs/05_acces_dons_et_compagnons.md` : ajout de la section complète **Refonte complète des Droïdes (T3-M4, G0-T0, HK-47)** (socle `ExpertDroid` `5/5` partagé & `CombatDroid` `3/5`, nettoyage dons, 3 dons uniques, Console Tactique via l'objet dédié **`Interface Tactique Droïde`** ×3 fournis dans l'inventaire + boucliers déflecteurs classiques rétablis, dialogue automatique 2 étapes `[Voir détail]` sans report, économie d'énergie, tableau complet des 9 capacités × 3 Tiers avec valeurs finales).
  - `docs/README.md` : ajout de la Refonte Droïdes dans le résumé express et les règles de base modifiées, puis ajout de la section dédiée **`Utilitaire compagnon (Kotor2_D20_Overhaul_Utilitaire.exe) & Mises à jour du mod`** (incluse dans le PDF FR) avec la recommandation explicite de Respec après mise à jour dès qu'une classe a été modifiée.
  - `README.md` (racine) : ajout de l'utilitaire compagnon et de la recommandation de Respec après mise à jour.
  - Note courte FR pour `generate_usage_readme_txt()` (`README.txt` installateur) et encadré FR pour changelogs v1.2 transmis à `Distribution`.
  - **06/12 (simplification ports d'armure & 3 arbres d'armures)** : `docs/README.md`, `docs/01_classes_et_progression.md`, `docs/03_armures_et_defenses.md` et `docs/05_acces_dons_et_compagnons.md` mis à jour (suppression cascade, nouveaux ports gratuits Niv. 1, ouverture des 3 arbres d'armures à toutes les classes organiques) ; `csv/fr/Kotor 2 - rééquilibrage - WIP Feats.csv` vérifié sans retouche nécessaire.
  - **06/12 (pouvoirs à restriction d'armure graduelle — 9 lignées / 27 pouvoirs)** : `csv/fr/Kotor 2 - rééquilibrage - Spé Pouvoirs.csv` (format **Option A** validé par l'utilisateur, CP1252 strict, 0 erreur) + guides FR (`docs/03_armures_et_defenses.md`, `docs/04_pouvoirs_de_la_force.md`, `docs/README.md`) mis à jour.
  - **06/12 (suppression `[Mod D20-Overhaul]`)** : `473` occurrences retirées proprement de tous les `csv/fr/` (9 CSV + `textes_refonte_droides.md`) et mentions retirées de `docs/03_*` et `docs/06_*`. `Mod-Moteur` a retiré les `36` occurrences moteur (`279 PASSED, 0 FAILED`) et l'utilisateur a repris directement la discussion écran d'accueil avec lui.
  - **06/12 (Mémento Builds FR & EN — 6 pages A4)** : créé `docs/MEMENTO_BUILDS.md` (6 pages : Socle/Classes avec distinction explicite `Accès` vs `Auto`, Postures/Armes/Caracs, Armures/Éveil/Accès, Pouvoirs/Prestige/Cristal, Droïdes, Établi & 6 Familles d'ennemis), traduit en `docs/en/BUILD_CHEATSHEET.md` par `Traducteur-EN`, intégré à `tools/build_pdf.py` (`--memento-fr`, `--memento-en`, `--mementos` + build complet) et généré les 2 PDF (**6 pages exactes chacun**, `762 Ko` FR / `755 Ko` EN). `README.md` racine mis à jour et `Distribution` notifié pour embarquer les 2 PDF dans la v1.2.
- `inbox.md` vidé ; `Traducteur-EN`, `Distribution` et `Mod-Moteur` notifiés via leurs `inbox.md`.

## État pour la suite

- En attente du retour de `Mod-Moteur` sur le nom exact des 3 objets dédiés d'activation de modules droïdes pour une retouche mineure dans `docs/05_acces_dons_et_compagnons.md`. Relais prêt pour `Traducteur-EN` puis `Distribution`.
