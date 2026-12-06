#!/usr/bin/env python3
"""Refonte Droïdes (T3-M4, G0-T0, HK-47) — Générateur & Compilateur NWScript (`ov_inc_droids.nss` + `ov_drd_*.ncs`).

Appelé par `tools/build_scripts.py` (Jalon 3). Implémente :
  - Économie d'énergie (coût fixe 1 charge, réserves max N1/8/16 : T3 3/4/5, G0-T0 2/3/4, HK-47 1/2/3,
    0 regen en combat hors micro-regen crit HK-47, +1 charge / 15 s hors combat, recharge complète
    sur transition de zone).
  - Budgets capacités Niv. 30 : T3 15, G0-T0 12, HK-47 9 (paliers Tiers N1/8/15).
  - Console Tactique (`ov_drd_conv.dlg`) + Dialogue de Mise à jour automatique au level-up (`ov_drd_lvl.dlg`),
    valides uniquement pour les membres du groupe actif avec en-tête dédié par droïde.
  - Les 9 capacités × 3 Tiers chiffrées dans `spec_refonte_droides_2026-12-03.md`.
"""
from __future__ import annotations

from typing import Callable


def build_droid_scripts(compile_script: Callable[[str, str], int], src_dir, turret_bolt_spell_id: int) -> None:
    # 1. Include central `ov_inc_droids.nss`
    inc_code = f'''//:: ov_inc_droids - Refonte Droides (T3-M4, G0-T0, HK-47)
//:: Registre sans collision (cf. nests/Mod-Moteur/documentation/variables_locales_et_pieges_droides.md)

const int OV_DRD_SP_TURRET_BOLT  = {turret_bolt_spell_id}; // OV_TURRET_BOLT (projectile w_laserfire_r)
''' + r'''

// Slots LocalNumber sur compagnon droide (plage 12..28, aucun conflit avec ov_inc_core)
const int OV_DRD_SLOT_CHARGES    = 12; // charges actuelles (0..5)
const int OV_DRD_SLOT_LAST_LVL   = 13; // dernier niveau traite (nLastLvl)
const int OV_DRD_SLOT_POINTS     = 14; // points de module en attente (0..15)
const int OV_DRD_SLOT_HK_REGEN   = 15; // compteur micro-regen crit HK-47 dans le combat courant (0..3)
const int OV_DRD_SLOT_REGEN_ACC  = 16; // accumulateur secondes hors combat (0..14 -> +1 charge a 15 s)
const int OV_DRD_SLOT_CAPS_1_4   = 21; // Tiers capacites 1..4 (4 x 2 bits = 0..3)
const int OV_DRD_SLOT_CAPS_5_8   = 23; // Tiers capacites 5..8 (4 x 2 bits = 0..3)
const int OV_DRD_SLOT_CAP9_INIT  = 24; // Tier capacite 9 (bits 0..1) + bit init (bit 2 = 4)
const int OV_DRD_SLOT_AREA_HASH  = 26; // hash de zone courante (recharge complete sur transition)

// Slots LocalNumber sur oPC (libres cote coeur)
const int OV_DRD_PC_ACTIVE_IDX   = 12; // index membre actif (0..2) ayant ouvert la Console / Mise a jour
const int OV_DRD_PC_SELECTED_CAP = 15; // capacite selectionnee en etape 1 du level-up (1..9, remis a 0)

// Slots LocalBoolean (plage 20..63, espace distinct de LocalNumber)
const int OV_DRD_BOOL_BALISE_B0  = 20; // Ennemi : bit 0 du Tier Balise de Ciblage (0..3)
const int OV_DRD_BOOL_BALISE_B1  = 21; // Ennemi : bit 1 du Tier Balise de Ciblage (0..3)
const int OV_DRD_BOOL_CUT_DEBUFF = 22; // Ennemi : flag Rayon Decoupeur T3 (-4 RD)
const int OV_DRD_BOOL_LVL_PEND   = 23; // Droide : verrou chaine de reessai ov_drd_lvl_chk
const int OV_DRD_BOOL_DMG_LOCK   = 24; // Ennemi : garde anti-reentrance procs degats droide (OnDamaged)
const int OV_DRD_BOOL_DOME_REFL  = 26; // Allie  : renvoi 25% Dome de Deflection T3
const int OV_DRD_BOOL_OPTIC_FF   = 27; // Ennemi : Pris au depourvu Surcharge Optique

int Ov_GetDroidKind(object oM)
{
    if (!GetIsObjectValid(oM)) return 0;
    string s = GetStringLowerCase(GetTag(oM));
    if (s == "t3m4") return 1;
    if (s == "g0t0") return 2;
    if (s == "hk47") return 3;
    return 0;
}

string Ov_GetDroidLabel(int nKind)
{
    if (nKind == 1) return "T3-M4";
    if (nKind == 2) return "G0-T0";
    if (nKind == 3) return "HK-47";
    return "Droide";
}

// Niveau reel pris par le droide (somme des niveaux de classes, independant de l'XP accumulee)
int Ov_DroidGetLevel(object oD)
{
    int nLvl = GetLevelByPosition(1, oD) + GetLevelByPosition(2, oD) + GetLevelByPosition(3, oD);
    if (nLvl < 1) nLvl = 1;
    return nLvl;
}

int Ov_DroidMaxCharges(int nKind, int nHD)
{
    int nTier = 0;
    if (nHD >= 16) nTier = 2;
    else if (nHD >= 8) nTier = 1;
    if (nKind == 1) return 3 + nTier; // T3-M4 : 3 -> 4 -> 5
    if (nKind == 2) return 2 + nTier; // G0-T0 : 2 -> 3 -> 4
    if (nKind == 3) return 1 + nTier; // HK-47 : 1 -> 2 -> 3
    return 0;
}

// Budget cumule de points de capacite au niveau nHD (Niv 30 : T3=15, G0-T0=12, HK-47=9)
int Ov_DroidExpectedPts(int nKind, int nHD)
{
    if (nHD < 1) return 0;
    if (nKind == 1)
    {
        // 1 pt aux niveaux impairs 1,3,5,...,29 -> 15 au Niv 30
        int nP = (nHD + 1) / 2;
        return (nP > 15) ? 15 : nP;
    }
    if (nKind == 2)
    {
        // 12 pts repartis sur 1..30 : 1,3,6,8,11,13,16,18,21,23,26,29
        int nG = 0;
        if (nHD >= 1)  nG += 1; if (nHD >= 3)  nG += 1; if (nHD >= 6)  nG += 1;
        if (nHD >= 8)  nG += 1; if (nHD >= 11) nG += 1; if (nHD >= 13) nG += 1;
        if (nHD >= 16) nG += 1; if (nHD >= 18) nG += 1; if (nHD >= 21) nG += 1;
        if (nHD >= 23) nG += 1; if (nHD >= 26) nG += 1; if (nHD >= 29) nG += 1;
        return nG;
    }
    if (nKind == 3)
    {
        // 9 pts repartis sur 1..30 : 1,4,7,10,14,17,21,25,29
        int nH = 0;
        if (nHD >= 1)  nH += 1; if (nHD >= 4)  nH += 1; if (nHD >= 7)  nH += 1;
        if (nHD >= 10) nH += 1; if (nHD >= 14) nH += 1; if (nHD >= 17) nH += 1;
        if (nHD >= 21) nH += 1; if (nHD >= 25) nH += 1; if (nHD >= 29) nH += 1;
        return nH;
    }
    return 0;
}

int Ov_DroidGetCapTier(object oD, int nCap)
{
    if (nCap >= 1 && nCap <= 4)
    {
        int v = GetLocalNumber(oD, OV_DRD_SLOT_CAPS_1_4);
        int sh = (nCap - 1) * 2;
        return (v >> sh) & 3;
    }
    if (nCap >= 5 && nCap <= 8)
    {
        int v2 = GetLocalNumber(oD, OV_DRD_SLOT_CAPS_5_8);
        int sh2 = (nCap - 5) * 2;
        return (v2 >> sh2) & 3;
    }
    if (nCap == 9) return GetLocalNumber(oD, OV_DRD_SLOT_CAP9_INIT) & 3;
    return 0;
}

void Ov_DroidSetCapTier(object oD, int nCap, int nTier)
{
    if (nTier < 0) nTier = 0;
    if (nTier > 3) nTier = 3;
    if (nCap >= 1 && nCap <= 4)
    {
        int v = GetLocalNumber(oD, OV_DRD_SLOT_CAPS_1_4);
        int sh = (nCap - 1) * 2;
        int mask = ~(3 << sh);
        SetLocalNumber(oD, OV_DRD_SLOT_CAPS_1_4, (v & mask) | (nTier << sh));
    }
    else if (nCap >= 5 && nCap <= 8)
    {
        int v2 = GetLocalNumber(oD, OV_DRD_SLOT_CAPS_5_8);
        int sh2 = (nCap - 5) * 2;
        int mask2 = ~(3 << sh2);
        SetLocalNumber(oD, OV_DRD_SLOT_CAPS_5_8, (v2 & mask2) | (nTier << sh2));
    }
    else if (nCap == 9)
    {
        int v3 = GetLocalNumber(oD, OV_DRD_SLOT_CAP9_INIT);
        SetLocalNumber(oD, OV_DRD_SLOT_CAP9_INIT, (v3 & (~3)) | nTier);
    }
}

int Ov_DroidGetBaliseTier(object oT)
{
    int nT = 0;
    if (GetLocalBoolean(oT, OV_DRD_BOOL_BALISE_B0)) nT += 1;
    if (GetLocalBoolean(oT, OV_DRD_BOOL_BALISE_B1)) nT += 2;
    return nT;
}

void Ov_DroidSetBaliseTier(object oT, int nTier)
{
    SetLocalBoolean(oT, OV_DRD_BOOL_BALISE_B0, (nTier & 1) != 0);
    SetLocalBoolean(oT, OV_DRD_BOOL_BALISE_B1, (nTier & 2) != 0);
}

int Ov_DroidCanLearnCap(object oD, int nCap)
{
    int nCur = Ov_DroidGetCapTier(oD, nCap);
    if (nCur >= 3) return FALSE;
    int nHD = Ov_DroidGetLevel(oD);
    int nReq = (nCur == 0) ? 1 : ((nCur == 1) ? 8 : 15);
    return (nHD >= nReq);
}

int Ov_DroidCanLearnAny(object oD)
{
    int c = 1;
    while (c <= 9)
    {
        if (Ov_DroidCanLearnCap(oD, c)) return TRUE;
        c += 1;
    }
    return FALSE;
}

int Ov_DroidGetDC(object oD)
{
    int nHD = Ov_DroidGetLevel(oD);
    if (nHD < 1) nHD = 1;
    int nInt = GetAbilityModifier(ABILITY_INTELLIGENCE, oD);
    int nBon = 0;
    if (Ov_GetDroidKind(oD) == 1)
    {
        // T3-M4 Surcharge Astromecano : +1 / +2 / +3 aux DD (Niv 1 / 10 / 18)
        if (nHD >= 18) nBon = 3;
        else if (nHD >= 10) nBon = 2;
        else nBon = 1;
    }
    return 10 + nHD + nInt + nBon;
}

object Ov_DroidGetActive()
{
    object oPC = GetFirstPC();
    int nIdx = GetLocalNumber(oPC, OV_DRD_PC_ACTIVE_IDX);
    if (nIdx >= 0 && nIdx <= 2)
    {
        object oM = GetPartyMemberByIndex(nIdx);
        if (Ov_GetDroidKind(oM) > 0) return oM;
    }
    object oLead = GetPartyMemberByIndex(0);
    if (Ov_GetDroidKind(oLead) > 0) return oLead;
    return OBJECT_INVALID;
}

int Ov_DroidHostileMask(object oD)
{
    int m = 0;
    if (Ov_DroidGetCapTier(oD, 1) >= 1) m = m | 1;
    if (Ov_DroidGetCapTier(oD, 2) >= 1) m = m | 2;
    if (Ov_DroidGetCapTier(oD, 5) >= 1) m = m | 4;
    if (Ov_DroidGetCapTier(oD, 6) >= 1) m = m | 8;
    if (Ov_DroidGetCapTier(oD, 7) >= 1) m = m | 16;
    if (Ov_DroidGetCapTier(oD, 9) >= 1) m = m | 32;
    return m;
}

void Ov_DroidSyncOffHide(object oD)
{
    if (Ov_GetDroidKind(oD) == 0) return;
    int nBat = GetLocalNumber(oD, OV_DRD_SLOT_CHARGES);
    int nMask = Ov_DroidHostileMask(oD);
    string sWant = "";
    if (nBat >= 1 && nMask > 0)
    {
        sWant = (nMask < 10) ? ("ov_dh_0" + IntToString(nMask)) : ("ov_dh_" + IntToString(nMask));
    }
    object oCur = GetItemInSlot(INVENTORY_SLOT_CARMOUR, oD);
    string sCur = GetIsObjectValid(oCur) ? GetStringLowerCase(GetTag(oCur)) : "";
    if (sCur == sWant) return;
    if (GetIsObjectValid(oCur) && GetStringLeft(sCur, 6) == "ov_dh_")
    {
        DestroyObject(oCur, 0.0, TRUE, 0.0, 1);
    }
    if (sWant != "")
    {
        object oNew = GetItemPossessedBy(oD, sWant);
        if (!GetIsObjectValid(oNew)) oNew = CreateItemOnObject(sWant, oD, 1, TRUE);
        if (GetIsObjectValid(oNew))
        {
            AssignCommand(oD, ActionEquipItem(oNew, INVENTORY_SLOT_CARMOUR, TRUE));
        }
    }
}

int Ov_DroidSpendCharge(object oD)
{
    int nBat = GetLocalNumber(oD, OV_DRD_SLOT_CHARGES);
    if (nBat < 1) return FALSE;
    SetLocalNumber(oD, OV_DRD_SLOT_CHARGES, nBat - 1);
    Ov_DroidSyncOffHide(oD);
    return TRUE;
}

int Ov_AreaTagHash(object oM)
{
    string s = GetTag(GetArea(oM));
    int nLen = GetStringLength(s);
    int h = 17;
    int i = 0;
    while (i < nLen && i < 12)
    {
        string c = GetSubString(s, i, 1);
        int v = FindSubString("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_", c) + 1;
        h = ((h * 31) + v) % 240;
        i += 1;
    }
    return h + 1;
}

// Trouve l'ennemi cible actif ou le plus proche visible a portee fRange
object Ov_DroidFindEnemy(object oD, float fRange)
{
    object oT = GetAttackTarget(oD);
    if (GetIsObjectValid(oT) && !GetIsDead(oT) && GetIsEnemy(oT, oD) && GetDistanceBetween(oD, oT) <= fRange) return oT;
    oT = GetAttemptedAttackTarget();
    if (GetIsObjectValid(oT) && !GetIsDead(oT) && GetIsEnemy(oT, oD) && GetDistanceBetween(oD, oT) <= fRange) return oT;
    int i = 1;
    while (i <= 15)
    {
        object oN = GetNearestCreature(CREATURE_TYPE_IS_ALIVE, TRUE, oD, i);
        if (!GetIsObjectValid(oN)) break;
        if (GetDistanceBetween(oD, oN) > fRange) break;
        if (GetIsEnemy(oN, oD) && GetObjectSeen(oN, oD) && !GetIsDead(oN)) return oN;
        i += 1;
    }
    return OBJECT_INVALID;
}

// Trouve l'ennemi vivant le plus proche de oOrigin (a portee fRange) vu depuis un allie oAlly
object Ov_DroidFindEnemyNear(object oAlly, object oOrigin, float fRange)
{
    if (!GetIsObjectValid(oAlly) || !GetIsObjectValid(oOrigin)) return OBJECT_INVALID;
    int i = 1;
    while (i <= 15)
    {
        object oN = GetNearestCreature(CREATURE_TYPE_IS_ALIVE, TRUE, oOrigin, i);
        if (!GetIsObjectValid(oN)) break;
        if (GetDistanceBetween(oOrigin, oN) > fRange) break;
        if (oN != oOrigin && !GetIsDead(oN) && GetIsEnemy(oN, oAlly)
            && oN != GetPartyMemberByIndex(0) && oN != GetPartyMemberByIndex(1) && oN != GetPartyMemberByIndex(2))
        {
            return oN;
        }
        i += 1;
    }
    return OBJECT_INVALID;
}

int Ov_DroidArmorDexCap(object oT)
{
    object oArm = GetItemInSlot(INVENTORY_SLOT_BODY, oT);
    if (!GetIsObjectValid(oArm)) return 99;
    int bi = GetBaseItemType(oArm);
    if (bi == 38 || bi == 66) return 10; // Armure legere / Blindage leger (+10)
    if (bi == 39) return 8;              // Armure legere C5 (+8)
    if (bi == 40 || bi == 67) return 5;  // Armure intermediaire / Blindage moyen (+5)
    if (bi == 41) return 4;              // Armure intermediaire C7 (+4)
    if (bi == 42 || bi == 68) return 1;  // Armure lourde / Blindage lourd (+1)
    if (bi == 43) return 0;              // Armure lourde C9 (+0)
    return 99;                           // Bure / vetement / sans plafond
}

// ============================================================================
// Effets des 9 capacites droide x 3 Tiers
// ============================================================================

// Cap 1 : Impulsion IEM / Brise-Bouclier
void Ov_DroidApplyIEMTarget(object oD, object oT, int nTier, int nHD, int nDC)
{
    // Supprimer les boucliers actifs sans save et estimer l'absorption brisee
    int bBroke = FALSE;
    effect e = GetFirstEffect(oT);
    while (GetIsEffectValid(e))
    {
        int nType = GetEffectType(e);
        if ((nType == EFFECT_TYPE_DAMAGE_RESISTANCE || nType == EFFECT_TYPE_ELEMENTALSHIELD)
            && GetEffectDurationType(e) == DURATION_TYPE_TEMPORARY)
        {
            RemoveEffect(oT, e);
            bBroke = TRUE;
        }
        e = GetNextEffect(oT);
    }
    int nBase = d6(1) + d4((nHD / 2) > 0 ? (nHD / 2) : 1);
    if (ReflexSave(oT, nDC, SAVING_THROW_TYPE_ION, oD)) nBase = nBase / 2;
    int nBonus = 0;
    if (bBroke)
    {
        int nEst = 40 + (nHD * 3);
        if (nTier == 1) nBonus = (nEst * 40) / 100;
        else if (nTier == 2) nBonus = (nEst * 60) / 100;
        else
        {
            nBonus = (nEst * 80) / 100;
            if (nBonus > 100) nBonus = 100;
        }
    }
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(bBroke ? VFX_PRO_DROID_DISABLE : VFX_IMP_STUN), oT);
    if (nBase + nBonus > 0)
    {
        AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nBase + nBonus, DAMAGE_TYPE_ION), oT));
    }
    if (nTier >= 3 && (bBroke || GetRacialType(oT) == RACIAL_TYPE_DROID))
    {
        if (!FortitudeSave(oT, nDC, SAVING_THROW_TYPE_NONE, oD))
        {
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectStunned(), 30), oT, 6.0);
        }
    }
}

// Cap 2 : Balise de Ciblage (utilisee aussi pour le transfert auto T3 dans Ov_OnDeathHook)
void Ov_DroidClearBalise(object oT, int nExpectedTier)
{
    if (GetIsObjectValid(oT) && Ov_DroidGetBaliseTier(oT) == nExpectedTier)
    {
        Ov_DroidSetBaliseTier(oT, 0);
    }
}

void Ov_DroidApplyBalise(object oD, object oT, int nTier)
{
    float fDur = (nTier == 1) ? 12.0 : ((nTier == 2) ? 15.0 : 18.0);
    int nACPen = nTier + 1; // +2 / +3 / +4 Atq groupe equivalent a -2 / -3 / -4 CA cible
    Ov_DroidSetBaliseTier(oT, nTier);
    object oOwner = GetIsObjectValid(oD) ? oD : GetFirstPC();
    AssignCommand(oOwner, SetFacingPoint(GetPosition(oT)));
    AssignCommand(oOwner, PlaySound("as_el_cnsbeep_01"));
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectBeam(VFX_BEAM_STUN_RAY, oOwner, BODY_NODE_HAND), oT, 0.40);
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_MIND_FORCE), oT);
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectACDecrease(nACPen), 116), oT, fDur);
    AssignCommand(oOwner, DelayCommand(fDur, Ov_DroidClearBalise(oT, nTier)));
}

// Cap 3 : Essaim de Nanobots (4 ticks / 3 s)
void Ov_DroidPurgeUnit(object oU, int nTier)
{
    effect e = GetFirstEffect(oU);
    while (GetIsEffectValid(e))
    {
        int nT = GetEffectType(e);
        if (nT == EFFECT_TYPE_STUNNED || nT == EFFECT_TYPE_DROIDSCRAMBLE || nT == EFFECT_TYPE_DROID_CONFUSED || nT == EFFECT_TYPE_PARALYZE
            || (nTier >= 2 && (nT == EFFECT_TYPE_POISON || nT == EFFECT_TYPE_FRIGHTENED)))
        {
            RemoveEffect(oU, e);
        }
        e = GetNextEffect(oU);
    }
    if (nTier >= 3)
    {
        effect eImm = EffectLinkEffects(EffectImmunity(IMMUNITY_TYPE_POISON),
            EffectLinkEffects(EffectImmunity(IMMUNITY_TYPE_STUN), EffectImmunity(IMMUNITY_TYPE_FEAR)));
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(eImm, 115), oU, 6.0);
    }
}

void Ov_DroidNanobotTick(object oD, int nTier, int nHD, int nInt, int nTick)
{
    if (!GetIsObjectValid(oD) || GetIsDead(oD)) return;
    if (nTick == 1)
    {
        AssignCommand(oD, PlaySound("v_imp_heal"));
        AssignCommand(oD, PlaySound("as_el_buzz_01"));
    }
    int nHeal = ((nTier >= 3) ? 4 : 3) + (nHD / 2);
    if (nTick == 1 && nTier >= 2 && nInt > 0) nHeal += nInt;
    if (nTick > 1 && nHeal > 1) nHeal -= 1; // Compense le +1/3s de EffectRegenerate (icone buff 115)

    if (nTier == 1)
    {
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_HEAL), oD);
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nHeal), oD);
        if (nTick == 1)
        {
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectRegenerate(1, 3.0), 115), oD, 12.0);
            Ov_DroidPurgeUnit(oD, 1);
        }
    }
    else
    {
        int i = 0;
        while (i < 3)
        {
            object oPM = GetPartyMemberByIndex(i);
            if (GetIsObjectValid(oPM) && !GetIsDead(oPM) && GetDistanceBetween(oD, oPM) <= 6.0)
            {
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_HEAL), oPM);
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nHeal), oPM);
                if (nTick == 1)
                {
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectRegenerate(1, 3.0), 115), oPM, 12.0);
                    Ov_DroidPurgeUnit(oPM, nTier);
                }
            }
            i += 1;
        }
        if (nTier >= 3 && nTick == 1)
        {
            int nDC = Ov_DroidGetDC(oD);
            location lD = GetLocation(oD);
            object oE = GetFirstObjectInShape(SHAPE_SPHERE, 6.0, lD, TRUE, OBJECT_TYPE_CREATURE);
            while (GetIsObjectValid(oE))
            {
                if (GetIsEnemy(oE, oD) && !GetIsDead(oE) && GetRacialType(oE) != RACIAL_TYPE_DROID)
                {
                    if (!FortitudeSave(oE, nDC, SAVING_THROW_TYPE_POISON, oD))
                    {
                        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_FNF_GRENADE_POISON), oE);
                        effect eDeb = EffectLinkEffects(EffectAttackDecrease(2), EffectSavingThrowDecrease(SAVING_THROW_ALL, 2));
                        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eDeb, oE, 12.0);
                        int nP = d6(1) + (nHD / 4);
                        AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nP, DAMAGE_TYPE_ACID), oE));
                        AssignCommand(oD, DelayCommand(3.0, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(d6(1) + (nHD / 4), DAMAGE_TYPE_ACID), oE)));
                        AssignCommand(oD, DelayCommand(6.0, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(d6(1) + (nHD / 4), DAMAGE_TYPE_ACID), oE)));
                        AssignCommand(oD, DelayCommand(9.0, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(d6(1) + (nHD / 4), DAMAGE_TYPE_ACID), oE)));
                    }
                }
                oE = GetNextObjectInShape(SHAPE_SPHERE, 6.0, lD, TRUE, OBJECT_TYPE_CREATURE);
            }
        }
    }
    if (nTick < 4)
    {
        AssignCommand(oD, DelayCommand(3.0, Ov_DroidNanobotTick(oD, nTier, nHD, nInt, nTick + 1)));
    }
}

// Tir visuel/sonore d'un bolt laser rouge depuis la tourelle (mode Gatling / discotheque T2/T3)
void Ov_DroidTurretFireBolt(object oTur, object oE, int nTier, int bHitSpark)
{
    if (!GetIsObjectValid(oTur) || !GetIsObjectValid(oE) || GetIsDead(oE)) return;
    AssignCommand(oTur, SetFacingPoint(GetPosition(oE)));
    AssignCommand(oTur, PlaySound((nTier >= 3) ? "cb_sh_hvybl1" : "cb_sh_blast1"));
    AssignCommand(oTur, ActionCastFakeSpellAtObject(OV_DRD_SP_TURRET_BOLT, oE, PROJECTILE_PATH_TYPE_DEFAULT));
    if (bHitSpark)
    {
        AssignCommand(oE, DelayCommand(0.12, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_COM_SPARKS_BLASTER), oE)));
    }
}

// Cap 4 : Deploiement de Tourelle (6 salves / 3 s = 18 s, 0 tir allie)
void Ov_DroidTurretTick(object oD, object oTur, int nTier, int nHD, int nInt, int nTick)
{
    if (!GetIsObjectValid(oTur)) return;
    location lTur = GetLocation(oTur);
    if (nTick <= 6)
    {
        float fRng = (nTier == 1) ? 15.0 : 8.0;
        int nMaxHits = (nTier == 1) ? 1 : ((nTier == 2) ? 3 : 4);
        int nBolts = (nTier == 1) ? 1 : ((nTier == 2) ? 3 : 5);
        float fStep = (nTier == 2) ? 0.20 : 0.15;
        int nHits = 0;
        object oE = GetFirstObjectInShape(SHAPE_SPHERE, fRng, lTur, TRUE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oE) && nHits < nMaxHits)
        {
            if (GetIsEnemy(oE, oD) && !GetIsDead(oE))
            {
                int nRoll = d20(1) + nHD + nInt;
                int bHit = (nRoll >= GetAC(oE));
                float fBaseDelay = IntToFloat(nHits) * ((nTier >= 3) ? 0.20 : 0.25);
                int bIdx = 0;
                while (bIdx < nBolts)
                {
                    float fT = fBaseDelay + (IntToFloat(bIdx) * fStep);
                    AssignCommand(oD, DelayCommand(fT, Ov_DroidTurretFireBolt(oTur, oE, nTier, bHit)));
                    bIdx += 1;
                }
                if (bHit)
                {
                    int nDmg = (nTier == 1) ? (d6(1) + nHD / 3)
                             : ((nTier == 2) ? (d8(1) + nHD / 3) : (d10(1) + nHD / 2));
                    AssignCommand(oD, DelayCommand(fBaseDelay + 0.15, AssignCommand(oE, PlaySound((nTier >= 3) ? "cb_ht_hvyblarm1" : "cb_ht_blastleth1"))));
                    AssignCommand(oD, DelayCommand(fBaseDelay + 0.15, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_BLASTER), oE)));
                }
                nHits += 1;
            }
            oE = GetNextObjectInShape(SHAPE_SPHERE, fRng, lTur, TRUE, OBJECT_TYPE_CREATURE);
        }
        AssignCommand(oD, DelayCommand(3.0, Ov_DroidTurretTick(oD, oTur, nTier, nHD, nInt, nTick + 1)));
        return;
    }
    // Fin des 18 s : explosion 5 m en Tier III (sinon etincelles d'extinction)
    if (nTier >= 3)
    {
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_COM_DROID_EXPLOSION_1), oTur);
        AssignCommand(oTur, PlaySound("v_drdexpld_01"));
        int nDC = Ov_DroidGetDC(oD);
        int nDice = (nHD / 2) > 0 ? (nHD / 2) : 1;
        object oEx = GetFirstObjectInShape(SHAPE_SPHERE, 5.0, lTur, TRUE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oEx))
        {
            if (GetIsEnemy(oEx, oD) && !GetIsDead(oEx))
            {
                int nED = d6(nDice);
                if (ReflexSave(oEx, nDC, SAVING_THROW_TYPE_FIRE, oD)) nED = nED / 2;
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_FLAME), oEx);
                AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nED, DAMAGE_TYPE_FIRE), oEx));
                if (!FortitudeSave(oEx, nDC, SAVING_THROW_TYPE_NONE, oD))
                {
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectMovementSpeedDecrease(50), oEx, 6.0);
                }
            }
            oEx = GetNextObjectInShape(SHAPE_SPHERE, 5.0, lTur, TRUE, OBJECT_TYPE_CREATURE);
        }
    }
    else
    {
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_COM_SPARKS_LARGE), oTur);
        AssignCommand(oTur, PlaySound("as_el_arc_01"));
    }
    DestroyObject(oTur, 0.0, TRUE, 0.0, 1);
}

// Cap 9 : Rayon Decoupeur (3 ticks / 3 s = 9 s, droide immo + -4 CA, sans save)
void Ov_DroidClearCutDebuff(object oT)
{
    if (GetIsObjectValid(oT)) SetLocalBoolean(oT, OV_DRD_BOOL_CUT_DEBUFF, FALSE);
}

void Ov_DroidCutTick(object oD, object oT, int nTier, int nHD, int nInt, int nTick)
{
    if (!GetIsObjectValid(oD) || GetIsDead(oD) || !GetIsObjectValid(oT) || GetIsDead(oT)) return;
    if (GetDistanceBetween(oD, oT) > 14.0) return;

    int nDice = (nHD / 2) > 0 ? (nHD / 2) : 1;
    int nDmg = 0;
    if (nTier == 1) nDmg = d6(nDice);
    else if (nTier == 2)
    {
        if (nTick == 1) nDmg = d6(nDice);
        else if (nTick == 2) nDmg = d8(nDice);
        else nDmg = d10(nDice);
    }
    else
    {
        if (nTick == 1) nDmg = d6(nDice) + nInt;
        else if (nTick == 2) nDmg = d8(nDice) + nInt;
        else nDmg = d12(nDice) + nInt;
    }
    if (nDmg < 1) nDmg = 1;

    AssignCommand(oD, SetFacingPoint(GetPosition(oT)));
    AssignCommand(oD, PlaySound("v_bem_flamespray"));
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectBeam(VFX_BEAM_FLAME_SPRAY, oD, BODY_NODE_HAND), oT, 3.0);
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_FLAME), oT);
    if (nTier >= 2)
    {
        // Ignore 50% RD : moitie en degats universels, moitie en feu/plasma
        int nHalf = nDmg / 2;
        AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nHalf, DAMAGE_TYPE_UNIVERSAL), oT));
        AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg - nHalf, DAMAGE_TYPE_FIRE), oT));
    }
    else
    {
        AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_FIRE), oT));
    }

    if (nTick < 3)
    {
        AssignCommand(oD, DelayCommand(3.0, Ov_DroidCutTick(oD, oT, nTier, nHD, nInt, nTick + 1)));
    }
    else if (nTier >= 3 && !GetIsDead(oT))
    {
        // 3 rounds complets en T3 : -4 CA & -4 RD pendant 12 s (sans save)
        SetLocalBoolean(oT, OV_DRD_BOOL_CUT_DEBUFF, TRUE);
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_FNF_GRENADE_PLASMA), oT);
        AssignCommand(oT, PlaySound("cb_gr_plasma"));
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectACDecrease(4), 119), oT, 12.0);
        AssignCommand(oD, DelayCommand(12.0, Ov_DroidClearCutDebuff(oT)));
    }
}

// Helpers de nettoyage pour Surcharge Optique, Dome T3 Renvoi 25% & garde anti-reentrance
void Ov_DroidClearOptic(object oT)
{
    if (GetIsObjectValid(oT)) SetLocalBoolean(oT, OV_DRD_BOOL_OPTIC_FF, FALSE);
}

void Ov_DroidClearDomeReflect(object oU)
{
    if (GetIsObjectValid(oU)) SetLocalBoolean(oU, OV_DRD_BOOL_DOME_REFL, FALSE);
}

void Ov_DroidClearDmgLock(object oT)
{
    if (GetIsObjectValid(oT)) SetLocalBoolean(oT, OV_DRD_BOOL_DMG_LOCK, FALSE);
}

// ============================================================================
// Heartbeat 6 s des droides (energie, transition zone, ouverture auto level-up)
// ============================================================================

void Ov_DroidTick6s(object oM)
{
    int nKind = Ov_GetDroidKind(oM);
    if (nKind == 0) return;

    int nHD = Ov_DroidGetLevel(oM);
    if (nHD < 1) nHD = 1;
    int nMax = Ov_DroidMaxCharges(nKind, nHD);

    // 1. Initialisation unique (sauvegarde existante ou nouveau recrutement)
    int nFlags = GetLocalNumber(oM, OV_DRD_SLOT_CAP9_INIT);
    if ((nFlags & 4) == 0)
    {
        SetLocalNumber(oM, OV_DRD_SLOT_CAP9_INIT, nFlags | 4);
        SetLocalNumber(oM, OV_DRD_SLOT_CHARGES, nMax);
        SetLocalNumber(oM, OV_DRD_SLOT_LAST_LVL, nHD);
        SetLocalNumber(oM, OV_DRD_SLOT_POINTS, Ov_DroidExpectedPts(nKind, nHD));
        SetLocalNumber(oM, OV_DRD_SLOT_HK_REGEN, 0);
        SetLocalNumber(oM, OV_DRD_SLOT_REGEN_ACC, 0);
        SetLocalNumber(oM, OV_DRD_SLOT_AREA_HASH, Ov_AreaTagHash(oM));
    }

    // 2. Transition de zone -> recharge complete instantanee
    int nAreaH = Ov_AreaTagHash(oM);
    if (GetLocalNumber(oM, OV_DRD_SLOT_AREA_HASH) != nAreaH)
    {
        SetLocalNumber(oM, OV_DRD_SLOT_AREA_HASH, nAreaH);
        SetLocalNumber(oM, OV_DRD_SLOT_CHARGES, nMax);
        SetLocalNumber(oM, OV_DRD_SLOT_REGEN_ACC, 0);
        SetLocalNumber(oM, OV_DRD_SLOT_HK_REGEN, 0);
    }

    // 4. Regeneration hors combat : +1 charge toutes les 15 s (accumulateur +6 s / heartbeat)
    int bInCbt = GetIsInCombat(oM) || GetIsInCombat(GetFirstPC());
    if (!bInCbt)
    {
        SetLocalNumber(oM, OV_DRD_SLOT_HK_REGEN, 0); // Reset cap micro-regen crit HK-47
        int nBat = GetLocalNumber(oM, OV_DRD_SLOT_CHARGES);
        if (nBat < nMax)
        {
            int nAcc = GetLocalNumber(oM, OV_DRD_SLOT_REGEN_ACC) + 6;
            if (nAcc >= 15)
            {
                nAcc -= 15;
                nBat += 1;
                SetLocalNumber(oM, OV_DRD_SLOT_CHARGES, nBat);
            }
            SetLocalNumber(oM, OV_DRD_SLOT_REGEN_ACC, nAcc);
        }
        else
        {
            SetLocalNumber(oM, OV_DRD_SLOT_REGEN_ACC, 0);
        }
    }

    // 5. Detection de montee de niveau -> ajoute les nouveaux points de module
    int nLast = GetLocalNumber(oM, OV_DRD_SLOT_LAST_LVL);
    if (nHD > nLast)
    {
        int nGain = Ov_DroidExpectedPts(nKind, nHD) - Ov_DroidExpectedPts(nKind, nLast);
        SetLocalNumber(oM, OV_DRD_SLOT_LAST_LVL, nHD);
        if (nGain > 0)
        {
            SetLocalNumber(oM, OV_DRD_SLOT_POINTS, GetLocalNumber(oM, OV_DRD_SLOT_POINTS) + nGain);
        }
        // Recharge max au level-up
        SetLocalNumber(oM, OV_DRD_SLOT_CHARGES, nMax);
    }

    // 5b. Synchronisation peau hostile HUD (2e slot ennemi <-> charges & capacites apprises)
    Ov_DroidSyncOffHide(oM);

    // 6. Ouverture automatique obligatoire du dialogue de mise a jour (groupe actif, hors combat, hors dialogue actif, 1 chaine max)
    if (!bInCbt && !GetIsConversationActive() && GetLocalNumber(oM, OV_DRD_SLOT_POINTS) > 0 && Ov_DroidCanLearnAny(oM)
        && !GetLocalBoolean(oM, OV_DRD_BOOL_LVL_PEND))
    {
        SetLocalBoolean(oM, OV_DRD_BOOL_LVL_PEND, TRUE);
        ExecuteScript("ov_drd_lvl_chk", oM);
    }
}
'''
    (src_dir / "ov_inc_droids.nss").write_text(inc_code, encoding="latin1")

    # 2. Ouverture Console Tactique (ov_drd_menu) & Fin (ov_drd_end, ov_drd_lend)
    compile_script("ov_drd_menu", '''#include "ov_inc_droids"
void main()
{
    object oCaster = OBJECT_SELF;
    int nKind = Ov_GetDroidKind(oCaster);
    if (nKind == 0) return;

    object oPC = GetFirstPC();
    int nIdx = 0;
    if (oCaster == GetPartyMemberByIndex(1)) nIdx = 1;
    else if (oCaster == GetPartyMemberByIndex(2)) nIdx = 2;
    SetLocalNumber(oPC, OV_DRD_PC_ACTIVE_IDX, nIdx);

    int nHD = Ov_DroidGetLevel(oCaster);
    SetCustomToken(9020, IntToString(GetLocalNumber(oCaster, OV_DRD_SLOT_CHARGES)));
    SetCustomToken(9021, IntToString(Ov_DroidMaxCharges(nKind, nHD)));

    object oOld = GetObjectByTag("ov_drd_term");
    if (GetIsObjectValid(oOld)) DestroyObject(oOld, 0.0, TRUE, 0.0, 1);

    object oLead = GetPartyMemberByIndex(0);
    if (!GetIsObjectValid(oLead)) oLead = oCaster;
    object oTerm = CreateObject(OBJECT_TYPE_PLACEABLE, "ov_drd_term", GetLocation(oLead), FALSE);
    if (GetIsObjectValid(oTerm))
    {
        AssignCommand(oTerm, DelayCommand(0.05, ActionStartConversation(oLead, "", FALSE, CONVERSATION_TYPE_COMPUTER, TRUE)));
    }
}
''')

    compile_script("ov_drd_end", '''void main()
{
    object oT = GetObjectByTag("ov_drd_term");
    if (GetIsObjectValid(oT)) DestroyObject(oT, 0.0, TRUE, 0.0, 1);
}
''')

    compile_script("ov_drd_lend", '''#include "ov_inc_droids"
void main()
{
    SetLocalNumber(GetFirstPC(), OV_DRD_PC_SELECTED_CAP, 0);
    object oT = GetObjectByTag("ov_drd_lterm");
    if (GetIsObjectValid(oT)) DestroyObject(oT, 0.0, TRUE, 0.0, 1);
}
''')

    # 2b. Conditionnels d'identification du droide actif pour les 3 en-tetes dedies (.dlg)
    compile_script("ov_drd_is_t3", '''#include "ov_inc_droids"
int StartingConditional()
{
    return (Ov_GetDroidKind(Ov_DroidGetActive()) == 1);
}
''')

    compile_script("ov_drd_is_g0t0", '''#include "ov_inc_droids"
int StartingConditional()
{
    return (Ov_GetDroidKind(Ov_DroidGetActive()) == 2);
}
''')

    compile_script("ov_drd_is_hk47", '''#include "ov_inc_droids"
int StartingConditional()
{
    return (Ov_GetDroidKind(Ov_DroidGetActive()) == 3);
}
''')

    # Conditionnels "charges insuffisantes" (charges == 0) pour les 3 ecrans dedies de ov_drd_conv.dlg
    compile_script("ov_drd_t3_0", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (Ov_GetDroidKind(oD) == 1 && GetLocalNumber(oD, OV_DRD_SLOT_CHARGES) <= 0);
}
''')

    compile_script("ov_drd_g0_0", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (Ov_GetDroidKind(oD) == 2 && GetLocalNumber(oD, OV_DRD_SLOT_CHARGES) <= 0);
}
''')

    compile_script("ov_drd_hk_0", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (Ov_GetDroidKind(oD) == 3 && GetLocalNumber(oD, OV_DRD_SLOT_CHARGES) <= 0);
}
''')

    # Conditionnels de boucle interne ov_drd_lvl.dlg apres l'ecran de confirmation d'installation
    compile_script("ov_drd_nxt_t3", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (Ov_GetDroidKind(oD) == 1 && GetLocalNumber(oD, OV_DRD_SLOT_POINTS) > 0 && Ov_DroidCanLearnAny(oD));
}
''')

    compile_script("ov_drd_nxt_g0", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (Ov_GetDroidKind(oD) == 2 && GetLocalNumber(oD, OV_DRD_SLOT_POINTS) > 0 && Ov_DroidCanLearnAny(oD));
}
''')

    compile_script("ov_drd_nxt_hk", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (Ov_GetDroidKind(oD) == 3 && GetLocalNumber(oD, OV_DRD_SLOT_POINTS) > 0 && Ov_DroidCanLearnAny(oD));
}
''')

    # 3. Etabli portatif T3-M4 + Acces Mise a jour (les boucliers deflecteurs normaux fonctionnent dans leur slot HUD)
    compile_script("ov_drd_c_wb", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (Ov_GetDroidKind(oD) == 1 && !GetIsInCombat(oD) && !GetIsInCombat(GetFirstPC()));
}
''')

    compile_script("ov_drd_a_wb", '''void main()
{
    object oPC = GetFirstPC();
    AssignCommand(oPC, DelayCommand(0.15, ShowUpgradeScreen(OBJECT_INVALID, oPC, FALSE, FALSE)));
}
''')

    compile_script("ov_drd_c_lvl", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    return (GetIsObjectValid(oD) && GetLocalNumber(oD, OV_DRD_SLOT_POINTS) > 0);
}
''')

    compile_script("ov_drd_a_lvl", '''#include "ov_inc_droids"
void main()
{
    object oD = Ov_DroidGetActive();
    if (!GetIsObjectValid(oD)) return;
    if (!GetLocalBoolean(oD, OV_DRD_BOOL_LVL_PEND))
    {
        SetLocalBoolean(oD, OV_DRD_BOOL_LVL_PEND, TRUE);
        AssignCommand(oD, DelayCommand(0.25, ExecuteScript("ov_drd_lvl_chk", oD)));
    }
}
''')

    compile_script("ov_drd_cur0", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    int nCap = GetLocalNumber(GetFirstPC(), OV_DRD_PC_SELECTED_CAP);
    return (GetIsObjectValid(oD) && Ov_DroidGetCapTier(oD, nCap) == 0);
}
''')

    compile_script("ov_drd_cur1", '''#include "ov_inc_droids"
