# Documentation — Backup-GLM

## Rôle

Nid de secours transverse, activé quand le forfait de l'IA principal est épuisé : les autres nids sont alors désactivés et `Backup-GLM` achève leur travail manquant en intervenant directement chez eux. Volontés et règles de travail : `intent.md`.

## Reprendre un nid

1. Lire l'`intent.md` du nid : il porte le périmètre technique, les frontières et les règles de travail à appliquer (CSV couche utilisateur, CP1252, interdiction de recompiler `k_ai_master.ncs`, etc.). La règle propre d'un nid prime sur toute habitude venue d'un autre.
2. Lire `nests/Organisateur/plan.md` : source de vérité de l'orchestration multi-nids en cours (phases, étapes restantes, qui attend quoi).
3. Lire dans l'ordre `plan.md`, `inbox.md` puis `handoff.md` du nid : le plan donne les étapes ouvertes, l'inbox les demandes non traitées, le handoff l'état de fin de session. Sa `documentation.md` (et son dossier) donne le détail technique.
4. Recouper avec la réalité avant d'agir : `git status`, `git log`, fichiers cités, `tools/verify_overhaul.py`. Les inbox et handoffs peuvent être périmés (voir Pièges).
5. Après intervention, tenir le nid traité comme le sien : retirer l'étape faite de son `plan.md`, supprimer les messages traités de son `inbox.md`, corriger sa `documentation.md`, réécrire son `handoff.md` en y signalant que la session a été menée par `Backup-GLM`.
6. Ce qui doit parvenir à un autre nid va dans son `inbox.md` ; jamais de `send_message` ni de `read_conversation`.
7. Résumer la session dans `nests/Backup-GLM/handoff.md` (nids touchés, décisions prises, ce qui reste), sans recopier le détail.

## Pièges

- Un message d'`inbox.md` peut avoir été traité sans être supprimé, et l'être seulement en partie : vérifier chaque point dans le code, le `dialog.tlk` construit et le déploiement Steam, jamais la demande globalement.
- Un `handoff.md` peut décrire un état antérieur à un chantier déjà livré par un autre nid, ou une attente déjà satisfaite.
- Une tâche peut être attribuée à un nid dans le plan d'un autre sans jamais lui avoir été transmise : l'inbox vide ne prouve pas qu'il est au courant.
- Un livrable traduit peut totaliser le même nombre de blocs que sa source tout en différer par sous-section : comparer les titres `###` et leur contenu, pas les comptages.
- Ce qui fonctionne en jeu n'est pas forcément livré : `tools/install_to_game.py` copie tout `mods/overhaul/Override/`, alors que `tools/build_installer.py` n'embarque une `.2da` que si elle figure dans `TABLE_NAMES` et ne traduit un `.dlg` ou `.uti` que si les textes anglais existent.
- Les chiffres de tests cités dans les nids (`N PASSED`) datent de leur session : relancer `tools/verify_overhaul.py` pour l'état réel.
- Une décision ouverte dans le `choices.md` d'un nid, une étape « en attente du feu vert de l'utilisateur » ou un test en jeu ne sont pas du travail autorisé : les présenter à l'utilisateur.
- Tout le chantier en cours peut être non commité : ne rien faire disparaître (`git stash`, `checkout`, nettoyage) et ne jamais committer sans demande explicite.

## Qui possède quoi

Périmètres résumés ; la référence reste l'`intent.md` de chaque nid.

| Nid | Périmètre |
| --- | --- |
| `Organisateur` | structure du dépôt, nids, coordination Git |
| `Mod-Moteur` | générateurs, scripts NWScript, `verify_overhaul.py` |
| `Patch-Binaire` | `swkotor2.exe`, outils de patch dans `content/` |
| `Utilitaire` | outils hors-jeu (conversion de sauvegarde, respec) |
| `Equilibrage` | outils de simulation, valeurs mécaniques des CSV |
| `Rédacteur-en-chef` | textes FR en jeu, guides `docs/*.md` |
| `Traducteur-EN` | localisation EN |
| `Distribution` | PDF, installateur, `dist/` |
| `Retours-Utilisateurs` | tri des retours joueurs, textes de vitrine |

## Content

- [`content/audit_inbox_2026-12-04.md`](content/audit_inbox_2026-12-04.md) : à lire avant de reprendre une demande issue d'un `inbox.md` de la Refonte Droïdes ; constats et preuves de l'audit des inbox du 04/12/2026.
