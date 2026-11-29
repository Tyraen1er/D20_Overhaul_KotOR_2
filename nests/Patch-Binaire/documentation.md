# Documentation — Édition Binaire de `swkotor2.exe`

## Environnement local

- **Exécutable installé** : `C:\Program Files (x86)\Steam\steamapps\common\Knights of the Old Republic II\swkotor2.exe` (Steam Aspyr Remaster, version `1.0.2`, PE32 x86 `ImageBase=0x00400000`, `ASLR=False`, `6 588 416` octets, SHA-256 `7751F7D8B06C63A21EACBEF6E5DED6CB4F497FA960CCA6A6CF645552701DC04F`).
- **Espace `.text`** : `VA=0x00001000`, `VSize=0x5846a8`, `RSize=0x584800` → seulement `0x158` (344 octets) de padding disponible en fin de `.text` (les patchs non triviaux nécessiteront une nouvelle section PE ou un proxy DLL / ASI loader).
- **Repères HUD cible (lecture seule)** : `mipc28x6_p` (`0x99dbc4`, xref `0x74796e`), `LBL_NAME` (`0x99d72c`, xref HUD `0x742455`), `LBL_NAMEBG` (`0x99d720`, xref `0x742492`), `LBL_HEALTHBG` (`0x99d710`, xref `0x7424ce`), `TooltipDelay Sec` (`0x99f824`, xrefs `0x796e4a/f02/f73`).
- **Environnement Python** : `.venv\Scripts\python.exe` (Python 3.14).

## Éléments hardcodés déjà recensés

Voir [`../Mod-Moteur/documentation/architecture_odyssey_et_limites.md`](../Mod-Moteur/documentation/architecture_odyssey_et_limites.md) pour la liste complète des limitations moteur déjà identifiées lors du développement de la v1.0, dont notamment :

- **Établi (`swkotor2.exe`)** : table `4 × 6` des slots d'amélioration à `0x5a70e8`, logique à `0x4ca630`, masquage du 3e bouton armure `BTN_UPGRADE33` à `0x4cb070`, comparaison `upgrade.UpgradeLevel <= item.UpgradeLevel` à `0x4cbcd0`.
- **Combat & dons passifs** : effets des dons vanilla hardcodés, formules des attaques actives (Déluge, Attaque en puissance, Coup critique, Décharge, Tir rapide, Sniper), multiplicateur de caractéristique `0×` à distance, non-cumul des effets `EffectACIncrease` séparés, absence de détection de critique dans `OnDamage` (`1006`), colonne `exclusion` de `feat.2da` inopérante au level-up.
- **Séquence de création de personnage & level-up** : validations hardcodées, colonnes `*_bon` de `featgain.2da` inutilisées.

## Règles d'hygiène binaire

- Ne jamais modifier `swkotor2.exe` sans backup préalable + vérification exacte des octets attendus à l'offset ciblé.
- Distinguer clairement les offsets par build (ex. Steam Legacy `1.0b` 32-bit vs Steam Aspyr Remaster vs GOG) si plusieurs exécutables doivent être supportés.
- Si des scripts de patch Python sont créés, coordonner leur emplacement dans `tools/` avec `Organisateur`.