int StartingConditional()
{
    object oD = Ov_DroidGetActive();
    int nCap = GetLocalNumber(GetFirstPC(), OV_DRD_PC_SELECTED_CAP);
    return (GetIsObjectValid(oD) && Ov_DroidGetCapTier(oD, nCap) == 1);
}
''')

    compile_script("ov_drd_lconf", '''#include "ov_inc_droids"
void main()
{
    object oD = Ov_DroidGetActive();
    object oPC = GetFirstPC();
    int nCap = GetLocalNumber(oPC, OV_DRD_PC_SELECTED_CAP);
    SetLocalNumber(oPC, OV_DRD_PC_SELECTED_CAP, 0);
    if (!GetIsObjectValid(oD) || nCap < 1 || nCap > 9 || !Ov_DroidCanLearnCap(oD, nCap)) return;
    int nPts = GetLocalNumber(oD, OV_DRD_SLOT_POINTS);
    if (nPts <= 0) return;
    int nNewTier = Ov_DroidGetCapTier(oD, nCap) + 1;
    Ov_DroidSetCapTier(oD, nCap, nNewTier);
    Ov_DroidSyncOffHide(oD);
    nPts -= 1;
    SetLocalNumber(oD, OV_DRD_SLOT_POINTS, nPts);
    SetCustomToken(9022, IntToString(nPts));
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_CURE), oD);
}
''')

    compile_script("ov_drd_lvl_chk", '''#include "ov_inc_droids"
