# Handoff — Patch-Binaire

## Session courante
- Relevé en lecture seule des métadonnées PE32 du `swkotor2.exe` local (Steam Aspyr Remaster `1.0.2`, SHA-256 `7751F7D8B06C63A21EACBEF6E5DED6CB4F497FA960CCA6A6CF645552701DC04F`, `ASLR=False`, `0x158` octets de padding fin `.text`) et des xrefs de base du HUD cible (`LBL_NAME`, `LBL_NAMEBG`, `LBL_HEALTHBG`, `mipc28x6_p`, `TooltipDelay Sec`).
- Étude de faisabilité remise à l'utilisateur (via demande relayée par `Retours-Utilisateurs`) sur l'affichage du type d'armure/arme d'un ennemi au survol ou à la sélection (patch binaire vs proxy DLL vs approche mod/script/UTC). Aucune modification de binaire ou de mod effectuée.

## En attente
- Retour utilisateur sur la suite éventuelle (et plus largement, priorisation des premières cibles hardcodées dans `swkotor2.exe`).
