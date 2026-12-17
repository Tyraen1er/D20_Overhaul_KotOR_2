# Rapport — Efficacité de l'Exilé sur une multitude de builds (avec / sans Spé Caractéristique)

> Généré le 2026-12-11 par `tools/rapports_inbox.py` · 1827 builds évalués (3 phases × 3 archétypes × 4 postures × 8 familles d'armes × 7 options de Spé Carac, combinaisons légales uniquement).

## 0. Méthode

- **Exilé** au niveau de la phase (Early 8 / Mid 16 / Late 26), équipement optimal (6 CSV + **Cristal personnel** actif sur sabre), boss étalon `dpr_data.json`, moteur `dpr_check.py`.
- **Archétypes** : Gardien (armure lourde, pas de buff) · Sentinelle (armure légère, *Vitesse* plafonnée par palier) · Consulaire (bure, buffs de Force du palier).
- **Dons** (budget comparable avec et sans spé) : posture / spécialisation d'arme / actif de combat aux rangs du palier (Early 2-1-1, Mid 3-2-2, Late 3-3-3) + *Robustesse* (0 / 1 / 3). Variante « avec spé » = mêmes dons **+ 1 arbre de Spé Carac** au rang du palier (1 / 2 / 3) ; « sans spé » = ce don en moins.
- Pour chaque combinaison, retenu : la meilleure arme de la famille dans la posture (par DPR). `TTL×DPR` = `TTD boss / TTK` (indice de combat long, plafond de design compagnon : 1,55×).
- **Contrat §9** : plages DPR par posture et phase de `dpr_review.CONTRACT` (documentation/contrat_mathematique.md).
- **Point d'attention** : `dpr_review.run_matrix` applique `effective_stats` avant `evaluate`, qui le ré-applique : le bonus de Spé Carac y est compté deux fois. Le présent rapport l'applique **une seule fois**.

## Early (Niv. 8)

### Meilleur DPR par archétype × posture

| Archétype | Posture | Sans spé : famille · DPR · TTK · TTD | Avec spé (meilleur DPR) | Avec spé (meilleur TTL×DPR) | Contrat DPR |
| :--- | :--- | :--- | :--- | :--- | :---: |
| Gardien (lourde) | Duel (1M) | laser · **22.5** · 5.3r · TTD 8.3r | Gamorréen (FOR) / laser · **22.5** · TTD 8.3r (+0% DPR) | Zabrak (CON) / laser · 1.87× | 11–23 |
| Gardien (lourde) | Ambidextrie | laser · **26.1** · 4.6r · TTD 11.6r | Ithorienne (SAG) / laser · **26.6** · TTD 11.0r (+2% DPR) | Zabrak (CON) / laser · 2.81× | 9–18 |
| Gardien (lourde) | Arme Lourde (2M) | traditionnelle · **26.6** · 4.5r · TTD 11.6r | Gamorréen (FOR) / traditionnelle · **26.6** · TTD 11.6r (+0% DPR) | Zabrak (CON) / traditionnelle · 2.87× | 14–26 |
| Gardien (lourde) | Haute Cadence | laser · **39.6** · 3.0r · TTD 7.9r | Ithorienne (SAG) / laser · **39.7** · TTD 7.5r (+0% DPR) | Zabrak (CON) / laser · 2.96× | 17–30 |
| Sentinelle (légère + Vitesse) | Duel (1M) | tactique (dist.) · **23.8** · 5.1r · TTD 5.1r | Echanis (DEX) / tactique · **23.8** · TTD 5.1r (+0% DPR) | Zabrak (CON) / tactique · 1.11× | 11–23 |
| Sentinelle (légère + Vitesse) | Ambidextrie | penetrant (dist.) · **21.6** · 5.5r · TTD 6.1r | Ithorienne (SAG) / penetrant · **22.0** · TTD 5.4r (+2% DPR) | Echanis (DEX) / penetrant · 1.09× | 9–18 |
| Sentinelle (légère + Vitesse) | Arme Lourde (2M) | assassin (dist.) · **26.5** · 4.5r · TTD 6.9r | Echanis (DEX) / assassin · **26.5** · TTD 6.9r (+0% DPR) | Echanis (DEX) / assassin · 1.53× | 14–26 |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) · **39.7** · 3.0r · TTD 5.1r | Echanis (DEX) / penetrant · **39.7** · TTD 5.1r (+0% DPR) | Zabrak (CON) / penetrant · 1.76× | 17–30 |
| Consulaire (bure + buffs) | Duel (1M) | tactique (dist.) · **17.6** · 6.8r · TTD 4.3r | Echanis (DEX) / tactique · **21.2** · TTD 4.6r (+20% DPR) | Zabrak (CON) / tactique · 0.89× | 11–23 |
| Consulaire (bure + buffs) | Ambidextrie | penetrant (dist.) · **14.4** · 8.3r · TTD 4.3r | Ithorienne (SAG) / penetrant · **27.5** · TTD 4.3r (+91% DPR) | Ithorienne (SAG) / penetrant · 0.98× | 9–18 |
| Consulaire (bure + buffs) | Arme Lourde (2M) | assassin (dist.) · **19.2** · 6.3r · TTD 4.3r | Ithorienne (SAG) / assassin · **28.0** · TTD 4.3r (+46% DPR) | Ithorienne (SAG) / assassin · 1.00× | 14–26 |
| Consulaire (bure + buffs) | Haute Cadence | penetrant (dist.) · **28.1** · 4.3r · TTD 4.3r | Ithorienne (SAG) / penetrant · **46.0** · TTD 4.3r (+64% DPR) | Ithorienne (SAG) / penetrant · 1.64× | 17–30 |