void main()
{
    object oD = OBJECT_SELF;
    int nKind = Ov_GetDroidKind(oD);
    if (nKind == 0) return;
    int nPts = GetLocalNumber(oD, OV_DRD_SLOT_POINTS);
    if (nPts <= 0 || !Ov_DroidCanLearnAny(oD))
    {
        SetLocalBoolean(oD, OV_DRD_BOOL_LVL_PEND, FALSE);
        return;
    }
    if (GetIsInCombat(oD) || GetIsInCombat(GetFirstPC()))
    {
        SetLocalBoolean(oD, OV_DRD_BOOL_LVL_PEND, FALSE);
        return;
    }

    // Verifier que le droide est bien membre du groupe actif
    object oPC = GetFirstPC();
    int nIdx = -1;
    int i = 0;
    while (i < 3)
    {
        if (GetPartyMemberByIndex(i) == oD) { nIdx = i; break; }
        i += 1;
    }
    if (nIdx < 0)
    {
        SetLocalBoolean(oD, OV_DRD_BOOL_LVL_PEND, FALSE);
        return;
    }

    if (GetSubScreenID() != SUBSCREEN_ID_NONE)
    {
        DelayCommand(0.5, ExecuteScript("ov_drd_lvl_chk", oD));
        return;
    }
    if (GetIsConversationActive())
    {
        DelayCommand(1.0, ExecuteScript("ov_drd_lvl_chk", oD));
        return;
    }

    SetLocalBoolean(oD, OV_DRD_BOOL_LVL_PEND, FALSE);
    SetLocalNumber(oPC, OV_DRD_PC_ACTIVE_IDX, nIdx);
    SetCustomToken(9022, IntToString(nPts));

    object oOld = GetObjectByTag("ov_drd_lterm");
    if (GetIsObjectValid(oOld)) DestroyObject(oOld, 0.0, TRUE, 0.0, 1);

    object oLead = GetPartyMemberByIndex(0);
    if (!GetIsObjectValid(oLead)) oLead = oPC;
    object oTerm = CreateObject(OBJECT_TYPE_PLACEABLE, "ov_drd_lterm", GetLocation(oLead), FALSE);
    if (GetIsObjectValid(oTerm))
    {
        AssignCommand(oTerm, DelayCommand(0.05, ActionStartConversation(oLead, "", FALSE, CONVERSATION_TYPE_COMPUTER, TRUE)));
    }
}
''')

    # 4. Conditionnels & Selection 2 etapes de Level-Up (ov_drd_lc1..9, ov_drd_s1..9) + Conditionnels Console (ov_drd_c3/c4/c8)
    for cap in (3, 4, 8):
        compile_script(f"ov_drd_c{cap}", f'''#include "ov_inc_droids"
