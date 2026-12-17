# Contrôle de l’installation de la refonte des critiques

Les candidats de la refonte ont été abandonnés le 14 décembre 2026. Ce rapport conserve les résultats des essais. Le vérificateur de la refonte est archivé dans la sauvegarde externe du nid. [Périmètre actif de Distribution](../plan.md)

## État du 14 décembre 2026

Le relevé Distribution retrouve 49 profils dans le contrat v1. Dans la variante isolée, la comparaison des 124 lignes donne exactement 49 cellules `critthreat` passées à `0`. Le build d’usage conserve les 49 menaces natives. Les UTI du build contiennent les 216 descriptifs d’améliorations attendus par langue sans bloc redondant ni marqueur. La vibrolame `w_melee_05` donne `19–20 ×2` et `17–20 ×2` avec Acéré en FR et EN. Ces contrôles lisent les artefacts du build. [Contrat et blocages de Mod-Moteur](../../Mod-Moteur/content/migration_critiques_armes_2026-12-14.md)

Le signal du build intégré est bloqué. Les événements accessibles à NWScript ne lient pas de façon fiable une frappe d’arme au dégât reçu. La propriété montée Critiques massifs indique sa présence à l’action 398, avec des résultats identiques pour les modules qui accordent des dés différents.

Sur Aspyr, l’émulation du formateur partagé par l’inventaire et l’établi donne `21-20,x2` pour la vibrolame neutralisée avec Acéré absent, monté puis retiré. Le descriptif UTI rend lisibles les deux plages du mod sous forme de texte fixe. Le champ natif reste calculé à partir de `baseitems.2da` et aucun rafraîchissement dynamique du descriptif lors d’un montage n’a été établi. L’audit porte sur les écrans existants. [Rapport d’affichage et de montage](../../Patch-Binaire/content/critique_affichage_et_impact_aspyr_2026-12-14.md#vibrolame-témoin-et-affichage-de-la-règle-du-mod)

## Essai du paquet partiel

Sur autorisation du 14 décembre, le paquet sous `%TEMP%/k2d20-critiques-2026-12-14/partiel-lignes-tierces/paquet-test` a été exécuté en FR et EN sur TSLRCM standard et sur TSLRCM avec lignes préexistantes. Les quatre exécutions de TSLPatcher se sont terminées sans avertissement ni erreur. Par installation, le vérificateur a comparé 216 descriptifs d’améliorations dans chacun des deux slots FR et EN, 224 descriptifs d’armes avec plage renseignée et 440 UTI. Les propriétés, y compris les sous-types relocalisés et Acéré sur `u_m_edge_03`, concordent. Les deux lignes de la vibrolame sont présentes une fois dans chaque slot et son descriptif est identique au modèle livré.

Les 49 menaces natives sont restées actives dans les quatre installations. La variante expérimentale a été lue à part et ses 49 seules différences portent sur `critthreat`. Les 3 628 empreintes hors destination d’essai concordent.

Sur TSLRCM standard, Ataru occupe la ligne 300. Sur les copies enrichies, les 20 bases ajoutées se déplacent et leurs UTI pointent vers les bonnes lignes. L’entrée Ataru se déplace vers 305. Son `spelldesc` est relocalisé, mais la configuration EN utilise le texte FR et les 28 NCS contrôlés conservent la référence locale 300. Le test partiel couvre le contenu installé. La migration d’Ataru en jeu et le jet général restent en attente.

Les dossiers `partiel-lignes-tierces` et `partiel-tslrcm` contiennent les `installlog-fr.txt`, `installlog-en.txt` et les rapports `verification-fr.log` et `verification-en.log`. Les contrôles utilisent `--partial` et le snapshot `partiel-lignes-tierces/source-test`. Les copies enrichies ajoutent `--require-relocation`. La comparaison isolée figure dans `verification-table-isolee.log` au niveau supérieur.

## Candidat Feedback et Ataru

Le paquet `%TEMP%/k2d20-critiques-2026-12-14/candidat-feedback-ataru/paquet-test` utilise le build d’usage figé dans `source-test`. TSLPatcher a terminé sans avertissement ni erreur sur les quatre copies standard et enrichies, chacune en FR et EN. Les copies enrichies partent de trois lignes tierces dans `baseitems.2da`, cinq dans `spells.2da` et neuf chaînes dans `dialog.tlk`.

- Les deux wrappers de dégâts contiennent chacun les 13 StrRefs Feedback résolus dans le TLK installé. En FR, TSLPatcher réutilise le StrRef vanilla 41858 pour `Duel`. En EN, il utilise 136801 sur la copie standard et 136810 sur la copie enrichie. Vérifier le TLK complet depuis les `CONSTI` des wrappers. Les 13 textes par langue sont au même rang dans les deux TLK d’ajout. La traduction validée d’Ataru est résolue dans le TLK EN. [Livraison de Traducteur-EN](../../Traducteur-EN/content/critiques_feedback_ataru_en.md)
- Les 28 NCS du graphe d’Ataru et le NCS du message du scanner ont été recompilés à l’installation. Dans les deux copies enrichies, l’entrée Ataru et ses 15 consommateurs effectifs passent à 305. Les 13 autres scripts recompilés n’émettent aucune référence à Ataru. Une recompilation séparée avec les valeurs résolues reproduit à l’octet près les 29 NCS de chacune des quatre copies. Les journaux du patcher montrent leur compilation.
- Par configuration, le relevé couvre 49 profils natifs, 224 descriptifs d’armes, les deux slots des 216 améliorations et 440 UTI. Les 20 bases déplacées sur les copies enrichies conservent leurs plages et leurs associations aux UTI. Le helper scripté de plage emploie les mêmes index après fusion. Les 49 menaces natives demeurent actives.
- Sur ce premier paquet enrichi, le noyau gardait `OV_SP_SCAN=287`, devenu Festin de mort, et le projectile de tourelle gardait 295, devenu la Balise. Le StrRef du message du scanner était déjà correct. Ces deux consommateurs ont été corrigés dans le paquet suivant.
- Intégrité hors test. Les 3 642 empreintes contrôlées pendant les installations concordent.

### Contrôle distinct des artefacts publics

Après correction de la lecture des liens entre chevrons dans `verify_coherence.py`, le contrôle de publication donne 51 réussites et trois échecs. Les guides PDF complets FR et EN sont antérieurs à leurs sources Markdown et l’archive v1.3 contient une autre version du Mémento Builds FR. Ce contrôle lit les artefacts publics. Les quatre résultats TSLPatcher ci-dessus concernent le candidat temporaire.

Le pilote `preparer-candidat.py` se trouve sous `%TEMP%/k2d20-critiques-2026-12-14`. Il assemble le paquet et prépare les quatre copies avec `PYTHONPATH=tools`, puis chaque copie s’installe avec `tslpatcher-natif.py fr` ou `tslpatcher-natif.py en`. Le vérificateur de ce candidat prend `--partial --candidate --build CHEMIN/source-test` et `--require-relocation` pour les copies enrichies. Les rapports et journaux sont dans `standard/` et `enrichi/`. Le contrôle `preparer-candidat.py candidat-feedback-ataru --verify-protected` relit les empreintes.

### Bindings des wrappers de dégâts

Sur les quatre copies actives, les deux wrappers pointent chacun vers les 13 textes attendus dans le TLK de la langue installée. Les rapports `verification-bindings-fr.log` et `verification-bindings-en.log` établissent aussi les cinq bindings du chemin de dégâts à partir du noyau résolu et recompilé à l’identique. Ataru pointe sur 300 en standard et sur 305 après ajout des cinq lignes tierces dans `spells.2da`. Duel I–III pointent sur 251–253 et Tir Assassin III sur 280 dans `feat.2da` dans ces scénarios. Le seuil de Tir Assassin III exclut les faces de Duel.

Le candidat conserve ses 49 plages critiques natives. Le résolveur v2 de Mod-Moteur et les wrappers de diagnostic restent dans leur banc isolé. Le paquet actuel utilise les inclusions du build d’usage pour les deux wrappers Feedback. [Contrat du résolveur v2](../../Mod-Moteur/content/contrat_resolution_critiques_v2.md)

### Relocalisation du scanner et du projectile de tourelle

Le paquet `%TEMP%/k2d20-critiques-2026-12-14/candidat-feedback-ataru-pouvoirs/paquet-test` utilise les clés existantes `FORCE_POWER_TACTICAL_SCAN` et `OV_TURRET_BOLT` de `spell_ids.json`. Le générateur traduit leurs valeurs locales en jetons `2DAMEMORY` de `spells.2da` dans les inclusions, traitées avant leurs consommateurs. Le correctif se limite au générateur d’assemblage.

| Consommateur réellement installé | Copies standard FR et EN | Copies enrichies FR et EN |
|---|---:|---:|
| `k_def_heartbt01.ncs` et `GrantSpell` du scanner avec `impactscript=ov_scan_use` | 287 | 292 |
| `ov_drd_u4.ncs` et `ActionCastFakeSpellAtObject` avec `projmodel=w_laserfire_r` | 295 | 300 |
| Ataru dans les scripts recompilés | 300 | 305 |

Contrôle clos pour `candidat-feedback-ataru-pouvoirs`. Les quatre journaux TSLPatcher (`standard/installlog-fr.txt`, `standard/installlog-en.txt`, `enrichi/installlog-fr.txt` et `enrichi/installlog-en.txt`) donnent chacun 77 compilations sans avertissement ni erreur. Une recompilation indépendante reproduit les 77 NCS installés dans chaque copie. Les deux wrappers résolvent chacun leurs 13 libellés Feedback. Les 49 profils conservent leurs plages critiques natives et les 20 bases déplacées gardent leurs associations aux UTI. Le vérificateur reproduit les deux échecs sur l’ancien paquet enrichi, dans `regression-ancien-paquet-en.log`. Les quatre relevés sémantiques `verification-fr.log` et `verification-en.log` se trouvent dans `standard/` et `enrichi/`. Les 3 642 empreintes contrôlées hors test concordent.

### Archive de contrôle du build d’usage

Le pilote `controle_candidat.py` a assemblé le paquet FR/EN déjà testé dans `candidat-feedback-ataru-pouvoirs/paquet-test`. Il a copié les sources Markdown du checkout avec leurs dates, régénéré les quatre PDF via Chrome et appelé `build_release_zip()` dans `%TEMP%/k2d20-critiques-2026-12-14/controle-usage-feedback-ataru-pouvoirs-mlperxss`. L’archive `archive/KotOR2_D20_Overhaul_v1.3.zip` contient 1 268 fichiers, dont l’utilitaire compagnon et les quatre PDF. Le pilote a vérifié le CRC et le contenu de chaque entrée. Les données du patcher correspondent octet pour octet au paquet d’usage et les quatre tables installées conservent les 49 plages critiques natives. Le banc à seuil 21 est exclu. Empreinte SHA-256 du ZIP `40602eaa7d05821d4d7aeb8e931d2b4d8c9d2f1d13ebf235e598dff289ef5c6c`.

Du dépôt, la commande ci-dessous rejoue le contrôle. Le pilote appelle `verify_coherence.main()` avec les PDF et le ZIP temporaires, le paquet testé et son instantané d’`Override`. Le contrôle des liens utilise le checkout après comparaison octet pour octet des Markdown copiés. Le journal `verification.log` indique **54 réussites, 0 échec**. Un contrôle séparé des artefacts publics donne toujours **51 réussites, 3 échecs** pour les deux guides complets et le Mémento FR de l’archive. Les 2 262 empreintes relevées dans `docs/`, `installer/` et `dist/` concordent avant et après essai.

```powershell
$controle = Join-Path $env:TEMP 'k2d20-critiques-2026-12-14\controle-usage-feedback-ataru-pouvoirs-mlperxss'
.\.venv\Scripts\python.exe -B (Join-Path $controle 'controle_candidat.py')
.\.venv\Scripts\python.exe -B tools\verify_coherence.py
```

Le Guide FR rendu compte 36 pages. La page 11 nomme Mira et Hanharr dans le passage vanilla et dans l’octroi gratuit de l’Esquive Totale au niveau 6 d’Éclaireur. La page 20 confirme cet octroi dans le tableau d’accès aux dons. Le Mémento FR compte six pages et reprend les deux noms et le niveau en page 3. Dans ce premier assemblage, le guide EN et le Mémento EN citaient uniquement Mira pour cet octroi. La livraison suivante corrige les cinq passages anglais.

### Festin de mort et Cicatrice de Force

Le paquet `%TEMP%/k2d20-critiques-2026-12-14/candidat-feedback-ataru-cicatrice/paquet-test` résout les jetons par les libellés des lignes de `spells.2da`. Les versions standard FR/EN conservent Festin de mort à 282 et Cicatrice I–III à 283–285. Avec cinq lignes tierces, ces pouvoirs passent respectivement à 287 et 288–290. Les octrois de Cicatrice dans `ov_inc_core`, la lecture de l’effet Festin de mort et les branches de chaque pouvoir dans `ov_inc_powers` utilisent les lignes relocalisées. Le vérificateur recompile `k_sp1_generic.ncs` et les autres consommateurs et reproduit les 77 NCS par copie. Les 13 textes Feedback de chaque wrapper, Ataru et les 49 profils passent aussi.

Les quatre installations TSLPatcher se terminent sans avertissement ni erreur. Le rapport sémantique des deux copies enrichies relève un écart distinct dans `spells.2da`. Le prérequis simple du rang II pointe vers le rang I à 288. Le champ composé du rang III reste `283_284` alors que les rangs actifs demandent `288_289`. Les deux rapports standard passent.

Dans les copies séparées de `%TEMP%/k2d20-critiques-2026-12-14/preuve-composition-2da`, `2DAMEMORY23_2DAMEMORY24` déclenche le repli du patcher et installe `104`. La forme avec des jetons entre dièses reste une chaîne littérale. Il faut un contrat de prérequis direct unique pour le rang III, par exemple le rang II si Mod-Moteur valide la chaîne, ou une composition explicite prise en charge par l’installateur. [Syntaxe 2DA de TSLPatcher](https://github.com/OpenKotOR/PyKotor/wiki/TSLPatcher%27s-Official-Readme#33-2da-files)

### Reprise du candidat Cicatrice et des PDF

La recompilation indépendante reproduit de nouveau les 77 NCS de chacune des quatre copies. Les 13 libellés de chaque wrapper, Ataru, le scanner, la tourelle et les 49 profils passent. Festin de mort et Cicatrice I–III suivent leurs libellés dans les quatre scénarios.

| Copies | Festin de mort | Cicatrice I–III | Prérequis de III | Résultat |
|---|---:|---|---|---|
| Standard FR et EN | 282 | 283–285 | `283_284` | Conforme |
| Enrichies FR et EN | 287 | 288–290 | `283_284` au lieu de `288_289` | Bloquées sur ce seul champ |

Le paquet conserve l’exigence des rangs I et II. Selon l’analyse de Mod-Moteur, le rang II seul donnerait accès à III dans une sauvegarde atypique possédant uniquement II avant l’octroi automatique. La preuve dans `preuve-post-fusion/spells-fr.2da` et `spells-en.2da` applique le composé relocalisé après fusion sur deux exemplaires séparés. Après sérialisation, seule la cellule `prerequisites` de la ligne 290 passe à `288_289`. La preuve couvre les données. Le raccordement au processus d’installation, l’affichage et la reprise de sauvegarde restent à valider.

Les quatre PDF ont été régénérés avec les sources corrigées de Traducteur-EN. Le texte extrait du ZIP confirme les cinq passages EN de l’Esquive Totale au niveau 6 d’Éclaireur pour Mira et Hanharr. Le Guide EN contient deux occurrences page 10 et une page 18. Le Mémento EN, toujours sur six pages, les reprend pages 1 et 3. Les passages FR sont confirmés pages 11 et 20 du Guide et page 3 du Mémento.

L’archive `hors-publication/KotOR2_D20_Overhaul_v1.3_CONTROLE_CICATRICE_HORS_PUBLICATION.zip` porte la mention hors publication dans son nom et son `README.txt`. Elle contient les 1 268 fichiers contrôlés, dont le paquet d’usage Cicatrice figé et l’utilitaire compagnon. SHA-256 `282a2c90b93b17271cc6ddeb43a0d7b66b88c1d61f1a4b0c90437cc524bafbbe`. La porte de cohérence donne **54 réussites, 0 échec** pour les PDF et l’assemblage. Le contrôle sémantique du rang III reste bloquant sur les copies enrichies. Les 2 262 empreintes relevées dans `docs/`, `installer/` et `dist/` concordent avant et après essai.

Après la livraison des Markdown EN, le contrôle distinct des artefacts publics donne **50 réussites, 4 échecs**. Le Mémento EN est désormais antérieur à sa source, en plus des deux guides complets et de la divergence du Mémento FR dans le ZIP public.

```powershell
$controle = Join-Path $env:TEMP 'k2d20-critiques-2026-12-14\controle-cicatrice-hors-publication-znavj6h8'
.\.venv\Scripts\python.exe -B (Join-Path $controle 'controle_cicatrice.py')
```

Le pilote conserve le détail sous `verification.log` et dans les quatre `verification-<scenario>-<langue>.log` du même dossier temporaire.

### Validation de la recomposition de Mod-Moteur

Mod-Moteur confirme le contre-exemple avec le convertisseur Utilitaire et un aller-retour du GFF en mémoire. Sur Gardien 15 et Maître d’armes 11, Cicatrice II préexiste hors historique, I est absent et III figure dans l’historique au niveau 26. Le composé I et II laisse III en attente et conserve II seul. Le prérequis II seul conserve II et III. Le build source conserve donc le composé.

Distribution a rejoué le [recomposeur de Mod-Moteur](../../Mod-Moteur/content/recomposer_prerequis_cicatrice.py) à partir des quatre tables de référence et a exécuté le vérificateur complet sur des copies indépendantes. Les deux sorties standard conservent `283_284` et sont identiques octet pour octet aux entrées. Les deux sorties enrichies sont identiques à la livraison de Mod-Moteur et à la preuve Distribution antérieure. La seule différence de données est `prerequisites` de la ligne 290, de `283_284` à `288_289`. Un second passage produit les mêmes octets. Les quatre vérifications passent, chacune avec 77 NCS identiques, les 13 StrRefs par wrapper et les 49 profils natifs.

Les deux essais TSLPatcher classique sur tables enrichies donnent toujours `104` pour le jeton composé brut et la chaîne littérale pour les jetons encadrés de dièses. Le recomposeur rejette proprement ces deux valeurs, sans produire de table en sortie. Il prend en entrée la table issue du paquet d’usage, qui contient le composé original valide avant relocalisation.

Les journaux et la commande de reprise sont dans `%TEMP%/k2d20-critiques-2026-12-14/validation-distribution-cicatrice-zchtqm7r`. Les empreintes des tables et ressources de référence concordent avant et après. L’intégration du recomposeur au parcours d’installation et les contrôles d’affichage et de sauvegarde en jeu restent à vérifier.

```powershell
$racine = Join-Path $env:TEMP 'k2d20-critiques-2026-12-14'
$pilote = Join-Path $racine 'validation-distribution-cicatrice-zchtqm7r\verifier_recomposition.py'
$essai = Join-Path $racine ('validation-distribution-cicatrice-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $essai | Out-Null
Copy-Item -LiteralPath $pilote -Destination $essai
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -B (Join-Path $essai 'verifier_recomposition.py')
```

### Finaliseur intégré au parcours d’installation

`build_installer.py` assemble le lanceur Windows `INSTALL.exe`, le TSLPatcher d’origine sous `TSLPatcher.exe` et la table du build empaqueté sous `tslpatchdata/build-spells.2da`. Le TSLPatcher lit sa table de référence habituelle et conserve la règle composée dans la configuration. Après la fermeture du patcher, le lanceur exige le journal neuf d’une installation réussie et recoupe les chemins de `dialog.tlk` et de la table fusionnée. Il appelle ensuite le recomposeur de Mod-Moteur et remplace la table par renommage atomique si les octets changent. Une annulation avec un ancien journal de réussite affiche un état incomplet et conserve cet ancien journal sans le réutiliser.

Le parcours complet a été exécuté depuis `INSTALL.exe` sur quatre copies individuelles TSLRCM. Les quatre journaux TSLPatcher comptent 77 compilations sans erreur ni avertissement. La recompilation indépendante donne 77 NCS identiques sur chaque copie et les autres contrôles Distribution passent, dont les 13 StrRefs Feedback par wrapper et les 49 profils natifs. Les tables copiées juste avant la fermeture du patcher et les tables finales concordent octet pour octet en standard FR/EN. En enrichi FR/EN, le seul changement de données est `prerequisites` à la ligne 290, de `283_284` à `288_289`. La description TLK d’Esquive Totale mentionne Mira et Hanharr au niveau 6 dans les quatre installations.

Le candidat est assemblé sous `%TEMP%/k2d20-critiques-2026-12-14/validation-installateur-cicatrice-50e73b0m`. L’archive `hors-publication/KotOR2_D20_Overhaul_v1.3_CONTROLE_CICATRICE_FINALISEUR.zip` contient les 1 270 fichiers contrôlés et passe les **54 contrôles de cohérence**. Son SHA-256 est `1f0cec213a431bcda8d77c51c4ee5a6c89ed171181f6e3171d158575b95dc9b6`. Les 2 262 empreintes relevées dans `docs/`, `installer/` et `dist/` concordent et le banc au seuil 21 est exclu.

Les scripts temporaires `assembler.py`, `preparer-copies.py`, `standard/lancer-test.py`, `enrichi/lancer-test.py` et `verifier-et-archiver.py` documentent le parcours. Les journaux d’exécution, de validation et d’archive sont conservés dans le même dossier. PyInstaller est utilisé au build du lanceur Windows x64. Les manifestes des deux exécutables exigent l’élévation. L’automate des copies lance avec `RunAsInvoker`, de sorte que l’interaction avec l’invite UAC reste à vérifier manuellement, comme l’affichage des trois rangs et la reprise de sauvegarde en jeu.

### Traçabilité du TLK anglais du candidat final

Le dossier d’essai initial `candidat-cicatrice-finaliseur-0ebg2z21` contient le TLK de 05 h 05, avec Mira seule. Le paquet final assemblé à 05 h 30 se trouve dans `validation-installateur-cicatrice-50e73b0m/paquet-test`. Une nouvelle exécution en mémoire de `build_append_tlks_and_map` avec le CSV EN corrigé et le build figé reproduit octet pour octet les deux TLK du paquet final. Les 438 positions sont conservées dans chaque langue. Le seul changement de contenu est l’index EN 1, lié au StrRef source 136330 par `StrRef1`. Les deux fichiers `changes_*.ini` sont identiques aux versions de l’essai initial, dont `description=StrRef1` dans `[feat_mod_evasion_125]`.

La lecture du TLK réellement installé depuis la description d’`EVASION` dans `feat.2da` retrouve le texte assaini complet du CSV, dont « Scout lvl 6 (Mira, Hanharr) », aux StrRefs EN 136376 en standard et 136385 en enrichi. Ces deux StrRefs sont identiques à ceux des premières poses. Sur les `dialog.tlk` installés, seule l’entrée correspondante a changé dans chaque scénario. L’empreinte SHA-256 du TLK anglais est `12e2a0462b5af593961505ab455622d92974c39ae8d5a503f16d12878dae7175`.

Le ZIP final contient ce TLK exact et les PDF EN corrigés. Le texte extrait du ZIP confirme les cinq passages du Guide EN (p. 10 et 18) et du Mémento EN (p. 1 et 3). Le pilote `audit-tlk-en.py` et le journal `audit-tlk-en.log` se trouvent dans `validation-installateur-cicatrice-50e73b0m`.

### Préparation du contrôle du seuil 21 dans le build d’usage

L’autorisation porte sur les armes du build d’usage, hors mains nues. L’annonce de Mod-Moteur déclenche l’assemblage. Le pilote temporaire prend un instantané de la livraison d’usage, vérifie les zéros par libellé et assemble sous `%TEMP%`. Il prépare ensuite quatre copies TSLRCM FR/EN standard et enrichies, les installe via `INSTALL.exe` et appelle le vérificateur en mode candidat avec le témoin natif antérieur. Les copies enrichies gardent les trois lignes tierces de `baseitems.2da`, les cinq de `spells.2da` et les neuf chaînes TLK ajoutées.

Le vérificateur compare le `critthreat` du build et de la pose par libellé. Le relevé physique couvre les 49 profils du catalogue v1 et les trois bases d’armes de créature `Creature_Item_Slash`, `Creature_Item_Pierce` et `Creature_Weapon_Sl_Prc`. Le témoin antérieur contrôle aussi les lignes hors lot, y compris `Gauntlets`. Les mains nues constituent un cas moteur distinct. Le contrôle 1M suit les jumeaux de `gamorrean_swap_map.json` et le `BaseItem` effectivement installé. Chaque recette d’arme couverte est vérifiée dans `itemcreate.2da` et `itemcreatemira.2da` avec son UTI. Le contrôle maintient les prérequis d’arme et de Cicatrice, les pouvoirs relocalisés et les StrRefs de Feedback, d’Ataru et d’Esquive Totale. Les plages descriptives et les propriétés GFF sont relues dans les fichiers installés.

Le protocole renforcé passe sur les quatre poses témoins à menace native, avec 72 UTI 1M et 33 recettes par établi contrôlés par pose. En mode seuil 21, le témoin enrichi EN génère exactement 104 écarts de `critthreat`, soit 52 libellés source et 52 installés. Une prélecture du build en cours retrouve 52 cellules à zéro et `Gauntlets` inchangé. Le signal de livraison précède l’assemblage. L’affichage de la fiche, le jet général et l’exception moteur des mains nues demandent des constats en jeu séparés.

Le pilote `preparer-candidat-seuil21.py` et les journaux témoins se trouvent dans `%TEMP%/k2d20-critiques-2026-12-14/validation-seuil21-preparation-ukep_1pa`. Le pilote propose une vérification d’entrée seule via `--preflight`.

### Pose du build d’usage au seuil 21

**Statut du lot.** Le premier build à 52 lignes est conservé comme témoin d’installation de la table. Le contrôle fonctionnel final et l’assemblage final sont suspendus jusqu’au relevé de l’utilisateur ou à la livraison de Mod-Moteur réintégrant les anciens déclenchements et leurs réactions d’impact.

Après l’annonce de Mod-Moteur, le pilote a figé le build d’usage et assemblé `%TEMP%/k2d20-critiques-2026-12-14/candidat-usage-seuil21-c2ppisxw/paquet-test`. Sur les 124 lignes source, le seuil est la seule cellule qui change et le passage à `critthreat=0` concerne exactement 52 libellés, dont les trois bases d’armes de créature. Les quatre installations via `INSTALL.exe` donnent les 52 zéros attendus et conservent la ligne `Gauntlets`. Les copies enrichies relocalisent 20 bases du catalogue. Chaque pose contrôle 72 UTI 1M et 33 recettes d’armes à chacun des deux établis, avec leurs UTI réellement installés.

| Contrôle | Standard FR et EN | Enrichi FR et EN |
|---|---|---|
| Menaces natives | 52 zéros par libellé | 52 zéros par libellé |
| Ataru, scanner, projectile de tourelle, Festin de mort | 300, 287, 295, 282 | 305, 292, 300, 287 |
| Cicatrice I–III | 283–285 | 288–290 |
| Prérequis composé de Cicatrice III | `283_284` | `288_289` |
| NCS issus de la recompilation indépendante | 77 identiques par copie | 77 identiques par copie |

Les quatre poses ont réussi sans avertissement ni erreur. Les 13 textes Feedback et la description active d’Esquive Totale sont vérifiés dans chaque TLK installé. Les deux wrappers `k_def_damage01.ncs` et `k_hen_damage01.ncs` suspendent les anciens jets d’arme et leurs réactions d’impact. Ils ne chargent plus les 13 StrRefs et le contrôle de leur source confirme le renvoi du Dôme. Le message du scanner conserve son StrRef effectif. Les deux relevés `audit-source-seuil21.log` et `bilan-poses-seuil21.log` se trouvent avec le paquet, et les journaux de pose et de recompilation sont dans `standard/` et `enrichi/`. Les 2 262 empreintes relevées dans `docs/`, `installer/` et `dist/` concordent avant et après essai.

Ces résultats portent sur les ressources posées. La ligne native `21–20` en fiche, le jet critique général et les replis du moteur à 20 restent des critères en jeu distincts. [Livraison et limites de Mod-Moteur](../../Mod-Moteur/content/neutralisation_critiques_build_2026-12-14.md)

### Paquet de test avec réactions d’impact restaurées

L’autorisation de test ouvre un nouvel assemblage temporaire. L’instantané est celui du build compilé à 06 h 01 locale et annoncé par Mod-Moteur avec 344 contrôles réussis. La copie a débuté à 06 h 05 min 34 s, heure locale. Les sources, binaires du build, CSV, références de TSLPatcher, assembleur d’origine et vérificateur ont été copiés dans `entrees/`. Le manifeste `manifeste-entrees.json` consigne la sélection locale et les empreintes des fichiers. Les empreintes des entrées des jeux jetables sont relevées dans `manifeste-fixtures.json` avant la pose.

Le premier assemblage bloquait sur la compilation de `k_sp1_generic`. Le compilateur lancé directement reproduisait les déclarations en double provenant de deux chemins vers `ov_inc_core`. L’assembleur retire les inclusions redondantes dans les copies de `ov_inc_powers.nss`, `k_trp_generic.nss`, `k_sup_grenade.nss` et `k_sup_healing.nss` destinées au patcher. Aux index locaux du build, la recompilation de `k_sp1_generic`, `k_trp_generic`, `k_sup_grenade` et `k_sup_healing` produit les NCS livrés octet pour octet. Les 98 sources du témoin précédent sont inchangées par cette normalisation. Le paquet de test corrigé se trouve dans `%TEMP%/k2d20-critiques-2026-12-14/validation-procs-restaures-52axyrd5/correction-assemblage/paquet-test`.

Le paquet reprend les nouvelles sources de `k_sp1_generic` et de `k_trp_generic` dans `CompileList`. Le relevé du build signale la restauration des procs historiques et des réactions d’impact, avec des gardes sur les effets de script instrumentés et la réentrée. Le contrôle Distribution porte sur ces ressources compilées et leurs références installées. L’attribution exacte de la frappe, les voies résiduelles, la fiche et le jet critique général restent des critères en jeu. [Contrat livré par Mod-Moteur](../../Mod-Moteur/content/neutralisation_critiques_build_2026-12-14.md)

Les quatre poses du paquet corrigé réussissent. TSLPatcher compile 77 scripts sans erreur ni avertissement dans chaque copie. La recompilation indépendante reproduit chacun des 77 NCS, dont `k_sp1_generic.ncs` et `k_trp_generic.ncs`. Dans les copies standard, ces deux fichiers concordent aussi directement avec le build figé. Les copies enrichies utilisent les versions recompilées avec les références résolues. Chaque wrapper `k_def_damage01.ncs` et `k_hen_damage01.ncs` contient les 13 StrRefs du TLK actif de sa langue et six appels au d20.

| Contrôle | Standard FR et EN | Enrichi FR et EN |
|---|---|---|
| Menaces natives et gants | 52 zéros, `Gauntlets` inchangé | 52 zéros, `Gauntlets` inchangé |
| Ataru, scanner, projectile de tourelle, Festin de mort | 300, 287, 295, 282 | 305, 292, 300, 287 |
| Prérequis composé de Cicatrice III | `283_284` | `288_289` |
| UTI 1M et recettes par établi | 72 et 33 | 72 et 33 |

Les 2 044 empreintes des entrées figées, les 1 264 fichiers du paquet et les 2 262 empreintes relevées dans `docs/`, `installer/` et `dist/` concordent avant et après essai. Les journaux du paquet corrigé se trouvent dans `correction-assemblage/standard/` et `correction-assemblage/enrichi/`. Le récapitulatif `bilan-procs.log`, les contrôles de compilation dans `preuve-inclusions/` et le manifeste `correction-assemblage/manifeste-paquet.json` sont conservés dans le même dossier temporaire.

### Apprentissage d’Ataru par Bao-Dur et Mira

L’instantané de 06 h 24 min 48 s reprend le build avec les deux scripts d’apprentissage compilés à 06 h 10. Les sources et dépendances figées sont dans `%TEMP%/k2d20-critiques-2026-12-14/validation-ataru-compagnons-ue6tr7_e/entrees`. Le paquet de test se trouve dans `paquet-test/` du même dossier. Les 644 cas d’octroi et l’ID 401 relèvent du banc de Mod-Moteur. Le présent contrôle lit les ressources installées sur les quatre copies. [Banc de Mod-Moteur](../../Mod-Moteur/content/essai_garde_naturel_ataru_2026-12-14.md)

TSLPatcher recompile les deux scripts après fusion de `spells.2da`. Le lanceur confirme leur compilation et remplace le membre `a_baolearn.ncs` s’il est présent dans le `003ebo.mod` installé. Il classe le module original dans `backup/` et remplace l’archive atomiquement. Les quatre jeux jetables ont reçu une copie du même module témoin, lu dans l’installation Steam. Chaque module final conserve les 313 autres membres octet pour octet et les métadonnées relues de l’archive. Le membre remplacé est identique au NCS relocalisé de l’Override. L’ancien module sauvegardé est identique au témoin.

| Poses | Bao-Dur dans `Modules/003ebo.mod:a_baolearn.ncs` | Mira dans `Override/a_mirfight.ncs` |
|---|---:|---:|
| Standard FR et EN | 300 | 300 |
| Enrichies FR et EN | 305 | 305 |

Le vérificateur cible le bloc d’octroi des deux NCS. Dans chaque cas, les deux références à l’Ataru scripté suivent l’ID effectif de `spells.2da` et les références à 261 reconnaissent toujours la forme historique. Les 79 NCS de chaque installation concordent avec leur recompilation indépendante. Les 52 zéros, les 13 StrRefs Feedback par wrapper et le prérequis composé de Cicatrice III passent également. Les preuves binaires et les empreintes des membres se trouvent dans `bilan-ataru-compagnons.log`. Les autres corrections de scénario, la première frappe après chargement et le jet critique général restent ouverts. Ce paquet sert au contrôle d’installation temporaire.

### Paquet de test de la passe de provenance

Le relevé figé de Mod-Moteur annonce 359 contrôles pour le build qui ajoute la provenance des grenades et des dégâts directs de droïdes. Il a été copié à 06 h 47 min 55 s dans `%TEMP%/k2d20-critiques-2026-12-14/validation-provenance-2635lgd_`. L’instantané de 06 h 24 a conservé ses 2 048 empreintes. Le nouveau paquet se trouve dans `paquet-test/` de ce dossier. [Livraison de Mod-Moteur](../../Mod-Moteur/content/neutralisation_critiques_build_2026-12-14.md#provenance-des-dégâts-de-script)

Le premier essai échoue sur 25 scripts utilisant `ov_inc_core` dans chacune des quatre poses. Avec les chemins absolus transmis par TSLPatcher, `nwnnsscomp` relit `ov_inc_damage` via l’inclusion directe puis via `ov_inc_droids` et signale les doubles déclarations `OV_BOOL_CRIT_COPY` et `OV_BOOL_NON_WEAPON_DAMAGE`. Le précontrôle initial avec des chemins relatifs avait réussi. Le lanceur a bloqué la finalisation et les journaux du premier essai sont conservés dans `essai-initial/`.

`tools/build_installer.py` retire l’inclusion directe redondante de la copie empaquetée d’`ov_inc_core`. `ov_inc_damage.nss` est embarqué à l’identique. `k_sup_grenade` l’atteint via `k_inc_force`, `ov_inc_core` et `ov_inc_droids`. `ov_u_gren` y accède via `ov_inc_core` et `ov_inc_droids`. `ov_drd_u4` y accède via `ov_inc_droids`. Le précontrôle corrigé recompile les 79 scripts avec des chemins absolus aux ID locaux et retrouve les NCS livrés octet pour octet.

| Pose TSLRCM | NCS recompilés et vérifiés | Projectile dans `Override/ov_drd_u4.ncs` | Ataru dans `Modules/003ebo.mod:a_baolearn.ncs` et `Override/a_mirfight.ncs` | `critthreat=0` |
|---|---:|---:|---:|---:|
| FR standard | 79 | 295 | 300 | 52 |
| EN standard | 79 | 295 | 300 | 52 |
| FR enrichie | 79 | 300 | 305 | 52 |
| EN enrichie | 79 | 300 | 305 | 52 |

Les quatre journaux TSLPatcher se terminent sans avertissement ni erreur. Les 79 NCS installés par pose concordent avec leur recompilation indépendante aux ID fusionnés, dont `k_sup_grenade`, `ov_u_gren` et les consommateurs de la chaîne droïdes. Le NCS de la tourelle transmet l’ID indiqué dans le tableau à `ActionCastFakeSpellAtObject`. Dans `003ebo.mod`, le membre de Bao-Dur concorde avec le NCS relocalisé de l’Override, les 313 autres membres restent identiques et la sauvegarde du module est conforme au témoin. Les 52 zéros sont vérifiés par libellé et la ligne `Gauntlets` garde sa valeur d’origine. Les 13 StrRefs de chaque wrapper, le scanner, Festin de mort, Cicatrice I–III et le prérequis composé, les 49 profils, les UTI 1M et les deux tables de recettes passent également.

Depuis la racine du dépôt, les pilotes exécutés avec `.\.venv\Scripts\python.exe -B -u` sont `assembler-et-precontroler.py`, `assembler-et-verifier.py --reuse-package`, `audit-provenance.py` (avec le chemin du dossier d’essai) et `audit-ataru-compagnons.py`, dans le dossier temporaire du paquet. Les journaux détaillés sont dans `standard/` et `enrichi/`, avec les récapitulatifs `bilan-provenance.log` et `bilan-ataru-compagnons.log`. Les 2 049 entrées figées de cet essai, les 2 262 empreintes relevées dans `docs/`, `installer/` et `dist/` et les quatre exécutables de jeu copiés concordent. Steam est resté intact.

Le paquet reste réservé au contrôle d’installation. L’attribution des dégâts en jeu, les voies résiduelles et le raccordement du jet critique général restent ouverts.

## Préparation

Pour l’essai de neutralisation générale, attendre le signal d’intégration de Mod-Moteur ou d’Organisateur. Relever alors la liste des types et objets couverts, le contrat des plages et multiplicateurs établi avant neutralisation, les scripts compilés et les sources éditoriales FR et EN. Le build Ataru et Duel à 330 contrôles est antérieur à la refonte générale.

Assembler un paquet sous `%TEMP%` avec `build_installer.build_installer()`, après redirection de `INSTALLER_DIR` et de `TSL_DATA_DIR`. Le précédent lanceur TSLPatcher de test est sous `%TEMP%/k2d20-distribution-4cec1f39`. Utiliser une copie TSLRCM par langue et par scénario. Conserver les journaux, les tables et les empreintes des fichiers avant et après. Les sauvegardes de jeu éventuellement utilisées sont des copies.

Le pilote `%TEMP%/k2d20-critiques-2026-12-14/preparer.py` prépare les deux copies et ajoute trois lignes tierces dans `baseitems.2da` et cinq dans `spells.2da`. Il conserve ces tables initiales. Le vérificateur archivé contrôle la préservation des lignes tierces, le déplacement de chaque profil ajouté et celui d’Ataru. Les décalages distincts détectent un remappage qui utiliserait la mauvaise table. Le contrat comporte 20 profils ajoutés, dont 17 avec un profil source indiqué par `inherits`.

Depuis le dépôt, passer au pilote un nouveau nom d’exécution, avec `PYTHONPATH=tools`, puis appeler `tslpatcher-natif.py fr` et `tslpatcher-natif.py en` dans le dossier créé. Le vérificateur lit ensuite la destination, le paquet et la langue, avec `--require-relocation` pour ces copies. Rejouer `preparer.py NOM --verify-protected` pour vérifier les empreintes.

## Contrôles sur fichiers installés

| Contrôle | Critère FR et EN |
|---|---|
| Menace native des armes du lot | Dans la table installée, `critthreat` vaut littéralement `0` pour chaque base couverte et ses variantes 1M. La couverture se fait par `label` et par `BaseItem` effectif des UTI, y compris les fabrications. Les dés, la taille et la famille des armes restent cohérents. L’exception acceptée des mains nues est relevée séparément. |
| Données des scripts | Les plages et multiplicateurs utilisés par le script correspondent au contrat avant neutralisation, y compris les variantes. Dans une copie avec des lignes tierces ajoutées à `baseitems.2da` et `spells.2da`, contrôler à la fois les champs GFF et les scripts qui consomment les identifiants relocalisés. Vérifier la présence de chaque ressource du contrat et la compilation réelle des scripts dynamiques. |
| Descriptions | Résoudre `DescIdentified` et les autres champs du lot jusqu’au texte effectivement lu dans la langue active. Comparer les slots embarqués ou les entrées TLK aux textes FR et EN validés. Rechercher les anciennes sections vanilla doublées, `[D20-Overhaul]`, `[Mod D20-Overhaul]`, les jetons non résolus et les retombées FR dans l’installation EN. Inclure les descriptions d’armures, d’armes ou d’améliorations si elles sont livrées par le lot. |
| UTI et recettes | Pour chaque UTI concerné, comparer GFF avant/après en tenant compte des seules modifications prévues et des références relocalisées. Examiner le type, le tag, le modèle, `UpgradeLevel`, les propriétés et leur condition `UpgradeType`. Sur une copie mise à jour, comparer aussi les modèles déjà installés et leurs sauvegardes. Contrôler les UTI pointés par les deux établis et les variantes 1M, dont les six recettes et les 38 paires du lot précédent lorsqu’elles sont touchées. |
| Organisation de l’installation | Vérifier le journal TSLPatcher et les destinations réelles. Comparer les empreintes des fichiers publics et des ressources Steam de référence entre les relevés. |

## Ataru et identifiants relocalisés

La ligne `FORCE_POWER_MOD_ATARU` utilise le nom vanilla `111615`, un nouveau `spelldesc` et `ov_ataru_use`. Contrôler le retrait du sélecteur pour l’action native 261, tout en conservant 261 dans les chemins de lecture et de migration prévus. La ligne ajoutée par `[2DAList]` peut changer d’index. Vérifier sur la copie enrichie que les consommateurs utilisent la valeur résolue, y compris les cinq scripts de dialogue et les scripts qui incluent le cœur des passifs. [Contrat livré par Mod-Moteur](../../Mod-Moteur/content/ataru_duel_2026-12-14.md#contrat-de-distribution)

Le générateur courant alloue déjà un `2DAMEMORY` à la ligne ajoutée de `spells.2da` et remappe le `spelldesc`. Il compile dynamiquement le scan tactique et copie les NCS d’Ataru en l’état. Le build Ataru examiné utilise l’ID 300 dans `ov_inc_core.nss` et dans cinq sources de dialogue. Le graphe d’inclusion courant couvre deux bibliothèques et 28 scripts compilés candidats, dont `ov_ataru_use`. Recalculer ce graphe sur le build intégré. Compiler les sources concernées avec l’identifiant mémorisé par TSLPatcher et exclure leurs NCS statiques de la liste de copie. Les inclusions contenant des jetons doivent être traitées avant leurs consommateurs. [Documentation TSLPatcher, section CompileList](https://github.com/OpenKotOR/PyKotor/wiki/TSLPatcher's-Official-Readme#37-compile-list)

Le `spelldesc` Ataru du build examiné est l’unique entrée pour laquelle le générateur reprend le texte FR dans le TLK EN. Exiger une traduction livrée par la source éditoriale et contrôler la référence résolue dans les deux copies. Les lignes ajoutées de `baseitems.2da` sont déjà remappées dans les UTI par le générateur. Contrôler séparément que la table de plages/multiplicateurs et les scripts enregistrent les mêmes indices effectifs après fusion.

## Contrôles conditionnés par le jeu

Sur des copies de sauvegardes, équiper la même vibrolame, relever la plage affichée sans Acéré, monter l’amélioration, relever la plage, la retirer puis relire l’arme. Ajouter un témoin avec Acéré fixe. Pour la mise à jour du mod, charger une sauvegarde dans laquelle la pièce était déjà montée et comparer les composants, propriétés, charges et restrictions avant/après. Distinguer une description de modèle modifiée et la représentation d’une instance d’arme en sauvegarde.

Consigner l’écran effectivement utilisé pour voir la plage et l’effet d’un montage, ainsi que l’état de la fiche native. Si l’écran ou le champ reste figé, relever ce qui a été observé et ce que le diagnostic moteur établit. Une lecture de TLK, de 2DA ou de GFF prouve la présence des données installées. L’affichage, la conservation de la pièce montée dans une sauvegarde et le comportement de la forme demandent un essai en jeu.