### Effet moyen d'une Spé Carac (à build d'armes identique)

| Spé Carac | Builds | Δ DPR moyen | Δ TTD boss moyen | Δ CA moyen | Δ DPR max / min |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Gamorréen (FOR) | 87 | +6.1% | +0.4% | -0.5 | +29% / -20% |
| Echanis (DEX) | 87 | +14.8% | +0.4% | +0.0 | +56% / -17% |
| Zabrak (CON) | 87 | -4.7% | +30.3% | -0.3 | +0% / -20% |
| Gand (INT) | 87 | -4.7% | -4.7% | -0.3 | +0% / -20% |
| Ithorienne (SAG) | 87 | +22.5% | -6.3% | -0.7 | +102% / -12% |
| Twi'lek (CHA) | 87 | -4.7% | -4.7% | -0.3 | +0% / -20% |

### Top 10 DPR

| Archétype | Posture | Famille | Spé | Atq | DPR | TTK | CA | TTD boss | TTD/TTK |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Consulaire (bure + buffs) | Haute Cadence | penetrant (dist.) | Ithorienne (SAG) | +17 | 46.0 | 2.6r | 14 | 4.3r | 1.64× |
| Consulaire (bure + buffs) | Haute Cadence | assaut (dist.) | Ithorienne (SAG) | +16 | 40.9 | 2.9r | 14 | 4.3r | 1.46× |
| Gardien (lourde) | Haute Cadence | laser | Ithorienne (SAG) | +14 | 39.7 | 3.0r | 21 | 7.5r | 2.48× |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) | Sans spé | +12 | 39.7 | 3.0r | 20 | 5.1r | 1.69× |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) | Echanis (DEX) | +12 | 39.7 | 3.0r | 20 | 5.1r | 1.69× |
| Gardien (lourde) | Haute Cadence | laser | Sans spé | +13 | 39.6 | 3.0r | 21 | 7.9r | 2.61× |
| Gardien (lourde) | Haute Cadence | laser | Gamorréen (FOR) | +13 | 39.6 | 3.0r | 21 | 7.9r | 2.61× |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) | Ithorienne (SAG) | +13 | 39.3 | 3.1r | 19 | 4.8r | 1.57× |
| Consulaire (bure + buffs) | Haute Cadence | laser | Ithorienne (SAG) | +16 | 35.6 | 3.4r | 14 | 4.3r | 1.27× |
| Sentinelle (légère + Vitesse) | Haute Cadence | assaut (dist.) | Sans spé | +11 | 34.8 | 3.4r | 20 | 5.1r | 1.48× |

### Top 10 TTD/TTK (valeur de combat long)

