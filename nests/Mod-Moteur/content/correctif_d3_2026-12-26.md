# D3 — Plafond effectif de DEX pour Échanis III

L’arbitrage conserve le +2/+4/+6 d’Ambidextrie et la compensation d’Échanis III dans le bonus d’esquive partagé, plafonné à +10 par Odyssey. Échanis compense désormais la différence entre le modificateur de DEX et la limite effective. La limite est la valeur de `baseitems.2da` augmentée des propriétés natives 68 de l’armure et de sa sous-couche.

## Données de build

- Le générateur relève les montants intrinsèques des cinq armures connues grâce à leur couple `BaseItem` et `Tag`. La propriété 68 doit être présente au moment de la lecture. Cela couvre les exemplaires des armures D20 déjà en sauvegarde.
- Les cinq sous-couches `u_a_unde_05/11/17/23/29.uti` conservent leur propriété 68. Elles reçoivent un marqueur sans effet natif. Les lignes `OV_ArmorDexUnderlay_1` et `OV_ArmorDexUnderlay_2` valent respectivement **355 et 356** dans l’`itempropdef.2da` généré. L’établi copie le marqueur avec le composant et retire les deux propriétés ensemble. Si la table est fusionnée à la pose, les numéros employés par les UTI et les scripts doivent rester cohérents.
- `armor_dex_caps.json` est une entrée du compilateur. Les dix NCS qui lisent les marqueurs sont `a_addcombatpre`, `k_def_attacked01`, `k_def_damage01`, `k_def_death01`, `k_def_heartbt01`, `k_hen_attacked01`, `k_hen_damage01`, `k_hen_heartbt01`, `ov_ataru_use` et `ov_gam_a_ref`.

## Contrôles

Le [banc D3](verifier_d3.py) exécute le NWScript compilé. Pour le montage et le retrait, il appelle les routines Steam/Aspyr `0x615D60` et `0x615E90` avec les propriétés des UTI générées. La lecture passe par l’action 398 (`0x6806A0`). Le répartiteur natif `0x5AAA10` applique la propriété 68 (`0x5B2B70`) et saute les marqueurs au-delà de 69. Le banc vérifie aussi la DEX admise par Odyssey (`0x6B5DB0`). Les services de la VM, l’allocation et les entrées de création des objets sont simulés. Le cap d’esquive est conservé par le bundle de passifs.

| État | Mod. DEX en entrée | Plafond effectif | Compensation |
|---|---:|---:|---:|
| `a_medium_07` sans sous-couche | +10 | +5 | +5 |
| Sous-couche +1 montée | +10 | +6 | +4 |
| Sous-couche +1 retirée | +10 | +5 | +5 |
| Sous-couche +2 montée | +10 | +7 | +3 |
| Sous-couche +2 retirée | +10 | +5 | +5 |
| `a_medium_05` avec +4 intrinsèque | +13 | +9 | +4 |
| Même armure et sous-couche +2 | +13 | +11 | +2 |
| Même configuration sous le plafond | +10 | +11 | 0 |

Une sous-couche déjà présente dans une sauvegarde antérieure à D3 peut avoir la propriété 68 sans marqueur. L’action 398 renvoie le même résultat pour +1 et +2 sur deux listes qui ont les mêmes identifiants. Le script ne devine donc pas le montant restant. Retirer cette ancienne pièce et monter un exemplaire issu du build D3 permet de récupérer le marqueur. L’essai en jeu doit vérifier le cycle complet à l’établi et la persistance au chargement, et établir si le retrait puis remontage de l’ancien exemplaire suffit à lui seul.
