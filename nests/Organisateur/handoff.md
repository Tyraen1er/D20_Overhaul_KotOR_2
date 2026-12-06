# Handoff — Session du 05-06/12/2026

## Ce qui a été fait

- Tour complet des 10 nids après `Backup-GLM`, remise à niveau des `inbox.md` manquants, clôture de `[D1]` (`BUG-004`) et `[D2]` (`BUG-005`).
- Exécution complète de toute la chaîne **v1.2** :
  - `Mod-Moteur` : Refonte Droïdes complète (`[Voir détail]`, T3-M4 sobre, B1–B7/I1/D1–D3), Capsule fumigène tactique `ov_smoke_gren` (Option B), correctifs `BUG-004`/`BUG-005` (`ligne 1 = 0`, `12/16/24` sur `2..30`, `0` niveau vide), `verify_overhaul.py` (`273 PASSED, 0 FAILED`), déploiement Steam (`1 228` fichiers).
  - `Utilitaire` : v1.0.1 (`("ov1m_", "ov_")` sur `247/247` `.uti` `ov*`, `.exe` recompilé).
  - `Rédacteur-en-chef` & `Traducteur-EN` : 5 guides FR + 5 guides EN v1.2, 90 blocs droïdes + 43 chaînes TLK EN.
  - `Distribution` : correction de la boucle infinie `md_to_html()` dans `tools/build_pdf.py` + `--user-data-dir`, 2 PDF FR/EN, installateur TSLPatcher v1.2 (`16` tables `.2da`, `344` chaînes TLK, **0 fallback FR**), `dist/KotOR2_D20_Overhaul_v1.2.zip` (`51,16 Mo`, `1 237` fichiers), `verify_coherence.py` (`48 PASSED, 0 FAILED`).
- Suppression de l'ancienne archive `dist/KotOR2_D20_Overhaul_v1.1.zip`, passage de `BUG-004`/`BUG-005` en `Déployé` (`v1.2`), `git commit` (incluant les 4 `_reference/2da/*_tslrcm.2da`), `git push origin main`, création et push du **tag `1.2`**.

## En attente

- Aucune action bloquante. *(Optionnel : rédaction du changelog v1.2 via `Retours-Utilisateurs` si souhaité par l'utilisateur.)*
