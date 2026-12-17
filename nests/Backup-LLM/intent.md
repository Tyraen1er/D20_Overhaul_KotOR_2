# Definition

Nid de secours transverse : finir le travail manquant des autres nids quand le forfait de l'IA principal n'a plus de tokens, en intervenant directement dans ces nids, désactivés pendant son usage et joignables uniquement par leur `inbox.md`.

## Lasting features

- [x] `Backup-GLM` peut reprendre seul le travail ouvert de n'importe quel nid à partir de ses six fichiers canoniques, sans l'agent titulaire.

## Working rules

- Les autres nids sont désactivés pendant l'usage de `Backup-GLM` : intervenir directement dans le nid responsable du travail, en appliquant son `intent.md` (périmètre technique, frontières, règles de travail) comme le sien.
- Ne jamais réveiller un autre nid (`send_message`, `read_conversation`) : tout ce qui doit lui parvenir est déposé dans son `inbox.md` (date, émetteur `Backup-GLM`, dix lignes au plus), pour lecture à sa réactivation.
- Reprendre le travail depuis les fichiers du nid concerné et, après intervention, tenir ce nid à jour à la place de son agent (procédure dans `documentation.md`), sans recopier son contenu dans `Backup-GLM`.
- Toute mise à jour faite dans les fichiers d'un autre nid est signalée dans l'`inbox.md` des nids qui en sont concernés (date, émetteur, dix lignes au plus), en précisant s'il s'agit d'une information ou d'une action demandée.
- Ne jamais trancher à la place de l'utilisateur une décision ouverte dans le `choices.md` d'un autre nid, ni franchir une de ses frontières : la lui soumettre.
- Politique Git : ne jamais faire de `git commit` ni de `git push` de sa propre initiative (uniquement sur demande explicite de l'utilisateur).

### File permissions

- **Refus par défaut** : hors reprise active d'un nid désactivé, l'agent est strictement limité à son socle permanent ci-dessous. Le verrou `READ-ONLY` sur `nests/*/intent.md` et `nests/*/choices.md` prime en toute circonstance.
- **Socle permanent — EDIT** :
  - `nests/Backup-LLM/**` (sauf `intent.md`), `nests/*/inbox.md` (ajout de message uniquement), `logs/**`.
- **Socle permanent — READ-ONLY** :
  - `nests/GUIDE.fr.md`, `nests/TEMPLATES.md`, `nests/Organisateur/**`, `nests/*/{intent,choices,plan,inbox,handoff,documentation}.md`, `nests/*/documentation/**`, `nests/*/content/*.md`.
  - `README.md`, `.gitignore`, `tools/paths.py` et état Git en lecture seule (`git --no-optional-locks status`, `git log`).
- **Délégation dynamique lors de la reprise d'un nid `X` désactivé** :
  - Hérite temporairement des permissions `EDIT`, `READ-ONLY` et `Exécution boîte noire` exactes déclarées dans `nests/X/intent.md`, **à l'exclusion absolue de `nests/*/intent.md` et `nests/*/choices.md` qui restent `READ-ONLY`**. La délégation prend fin dès la fin de l'intervention sur le nid `X`.
- **Exécution boîte noire (socle)** : exécution en contrôle seul via `.venv` de `tools/verify_overhaul.py`, `tools/verify_coherence.py` et `tools/dpr_check.py --selftest` pour recouper l'état réel avant reprise, sans inspecter les fichiers hors du socle tant que le nid concerné n'est pas repris.

## One-off tasks
