# Handoff — Patch-Binaire

## Session courante
- Relecture et vérification complète de l'état réel du nid suite à la reprise effectuée dans l'autre conversation :
  - `swkotor2.exe` local est bien sur le build validé en jeu (`SHA-256 37F02D12…`, section `.ovpatch @ 0x00ab9000`, backup `.orig` intact `7751F7D8B06C…`).
  - `k2_injector.py --exe swkotor2.exe.orig selftest` re-vérifié : **OK** (12/12 stubs x86 validés à 100 % par Capstone, backup/restore OK).
  - Fichiers canoniques (`intent.md`, `choices.md`, `plan.md`, `documentation.md`, `documentation/odyssey_text_layout.md`) et outils (`k2_injector.py`, `combat_log_patches.py`, `emu_hud_test.py`, `measure_hud.py`) tous cohérents et à jour ; `nests/Patch-Binaire/` propre dans `git status`.
  - Aucune limitation moteur contournée par `Mod-Moteur` (établi, dons passifs, détection critique…) n'étant encore levée par les 5 modules journal de combat, pas de notification nécessaire dans `nests/Mod-Moteur/inbox.md` ; `nests/Equilibrage/inbox.md` est déjà vidé (message du 30/11 traité).

- Décision **[D2]** tranchée (approche portable multi-postes / multi-utilisateurs) :
  - `content/requirements-dev.txt` créé (`capstone>=5.0`, `unicorn>=2.0`, `pillow>=10.0`) ; `k2_injector.py` / `combat_log_patches.py` restent 100 % stdlib.
  - Installé dans `.venv` (`capstone 5.0.7`, `unicorn 2.1.4`, `pillow 13.0.0`) ; `emu_hud_test.py` et `measure_hud.py` vérifiés directement sans `K2_PYLIBS`.
  - `choices.md`, `documentation.md` mis à jour et `Organisateur` prévenu via `nests/Organisateur/inbox.md`.

## En attente
- Choix utilisateur sur les prochaines cibles hardcodées éventuelles dans `swkotor2.exe` (établi, formules de combat, détection de critique) et promotion éventuelle de `k2_injector.py` vers `tools/` / `Distribution`.