| Archétype | Posture | Famille | Spé | Atq | DPR | TTK | CA | TTD boss | TTD/TTK |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gardien (lourde) | Haute Cadence | laser | Zabrak (CON) | +12 | 34.4 | 3.5r | 21 | 10.3r | 2.96× |
| Gardien (lourde) | Arme Lourde (2M) | traditionnelle | Zabrak (CON) | +15 | 22.8 | 5.3r | 27 | 15.1r | 2.87× |
| Gardien (lourde) | Ambidextrie | laser | Zabrak (CON) | +10 | 22.4 | 5.4r | 27 | 15.1r | 2.81× |
| Gardien (lourde) | Arme Lourde (2M) | impact | Zabrak (CON) | +15 | 20.8 | 5.8r | 27 | 15.1r | 2.61× |
| Gardien (lourde) | Haute Cadence | laser | Sans spé | +13 | 39.6 | 3.0r | 21 | 7.9r | 2.61× |
| Gardien (lourde) | Haute Cadence | laser | Gamorréen (FOR) | +13 | 39.6 | 3.0r | 21 | 7.9r | 2.61× |
| Gardien (lourde) | Arme Lourde (2M) | resonance | Zabrak (CON) | +15 | 20.6 | 5.8r | 27 | 15.1r | 2.60× |
| Gardien (lourde) | Arme Lourde (2M) | traditionnelle | Sans spé | +16 | 26.6 | 4.5r | 27 | 11.6r | 2.56× |
| Gardien (lourde) | Arme Lourde (2M) | traditionnelle | Gamorréen (FOR) | +16 | 26.6 | 4.5r | 27 | 11.6r | 2.56× |
| Gardien (lourde) | Haute Cadence | traditionnelle | Zabrak (CON) | +12 | 29.2 | 4.1r | 21 | 10.3r | 2.52× |

### Conformité au contrat §9 (builds dans la plage DPR)

| Posture | Plage contrat | Sans spé | Avec spé | Min–max observé |
| :--- | :---: | :---: | :---: | :---: |
| Duel (1M) | 11–23 | 17/24 | 115/144 | 8–24 |
| Ambidextrie | 9–18 | 13/24 | 100/144 | 7–28 |
| Arme Lourde (2M) | 14–26 | 10/21 | 89/126 | 11–28 |
| Haute Cadence | 17–30 | 7/18 | 64/108 | 13–46 |

## Mid (Niv. 16)

### Meilleur DPR par archétype × posture

| Archétype | Posture | Sans spé : famille · DPR · TTK · TTD | Avec spé (meilleur DPR) | Avec spé (meilleur TTL×DPR) | Contrat DPR |
| :--- | :--- | :--- | :--- | :--- | :---: |
| Gardien (lourde) | Duel (1M) | laser · **40.0** · 10.0r · TTD 5.6r | Gamorréen (FOR) / traditionnelle · **75.2** · TTD 5.6r (+88% DPR) | Gamorréen (FOR) / impact · 1.31× | 26–67 |
| Gardien (lourde) | Ambidextrie | laser · **60.7** · 6.6r · TTD 8.1r | Gamorréen (FOR) / laser · **82.2** · TTD 8.1r (+35% DPR) | Gamorréen (FOR) / resonance · 2.29× | 23–65 |
| Gardien (lourde) | Arme Lourde (2M) | resonance · **48.0** · 8.3r · TTD 7.1r | Gamorréen (FOR) / resonance · **50.8** · TTD 7.2r (+6% DPR) | Zabrak (CON) / resonance · 1.06× | 36–66 |
| Gardien (lourde) | Haute Cadence | laser · **76.9** · 5.2r · TTD 5.6r | Gamorréen (FOR) / laser · **80.5** · TTD 5.6r (+5% DPR) | Zabrak (CON) / laser · 1.47× | 36–81 |
| Sentinelle (légère + Vitesse) | Duel (1M) | tactique (dist.) · **66.3** · 6.0r · TTD 5.2r | Gamorréen (FOR) / laser · **84.4** · TTD 3.8r (+27% DPR) | Echanis (DEX) / tactique · 1.04× | 26–67 |
| Sentinelle (légère + Vitesse) | Ambidextrie | assassin (dist.) · **62.9** · 6.4r · TTD 5.1r | Gamorréen (FOR) / laser · **84.8** · TTD 4.2r (+35% DPR) | Echanis (DEX) / resonance · 1.23× | 23–65 |
| Sentinelle (légère + Vitesse) | Arme Lourde (2M) | assassin (dist.) · **81.4** · 4.9r · TTD 5.1r | Echanis (DEX) / resonance · **90.2** · TTD 6.8r (+11% DPR) | Echanis (DEX) / resonance · 1.53× | 36–66 |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) · **94.6** · 4.2r · TTD 4.2r | Echanis (DEX) / laser · **101.1** · TTD 4.5r (+7% DPR) | Echanis (DEX) / resonance · 1.34× | 36–81 |
| Consulaire (bure + buffs) | Duel (1M) | laser · **40.2** · 9.9r · TTD 3.5r | Gamorréen (FOR) / traditionnelle · **91.0** · TTD 3.8r (+126% DPR) | Gamorréen (FOR) / impact · 1.05× | 26–67 |
| Consulaire (bure + buffs) | Ambidextrie | laser · **39.3** · 10.2r · TTD 3.5r | Gamorréen (FOR) / laser · **89.6** · TTD 3.8r (+128% DPR) | Zabrak (CON) / laser · 0.88× | 23–65 |
| Consulaire (bure + buffs) | Arme Lourde (2M) | assassin (dist.) · **46.3** · 8.6r · TTD 3.5r | Gamorréen (FOR) / resonance · **84.5** · TTD 4.0r (+83% DPR) | Zabrak (CON) / resonance · 0.94× | 36–66 |
| Consulaire (bure + buffs) | Haute Cadence | penetrant (dist.) · **52.5** · 7.6r · TTD 3.5r | Gamorréen (FOR) / laser · **95.9** · TTD 3.8r (+83% DPR) | Zabrak (CON) / laser · 1.12× | 36–81 |

