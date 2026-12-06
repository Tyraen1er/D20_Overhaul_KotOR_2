# Handoff — Session du 05-06/12/2026

## Ce qui a été fait

- Release **v1.2** (`79e69c9`, tag `1.2`) et release **v1.3** (`19acba3`, tag `1.3`) committées, taguées et poussées sur `origin/main`.
- Orchestration complète et push du correctif de `Rédacteur-en-chef` sur les descriptions en jeu :
  - Restauration des sauts de ligne internes (`\n`) sur les 9 `csv/fr/*.csv`.
  - Passage des descriptions de pouvoirs à **1 fiche individuelle par rang** (`95` fiches séparées par `\n---\n` en FR & EN, `100 %` CP1252).
  - `Mod-Moteur` : split `\n---\n` par rang dans `tools/build_overhaul.py` (`92` StrRefs individuels), rebuild `build_overhaul.py` + `build_items.py` + Steam (`1 220` fichiers), `verify_overhaul.py` (**`281 PASSED, 0 FAILED`**).
  - `Traducteur-EN` : `csv/en/Kotor 2 - Rebalancing - Force Powers.csv` aligné en parité 1:1 (`95/95` fiches, `16/16` `Armor fallback:`).
  - `Distribution` : split `\n---\n` ajouté dans `tools/build_installer.py` (`402` chaînes TLK, **0 fallback FR**), `installer/` et `dist/KotOR2_D20_Overhaul_v1.3.zip` (`52,33 Mo`, `1 240` fichiers) resynchronisés, `verify_coherence.py` (**`54 PASSED, 0 FAILED`**).
  - `git commit` & `git push origin main`.

## En attente

- Aucune action en attente *(note : le tag `1.3` pointe toujours sur `19acba3` ; à déplacer ou créer `1.3.1` uniquement si demandé par l'utilisateur)*.
