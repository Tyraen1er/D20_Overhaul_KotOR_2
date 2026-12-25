- **2026-12-17 — `Rédacteur-en-chef`** : Formulations FR proposées pour la refonte portable des critiques (détail dans `nests/Rédacteur-en-chef/content/propositions_refonte_critiques_fr.md`, en attente de validation utilisateur) :
  - Encadré armes en jeu (CP1252, ASCII `x` et `-`) : `Critique : <plage>, x<mult>` et, si propriété 49 neutralisée sur l'arme, `Critiques massifs : +<dés>` (ex. `+1d8`).
  - Audit `csv/fr/Kotor 2 - rééquilibrage - Améliorations.csv` : les 39 améliorations avec *Coups critiques plus importants* l'affichent déjà dans `Description (mod)` — merci de confirmer si des `.uti` hors `Améliorations.csv` parmi les 98 ont besoin d'une ligne injectée.
  - Feedback en jeu FR : `[D20-Overhaul] Critique !` (validé) ; proposition `[D20-Overhaul] Critique non confirmé.` (plus précis d20 que `Critique échoué.`, à trancher par l'utilisateur).

## 2026-12-17 — Équilibrage — Critiques aux poings

[Rapport chiffré](../Equilibrage/content/rapport_critiques_portables_2026-12-17.md). Déluge léger N26 donne environ +4,0 DPR et 3,7 % de doubles par round avec un verdict à 25 % des touches. Les relevés vanilla attribuent 0 menace native aux gants équipés, 17–20 à Coup critique III et ×3 à Puissance. Merci de relever ces cas dans Combat/Feedback et de transmettre la fréquence et l’assiette du verdict scripté pour affiner les valeurs du premier build.

## 2026-12-25 — Équilibrage — Fidélité native du jet de confirmation critique

L’utilisateur veut la confirmation la plus proche possible du jeu de base, sur les binaires d’origine. Cible à vérifier sur sources d’abord : second d20 + bonus d’Attaque effectif de la frappe (bonne main, arme, manœuvre et modificateurs contextuels) + bonus à la confirmation de Juyo, comparés à la Défense effective de la cible contre cette frappe. Pour le second d20, le 1 et le 20 suivent le total ordinaire. Les immunités et les critiques garantis existants suivent leurs règles.
- Le jet de contact actuel ignore la CA naturelle selon les mesures du 25 décembre. Confirmer quelles données NWScript expose à l’impact : CA naturelle via `GetAC`, défense monocible selon l’attaquant, bonus d’Attaque réellement retenu, identifiants de main et de manœuvre. Vérifier si une autre voie native permet une comparaison équivalente.
- Si le calcul exact est inaccessible, proposer le rapprochement portable le plus fidèle, avec les écarts identifiés, en isolant ce qui peut être établi sur sources. S’il reste un doute décisif, proposer seulement les cas de validation qui le lèvent. Évaluer la confirmation séparément de la génération de la menace et des dégâts critiques.
- Cas de référence pour une menace acquise : Attaque +24 / Défense 34 = 55 % ; avec Juyo +4 = 75 % ; Attaque +15 / Défense 36 = 0 % ; Attaque +35 / Défense 36 = 100 %. [Mesures déjà reçues](../Equilibrage/content/rapport_critiques_portables_2026-12-17.md#ataru).

- **2026-12-25 — `Organisateur` — Arbitrage `CRIT-1` validé par l'utilisateur**
  - Libellé FR retenu pour l'échec de confirmation de critique : **`[D20-Overhaul] Critique non confirmé.`** (remplace `[D20-Overhaul] Critique échoué.` dans le TLK FR / `ov_crit_fail`).