int StartingConditional()
{{
    object oD = Ov_DroidGetActive();
    return (GetIsObjectValid(oD) && GetLocalNumber(oD, OV_DRD_SLOT_CHARGES) >= 1 && Ov_DroidGetCapTier(oD, {cap}) >= 1);
}}
''')
    for cap in range(1, 10):
        compile_script(f"ov_drd_lc{cap}", f'''#include "ov_inc_droids"
int StartingConditional()
{{
    object oD = Ov_DroidGetActive();
    return (GetIsObjectValid(oD) && GetLocalNumber(oD, OV_DRD_SLOT_POINTS) > 0 && Ov_DroidCanLearnCap(oD, {cap}));
}}
''')
        compile_script(f"ov_drd_s{cap}", f'''#include "ov_inc_droids"
void main()
{{
    SetLocalNumber(GetFirstPC(), OV_DRD_PC_SELECTED_CAP, {cap});
}}
''')

    # 5. Scripts d'execution des 9 capacites (ov_drd_u1..9)
    # Cap 1 : Impulsion IEM / Brise-Bouclier (2e slot HUD ennemi)
    compile_script("ov_drd_u1", '''#include "ov_inc_droids"
void main()
{
    object oD = OBJECT_SELF;
    if (Ov_GetDroidKind(oD) == 0) oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 1);
    if (nTier < 1) return;
    object oT = GetSpellTargetObject();
    if (!GetIsObjectValid(oT) || GetIsDead(oT) || !GetIsEnemy(oT, oD)) oT = Ov_DroidFindEnemy(oD, 15.0);
    if (!GetIsObjectValid(oT) || !Ov_DroidSpendCharge(oD)) return;
    int nHD = Ov_DroidGetLevel(oD); if (nHD < 1) nHD = 1;
    int nDC = Ov_DroidGetDC(oD);
    AssignCommand(oD, SetFacingPoint(GetPosition(oT)));
    AssignCommand(oD, PlaySound("cb_gr_ion"));
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectBeam(VFX_BEAM_ION_RAY_01, oD, BODY_NODE_HAND), oT, 0.60);
    if (nTier == 1)
    {
        Ov_DroidApplyIEMTarget(oD, oT, 1, nHD, nDC);
    }
    else
    {
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_FNF_GRENADE_ION), oT);
        location lT = GetLocation(oT);
        object oE = GetFirstObjectInShape(SHAPE_SPHERE, 6.0, lT, TRUE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oE))
        {
            if (GetIsEnemy(oE, oD) && !GetIsDead(oE)) Ov_DroidApplyIEMTarget(oD, oE, nTier, nHD, nDC);
            oE = GetNextObjectInShape(SHAPE_SPHERE, 6.0, lT, TRUE, OBJECT_TYPE_CREATURE);
        }
    }
}
''')

    # Cap 2 : Balise de Ciblage (2e slot HUD ennemi)
    compile_script("ov_drd_u2", '''#include "ov_inc_droids"
