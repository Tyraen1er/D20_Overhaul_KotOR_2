# Relève — Ataru C implémenté, validé en jeu et transmis à Équilibrage (2026-12-25)

1. **Implémentation & déploiement Steam `D:`** :
   - **Ataru C** implémenté (`tools/build_overhaul.py` ligne `300` `OV_FORM_SABER_IV_ATARU` / ligne `261` masquée + migration auto ; `tools/build_scripts.py` passifs `-2 CA` / `-4` parade / `+1` menace scriptée, marque unique `-5 Attaque` 60 s tous porteurs confondus, 6 `.ncs` de forme + traces `[D20-Ataru]` ; `tools/verify_overhaul.py` `333 PASSED, 0 FAILED` ; `verifier_critiques.py` `10 scenarios valides`).
   - Déployé dans `D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\Override` + `dialog.tlk` FR (incl. BUG-010 `MOD_ECHANI_3`) via `tools/install_to_game.py` (auto-détection `C:`/`D:`), vérifié octet pour octet.
2. **Campagne `Test` (`tri-zw4edem3`) — verdict fonctionnel positif** :
   - Axe 1 : `-5` absent au 1er tir si le tireur ouvre (ordre moteur attendu), posé aussitôt et actif dès le tir suivant ; unicité `A ↔ B` respectée.
   - Axe 2 (`PASS`) : conservation du `-5` sur A quand A attaque un allié ; transfert A → B propre avec 1 puis 2 porteurs.
   - Axe 3 (`PASS` moteur) : durée ~60 s vérifiée en 1v1 isolé ; retrait immédiat du `-5` et retour de CA `16 → 18` au retrait du sabre. Changement de forme via UI non testé uniquement faute de sélecteur HUD sur la save niv. 7 (même chemin de code `!Ov_IsAtaruActive(oCreator)` ; à contrôler sur save niv. 11+ en recette finale).
3. **Préparation release Ataru C (demande `Organisateur`)** :
   - Toutes les traces de debug `[D20-Ataru]` retirées de `tools/build_scripts.py` (garde `"[D20-Ataru]" not in core_src` ajoutée dans `tools/verify_overhaul.py`), scripts recompilés et validés (`verify_overhaul.py` 0 FAILED + `verifier_critiques.py`).
   - Infobulle FR définitive Ataru C (`Rédacteur-en-chef`, 100 % CP1252) appliquée dans `tools/build_overhaul.py` sur `TLK_ATARU_DESC` (`136748`) et `111626`, `build_overhaul.py` + `verify_overhaul.py` relancés et verts.
   - Spécification technique TSLPatcher déposée dans `nests/Distribution/inbox.md` (6 `.ncs` dans `[InstallList]`, `ChangeRow` 261 + `AddRow` 300 `OV_FORM_SABER_IV_ATARU`, zéro `_tsl.nss` requis). `inbox.md` nettoyé. Aucun `git commit`.