### Effet moyen d'une Spé Carac (à build d'armes identique)

| Spé Carac | Builds | Δ DPR moyen | Δ TTD boss moyen | Δ CA moyen | Δ DPR max / min |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Gamorréen (FOR) | 87 | +74.4% | +1.6% | -1.0 | +404% / -33% |
| Echanis (DEX) | 87 | +80.8% | +8.0% | +1.3 | +385% / -33% |
| Zabrak (CON) | 87 | +14.1% | +55.2% | -1.0 | +108% / -43% |
| Gand (INT) | 87 | +7.2% | -8.5% | -0.7 | +97% / -55% |
| Ithorienne (SAG) | 87 | +14.3% | -6.4% | +0.3 | +98% / -42% |
| Twi'lek (CHA) | 87 | -11.6% | -9.6% | -1.3 | +0% / -51% |

### Top 10 DPR

| Archétype | Posture | Famille | Spé | Atq | DPR | TTK | CA | TTD boss | TTD/TTK |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Sentinelle (légère + Vitesse) | Haute Cadence | laser | Echanis (DEX) | +32 | 101.1 | 4.0r | 33 | 4.5r | 1.13× |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) | Echanis (DEX) | +32 | 100.6 | 4.0r | 33 | 4.5r | 1.13× |
| Sentinelle (légère + Vitesse) | Haute Cadence | assaut (dist.) | Echanis (DEX) | +30 | 100.1 | 4.0r | 33 | 4.5r | 1.12× |
| Consulaire (bure + buffs) | Haute Cadence | laser | Gamorréen (FOR) | +31 | 95.9 | 4.2r | 24 | 3.8r | 0.90× |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) | Sans spé | +31 | 94.6 | 4.2r | 32 | 4.2r | 1.00× |
| Sentinelle (légère + Vitesse) | Haute Cadence | assaut (dist.) | Sans spé | +29 | 94.1 | 4.2r | 32 | 4.2r | 0.99× |
| Consulaire (bure + buffs) | Duel (1M) | traditionnelle | Gamorréen (FOR) | +37 | 91.0 | 4.4r | 22 | 3.8r | 0.86× |
| Sentinelle (légère + Vitesse) | Haute Cadence | laser | Gamorréen (FOR) | +30 | 90.6 | 4.4r | 29 | 3.8r | 0.86× |
| Consulaire (bure + buffs) | Haute Cadence | laser | Echanis (DEX) | +30 | 90.6 | 4.4r | 28 | 3.8r | 0.86× |
| Sentinelle (légère + Vitesse) | Arme Lourde (2M) | resonance | Echanis (DEX) | +32 | 90.2 | 4.4r | 36 | 6.8r | 1.53× |