void main()
{
    object oD = OBJECT_SELF;
    if (Ov_GetDroidKind(oD) == 0) oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 2);
    if (nTier < 1) return;
    object oT = GetSpellTargetObject();
    if (!GetIsObjectValid(oT) || GetIsDead(oT) || !GetIsEnemy(oT, oD)) oT = Ov_DroidFindEnemy(oD, 18.0);
    if (!GetIsObjectValid(oT) || !Ov_DroidSpendCharge(oD)) return;
    Ov_DroidApplyBalise(oD, oT, nTier);
}
''')

    # Cap 3 : Essaim de Nanobots (Console Tactique — DelayCommand porte par oD, pas le terminal)
    compile_script("ov_drd_u3", '''#include "ov_inc_droids"
void main()
{
    object oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 3);
    if (nTier < 1 || !Ov_DroidSpendCharge(oD)) return;
    int nHD = Ov_DroidGetLevel(oD); if (nHD < 1) nHD = 1;
    int nInt = GetAbilityModifier(ABILITY_INTELLIGENCE, oD);
    AssignCommand(oD, DelayCommand(0.0, Ov_DroidNanobotTick(oD, nTier, nHD, nInt, 1)));
}
''')

    # Cap 4 : Deploiement de Tourelle (Console Tactique — DelayCommand porte par oD, pas le terminal)
    compile_script("ov_drd_u4", '''#include "ov_inc_droids"
