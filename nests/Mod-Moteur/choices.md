## Open decisions

## Projects on hold

### BUG-002 — Décrochage aléatoire des dégâts à distance (Voie INT / `EffectDamageIncrease`)

Un joueur (Sentinelle → Maître d'Armes, Gand II+ 18 INT, fusil à répétition lourd + Tir rapide) signale une perte aléatoire d'environ ~10 dégâts/tir alors que le bonus au toucher fonctionne toujours (les deux étant pourtant liés dans le même `eBundle` de `Ov_RefreshPassives()`). *(NB : son autre observation sur *Heavy Weapons* est normale — le fusil à répétition lourd est en posture Haute Cadence, pas Arme Lourde.)*

- **Suspects à départager par repro rapide en jeu** :
  1. Collision non-cumulative sur `EffectDamageIncrease(..., DAMAGE_TYPE_UNIVERSAL)` avec *Méditation de combat* (`k_inc_force.nss`), *Inspiration* (`ov_inc_powers.nss`) ou les *Stimulants de combat* (`k_sup_comshots.nss`).
  2. Seuil numérique ou comportement de `EffectDamageIncrease(nTotalDmg, DAMAGE_TYPE_UNIVERSAL)` à distance quand `nTotalDmg` devient élevé (`+9..+17`) ou sous *Tir rapide*.
- **Correction envisagée après repro** : isoler le type de dégâts des armes à distance sur `DAMAGE_TYPE_BLASTER` (distinct du `DAMAGE_TYPE_UNIVERSAL` des buffs/stimulants) ou découper/plafonner selon le résultat du test en jeu. En attente du feu vert de l'utilisateur / précisions du joueur.
