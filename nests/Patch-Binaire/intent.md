# Definition

Analyser et éditer le binaire swkotor2.exe (reverse engineering, patchs ciblés d'éléments hardcodés et documentation des offsets) afin de lever les limitations moteur au service du mod D20-Overhaul.

## Lasting features

- [ ] Les patchs binaires sur `swkotor2.exe` sont reproductibles par script, réversibles (backup automatique avant écriture) et protégés par vérification de hash SHA-256 ou de signature d'octets exacte.
- [ ] Les offsets, structures et fonctions identifiés dans `swkotor2.exe` sont documentés de façon claire et vérifiable dans le nid.

## Working rules

- Ne jamais committer `swkotor2.exe` (ni aucun binaire protégé par droit d'auteur du jeu) dans le dépôt Git : ne versionner que des scripts de patch, tables d'offsets et notes d'analyse.
- Toujours vérifier la version exacte de l'exécutable cible (Steam Aspyr Remaster vs Steam Legacy vs GOG, hash SHA-256 et séquence d'octets avant patch) et créer un backup horodaté avant toute écriture sur `swkotor2.exe`.
- Frontière avec `Mod-Moteur` : `Patch-Binaire` intervient exclusivement sur le binaire `swkotor2.exe` et ses outils de patch ; `Mod-Moteur` reste seul responsable des `.2da`, `.uti`, `.utc`, `.dlg`, scripts `.nss`/`.ncs` et `verify_overhaul.py`. Notifier `Mod-Moteur` via `inbox.md` dès qu'un patch lève une limitation afin qu'il puisse simplifier ses contournements.
- Frontière avec `Distribution` : si un outil/script de patch binaire doit être inclus dans la distribution publique, le livrer à `Distribution` via `inbox.md` sans toucher directement à `installer/` ni `dist/`.
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (la coordination des commits et pushs relève d'`Organisateur`, sur demande explicite de l'utilisateur).

## One-off tasks

- Identifier avec l'utilisateur les premiers éléments hardcodés prioritaires à patcher dans `swkotor2.exe` et la ou les versions d'exécutable ciblées.