void main()
{
    object oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 4);
    if (nTier < 1 || !Ov_DroidSpendCharge(oD)) return;
    object oOld = GetObjectByTag("ov_drd_turret");
    if (GetIsObjectValid(oOld)) DestroyObject(oOld, 0.0, TRUE, 0.0, 1);
    object oTur = CreateObject(OBJECT_TYPE_PLACEABLE, "ov_drd_turret", GetLocation(oD), FALSE);
    if (!GetIsObjectValid(oTur)) { SetLocalNumber(oD, OV_DRD_SLOT_CHARGES, GetLocalNumber(oD, OV_DRD_SLOT_CHARGES) + 1); Ov_DroidSyncOffHide(oD); return; }
    int nHD = Ov_DroidGetLevel(oD); if (nHD < 1) nHD = 1;
    int nInt = GetAbilityModifier(ABILITY_INTELLIGENCE, oD);
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_COM_SPARKS_LARGE), oTur);
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectVisualEffect(VFX_DUR_ELECTRICAL_SPARK), oTur, 1.5);
    AssignCommand(oD, PlaySound("gui_upgrade"));
    AssignCommand(oTur, PlaySound("as_el_arc_01"));
    AssignCommand(oD, DelayCommand(0.0, Ov_DroidTurretTick(oD, oTur, nTier, nHD, nInt, 1)));
}
''')

    # Cap 5 : Ancre Magnetique (2e slot HUD ennemi)
    compile_script("ov_drd_u5", '''#include "ov_inc_droids"
