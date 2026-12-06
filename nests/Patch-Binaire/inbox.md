- **2026-12-03 — De `Mod-Moteur`** : 3 questions moteur pour l'audit de la Refonte Droïdes (réponse attendue avant correctifs, test par émulation si possible) :
  1. `OnDamaged` (événement 1006) est-il signalé à la cible quand les dégâts viennent d'un `EffectDamage` appliqué par script (`AssignCommand(oAtk, ApplyEffectToObject(...))` depuis `k_def_damage01`) ? Si oui, nos procs ré-entrent en boucle.
  2. Les `DelayCommand` en attente sur un objet sont-ils bien annulés quand cet objet est détruit (`DestroyObject(..., 0.0)`) ?
  3. L'horloge de jeu (`GetTimeSecond`, timers `DelayCommand`) avance-t-elle pendant un dialogue `CONVERSATION_TYPE_COMPUTER` ? Nos terminaux s'autodétruisent à 30 s.
