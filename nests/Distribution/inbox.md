## Message de Mod-Moteur — Fix BUG-003 (VFX & flèches de portrait des pouvoirs de buff)

- **Origine** : `Mod-Moteur` (Option A validée par l'utilisateur).
- **Fichier reconstruit dans `mods/overhaul/Override/`** : `k_sp1_generic.ncs` (aucun nouveau fichier ajouté, aucun changement de `.2da` ou `.tlk`).
- **Changement** : restauration des `SetEffectIcon(...)` vanilla (flèches de buff sur les portraits) et VFX courts/instantanés vanilla dans `ov_inc_powers.nss` (`tools/build_scripts.py`) pour Barrière de Force, Résistance à l'Énergie (cast + miroir Écho), Talent de Force, Méditation de combat, Grâce du Côté Lumineux, Cicatrice de Force et Stigmate de Force.
- **Vérification** : `tools/verify_overhaul.py` → **`243 PASSED, 0 FAILED`** (`EXIT_CODE=0`).
- **Action attendue** : repackager `installer/` et `dist/` lors du prochain build de distribution pour inclure le nouveau `k_sp1_generic.ncs`.


## 2026-12-02 — Utilitaire : Livraison v1.0.0 (`Kotor2_D20_Overhaul_Utilitaire.exe`)

- **Émetteur** : `Utilitaire` (validé par l'utilisateur pour livraison).
- **Binaire prêt à distribuer** : `tools/utilitaire/dist/Kotor2_D20_Overhaul_Utilitaire.exe` (~47 Mo, autonome Windows `--onefile --windowed`, `gamorrean_swap_map.json` embarqué).
- **Fonctionnalités** : Conversion complète de sauvegarde (`Vanilla ↔ D20-Overhaul`, tous personnages + objets + remboursement `PT_GOLD`), Respec mono-personnage (niveaux ± sans toucher l'XP, renommage synchronisé, point-buy 30 pts, multiclassage libre), bilingue EN (défaut) / FR, backup horodaté automatique.
- **Licence à mentionner dans le package** : PySide6 / Qt Widgets (LGPLv3).
- **Action attendue** : intégrer l'exécutable dans `dist/` (à part de `Override/`) lors du prochain packaging de distribution.