### Top 10 TTD/TTK (valeur de combat long)

| Archétype | Posture | Famille | Spé | Atq | DPR | TTK | CA | TTD boss | TTD/TTK |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gardien (lourde) | Ambidextrie | resonance | Gamorréen (FOR) | +30 | 71.5 | 5.6r | 36 | 12.8r | 2.29× |
| Gardien (lourde) | Ambidextrie | laser | Zabrak (CON) | +30 | 52.2 | 7.7r | 36 | 13.1r | 1.71× |
| Gardien (lourde) | Ambidextrie | laser | Gamorréen (FOR) | +32 | 82.2 | 4.9r | 36 | 8.1r | 1.67× |
| Gardien (lourde) | Ambidextrie | resonance | Zabrak (CON) | +26 | 41.5 | 9.6r | 36 | 15.2r | 1.57× |
| Sentinelle (légère + Vitesse) | Arme Lourde (2M) | resonance | Echanis (DEX) | +32 | 90.2 | 4.4r | 36 | 6.8r | 1.53× |
| Gardien (lourde) | Haute Cadence | laser | Zabrak (CON) | +30 | 65.9 | 6.1r | 29 | 9.0r | 1.47× |
| Gardien (lourde) | Haute Cadence | resonance | Zabrak (CON) | +28 | 57.0 | 7.0r | 29 | 10.1r | 1.45× |
| Gardien (lourde) | Ambidextrie | traditionnelle | Gamorréen (FOR) | +30 | 68.5 | 5.8r | 36 | 8.1r | 1.40× |
| Gardien (lourde) | Ambidextrie | resonance | Sans spé | +29 | 52.3 | 7.6r | 36 | 10.6r | 1.39× |
| Gardien (lourde) | Ambidextrie | impact | Gamorréen (FOR) | +30 | 58.9 | 6.8r | 36 | 9.4r | 1.39× |

### Conformité au contrat §9 (builds dans la plage DPR)

| Posture | Plage contrat | Sans spé | Avec spé | Min–max observé |
| :--- | :---: | :---: | :---: | :---: |
| Duel (1M) | 26–67 | 18/24 | 95/144 | 13–91 |
| Ambidextrie | 23–65 | 15/24 | 104/144 | 10–90 |
| Arme Lourde (2M) | 36–66 | 9/21 | 61/126 | 16–90 |
| Haute Cadence | 36–81 | 8/18 | 67/108 | 16–101 |

## Late (Niv. 26)

### Meilleur DPR par archétype × posture

