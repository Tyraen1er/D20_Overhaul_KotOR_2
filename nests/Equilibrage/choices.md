## Open decisions

## Projects on hold

### Pouvoirs de la Force à restriction d'armure graduelle (`L1 / L2 / L3`) + fallback scripté

- **Statut** : Design et chiffrage **approuvés par l'utilisateur** le 2026-12-06 (audit complet : [`content/audit_degrade_pouvoirs_armures_2026-12-06.md`](content/audit_degrade_pouvoirs_armures_2026-12-06.md), vérifié via `tools/force_audit.py --armor-tiers`), **mis en réserve** en attente de retours d'autres joueurs avant de décider de l'implémenter.
- **Périmètre retenu (9 lignées + fallback scripté au coût PF du rang connu + avertissement clair dans les descriptions)** :
  - *Vitesse* : `L1–L2` Légère · `L3` Bure *(+ fallback L3→L2 en Légère)*.
  - *Poussée / Tourbillon / Vague* : `L1` Lourde · `L2–L3` Intermédiaire.
  - *Terreur / Horreur / Insanité* : `L1` Lourde · `L2` Intermédiaire · `L3` Légère.
  - *Blessure / Étouffement / Mise à mort* : `L1–L2` Lourde · `L3` Bure.
  - *Étourdissement / Stase / Champ de stase* : `L1` Lourde · `L2` Intermédiaire · `L3` Bure.
  - *Choc / Foudre / Tempête* : `L1` Intermédiaire · `L2` Légère · `L3` Bure.
  - *Étourdissement / Désactivation / Destruction de droïde* : `L1` Lourde · `L2–L3` Intermédiaire.
  - *Lenteur / Affliction / Peste* : `L1` Lourde · `L2–L3` Intermédiaire.
  - *Cri de Force* : `L1` Intermédiaire · `L2–L3` Légère.
- **Statu quo strict** sur *Méditation de combat*, *Barrière*, *Résist. Énergie*, *Talent*, *Aura*, *Absorption de vie*, *Guérison/Revitalisation*.
