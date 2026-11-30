# Handoff — Patch-Binaire

## Session courante
- Reprise de la conversation `tri-cg6rm6rk` (tour 32 sans réponse) : deux tons dans le mini-journal (cyan KotOR + blanc assombli par le fond) et vérification du décalage sur la capture `20261129191116_1.jpg`.
- Cause réelle du décalage trouvée par désassemblage + mesures : le cadre visible est `+0x71e4` (pas `+0x709c`), le moteur ancre le texte sur `N × fontheight` mais dessine avec un pas de 24 px et un décalage de glyphe → dernière ligne toujours sous le cadre ; le « décalage interne de 57 px » du handoff précédent était faux (voir `documentation/odyssey_text_layout.md`).
- Module `combat_log_hud` réécrit : deux couches (`+0x71e4` cadre+cyan, `+0x709c` blanc sous le fond), alignement haut-gauche, une mise en page moteur redistribuée ligne à ligne, hauteur du cadre ajustée, garde-fou par frame. `+0x6f54` (bandeau vanilla) n'est plus touché.
- Premier build (`4F674600…`) **faisait planter le jeu au premier message** : sprite lu via `[[label+0xD8]+0x14]` alors que l'objet de rendu est embarqué (champ direct `[label+0xEC]`), et une locale non initialisée dans le chemin de repli. Corrigé dans le build `37F02D12…` ; l'émulateur reproduit désormais les vraies structures (vtable non mappable en `+0xD8`, pile empoisonnée sous `esp`) et attrape ces deux défauts.
- **Validé en jeu par l'utilisateur le 30/11 (« fonctionne très bien »)** : les 5 modules sont des fonctionnalités durables (`intent.md`), la hauteur du cadre qui épouse le texte est entérinée.
- Outils ajoutés : `content/emu_hud_test.py` (Unicorn), `content/measure_hud.py` (Pillow). Dépendances hors `.venv`, dans `%TEMP%\opencode\pylibs` (variable `K2_PYLIBS`), voir décision [D2].
- L'utilisateur a demandé à cette conversation de remplacer temporairement `Organisateur` (indisponible) pour : catégories d'armes affichées partout, scan sans PF (Mod-Moteur), puis une distribution ; suivi dans le fichier temporaire `SUIVI-TEMP-organisateur.md` à la racine du dépôt.

## En attente
- Décision [D2] (dépendances de test dans le `.venv`).
- Retour d'`Equilibrage` sur l'exploitation de `combat_log.txt`.