| Archétype | Posture | Sans spé : famille · DPR · TTK · TTD | Avec spé (meilleur DPR) | Avec spé (meilleur TTL×DPR) | Contrat DPR |
| :--- | :--- | :--- | :--- | :--- | :---: |
| Gardien (lourde) | Duel (1M) | traditionnelle · **42.3** · 15.4r · TTD 8.7r | Gamorréen (FOR) / traditionnelle · **84.9** · TTD 8.7r (+101% DPR) | Gamorréen (FOR) / impact · 3.40× | 55–140 |
| Gardien (lourde) | Ambidextrie | laser · **53.5** · 12.1r · TTD 8.7r | Gamorréen (FOR) / laser · **76.5** · TTD 8.7r (+43% DPR) | Gamorréen (FOR) / resonance · 1.94× | 49–150 |
| Gardien (lourde) | Arme Lourde (2M) | resonance · **54.8** · 11.9r · TTD 9.5r | Echanis (DEX) / assaut · **63.3** · TTD 9.8r (+16% DPR) | Zabrak (CON) / resonance · 1.14× | 86–186 |
| Gardien (lourde) | Haute Cadence | laser · **74.5** · 8.7r · TTD 8.7r | Echanis (DEX) / penetrant · **82.5** · TTD 8.7r (+11% DPR) | Zabrak (CON) / resonance · 1.73× | 61–170 |
| Sentinelle (légère + Vitesse) | Duel (1M) | assassin (dist.) · **111.6** · 5.8r · TTD 5.4r | Echanis (DEX) / assassin · **118.7** · TTD 5.4r (+6% DPR) | Echanis (DEX) / tactique · 2.57× | 55–140 |
| Sentinelle (légère + Vitesse) | Ambidextrie | penetrant (dist.) · **88.5** · 7.3r · TTD 6.0r | Gamorréen (FOR) / penetrant · **95.0** · TTD 5.7r (+7% DPR) | Echanis (DEX) / resonance · 1.68× | 49–150 |
| Sentinelle (légère + Vitesse) | Arme Lourde (2M) | assaut (dist.) · **125.3** · 5.2r · TTD 5.7r | Echanis (DEX) / assaut · **131.5** · TTD 6.8r (+5% DPR) | Echanis (DEX) / resonance · 1.91× | 86–186 |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) · **133.9** · 4.9r · TTD 5.4r | Echanis (DEX) / penetrant · **139.9** · TTD 6.0r (+4% DPR) | Echanis (DEX) / resonance · 1.88× | 61–170 |
| Consulaire (bure + buffs) | Duel (1M) | assassin (dist.) · **92.6** · 7.0r · TTD 5.1r | Echanis (DEX) / assassin · **156.8** · TTD 5.4r (+69% DPR) | Echanis (DEX) / tactique · 4.08× | 55–140 |
| Consulaire (bure + buffs) | Ambidextrie | penetrant (dist.) · **59.5** · 10.9r · TTD 5.1r | Echanis (DEX) / penetrant · **107.9** · TTD 5.4r (+81% DPR) | Echanis (DEX) / resonance · 1.04× | 49–150 |
| Consulaire (bure + buffs) | Arme Lourde (2M) | penetrant (dist.) · **90.1** · 7.2r · TTD 5.1r | Echanis (DEX) / assassin · **161.4** · TTD 5.4r (+79% DPR) | Echanis (DEX) / resonance · 1.80× | 86–186 |
| Consulaire (bure + buffs) | Haute Cadence | laser · **79.5** · 8.2r · TTD 5.1r | Echanis (DEX) / laser · **129.3** · TTD 5.4r (+63% DPR) | Echanis (DEX) / resonance · 1.46× | 61–170 |

### Effet moyen d'une Spé Carac (à build d'armes identique)

| Spé Carac | Builds | Δ DPR moyen | Δ TTD boss moyen | Δ CA moyen | Δ DPR max / min |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Gamorréen (FOR) | 87 | +53.9% | +10.5% | -0.3 | +320% / -36% |
| Echanis (DEX) | 87 | +84.4% | +28.5% | +5.7 | +441% / -28% |
| Zabrak (CON) | 87 | +11.2% | +46.5% | -1.0 | +63% / -44% |
| Gand (INT) | 87 | +6.7% | -5.5% | -0.7 | +146% / -56% |
| Ithorienne (SAG) | 87 | +16.6% | -5.8% | +1.3 | +114% / -32% |
| Twi'lek (CHA) | 87 | -10.9% | -5.0% | +1.6 | +9% / -53% |

### Top 10 DPR

| Archétype | Posture | Famille | Spé | Atq | DPR | TTK | CA | TTD boss | TTD/TTK |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Consulaire (bure + buffs) | Arme Lourde (2M) | assassin (dist.) | Echanis (DEX) | +44 | 161.4 | 4.0r | 40 | 5.4r | 1.33× |
| Consulaire (bure + buffs) | Duel (1M) | assassin (dist.) | Echanis (DEX) | +50 | 156.8 | 4.1r | 35 | 5.4r | 1.30× |
| Consulaire (bure + buffs) | Arme Lourde (2M) | resonance | Echanis (DEX) | +45 | 153.0 | 4.2r | 40 | 7.6r | 1.80× |
| Consulaire (bure + buffs) | Arme Lourde (2M) | traditionnelle | Echanis (DEX) | +45 | 149.8 | 4.3r | 40 | 5.4r | 1.24× |
| Consulaire (bure + buffs) | Duel (1M) | assassin (dist.) | Gamorréen (FOR) | +44 | 147.8 | 4.4r | 31 | 5.7r | 1.29× |
| Consulaire (bure + buffs) | Duel (1M) | assassin (dist.) | Gand (INT) | +47 | 146.1 | 4.5r | 30 | 5.1r | 1.14× |
| Consulaire (bure + buffs) | Arme Lourde (2M) | assassin (dist.) | Gand (INT) | +41 | 145.1 | 4.5r | 35 | 5.1r | 1.14× |
| Consulaire (bure + buffs) | Arme Lourde (2M) | penetrant (dist.) | Echanis (DEX) | +46 | 144.6 | 4.5r | 40 | 5.4r | 1.20× |
| Sentinelle (légère + Vitesse) | Haute Cadence | penetrant (dist.) | Echanis (DEX) | +47 | 139.9 | 4.6r | 43 | 6.0r | 1.29× |
| Consulaire (bure + buffs) | Arme Lourde (2M) | resonance | Gamorréen (FOR) | +43 | 138.8 | 4.7r | 36 | 6.4r | 1.37× |