void main()
{
    object oD = OBJECT_SELF;
    if (Ov_GetDroidKind(oD) == 0) oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 5);
    if (nTier < 1) return;
    object oT = GetSpellTargetObject();
    if (!GetIsObjectValid(oT) || GetIsDead(oT) || !GetIsEnemy(oT, oD)) oT = Ov_DroidFindEnemy(oD, 15.0);
    if (!GetIsObjectValid(oT) || !Ov_DroidSpendCharge(oD)) return;
    int nHD = Ov_DroidGetLevel(oD); if (nHD < 1) nHD = 1;
    int nDC = Ov_DroidGetDC(oD);
    float fRad = (nTier >= 3) ? 8.0 : 6.0;
    location lC = GetLocation(oT);
    int nDice = (nHD / 3) > 0 ? (nHD / 3) : 1;
    AssignCommand(oD, SetFacingPoint(GetPosition(oT)));
    AssignCommand(oD, PlaySound("v_bem_stunray"));
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_FNF_GRENADE_ION), oT);
    object oE = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lC, TRUE, OBJECT_TYPE_CREATURE);
    while (GetIsObjectValid(oE))
    {
        if (GetIsEnemy(oE, oD) && !GetIsDead(oE))
        {
            int bSaved = FortitudeSave(oE, nDC, SAVING_THROW_TYPE_NONE, oD);
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_FORCE_PUSH), oE);
            AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(d4(nDice), DAMAGE_TYPE_BLUDGEONING), oE));
            if (!bSaved)
            {
                if (oE != oT)
                {
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectBeam(VFX_BEAM_ION_RAY_02, oT, BODY_NODE_HAND), oE, 0.50);
                    AssignCommand(oE, JumpToLocation(lC));
                }
                if (nTier == 2) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectMovementSpeedDecrease(99), 117), oE, 6.0);
                else if (nTier >= 3)
                {
                    effect eT3 = SetEffectIcon(EffectLinkEffects(EffectMovementSpeedDecrease(99), EffectSavingThrowDecrease(SAVING_THROW_REFLEX, 4)), 117);
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eT3, oE, 9.0);
                }
            }
            else
            {
                if (nTier == 2) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectMovementSpeedDecrease(50), 117), oE, 3.0);
                else if (nTier >= 3) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectSavingThrowDecrease(SAVING_THROW_REFLEX, 2), 117), oE, 6.0);
            }
        }
        oE = GetNextObjectInShape(SHAPE_SPHERE, fRad, lC, TRUE, OBJECT_TYPE_CREATURE);
    }
}
''')

    # Cap 6 : Surcharge Optique (2e slot HUD ennemi)
    compile_script("ov_drd_u6", '''#include "ov_inc_droids"
void main()
{
    object oD = OBJECT_SELF;
    if (Ov_GetDroidKind(oD) == 0) oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 6);
    if (nTier < 1) return;
    object oT = GetSpellTargetObject();
    if (!GetIsObjectValid(oT) || GetIsDead(oT) || !GetIsEnemy(oT, oD)) oT = Ov_DroidFindEnemy(oD, 12.0);
    if (!GetIsObjectValid(oT) || !Ov_DroidSpendCharge(oD)) return;
    int nDC = Ov_DroidGetDC(oD);
    float fDur = (nTier == 1) ? 6.0 : 9.0;
    location lC = GetLocation(oT);
    AssignCommand(oD, SetFacingPoint(GetPosition(oT)));
    AssignCommand(oD, PlaySound("cb_gr_stun"));
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_FNF_GRENADE_STUN), oT);
    object oE = GetFirstObjectInShape(SHAPE_SPHERE, 6.0, lC, TRUE, OBJECT_TYPE_CREATURE);
    while (GetIsObjectValid(oE))
    {
        if (GetIsEnemy(oE, oD) && !GetIsDead(oE))
        {
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_MIND_FORCE), oE);
            if (!ReflexSave(oE, nDC, SAVING_THROW_TYPE_NONE, oD))
            {
                // Pris au depourvu : marque OV_DRD_BOOL_OPTIC_FF (declenche les Attaques sournoises dans Ov_OnDamageHook)
                // + retire min(mod DEX, plafond DEX armure) a la CA + malus Atq T2 (-4) / T3 (-6)
                SetLocalBoolean(oE, OV_DRD_BOOL_OPTIC_FF, TRUE);
                AssignCommand(oD, DelayCommand(fDur, Ov_DroidClearOptic(oE)));
                int nDex = GetAbilityModifier(ABILITY_DEXTERITY, oE);
                int nArmCap = Ov_DroidArmorDexCap(oE);
                if (nDex > nArmCap) nDex = nArmCap;
                effect eF = EffectSkillDecrease(SKILL_AWARENESS, 0);
                int bInit = FALSE;
                if (nDex > 0) { eF = EffectACDecrease(nDex); bInit = TRUE; }
                int nAtkPen = (nTier == 2) ? 4 : ((nTier >= 3) ? 6 : 0);
                if (nAtkPen > 0)
                {
                    effect eA = EffectAttackDecrease(nAtkPen);
                    eF = bInit ? EffectLinkEffects(eF, eA) : eA;
                }
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(eF, 118), oE, fDur);
            }
            else if (nTier >= 3)
            {
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectAttackDecrease(2), 118), oE, 6.0);
            }
        }
        oE = GetNextObjectInShape(SHAPE_SPHERE, 6.0, lC, TRUE, OBJECT_TYPE_CREATURE);
    }
}
''')

    # Cap 7 : Decharge en Chaine (2e slot HUD ennemi)
    compile_script("ov_drd_u7", '''#include "ov_inc_droids"
