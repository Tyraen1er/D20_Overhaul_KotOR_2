# Équilibrage Ennemis & Boss

> Inventaire brut complet des 367 templates ennemis : [`_reference/analyses_kotor/tableau_ennemis.md`](../../../_reference/analyses_kotor/tableau_ennemis.md) (généré par `tools/extract_enemies.py --phase 3`).
> Constats d'extraction : `_reference/analyses_kotor/ennemis_defenses_etat_des_lieux.md` et `ennemis_reference_kotor2.md`.
> Pour les profils effectifs par module, les scènes, les contrôles et les compositions de groupe, lire l’[audit des rencontres](../content/audit_rencontres_2026-12-13.md).

## 1. Principes directeurs (P1–P5)

- **P1 — Une famille = une réponse forcée** : chaque grande famille dispose d'une résistance signature et d'une faiblesse assumée (évite la monotonie de Péragus à Malachor sans rendre tout le monde résistant à tout).
- **P2 — Résistances partielles par défaut** : pénalise sans verrouiller un build ; immunités 100 % réservées aux droïdes et cas raciaux.
- **P3 — Variété qualitative dans les combats de boss.** Les PV, la CA et l’attaque suivent `autobalance.2da`. Le Set 5 utilise `vpmult = 0,95` et `damagemult = 0,155`. [Contrat de durée et de survie](contrat_mathematique.md#1-cibles-dpr-nets--durées-de-boss-ttk).
- **P4 — Zéro phase de boss scriptée supplémentaire & soins statu quo** : compatibilité totale TSLRCM ; les Maîtres Jedi/Sith conservent leurs sorts vanilla (*Guérison*, *Drain de vie*).
- **P5 — Lisibilité immédiate** : équipement visible (armures, bures, boucliers lootables), VFX et mentions « Résisté » du journal de combat.

## 2. Matrice des profils défensifs par famille (scaling continu sur `Niv. PJ`)

Formules continues alignées sur `autobalance.2da` (sans cassure de paliers Early/Mid/Late) :

| Famille | Profil défensif (scaling continu sur `Niv. PJ`) | Faiblesse assumée | Réponse joueur |
| :--- | :--- | :--- | :--- |
| **Sith / Jedi obscurs** | **Bures réelles** + Résist. Force **`10 + 1,40 × Niv`** + Volonté **`1 + 0,20 × Niv`** *(max `+6`)* + ***Esquive Totale*** *(Niv. ≥ 20)* + **Absorption de Force** si `PF < 30 %` | RD nulle, Vigueur moyenne | Dégâts bruts / sabre, *Peste* (Vig), *Destruction de Force* / *Pouvoir Pénétrant* |
| **Soldats / Mercenaires** | **Armures légères/interm.** portées (`RD 2/-` Interm.) + **résist. Énergie & Feu `5 % + 1,0 % × Niv`** *(max **`35 %`**)* + **boucliers d'énergie** (`50/100 PV`) sur ~1/3 élites (lootables) | Volonté basse, vulnérables physique/ion/sonique | Mêlée physique, *Disrupteur*, *Insanité* / *Tourbillon* |
| **Mandaloriens** | **Armure lourde** (`RD 4/-` native) + **résist. Énergie & Feu `30 % + 1,5 % × Niv`** *(max **`75 %`**)* + boucliers élites + stim (`+2 FOR/CON`) | **Aucune résist. Force**, Volonté basse, vulnérables physique/ion/sonique | Force (*Tempête*, *Insanité*, *Stase*), armes physiques + bris d'armure (*Traditionnelle*), ion/sonique |
| **Bêtes** | **RD Physique pure `1 + 0,50 × Niv`** *(max **`15/-`**, 0 RD Énergie)* + haute Vigueur + imm. *Peur* (`CR ≥ 8`) + régén lente hors combat (apex) | Volonté très basse, **aucune résist./RD Énergie, Électricité ou Feu** | **Sabres laser, blasters**, *Éclairs*, grenades incendiaires/plasma, contrôles mentaux |
| **Droïdes** | **Statu quo binaire** (esprit/poison/drain) + **déflecteurs droïdes** (`50–60 PV`) sur ~1/3 élites | Ion, *Destruction de droïde*, Électrique | Armes/grenades ioniques, pouvoirs anti-droïdes |
| **Assassins Sith** | Furtivité + *Esquive instinctive* + **esquive `10 % + 0,5 % × Niv`** *(max **`25 %`**)* + **Réflexes `1 + 0,15 × Niv`** *(max **`+5`**)* | PV faibles, RD nulle, Vigueur basse | *Peste* / *Stase* (Vig), dégâts garantis |
| **Boss reconnus par `Ov_IsBoss`** | Profil familial + **RD passive `1 + 0,25 × Niv`** *(max **`RD 8/-`**, Phys & Énergie)*. La détection utilise le marqueur `MOD_BOSS_RD` ou une liste de tags. | Selon famille | Vérifier le tag ou le don du template de combat et son hostilité. [Détection de boss](../../../tools/build_scripts.py#L339). |

## 3. Boucliers ennemis (repères chiffrés)

La [routine générique](../../../_reference/scripts/k_inc_generic.nss#L1843) tente d’activer un bouclier puis pose le drapeau `SW_FLAG_SHIELD_USED`, même si la recherche échoue. Certains styles d’IA lancent une attaque avant cette étape. Deux brassards équipés ne garantissent pas deux activations. Vérifier la réserve et les types absorbés dans `forceshields.2da` du build. Pour les [Soleils Jumeaux](../content/arbitrages_2026-12-26.md#les-soleils-jumeaux), le bouclier de duel échani a 130 points contre blaster et électricité. Leur marqueur Sith invite à les exclure d’une éventuelle modification globale de cette famille.

## 4. Ajustement conditionnel d’Atris

**Atris reste à 9 PV de base.** La hausse envisagée pour viser huit rounds d’attaque est conditionnée à l’absence de soin lancé pendant ses duels. Les deux templates effectifs de Telos `262tel` (`n_darthtraya002` et `n_darthtraya001`) sont Set 5 et connaissent **Absorption de vie** (`15`). L’IA de soin peut sélectionner ce pouvoir sous 50 % de PV. Le script Overhaul effectif soigne le lanceur du montant calculé après le jet de Vigueur de la cible. Un relevé du duel de la Servante signale également son usage. Les remises à plein entre les phases sont déjà comptées dans le budget de base. [Seuil de l’IA](../../../_reference/scripts/k_inc_generic.nss#L2349) · [Sélection d’Absorption de vie](../../../_reference/scripts/k_inc_generic.nss#L2496) · [Soin du lanceur](../../../tools/build_scripts.py#L3160) · [Relevé de combat](https://www.gamerstemple.com/games5/000767/000767g128.asp).

Le comparatif des deux phases de l’Exilé utilise **Duel N28**, **102,7 DPR nets**, **CA 43**, **RD 8** et un seuil de transition sous 10 PV. La durée estimée dépend des soins rendus à Atris par ses lancers. Avec sa base actuelle, environ **246 PV effectivement récupérés** sur les deux phases porteraient le temps d’attaque simulé à huit rounds. Leur fréquence dans la version installée reste à mesurer.

| `HitPoints` brut par template | PV projetés par barre | Dégâts à infliger sur les deux phases sans lancer de soin | Rounds d’attaque |
|---:|---:|---:|---:|
| 9, installé | 297 | 576 | 5,61 |
| 13, essai | 401 | 784 | 7,63 |
| 14, essai | 427 | 836 | 8,14 |

Si une retouche est reprise après mesure, la calibration porte sur les deux créatures de **Telos**. `n_darthtraya001` désigne aussi Traya dans `904mal`, ce qui impose de vérifier la résolution par module. [Audit des transitions](../content/audit_scripts_boss_2026-12-13.md#atris-académie-secrète-de-telos-262tel).

## 5. Soins des Set 5 pendant une phase

Le bilan repose sur les pouvoirs, inventaires et équipements des `.utc` résolus à partir des modules, d’`Override` et des archives BIF de l’installation. L’IA générique peut déclencher son action de soin sous **50 % de PV**. Elle donne la priorité aux soins directs, puis au Champ de mort, à l’Absorption de vie et aux médipacs. Les données identifient les soins disponibles. Leur fréquence dans l’Overhaul reste à mesurer en jeu. [Seuil de l’IA](../../../_reference/scripts/k_inc_generic.nss#L2349) · [Sélection du soin](../../../_reference/scripts/k_inc_generic.nss#L2433).

| Rencontre Set 5 | Soin disponible pendant le combat |
|---|---|
| **Vrook**, Khoonda `602dan` · `npc_vrook` | **Soins de maître** (`134`). Le relevé du jeu d’origine rapporte 70 PV par lancer au niveau 24 de l’Exilé. [Script du pouvoir](../../../_reference/scripts/k_inc_force.nss#L2355) · [Relevé de Khoonda](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Defense_of_Khoonda#Lost_Jedi). |
| **Nihilus**, pont du Ravageur `852nih` · `n_darthnihilu001` et `zbyls_nih` | **Absorption de vie** (`15`) sur une cible organique. Son **Absorption de Force** (`153`) lui rend des PF. Le sacrifice de Visas, qui réduit ses PV, relève de la scène. [Soin du lanceur](../../../tools/build_scripts.py#L3160) · [Absorption de Force](../../../tools/build_scripts.py#L3486) · [Audit du Ravageur](../content/audit_scripts_boss_2026-12-13.md#nihilus-ravageur-852nih). |
| **Traya**, Noyau de Trayus `904mal` · `n_darthtraya001` | **Champ de mort** (`11`) et **Absorption de vie** (`15`). Le Champ de mort additionne le soin des cibles organiques dans la zone, avec réduction selon leur jet de Vigueur. Compter ce soin en phase 1 si elle le lance. Pendant la phase des sabres, elle cesse d’attaquer et la remise à plein est déjà comptée comme transition. [Script des pouvoirs](../../../tools/build_scripts.py#L3160) · [Phase des sabres](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Trayus_Core#Lightsabers). |
| **Vaklu**, Palais royal `506ond` · `n_calonord001` | **Trois médipacs de survie** (`g_i_medeqpmnt03`, pouvoir d’objet `66`), éligibles au soin d’IA. Le nombre d’utilisations en jeu reste à vérifier. Son script de rencontre peut aussi le remettre à plein selon la branche. [IA des médipacs](../../../_reference/scripts/k_inc_generic.nss#L2443) · [Audit de Vaklu](../content/audit_scripts_boss_2026-12-13.md#autres-rencontres-de-laudit). |
| **Zakkeg**, Dxun `402dxn` · `c_zakkeg002` | **Régénération +1** via sa peau équipée `g_i_crhide004`, propriété d’objet `35`. C’est un soin passif qui s’applique aussi pendant le combat. [Propriété du moteur](../../../_reference/scripts/nwscript.nss#L444) · [Vérification du template d’origine](https://www.reddit.com/r/kotor/comments/wbu9vj). |
| **Drexl**, Palais royal `506ond` · `c_drexl002` | Au premier coup subi, `k_drexl_ud` remplace la peau de départ par `drexlenergysh001` avec **Régénération +3**. Une branche suivante peut équiper `drexlenergysh002`, dont le rang de régénération vaut **0**. Le bouclier de départ possède aussi une réserve séparée de **90**. [Vérification en combat](../content/audit_rencontres_2026-12-13.md#test-indépendant-de-2643-dpr-sur-chaque-rencontre-set-5). |
| **Azkul**, **Matriarche kinrath**, **Grande Bête d’Orage** et **char droïde de Telos** | Aucun auto-soin en combat identifié dans leurs pouvoirs, inventaires ou équipements effectifs. |

**Après un désengagement**, la Matriarche kinrath et la Grande Bête d’Orage portent `ov_hide_beast_l`, qui active la régénération Overhaul si elles sont encore hostiles. Le Zakkeg et le Drexl sont reconnus comme bêtes par leur tag et peuvent bénéficier du même effet à partir de 12 dés de vie. Le soin vaut `max(2, ⌊PV max / 40⌋)` par rafraîchissement du passif, uniquement quand le moteur les considère hors combat. [Reconnaissance des bêtes](../../../tools/build_scripts.py#L721) · [Soin hors combat](../../../tools/build_scripts.py#L1179).

Le **duel de Kavar** au palais (`506ond`) est **Set 4** et son soin y est attesté. D’autres templates de Kavar, notamment `501ond` et `511ond`, sont Set 5 et connaissent son pouvoir de soin. Le template `851nih/g_darkjedi004` connaît également Absorption de vie, mais son usage en rencontre reste à établir. Pour les durées, ajouter les PV réellement récupérés par phase au budget à infliger et comptabiliser séparément les remises à plein des scripts. [Relevé du duel de Kavar](https://strategywiki.org/wiki/Star_Wars_Knights_of_the_Old_Republic_II%3A_The_Sith_Lords/Royal_Palace).
