# Critiques portables

Le prototype est compilé dans `mods/overhaul` à partir de `main`. Les binaires d’origine des plateformes et éditions prises en charge servent de référence. [Fonctionnement du prototype](documentation.md#prototype-des-critiques-portables)

1. Valider le rapprochement des notifications et les deux verdicts en jeu. Comparer un blaster, le sabre, l’ambidextrie et les dégâts scriptés secondaires. Vérifier l’exception sans arme ni gants et les variantes avec gants, Coup critique ou Attaque en puissance, ainsi que l’absence de nouveau critique dans la vague Unstoppable. [Menace native et gants](../Patch-Binaire/content/critique_natif_aspyr_2026-12-14.md#seuil-de-menace)
2. Finaliser **Ataru C** (ligne `300` `OV_FORM_SABER_IV_ATARU`, marque unique −5 Attaque 60 s tous porteurs confondus, −2 CA, −4 parade de tirs, +1 menace scriptée) : traces `[D20-Ataru]` retirées et spécification TSLPatcher transmise à `Distribution` ; en attente de la mise à jour CSV FR/EN par `Equilibrage` → `Rédacteur-en-chef` → `Traducteur-EN` pour éventuelle passe finale `build_overhaul.py` / TLK avant assemblage release et contrôle HUD niv. 11+.
3. Comparer le prototype D2 au journal sur attaque ordinaire avec arme nue puis améliorée, Juyo et manœuvre à deux armes. Chiffrer individuellement les écarts d’Attaque et de CA et signaler ceux qui changent la marge de plus d’un point. [Implémentation et cas résiduels](content/implementation_d2_2026-12-26.md)
4. Vérifier le résultat de la migration de sauvegarde avec Utilitaire et contrôler Critiques massifs après montage et retrait, en y incluant les variantes 1M et les effets avec le même coût dans deux emplacements. [Règles d’affichage des Critiques massifs](content/affichage_critiques_massifs_2026-12-26.md)
5. Valider les messages côté installation EN et FR. Déclencher une menace confirmée puis une menace échouée et vérifier la concordance entre Feedback, les dégâts et l’onglet Combat. Le TLK local contient le libellé FR validé et les gabarits de compilation prévoient le texte anglais par défaut.

## D3 — Défense

Contrôler le cycle à l’établi sur une sauvegarde antérieure et sa persistance au rechargement. Le montage et le retrait des marqueurs sont validés en émulation. [Contrôles D3](content/correctif_d3_2026-12-26.md)
