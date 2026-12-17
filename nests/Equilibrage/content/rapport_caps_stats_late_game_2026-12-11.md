# Rapport — Plafonds de stats atteints en Late game (Exilé et compagnons)

> Généré le 2026-12-11 par `tools/rapports_inbox.py`. Niveau Exilé 26 ; compagnons au niveau 23 (80 % d'XP). Dons du document `spec_dons_compagnons_organiques.md` ignorés.

## 0. Méthode

- **Plafond théorique d'équipement** : somme, sur les 6 slots (casque, implant, gants, ceinture, brassard, armure), du meilleur bonus de la caractéristique parmi les objets de `gear_pools` accessibles au niveau.
- **Exilé** : score de base Late de la matrice (`base_char_scores` : 22 sur la caractéristique principale, points de niveau inclus) + équipement optimal pour cette caractéristique + Cristal personnel (`+6` principale) + Spé Carac Rang III (`+3` modélisé) + Talent de Force III en bure.
- **Compagnons** : score `.utc` du document + 1 point par 4 niveaux sur la caractéristique principale + équipement optimal (sans Cristal) ; valeurs lues dans les sorties du simulateur.
- Valeurs de combat (attaque, CA, RD, PV, sauvegardes) : **maxima observés** sur les builds simulés.

## 1. Plafond théorique d'équipement par caractéristique (Late)

| Slot | FOR | DEX | CON | INT | SAG | CHA |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| helmet | — | +1 | — | +2 | +1 | +1 |
| implant | +3 | +3 | +3 | +3 | +2 | +1 |
| gloves | +3 | +2 | — | +2 | +1 | +1 |
| belt | +1 | +1 | +1 | +1 | — | — |
| bracer | +1 | — | +1 | — | — | — |
| armor | +2 | +2 | +2 | +2 | +2 | +2 |
| **Somme** | **+10** | **+9** | **+7** | **+10** | **+6** | **+5** |

_(Somme théorique : aucun objet ne cumule forcément tous ces maxima ; l'optimiseur de gear d'une build donne la valeur réaliste ci-dessous.)_

## 2. Exilé — score atteint par caractéristique principale (Late)

| Caractéristique principale | Base Late | Équipement | Cristal | Spé Carac III | Total (sans buff) | Avec Talent de Force III (+3 mod.) | Autres scores (hors spé) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| FOR | 22 | +9 | +6 | +3 | **40** (mod +15) | 46 (mod +18) | DEX=18, CON=20, INT=14, SAG=14, CHA=12 |
| DEX | 22 | +4 | +6 | +3 | **35** (mod +12) | 41 (mod +15) | FOR=14, CON=18, INT=16, SAG=14, CHA=12 |
| CON | 22 | +5 | +6 | +3 | **36** (mod +13) | 42 (mod +16) | FOR=20, DEX=18, INT=14, SAG=14, CHA=12 |
| INT | 22 | +10 | +6 | +3 | **41** (mod +15) | 47 (mod +18) | FOR=14, DEX=16, CON=18, SAG=14, CHA=12 |
| SAG | 22 | +3 | +6 | +3 | **34** (mod +12) | 40 (mod +15) | FOR=14, DEX=17, CON=18, INT=16, CHA=12 |
| CHA | 22 | +3 | +6 | +3 | **34** (mod +12) | 40 (mod +15) | FOR=15, DEX=18, CON=19, INT=15, SAG=15 |

_Le Cristal personnel ne s'applique qu'avec un sabre laser ; hors sabre, retirer 6 points._

## 3. Compagnons — caractéristiques Late (niveau lagué, sans dons du document)

| Compagnon | Niv. | Base .utc (FOR/DEX/CON/INT/SAG/CHA) | Score final Late (FOR/DEX/CON/INT/SAG/CHA) | Plus haute carac. | Build |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Atton Rand | 23 | 10 / 15 / 12 / 14 / 10 / 14 | 10 / 26 / 12 / 14 / 10 / 14 | DEX **26** (mod +8) | `atton_mono_gunslinger` |
| Bao-Dur | 23 | 13 / 9 / 16 / 17 / 14 / 8 | 13 / 9 / 16 / 31 / 14 / 8 | INT **31** (mod +10) | `baodur_mono_sapeur_gand` |
| La Servante (Brianna) | 23 | 14 / 16 / 14 / 10 / 14 / 10 | 28 / 16 / 14 / 10 / 14 / 10 | FOR **28** (mod +9) | `handmaiden_mono_juggernaut_2h` |
| Le Disciple (Mical) | 23 | 14 / 9 / 15 / 12 / 14 / 15 | 28 / 9 / 15 / 12 / 14 / 15 | FOR **28** (mod +9) | `disciple_mono_heavy_trooper` |
| Mira | 23 | 11 / 15 / 12 / 14 / 14 / 10 | 11 / 26 / 12 / 14 / 14 / 10 | DEX **26** (mod +8) | `mira_late_multi_mandalorienne` |
| Kreia | 23 | 8 / 12 / 12 / 16 / 18 / 14 | 11 / 13 / 13 / 16 / 26 / 14 | SAG **26** (mod +8) | `kreia_mono_force_sage` |
| Visas Marr | 23 | 12 / 17 / 12 / 10 / 14 / 14 | 12 / 26 / 12 / 10 / 14 / 14 | DEX **26** (mod +8) | `visas_mono_sith_assassin` |
| Mandalore | 23 | 15 / 10 / 16 / 12 / 10 / 15 | 30 / 10 / 16 / 12 / 10 / 15 | FOR **30** (mod +10) | `mandalore_mono_heavy_gunner` |
| Hanharr | 23 | 20 / 14 / 20 / 10 / 10 / 8 | 35 / 14 / 20 / 10 / 12 / 8 | FOR **35** (mod +12) | `hanharr_mono_berserker_2h` |
| T3-M4 | 23 | 8 / 14 / 14 / 17 / 12 / 11 | 8 / 14 / 17 / 28 / 12 / 11 | INT **28** (mod +9) | `t3m4_mono_tactical_support` |
| G0-T0 | 23 | 8 / 14 / 16 / 18 / 12 / 12 | 8 / 14 / 19 / 29 / 12 / 12 | INT **29** (mod +9) | `g0t0_mono_aegis_controller` |
| HK-47 | 23 | 12 / 16 / 14 / 14 / 10 / 14 | 12 / 27 / 17 / 14 / 10 / 14 | DEX **27** (mod +8) | `hk47_mono_crit_assassin` |

## 4. Plafonds de combat Late observés

Exilé : les builds de la matrice (rapport Exilé). Compagnons : les 39 builds simulés (sans Cristal, sans dons du document).

| Statistique | Exilé max | Exilé médiane | Compagnons max | Compagnons médiane |
| :--- | :---: | :---: | :---: | :---: |
| Bonus d'attaque (principal) | +62 | +42 | +47 | +39 |
| CA | 49 | 36 | 45 | 33 |
| RD totale | 16 | 8 | 20 | 7 |
| PV (+ bouclier) | 646 | 516 | 659 | 422 |
| Vigueur | 37 | 27 | 32 | 18 |
| Réflexes | 36 | 30 | 32 | 23 |
| Volonté | 45 | 26 | 34 | 19 |
| DPR boss étalon | 161.4 | 54.5 | 96.0 | 42.9 |

### Lecture face au boss Late

- Boss Late : Atq +39, CA 44, RD 8, Vig/Réf/Vol 38/36/40.
- CA maximale Exilé 49 → le boss touche encore 55 % ; CA maximale compagnons 45 → 75 %.
- Sauvegarde max Exilé (Réf) 36 contre DD boss usuel `10 + Niv + mod` ≈ 41 : réussite plafonnée par le d20 (jet naturel 1 toujours raté, 20 toujours réussi).
- Attaque max Exilé +62 vs CA boss 44 : touche ≥ 95 % ; compagnons max +47 → 95 %.

