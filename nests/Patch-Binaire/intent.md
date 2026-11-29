# Definition

Analyser et éditer le binaire swkotor2.exe (reverse engineering, patchs ciblés d'éléments hardcodés et documentation des offsets) afin de lever les limitations moteur au service du mod D20-Overhaul.

## Lasting features

- [x] Les patchs binaires sur `swkotor2.exe` sont reproductibles par script, réversibles (backup automatique avant écriture) et protégés par vérification de hash SHA-256 ou de signature d'octets exacte (`content/k2_injector.py`, vérifié par `selftest`).
- [x] Les offsets, structures et fonctions identifiés dans `swkotor2.exe` sont documentés de façon claire et vérifiable dans le nid.

## Working rules

- Ne jamais committer `swkotor2.exe` (ni aucun binaire protégé par droit d'auteur du jeu) dans le dépôt Git : ne versionner que des scripts de patch, tables d'offsets et notes d'analyse.
- Toujours vérifier la version exacte de l'exécutable cible (Steam Aspyr Remaster vs Steam Legacy vs GOG, hash SHA-256 et séquence d'octets avant patch) et créer un backup horodaté avant toute écriture sur `swkotor2.exe`.
- Frontière avec `Mod-Moteur` : `Patch-Binaire` intervient exclusivement sur le binaire `swkotor2.exe` et ses outils de patch ; `Mod-Moteur` reste seul responsable des `.2da`, `.uti`, `.utc`, `.dlg`, scripts `.nss`/`.ncs` et `verify_overhaul.py`. Notifier `Mod-Moteur` via `inbox.md` dès qu'un patch lève une limitation afin qu'il puisse simplifier ses contournements.
- Frontière avec `Distribution` : si un outil/script de patch binaire doit être inclus dans la distribution publique, le livrer à `Distribution` via `inbox.md` sans toucher directement à `installer/` ni `dist/`.
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).

## One-off tasks

- Implémenter les 5 améliorations du journal de combat (FR uniquement pour l'instant) comme modules indépendants dans `content/k2_injector.py` :
  1. Export temps réel sur disque (`combat_log.txt`) avec horodatage.
  2. Augmentation de la capacité de l'historique en jeu (`PT_COM_MSG_LIST` / `LB_COMBAT`).
  3. Coloration par type d'événement dans `LB_COMBAT`.
  4. Enrichissement FR des lignes de décomposition (`0x823000`–`0x829000`).
  5. Mini-journal « live » directement sur le HUD.
- Valider l'ensemble en jeu (après `--dry-run` et `selftest`).
- Décider avec l'utilisateur si d'autres éléments hardcodés de `swkotor2.exe` (établi, formules de combat, détection de critique) doivent suivre dans le même outil.
