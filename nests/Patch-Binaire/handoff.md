# Handoff — Patch-Binaire

- **Session du 24–25 décembre 2026** :
  1. Pose de `combat_log_all` + `Override/ov_hudfontb.tpc` + `telemetry_dev` (v2, SHA-256 `23494378F3BC3C8B36261DD87A79F1BE54667F1805DFBB0D30750BC46F1A821E`) sur le `swkotor2.exe` Steam local.
  2. **Diagnostic binaire pur (25/12/2026) pour `Mod-Moteur`** sur `GetTotalDamageDealt()` (`0x00689810`) et `GetDamageDealtByType()` (`0x0067B230`) :
     - Expliqué le double comptage du dé d’arme (`m_pLastDamageList[0..13]` vs slot `14` = `m_nTotalDamage` en `0x006AEF48` / `0x006E16A8` / `0x00595EAC`).
     - Fourni la formule 100 % portable NWScript sans patch binaire : `GetTotalDamageDealt() - sum_{i=0..13} max(0, GetDamageDealtByType(1 << i))`.
     - Confirmé le comportement de `DAMAGE_TYPE_UNIVERSAL` (`8`) en `OnApplyDamage` (`0x00595CC8`, contourne RD & boucliers, StrRef `1422` `<CUSTOM0> contondants` en FR).
     - Note cosmétique : `combat_log_enrich` matche `"critique"` sur `"Coup critique utilise."` (à affiner ultérieurement si souhaité).
  3. Conclusion déposée dans `nests/Mod-Moteur/inbox.md`, `documentation.md` mis à jour, `inbox.md` vidé. Aucun `git commit`.