### Top 10 TTD/TTK (valeur de combat long)

| Archétype | Posture | Famille | Spé | Atq | DPR | TTK | CA | TTD boss | TTD/TTK |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Consulaire (bure + buffs) | Duel (1M) | tactique (dist.) | Echanis (DEX) | +50 | 120.8 | 5.4r | 35 | 21.9r | 4.08× |
| Consulaire (bure + buffs) | Duel (1M) | impact | Echanis (DEX) | +47 | 113.2 | 5.7r | 35 | 21.9r | 3.82× |
| Gardien (lourde) | Duel (1M) | impact | Gamorréen (FOR) | +53 | 65.8 | 9.9r | 31 | 33.6r | 3.40× |
| Consulaire (bure + buffs) | Duel (1M) | tactique (dist.) | Gand (INT) | +47 | 111.9 | 5.8r | 30 | 17.1r | 2.94× |
| Sentinelle (légère + Vitesse) | Duel (1M) | tactique (dist.) | Echanis (DEX) | +52 | 92.5 | 7.0r | 40 | 18.0r | 2.57× |
| Sentinelle (légère + Vitesse) | Duel (1M) | impact | Echanis (DEX) | +49 | 84.3 | 7.7r | 40 | 18.0r | 2.34× |
| Sentinelle (légère + Vitesse) | Duel (1M) | tactique (dist.) | Sans spé | +51 | 86.5 | 7.5r | 37 | 15.7r | 2.09× |
| Gardien (lourde) | Ambidextrie | resonance | Gamorréen (FOR) | +44 | 71.1 | 9.1r | 41 | 17.7r | 1.94× |
| Sentinelle (légère + Vitesse) | Arme Lourde (2M) | resonance | Echanis (DEX) | +47 | 113.4 | 5.7r | 45 | 11.0r | 1.91× |
| Consulaire (bure + buffs) | Duel (1M) | impact | Gamorréen (FOR) | +49 | 103.2 | 6.3r | 31 | 11.9r | 1.89× |

### Conformité au contrat §9 (builds dans la plage DPR)

| Posture | Plage contrat | Sans spé | Avec spé | Min–max observé |
| :--- | :---: | :---: | :---: | :---: |
| Duel (1M) | 55–140 | 11/24 | 77/144 | 16–157 |
| Ambidextrie | 49–150 | 8/24 | 58/144 | 6–108 |
| Arme Lourde (2M) | 86–186 | 6/21 | 47/126 | 16–161 |
| Haute Cadence | 61–170 | 8/18 | 55/108 | 10–140 |

## Synthèse

- **Early** : DPR moyen sans spé `17.1` / avec spé `17.4` (+1.6 %) ; TTD boss moyen `6.9r` → `7.0r` (+1.3 %) ; DPR max `46.0`, builds ≥ 96 DPR : 0.
- **Mid** : DPR moyen sans spé `38.5` / avec spé `44.2` (+14.8 %) ; TTD boss moyen `5.0r` → `5.2r` (+5.2 %) ; DPR max `101.1`, builds ≥ 96 DPR : 3.
- **Late** : DPR moyen sans spé `53.3` / avec spé `61.3` (+15.1 %) ; TTD boss moyen `6.9r` → `7.6r` (+10.2 %) ; DPR max `161.4`, builds ≥ 96 DPR : 85.
