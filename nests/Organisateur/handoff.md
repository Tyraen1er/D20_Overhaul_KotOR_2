# Handoff — Session du 05-06/12/2026

## Ce qui a été fait

- Release **v1.2** committée (`79e69c9`), taguée **`1.2`** et poussée sur `origin/main`.
- Orchestration complète, packaging, commit, push et tag **`1.3`** de la **release v1.3** :
  - Simplification des ports d'armure (fin de cascade, 1 port gratuit Niv. 1 par classe, Soldat = 3) et ouverture des 3 arbres d'armures à toutes les classes organiques.
  - 9 lignées de pouvoirs de Force à restriction d'armure graduelle (`L1/L2/L3`) avec fallback scripté et remboursement instantané des PF (format Option A FR & EN).
  - Suppression complète de la balise `[Mod D20-Overhaul]` (`473/473` occurrences FR/EN).
  - 2 nouveaux PDF Mémento Builds 6 pages A4 FR & EN + logo menu principal `kotor2logo.tga` (`D20 OVERHAUL  V. 1.3`, piloté par `MOD_VERSION = "1.3"` dans `tools/paths.py`).
  - Mention **Trieste** (`https://trieste.app/`, logiciel gratuit) ajoutée dans `README.md`.
  - Nettoyage de `Retours-Utilisateurs` et remise en réserve de `Backup-GLM`.
  - Archive `dist/KotOR2_D20_Overhaul_v1.3.zip` (`52,33 Mo`, `1 240` fichiers ; `v1.2.zip` supprimée), `CHANGELOG_v1.3.md`, `verify_overhaul.py` (**`280 PASSED, 0 FAILED`**), `verify_coherence.py` (**`54 PASSED, 0 FAILED`**), `git commit` + `git push origin main` + tag **`1.3`**.

## En attente

- Aucune action en attente.
