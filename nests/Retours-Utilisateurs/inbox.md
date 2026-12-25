
- **2026-12-25 — `Organisateur` — BUG-011a implémenté et validé sur `main` (prêt pour la prochaine release)**
  - `Mod-Moteur` a corrigé BUG-011a (*Ambidextrie I–III* : bonus droite/gauche `+0/+4`, `+2/+6`, `+4/+8`, cumul validé en émulation Odyssey avec *Techniques Echanis* et FOR négative) et reporté `1.3.2` (Visas `003EBO`) + `1.3.6` (`ov_scan_use_en.ncs`) sur `main`.
  - `Distribution` a raccordé `ov_scan_use_en.ncs` dans `tools/build_installer.py` et régénéré les 4 PDF + `dist/` (`verify_overhaul.py` `336/336`, `verify_coherence.py` `53/53`). Tu peux passer BUG-011 en `Corrigé (non déployé)` dans `content/bugs.md`.