void main()
{
    object oD = OBJECT_SELF;
    if (Ov_GetDroidKind(oD) == 0) oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 7);
    if (nTier < 1) return;
    object oT = GetSpellTargetObject();
    if (!GetIsObjectValid(oT) || GetIsDead(oT) || !GetIsEnemy(oT, oD)) oT = Ov_DroidFindEnemy(oD, 15.0);
    if (!GetIsObjectValid(oT) || !Ov_DroidSpendCharge(oD)) return;
    int nHD = Ov_DroidGetLevel(oD); if (nHD < 1) nHD = 1;
    int nInt = GetAbilityModifier(ABILITY_INTELLIGENCE, oD);
    int nDC = Ov_DroidGetDC(oD);
    int nDice = (nHD / 2) > 0 ? (nHD / 2) : 1;
    int nMaxT = nTier + 2; // 3 / 4 / 5 cibles max
    int nHit = 0;
    object oPrev = oD;
    AssignCommand(oD, SetFacingPoint(GetPosition(oT)));
    AssignCommand(oD, PlaySound("as_el_arc_03"));
    location lC = GetLocation(oT);
    object oE = GetFirstObjectInShape(SHAPE_SPHERE, 6.0, lC, TRUE, OBJECT_TYPE_CREATURE);
    while (GetIsObjectValid(oE) && nHit < nMaxT)
    {
        if (GetIsEnemy(oE, oD) && !GetIsDead(oE))
        {
            int nDmg = (nTier >= 3) ? d8(nDice) : d6(nDice);
            if (nTier >= 2 && nInt > 0) nDmg += nInt;
            int bHeavy = FALSE;
            object oArm = GetItemInSlot(INVENTORY_SLOT_BODY, oE);
            if (GetIsObjectValid(oArm))
            {
                int bi = GetBaseItemType(oArm);
                if (bi == 42 || bi == 43 || bi == 68) bHeavy = TRUE;
            }
            if (GetRacialType(oE) == RACIAL_TYPE_DROID || (nTier >= 2 && bHeavy))
            {
                nDmg = (nDmg * 3) / 2;
            }
            if (ReflexSave(oE, nDC, SAVING_THROW_TYPE_ELECTRICAL, oD)) nDmg = nDmg / 2;
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectBeam(VFX_BEAM_LIGHTNING_DARK_S, oPrev, BODY_NODE_HAND), oE, 0.65);
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_STUN), oE);
            AssignCommand(oE, PlaySound("as_el_arc_02"));
            AssignCommand(oD, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_ELECTRICAL), oE));
            if (nTier >= 2) AssignCommand(oE, ClearAllActions());
            if (nTier >= 3 && !FortitudeSave(oE, nDC, SAVING_THROW_TYPE_NONE, oD))
            {
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectStunned(), 30), oE, 3.0);
            }
            oPrev = oE;
            nHit += 1;
        }
        oE = GetNextObjectInShape(SHAPE_SPHERE, 6.0, lC, TRUE, OBJECT_TYPE_CREATURE);
    }
}
''')

    # Cap 8 : Dome de Deflection (Console Tactique, Energie uniquement + fleche portrait & Effets positifs 114)
    compile_script("ov_drd_u8", '''#include "ov_inc_droids"
void main()
{
    object oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 8);
    if (nTier < 1 || !Ov_DroidSpendCharge(oD)) return;
    int nHD = Ov_DroidGetLevel(oD); if (nHD < 1) nHD = 1;
    float fRad = (nTier == 1) ? 4.0 : ((nTier == 2) ? 10.0 : 12.0);
    float fDur = (nTier == 1) ? 15.0 : ((nTier == 2) ? 18.0 : 21.0);
    int nAbs = (nTier == 1) ? (20 + 2 * nHD) : ((nTier == 2) ? (30 + 3 * nHD) : (40 + 4 * nHD));

    AssignCommand(oD, PlaySound("gen_shieldbluon"));
    int i = 0;
    while (i < 3)
    {
        object oPM = GetPartyMemberByIndex(i);
        if (GetIsObjectValid(oPM) && !GetIsDead(oPM) && GetDistanceBetween(oD, oPM) <= fRad)
        {
            // En KotOR 2, DAMAGE_TYPE_BLASTER (4096) couvre l'Energie des blasters ET des sabres laser ;
            // on y ajoute ELECTRICAL, FIRE et ION (0 physique).
            effect eRes = EffectDamageResistance(DAMAGE_TYPE_BLASTER, nAbs, nAbs);
            effect eElc = EffectDamageResistance(DAMAGE_TYPE_ELECTRICAL, nAbs, nAbs);
            effect eFir = EffectDamageResistance(DAMAGE_TYPE_FIRE, nAbs, nAbs);
            effect eIon = EffectDamageResistance(DAMAGE_TYPE_ION, nAbs, nAbs);
            effect eLnk = SetEffectIcon(EffectLinkEffects(eRes, EffectLinkEffects(eElc, EffectLinkEffects(eFir, eIon))), 114);
            if (nTier >= 3)
            {
                // Renvoi 25% des degats subis via Ov_OnDamageHook (couvre melee ET tirs a distance)
                // DelayCommand porte par oD (pas par le terminal ov_drd_term detruit a la fermeture)
                SetLocalBoolean(oPM, OV_DRD_BOOL_DOME_REFL, TRUE);
                AssignCommand(oD, DelayCommand(fDur, Ov_DroidClearDomeReflect(oPM)));
            }
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectLinkEffects(EffectVisualEffect(VFX_PRO_FORCE_SHIELD), EffectVisualEffect(VFX_DUR_SHIELD_BLUE_01)), oPM, 3.0);
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eLnk, oPM, fDur);
        }
        i += 1;
    }
}
''')

    # Cap 9 : Rayon Decoupeur (2e slot HUD ennemi, canalise 9 s / 3 rds, droide immo + -4 CA, sans save)
    compile_script("ov_drd_u9", '''#include "ov_inc_droids"
void main()
{
    object oD = OBJECT_SELF;
    if (Ov_GetDroidKind(oD) == 0) oD = Ov_DroidGetActive();
    int nTier = Ov_DroidGetCapTier(oD, 9);
    if (nTier < 1) return;
    object oT = GetSpellTargetObject();
    if (!GetIsObjectValid(oT) || GetIsDead(oT) || !GetIsEnemy(oT, oD)) oT = Ov_DroidFindEnemy(oD, 12.0);
    if (!GetIsObjectValid(oT) || !Ov_DroidSpendCharge(oD)) return;
    int nHD = Ov_DroidGetLevel(oD); if (nHD < 1) nHD = 1;
    int nInt = GetAbilityModifier(ABILITY_INTELLIGENCE, oD);
    effect eSelfPen = SetEffectIcon(EffectLinkEffects(EffectMovementSpeedDecrease(99), EffectACDecrease(4)), 119);
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSelfPen, oD, 9.0);
    Ov_DroidCutTick(oD, oT, nTier, nHD, nInt, 1);
}
''')
