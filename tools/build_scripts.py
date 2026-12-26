#!/usr/bin/env python3
"""KotOR 2 Overhaul — Jalon 3 : Générateur & Compilateur des scripts NWScript (.nss -> .ncs).

Respecte strictement les règles moteur validées (README.md §2–§3) :
  - Bug #7 : NE JAMAIS recompiler `k_ai_master.ncs` — tous les hooks passent par les
    petits wrappers `k_hen_*` / `k_def_*` qui appellent ensuite le vrai `k_ai_master` vanilla.
  - T4 : tous les bonus de CA custom sont additionnés dans un seul `nTotalAC` avant
    un unique `EffectACIncrease(nTotalAC, AC_DODGE_BONUS)`.
  - T-excl : mutualité des 6 Spé Carac assurée par garde-fou `LocalNumber(oTarget, 22)`.
  - Prologue safety : `GetIsPlayerMadeCharacter` vérifié avant tout effet sur le PJ.
  - LocalNumber strictement dans la plage 12–28 (JAMAIS 29).
  - Garde-fou 1×/6s sur le groupe (`LocalNumber 16`) pour éliminer le bug heartbeat ×N.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from pykotor.resource.formats.twoda import read_2da
from pykotor.resource.generics.uti import read_uti

from weapon_taxonomy import build_taxonomy
from build_droid_scripts import build_droid_scripts

ROOT = Path(__file__).resolve().parent.parent
REF_SCRIPTS = ROOT / "_reference" / "scripts"
NWNNSSCOMP = ROOT / "_reference" / "autres_mods" / "Content Pack-57-1-67-1616632489" / "tslpatchdata" / "nwnnsscomp.exe"
OUT_DIR = ROOT / "mods" / "overhaul"
SRC_DIR = OUT_DIR / "src"
STAGE_DIR = OUT_DIR / "_compile_stage"
OVR_DIR = OUT_DIR / "Override"
FEAT_IDS_FILE = OUT_DIR / "feat_ids.json"
SPELL_IDS_FILE = OUT_DIR / "spell_ids.json"
MIRROR_MAP_FILE = OUT_DIR / "baseitem_1m_map.json"


def _prepare_stage() -> None:
    """Prépare un répertoire de compilation contenant nwnnsscomp.exe, nwscript.nss et tous les includes."""
    STAGE_DIR.mkdir(parents=True, exist_ok=True)
    if not (STAGE_DIR / "nwnnsscomp.exe").exists():
        shutil.copy2(NWNNSSCOMP, STAGE_DIR / "nwnnsscomp.exe")
    for inc in REF_SCRIPTS.glob("*.nss"):
        dst = STAGE_DIR / inc.name
        if not dst.exists():
            shutil.copy2(inc, dst)
    for src in SRC_DIR.glob("*.nss"):
        shutil.copy2(src, STAGE_DIR / src.name)


def compile_script(name: str, code: str) -> int:
    src_path = SRC_DIR / f"{name}.nss"
    stage_src = STAGE_DIR / f"{name}.nss"
    out_path = OVR_DIR / f"{name}.ncs"
    src_path.write_text(code, encoding="latin1")
    _prepare_stage()
    stage_src.write_text(code, encoding="latin1")
    if out_path.exists():
        out_path.unlink()
    res = subprocess.run(
        [str(STAGE_DIR / "nwnnsscomp.exe"), "-c", f"{name}.nss", "-o", str(out_path)],
        cwd=str(STAGE_DIR),
        capture_output=True,
        text=True,
    )
    out_txt = (res.stdout or "") + "\n" + (res.stderr or "")
    if res.returncode != 0 or "Error:" in out_txt or "aborted" in out_txt.lower() or not out_path.exists():
        raise RuntimeError(f"nwnnsscomp failed on {name}.nss:\n{out_txt}")
    size = out_path.stat().st_size
    print(f"[OK] {name}.ncs ({size} octets, compilé via nwnnsscomp.exe C++)")
    return size


def _build_dynamic_baseitem_helpers() -> tuple[str, str, str, str, str]:
    """Construit dynamiquement depuis `baseitems.2da` et `baseitem_1m_map.json` :
      1. `Ov_GetArmorBaseDexCap`
      2. `Ov_GetWeaponFamily`
      3. `Ov_IsHeavy2HBaseItem`
      4. `Ov_IsMirror1MBaseItem`
      5. `Ov_IsSonicBaseItem`"""
    bi_path = OVR_DIR / "baseitems.2da"
    bi = read_2da(bi_path) if bi_path.exists() else None
    mirror_map: dict[str, int] = (
        json.loads(MIRROR_MAP_FILE.read_text(encoding="utf-8"))
        if MIRROR_MAP_FILE.exists()
        else {}
    )

    # 1. Plafonds DEX exacts par baseitem d'armure/bure/blindage droïde restrictif
    dex_cap_lines: list[str] = []
    for bi_idx in (38, 39, 40, 41, 42, 43, 66, 67, 68, 98, 99, 102):
        if bi is not None and bi_idx < len(bi):
            row = bi.get_row(bi_idx)
            val = row.get_string("dexbonus").strip()
            lbl = row.get_string("label").strip()
            if val.isdigit():
                dex_cap_lines.append(f"    if (nBase == {bi_idx}) return {int(val)}; // {lbl}")
    dex_cap_body = "\n".join(dex_cap_lines)

    # 2. Familles d'armes (1..8) — taxonomie partagée avec build_items.py (descriptions d'armes)
    tax = build_taxonomy(mirror_map)
    fam_ids: dict[int, list[int]] = tax["fam_ids"]
    heavy_2h_ids: list[int] = tax["heavy_2h_ids"]
    mirror_1m_ids: list[int] = tax["mirror_1m_ids"]
    double_1m_ids: list[int] = tax["double_1m_ids"]

    fam_lines: list[str] = []
    for fam in range(1, 9):
        cond = " || ".join(f"nBI == {i}" for i in fam_ids[fam])
        fam_lines.append(f"    if ({cond}) return {fam};")
    fam_body = "\n".join(fam_lines)

    # 3. Armes 2M non-doubles (Maniement d'Arme Lourde)
    heavy_2h_cond = " || ".join(f"nBI == {i}" for i in heavy_2h_ids)

    # 4. Variantes miroirs 1M Gamoréen II (ne doivent pas déclencher les branches 2M/Double)
    mirror_1m_cond = " || ".join(f"nBI == {i}" for i in mirror_1m_ids) if mirror_1m_ids else "FALSE"

    # 4b. Variantes miroirs 1M des armes Haute Cadence / Double (Option B : +1 atq en main principale uniquement, 0 CA)
    double_1m_cond = " || ".join(f"nBI == {i}" for i in double_1m_ids) if double_1m_ids else "FALSE"

    # 5. Armes soniques (baseitems 17, 22 + Sonic_Rifle_1M)
    sonic_ids = [17, 22]
    if "Sonic_Rifle" in mirror_map:
        sonic_ids.append(mirror_map["Sonic_Rifle"])
    sonic_cond = " || ".join(f"nBI == {i}" for i in sonic_ids)

    return dex_cap_body, fam_body, heavy_2h_cond, mirror_1m_cond, double_1m_cond, sonic_cond


def build_ov_inc_core(fids: dict[str, int], sids: dict[str, int]) -> str:
    dex_cap_body, fam_body, heavy_2h_cond, mirror_1m_cond, double_1m_cond, sonic_cond = _build_dynamic_baseitem_helpers()
    baseitems = read_2da(OVR_DIR / "baseitems.2da")
    attack_base_rows = []
    for index, row in enumerate(baseitems):
        size = row.get_string("weaponsize")
        focus = row.get_string("focfeat")
        if size.isdigit() or focus.isdigit():
            attack_base_rows.append((index, int(size) if size.isdigit() else 0,
                                     int(focus) if focus.isdigit() else -1))
    weapon_size_body = "\n".join(f"    if (nBase == {base}) return {size};"
                                 for base, size, _ in attack_base_rows if size)
    weapon_focus_body = "\n".join(f"    if (nBase == {base}) return {focus};"
                                  for base, _, focus in attack_base_rows if focus > 0)
    intrinsic_attack = {}
    for path in sorted(OVR_DIR.glob("*.uti")):
        uti = read_uti(path)
        tag = uti.tag.lower()
        if not re.fullmatch(r"[a-z0-9_]+", tag):
            continue
        props = [p for p in uti.properties if p.property_name == 38 and p.upgrade_type in (None, 255)]
        if (len(props) == 1 and props[0].cost_table == 2 and props[0].subtype == 0
                and props[0].chance_appear == 100):
            key = uti.base_item, tag
            bonus = props[0].cost_value
            if intrinsic_attack.setdefault(key, bonus) != bonus:
                raise ValueError(f"{path.stem}: conflicting intrinsic attack bonus for {key}")
    intrinsic_attack_body = "\n".join(
        f'    if (nBase == {base} && sTag == "{tag}") return {bonus};'
        for (base, tag), bonus in sorted(intrinsic_attack.items())
    )
    dex_caps = json.loads((OUT_DIR / "armor_dex_caps.json").read_text(encoding="utf-8"))
    intrinsic_dex_body = "\n".join(
        f'    if (nBase == {entry["base_item"]} && sTag == "{entry["tag"]}") return {entry["bonus"]};'
        for entry in dex_caps["intrinsic"]
    )
    underlay_dex_body = "\n".join(
        f"    if (GetItemHasItemProperty(oArmor, {property_id})) return {bonus};"
        for bonus, property_id in sorted(dex_caps["markers"].items(), key=lambda entry: int(entry[0]), reverse=True)
    )
    profiles = json.loads((OUT_DIR / "critical_profiles.json").read_text(encoding="utf-8"))
    profile_code = "\n".join(
        f"    if (nBI == {base}) return {value['threat'] * 100 + value['multiplier']};"
        for base, value in profiles.items() if value["threat"]
    )
    layout = json.loads((OUT_DIR / "critical_properties.json").read_text(encoding="utf-8"))
    cost_code = "\n".join(
        f"    if (nCost == {index}) return "
        + (" + ".join(f"(Random({row['sides']}) + 1)" for _ in range(row["dice"])) if row["dice"] else str(row["flat"]))
        + ";"
        for index, row in enumerate(layout["costs"]) if index
    )
    code = f'''//:: ov_inc_core - KotOR 2 Overhaul Core Library (Passes 1, 2 & 3)

int OV_GAM_1 = {fids["MOD_GAMORREAN_1"]};
int OV_GAM_2 = {fids["MOD_GAMORREAN_2"]};
int OV_GAM_3 = {fids["MOD_GAMORREAN_3"]};
int OV_ECH_1 = {fids["MOD_ECHANI_1"]};
int OV_ECH_2 = {fids["MOD_ECHANI_2"]};
int OV_ECH_3 = {fids["MOD_ECHANI_3"]};
int OV_KRA_1 = {fids["MOD_KRAITH_CON_1"]};
int OV_KRA_2 = {fids["MOD_KRAITH_CON_2"]};
int OV_KRA_3 = {fids["MOD_KRAITH_CON_3"]};
int OV_GAN_1 = {fids["MOD_GAND_1"]};
int OV_GAN_2 = {fids["MOD_GAND_2"]};
int OV_GAN_3 = {fids["MOD_GAND_3"]};
int OV_MAT_1 = {fids["MOD_MATUKAI_SAG_1"]};
int OV_MAT_2 = {fids["MOD_MATUKAI_SAG_2"]};
int OV_MAT_3 = {fids["MOD_MATUKAI_SAG_3"]};
int OV_NOM_1 = {fids["MOD_NOMI_1"]};
int OV_NOM_2 = {fids["MOD_NOMI_2"]};
int OV_NOM_3 = {fids["MOD_NOMI_3"]};

int OV_ARM_L1 = {fids["MOD_ARMOR_LIGHT_1"]};
int OV_ARM_L2 = {fids["MOD_ARMOR_LIGHT_2"]};
int OV_ARM_L3 = {fids["MOD_ARMOR_LIGHT_3"]};
int OV_ARM_M1 = {fids["MOD_ARMOR_MED_1"]};
int OV_ARM_M2 = {fids["MOD_ARMOR_MED_2"]};
int OV_ARM_M3 = {fids["MOD_ARMOR_MED_3"]};
int OV_ARM_H1 = {fids["MOD_ARMOR_HEAVY_1"]};
int OV_ARM_H2 = {fids["MOD_ARMOR_HEAVY_2"]};
int OV_ARM_H3 = {fids["MOD_ARMOR_HEAVY_3"]};

int OV_AMB_1 = {fids["MOD_AMBIDEXTRY_1"]};
int OV_AMB_2 = {fids["MOD_AMBIDEXTRY_2"]};
int OV_AMB_3 = {fids["MOD_AMBIDEXTRY_3"]};
int OV_HVY_1 = {fids["MOD_HEAVY_WEAPON_1"]};
int OV_HVY_2 = {fids["MOD_HEAVY_WEAPON_2"]};
int OV_HVY_3 = {fids["MOD_HEAVY_WEAPON_3"]};
int OV_DUE_1 = {fids["MOD_DUEL_1"]};
int OV_DUE_2 = {fids["MOD_DUEL_2"]};
int OV_DUE_3 = {fids["MOD_DUEL_3"]};
int OV_DBL_1 = {fids["MOD_DOUBLE_WEAPON_1"]};
int OV_DBL_2 = {fids["MOD_DOUBLE_WEAPON_2"]};
int OV_DBL_3 = {fids["MOD_DOUBLE_WEAPON_3"]};

int OV_SP_BLUNT_1 = {fids["MOD_SPEC_BLUNT_1"]};
int OV_SP_BLUNT_2 = {fids["MOD_SPEC_BLUNT_2"]};
int OV_SP_BLUNT_3 = {fids["MOD_SPEC_BLUNT_3"]};
int OV_SP_PRIM_1  = {fids["MOD_SPEC_PRIM_1"]};
int OV_SP_PRIM_2  = {fids["MOD_SPEC_PRIM_2"]};
int OV_SP_PRIM_3  = {fids["MOD_SPEC_PRIM_3"]};
int OV_SP_VIBRO_1 = {fids["MOD_SPEC_VIBRO_1"]};
int OV_SP_VIBRO_2 = {fids["MOD_SPEC_VIBRO_2"]};
int OV_SP_VIBRO_3 = {fids["MOD_SPEC_VIBRO_3"]};
int OV_SP_LASER_1 = {fids["MOD_SPEC_LASER_1"]};
int OV_SP_LASER_2 = {fids["MOD_SPEC_LASER_2"]};
int OV_SP_LASER_3 = {fids["MOD_SPEC_LASER_3"]};
int OV_SP_ASSAULT_1 = {fids["MOD_SPEC_ASSAULT_1"]};
int OV_SP_ASSAULT_2 = {fids["MOD_SPEC_ASSAULT_2"]};
int OV_SP_ASSAULT_3 = {fids["MOD_SPEC_ASSAULT_3"]};
int OV_SP_HEAVY_1   = {fids["MOD_SPEC_HEAVY_1"]};
int OV_SP_HEAVY_2   = {fids["MOD_SPEC_HEAVY_2"]};
int OV_SP_HEAVY_3   = {fids["MOD_SPEC_HEAVY_3"]};
int OV_SP_TAC_1     = {fids["MOD_SPEC_TAC_1"]};
int OV_SP_TAC_2     = {fids["MOD_SPEC_TAC_2"]};
int OV_SP_TAC_3     = {fids["MOD_SPEC_TAC_3"]};
int OV_SP_ASSASSIN_1 = {fids["MOD_SPEC_ASSASSIN_1"]};
int OV_SP_ASSASSIN_2 = {fids["MOD_SPEC_ASSASSIN_2"]};
int OV_SP_ASSASSIN_3 = {fids["MOD_SPEC_ASSASSIN_3"]};

int OV_UNB_1 = {fids["MOD_UNBOUND_FORCE_1"]};
int OV_UNB_2 = {fids["MOD_UNBOUND_FORCE_2"]};
int OV_UNB_3 = {fids["MOD_UNBOUND_FORCE_3"]};

int OV_PREST_MAGE   = {fids["MOD_PRESTIGE_MAGE"]};
int OV_PREST_HYB    = {fids["MOD_PRESTIGE_HYBRID"]};
int OV_PREST_MART   = {fids["MOD_PRESTIGE_MARTIAL"]};
int OV_BOSS_RD      = {fids["MOD_BOSS_RD"]};
int OV_BATTLE_PRECOG = {fids["MOD_BATTLE_PRECOG"]};

int OV_SP_DEATH_FEAST = {sids["FORCE_POWER_DEATH_FEAST"]};
int OV_SP_SCAR_1      = {sids["FORCE_POWER_FORCE_SCAR_I"]};
int OV_SP_SCAR_2      = {sids["FORCE_POWER_FORCE_SCAR_II"]};
int OV_SP_SCAR_3      = {sids["FORCE_POWER_FORCE_SCAR_III"]};
int OV_FORM_ATARU     = {sids["OV_FORM_SABER_IV_ATARU"]};
// Refonte Droides : 3x3 Dons uniques (T3-M4, G0-T0, HK-47)
int OV_T3_U1   = {fids["MOD_T3_UNIQUE_1"]};
int OV_T3_U2   = {fids["MOD_T3_UNIQUE_2"]};
int OV_T3_U3   = {fids["MOD_T3_UNIQUE_3"]};
int OV_G0T0_U1 = {fids["MOD_G0T0_UNIQUE_1"]};
int OV_G0T0_U2 = {fids["MOD_G0T0_UNIQUE_2"]};
int OV_G0T0_U3 = {fids["MOD_G0T0_UNIQUE_3"]};
int OV_HK47_U1 = {fids["MOD_HK47_UNIQUE_1"]};
int OV_HK47_U2 = {fids["MOD_HK47_UNIQUE_2"]};
int OV_HK47_U3 = {fids["MOD_HK47_UNIQUE_3"]};

// Dons utilitaires refondus (Infiltrateur I-II, Sapeur I-II, Emissaire I-II)
int OV_INFIL_1  = {fids["MOD_INFILTRATOR_1"]};
int OV_INFIL_2  = {fids["MOD_INFILTRATOR_2"]};
int OV_SAPPER_1 = {fids["MOD_SAPPER_1"]};
int OV_SAPPER_2 = {fids["MOD_SAPPER_2"]};
int OV_EMISS_1  = {fids["MOD_EMISSARY_1"]};
int OV_EMISS_2  = {fids["MOD_EMISSARY_2"]};

#include "ov_inc_droids"

// 0=sans/robe, 1=legere, 2=moyenne, 3=lourde
int Ov_GetArmorTier(object oTarget)
{{
    object oArmor = GetItemInSlot(INVENTORY_SLOT_BODY, oTarget);
    if (!GetIsObjectValid(oArmor)) return 0;
    int nBase = GetBaseItemType(oArmor);
    if (nBase == 38 || nBase == 39 || nBase == 98 || nBase == 102) return 1;
    if (nBase == 40 || nBase == 41) return 2;
    if (nBase == 42 || nBase == 43) return 3;
    return 0;
}}

int Ov_GetArmorBaseDexCap(int nBase)
{{
{dex_cap_body}
    return -1;
}}

int Ov_GetIntrinsicArmorDexBonus(object oArmor, int nBase)
{{
    // The tagged amount also covers armor instances saved before D3.
    string sTag = GetStringLowerCase(GetTag(oArmor));
{intrinsic_dex_body}
    return 0;
}}

int Ov_GetMountedUnderlayDexBonus(object oArmor)
{{
    // A single underlay slot. Its marker is copied and removed with property 68.
{underlay_dex_body}
    return 0;
}}

int Ov_GetArmorDexCap(object oTarget)
{{
    object oArmor = GetItemInSlot(INVENTORY_SLOT_BODY, oTarget);
    if (!GetIsObjectValid(oArmor)) return -1;
    int nBase = GetBaseItemType(oArmor);
    int nCap = Ov_GetArmorBaseDexCap(nBase);
    if (nCap < 0 || !GetItemHasItemProperty(oArmor, 68)) return nCap;
    return nCap + Ov_GetIntrinsicArmorDexBonus(oArmor, nBase) + Ov_GetMountedUnderlayDexBonus(oArmor);
}}

int Ov_GetEchaniDexCompensation(object oTarget, int nDex)
{{
    int nCap = Ov_GetArmorDexCap(oTarget);
    if (nCap < 0 || nDex <= nCap) return 0;
    return nDex - nCap;
}}

int Ov_GetWeaponFamily(int nBI)
{{
{fam_body}
    return 0;
}}

int Ov_IsRangedBaseItem(int nBI)
{{
    int nFam = Ov_GetWeaponFamily(nBI);
    return (nFam >= 5 && nFam <= 8);
}}

int Ov_IsDoubleBaseItem(int nBI)
{{
    return (nBI == 0 || nBI == 6 || nBI == 7 || nBI == 9 || nBI == 23 || nBI == 24 || nBI == 78 || nBI == 79);
}}

int Ov_IsHeavy2HBaseItem(int nBI)
{{
    return ({heavy_2h_cond});
}}

int Ov_IsMirror1MBaseItem(int nBI)
{{
    return ({mirror_1m_cond});
}}

int Ov_IsDouble1MMirrorBaseItem(int nBI)
{{
    return ({double_1m_cond});
}}

int Ov_IsSonicBaseItem(int nBI)
{{
    return ({sonic_cond});
}}

int Ov_GetCriticalProfile(int nBI)
{{
{profile_code}
    return 0;
}}

int Ov_RollMassiveCriticalCost(int nCost)
{{
{cost_code}
    return 0;
}}

int Ov_RollMassiveCriticals(object oWeapon)
{{
    if (!GetIsObjectValid(oWeapon)) return 0;
    int nDamage = 0;
    int nGroup = 0;
    while (nGroup < {layout["groups"]})
    {{
        int nCost = 1;
        while (nCost < {len(layout["costs"])})
        {{
            int nProperty = {layout["first_property"]} + nGroup * {len(layout["costs"])} + nCost;
            if (GetItemHasItemProperty(oWeapon, nProperty)) nDamage += Ov_RollMassiveCriticalCost(nCost);
            nCost++;
        }}
        nGroup++;
    }}
    return nDamage;
}}

int Ov_IsPartyMember(object oTarget)
{{
    if (!GetIsObjectValid(oTarget)) return FALSE;
    if (oTarget == GetFirstPC()) return TRUE;
    if (oTarget == GetPartyMemberByIndex(0) || oTarget == GetPartyMemberByIndex(1) || oTarget == GetPartyMemberByIndex(2)) return TRUE;
    return FALSE;
}}

// Verifie si le Cristal personnel (prop 62) est effectivement monte dans un sabre tenu en main
int Ov_HasPersonalCrystal(object oPC)
{{
    if (!GetIsObjectValid(oPC) || oPC != GetFirstPC()) return FALSE;
    object oR = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oPC);
    if (GetIsObjectValid(oR) && GetItemHasItemProperty(oR, 62)) return TRUE;
    object oL = GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, oPC);
    if (GetIsObjectValid(oL) && GetItemHasItemProperty(oL, 62)) return TRUE;
    return FALSE;
}}

// Detection Boss Set_4 / Set_5 (marqueur MOD_BOSS_RD ou tag des boss multi-modules)
int Ov_IsBoss(object oTarget)
{{
    if (!GetIsObjectValid(oTarget) || Ov_IsPartyMember(oTarget)) return FALSE;
    if (GetHasFeat(OV_BOSS_RD, oTarget)) return TRUE;
    string sTag = GetStringLowerCase(GetTag(oTarget));
    if (sTag == "darthsion" || sTag == "darthnihilus" || sTag == "nihilus" || sTag == "atris" || sTag == "kreia") return TRUE;
    if (sTag == "vaklu" || sTag == "kavar" || sTag == "vrook" || sTag == "npc_vrook" || sTag == "zezkaiel") return TRUE;
    if (sTag == "jedimaster1" || sTag == "jedimaster2" || sTag == "jedimaster3" || sTag == "jedimaster4") return TRUE;
    if (sTag == "npc_azkul" || sTag == "hk50" || sTag == "hk501" || sTag == "hk502" || sTag == "hk503" || sTag == "hk51_1") return TRUE;
    if (sTag == "sister" || sTag == "tobin" || sTag == "talia" || sTag == "kadron" || sTag == "xarga") return TRUE;
    if (sTag == "npc_dopak" || sTag == "npc_gerevick" || sTag == "npc_saedhe" || sTag == "npc_zherron") return TRUE;
    if (sTag == "overseer" || sTag == "thugboss" || sTag == "ritual_leader" || sTag == "recapt" || sTag == "samhan") return TRUE;
    if (sTag == "va_officer" || sTag == "g_darkjedi03" || sTag == "g_darkjedi04" || sTag == "g_sithcomm02") return TRUE;
    if (sTag == "fuel_sith" || sTag == "g0t0droid" || sTag == "tdroid" || sTag == "boma_young") return TRUE;
    return FALSE;
}}

// Garde-fou de mutualite des 6 Spe Carac (LocalNumber 22 : 1=GAM, 2=ECH, 3=KRA, 4=GAN, 5=MAT, 6=NOM)
int Ov_GetActiveCaracTree(object oTarget)
{{
    int nTree = GetLocalNumber(oTarget, 22);
    if (nTree > 0) return nTree;
    if (GetHasFeat(OV_GAM_1, oTarget) || GetHasFeat(OV_GAM_2, oTarget) || GetHasFeat(OV_GAM_3, oTarget)) nTree = 1;
    else if (GetHasFeat(OV_ECH_1, oTarget) || GetHasFeat(OV_ECH_2, oTarget) || GetHasFeat(OV_ECH_3, oTarget)) nTree = 2;
    else if (GetHasFeat(OV_KRA_1, oTarget) || GetHasFeat(OV_KRA_2, oTarget) || GetHasFeat(OV_KRA_3, oTarget)) nTree = 3;
    else if (GetHasFeat(OV_GAN_1, oTarget) || GetHasFeat(OV_GAN_2, oTarget) || GetHasFeat(OV_GAN_3, oTarget)) nTree = 4;
    else if (GetHasFeat(OV_MAT_1, oTarget) || GetHasFeat(OV_MAT_2, oTarget) || GetHasFeat(OV_MAT_3, oTarget)) nTree = 5;
    else if (GetHasFeat(OV_NOM_1, oTarget) || GetHasFeat(OV_NOM_2, oTarget) || GetHasFeat(OV_NOM_3, oTarget)) nTree = 6;
    if (nTree > 0) SetLocalNumber(oTarget, 22, nTree);
    return nTree;
}}

// Matukai II : punition mod. SAG en degats directs quand la cible reussit une sauvegarde
void Ov_CheckMatukaiPunish(object oDefender, object oAttacker)
{{
    if (!GetIsObjectValid(oDefender) || !GetIsObjectValid(oAttacker)) return;
    if (oDefender == oAttacker || GetIsDead(oDefender) || GetIsDead(oAttacker)) return;
    if (!GetIsEnemy(oDefender, oAttacker)) return;
    if (Ov_GetActiveCaracTree(oDefender) == 5 && GetHasFeat(OV_MAT_2, oDefender))
    {{
        int nWis = GetAbilityModifier(ABILITY_WISDOM, oDefender);
        if (nWis > 0)
        {{
            AssignCommand(oDefender, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nWis, DAMAGE_TYPE_BLUDGEONING), oAttacker));
        }}
    }}
}}

void Ov_RemoveOldPassives(object oTarget)
{{
    effect e = GetFirstEffect(oTarget);
    while (GetIsEffectValid(e))
    {{
        if (GetEffectSubType(e) == SUBTYPE_EXTRAORDINARY && GetEffectDurationType(e) == DURATION_TYPE_PERMANENT)
        {{
            RemoveEffect(oTarget, e);
        }}
        e = GetNextEffect(oTarget);
    }}
}}

int Ov_ConsumeStealthAmbush(object oTarget)
{{
    int bFound = FALSE;
    effect e = GetFirstEffect(oTarget);
    while (GetIsEffectValid(e))
    {{
        if (GetEffectSubType(e) == SUBTYPE_SUPERNATURAL && GetEffectType(e) == EFFECT_TYPE_ATTACK_INCREASE)
        {{
            RemoveEffect(oTarget, e);
            bFound = TRUE;
        }}
        e = GetNextEffect(oTarget);
    }}
    return bFound;
}}

void Ov_ApplyStealthAmbush(object oTarget)
{{
    Ov_ConsumeStealthAmbush(oTarget);
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SupernaturalEffect(EffectAttackIncrease(50)), oTarget, 6.0);
}}

// Capsule fumigene tactique (ov_smoke_gren) : cooldown 30 s par personnage (LocalBoolean 25)
const int OV_BOOL_SMOKE_CD = 25;
// Refonte Droides : remise initiale des 3 interfaces terminee (LocalBoolean 29)
const int OV_BOOL_DRD_CONSOLES_GIVEN = 29;
// Cooldowns des 3 objets infinis R2 (Infiltrateur II / Sapeur II / Emissaire II)
const int OV_BOOL_INFIL_CD  = 30;
const int OV_BOOL_SAPPER_CD = 31;
const int OV_BOOL_EMISS_CD  = 32;
// Ataru C (marque unique -5 Atq 60s tous porteurs confondus)
const int OV_BOOL_ATARU_MARKED = 36;
const int OV_BOOL_ATARU_ACTIVE = 37;

void Ov_RefreshPassives(object oTarget);

int Ov_IsAtaruActive(object oCreature)
{{
    if (!GetIsObjectValid(oCreature) || GetIsDead(oCreature)) return FALSE;
    if (!IsFormActive(oCreature, OV_FORM_ATARU)) return FALSE;
    object oMain = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oCreature);
    if (!GetIsObjectValid(oMain)) return FALSE;
    return Ov_GetWeaponFamily(GetBaseItemType(oMain)) == 4;
}}

object Ov_AtaruGetMarkCreator(object oTarget)
{{
    if (!GetIsObjectValid(oTarget)) return OBJECT_INVALID;
    effect e = GetFirstEffect(oTarget);
    while (GetIsEffectValid(e))
    {{
        if (GetEffectSubType(e) == SUBTYPE_SUPERNATURAL && GetEffectType(e) == EFFECT_TYPE_ATTACK_DECREASE)
            return GetEffectCreator(e);
        e = GetNextEffect(oTarget);
    }}
    return OBJECT_INVALID;
}}

int Ov_AtaruHasMarkEffect(object oTarget)
{{
    return GetIsObjectValid(Ov_AtaruGetMarkCreator(oTarget));
}}

void Ov_AtaruRemoveMark(object oTarget)
{{
    if (!GetIsObjectValid(oTarget)) return;
    effect e = GetFirstEffect(oTarget);
    while (GetIsEffectValid(e))
    {{
        if (GetEffectSubType(e) == SUBTYPE_SUPERNATURAL && GetEffectType(e) == EFFECT_TYPE_ATTACK_DECREASE)
        {{
            RemoveEffect(oTarget, e);
        }}
        e = GetNextEffect(oTarget);
    }}
    if (GetLocalBoolean(oTarget, OV_BOOL_ATARU_MARKED)) SetLocalBoolean(oTarget, OV_BOOL_ATARU_MARKED, FALSE);
}}

object Ov_AtaruFindMarkedEnemy(object oArea)
{{
    if (!GetIsObjectValid(oArea)) return OBJECT_INVALID;
    object oCre = GetFirstObjectInArea(oArea, OBJECT_TYPE_CREATURE);
    while (GetIsObjectValid(oCre))
    {{
        if (!Ov_IsPartyMember(oCre) && (GetLocalBoolean(oCre, OV_BOOL_ATARU_MARKED) || Ov_AtaruHasMarkEffect(oCre)))
            return oCre;
        oCre = GetNextObjectInArea(oArea, OBJECT_TYPE_CREATURE);
    }}
    return OBJECT_INVALID;
}}

void Ov_AtaruSync()
{{
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC)) return;
    object oArea = GetArea(oPC);
    if (!GetIsObjectValid(oArea)) return;
    object oCre = GetFirstObjectInArea(oArea, OBJECT_TYPE_CREATURE);
    while (GetIsObjectValid(oCre))
    {{
        if (!Ov_IsPartyMember(oCre))
        {{
            int bFlag = GetLocalBoolean(oCre, OV_BOOL_ATARU_MARKED);
            object oCreator = Ov_AtaruGetMarkCreator(oCre);
            if (GetIsObjectValid(oCreator))
            {{
                if (!Ov_IsAtaruActive(oCreator) || GetIsDead(oCre))
                    Ov_AtaruRemoveMark(oCre);
            }}
            else if (bFlag)
            {{
                SetLocalBoolean(oCre, OV_BOOL_ATARU_MARKED, FALSE);
            }}
        }}
        oCre = GetNextObjectInArea(oArea, OBJECT_TYPE_CREATURE);
    }}
}}

void Ov_AtaruApplyNow(object oCandidate)
{{
    object oBearer = OBJECT_SELF;
    if (!Ov_IsAtaruActive(oBearer)) return;
    if (!GetIsObjectValid(oCandidate) || GetIsDead(oCandidate)) return;
    if (Ov_IsPartyMember(oCandidate) || !GetIsEnemy(oCandidate, oBearer)) return;
    if (Ov_AtaruHasMarkEffect(oCandidate))
    {{
        SetLocalBoolean(oCandidate, OV_BOOL_ATARU_MARKED, TRUE);
        return;
    }}
    if (GetIsImmune(oCandidate, IMMUNITY_TYPE_ATTACK_DECREASE)) return;
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SupernaturalEffect(EffectAttackDecrease(5)), oCandidate, 60.0);
    if (!Ov_AtaruHasMarkEffect(oCandidate)) return;
    object oArea = GetArea(oBearer);
    if (GetIsObjectValid(oArea))
    {{
        object oOther = GetFirstObjectInArea(oArea, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oOther))
        {{
            if (oOther != oCandidate && !Ov_IsPartyMember(oOther)
                && (GetLocalBoolean(oOther, OV_BOOL_ATARU_MARKED) || Ov_AtaruHasMarkEffect(oOther)))
            {{
                Ov_AtaruRemoveMark(oOther);
            }}
            oOther = GetNextObjectInArea(oArea, OBJECT_TYPE_CREATURE);
        }}
    }}
    SetLocalBoolean(oCandidate, OV_BOOL_ATARU_MARKED, TRUE);
}}

void Ov_ClearSmokeCD(object oTarget)
{{
    if (GetIsObjectValid(oTarget)) SetLocalBoolean(oTarget, OV_BOOL_SMOKE_CD, FALSE);
}}

void Ov_ClearUtilCD(object oTarget, int nBoolSlot)
{{
    if (GetIsObjectValid(oTarget)) SetLocalBoolean(oTarget, nBoolSlot, FALSE);
}}

int Ov_HasQoLSpeedEffect(object oTarget)
{{
    effect e = GetFirstEffect(oTarget);
    while (GetIsEffectValid(e))
    {{
        if (GetEffectSubType(e) == SUBTYPE_EXTRAORDINARY && GetEffectType(e) == EFFECT_TYPE_MOVEMENT_SPEED_INCREASE)
            return TRUE;
        e = GetNextEffect(oTarget);
    }}
    return FALSE;
}}

void Ov_EnsureUtilItem(object oOwner, string sResRef)
{{
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC)) return;
    if (!GetIsObjectValid(GetItemPossessedBy(oPC, sResRef)))
    {{
        CreateItemOnObject(sResRef, oPC, 1, TRUE);
    }}
}}

void Ov_EnsureDroidConsoles(object oPC)
{{
    string sConsole = "ov_drd_console";
    int bGranted = GetLocalBoolean(oPC, OV_BOOL_DRD_CONSOLES_GIVEN);
    int nDroids = 0;
    int nEquipped = 0;
    int i;
    for (i = 0; i < 3; i++)
    {{
        object oMember = GetPartyMemberByIndex(i);
        if (Ov_GetDroidKind(oMember) != 0)
        {{
            nDroids++;
            object oBelt = GetItemInSlot(INVENTORY_SLOT_BELT, oMember);
            if (GetIsObjectValid(oBelt) && GetTag(oBelt) == sConsole) nEquipped++;
        }}
    }}

    // Apres la remise initiale, couvrir seulement les droides du groupe actif
    // pour conserver les exemplaires portes par des compagnons restes a bord.
    int nMissing = (bGranted ? nDroids : 3) - nEquipped;
    if (bGranted && nMissing <= 0) return;

    object oItem = GetFirstItemInInventory(oPC);
    while (nMissing > 0 && GetIsObjectValid(oItem))
    {{
        if (GetTag(oItem) == sConsole) nMissing -= GetItemStackSize(oItem);
        oItem = GetNextItemInInventory(oPC);
    }}
    while (nMissing > 0)
    {{
        if (!GetIsObjectValid(CreateItemOnObject(sConsole, oPC, 1, TRUE))) return;
        nMissing--;
    }}
    if (!bGranted) SetLocalBoolean(oPC, OV_BOOL_DRD_CONSOLES_GIVEN, TRUE);
}}

void Ov_PollStealth()
{{
    Ov_AtaruSync();
    object oPCAtaru = GetFirstPC();
    object oCurMarked = GetIsObjectValid(oPCAtaru) ? Ov_AtaruFindMarkedEnemy(GetArea(oPCAtaru)) : OBJECT_INVALID;
    object oCurOwner = GetIsObjectValid(oCurMarked) ? Ov_AtaruGetMarkCreator(oCurMarked) : OBJECT_INVALID;

    int i = 0;
    while (i < 3)
    {{
        object oPM = GetPartyMemberByIndex(i);
        if (GetIsObjectValid(oPM) && !GetIsDead(oPM))
        {{
            if (IsStealthed(oPM))
            {{
                Ov_ApplyStealthAmbush(oPM);
            }}
            int bAtaruNow = Ov_IsAtaruActive(oPM);
            if (bAtaruNow != GetLocalBoolean(oPM, OV_BOOL_ATARU_ACTIVE))
            {{
                SetLocalBoolean(oPM, OV_BOOL_ATARU_ACTIVE, bAtaruNow);
                Ov_RefreshPassives(oPM);
                if (!bAtaruNow) Ov_AtaruSync();
            }}
            if (bAtaruNow)
            {{
                object oATgt = GetAttackTarget(oPM);
                if (GetIsObjectValid(oATgt) && !GetIsDead(oATgt) && !Ov_IsPartyMember(oATgt) && GetIsEnemy(oATgt, oPM))
                {{
                    if (!Ov_AtaruHasMarkEffect(oATgt) && (!GetIsObjectValid(oCurMarked) || oCurOwner == oPM))
                    {{
                        AssignCommand(oPM, Ov_AtaruApplyNow(oATgt));
                    }}
                }}
            }}
            // Don QoL (196) : coupe instantanement le boost vitesse en combat ou sous Vitesse de Force
            if (GetHasFeat(196, oPM))
            {{
                int bWantSpd = !GetIsInCombat(oPM)
                    && !GetHasSpellEffect(8, oPM)
                    && !GetHasSpellEffect(34, oPM)
                    && !GetHasSpellEffect(37, oPM);
                int bHasSpd = Ov_HasQoLSpeedEffect(oPM);
                if (bWantSpd != bHasSpd)
                {{
                    effect e = GetFirstEffect(oPM);
                    while (GetIsEffectValid(e))
                    {{
                        if (GetEffectSubType(e) == SUBTYPE_EXTRAORDINARY && GetEffectType(e) == EFFECT_TYPE_MOVEMENT_SPEED_INCREASE)
                            RemoveEffect(oPM, e);
                        e = GetNextEffect(oPM);
                    }}
                    if (bWantSpd)
                    {{
                        ApplyEffectToObject(DURATION_TYPE_PERMANENT, ExtraordinaryEffect(EffectMovementSpeedIncrease(99)), oPM);
                    }}
                }}
            }}
        }}
        i += 1;
    }}
}}

void Ov_EnsureAutoGrants(object oTarget)
{{
    if (!Ov_IsPartyMember(oTarget)) return;
    int nHD = GetHitDice(oTarget);
    object oPC = GetFirstPC();

    // 1. Exceptions compagnons Kreia / Visas Niv. 15+
    if (GetSpellAcquired(261, oTarget))
    {{
        if (!GetSpellAcquired(OV_FORM_ATARU, oTarget)) GrantSpell(OV_FORM_ATARU, oTarget);
        if (IsFormActive(oTarget, 261)) SetCurrentForm(oTarget, OV_FORM_ATARU);
    }}
    if (oTarget != oPC && nHD >= 15)
    {{
        string sTag = GetStringLowerCase(GetTag(oTarget));
        if (sTag == "kreia" && !GetHasFeat(OV_PREST_MAGE, oTarget))
        {{
            GrantFeat(OV_PREST_MAGE, oTarget);
        }}
        else if ((sTag == "visasmarr" || sTag == "visas") && !GetHasFeat(OV_PREST_HYB, oTarget))
        {{
            GrantFeat(OV_PREST_HYB, oTarget);
        }}
    }}

    // 2. Octroi automatique 1/5/9 des pouvoirs de prestige (fiable meme sur sauvegardes existantes)
    int nJWM = GetLevelByClass(CLASS_TYPE_JEDIWEAPONMASTER, oTarget);
    if (nJWM >= 1 && !GetHasSpell(OV_SP_SCAR_1, oTarget)) GrantSpell(OV_SP_SCAR_1, oTarget);
    if (nJWM >= 5 && !GetHasSpell(OV_SP_SCAR_2, oTarget)) GrantSpell(OV_SP_SCAR_2, oTarget);
    if (nJWM >= 9 && !GetHasSpell(OV_SP_SCAR_3, oTarget)) GrantSpell(OV_SP_SCAR_3, oTarget);

    int nSMA = GetLevelByClass(CLASS_TYPE_SITHMARAUDER, oTarget);
    if (nSMA >= 1 && !GetHasSpell(164, oTarget)) GrantSpell(164, oTarget);
    if (nSMA >= 5 && !GetHasSpell(165, oTarget)) GrantSpell(165, oTarget);
    if (nSMA >= 9 && !GetHasSpell(166, oTarget)) GrantSpell(166, oTarget);

    int nJMA = GetLevelByClass(CLASS_TYPE_JEDIMASTER, oTarget);
    if (nJMA >= 1 && !GetHasSpell(167, oTarget)) GrantSpell(167, oTarget);
    if (nJMA >= 5 && !GetHasSpell(168, oTarget)) GrantSpell(168, oTarget);
    if (nJMA >= 9 && !GetHasSpell(169, oTarget)) GrantSpell(169, oTarget);

    int nSLD = GetLevelByClass(CLASS_TYPE_SITHLORD, oTarget);
    if (nSLD >= 1 && !GetHasSpell(144, oTarget)) GrantSpell(144, oTarget);
    if (nSLD >= 5 && !GetHasSpell(145, oTarget)) GrantSpell(145, oTarget);
    if (nSLD >= 9 && !GetHasSpell(146, oTarget)) GrantSpell(146, oTarget);

    int nSAS = GetLevelByClass(CLASS_TYPE_SITHASSASSIN, oTarget);
    if (nSAS >= 1 && !GetHasSpell(156, oTarget)) GrantSpell(156, oTarget);
    if (nSAS >= 5 && !GetHasSpell(157, oTarget)) GrantSpell(157, oTarget);
    if (nSAS >= 9 && !GetHasSpell(158, oTarget)) GrantSpell(158, oTarget);

    int nJWA = GetLevelByClass(CLASS_TYPE_JEDIWATCHMAN, oTarget);
    if (nJWA >= 1 && !GetHasFeat(OV_UNB_1, oTarget)) GrantFeat(OV_UNB_1, oTarget);
    if (nJWA >= 5 && !GetHasFeat(OV_UNB_2, oTarget)) GrantFeat(OV_UNB_2, oTarget);
    if (nJWA >= 9 && !GetHasFeat(OV_UNB_3, oTarget)) GrantFeat(OV_UNB_3, oTarget);

    // 3. Furtivite sans ceinture & Course furtive (Armure Tactique I-II et Spectre de la Force I)
    if (GetHasFeat(OV_ARM_M1, oTarget) || GetHasSpell(156, oTarget))
    {{
        if (!GetHasFeat(FEAT_PERSONAL_CLOAKING_SHIELD, oTarget)) GrantFeat(FEAT_PERSONAL_CLOAKING_SHIELD, oTarget);
    }}
    if (GetHasFeat(OV_ARM_M2, oTarget) || GetHasSpell(156, oTarget))
    {{
        if (!GetHasFeat(FEAT_STEALTH_RUN, oTarget)) GrantFeat(FEAT_STEALTH_RUN, oTarget);
    }}

    // 4. Tir d'Assaut II (Combat rapproche) & Tir Assassin II (Attaque sournoise native flanquement)
    if (GetHasFeat(OV_SP_ASSAULT_2, oTarget))
    {{
        if (!GetHasFeat(FEAT_CLOSE_COMBAT, oTarget)) GrantFeat(FEAT_CLOSE_COMBAT, oTarget);
        if (!GetHasFeat(140, oTarget)) GrantFeat(140, oTarget); // FEAT_IMPROVED_CLOSE_COMBAT
    }}
    if (GetHasFeat(OV_SP_ASSASSIN_2, oTarget))
    {{
        if (!GetHasFeat(FEAT_SNEAK_ATTACK_1D6, oTarget)) GrantFeat(FEAT_SNEAK_ATTACK_1D6, oTarget);
    }}

    // 5. Adaptateur Gamorreen II (objet reutilisable bascule 2M / 1M + ShowUpgradeScreen)
    // Auto-migre UNE SEULE FOIS (via LocalBoolean 21, sans conflit avec LocalNumber 14 !)
    if (Ov_GetActiveCaracTree(oTarget) == 1 && GetHasFeat(OV_GAM_2, oTarget))
    {{
        object oAd = GetItemPossessedBy(oPC, "ov_gam_adapt");
        int bMig = GetLocalBoolean(oPC, 21);
        int bHad = GetIsObjectValid(oAd);
        if (bHad && (GetBaseItemType(oAd) != 54 || !bMig))
        {{
            DestroyObject(oAd);
            oAd = OBJECT_INVALID;
        }}
        if (!GetIsObjectValid(oAd))
        {{
            SetLocalBoolean(oPC, 21, TRUE);
            CreateItemOnObject("ov_gam_adapt", oPC, 1, bHad || bMig);
        }}
        else if (!bMig)
        {{
            SetLocalBoolean(oPC, 21, TRUE);
        }}
    }}

    // 6. Le script d'octroi est compile avec l'index de spells.2da obtenu a l'installation.
    if (oTarget == oPC) ExecuteScript("ov_scan_grant", oPC);

    // 7. Refonte Droides : octroi automatique des 3 Dons Uniques (T3-M4, G0-T0, HK-47) + Sneak Attack HK-47
    int nDK = Ov_GetDroidKind(oTarget);
    int nDHD = (nDK > 0) ? Ov_DroidGetLevel(oTarget) : nHD;
    if (nDK == 1)
    {{
        if (nDHD >= 1  && !GetHasFeat(OV_T3_U1, oTarget)) GrantFeat(OV_T3_U1, oTarget);
        if (nDHD >= 10 && !GetHasFeat(OV_T3_U2, oTarget)) GrantFeat(OV_T3_U2, oTarget);
        if (nDHD >= 18 && !GetHasFeat(OV_T3_U3, oTarget)) GrantFeat(OV_T3_U3, oTarget);
    }}
    else if (nDK == 2)
    {{
        if (nDHD >= 1  && !GetHasFeat(OV_G0T0_U1, oTarget)) GrantFeat(OV_G0T0_U1, oTarget);
        if (nDHD >= 10 && !GetHasFeat(OV_G0T0_U2, oTarget)) GrantFeat(OV_G0T0_U2, oTarget);
        if (nDHD >= 18 && !GetHasFeat(OV_G0T0_U3, oTarget)) GrantFeat(OV_G0T0_U3, oTarget);
    }}
    else if (nDK == 3)
    {{
        if (nDHD >= 1  && !GetHasFeat(OV_HK47_U1, oTarget)) GrantFeat(OV_HK47_U1, oTarget);
        if (nDHD >= 11 && !GetHasFeat(OV_HK47_U2, oTarget)) GrantFeat(OV_HK47_U2, oTarget);
        if (nDHD >= 17 && !GetHasFeat(OV_HK47_U3, oTarget)) GrantFeat(OV_HK47_U3, oTarget);
        if (nDHD >= 1  && !GetHasFeat(FEAT_SNEAK_ATTACK_1D6, oTarget)) GrantFeat(FEAT_SNEAK_ATTACK_1D6, oTarget);
        if (nDHD >= 11 && !GetHasFeat(FEAT_SNEAK_ATTACK_2D6, oTarget)) GrantFeat(FEAT_SNEAK_ATTACK_2D6, oTarget);
        if (nDHD >= 17 && !GetHasFeat(FEAT_SNEAK_ATTACK_3D6, oTarget)) GrantFeat(FEAT_SNEAK_ATTACK_3D6, oTarget);
    }}

    // 8. Don QoL hors combat (196) -> accorde 143 (REGENERATE_FORCE_POINTS) en coulisses
    if (GetHasFeat(196, oTarget) && !GetHasFeat(143, oTarget))
    {{
        GrantFeat(143, oTarget);
    }}

    // 9. Nouveaux dons utilitaires R1/R2 : competences de classe (183..189) + objets infinis R2 (anti-doublon)
    if (GetHasFeat(OV_INFIL_1, oTarget))
    {{
        if (!GetHasFeat(184, oTarget)) GrantFeat(184, oTarget); // CLASS_SKILL_COMPUTER_USE
        if (!GetHasFeat(187, oTarget)) GrantFeat(187, oTarget); // CLASS_SKILL_SECURITY
        if (!GetHasFeat(188, oTarget)) GrantFeat(188, oTarget); // CLASS_SKILL_STEALTH
    }}
    if (GetHasFeat(OV_INFIL_2, oTarget)) Ov_EnsureUtilItem(oTarget, "ov_u_shield");

    if (GetHasFeat(OV_SAPPER_1, oTarget))
    {{
        if (!GetHasFeat(183, oTarget)) GrantFeat(183, oTarget); // CLASS_SKILL_AWARENESS
        if (!GetHasFeat(185, oTarget)) GrantFeat(185, oTarget); // CLASS_SKILL_DEMOLITIONS
        if (!GetHasFeat(186, oTarget)) GrantFeat(186, oTarget); // CLASS_SKILL_REPAIR
    }}
    if (GetHasFeat(OV_SAPPER_2, oTarget)) Ov_EnsureUtilItem(oTarget, "ov_u_gren");

    if (GetHasFeat(OV_EMISS_1, oTarget))
    {{
        if (!GetHasFeat(189, oTarget)) GrantFeat(189, oTarget); // CLASS_SKILL_TREAT_INJURY
    }}
    if (GetHasFeat(OV_EMISS_2, oTarget)) Ov_EnsureUtilItem(oTarget, "ov_u_stim");
}}

// ============================================================================
// Bestiaire : predicats et formules des traits defensifs des ennemis (source unique).
// Scalings continus sur le Niv. PJ, unifies avec autobalance ; lus par Ov_RefreshPassives (effets)
// et par le Scanner tactique (ov_scan_use) pour afficher les vraies valeurs.
// ============================================================================

string Ov_GetHideTag(object oTarget)
{{
    object oHide = GetItemInSlot(INVENTORY_SLOT_CARMOUR, oTarget);
    return GetIsObjectValid(oHide) ? GetStringLowerCase(GetTag(oHide)) : "";
}}

int Ov_BestIsMando(object oTarget, string sLowTag, string sHide)
{{
    return (sHide == "ov_hide_mando_m" || sHide == "ov_hide_mando_l" || FindSubString(sLowTag, "mandalor") >= 0);
}}

int Ov_BestIsSoldier(object oTarget, string sLowTag, string sHide)
{{
    return (!Ov_BestIsMando(oTarget, sLowTag, sHide) && sHide == "ov_hide_soldier");
}}

int Ov_BestIsAssassin(object oTarget, string sLowTag, string sHide)
{{
    return (sHide == "ov_hide_assn" ||
        (GetRacialType(oTarget) != RACIAL_TYPE_DROID &&
         (FindSubString(sLowTag, "sithass") >= 0 || FindSubString(sLowTag, "sith_ass") >= 0 || FindSubString(sLowTag, "assassin") >= 0)));
}}

int Ov_BestIsBeast(object oTarget, string sLowTag, string sHide)
{{
    return (sHide == "ov_hide_beast_s" || sHide == "ov_hide_beast_m" || sHide == "ov_hide_beast_l" ||
        FindSubString(sLowTag, "boma") >= 0 || FindSubString(sLowTag, "zakkeg") >= 0 ||
        FindSubString(sLowTag, "drexl") >= 0 || FindSubString(sLowTag, "tukata") >= 0 ||
        FindSubString(sLowTag, "rancor") >= 0 || FindSubString(sLowTag, "stormbeast") >= 0 ||
        FindSubString(sLowTag, "hssiss") >= 0 || FindSubString(sLowTag, "kinrath") >= 0 ||
        FindSubString(sLowTag, "krayt") >= 0);
}}

// Boss / sous-boss : RD passive (Physique & Energie) = 1 + 0.25 * Niv. PJ (max 8)
int Ov_BestBossRD(int nPcLvl)
{{
    int n = 1 + (nPcLvl / 4);
    if (n > 8) n = 8;
    return n;
}}

// Mandaloriens : Resist. Energie & Feu = 30 % + 1.5 % * Niv. PJ (max 75 %)
int Ov_BestMandoImm(int nPcLvl)
{{
    int n = 30 + ((nPcLvl * 3) / 2);
    if (n > 75) n = 75;
    return n;
}}

// Soldats & mercenaires : Resist. Energie & Feu = 5 % + 1.0 % * Niv. PJ (max 35 %)
int Ov_BestSoldierImm(int nPcLvl)
{{
    int n = 5 + nPcLvl;
    if (n > 35) n = 35;
    return n;
}}

// Assassins sith : Esquive = 10 % + 0.5 % * Niv. PJ (max 25 %) ; Reflexes = 1 + 0.15 * Niv. PJ (max 5)
int Ov_BestAssnDodge(int nPcLvl)
{{
    int n = 10 + (nPcLvl / 2);
    if (n > 25) n = 25;
    return n;
}}

int Ov_BestAssnRef(int nPcLvl)
{{
    int n = 1 + ((nPcLvl * 3) / 20);
    if (n > 5) n = 5;
    return n;
}}

// Betes & creatures : RD Physique = 1 + 0.5 * Niv. PJ (max 15)
int Ov_BestBeastRD(int nPcLvl)
{{
    int n = 1 + (nPcLvl / 2);
    if (n > 15) n = 15;
    return n;
}}

int Ov_GetAmbidexterityRank(object oTarget)
{{
    if (GetHasFeat(OV_AMB_3, oTarget)) return 3;
    if (GetHasFeat(OV_AMB_2, oTarget)) return 2;
    if (GetHasFeat(OV_AMB_1, oTarget)) return 1;
    return 0;
}}

int Ov_GetAmbidexterityHandBonus(int nRank, int bOffHand)
{{
    if (nRank <= 0) return 0;
    return bOffHand ? 2 * (nRank + 1) : 2 * (nRank - 1);
}}

int Ov_GetUnboundSkillCap(object oTarget)
{{
    return GetHasFeat(OV_UNB_3, oTarget) ? 7 : (GetHasFeat(OV_UNB_2, oTarget) ? 5 : 3);
}}

// The same contribution is applied by the passive bundle and read by D2.
int Ov_GetPassiveAttackBonus(object oTarget, int nBase, int bLeft, int nTree,
                             int nStr, int nDex, int nInt, int nWis)
{{
    int nFam = Ov_GetWeaponFamily(nBase);
    int bRanged = Ov_IsRangedBaseItem(nBase);
    int bMirror = Ov_IsMirror1MBaseItem(nBase);
    int nAttack = 0;
    if (!bLeft)
    {{
        if (nBase >= 0 && Ov_IsDoubleBaseItem(nBase) && !bMirror)
        {{
            if (!bRanged) nAttack += 6;
        }}
        else if (nBase >= 0 && Ov_IsHeavy2HBaseItem(nBase) && !bMirror)
        {{
            if (GetHasFeat(OV_HVY_3, oTarget)) nAttack += 3;
            else if (GetHasFeat(OV_HVY_2, oTarget)) nAttack += 2;
            else if (GetHasFeat(OV_HVY_1, oTarget)) nAttack += 1;
        }}
        else
        {{
            if (GetHasFeat(OV_DUE_3, oTarget)) nAttack += 6;
            else if (GetHasFeat(OV_DUE_2, oTarget)) nAttack += 4;
            else if (GetHasFeat(OV_DUE_1, oTarget)) nAttack += 2;
        }}
    }}
    if ((nFam == 1 && GetHasFeat(OV_SP_BLUNT_1, oTarget))
        || (nFam == 2 && GetHasFeat(OV_SP_PRIM_1, oTarget))
        || (nFam == 3 && GetHasFeat(OV_SP_VIBRO_1, oTarget))
        || (nFam == 4 && GetHasFeat(OV_SP_LASER_1, oTarget))
        || (nFam == 5 && GetHasFeat(OV_SP_ASSAULT_1, oTarget))
        || (nFam == 6 && GetHasFeat(OV_SP_HEAVY_1, oTarget))
        || (nFam == 7 && GetHasFeat(OV_SP_TAC_1, oTarget))
        || (nFam == 8 && GetHasFeat(OV_SP_ASSASSIN_1, oTarget))) nAttack += 2;
    if (nTree == 2 && !bRanged && nDex > nStr) nAttack += nDex - nStr;
    else if (nTree == 4 && bRanged && nInt > nDex && GetHasFeat(OV_GAN_2, oTarget)) nAttack += nInt - nDex;
    else if (nTree == 5 && nWis > 0) nAttack += nWis;
    if (GetHasFeat(OV_UNB_1, oTarget))
    {{
        int nCap = Ov_GetUnboundSkillCap(oTarget);
        int nSkills = (GetSkillRank(SKILL_COMPUTER_USE, oTarget) + GetSkillRank(SKILL_SECURITY, oTarget)) / 8;
        nAttack += (nSkills > nCap) ? nCap : nSkills;
    }}
    if (nFam == 4 && oTarget == GetFirstPC() && Ov_HasPersonalCrystal(oTarget))
    {{
        if (GetLevelByClass(CLASS_TYPE_JEDIGUARDIAN, oTarget) > 0
            || GetLevelByClass(CLASS_TYPE_JEDISENTINEL, oTarget) > 0) nAttack += 1;
        if (GetLevelByClass(CLASS_TYPE_JEDIWEAPONMASTER, oTarget) > 0)
        {{
            int nStacks = GetLocalNumber(oTarget, 24);
            nAttack += (nStacks > 5) ? 5 : nStacks;
        }}
    }}
    return nAttack;
}}

void Ov_RefreshPassives(object oTarget)
{{
    if (!GetIsObjectValid(oTarget) || GetIsDead(oTarget)) return;
    object oPC = GetFirstPC();
    if (oTarget == oPC && !GetIsPlayerMadeCharacter(oTarget)) return;

    Ov_EnsureAutoGrants(oTarget);

    if (IsStealthed(oTarget))
    {{
        Ov_ApplyStealthAmbush(oTarget);
    }}

    int nTier = Ov_GetArmorTier(oTarget);
    int nTree = Ov_GetActiveCaracTree(oTarget);

    int nTotalAC = 0;
    int nTotalRD = 0;
    int nTotalPhysRD = 0;
    int nTotalImm = 0;
    int nEnerFireImm = 0;
    int nTotalDodge = 0;
    int nTotalSaves = 0;
    int nFortBonus = 0;
    int nWillBonus = 0;
    int nRefBonus = 0;
    int nAmbidexterityRank = 0;
    int nTotalDmg = 0;
    int nExtraAttacks = 0;
    int nForceRes = 0;
    int nSkillAll = 0;
    int nStealthBon = 0;
    int bMindImm = FALSE;
    int bCritImm = FALSE;
    int bBreathPass = FALSE;

    // 1. RD native d'armure (Moyenne = 2/-, Lourde = 4/-) + Blindages droides C3 (67=Moyen 2/-, 68=Lourd 4/-)
    if (nTier == 2) nTotalRD += 2;
    else if (nTier == 3) nTotalRD += 4;
    object oBodyDrd = GetItemInSlot(INVENTORY_SLOT_BODY, oTarget);
    int nBodyBI = GetIsObjectValid(oBodyDrd) ? GetBaseItemType(oBodyDrd) : -1;
    if (nBodyBI == 67) nTotalRD += 2;
    else if (nBodyBI == 68) nTotalRD += 4;

    // 1b. Refonte Droides : G0-T0 CA sur max(INT, DEX) (plafond DEX blindage) + Immunite crit groupe
    if (Ov_GetDroidKind(oTarget) == 2)
    {{
        int nIntG = GetAbilityModifier(ABILITY_INTELLIGENCE, oTarget);
        int nDexG = GetAbilityModifier(ABILITY_DEXTERITY, oTarget);
        int nCapG = Ov_GetArmorBaseDexCap(nBodyBI);
        if (nCapG < 0) nCapG = 99;
        int nEffInt = (nIntG > nCapG) ? nCapG : nIntG;
        int nEffDex = (nDexG > nCapG) ? nCapG : nDexG;
        if (nEffInt > nEffDex) nTotalAC += (nEffInt - nEffDex);
    }}
    if (Ov_IsPartyMember(oTarget))
    {{
        int gi = 0;
        while (gi < 3)
        {{
            object oG = GetPartyMemberByIndex(gi);
            if (GetIsObjectValid(oG) && !GetIsDead(oG) && Ov_GetDroidKind(oG) == 2)
            {{
                bCritImm = TRUE;
                break;
            }}
            gi += 1;
        }}
    }}

    // 2. Arbres d'armures (Variante C3)
    if (nTier == 1)
    {{
        if (GetHasFeat(OV_ARM_L3, oTarget)) {{ nTotalAC += 4; nTotalDodge += 25; }}
        else if (GetHasFeat(OV_ARM_L2, oTarget)) {{ nTotalAC += 3; nTotalDodge += 20; }}
        else if (GetHasFeat(OV_ARM_L1, oTarget)) {{ nTotalAC += 2; nTotalDodge += 10; }}
    }}
    else if (nTier == 2)
    {{
        if (GetHasFeat(OV_ARM_M3, oTarget)) {{ nTotalAC += 3; nTotalRD += 3; }}
        else if (GetHasFeat(OV_ARM_M2, oTarget)) {{ nTotalAC += 2; nTotalRD += 2; }}
        else if (GetHasFeat(OV_ARM_M1, oTarget)) {{ nTotalAC += 1; nTotalRD += 1; }}
    }}
    else if (nTier == 3)
    {{
        if (GetHasFeat(OV_ARM_H3, oTarget)) {{ nTotalRD += 3; nTotalImm += 15; }}
        else if (GetHasFeat(OV_ARM_H2, oTarget)) {{ nTotalRD += 2; nTotalImm += 10; }}
        else if (GetHasFeat(OV_ARM_H1, oTarget)) {{ nTotalRD += 1; nTotalImm += 5; }}
    }}

    // 3. Armes equipees -> Postures, Scaling Distance/2M & Specialisations d'arme
    object oRight = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oTarget);
    object oLeft  = GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, oTarget);
    int nBI = GetIsObjectValid(oRight) ? GetBaseItemType(oRight) : -1;
    int nFam = Ov_GetWeaponFamily(nBI);
    int bRanged = (nBI >= 0) ? Ov_IsRangedBaseItem(nBI) : FALSE;
    int bIsMirror1M = (nBI >= 0) ? Ov_IsMirror1MBaseItem(nBI) : FALSE;

    int nStr = GetAbilityModifier(ABILITY_STRENGTH, oTarget);
    int nDex = GetAbilityModifier(ABILITY_DEXTERITY, oTarget);
    int nCon = GetAbilityModifier(ABILITY_CONSTITUTION, oTarget);
    int nInt = GetAbilityModifier(ABILITY_INTELLIGENCE, oTarget);
    int nWis = GetAbilityModifier(ABILITY_WISDOM, oTarget);
    int nCha = GetAbilityModifier(ABILITY_CHARISMA, oTarget);
    int nTotalAtk = Ov_GetPassiveAttackBonus(oTarget, nBI, GetIsObjectValid(oLeft), nTree, nStr, nDex, nInt, nWis);

    // Modificateur de degats effectif a distance (DEX ou INT via Gand II) et melee (FOR ou DEX via Echani II)
    int nRngStat = nDex;
    if (nTree == 4 && GetHasFeat(OV_GAN_2, oTarget) && nInt > nDex) nRngStat = nInt;
    if (nRngStat < 0) nRngStat = 0;

    int nMelStat = nStr;
    if (nTree == 2 && GetHasFeat(OV_ECH_2, oTarget) && nDex > nStr) nMelStat = nDex;
    if (nMelStat < 0) nMelStat = 0;

    // Mains nues : compense 1d4 vanilla (moy. 2.5) -> 1d6 Armes.csv (moy. 3.5)
    if (nBI == -1)
    {{
        nTotalDmg += 1;
    }}

    // 3a. 4 Postures de combat + Scaling Distance DEX (0% natif moteur) & 2M
    if (GetIsObjectValid(oRight) && GetIsObjectValid(oLeft))
    {{
        // Ambidextrie : les deux mains partent de malus moteur differents (-6/-10).
        nAmbidexterityRank = Ov_GetAmbidexterityRank(oTarget);
        nTotalAC += 2 * nAmbidexterityRank;
        if (bRanged && nRngStat > 0) nTotalDmg += nRngStat; // +100% DEX/INT distance
    }}
    else if (GetIsObjectValid(oRight) && Ov_IsDoubleBaseItem(nBI) && !bIsMirror1M)
    {{
        // Arme haute cadence (double melee ou blaster a repetition) : malus -5/-3/-2/-1 CA, +0/+1/+2/+3 Dmg
        if (GetHasFeat(OV_DBL_3, oTarget)) {{ nTotalDmg += 3; nTotalAC -= 1; }}
        else if (GetHasFeat(OV_DBL_2, oTarget)) {{ nTotalDmg += 2; nTotalAC -= 2; }}
        else if (GetHasFeat(OV_DBL_1, oTarget)) {{ nTotalDmg += 1; nTotalAC -= 3; }}
        else {{ nTotalAC -= 5; }}

        if (bRanged)
        {{
            // Blasters a repetition : +1 attaque/round + 150% DEX/INT
            nExtraAttacks += 1;
            if (nRngStat > 0) nTotalDmg += (nRngStat * 150) / 100;
        }}
    }}
    else if (GetIsObjectValid(oRight) && Ov_IsHeavy2HBaseItem(nBI) && !bIsMirror1M)
    {{
        // Maniement d'arme lourde (2M non double) :
        // Base 2M sans don = 200% FOR melee (+100% au-dessus du 100% moteur) / 150% DEX distance
        // R1/R2/R3 ajoutent +1/+2/+3 Atq et +15%/+35%/+50% supplementaires
        int nPct2H = bRanged ? 150 : 100;
        if (GetHasFeat(OV_HVY_3, oTarget)) nPct2H += 50;
        else if (GetHasFeat(OV_HVY_2, oTarget)) nPct2H += 35;
        else if (GetHasFeat(OV_HVY_1, oTarget)) nPct2H += 15;
        int nStat2H = bRanged ? nRngStat : nMelStat;
        if (nStat2H > 0) nTotalDmg += (nStat2H * nPct2H) / 100;
    }}
    else if (!GetIsObjectValid(oLeft))
    {{
        // Duel (1M ou mains nues) : scaling distance.
        if (bRanged && nRngStat > 0) nTotalDmg += (nRngStat * 150) / 100; // +150% DEX/INT 1M Duel
    }}

    // Option B (Gamorreen II, validee 25/11) : arme haute cadence adaptee en 1M -> +1 attaque main droite
    // uniquement si equipee en main principale (main droite) et arbre Gamorreen actif, sans malus CA, aucun bonus en main gauche.
    if (nTree == 1 && GetIsObjectValid(oRight) && Ov_IsDouble1MMirrorBaseItem(nBI))
    {{
        nExtraAttacks += 1;
    }}

    // 3b. 8 Specialisations d'arme
    if (nFam == 1 && GetHasFeat(OV_SP_BLUNT_1, oTarget)) nTotalDmg += 2;
    else if (nFam == 2 && GetHasFeat(OV_SP_PRIM_1, oTarget)) nTotalDmg += 2;
    else if (nFam == 3 && GetHasFeat(OV_SP_VIBRO_1, oTarget)) nTotalDmg += 2;
    else if (nFam == 4 && GetHasFeat(OV_SP_LASER_1, oTarget)) nTotalDmg += 2;
    else if (nFam == 5 && GetHasFeat(OV_SP_ASSAULT_1, oTarget))
    {{
        nTotalDmg += 2;
        if (GetHasFeat(OV_SP_ASSAULT_2, oTarget))
        {{
            // Neutralise le malus de defense en melee (-10) quand un ennemi est au contact (<= 3.5m)
            object oNearE = GetNearestCreature(CREATURE_TYPE_REPUTATION, REPUTATION_TYPE_ENEMY, oTarget, 1);
            if (GetIsObjectValid(oNearE) && !GetIsDead(oNearE) && GetDistanceBetween(oTarget, oNearE) <= 3.5)
            {{
                nTotalAC += 6;
            }}
        }}
        if (GetHasFeat(OV_SP_ASSAULT_3, oTarget)) nExtraAttacks += 1;
    }}
    else if (nFam == 6 && GetHasFeat(OV_SP_HEAVY_1, oTarget))
    {{
        nTotalDmg += 2;
        if (GetHasFeat(OV_SP_HEAVY_3, oTarget)) nTotalDmg += 5;
    }}
    else if (nFam == 7 && GetHasFeat(OV_SP_TAC_1, oTarget)) nTotalDmg += 2;
    else if (nFam == 8 && GetHasFeat(OV_SP_ASSASSIN_1, oTarget)) nTotalDmg += 2;

    // 4. Specialisations de Caracteristique (mutuellement exclusives via nTree)
    int nTreeAbil = -1;
    int nTreeBonus = 0;
    if (nTree == 1) // Gamoreen (FOR : +1/+2/+3 ; I: +1/2 FOR toutes comp. ; II: 1M ; III: imm. mental)
    {{
        nTreeAbil = ABILITY_STRENGTH;
        nTreeBonus = GetHasFeat(OV_GAM_3, oTarget) ? 3 : (GetHasFeat(OV_GAM_2, oTarget) ? 2 : 1);
        if (nStr > 0) nSkillAll += (nStr / 2);
        if (GetHasFeat(OV_GAM_3, oTarget)) bMindImm = TRUE;
    }}
    else if (nTree == 2) // Echani (DEX : +1/+2/+3 ; I: DEX Atq melee ; II: DEX Dmg melee ; III: compense la DEX bloquee)
    {{
        nTreeAbil = ABILITY_DEXTERITY;
        nTreeBonus = GetHasFeat(OV_ECH_3, oTarget) ? 3 : (GetHasFeat(OV_ECH_2, oTarget) ? 2 : 1);
        if (!bRanged && nDex > nStr)
        {{
            if (GetHasFeat(OV_ECH_2, oTarget)) nTotalDmg += (nDex - nStr);
        }}
        if (GetHasFeat(OV_ECH_3, oTarget))
        {{
            nTotalAC += Ov_GetEchaniDexCompensation(oTarget, nDex);
        }}
    }}
    else if (nTree == 3) // Kraith (CON : +1/+2/+3 ; I: +1/2 CON arrondi sup. RD ; II: transfusion 1x/6s ; III: +CON saves)
    {{
        nTreeAbil = ABILITY_CONSTITUTION;
        nTreeBonus = GetHasFeat(OV_KRA_3, oTarget) ? 3 : (GetHasFeat(OV_KRA_2, oTarget) ? 2 : 1);
        if (nCon > 0) nTotalRD += (nCon + 1) / 2;
        if (GetHasFeat(OV_KRA_3, oTarget) && nCon > 0) nTotalSaves += nCon;
    }}
    else if (nTree == 4) // Gand (INT : +1/+2/+3 ; I: grenades/mines ; II: INT Atq/Dmg distance ; III: grenades)
    {{
        nTreeAbil = ABILITY_INTELLIGENCE;
        nTreeBonus = GetHasFeat(OV_GAN_3, oTarget) ? 3 : (GetHasFeat(OV_GAN_2, oTarget) ? 2 : 1);
    }}
    else if (nTree == 5) // Serenite Ithorienne (SAG : +1/+2/+3 ; I: +SAG Atq ; II: +1/2 SAG saves + punition ; III: SAG->CA + riposte)
    {{
        nTreeAbil = ABILITY_WISDOM;
        nTreeBonus = GetHasFeat(OV_MAT_3, oTarget) ? 3 : (GetHasFeat(OV_MAT_2, oTarget) ? 2 : 1);
        if (GetHasFeat(OV_MAT_2, oTarget) && nWis > 0) nTotalSaves += (nWis / 2);
    }}
    else if (nTree == 6) // Grace twi'lek (CHA : +1/+2/+3 ; I: XP 100% ; II: +CHA saves groupe ; III: +CHA CA)
    {{
        nTreeAbil = ABILITY_CHARISMA;
        nTreeBonus = GetHasFeat(OV_NOM_3, oTarget) ? 3 : (GetHasFeat(OV_NOM_2, oTarget) ? 2 : 1);
        if (GetHasFeat(OV_NOM_2, oTarget) && nCha > 0) nTotalSaves += nCha;
        if (GetHasFeat(OV_NOM_3, oTarget) && nCha > 0) nTotalAC += nCha;
    }}

    // 4b. Substitution de la carac de base a la CA : DEX -> max(DEX, SAG si Serenite Ithorienne III, CHA si Tenue de danse bi=100)
    // Cumule proprement avec Grace twi'lek III (+nCha additif ci-dessus), sans double soustraction de nDex.
    int nBaseACStat = nDex;
    if (nTree == 5 && GetHasFeat(OV_MAT_3, oTarget) && nWis > nBaseACStat) nBaseACStat = nWis;
    object oBodyAC = GetItemInSlot(INVENTORY_SLOT_BODY, oTarget);
    if (GetIsObjectValid(oBodyAC) && GetBaseItemType(oBodyAC) == 100 && nCha > nBaseACStat) nBaseACStat = nCha;
    if (nBaseACStat > nDex) nTotalAC += (nBaseACStat - nDex);

    // Aura Nomi II du PJ sur les compagnons
    if (oTarget != oPC && GetIsObjectValid(oPC) && (GetPartyMemberByIndex(1) == oTarget || GetPartyMemberByIndex(2) == oTarget))
    {{
        if (Ov_GetActiveCaracTree(oPC) == 6 && GetHasFeat(OV_NOM_2, oPC))
        {{
            int nChaPC = GetAbilityModifier(ABILITY_CHARISMA, oPC);
            if (nChaPC > 0) nTotalSaves += nChaPC;
        }}
    }}

    // 5. Affranchi de la Force I-III (4 paires / 8, cap +3/+5/+7 + RF 15+Niv au rang III)
    if (GetHasFeat(OV_UNB_1, oTarget))
    {{
        int nCap = Ov_GetUnboundSkillCap(oTarget);
        int bDmg = (GetSkillRank(SKILL_DEMOLITIONS, oTarget) + GetSkillRank(SKILL_REPAIR, oTarget)) / 8;
        int bAC  = (GetSkillRank(SKILL_AWARENESS, oTarget) + GetSkillRank(SKILL_STEALTH, oTarget)) / 8;
        int bSav = (GetSkillRank(SKILL_PERSUADE, oTarget) + GetSkillRank(SKILL_TREAT_INJURY, oTarget)) / 8;
        if (bDmg > nCap) bDmg = nCap;
        if (bAC  > nCap) bAC  = nCap;
        if (bSav > nCap) bSav = nCap;
        nTotalDmg += bDmg;
        nTotalAC  += bAC;
        nTotalSaves += bSav;
        if (GetHasFeat(OV_UNB_3, oTarget) && (15 + GetHitDice(oTarget)) > nForceRes)
        {{
            nForceRes = 15 + GetHitDice(oTarget);
        }}
    }}

    // 6. Pouvoirs passifs refondus :
    //    - Spectre de la Force I-III (+4/+8/+12 Discretion jusqu'en Armure Moyenne + +25% esquive kill L3)
    if (nTier <= 2)
    {{
        if (GetHasSpell(158, oTarget)) nStealthBon += 12;
        else if (GetHasSpell(157, oTarget)) nStealthBon += 8;
        else if (GetHasSpell(156, oTarget)) nStealthBon += 4;
    }}
    if (GetLocalNumber(oTarget, 18) > 0) nTotalDodge += 25;

    //    - Premonition du combat (Echani : +10% esquive)
    if (GetHasFeat(OV_BATTLE_PRECOG, oTarget)) nTotalDodge += 10;

    //    - Parade / Renvoi grace a la Force (+2 / +4 Defense)
    if (GetHasSpell(163, oTarget)) nTotalAC += 4;
    else if (GetHasSpell(162, oTarget)) nTotalAC += 2;

    //    - Controle de la respiration (+4 Fortitude vs Poison permanent)
    if (GetHasSpell(270, oTarget)) bBreathPass = TRUE;

    //    - Forme IV : Ataru C (-2 CA generale, -4 parade de tirs, sabre en main directrice)
    int bAtaruActive = Ov_IsAtaruActive(oTarget);
    if (bAtaruActive) nTotalAC -= 2;
    if (Ov_IsPartyMember(oTarget)) SetLocalBoolean(oTarget, OV_BOOL_ATARU_ACTIVE, bAtaruActive);

    // 7. Cristal personnel de l'Exile (uniquement si monte dans le sabre tenu en main -> prop 62)
    if (oTarget == oPC && nFam == 4 && Ov_HasPersonalCrystal(oPC))
    {{
        if (GetLevelByClass(CLASS_TYPE_JEDIGUARDIAN, oPC) == 0
            && GetLevelByClass(CLASS_TYPE_JEDISENTINEL, oPC) > 0)
        {{
            nTotalAC += 1; nTotalSaves += 1;
        }}
        if (GetLevelByClass(CLASS_TYPE_JEDIWATCHMAN, oPC) > 0)
        {{
            nSkillAll += 3;
        }}
        // Maitre d'Armes : cumuls On-Hit (+1/+1 jusqu'a +5/+5) integres dans nTotalAC (regle T4!)
        if (GetLevelByClass(CLASS_TYPE_JEDIWEAPONMASTER, oPC) > 0)
        {{
            int nWM = GetLocalNumber(oPC, 24);
            if (nWM > 5) nWM = 5;
            if (nWM > 0) nTotalAC += nWM;
        }}
    }}

    // 8. Traits runtime du Bestiaire & RD Boss Set_4/Set_5 (scaling continu sur Niv. PJ - unifie avec autobalance)
    if (!Ov_IsPartyMember(oTarget) && GetIsObjectValid(oPC) && GetIsEnemy(oTarget, oPC))
    {{
        int nHD = GetHitDice(oTarget);
        int nPcLvl = GetHitDice(oPC);
        if (nPcLvl < 1) nPcLvl = 1;
        string sLowTag = GetStringLowerCase(GetTag(oTarget));
        string sHide = Ov_GetHideTag(oTarget);

        // 8a. Boss / Sous-boss : RD passive (Physique & Energie) = 1 + 0.25 * Niv. PJ (max 8)
        if (Ov_IsBoss(oTarget)) nTotalRD += Ov_BestBossRD(nPcLvl);

        // 8b. Sith / Jedi Obscurs : Volonte 1 + 0.20*Niv (max 6), SR 10 + 1.40*Niv, Esquive Totale Niv >= 20
        int bIsSith = (sHide == "ov_hide_sith_l1" || sHide == "ov_hide_sith_l2" || sHide == "ov_hide_sith_l3" || GetMaxForcePoints(oTarget) > 0);
        if (bIsSith)
        {{
            int nSithWill = 1 + (nPcLvl / 5);
            if (nSithWill > 6) nSithWill = 6;
            if (nSithWill > nWillBonus) nWillBonus = nSithWill;

            int nSithSR = 10 + ((nPcLvl * 7) / 5);
            if (nSithSR > nForceRes) nForceRes = nSithSR;

            if (nPcLvl >= 20 && !GetHasFeat(FEAT_EVASION, oTarget)) GrantFeat(FEAT_EVASION, oTarget);
        }}

        // 8c. Mandaloriens : Resist. Energie & Feu (Ov_BestMandoImm) + Stim (+2 FOR/CON, 60s)
        int bIsMando = Ov_BestIsMando(oTarget, sLowTag, sHide);
        if (bIsMando)
        {{
            int nMandoImm = Ov_BestMandoImm(nPcLvl);
            if (nMandoImm > nEnerFireImm) nEnerFireImm = nMandoImm;

            if (GetIsInCombat(oTarget) && GetLocalNumber(oTarget, 15) == 0)
            {{
                SetLocalNumber(oTarget, 15, 1);
                effect eStim = EffectLinkEffects(EffectAbilityIncrease(ABILITY_STRENGTH, 2), EffectAbilityIncrease(ABILITY_CONSTITUTION, 2));
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eStim, oTarget, 60.0);
            }}
        }}

        // 8d. Soldats & Mercenaires : Resist. Energie & Feu (Ov_BestSoldierImm)
        if (Ov_BestIsSoldier(oTarget, sLowTag, sHide))
        {{
            int nSoldImm = Ov_BestSoldierImm(nPcLvl);
            if (nSoldImm > nEnerFireImm) nEnerFireImm = nSoldImm;
        }}

        // 8e. Assassins Sith : Esquive (Ov_BestAssnDodge) + Reflexes (Ov_BestAssnRef)
        if (Ov_BestIsAssassin(oTarget, sLowTag, sHide))
        {{
            nTotalDodge += Ov_BestAssnDodge(nPcLvl);

            int nAssnRef = Ov_BestAssnRef(nPcLvl);
            if (nAssnRef > nRefBonus) nRefBonus = nAssnRef;
        }}

        // 8f. Betes & Creatures : RD Physique uniquement (Ov_BestBeastRD) + regen hors combat apex
        int bIsBeast = Ov_BestIsBeast(oTarget, sLowTag, sHide);
        if (bIsBeast)
        {{
            nTotalPhysRD += Ov_BestBeastRD(nPcLvl);

            if (!GetIsInCombat(oTarget) && (sHide == "ov_hide_beast_l" || nHD >= 12) && GetCurrentHitPoints(oTarget) < GetMaxHitPoints(oTarget))
            {{
                int nReg = GetMaxHitPoints(oTarget) / 40;
                if (nReg < 2) nReg = 2;
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nReg), oTarget);
            }}
        }}
    }}

    if (nTotalDodge > 75) nTotalDodge = 75;

    // Reconstruire proprement le bundle permanent (regle T4 : UN SEUL EffectACIncrease!)
    Ov_RemoveOldPassives(oTarget);
    int bHasAny = FALSE;
    effect eBundle;

    if (nTotalAC > 0)
    {{
        eBundle = EffectACIncrease(nTotalAC, AC_DODGE_BONUS);
        bHasAny = TRUE;
    }}
    else if (nTotalAC < 0)
    {{
        eBundle = EffectACDecrease(-nTotalAC);
        bHasAny = TRUE;
    }}
    if (nTotalRD > 0 || nTotalPhysRD > 0)
    {{
        int nPhysRD = nTotalRD + nTotalPhysRD;
        if (nPhysRD > 0)
        {{
            effect eR1 = EffectDamageResistance(DAMAGE_TYPE_BLUDGEONING, nPhysRD);
            effect eR2 = EffectDamageResistance(DAMAGE_TYPE_PIERCING, nPhysRD);
            effect eR3 = EffectDamageResistance(DAMAGE_TYPE_SLASHING, nPhysRD);
            effect eRPhys = EffectLinkEffects(EffectLinkEffects(eR1, eR2), eR3);
            if (bHasAny) eBundle = EffectLinkEffects(eBundle, eRPhys); else eBundle = eRPhys;
            bHasAny = TRUE;
        }}
        if (nTotalRD > 0)
        {{
            effect eR4 = EffectDamageResistance(DAMAGE_TYPE_BLASTER, nTotalRD);
            if (bHasAny) eBundle = EffectLinkEffects(eBundle, eR4); else eBundle = eR4;
            bHasAny = TRUE;
        }}
    }}
    if (nEnerFireImm > 0)
    {{
        effect eEF = EffectLinkEffects(EffectDamageImmunityIncrease(DAMAGE_TYPE_BLASTER, nEnerFireImm), EffectDamageImmunityIncrease(DAMAGE_TYPE_FIRE, nEnerFireImm));
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eEF); else eBundle = eEF;
        bHasAny = TRUE;
    }}
    if (nTotalImm > 0)
    {{
        // Juggernaut : immunite % contre TOUS les types de degats (physiques + elementaires + Force)
        effect eI1 = EffectLinkEffects(EffectDamageImmunityIncrease(DAMAGE_TYPE_BLUDGEONING, nTotalImm), EffectDamageImmunityIncrease(DAMAGE_TYPE_PIERCING, nTotalImm));
        effect eI2 = EffectLinkEffects(EffectDamageImmunityIncrease(DAMAGE_TYPE_SLASHING, nTotalImm), EffectDamageImmunityIncrease(DAMAGE_TYPE_BLASTER, nTotalImm));
        effect eI3 = EffectLinkEffects(EffectDamageImmunityIncrease(DAMAGE_TYPE_FIRE, nTotalImm), EffectDamageImmunityIncrease(DAMAGE_TYPE_COLD, nTotalImm));
        effect eI4 = EffectLinkEffects(EffectDamageImmunityIncrease(DAMAGE_TYPE_ELECTRICAL, nTotalImm), EffectDamageImmunityIncrease(DAMAGE_TYPE_SONIC, nTotalImm));
        effect eI5 = EffectLinkEffects(EffectDamageImmunityIncrease(DAMAGE_TYPE_ION, nTotalImm), EffectDamageImmunityIncrease(DAMAGE_TYPE_ACID, nTotalImm));
        effect eI6 = EffectLinkEffects(EffectDamageImmunityIncrease(DAMAGE_TYPE_DARK_SIDE, nTotalImm), EffectDamageImmunityIncrease(DAMAGE_TYPE_LIGHT_SIDE, nTotalImm));
        effect eIAll = EffectLinkEffects(EffectLinkEffects(eI1, eI2), EffectLinkEffects(EffectLinkEffects(eI3, eI4), EffectLinkEffects(eI5, eI6)));
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eIAll); else eBundle = eIAll;
        bHasAny = TRUE;
    }}
    if (nTotalDodge > 0)
    {{
        effect eDg = EffectMissChance(nTotalDodge);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eDg); else eBundle = eDg;
        bHasAny = TRUE;
    }}
    if (nTotalSaves > 0)
    {{
        effect eSv = EffectSavingThrowIncrease(SAVING_THROW_ALL, nTotalSaves);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eSv); else eBundle = eSv;
        bHasAny = TRUE;
    }}
    // Nouveaux dons utilitaires : Infiltrateur (+2/+4 Info/Secu/Discr + Ref), Sapeur (+2/+4 Rep/Vig/Demo + Vig), Emissaire (+3/+5 Soin/Pers + +2/+4 Vol)
    int nInfilSk = GetHasFeat(OV_INFIL_2, oTarget) ? 4 : (GetHasFeat(OV_INFIL_1, oTarget) ? 2 : 0);
    if (nInfilSk > 0)
    {{
        nRefBonus += nInfilSk;
        effect eInf = EffectLinkEffects(EffectSkillIncrease(SKILL_COMPUTER_USE, nInfilSk),
            EffectLinkEffects(EffectSkillIncrease(SKILL_SECURITY, nInfilSk), EffectSkillIncrease(SKILL_STEALTH, nInfilSk)));
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eInf); else eBundle = eInf;
        bHasAny = TRUE;
    }}
    int nSapSk = GetHasFeat(OV_SAPPER_2, oTarget) ? 4 : (GetHasFeat(OV_SAPPER_1, oTarget) ? 2 : 0);
    if (nSapSk > 0)
    {{
        nFortBonus += nSapSk;
        effect eSap = EffectLinkEffects(EffectSkillIncrease(SKILL_REPAIR, nSapSk),
            EffectLinkEffects(EffectSkillIncrease(SKILL_AWARENESS, nSapSk), EffectSkillIncrease(SKILL_DEMOLITIONS, nSapSk)));
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eSap); else eBundle = eSap;
        bHasAny = TRUE;
    }}
    int nEmiSk = GetHasFeat(OV_EMISS_2, oTarget) ? 5 : (GetHasFeat(OV_EMISS_1, oTarget) ? 3 : 0);
    if (nEmiSk > 0)
    {{
        nWillBonus += GetHasFeat(OV_EMISS_2, oTarget) ? 4 : 2;
        effect eEmi = EffectLinkEffects(EffectSkillIncrease(SKILL_TREAT_INJURY, nEmiSk), EffectSkillIncrease(SKILL_PERSUADE, nEmiSk));
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eEmi); else eBundle = eEmi;
        bHasAny = TRUE;
    }}
    if (nFortBonus > 0)
    {{
        effect eFt = EffectSavingThrowIncrease(SAVING_THROW_FORT, nFortBonus);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eFt); else eBundle = eFt;
        bHasAny = TRUE;
    }}
    if (nWillBonus > 0)
    {{
        effect eWl = EffectSavingThrowIncrease(SAVING_THROW_WILL, nWillBonus);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eWl); else eBundle = eWl;
        bHasAny = TRUE;
    }}
    if (nRefBonus > 0)
    {{
        effect eRf = EffectSavingThrowIncrease(SAVING_THROW_REFLEX, nRefBonus);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eRf); else eBundle = eRf;
        bHasAny = TRUE;
    }}
    if (bBreathPass)
    {{
        effect eBp = EffectSavingThrowIncrease(SAVING_THROW_FORT, 4, SAVING_THROW_TYPE_POISON);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eBp); else eBundle = eBp;
        bHasAny = TRUE;
    }}
    if (bAtaruActive)
    {{
        effect eAtDef = EffectBlasterDeflectionDecrease(4);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eAtDef); else eBundle = eAtDef;
        bHasAny = TRUE;
    }}
    if (nTotalAtk > 0)
    {{
        effect eAt = EffectAttackIncrease(nTotalAtk);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eAt); else eBundle = eAt;
        bHasAny = TRUE;
    }}
    if (nAmbidexterityRank > 1)
    {{
        effect eMain = EffectAttackIncrease(Ov_GetAmbidexterityHandBonus(nAmbidexterityRank, FALSE), ATTACK_BONUS_ONHAND);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eMain); else eBundle = eMain;
        bHasAny = TRUE;
    }}
    if (nAmbidexterityRank > 0)
    {{
        effect eOff = EffectAttackIncrease(Ov_GetAmbidexterityHandBonus(nAmbidexterityRank, TRUE), ATTACK_BONUS_OFFHAND);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eOff); else eBundle = eOff;
        bHasAny = TRUE;
    }}
    if (nTotalDmg > 0)
    {{
        // BUG-002 : EffectDamageIncrease prend une constante DAMAGE_BONUS_* (1..5 fixe, 6..10 des, >=11 invalide/0)
        int nRemDmg = nTotalDmg;
        while (nRemDmg > 0)
        {{
            int nChunk = (nRemDmg > 5) ? 5 : nRemDmg;
            effect eDm = EffectDamageIncrease(nChunk, DAMAGE_TYPE_UNIVERSAL);
            if (bHasAny) eBundle = EffectLinkEffects(eBundle, eDm); else eBundle = eDm;
            bHasAny = TRUE;
            nRemDmg -= nChunk;
        }}
    }}
    if (nExtraAttacks > 0)
    {{
        effect eEx = EffectModifyAttacks(nExtraAttacks);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eEx); else eBundle = eEx;
        bHasAny = TRUE;
    }}
    if (nForceRes > 0)
    {{
        effect eFr = EffectForceResistanceIncrease(nForceRes);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eFr); else eBundle = eFr;
        bHasAny = TRUE;
    }}
    if (nSkillAll > 0)
    {{
        int nSk = 0;
        while (nSk < 8)
        {{
            effect eSk = EffectSkillIncrease(nSk, nSkillAll);
            if (bHasAny) eBundle = EffectLinkEffects(eBundle, eSk); else eBundle = eSk;
            bHasAny = TRUE;
            nSk += 1;
        }}
    }}
    if (nStealthBon > 0)
    {{
        effect eStl = EffectSkillIncrease(SKILL_STEALTH, nStealthBon);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eStl); else eBundle = eStl;
        bHasAny = TRUE;
    }}
    if (bMindImm)
    {{
        effect eMi = EffectImmunity(IMMUNITY_TYPE_MIND_SPELLS);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eMi); else eBundle = eMi;
        bHasAny = TRUE;
    }}
    if (bCritImm)
    {{
        effect eCi = EffectImmunity(IMMUNITY_TYPE_CRITICAL_HIT);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eCi); else eBundle = eCi;
        bHasAny = TRUE;
    }}
    // Auras de competences des 3 Droides sur le PJ (T3: Rep/Info, G0-T0: Secu/Vig/Disc, HK-47: Persuasion)
    if (oTarget == oPC)
    {{
        int di = 0;
        while (di < 3)
        {{
            object oDr = GetPartyMemberByIndex(di);
            if (GetIsObjectValid(oDr) && !GetIsDead(oDr))
            {{
                int nDK2 = Ov_GetDroidKind(oDr);
                int nDL = (nDK2 > 0) ? Ov_DroidGetLevel(oDr) : GetHitDice(oDr);
                if (nDK2 == 1)
                {{
                    int nB1 = (nDL >= 18) ? 6 : ((nDL >= 10) ? 4 : 2);
                    effect eT1 = EffectLinkEffects(EffectSkillIncrease(SKILL_REPAIR, nB1), EffectSkillIncrease(SKILL_COMPUTER_USE, nB1));
                    if (bHasAny) eBundle = EffectLinkEffects(eBundle, eT1); else eBundle = eT1;
                    bHasAny = TRUE;
                }}
                else if (nDK2 == 2)
                {{
                    int nB2 = (nDL >= 18) ? 6 : ((nDL >= 10) ? 4 : 2);
                    effect eG1 = EffectLinkEffects(EffectSkillIncrease(SKILL_SECURITY, nB2),
                        EffectLinkEffects(EffectSkillIncrease(SKILL_AWARENESS, nB2), EffectSkillIncrease(SKILL_STEALTH, nB2)));
                    if (bHasAny) eBundle = EffectLinkEffects(eBundle, eG1); else eBundle = eG1;
                    bHasAny = TRUE;
                }}
                else if (nDK2 == 3)
                {{
                    int nB3 = (nDL >= 17) ? 6 : ((nDL >= 11) ? 4 : 2);
                    effect eH1 = EffectSkillIncrease(SKILL_PERSUADE, nB3);
                    if (bHasAny) eBundle = EffectLinkEffects(eBundle, eH1); else eBundle = eH1;
                    bHasAny = TRUE;
                }}
            }}
            di += 1;
        }}
    }}
    if (nTreeAbil >= 0 && nTreeBonus > 0)
    {{
        effect eAb = EffectAbilityIncrease(nTreeAbil, nTreeBonus);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eAb); else eBundle = eAb;
        bHasAny = TRUE;
    }}
    // Don QoL hors combat (196) : vitesse de deplacement (+99%, non cumulable Vitesse de Force, coupe en combat)
    if (GetHasFeat(196, oTarget) && !GetIsInCombat(oTarget)
        && !GetHasSpellEffect(8, oTarget) && !GetHasSpellEffect(34, oTarget) && !GetHasSpellEffect(37, oTarget))
    {{
        effect eSpd = EffectMovementSpeedIncrease(99);
        if (bHasAny) eBundle = EffectLinkEffects(eBundle, eSpd); else eBundle = eSpd;
        bHasAny = TRUE;
    }}

    if (bHasAny)
    {{
        ApplyEffectToObject(DURATION_TYPE_PERMANENT, ExtraordinaryEffect(eBundle), oTarget);
    }}
}}

// Garde-fou 1x / 6 secondes base sur l'horloge moteur (jamais coince apres save/load ou changement de zone!)
void Ov_PartyTick6s()
{{
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC) || !GetIsPlayerMadeCharacter(oPC)) return;
    int nSlot = ((GetTimeMinute() % 20) * 10) + (GetTimeSecond() / 6) + 1;
    if (GetLocalNumber(oPC, 16) == nSlot) return;
    SetLocalNumber(oPC, 16, nSlot);

    if (!GetIsDead(oPC)) Ov_EnsureDroidConsoles(oPC);

    // Sondage furtivite groupe (une seule chaine par round, jamais xN!)
    Ov_PollStealth();
    DelayCommand(1.0, Ov_PollStealth());
    DelayCommand(2.0, Ov_PollStealth());
    DelayCommand(3.0, Ov_PollStealth());
    DelayCommand(4.0, Ov_PollStealth());
    DelayCommand(5.0, Ov_PollStealth());

    // Nomi I : compagnons a 100% de l'XP du PJ
    int bNomiXP = (Ov_GetActiveCaracTree(oPC) == 6 && GetHasFeat(OV_NOM_1, oPC));
    int nPcXP = GetXP(oPC);

    int i = 0;
    while (i < 3)
    {{
        object oPM = GetPartyMemberByIndex(i);
        if (GetIsObjectValid(oPM) && !GetIsDead(oPM))
        {{
            Ov_RefreshPassives(oPM);
            Ov_DroidTick6s(oPM);

            // Sync XP Nomi I
            if (bNomiXP && oPM != oPC && nPcXP > GetXP(oPM))
            {{
                SetXP(oPM, nPcXP);
            }}

            // Krayt II : Transfusion vitale (strictement 1x / 6 secondes!)
            if (Ov_GetActiveCaracTree(oPM) == 3 && GetHasFeat(OV_KRA_2, oPM))
            {{
                int nMaxHP = GetMaxHitPoints(oPM);
                int nCurHP = GetCurrentHitPoints(oPM);
                int nMaxFP = GetMaxForcePoints(oPM);
                int nCurFP = GetCurrentForcePoints(oPM);
                if (nMaxFP > 0 && nCurFP < (nMaxFP / 2) && nCurHP > ((nMaxHP * 3) / 4))
                {{
                    int nHpCost = nMaxHP / 20;
                    int nFpGain = nMaxFP / 20;
                    if (nHpCost < 1) nHpCost = 1;
                    if (nFpGain < 1) nFpGain = 1;
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nHpCost, DAMAGE_TYPE_DARK_SIDE), oPM);
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHealForcePoints(nFpGain), oPM);
                }}
            }}
        }}
        i += 1;
    }}

    // Cristal personnel de l'Exile (ticks 1x/6s : Seigneur Sith +3 PF, Gardien +1 PV/niv hors combat)
    if (!GetIsDead(oPC) && Ov_HasPersonalCrystal(oPC))
    {{
        if (GetLevelByClass(CLASS_TYPE_SITHLORD, oPC) > 0)
        {{
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHealForcePoints(3), oPC);
        }}
        if (GetLevelByClass(CLASS_TYPE_JEDIGUARDIAN, oPC) > 0)
        {{
            if (GetIsInCombat(oPC))
            {{
                SetLocalNumber(oPC, 14, 2);
            }}
            else
            {{
                int nGState = GetLocalNumber(oPC, 14);
                if (nGState == 2) SetLocalNumber(oPC, 14, 0);
                if (GetLocalNumber(oPC, 14) == 0 && !GetHasSpellEffect(OV_SP_DEATH_FEAST, oPC))
                {{
                    int nBonusHP = GetHitDice(oPC);
                    if (nBonusHP > 0)
                    {{
                        SetLocalNumber(oPC, 14, 1);
                        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectTemporaryHitpoints(nBonusHP), oPC, 300.0);
                    }}
                }}
            }}
        }}
    }}
}}

int Ov_IsIncapacitated(object oTarget)
{{
    effect e = GetFirstEffect(oTarget);
    while (GetIsEffectValid(e))
    {{
        int nT = GetEffectType(e);
        if (nT == EFFECT_TYPE_STUNNED || nT == EFFECT_TYPE_PARALYZE || nT == EFFECT_TYPE_FRIGHTENED)
        {{
            return TRUE;
        }}
        e = GetNextEffect(oTarget);
    }}
    return FALSE;
}}

void Ov_ResetPushLock(object oVictim)
{{
    if (GetIsObjectValid(oVictim)) SetLocalNumber(oVictim, 28, 0);
}}

void Ov_ResetMutilate(object oVictim, int nTok)
{{
    if (GetIsObjectValid(oVictim) && GetLocalNumber(oVictim, 19) == nTok)
    {{
        SetLocalNumber(oVictim, 27, 0);
    }}
}}

void Ov_ResetArmorBreak(object oVictim, int nTok)
{{
    if (GetIsObjectValid(oVictim) && GetLocalNumber(oVictim, 20) == nTok)
    {{
        SetLocalNumber(oVictim, 25, 0);
    }}
}}

void Ov_ResetWMStack(object oPC, int nTok)
{{
    if (GetIsObjectValid(oPC) && GetLocalNumber(oPC, 21) == nTok)
    {{
        SetLocalNumber(oPC, 24, 0);
        Ov_RefreshPassives(oPC);
    }}
}}

void Ov_ResetSpectreKill(object oKiller, int nTok)
{{
    if (GetIsObjectValid(oKiller) && GetLocalNumber(oKiller, 17) == nTok)
    {{
        SetLocalNumber(oKiller, 18, 0);
        Ov_RefreshPassives(oKiller);
    }}
}}

void Ov_RemoveSupernaturalACDec(object oVictim)
{{
    effect e = GetFirstEffect(oVictim);
    while (GetIsEffectValid(e))
    {{
        if (GetEffectSubType(e) == SUBTYPE_SUPERNATURAL && GetEffectType(e) == EFFECT_TYPE_AC_DECREASE)
        {{
            RemoveEffect(oVictim, e);
        }}
        e = GetNextEffect(oVictim);
    }}
}}

const int OV_BOOL_WEAPON_IMPACT_TARGET = 33;
const int OV_BOOL_WEAPON_IMPACT_ATTACKER = 34;
const int OV_BOOL_DAMAGE_FROM_HOOK = 35;

void Ov_ClearWeaponImpact(object oAtk, object oVictim)
{{
    SetLocalBoolean(oAtk, OV_BOOL_WEAPON_IMPACT_ATTACKER, FALSE);
    SetLocalBoolean(oVictim, OV_BOOL_WEAPON_IMPACT_TARGET, FALSE);
}}

void Ov_ApplyDamageFromHook(object oVictim, int nDamage, int nType)
{{
    int bPrevious = GetLocalBoolean(oVictim, OV_BOOL_DAMAGE_FROM_HOOK);
    SetLocalBoolean(oVictim, OV_BOOL_DAMAGE_FROM_HOOK, TRUE);
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDamage, nType), oVictim);
    SetLocalBoolean(oVictim, OV_BOOL_DAMAGE_FROM_HOOK, bPrevious);
}}

int Ov_GetWeaponSize(int nBase)
{{
{weapon_size_body}
    return 0;
}}

int Ov_GetWeaponFocusFeat(int nBase)
{{
{weapon_focus_body}
    return -1;
}}

int Ov_GetIntrinsicAttackBonus(object oItem)
{{
    if (!GetIsObjectValid(oItem) || !GetItemHasItemProperty(oItem, ITEM_PROPERTY_ATTACK_BONUS)) return 0;
    int nBase = GetBaseItemType(oItem);
    string sTag = GetStringLowerCase(GetTag(oItem));
{intrinsic_attack_body}
    return 0;
}}

int Ov_IsNativeSaberBase(int nBase)
{{
    return nBase == 8 || nBase == 9 || nBase == 10;
}}

int Ov_GetJuyoConfirmationBonus(object oAtk)
{{
    object oMain = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oAtk);
    if (!GetIsObjectValid(oMain) || !Ov_IsNativeSaberBase(GetBaseItemType(oMain))) return 0;
    return IsFormActive(oAtk, FORM_SABER_VII_JUYO) ? 4 : 0;
}}

int Ov_GetNativeTwoWeaponAttack(object oAtk, int bOff, int bBalanced)
{{
    int nAttack = bOff ? -10 : (bBalanced ? -4 : -6);
    if (GetHasFeat(85, oAtk)) nAttack += bOff ? 8 : 4;
    else if (GetHasFeat(9, oAtk)) nAttack += bOff ? 6 : 2;
    else if (bOff && GetHasFeat(3, oAtk)) nAttack += 4;
    if (GetHasFeat(FEAT_SUPERIOR_WEAPON_FOCUS_TWO_WEAPON_3, oAtk)) nAttack += bOff ? 1 : 2;
    else if (!bOff && GetHasFeat(FEAT_SUPERIOR_WEAPON_FOCUS_TWO_WEAPON_2, oAtk)) nAttack += 2;
    else if (!bOff && GetHasFeat(FEAT_SUPERIOR_WEAPON_FOCUS_TWO_WEAPON_1, oAtk)) nAttack += 1;
    return nAttack;
}}

int Ov_EstimateWeaponAttack(object oAtk, object oWeapon)
{{
    object oMain = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oAtk);
    object oOff = GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, oAtk);
    object oGloves = GetItemInSlot(INVENTORY_SLOT_HANDS, oAtk);
    int nMain = GetIsObjectValid(oMain) ? GetBaseItemType(oMain) : -1;
    int bHasOff = GetIsObjectValid(oOff);
    int bOff = bHasOff && oWeapon == oOff;
    int nStrike = GetIsObjectValid(oWeapon) && oWeapon != oGloves ? GetBaseItemType(oWeapon) : -1;
    int nStr = GetAbilityModifier(ABILITY_STRENGTH, oAtk);
    int nDex = GetAbilityModifier(ABILITY_DEXTERITY, oAtk);
    int nInt = GetAbilityModifier(ABILITY_INTELLIGENCE, oAtk);
    int nWis = GetAbilityModifier(ABILITY_WISDOM, oAtk);
    // All supported classes use CLS_ATK_1. NPCs without a class breakdown use hit dice.
    int nAttack = GetLevelByPosition(1, oAtk) + GetLevelByPosition(2, oAtk) + GetLevelByPosition(3, oAtk);
    if (nAttack < 1) nAttack = GetHitDice(oAtk);
    if (Ov_IsRangedBaseItem(nStrike)
        || (nStrike >= 0 && nDex > nStr && (GetHasFeat(194, oAtk)
            || (Ov_IsNativeSaberBase(nStrike) && GetHasFeat(193, oAtk))))) nAttack += nDex;
    else nAttack += nStr;

    int nPassive = Ov_GetPassiveAttackBonus(oAtk, nMain, bHasOff, Ov_GetActiveCaracTree(oAtk), nStr, nDex, nInt, nWis);
    if (nPassive > 0) nAttack += nPassive;
    if (bHasOff && nMain >= 0)
    {{
        int nOffBase = GetBaseItemType(oOff);
        int bBalanced = Ov_GetWeaponSize(nOffBase) == GetCreatureSize(oAtk) - 1;
        if (Ov_IsDoubleBaseItem(nOffBase) && !Ov_IsRangedBaseItem(nOffBase)) bBalanced = TRUE;
        nAttack += Ov_GetNativeTwoWeaponAttack(oAtk, bOff, bBalanced);
        nAttack += Ov_GetAmbidexterityHandBonus(Ov_GetAmbidexterityRank(oAtk), bOff);
    }}
    else if (Ov_IsDoubleBaseItem(nMain) && !Ov_IsRangedBaseItem(nMain) && !Ov_IsMirror1MBaseItem(nMain))
    {{
        // A double weapon reports the same object on both swings. Use the main strike estimate.
        nAttack += Ov_GetNativeTwoWeaponAttack(oAtk, FALSE, TRUE);
    }}
    int nFocus = Ov_GetWeaponFocusFeat(nStrike);
    if (nFocus >= 0 && GetHasFeat(nFocus, oAtk)) nAttack++;
    if (Ov_IsNativeSaberBase(nMain) && IsFormActive(oAtk, FORM_SABER_VI_NIMAN)) nAttack++;
    if (!Ov_IsPartyMember(oAtk) && GetLocalBoolean(oAtk, OV_BOOL_ATARU_MARKED)
        && Ov_AtaruHasMarkEffect(oAtk)) nAttack -= 5;

    // Property 38 is per hand for weapons, generic for other slots.
    if (nStrike >= 0) nAttack += Ov_GetIntrinsicAttackBonus(oWeapon);
    nAttack += Ov_GetIntrinsicAttackBonus(oGloves);
    nAttack += Ov_GetIntrinsicAttackBonus(GetItemInSlot(INVENTORY_SLOT_HEAD, oAtk));
    nAttack += Ov_GetIntrinsicAttackBonus(GetItemInSlot(INVENTORY_SLOT_BODY, oAtk));
    nAttack += Ov_GetIntrinsicAttackBonus(GetItemInSlot(INVENTORY_SLOT_IMPLANT, oAtk));
    nAttack += Ov_GetIntrinsicAttackBonus(GetItemInSlot(INVENTORY_SLOT_BELT, oAtk));
    nAttack += Ov_GetIntrinsicAttackBonus(GetItemInSlot(INVENTORY_SLOT_LEFTARM, oAtk));
    nAttack += Ov_GetIntrinsicAttackBonus(GetItemInSlot(INVENTORY_SLOT_RIGHTARM, oAtk));
    return nAttack;
}}

int Ov_ConfirmWeaponThreat(int nRoll, int nAttack, int nJuyo, int nDefense)
{{
    return nRoll + nAttack + nJuyo >= nDefense;
}}

const int OV_TRACE_CONFIRMATION = FALSE; // Test builds can enable one line per eligible hit.

void Ov_TraceConfirmation(object oAtk, object oVictim, object oWeapon)
{{
    string sHand = "main";
    if (!GetIsObjectValid(oWeapon) || oWeapon == GetItemInSlot(INVENTORY_SLOT_HANDS, oAtk)) sHand = "unarmed";
    else if (oWeapon == GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, oAtk)) sHand = "off";
    else if (Ov_IsDoubleBaseItem(GetBaseItemType(oWeapon))) sHand = "double ?";
    string sWeapon = GetIsObjectValid(oWeapon) ? GetTag(oWeapon) : "-";
    SendMessageToPC(GetFirstPC(), "[D20-D2] " + GetTag(oAtk) + " > " + GetTag(oVictim)
        + " | " + sWeapon + " | " + sHand + " | Atk " + IntToString(Ov_EstimateWeaponAttack(oAtk, oWeapon))
        + " | AC " + IntToString(GetAC(oVictim)) + " | Juyo " + IntToString(Ov_GetJuyoConfirmationBonus(oAtk))
        + " | last feat " + IntToString(GetLastCombatFeatUsed(oAtk)));
}}

void Ov_ResolveWeaponCritical(object oVictim, object oWeapon, int nProfile, int nFam, int nDealt,
                              int nThreat, int bAmbush, int bSpectre, int bCrystal,
                              int bShien, int bDroidHook, int nDC)
{{
    object oAtk = OBJECT_SELF;
    if (GetIsDead(oVictim) || (oVictim == GetFirstPC() && !GetIsPlayerMadeCharacter(oVictim))) return;
    int bGuaranteedCrit = bAmbush || bSpectre;
    if (!bGuaranteedCrit && d20() > nThreat) return;

    int bCritical = !GetIsImmune(oVictim, IMMUNITY_TYPE_CRITICAL_HIT);
    if (bCritical && !bGuaranteedCrit)
    {{
        bCritical = Ov_ConfirmWeaponThreat(d20(), Ov_EstimateWeaponAttack(oAtk, oWeapon),
                                           Ov_GetJuyoConfirmationBonus(oAtk), GetAC(oVictim));
    }}
    object oPlayer = GetFirstPC();
    if (Ov_IsPartyMember(oAtk) || Ov_IsPartyMember(oVictim))
    {{
        if (bCritical) ExecuteScript("ov_crit_msg", oPlayer);
        else ExecuteScript("ov_crit_fail", oPlayer);
    }}

    // These controls depend on a threat, with their own Fortitude save.
    if (nFam == 1 && GetHasFeat(OV_SP_BLUNT_2, oAtk))
    {{
        if (!FortitudeSave(oVictim, nDC, SAVING_THROW_TYPE_NONE, oAtk))
        {{
            float fKD = GetHasFeat(OV_SP_BLUNT_3, oAtk) ? 12.0 : 6.0;
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectKnockdown(), oVictim, fKD);
        }}
        else Ov_CheckMatukaiPunish(oVictim, oAtk);
    }}
    else if (nFam == 7 && GetHasFeat(OV_SP_TAC_2, oAtk))
    {{
        if (!FortitudeSave(oVictim, nDC, SAVING_THROW_TYPE_NONE, oAtk))
        {{
            float fSt = GetHasFeat(OV_SP_TAC_3, oAtk) ? 12.0 : 6.0;
            effect eSt = (GetRacialType(oVictim) == RACIAL_TYPE_DROID) ? EffectDroidStun() : EffectStunned();
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSt, oVictim, fSt);
        }}
        else Ov_CheckMatukaiPunish(oVictim, oAtk);
    }}
    if (!bCritical || GetIsDead(oVictim)) return;

    // HK-47 shares the verdict instead of rolling its own critical.
    if (bDroidHook && Ov_GetDroidKind(oAtk) == 3)
    {{
        int nHKLvl = Ov_DroidGetLevel(oAtk);
        int nCapHK = (nHKLvl >= 22) ? 3 : ((nHKLvl >= 12) ? 2 : 1);
        int nUsedHK = GetLocalNumber(oAtk, OV_DRD_SLOT_HK_REGEN);
        int nCurHK = GetLocalNumber(oAtk, OV_DRD_SLOT_CHARGES);
        int nMaxHK = Ov_DroidMaxCharges(3, nHKLvl);
        if (nUsedHK < nCapHK && nCurHK < nMaxHK)
        {{
            SetLocalNumber(oAtk, OV_DRD_SLOT_HK_REGEN, nUsedHK + 1);
            SetLocalNumber(oAtk, OV_DRD_SLOT_CHARGES, nCurHK + 1);
            Ov_DroidSyncOffHide(oAtk);
        }}
    }}

    int nMultiplier = nProfile % 100;
    if (bShien) nMultiplier++;
    if (nFam == 8 && GetHasFeat(OV_SP_ASSASSIN_3, oAtk)) nMultiplier++;
    int nExtra = (nMultiplier - 1) * nDealt + Ov_RollMassiveCriticals(oWeapon);
    if (bCrystal) nExtra += d6(2);
    if (bGuaranteedCrit) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_FORCE_PUSH), oVictim);
    if (nExtra > 0) Ov_ApplyDamageFromHook(oVictim, nExtra, DAMAGE_TYPE_UNIVERSAL);
}}

// Reconstruit exactement m_pLastDamageList[14] (perte de PV reelle du coup) sans double-compter
// le de d'arme ni les degats elementaires stockes dans les slots 0..13 de swkotor2.exe.
int Ov_GetRealDamageDealt()
{{
    int nTotal = GetTotalDamageDealt();
    if (nTotal <= 0) return 0;
    int nByType = 0;
    int nMask = 1;
    int i = 0;
    while (i < 14)
    {{
        int nPart = GetDamageDealtByType(nMask);
        if (nPart > 0) nByType += nPart;
        nMask = nMask * 2;
        i++;
    }}
    int nReal = nTotal - nByType;
    return (nReal > 0) ? nReal : 0;
}}

void Ov_OnDamageHook(object oVictim)
{{
    if (GetLocalBoolean(oVictim, OV_BOOL_DAMAGE_FROM_HOOK)) return;
    object oAtk = GetLastDamager();
    if (!GetIsObjectValid(oAtk)) return;

    int nDealt = Ov_GetRealDamageDealt();
    object oW = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oAtk);
    object oL = GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, oAtk);
    int bWeaponImpact = GetLocalBoolean(oVictim, OV_BOOL_WEAPON_IMPACT_TARGET)
        && GetLocalBoolean(oAtk, OV_BOOL_WEAPON_IMPACT_ATTACKER) && GetIsEnemy(oVictim, oAtk);
    if (bWeaponImpact) Ov_ClearWeaponImpact(oAtk, oVictim);
    object oImpactWeapon = bWeaponImpact ? GetLastWeaponUsed(oAtk) : oW;
    if (bWeaponImpact && !GetIsObjectValid(oImpactWeapon))
    {{
        // A single main weapon also covers a double weapon's secondary swing.
        if (GetIsObjectValid(oL)) bWeaponImpact = FALSE;
        oImpactWeapon = oW;
    }}
    int nBI = GetIsObjectValid(oImpactWeapon) ? GetBaseItemType(oImpactWeapon) : -1;
    if (GetIsObjectValid(oImpactWeapon) && oImpactWeapon == GetItemInSlot(INVENTORY_SLOT_HANDS, oAtk)) nBI = -1;
    int nFam = Ov_GetWeaponFamily(nBI);
    int bIsRanged = (nBI >= 0) ? Ov_IsRangedBaseItem(nBI) : FALSE;
    int bIsMirror1M = (nBI >= 0) ? Ov_IsMirror1MBaseItem(nBI) : FALSE;
    int nLvl = GetHitDice(oAtk);
    if (nLvl < 1) nLvl = 1;

    int nStat = bIsRanged
        ? GetAbilityModifier(ABILITY_DEXTERITY, oAtk)
        : GetAbilityModifier(ABILITY_STRENGTH, oAtk);
    int nTree = Ov_GetActiveCaracTree(oAtk);
    if (nTree == 2 && !bIsRanged)
    {{
        int nD = GetAbilityModifier(ABILITY_DEXTERITY, oAtk);
        if (nD > nStat) nStat = nD;
    }}
    else if (nTree == 4 && bIsRanged && GetHasFeat(OV_GAN_2, oAtk))
    {{
        int nI = GetAbilityModifier(ABILITY_INTELLIGENCE, oAtk);
        if (nI > nStat) nStat = nI;
    }}

    // 1. Embuscade furtive & Spectre de la Force II / III
    int bAmbush = bWeaponImpact && (Ov_ConsumeStealthAmbush(oAtk) || IsStealthed(oAtk));
    int bSpectreKillCrit = bWeaponImpact && (GetLocalNumber(oAtk, 18) >= 2);
    if (bWeaponImpact && nDealt > 0 && bSpectreKillCrit) SetLocalNumber(oAtk, 18, 1);
    if (bAmbush && nDealt > 0 && !GetIsDead(oVictim) && GetHasSpell(157, oAtk))
    {{
        AssignCommand(oAtk, Ov_ApplyDamageFromHook(oVictim, d6(2), DAMAGE_TYPE_PIERCING));
        if (!FortitudeSave(oVictim, 10 + nLvl + nStat, SAVING_THROW_TYPE_NONE, oAtk))
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectStunned(), oVictim, 6.0);
        else Ov_CheckMatukaiPunish(oVictim, oAtk);
    }}

    if (GetIsDead(oVictim)) return;

    int nProfile = Ov_GetCriticalProfile(nBI);
    int nThreat = nProfile / 100;
    if (GetIsObjectValid(oImpactWeapon) && GetItemHasItemProperty(oImpactWeapon, ITEM_PROPERTY_KEEN)) nThreat *= 2;

    int bDuelPosture = (!GetIsObjectValid(oL) && (nBI == -1
        || (GetIsObjectValid(oW) && (!(Ov_IsDoubleBaseItem(nBI) || Ov_IsHeavy2HBaseItem(nBI)) || bIsMirror1M))));
    if (bDuelPosture)
    {{
        if (GetHasFeat(OV_DUE_3, oAtk)) nThreat += 3;
        else if (GetHasFeat(OV_DUE_2, oAtk)) nThreat += 2;
        else if (GetHasFeat(OV_DUE_1, oAtk)) nThreat += 1;
    }}
    int bSithAssnCrystal = (oAtk == GetFirstPC() && nFam == 4 && GetIsObjectValid(oImpactWeapon)
        && GetItemHasItemProperty(oImpactWeapon, 62) && GetLevelByClass(CLASS_TYPE_SITHASSASSIN, oAtk) > 0);
    if (bSithAssnCrystal) nThreat++;

    int nMainBase = GetIsObjectValid(oW) ? GetBaseItemType(oW) : -1;
    int bNativeSaber = Ov_IsNativeSaberBase(nMainBase);
    if (OV_TRACE_CONFIRMATION && bWeaponImpact && nProfile > 0 && nDealt > 0)
        Ov_TraceConfirmation(oAtk, oVictim, oImpactWeapon);
    int bNativeAtaru = bNativeSaber && IsFormActive(oAtk, FORM_SABER_IV_ATARU);
    if (Ov_IsAtaruActive(oAtk)) nThreat++;
    if (Ov_IsPartyMember(oAtk) && Ov_IsAtaruActive(oAtk) && !Ov_IsPartyMember(oVictim)
        && GetIsEnemy(oVictim, oAtk) && !Ov_AtaruHasMarkEffect(oVictim))
        AssignCommand(oAtk, Ov_AtaruApplyNow(oVictim));
    if (bNativeSaber && nThreat > 1 && IsFormActive(oAtk, FORM_SABER_III_SORESU)) nThreat--;
    int bShien = bNativeSaber && IsFormActive(oAtk, FORM_SABER_V_SHIEN);

    // Refonte Droides :
    //   a) Dome de Deflection T3 (OV_DRD_BOOL_DOME_REFL sur victime alliee) : renvoie 25% des degats a un attaquant ennemi (melee & distance)
    if (Ov_IsPartyMember(oVictim) && GetLocalBoolean(oVictim, OV_DRD_BOOL_DOME_REFL) && nDealt > 0
        && GetIsObjectValid(oAtk) && !GetIsDead(oAtk) && oAtk != oVictim && GetIsEnemy(oAtk, oVictim))
    {{
        int nRefl = nDealt / 4;
        if (nRefl < 1) nRefl = 1;
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_COM_BLASTER_DEFLECTION), oVictim);
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectBeam(VFX_BEAM_ION_RAY_01, oVictim, BODY_NODE_HAND), oAtk, 0.35);
        AssignCommand(oVictim, PlaySound("cb_ht_blastfrce1"));
        AssignCommand(oVictim, Ov_ApplyDamageFromHook(oAtk, nRefl, DAMAGE_TYPE_BLASTER));
    }}

    //   b) & c) Effets offensifs droide sur cible ennemie uniquement (garde de camp + garde anti-reentrance OnDamaged)
    int bPureUniv = (nDealt > 0 && GetDamageDealtByType(DAMAGE_TYPE_UNIVERSAL) == nDealt);
    int bDrdLocked = (!Ov_IsPartyMember(oVictim)) && GetLocalBoolean(oVictim, OV_DRD_BOOL_DMG_LOCK);
    if (!Ov_IsPartyMember(oVictim))
    {{
        int bLockNow = FALSE;

        //   b) Surcharge Optique (OV_DRD_BOOL_OPTIC_FF sur cible ennemie) : declenche les des d'Attaque Sournoise de tout allie
        //      (HK-47, Atton, Mira, Tir Assassin II, Vaurien, Assassin Sith, Protecteur) si non immunise et non deja furtif
        if (!bDrdLocked && !bPureUniv && GetLocalBoolean(oVictim, OV_DRD_BOOL_OPTIC_FF) && !bAmbush && nDealt > 0 && !GetIsImmune(oVictim, IMMUNITY_TYPE_SNEAK_ATTACK))
        {{
            int nSneakD = 0;
            int nSD = 10;
            while (nSD >= 1)
            {{
                if (GetHasFeat(59 + nSD, oAtk)) {{ nSneakD = nSD; break; }}
                nSD -= 1;
            }}
            if (nSneakD > 0)
            {{
                bLockNow = TRUE;
                AssignCommand(oAtk, Ov_ApplyDamageFromHook(oVictim, d6(nSneakD), DAMAGE_TYPE_PIERCING));
            }}
        }}

        //   c) Balise de Ciblage (T2/T3) & Rayon Decoupeur T3 (-4 RD) : non cumulables (max) et plafonnes a la RD estimee de la cible
        int nBalTier = Ov_DroidGetBaliseTier(oVictim);
        if (nBalTier >= 3) nThreat++;
        int nBalPen = (nBalTier == 2) ? (1 + (nLvl / 5)) : ((nBalTier >= 3) ? (2 + (nLvl / 4)) : 0);
        int nCutPen = GetLocalBoolean(oVictim, OV_DRD_BOOL_CUT_DEBUFF) ? 4 : 0;
        int nWantPen = (nBalPen > nCutPen) ? nBalPen : nCutPen;
        if (!bDrdLocked && !bPureUniv && nWantPen > 0 && nDealt > 0)
        {{
            // Estimation de la RD reelle de oVictim (0 sur cible sans RD : Sith/Assassin/armure legere)
            int nEstRD = 0;
            int nArmT = Ov_GetArmorTier(oVictim);
            if (nArmT == 2) nEstRD += 2;
            else if (nArmT == 3) nEstRD += 4;
            object oVBody = GetItemInSlot(INVENTORY_SLOT_BODY, oVictim);
            int nVBI = GetIsObjectValid(oVBody) ? GetBaseItemType(oVBody) : -1;
            if (nVBI == 67) nEstRD += 2;
            else if (nVBI == 68) nEstRD += 4;
            if (GetIsObjectValid(oVBody) && GetItemHasItemProperty(oVBody, 17)) nEstRD += 4;
            object oPC2 = GetFirstPC();
            int nPcL2 = GetIsObjectValid(oPC2) ? GetHitDice(oPC2) : nLvl;
            if (nPcL2 < 1) nPcL2 = 1;
            if (Ov_IsBoss(oVictim)) nEstRD += Ov_BestBossRD(nPcL2);
            string sVHide = Ov_GetHideTag(oVictim);
            if (sVHide == "ov_hide_beast_m" || sVHide == "ov_hide_beast_l") nEstRD += Ov_BestBeastRD(nPcL2);

            if (nWantPen > nEstRD) nWantPen = nEstRD;
            if (nWantPen > 0)
            {{
                bLockNow = TRUE;
                AssignCommand(oAtk, Ov_ApplyDamageFromHook(oVictim, nWantPen, DAMAGE_TYPE_UNIVERSAL));
            }}
        }}

        if (bLockNow)
        {{
            SetLocalBoolean(oVictim, OV_DRD_BOOL_DMG_LOCK, TRUE);
            AssignCommand(oVictim, DelayCommand(0.05, Ov_DroidClearDmgLock(oVictim)));
        }}
    }}

    if (nThreat > 19) nThreat = 19;
    // Ataru 261 can restore native threat on a saber with critthreat zero.
    // Keep its native resolution until a portable replacement preserves its targeted AC.
    if (bWeaponImpact && nProfile > 0 && nDealt > 0 && !bNativeAtaru)
        AssignCommand(oAtk, Ov_ResolveWeaponCritical(oVictim, oImpactWeapon, nProfile, nFam, nDealt,
            nThreat, bAmbush, bSpectreKillCrit, bSithAssnCrystal, bShien,
            !bDrdLocked && !bPureUniv, 10 + nLvl + nStat));

    if (GetIsDead(oVictim)) return;

    // 3. Procs des specialisations independants de la menace.
    if (nFam == 2 && GetHasFeat(OV_SP_PRIM_2, oAtk)) // Trad II-III : Bris d'armure -3 CA (cumulable en R3!)
    {{
        if (!FortitudeSave(oVictim, 5 + nLvl + nStat, SAVING_THROW_TYPE_NONE, oAtk))
        {{
            if (GetHasFeat(OV_SP_PRIM_3, oAtk))
            {{
                int nBr = GetLocalNumber(oVictim, 25) + 3;
                if (nBr > 12) nBr = 12;
                int nTokB = GetLocalNumber(oVictim, 20) + 1;
                if (nTokB > 200) nTokB = 1;
                SetLocalNumber(oVictim, 25, nBr);
                SetLocalNumber(oVictim, 20, nTokB);
                Ov_RemoveSupernaturalACDec(oVictim);
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SupernaturalEffect(EffectACDecrease(nBr)), oVictim, 18.0);
                DelayCommand(18.0, Ov_ResetArmorBreak(oVictim, nTokB));
            }}
            else
            {{
                Ov_RemoveSupernaturalACDec(oVictim);
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SupernaturalEffect(EffectACDecrease(3)), oVictim, 12.0);
            }}
        }}
        else Ov_CheckMatukaiPunish(oVictim, oAtk);
    }}
    else if (nFam == 3 && GetHasFeat(OV_SP_VIBRO_2, oAtk)) // Resonance II-III : Mutilation -4 (-8 empilable III)
    {{
        if (!ReflexSave(oVictim, 5 + nLvl + nStat, SAVING_THROW_TYPE_NONE, oAtk))
        {{
            int nPen = 4;
            if (GetHasFeat(OV_SP_VIBRO_3, oAtk))
            {{
                int nCur = GetLocalNumber(oVictim, 27);
                nPen = (nCur >= 4) ? (nCur + 2) : 4;
                if (nPen > 8) nPen = 8;
                int nTokM = GetLocalNumber(oVictim, 19) + 1;
                if (nTokM > 200) nTokM = 1;
                SetLocalNumber(oVictim, 27, nPen);
                SetLocalNumber(oVictim, 19, nTokM);
                DelayCommand(6.5, Ov_ResetMutilate(oVictim, nTokM));
            }}
            effect eMut = EffectLinkEffects(EffectAttackDecrease(nPen), EffectDamageDecrease(nPen, DAMAGE_TYPE_UNIVERSAL));
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eMut, oVictim, 6.0);
        }}
        else Ov_CheckMatukaiPunish(oVictim, oAtk);
    }}
    else if (nFam == 4 && GetHasFeat(OV_SP_LASER_2, oAtk)) // Laser II-III : Bris de volonte -4 saves (sans jet III)
    {{
        if (GetHasFeat(OV_SP_LASER_3, oAtk))
        {{
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectSavingThrowDecrease(SAVING_THROW_ALL, 4), oVictim, 12.0);
        }}
        else if (!WillSave(oVictim, 5 + nLvl + nStat, SAVING_THROW_TYPE_MIND_AFFECTING, oAtk))
        {{
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectSavingThrowDecrease(SAVING_THROW_ALL, 4), oVictim, 12.0);
        }}
        else Ov_CheckMatukaiPunish(oVictim, oAtk);
    }}
    else if (nFam == 6 && GetHasFeat(OV_SP_HEAVY_2, oAtk)) // Penetrant II : Repousse 3m (1x/round)
    {{
        if (GetLocalNumber(oVictim, 28) == 0)
        {{
            if (!FortitudeSave(oVictim, 5 + nLvl + nStat, SAVING_THROW_TYPE_NONE, oAtk))
            {{
                SetLocalNumber(oVictim, 28, 1);
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectForcePushTargeted(GetLocation(oAtk)), oVictim);
                DelayCommand(6.0, Ov_ResetPushLock(oVictim));
            }}
            else Ov_CheckMatukaiPunish(oVictim, oAtk);
        }}
    }}
    else if (nFam == 8 && GetHasFeat(OV_SP_ASSASSIN_2, oAtk)) // Assassin II : +2d6 degats sur cible incapacitee/embusquee
    {{
        if (bAmbush || Ov_IsIncapacitated(oVictim))
        {{
            AssignCommand(oAtk, Ov_ApplyDamageFromHook(oVictim, d6(2), DAMAGE_TYPE_PIERCING));
        }}
    }}

    // 3b. Armes soniques : On-Hit -2 DEX (DD scale 5 + Niv + Carac)
    if (nBI >= 0 && Ov_IsSonicBaseItem(nBI))
    {{
        if (!FortitudeSave(oVictim, 5 + nLvl + nStat, SAVING_THROW_TYPE_SONIC, oAtk))
        {{
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectAbilityDecrease(ABILITY_DEXTERITY, 2), oVictim, 12.0);
        }}
        else Ov_CheckMatukaiPunish(oVictim, oAtk);
    }}

    // 4. Cristal personnel de l'Exile : procs On-Hit de prestige (monte dans le sabre!)
    if (oAtk == GetFirstPC() && nFam == 4 && Ov_HasPersonalCrystal(oAtk))
    {{
        if (GetLevelByClass(CLASS_TYPE_JEDIWEAPONMASTER, oAtk) > 0)
        {{
            int nSt = GetLocalNumber(oAtk, 24) + 1;
            if (nSt > 5) nSt = 5;
            int nTokW = GetLocalNumber(oAtk, 21) + 1;
            if (nTokW > 200) nTokW = 1;
            SetLocalNumber(oAtk, 24, nSt);
            SetLocalNumber(oAtk, 21, nTokW);
            Ov_RefreshPassives(oAtk); // Regle T4 : AC integre dans l'unique EffectACIncrease!
            DelayCommand(12.0, Ov_ResetWMStack(oAtk, nTokW));
        }}
        if (GetLevelByClass(CLASS_TYPE_SITHMARAUDER, oAtk) > 0)
        {{
            int nH = GetMaxHitPoints(oAtk) / 100;
            if (nH < 1) nH = 1;
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nH), oAtk);
        }}
    }}
}}

void Ov_OnDeathHook(object oDead)
{{
    object oKiller = GetLastKiller();
    // Refonte Droides : Balise de Ciblage T3 -> transfert auto a l'ennemi vivant le plus proche (18 m, vu depuis un allie)
    if (!Ov_IsPartyMember(oDead) && Ov_DroidGetBaliseTier(oDead) == 3)
    {{
        Ov_DroidSetBaliseTier(oDead, 0);
        object oRef = (GetIsObjectValid(oKiller) && Ov_IsPartyMember(oKiller)) ? oKiller : GetFirstPC();
        object oNext = Ov_DroidFindEnemyNear(oRef, oDead, 18.0);
        if (GetIsObjectValid(oNext) && oNext != oDead)
        {{
            Ov_DroidApplyBalise(oRef, oNext, 3);
        }}
    }}
    if (GetLocalBoolean(oDead, OV_BOOL_ATARU_MARKED)) SetLocalBoolean(oDead, OV_BOOL_ATARU_MARKED, FALSE);
    if (!GetIsObjectValid(oKiller) || GetIsDead(oKiller)) return;
    // Spectre de la Force III : chaque kill donne prochaine attaque = critique confirme + +25% esquive 12s
    if (GetHasSpell(158, oKiller))
    {{
        int nTok = GetLocalNumber(oKiller, 17) + 1;
        if (nTok > 200) nTok = 1;
        SetLocalNumber(oKiller, 17, nTok);
        SetLocalNumber(oKiller, 18, 2);
        Ov_RefreshPassives(oKiller);
        DelayCommand(12.0, Ov_ResetSpectreKill(oKiller, nTok));
    }}
}}

void Ov_OnAttackedHook(object oDefender)
{{
    if (!GetIsObjectValid(oDefender) || GetIsDead(oDefender)) return;
    // Don QoL (196) : couper instantanement le boost vitesse hors combat des la 1re attaque
    if (GetHasFeat(196, oDefender) && Ov_HasQoLSpeedEffect(oDefender)) Ov_RefreshPassives(oDefender);
    object oAtkQoL = GetLastAttacker(oDefender);
    if (GetIsObjectValid(oAtkQoL) && GetIsEnemy(oDefender, oAtkQoL))
    {{
        SetLocalBoolean(oDefender, OV_BOOL_WEAPON_IMPACT_TARGET, TRUE);
        SetLocalBoolean(oAtkQoL, OV_BOOL_WEAPON_IMPACT_ATTACKER, TRUE);
        DelayCommand(0.1, SetLocalBoolean(oDefender, OV_BOOL_WEAPON_IMPACT_TARGET, FALSE));
        AssignCommand(oAtkQoL, DelayCommand(0.1, SetLocalBoolean(oAtkQoL, OV_BOOL_WEAPON_IMPACT_ATTACKER, FALSE)));
        if (Ov_IsPartyMember(oAtkQoL) && Ov_IsAtaruActive(oAtkQoL) && !Ov_IsPartyMember(oDefender) && !Ov_AtaruHasMarkEffect(oDefender))
            AssignCommand(oAtkQoL, Ov_AtaruApplyNow(oDefender));
        else if (Ov_IsPartyMember(oDefender) && Ov_IsAtaruActive(oDefender) && !Ov_IsPartyMember(oAtkQoL) && !GetIsDead(oAtkQoL))
        {{
            object oDefTgt = GetAttackTarget(oDefender);
            if ((!GetIsObjectValid(oDefTgt) || oDefTgt == oAtkQoL) && !Ov_AtaruHasMarkEffect(oAtkQoL))
                AssignCommand(oDefender, Ov_AtaruApplyNow(oAtkQoL));
        }}
    }}
    if (GetIsObjectValid(oAtkQoL) && GetHasFeat(196, oAtkQoL) && Ov_HasQoLSpeedEffect(oAtkQoL)) Ov_RefreshPassives(oAtkQoL);
    // Matukai III : riposte mod. SAG en degats directs si l'attaquant rate son coup
    if (Ov_GetActiveCaracTree(oDefender) == 5 && GetHasFeat(OV_MAT_3, oDefender))
    {{
        object oAttacker = GetLastAttacker(oDefender);
        if (GetIsObjectValid(oAttacker) && !GetIsDead(oAttacker) && GetTotalDamageDealt() == 0)
        {{
            int nWis = GetAbilityModifier(ABILITY_WISDOM, oDefender);
            if (nWis > 0)
            {{
                AssignCommand(oDefender, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nWis, DAMAGE_TYPE_BLUDGEONING), oAttacker));
            }}
        }}
    }}
}}
'''
    (SRC_DIR / "ov_inc_core.nss").write_text(code, encoding="latin1")
    return code


def build_wrappers() -> None:
    drain_hook = '''
void Ov_SithDrainForceCheck()
{
    if (!GetIsInCombat(OBJECT_SELF) || GetIsPC(OBJECT_SELF)) return;
    int nMaxFP = GetMaxForcePoints(OBJECT_SELF);
    if (nMaxFP <= 0) return;
    if (GetCurrentForcePoints(OBJECT_SELF) < ((nMaxFP * 30) / 100))
    {
        object oTarget = GetNearestCreature(CREATURE_TYPE_REPUTATION, REPUTATION_TYPE_ENEMY, OBJECT_SELF, 1, CREATURE_TYPE_PERCEPTION, PERCEPTION_SEEN);
        if (GetIsObjectValid(oTarget))
        {
            if (GetHasSpell(FORCE_POWER_MASTER_DRAIN_FORCE)) ActionCastSpellAtObject(FORCE_POWER_MASTER_DRAIN_FORCE, oTarget);
            else if (GetHasSpell(FORCE_POWER_IMPROVED_DRAIN_FORCE)) ActionCastSpellAtObject(FORCE_POWER_IMPROVED_DRAIN_FORCE, oTarget);
            else if (GetHasSpell(FORCE_POWER_DRAIN_FORCE)) ActionCastSpellAtObject(FORCE_POWER_DRAIN_FORCE, oTarget);
        }
    }
}
'''
    wrappers = {
        "k_hen_heartbt01": '#include "k_inc_switch"\n#include "ov_inc_core"\nvoid main() {\n    Ov_PartyTick6s();\n    Ov_RefreshPassives(OBJECT_SELF);\n    ExecuteScript("k_ai_master", OBJECT_SELF, KOTOR_HENCH_EVENT_ON_HEARTBEAT);\n}\n',
        "k_def_heartbt01": '#include "k_inc_switch"\n#include "ov_inc_core"\n' + drain_hook + '\nvoid main() {\n    Ov_PartyTick6s();\n    Ov_RefreshPassives(OBJECT_SELF);\n    Ov_SithDrainForceCheck();\n    ExecuteScript("k_ai_master", OBJECT_SELF, KOTOR_DEFAULT_EVENT_ON_HEARTBEAT);\n}\n',
        "k_hen_damage01": '''#include "k_inc_switch"
#include "ov_inc_core"
void main() {
    // 003EBO has a module-local TSLRCM handler shadowed by this Override script.
    if (GetModuleName() == "003EBO"
        && OBJECT_SELF == GetObjectByTag("VisasMarr")
        && GetCurrentHitPoints(OBJECT_SELF) <= 1)
    {
        SetGlobalNumber("003_Visas_Trn_Won", 1);
        ExecuteScript("k_trainend", GetArea(GetFirstPC()), 200);
        return;
    }

    Ov_OnDamageHook(OBJECT_SELF);
    ExecuteScript("k_ai_master", OBJECT_SELF, KOTOR_HENCH_EVENT_ON_DAMAGE);
}
''',
        "k_def_damage01":  '#include "k_inc_switch"\n#include "ov_inc_core"\nvoid main() {\n    Ov_OnDamageHook(OBJECT_SELF);\n    ExecuteScript("k_ai_master", OBJECT_SELF, KOTOR_DEFAULT_EVENT_ON_DAMAGE);\n}\n',
        "k_hen_attacked01": '#include "k_inc_switch"\n#include "ov_inc_core"\nvoid main() {\n    Ov_OnAttackedHook(OBJECT_SELF);\n    ExecuteScript("k_ai_master", OBJECT_SELF, KOTOR_HENCH_EVENT_ON_ATTACKED);\n}\n',
        "k_def_attacked01": '#include "k_inc_switch"\n#include "ov_inc_core"\nvoid main() {\n    Ov_PollStealth();\n    Ov_OnAttackedHook(OBJECT_SELF);\n    ExecuteScript("k_ai_master", OBJECT_SELF, KOTOR_DEFAULT_EVENT_ON_ATTACKED);\n}\n',
        "k_def_death01":    '#include "k_inc_switch"\n#include "ov_inc_core"\nvoid main() {\n    Ov_OnDeathHook(OBJECT_SELF);\n    ExecuteScript("k_ai_master", OBJECT_SELF, KOTOR_DEFAULT_EVENT_ON_DEATH);\n}\n',
    }
    for name, code in wrappers.items():
        compile_script(name, code)


def build_support_scripts() -> None:
    """Compile k_sup_bands, k_sup_healing, k_trp_generic, k_sup_grenade et a_addcombatpre."""
    # 1. k_sup_bands.nss : Armure Tactique I (+100% duree), II/III (x1.5/x2 absorption, C3) + Affranchi II (+25%)
    bands = (REF_SCRIPTS / "k_sup_bands.nss").read_text(encoding="latin1")
    bands = bands.replace('#include "k_inc_debug"', '#include "k_inc_debug"\n#include "ov_inc_core"', 1)
    bands_hook = '''    // Overhaul : Armure Tactique I-III (duree x2, absorption x1.5/x2) + Affranchi II (+25%)
    int nOvArmTier = Ov_GetArmorTier(OBJECT_SELF);
    if (nOvArmTier == 2 && GetHasFeat(OV_ARM_M1, OBJECT_SELF))
    {
        fDuration = fDuration * 2.0;
    }
    int nOvTactTier = 0;
    if (nOvArmTier == 2)
    {
        if (GetHasFeat(OV_ARM_M3, OBJECT_SELF)) nOvTactTier = 2;
        else if (GetHasFeat(OV_ARM_M2, OBJECT_SELF)) nOvTactTier = 1;
    }
    int nOvUnb2 = GetHasFeat(OV_UNB_2, OBJECT_SELF) ? 21 : 0;
    nShield = nShield + (nOvTactTier * 42) + nOvUnb2;

    effect eShield = EffectForceShield(nShield);'''
    assert "effect eShield = EffectForceShield(nShield);" in bands
    bands = bands.replace("effect eShield = EffectForceShield(nShield);", bands_hook, 1)
    compile_script("k_sup_bands", bands)

    # 2. k_sup_healing.nss : Affranchi II (+25% medpacs/kits) + Echo des Liens L3 (partage groupe)
    heal = (REF_SCRIPTS / "k_sup_healing.nss").read_text(encoding="latin1")
    heal = heal.replace('#include "k_inc_force"', '#include "k_inc_force"\n#include "ov_inc_core"', 1)
    heal = heal.replace(
        "int nHeal = 10;",
        "int nHeal = 10;\n        if (GetHasFeat(OV_UNB_2, OBJECT_SELF)) nHeal = (nHeal * 125) / 100;",
        1,
    )
    heal_old = "eHeal = EffectHeal(nSkill);\n        ApplyEffectToObject(DURATION_TYPE_INSTANT, eHeal, GetSpellTarget());"
    heal_old_crlf = heal_old.replace("\n", "\r\n")
    heal_new = '''if (GetHasFeat(OV_UNB_2, OBJECT_SELF))
        {
            nSkill = (nSkill * 125) / 100;
        }
        eHeal = EffectHeal(nSkill);
        object oHealTarget = GetSpellTarget();
        ApplyEffectToObject(DURATION_TYPE_INSTANT, eHeal, oHealTarget);
        // Echo des Liens L3 : partage des soins medpacs/kits avec tout le groupe
        if (GetLocalNumber(OBJECT_SELF, 23) >= 3)
        {
            int nEi = 0;
            while (nEi < 3)
            {
                object oEPM = GetPartyMemberByIndex(nEi);
                if (GetIsObjectValid(oEPM) && !GetIsDead(oEPM) && oEPM != oHealTarget)
                {
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nSkill), oEPM);
                }
                nEi += 1;
            }
        }'''
    if heal_old_crlf in heal:
        heal = heal.replace(heal_old_crlf, heal_new, 1)
    elif heal_old in heal:
        heal = heal.replace(heal_old, heal_new, 1)
    else:
        raise RuntimeError("Anchor not found in k_sup_healing.nss")
    compile_script("k_sup_healing", heal)

    # 3. k_trp_generic.nss : Gand I (+5%/rang Demolition) + Affranchi II (+25%) + Esquive Totale 1/2 sur echec
    #    + Scaling DD mines posees par le groupe : (15 + Tier) + Niv + mod. INT (pre-placees = 15/20/25/30/35)
    #    + Correctifs vanilla : FLASH_STUN WillSave(nDC) + POISON_GAS FortitudeSave(nDC) sur mines groupe
    trp = (REF_SCRIPTS / "k_trp_generic.nss").read_text(encoding="latin1")
    trp_helpers = '''#include "k_inc_debug"
#include "ov_inc_core"

int Ov_CalcMineDC(int nVanillaDC, int nDemoSkill)
{
    if (nDemoSkill <= 0) return nVanillaDC;
    int nTier = (nVanillaDC - 10) / 5;
    if (nTier < 1) nTier = 1;
    if (nTier > 5) nTier = 5;
    object oBest = OBJECT_INVALID;
    int nBestDiff = 9999;
    int nBestScore = -999;
    int i = 0;
    while (i < 3)
    {
        object oPM = GetPartyMemberByIndex(i);
        if (GetIsObjectValid(oPM))
        {
            int nSk = GetSkillRank(SKILL_DEMOLITIONS, oPM);
            if (nSk > 0)
            {
                int nDiff = nSk - nDemoSkill;
                if (nDiff < 0) nDiff = -nDiff;
                int nScore = GetHitDice(oPM) + GetAbilityModifier(ABILITY_INTELLIGENCE, oPM);
                if (nDiff < nBestDiff || (nDiff == nBestDiff && nScore > nBestScore))
                {
                    nBestDiff = nDiff;
                    nBestScore = nScore;
                    oBest = oPM;
                }
            }
        }
        i += 1;
    }
    if (!GetIsObjectValid(oBest)) oBest = GetFirstPC();
    int nLvl = GetHitDice(oBest);
    if (nLvl < 1) nLvl = 1;
    int nIntMod = GetAbilityModifier(ABILITY_INTELLIGENCE, oBest);
    return (15 + nTier) + nLvl + nIntMod;
}

int Ov_ScaleMineDamage(int nBaseDmg, int nDemoSkill)
{
    if (nDemoSkill <= 0) return nBaseDmg;
    int bHasGand1 = FALSE;
    int bHasUnb2 = FALSE;
    int i = 0;
    while (i < 3)
    {
        object oPM = GetPartyMemberByIndex(i);
        if (GetIsObjectValid(oPM))
        {
            if (Ov_GetActiveCaracTree(oPM) == 4 && GetHasFeat(OV_GAN_1, oPM)) bHasGand1 = TRUE;
            if (GetHasFeat(OV_UNB_2, oPM)) bHasUnb2 = TRUE;
        }
        i += 1;
    }
    int nOut = nBaseDmg;
    if (bHasGand1) nOut = nOut + (nOut * nDemoSkill * 5) / 100;
    if (bHasUnb2) nOut = (nOut * 125) / 100;
    return nOut;
}

int Ov_MineReflexDmg(int nDamage, object oTarget, int nDC)
{
    int bSaved = ReflexSave(oTarget, nDC, SAVING_THROW_TYPE_NONE);
    if (bSaved)
    {
        if (GetHasFeat(FEAT_EVASION, oTarget)) return 0;
        return nDamage / 2;
    }
    if (GetHasFeat(FEAT_EVASION, oTarget)) return nDamage / 2;
    return nDamage;
}
'''
    trp = trp.replace("\r\n", "\n")
    trp = trp.replace('#include "k_inc_debug"', trp_helpers, 1)
    # Assigner nDC vanilla (15/20/25/30/35) aux mines a gaz avant Ov_CalcMineDC
    for gas_old, gas_dc in (
        ("if(nTrapID == TRAP_BASE_TYPE_POISON_GAS_MINOR) {ePoison = EffectPoison(POISON_DAMAGE_MILD);}", 15),
        ("if(nTrapID == TRAP_BASE_TYPE_POISON_GAS_AVERAGE) {ePoison = EffectPoison(POISON_DAMAGE_AVERAGE);}", 20),
        ("if(nTrapID == TRAP_BASE_TYPE_POISON_GAS_STRONG) {ePoison = EffectPoison(POISON_ABILITY_AND_DAMAGE_AVERAGE);}", 25),
        ("if(nTrapID == TRAP_BASE_TYPE_POISON_GAS_DEADLY) {ePoison = EffectPoison(POISON_DAMAGE_VIRULENT);}", 30),
        ("if(nTrapID == TRAP_BASE_TYPE_POISON_GAS_DEVASTATING) {ePoison = EffectPoison(POISON_ABILITY_AND_DAMAGE_VIRULENT);}", 35),
    ):
        assert gas_old in trp, f"POISON_GAS line missing: {gas_old}"
        trp = trp.replace(gas_old, gas_old[:-1] + f" nDC = {gas_dc};}}", 1)
    # Appliquer Ov_CalcMineDC sur les 5 familles (pre-placees nDemoSkill==0 -> nDC vanilla intact)
    assert trp.count("int nDemoSkill = GetOwnerDemolitionsSkill( OBJECT_SELF );") == 5
    trp = trp.replace(
        "int nDemoSkill = GetOwnerDemolitionsSkill( OBJECT_SELF );",
        "int nDemoSkill = GetOwnerDemolitionsSkill( OBJECT_SELF );\n        nDC = Ov_CalcMineDC(nDC, nDemoSkill);",
    )
    # Retirer l'ancien +nDemoSkill/5 de FLASH_STUN (remplace par Ov_CalcMineDC) et corriger WillSave(15 -> nDC)
    assert "nDC += (nDemoSkill / 5);" in trp
    trp = trp.replace("nDC += (nDemoSkill / 5);", "// Overhaul: DD calcule par Ov_CalcMineDC", 1)
    assert "if(!WillSave(oTarget, 15) &&" in trp
    trp = trp.replace(
        "if(!WillSave(oTarget, 15) &&",
        "if(!WillSave(oTarget, nDC, SAVING_THROW_TYPE_MIND_AFFECTING) &&",
        1,
    )
    # Mines a gaz posees par le groupe : jet initial FortitudeSave(nDC) avant d'appliquer ePoison
    gas_cond = "if(GetRacialType(oTarget) != RACIAL_TYPE_DROID  && !GetIsNeutral(oTarget, OBJECT_SELF))"
    assert gas_cond in trp
    trp = trp.replace(
        gas_cond,
        "if(GetRacialType(oTarget) != RACIAL_TYPE_DROID && !GetIsNeutral(oTarget, OBJECT_SELF) && (nDemoSkill <= 0 || !FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_POISON)))",
        1,
    )
    trp = trp.replace(
        "nDamage += nDemoSkill;//RWT-OEI 05/24/04 - Took out the /5 per Fergus",
        "nDamage += nDemoSkill; nDamage = Ov_ScaleMineDamage(nDamage, nDemoSkill);",
    )
    trp = trp.replace(
        "nDamage += 3 * nDemoSkill / 2;//RWT-OEI 05/24/04 - Changed to (3*skill)/2 per Fergus",
        "nDamage += (3 * nDemoSkill) / 2; nDamage = Ov_ScaleMineDamage(nDamage, nDemoSkill);",
    )
    # Sonic mine only (avoid double-matching the already patched frag line!)
    trp = re.sub(
        r"nDamage \+= nDemoSkill;(?!\s*nDamage = Ov_ScaleMineDamage)",
        "nDamage += nDemoSkill; nDamage = Ov_ScaleMineDamage(nDamage, nDemoSkill);",
        trp,
    )
    trp = trp.replace("GetReflexAdjustedDamage(nDamage, oTarget, nDC)", "Ov_MineReflexDmg(nDamage, oTarget, nDC)")
    # Eviter de muter nDamage dans la boucle Frag/Plasma entre cibles (bug vanilla corrige aussi!)
    trp = trp.replace(
        "nDamage = Ov_MineReflexDmg(nDamage, oTarget, nDC);\n                eDamage = EffectDamage(nDamage, DAMAGE_TYPE_PIERCING);",
        "int nDmgApp = Ov_MineReflexDmg(nDamage, oTarget, nDC);\n                eDamage = EffectDamage(nDmgApp, DAMAGE_TYPE_PIERCING);",
    )
    trp = trp.replace(
        "nDamage = Ov_MineReflexDmg(nDamage, oTarget, nDC);\n                eDamage = EffectDamage(nDamage, DAMAGE_TYPE_BLASTER);",
        "int nDmgApp = Ov_MineReflexDmg(nDamage, oTarget, nDC);\n                eDamage = EffectDamage(nDmgApp, DAMAGE_TYPE_BLASTER);",
    )
    compile_script("k_trp_generic", trp)

    # 4. a_addcombatpre.nss : Premonition du combat -> +10% esquive (don OV_BATTLE_PRECOG)
    combatpre = '''//:: a_addcombatpre - Premonition du combat Echani (+10% esquive melee)
#include "ov_inc_core"
void main()
{
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC)) return;
    if (!GetHasFeat(OV_BATTLE_PRECOG, oPC))
    {
        GrantFeat(OV_BATTLE_PRECOG, oPC);
    }
    Ov_RefreshPassives(oPC);
}
'''
    compile_script("a_addcombatpre", combatpre)

    # 5. k_sup_grenade.nss : refonte propre (DD 10+Niv+INT, +2 roquettes/flechettes, Poison scale,
    #    Gand I +5%/Demo sur TOUTES grenades/roquettes, Affranchi II +25%,
    #    Gand III rayon 6m + percage Esquive Totale + 50% remboursement, Esquive Totale 1/2 sur echec, Matukai II)
    grenade_code = '''//:: k_sup_grenade - Grenades, Roquettes & Flechettes (KotOR 2 Overhaul)
#include "k_inc_debug"
#include "k_inc_force"
#include "ov_inc_core"

int GR_GetGrenadeDC(object oTarget)
{
    int nDC = 0;
    if (GetHasFeat(FEAT_UNCANNY_DODGE_1, oTarget))
    {
        nDC += 2;
        if (GetHasFeat(FEAT_UNCANNY_DODGE_2, oTarget)) nDC += 2;
    }
    return nDC;
}

int Ov_IsRocketOrDart(int nSpell)
{
    return (nSpell == 185 || (nSpell >= 190 && nSpell <= 199));
}

int Ov_HasGand3(object oCaster)
{
    return (Ov_GetActiveCaracTree(oCaster) == 4 && GetHasFeat(OV_GAN_3, oCaster));
}

int Ov_GrBaseDC(int nSpell)
{
    int nDC = 10 + GetHitDice(OBJECT_SELF) + GetAbilityModifier(ABILITY_INTELLIGENCE, OBJECT_SELF);
    if (Ov_IsRocketOrDart(nSpell)) nDC += 2;
    return nDC;
}

int Ov_GrScaleDmg(int nDamage)
{
    if (Ov_GetActiveCaracTree(OBJECT_SELF) == 4 && GetHasFeat(OV_GAN_1, OBJECT_SELF))
    {
        nDamage = nDamage + (nDamage * GetSkillRank(SKILL_DEMOLITIONS, OBJECT_SELF) * 5) / 100;
    }
    if (GetHasFeat(OV_UNB_2, OBJECT_SELF))
    {
        nDamage = (nDamage * 125) / 100;
    }
    return nDamage;
}

int Ov_GrReflexRoll(object oTarget, int nDamage, int nDC, int nDmgType, int nSaveType, float fDelay = 0.0)
{
    int bGand3 = Ov_HasGand3(OBJECT_SELF);
    int bEvasion = GetHasFeat(FEAT_EVASION, oTarget);
    int bSaved = ReflexSave(oTarget, nDC, nSaveType, OBJECT_SELF);
    int nApply = nDamage;
    if (bSaved)
    {
        Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
        if (bEvasion && !bGand3) nApply = 0;
        else nApply = nDamage / 2;
    }
    else
    {
        if (bEvasion && !bGand3) nApply = nDamage / 2;
    }
    if (nApply > 0)
    {
        if (fDelay > 0.0) DelayCommand(fDelay, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nApply, nDmgType), oTarget));
        else ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nApply, nDmgType), oTarget);
    }
    return bSaved;
}

string Ov_GetGrenadeResRef(int nSpell)
{
    if (nSpell == 87 || nSpell == 246) return "g_w_fraggren01";
    if (nSpell == 88 || nSpell == 247) return "g_w_stungren01";
    if (nSpell == 89 || nSpell == 248) return "g_w_thermldet01";
    if (nSpell == 90 || nSpell == 249) return "g_w_poisngren01";
    if (nSpell == 91 || nSpell == 250) return "g_w_sonicgren01";
    if (nSpell == 186 || nSpell == 255) return "g_w_sonicdet01";
    if (nSpell == 187 || nSpell == 256) return "g_w_sonicdet02";
    if (nSpell == 92 || nSpell == 251) return "g_w_adhsvgren001";
    if (nSpell == 93 || nSpell == 252) return "g_w_cryobgren001";
    if (nSpell == 94 || nSpell == 253) return "g_w_firegren001";
    if (nSpell == 95 || nSpell == 254) return "g_w_iongren01";
    return "";
}

void main()
{
    int nSpell = GetSpellId();
    int nDamage = 0;
    int nDC = Ov_GrBaseDC(nSpell);
    int nDCCheck = nDC;
    int nVFX = 0;
    int nFeat = GetHasFeat(FEAT_WEAPON_SPECIALIZATION_GRENADE) ? 6 : 0;
    float fRad = Ov_HasGand3(OBJECT_SELF) ? 6.0 : 4.0;
    location lLoc = GetSpellTargetLocation();
    object oTarget;

    if (nSpell == 87 || nSpell == 246) // Fragmentation
    {
        ApplyEffectAtLocation(DURATION_TYPE_INSTANT, EffectVisualEffect(1044), lLoc);
        nVFX = 3003;
        nDamage = Ov_GrScaleDmg(20 + nFeat);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                Ov_GrReflexRoll(oTarget, nDamage, nDC - GR_GetGrenadeDC(oTarget), DAMAGE_TYPE_PIERCING, SAVING_THROW_TYPE_NONE);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 88 || nSpell == 247) // Stun Grenade
    {
        nVFX = 3004;
        effect eStun = EffectLinkEffects(SetEffectIcon(EffectStunned(), 41), EffectVisualEffect(VFX_IMP_STUN));
        effect eDroidStun = EffectDroidStun();
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                if (!WillSave(oTarget, nDC - GR_GetGrenadeDC(oTarget), SAVING_THROW_TYPE_SONIC, OBJECT_SELF))
                {
                    if (GetRacialType(oTarget) == RACIAL_TYPE_DROID) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eDroidStun, oTarget, 9.0);
                    else if (!GetIsLinkImmune(oTarget, eStun)) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eStun, oTarget, 9.0);
                }
                else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 89 || nSpell == 248) // Thermal Detonator
    {
        ApplyEffectAtLocation(DURATION_TYPE_INSTANT, EffectVisualEffect(1044), lLoc);
        nVFX = 3005;
        nDamage = Ov_GrScaleDmg(60 + nFeat);
        effect ePush = EffectForcePushTargeted(lLoc);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                Ov_GrReflexRoll(oTarget, nDamage, nDC - GR_GetGrenadeDC(oTarget), DAMAGE_TYPE_BLASTER, SAVING_THROW_TYPE_BLASTER, 0.5);
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, ePush, oTarget, 0.1);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 90 || nSpell == 249) // Poison Grenade (DD scale scripte!)
    {
        nVFX = 3006;
        effect ePoison = EffectPoison(POISON_DAMAGE_AVERAGE);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget) && GetRacialType(oTarget) != RACIAL_TYPE_DROID)
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                if (!FortitudeSave(oTarget, nDC - GR_GetGrenadeDC(oTarget), SAVING_THROW_TYPE_POISON, OBJECT_SELF))
                {
                    if (!GetIsPoisoned(oTarget)) ApplyEffectToObject(DURATION_TYPE_PERMANENT, ePoison, oTarget);
                }
                else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 91 || nSpell == 250 || nSpell == 186 || nSpell == 187 || nSpell == 255 || nSpell == 256) // Sonic 1 / 2 / 3
    {
        nVFX = 3007;
        int nDexPen = 6;
        int nBase = 20;
        if (nSpell == 187 || nSpell == 256) { nBase = 12; nDexPen = 4; }
        else if (nSpell == 186 || nSpell == 255) { nBase = 6; nDexPen = 2; }
        nDamage = Ov_GrScaleDmg(nBase + nFeat);
        effect eDex = SetEffectIcon(EffectAbilityDecrease(ABILITY_DEXTERITY, nDexPen), 41);
        int bGand3 = Ov_HasGand3(OBJECT_SELF);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                int bEvasion = GetHasFeat(FEAT_EVASION, oTarget);
                if (!WillSave(oTarget, nDC - GR_GetGrenadeDC(oTarget), SAVING_THROW_TYPE_SONIC, OBJECT_SELF))
                {
                    int nApp = (bEvasion && !bGand3) ? (nDamage / 2) : nDamage;
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nApp, DAMAGE_TYPE_SONIC), oTarget);
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eDex, oTarget, 30.0);
                }
                else
                {
                    Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
                    int nApp = (bEvasion && !bGand3) ? 0 : (nDamage / 2);
                    if (nApp > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nApp, DAMAGE_TYPE_SONIC), oTarget);
                }
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 92 || nSpell == 251) // Adhesive Grenade
    {
        nVFX = 3008;
        effect eEnt = SetEffectIcon(EffectEntangle(), 43);
        effect eGoo = EffectVisualEffect(1038);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                if (!GetIsLinkImmune(oTarget, eEnt) || GetRacialType(oTarget) == RACIAL_TYPE_DROID)
                {
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eEnt, oTarget, 15.0);
                    DelayCommand(0.8, ApplyEffectAtLocation(DURATION_TYPE_INSTANT, eGoo, GetLocation(oTarget)));
                }
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 93 || nSpell == 252) // Cryoban Grenade
    {
        nVFX = 3009;
        nDamage = Ov_GrScaleDmg(20 + nFeat);
        effect ePara = SetEffectIcon(EffectParalyze(), 44);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                int bSaved = Ov_GrReflexRoll(oTarget, nDamage, nDC - GR_GetGrenadeDC(oTarget), DAMAGE_TYPE_COLD, SAVING_THROW_TYPE_COLD);
                if (!bSaved && (!GetIsLinkImmune(oTarget, ePara) || GetRacialType(oTarget) == RACIAL_TYPE_DROID))
                {
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, ePara, oTarget, 6.0);
                }
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 94 || nSpell == 253) // Plasma Grenade
    {
        ApplyEffectAtLocation(DURATION_TYPE_INSTANT, EffectVisualEffect(1044), lLoc);
        nVFX = 3010;
        nDamage = Ov_GrScaleDmg(36 + nFeat);
        effect eHorror = EffectHorrified();
        effect eFlame = EffectVisualEffect(VFX_IMP_FLAME);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                int bSaved = Ov_GrReflexRoll(oTarget, nDamage, nDC - GR_GetGrenadeDC(oTarget), DAMAGE_TYPE_FIRE, SAVING_THROW_TYPE_FIRE);
                if (!bSaved)
                {
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, eFlame, oTarget);
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eHorror, oTarget, 2.0);
                }
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 95 || nSpell == 254) // Ion Grenade
    {
        nVFX = 3011;
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                int nIonBase = 15 + nFeat + ((GetRacialType(oTarget) == RACIAL_TYPE_DROID) ? 30 : 0);
                Ov_GrReflexRoll(oTarget, Ov_GrScaleDmg(nIonBase), nDC - GR_GetGrenadeDC(oTarget), DAMAGE_TYPE_ION, SAVING_THROW_TYPE_ION);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 185) // Explosive Rocket
    {
        oTarget = GetSpellTargetObject();
        ApplyEffectAtLocation(DURATION_TYPE_INSTANT, EffectVisualEffect(1044), lLoc);
        nVFX = 3005;
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            if (!ReflexSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, OBJECT_SELF))
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Ov_GrScaleDmg(10), DAMAGE_TYPE_PIERCING), oTarget);
            else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
        }
        nDamage = Ov_GrScaleDmg(24);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                Ov_GrReflexRoll(oTarget, nDamage, nDC, DAMAGE_TYPE_PIERCING, SAVING_THROW_TYPE_NONE);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 190) // Buster Rocket
    {
        oTarget = GetSpellTargetObject();
        nVFX = 3005;
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            Ov_GrReflexRoll(oTarget, Ov_GrScaleDmg(50), nDC, DAMAGE_TYPE_PIERCING, SAVING_THROW_TYPE_NONE);
        }
    }
    else if (nSpell == 191) // Poison Rocket (DD scale scripte!)
    {
        oTarget = GetSpellTargetObject();
        nVFX = 3006;
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            if (!ReflexSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, OBJECT_SELF))
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Ov_GrScaleDmg(10), DAMAGE_TYPE_PIERCING), oTarget);
            else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
        }
        effect ePoison = EffectPoison(POISON_DAMAGE_ROCKET);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget) && GetRacialType(oTarget) != RACIAL_TYPE_DROID)
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                if (!FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_POISON, OBJECT_SELF))
                {
                    if (!GetIsPoisoned(oTarget)) ApplyEffectToObject(DURATION_TYPE_PERMANENT, ePoison, oTarget);
                }
                else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 192) // Ion Rocket
    {
        oTarget = GetSpellTargetObject();
        nVFX = 3011;
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            if (!ReflexSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, OBJECT_SELF))
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Ov_GrScaleDmg(10), DAMAGE_TYPE_PIERCING), oTarget);
            else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
        }
        nDamage = Ov_GrScaleDmg(48);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                Ov_GrReflexRoll(oTarget, nDamage, nDC, DAMAGE_TYPE_ION, SAVING_THROW_TYPE_ION);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 193) // Plasma Rocket
    {
        oTarget = GetSpellTargetObject();
        ApplyEffectAtLocation(DURATION_TYPE_INSTANT, EffectVisualEffect(1044), lLoc);
        nVFX = 3010;
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            if (!ReflexSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, OBJECT_SELF))
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Ov_GrScaleDmg(10), DAMAGE_TYPE_PIERCING), oTarget);
            else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
        }
        nDamage = Ov_GrScaleDmg(36);
        oTarget = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        while (GetIsObjectValid(oTarget))
        {
            if (!GetIsNeutral(oTarget))
            {
                SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
                Ov_GrReflexRoll(oTarget, nDamage, nDC, DAMAGE_TYPE_FIRE, SAVING_THROW_TYPE_FIRE);
            }
            oTarget = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, FALSE);
        }
    }
    else if (nSpell == 194) // Concussion Rocket
    {
        oTarget = GetSpellTargetObject();
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            if (!ReflexSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, OBJECT_SELF))
            {
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(1, DAMAGE_TYPE_BLUDGEONING), oTarget);
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectForcePushed(), oTarget, 0.1);
                DelayCommand(2.55, ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectStunned(), oTarget, 9.0));
            }
            else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
        }
    }
    else if (nSpell == 195) // Poison Dart (DD scale scripte!)
    {
        oTarget = GetSpellTargetObject();
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(1, DAMAGE_TYPE_PIERCING), oTarget);
            if (GetRacialType(oTarget) != RACIAL_TYPE_DROID)
            {
                if (!FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_POISON, OBJECT_SELF))
                {
                    if (!GetIsPoisoned(oTarget)) ApplyEffectToObject(DURATION_TYPE_PERMANENT, EffectPoison(POISON_DAMAGE_NORMAL_DART), oTarget);
                }
                else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
            }
        }
    }
    else if (nSpell == 196) // Kyber Dart
    {
        oTarget = GetSpellTargetObject();
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(1, DAMAGE_TYPE_PIERCING), oTarget);
            if (!GetIsPoisoned(oTarget) && GetRacialType(oTarget) != RACIAL_TYPE_DROID)
            {
                if (!FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_POISON, OBJECT_SELF))
                    ApplyEffectToObject(DURATION_TYPE_PERMANENT, EffectPoison(POISON_DAMAGE_KYBER_DART), oTarget);
                else
                {
                    Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
                    ApplyEffectToObject(DURATION_TYPE_PERMANENT, EffectPoison(POISON_DAMAGE_KYBER_DART_HALF), oTarget);
                }
            }
        }
    }
    else if (nSpell == 197) // Paralysis Dart
    {
        oTarget = GetSpellTargetObject();
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(1, DAMAGE_TYPE_PIERCING), oTarget);
            if (GetRacialType(oTarget) != RACIAL_TYPE_DROID)
            {
                if (!FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_PARALYSIS, OBJECT_SELF))
                {
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, SetEffectIcon(EffectParalyze(), 44), oTarget, 9.0);
                }
                else
                {
                    Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
                    effect eSlow = EffectLinkEffects(EffectMovementSpeedDecrease(50), EffectACDecrease(2));
                    eSlow = EffectLinkEffects(eSlow, EffectAttackDecrease(2));
                    eSlow = EffectLinkEffects(eSlow, EffectSavingThrowDecrease(SAVING_THROW_REFLEX, 2));
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSlow, oTarget, 3.0);
                }
            }
        }
    }
    else if (nSpell == 198) // Tranquilizer Dart
    {
        oTarget = GetSpellTargetObject();
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(1, DAMAGE_TYPE_PIERCING), oTarget);
            if (GetRacialType(oTarget) != RACIAL_TYPE_DROID)
            {
                if (!FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_PARALYSIS, OBJECT_SELF))
                {
                    effect eSt = EffectLinkEffects(SetEffectIcon(EffectStunned(), 41), EffectVisualEffect(VFX_IMP_STUN));
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSt, oTarget, 9.0);
                }
                else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
            }
        }
    }
    else if (nSpell == 199) // Lawn Dart
    {
        oTarget = GetSpellTargetObject();
        if (!GetIsNeutral(oTarget))
        {
            SignalEvent(oTarget, EventSpellCastAt(OBJECT_SELF, nSpell, SWFP_HARMFUL));
            if (!ReflexSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, OBJECT_SELF))
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Ov_GrScaleDmg(50), DAMAGE_TYPE_PIERCING), oTarget);
            else Ov_CheckMatukaiPunish(oTarget, OBJECT_SELF);
        }
    }

    if (nVFX > 0) ApplyEffectAtLocation(DURATION_TYPE_INSTANT, EffectVisualEffect(nVFX), lLoc);

    // Gand III : 50% de chance de ne pas consommer la grenade
    if (Ov_HasGand3(OBJECT_SELF) && d2() == 1)
    {
        string sRefund = Ov_GetGrenadeResRef(nSpell);
        if (sRefund != "")
        {
            CreateItemOnObject(sRefund, OBJECT_SELF, 1);
        }
    }
}
'''
    compile_script("k_sup_grenade", grenade_code)


def build_ov_inc_powers(fids: dict[str, int], sids: dict[str, int]) -> str:
    """Genere ov_inc_powers.nss : refontes mecaniques completes des pouvoirs (Passes 1, 2 & 3)."""
    pen1, pen2, pen3 = fids["MOD_META_PENETRATE_1"], fids["MOD_META_PENETRATE_2"], fids["MOD_META_PENETRATE_3"]
    emp1, emp2, emp3 = fids["MOD_META_EMPOWER_1"], fids["MOD_META_EMPOWER_2"], fids["MOD_META_EMPOWER_3"]
    code = f'''//:: ov_inc_powers - Refontes completes des pouvoirs de la Force (KotOR 2 Overhaul)
#include "ov_inc_core"

int Ov_IsArmorAllowedOffensive(int nSpell)
{{
    if (nSpell == FORCE_POWER_FEAR || nSpell == FORCE_POWER_HORROR || nSpell == FORCE_POWER_INSANITY) return TRUE;
    if (nSpell == 159 || nSpell == 160 || nSpell == 161) return TRUE;
    if (nSpell == FORCE_POWER_SLOW || nSpell == FORCE_POWER_AFFLICTION || nSpell == FORCE_POWER_PLAGUE) return TRUE;
    if (nSpell == FORCE_POWER_FORCE_PUSH || nSpell == FORCE_POWER_FORCE_WHIRLWIND || nSpell == FORCE_POWER_FORCE_WAVE) return TRUE;
    if (nSpell == 153 || nSpell == 154 || nSpell == 155) return TRUE;
    if (nSpell == FORCE_POWER_LIGHT_SABER_THROW || nSpell == FORCE_POWER_LIGHT_SABER_THROW_ADVANCED) return TRUE;
    if (nSpell == 47 || nSpell == 12 || nSpell == 13) return TRUE; // Droid Stun/Disable/Destroy
    if (nSpell == 144 || nSpell == 145 || nSpell == 146) return TRUE;
    if (nSpell == FORCE_POWER_FORCE_CRUSH) return TRUE;
    return FALSE;
}}

int Ov_IsOffensiveDamagePower(int nSpell)
{{
    if (nSpell == FORCE_POWER_SHOCK || nSpell == FORCE_POWER_LIGHTNING || nSpell == FORCE_POWER_FORCE_STORM) return TRUE;
    if (nSpell == FORCE_POWER_FEAR || nSpell == FORCE_POWER_HORROR || nSpell == FORCE_POWER_INSANITY) return TRUE;
    if (nSpell == FORCE_POWER_WOUND || nSpell == FORCE_POWER_CHOKE || nSpell == FORCE_POWER_KILL) return TRUE;
    if (nSpell == FORCE_POWER_DRAIN_LIFE || nSpell == FORCE_POWER_DEATH_FIELD || nSpell == OV_SP_DEATH_FEAST) return TRUE;
    if (nSpell == FORCE_POWER_SLOW || nSpell == FORCE_POWER_AFFLICTION || nSpell == FORCE_POWER_PLAGUE) return TRUE;
    if (nSpell == FORCE_POWER_FORCE_PUSH || nSpell == FORCE_POWER_FORCE_WHIRLWIND || nSpell == FORCE_POWER_FORCE_WAVE) return TRUE;
    if (nSpell == 159 || nSpell == 160 || nSpell == 161) return TRUE;
    if (nSpell == FORCE_POWER_LIGHT_SABER_THROW || nSpell == FORCE_POWER_LIGHT_SABER_THROW_ADVANCED) return TRUE;
    if (nSpell == 47 || nSpell == 12 || nSpell == 13) return TRUE;
    if (nSpell == 153 || nSpell == 154 || nSpell == 155) return TRUE;
    if (nSpell == FORCE_POWER_FORCE_CRUSH) return TRUE;
    return FALSE;
}}

void Ov_ApplyCastFPCostMods(object oCaster, int nSpell)
{{
    // Consulaire Cristal personnel : -10% cout PF (monte dans le sabre)
    if (oCaster == GetFirstPC() && Ov_HasPersonalCrystal(oCaster) && GetLevelByClass(CLASS_TYPE_JEDICONSULAR, oCaster) > 0)
    {{
        int nBaseFP = GetSpellBaseForcePointCost(nSpell);
        int nRefund = (nBaseFP * 10) / 100;
        if (nRefund > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHealForcePoints(nRefund), oCaster);
    }}
    // Pouvoir Amplifie I-III : surcout +2 / +4 / +6 PF sur les pouvoirs offensifs
    if (Ov_IsOffensiveDamagePower(nSpell))
    {{
        int nExtraFP = 0;
        if (GetHasFeat({emp3}, oCaster)) nExtraFP = 6;
        else if (GetHasFeat({emp2}, oCaster)) nExtraFP = 4;
        else if (GetHasFeat({emp1}, oCaster)) nExtraFP = 2;
        if (nExtraFP > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamageForcePoints(nExtraFP), oCaster);
    }}
}}

int Ov_GetSpellDC(object oCaster, int nSpell = 0)
{{
    int nDC = Sp_GetJediDCSave();
    if (GetHasFeat({pen3}, oCaster)) nDC += 6;
    else if (GetHasFeat({pen2}, oCaster)) nDC += 4;
    else if (GetHasFeat({pen1}, oCaster)) nDC += 2;
    if (oCaster == GetFirstPC() && Ov_HasPersonalCrystal(oCaster))
    {{
        if (GetLevelByClass(CLASS_TYPE_JEDIMASTER, oCaster) > 0 || GetLevelByClass(CLASS_TYPE_SITHLORD, oCaster) > 0)
        {{
            nDC += 2;
        }}
    }}
    // Corps de Force I-III : +2/+4/+6 DD des pouvoirs utilisables sous armure
    if (nSpell == 0 || Ov_IsArmorAllowedOffensive(nSpell))
    {{
        if (GetHasSpellEffect(152, oCaster)) nDC += 6;
        else if (GetHasSpellEffect(151, oCaster)) nDC += 4;
        else if (GetHasSpellEffect(150, oCaster)) nDC += 2;
    }}
    return nDC;
}}

void Ov_RemoveTempHP(object oTarget)
{{
    effect e = GetFirstEffect(oTarget);
    while (GetIsEffectValid(e))
    {{
        if (GetEffectType(e) == EFFECT_TYPE_TEMPORARY_HITPOINTS) RemoveEffect(oTarget, e);
        e = GetNextEffect(oTarget);
    }}
}}

void Ov_MirrorBuffViaEcho(object oCaster, effect eBuff, float fDur)
{{
    int nEcho = GetLocalNumber(oCaster, 23);
    if (nEcho <= 0) return;
    if (nEcho == 1)
    {{
        object oBest = OBJECT_INVALID;
        float fMinD = 999.0;
        int i = 0;
        while (i < 3)
        {{
            object oPM = GetPartyMemberByIndex(i);
            if (GetIsObjectValid(oPM) && !GetIsDead(oPM) && oPM != oCaster)
            {{
                float d = GetDistanceBetween(oCaster, oPM);
                if (d < fMinD) {{ fMinD = d; oBest = oPM; }}
            }}
            i += 1;
        }}
        if (GetIsObjectValid(oBest)) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eBuff, oBest, fDur);
    }}
    else
    {{
        int i = 0;
        while (i < 3)
        {{
            object oPM = GetPartyMemberByIndex(i);
            if (GetIsObjectValid(oPM) && !GetIsDead(oPM) && oPM != oCaster)
            {{
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eBuff, oPM, fDur);
            }}
            i += 1;
        }}
    }}
}}

void Ov_ResetEchoLinks(object oCaster)
{{
    if (GetIsObjectValid(oCaster)) SetLocalNumber(oCaster, 23, 0);
}}

void Ov_MentalDotTick(object oTarget, int nDmg, int nTicksLeft)
{{
    if (!GetIsObjectValid(oTarget) || GetIsDead(oTarget) || nTicksLeft <= 0) return;
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_DARK_SIDE), oTarget);
    if (nTicksLeft > 1) DelayCommand(6.0, Ov_MentalDotTick(oTarget, nDmg, nTicksLeft - 1));
}}

void Ov_PlagueTick(object oCaster, object oTarget, int nTier, int nTicksLeft)
{{
    if (!GetIsObjectValid(oTarget) || nTicksLeft <= 0) return;
    if (GetIsDead(oTarget))
    {{
        object oNear = GetFirstObjectInShape(SHAPE_SPHERE, 5.0, GetLocation(oTarget), FALSE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oNear))
        {{
            if (GetIsEnemy(oNear, oCaster) && !GetIsDead(oNear) && GetLocalNumber(oNear, 26) == 0)
            {{
                SetLocalNumber(oNear, 26, 1);
                DelayCommand(0.5, Ov_PlagueTick(oCaster, oNear, nTier, nTicksLeft));
            }}
            oNear = GetNextObjectInShape(SHAPE_SPHERE, 5.0, GetLocation(oTarget), FALSE, OBJECT_TYPE_CREATURE);
        }}
        return;
    }}
    int nLevel = GetHitDice(oCaster);
    int nDC = Ov_GetSpellDC(oCaster, FORCE_POWER_PLAGUE) + ((nTier - 1) * 4);
    if (FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_POISON, oCaster))
    {{
        Ov_CheckMatukaiPunish(oTarget, oCaster);
        SetLocalNumber(oTarget, 26, 0);
        return;
    }}
    int nTickDmg = nLevel / 2;
    if (nTickDmg < 1) nTickDmg = 1;
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nTickDmg, DAMAGE_TYPE_DARK_SIDE), oTarget);
    int nPen = nTier * 3;
    effect eDeb = EffectLinkEffects(EffectAbilityDecrease(ABILITY_STRENGTH, nPen), EffectAbilityDecrease(ABILITY_DEXTERITY, nPen));
    eDeb = EffectLinkEffects(eDeb, EffectAbilityDecrease(ABILITY_CONSTITUTION, nPen));
    eDeb = EffectLinkEffects(eDeb, EffectAbilityDecrease(ABILITY_INTELLIGENCE, nPen));
    eDeb = EffectLinkEffects(eDeb, EffectAbilityDecrease(ABILITY_WISDOM, nPen));
    eDeb = EffectLinkEffects(eDeb, EffectAbilityDecrease(ABILITY_CHARISMA, nPen));
    eDeb = EffectLinkEffects(eDeb, EffectMovementSpeedDecrease(50));
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eDeb, oTarget, 6.0);
    if (nTicksLeft > 1) DelayCommand(6.0, Ov_PlagueTick(oCaster, oTarget, nTier, nTicksLeft - 1));
    else SetLocalNumber(oTarget, 26, 0);
}}

void Ov_WhirlwindTick(object oTarget, int nTickDmg, int nTicksLeft)
{{
    if (!GetIsObjectValid(oTarget) || GetIsDead(oTarget) || nTicksLeft <= 0) return;
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nTickDmg, DAMAGE_TYPE_BLUDGEONING), oTarget);
    if (nTicksLeft > 1) DelayCommand(2.0, Ov_WhirlwindTick(oTarget, nTickDmg, nTicksLeft - 1));
}}

void Ov_StasisCheckNext(object oCaster, object oTarget, int nDC, int nRoundsLeft);

void Ov_StasisTick(object oCaster, object oTarget, int nDC, int nRoundsLeft)
{{
    if (!GetIsObjectValid(oTarget) || GetIsDead(oTarget) || nRoundsLeft <= 0) return;
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectParalyze(), oTarget, 6.0);
    if (nRoundsLeft > 1)
    {{
        int nNextDC = nDC - 3;
        if (nNextDC < 5) nNextDC = 5;
        DelayCommand(6.0, Ov_StasisCheckNext(oCaster, oTarget, nNextDC, nRoundsLeft - 1));
    }}
}}

void Ov_StasisCheckNext(object oCaster, object oTarget, int nDC, int nRoundsLeft)
{{
    if (!GetIsObjectValid(oTarget) || GetIsDead(oTarget) || nRoundsLeft <= 0) return;
    if (FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_PARALYSIS, oCaster))
    {{
        Ov_CheckMatukaiPunish(oTarget, oCaster);
        return; // Echappe a la stase!
    }}
    Ov_StasisTick(oCaster, oTarget, nDC, nRoundsLeft);
}}

void Ov_StigmateTick(object oCaster, int nTicksLeft)
{{
    if (!GetIsObjectValid(oCaster) || GetIsDead(oCaster) || nTicksLeft <= 0) return;
    int nMaxHP = GetMaxHitPoints(oCaster);
    int nCurHP = GetCurrentHitPoints(oCaster);
    if (nCurHP <= (nMaxHP / 4)) return;
    int nDrain = nMaxHP / 20;
    if (nDrain < 1) nDrain = 1;
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDrain, DAMAGE_TYPE_DARK_SIDE), oCaster);
    if (nTicksLeft > 1) DelayCommand(6.0, Ov_StigmateTick(oCaster, nTicksLeft - 1));
}}

void Ov_CicatriceTick(object oCaster, int nPct, int nTicksLeft)
{{
    if (!GetIsObjectValid(oCaster) || GetIsDead(oCaster) || nTicksLeft <= 0) return;
    int nHeal = (GetMaxHitPoints(oCaster) * nPct) / 100;
    if (nHeal < 1) nHeal = 1;
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nHeal), oCaster);
    if (GetLocalNumber(oCaster, 23) >= 3)
    {{
        int i = 0;
        while (i < 3)
        {{
            object oPM = GetPartyMemberByIndex(i);
            if (GetIsObjectValid(oPM) && !GetIsDead(oPM) && oPM != oCaster)
            {{
                int nHPM = (GetMaxHitPoints(oPM) * nPct) / 100;
                if (nHPM < 1) nHPM = 1;
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nHPM), oPM);
            }}
            i += 1;
        }}
    }}
    if (nTicksLeft > 1) DelayCommand(6.0, Ov_CicatriceTick(oCaster, nPct, nTicksLeft - 1));
}}

// Restriction d'armure graduelle (9 lignees) : retrogradation vers le rang max autorise + remboursement PF
int Ov_ResolveArmorPowerFallback(object oCaster, int nSpell)
{{
    int nTier = Ov_GetArmorTier(oCaster); // 0=Bure, 1=Legere, 2=Intermediaire, 3=Lourde
    if (nTier <= 0) return nSpell;
    // 1. Vitesse (L1-L2 Legere, L3 Bure)
    if (nSpell == FORCE_POWER_SPEED_MASTERY && nTier >= 1) return FORCE_POWER_KNIGHT_SPEED;
    // 2. Poussee / Tourbillon / Vague (L1 Lourde, L2-L3 Intermediaire)
    if ((nSpell == FORCE_POWER_FORCE_WHIRLWIND || nSpell == FORCE_POWER_FORCE_WAVE) && nTier >= 3) return FORCE_POWER_FORCE_PUSH;
    // 3. Terreur / Horreur / Insanite (L1 Lourde, L2 Intermediaire, L3 Legere)
    if (nSpell == FORCE_POWER_INSANITY)
    {{
        if (nTier >= 3) return FORCE_POWER_FEAR;
        if (nTier >= 2) return FORCE_POWER_HORROR;
    }}
    if (nSpell == FORCE_POWER_HORROR && nTier >= 3) return FORCE_POWER_FEAR;
    // 4. Blessure / Etouffement / Mise a mort (L1-L2 Lourde, L3 Bure)
    if (nSpell == FORCE_POWER_KILL && nTier >= 1) return FORCE_POWER_CHOKE;
    // 5. Etourdissement / Stase / Champ de stase (L1 Lourde, L2 Intermediaire, L3 Bure)
    if (nSpell == 44) // FORCE_POWER_MASS_STASIS
    {{
        if (nTier >= 3) return 46; // FORCE_POWER_STUN
        if (nTier >= 1) return 29; // FORCE_POWER_STASIS
    }}
    if (nSpell == 29 && nTier >= 3) return 46;
    // 6. Choc / Foudre / Tempete de Force (L1 Intermediaire, L2 Legere, L3 Bure)
    if (nSpell == FORCE_POWER_FORCE_STORM)
    {{
        if (nTier >= 2) return FORCE_POWER_SHOCK;
        if (nTier >= 1) return FORCE_POWER_LIGHTNING;
    }}
    if (nSpell == FORCE_POWER_LIGHTNING && nTier >= 2) return FORCE_POWER_SHOCK;
    // 7. Etourdissement / Desact. / Destr. droide (L1 Lourde, L2-L3 Intermediaire)
    if ((nSpell == 12 || nSpell == 13) && nTier >= 3) return 47;
    // 8. Lenteur / Affliction / Peste (L1 Lourde, L2-L3 Intermediaire)
    if ((nSpell == FORCE_POWER_AFFLICTION || nSpell == FORCE_POWER_PLAGUE) && nTier >= 3) return FORCE_POWER_SLOW;
    // 9. Cri de Force I-III (L1 Intermediaire, L2-L3 Legere)
    if ((nSpell == 160 || nSpell == 161) && nTier >= 2) return 159;
    // 10. Meditation de combat I-III (L1 Lourde, L2 Intermediaire, L3 Legere)
    if (nSpell == 140)
    {{
        if (nTier >= 3) return 138;
        if (nTier >= 2) return 139;
    }}
    if (nSpell == 139 && nTier >= 3) return 138;
    return nSpell;
}}

int Ov_GetBaseSpellFPCost(int nSpell)
{{
    if (nSpell == 47) return 10;
    if (nSpell == FORCE_POWER_SPEED_BURST || nSpell == FORCE_POWER_FORCE_PUSH || nSpell == FORCE_POWER_FEAR
        || nSpell == FORCE_POWER_WOUND || nSpell == 46 || nSpell == FORCE_POWER_SHOCK
        || nSpell == FORCE_POWER_SLOW || nSpell == 159) return 15;
    if (nSpell == 12 || nSpell == 138) return 20;
    if (nSpell == FORCE_POWER_FORCE_WHIRLWIND || nSpell == FORCE_POWER_HORROR
        || nSpell == FORCE_POWER_AFFLICTION || nSpell == 160) return 25;
    if (nSpell == FORCE_POWER_KNIGHT_SPEED || nSpell == FORCE_POWER_CHOKE
        || nSpell == 29 || nSpell == FORCE_POWER_LIGHTNING) return 30;
    if (nSpell == 13 || nSpell == FORCE_POWER_PLAGUE || nSpell == 139) return 35;
    if (nSpell == FORCE_POWER_FORCE_WAVE || nSpell == 161) return 40;
    if (nSpell == FORCE_POWER_SPEED_MASTERY || nSpell == FORCE_POWER_INSANITY
        || nSpell == FORCE_POWER_KILL) return 45;
    if (nSpell == 44 || nSpell == FORCE_POWER_FORCE_STORM || nSpell == 140) return 50;
    return 0;
}}

void Ov_RefundArmorFallbackFP(object oCaster, int nOrigSpell, int nEffSpell)
{{
    if (nEffSpell == nOrigSpell || !GetIsObjectValid(oCaster)) return;
    int nDiff = Ov_GetBaseSpellFPCost(nOrigSpell) - Ov_GetBaseSpellFPCost(nEffSpell);
    if (nDiff <= 0) return;
    int nMiss = GetMaxForcePoints(oCaster) - GetCurrentForcePoints(oCaster);
    if (nDiff > nMiss) nDiff = nMiss;
    if (nDiff > 0)
    {{
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHealForcePoints(nDiff), oCaster);
    }}
}}

int Ov_HandleCustomPower(int nSpell)
{{
    object oCaster = OBJECT_SELF;
    object oTarget = GetSpellTargetObject();
    int nLevel = GetHitDice(oCaster);
    if (nLevel < 1) nLevel = 1;
    int nDC = Ov_GetSpellDC(oCaster, nSpell);

    // 1. CHOC / FOUDRE (cone 16m!) / TEMPETE DE FORCE (sphere 10m) : 1d6/Niv, Reflexes 1/2, Esquive Totale 0/1/2
    if (nSpell == FORCE_POWER_SHOCK || nSpell == FORCE_POWER_LIGHTNING || nSpell == FORCE_POWER_FORCE_STORM)
    {{
        int nShape = (nSpell == FORCE_POWER_LIGHTNING) ? SHAPE_SPELLCONE : SHAPE_SPHERE;
        float fSize = (nSpell == FORCE_POWER_LIGHTNING) ? 16.0 : ((nSpell == FORCE_POWER_FORCE_STORM) ? 10.0 : 0.0);
        location lLoc = GetSpellTargetLocation();

        object oCur = (fSize > 0.0)
            ? GetFirstObjectInShape(nShape, fSize, lLoc, FALSE, OBJECT_TYPE_CREATURE)
            : oTarget;
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur))
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                if (ResistForce(oCaster, oCur))
                {{
                    // Retour vanilla de resistance a la Force pour cette cible.
                    DisplayFeedBackText(oCur, 0);
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectForceResisted(oCaster), oCur);
                }}
                else
                {{
                    int nDmg = Sp_CalcDamage(oCur, nLevel, 6);
                    int bEvasion = GetHasFeat(FEAT_EVASION, oCur);
                    int bSaved = ReflexSave(oCur, nDC, SAVING_THROW_TYPE_ELECTRICAL, oCaster);
                    if (bSaved)
                    {{
                        Ov_CheckMatukaiPunish(oCur, oCaster);
                        if (bEvasion) nDmg = 0;
                        else nDmg = nDmg / 2;
                    }}
                    else if (bEvasion && fSize > 0.0)
                    {{
                        nDmg = nDmg / 2;
                    }}
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectBeam(VFX_BEAM_LIGHTNING_DARK_L, oCaster, BODY_NODE_HAND), oCur, 1.0);
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_PRO_LIGHTNING_L), oCur);
                    if (nDmg > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_ELECTRICAL), oCur);
                }}
            }}
            if (fSize <= 0.0) break;
            oCur = GetNextObjectInShape(nShape, fSize, lLoc, FALSE, OBJECT_TYPE_CREATURE);
        }}
        return TRUE;
    }}

    // 2. TERREUR / HORREUR / INSANITE (DoT mental Niv/rd + -4/-6/-8 Atq, sans stun)
    if (nSpell == FORCE_POWER_FEAR || nSpell == FORCE_POWER_HORROR || nSpell == FORCE_POWER_INSANITY)
    {{
        int nPen = 4;
        float fRad = 0.0;
        if (nSpell == FORCE_POWER_HORROR) {{ nPen = 6; fRad = 5.0; }}
        else if (nSpell == FORCE_POWER_INSANITY) {{ nPen = 8; fRad = 10.0; }}

        object oCur = (fRad > 0.0)
            ? GetFirstObjectInShape(SHAPE_SPHERE, fRad, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE)
            : oTarget;
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur))
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                int bSaved = WillSave(oCur, nDC, SAVING_THROW_TYPE_MIND_AFFECTING, oCaster);
                if (bSaved) Ov_CheckMatukaiPunish(oCur, oCaster);
                int nTicks = bSaved ? 1 : 4;
                float fDur = Sp_CalcDuration(IntToFloat(nTicks * 6));
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectAttackDecrease(nPen), oCur, fDur);
                Ov_MentalDotTick(oCur, Sp_CalcDamage(oCur, 0, 0, nLevel), nTicks);
            }}
            if (fRad <= 0.0) break;
            oCur = GetNextObjectInShape(SHAPE_SPHERE, fRad, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE);
        }}
        return TRUE;
    }}

    // 3. BLESSURE / ETOUFFEMENT / MISE A MORT (1d4 / 1d6+stun / 1d8+stun, Vig 1/2 & annule stun)
    if (nSpell == FORCE_POWER_WOUND || nSpell == FORCE_POWER_CHOKE || nSpell == FORCE_POWER_KILL)
    {{
        if (GetIsObjectValid(oTarget) && !GetIsDead(oTarget))
        {{
            SignalEvent(oTarget, EventSpellCastAt(oCaster, nSpell, TRUE));
            int nDie = (nSpell == FORCE_POWER_WOUND) ? 4 : ((nSpell == FORCE_POWER_CHOKE) ? 6 : 8);
            int nDmg = Sp_CalcDamage(oTarget, nLevel, nDie);
            int bSaved = FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, oCaster);
            if (bSaved)
            {{
                Ov_CheckMatukaiPunish(oTarget, oCaster);
                nDmg = nDmg / 2;
            }}
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_CHOKE), oTarget);
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_DARK_SIDE), oTarget);
            if (!bSaved && (nSpell == FORCE_POWER_CHOKE || nSpell == FORCE_POWER_KILL))
            {{
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectStunned(), oTarget, 6.0);
            }}
        }}
        return TRUE;
    }}

    // 4. ABSORPTION DE VIE / CHAMP DE MORT / FESTIN DE MORT (L3 dedie!)
    if (nSpell == FORCE_POWER_DRAIN_LIFE || nSpell == FORCE_POWER_DEATH_FIELD || nSpell == OV_SP_DEATH_FEAST)
    {{
        float fRad = (nSpell == FORCE_POWER_DRAIN_LIFE) ? 0.0 : 10.0;
        int nTotalHeal = 0;
        object oCur = (fRad > 0.0)
            ? GetFirstObjectInShape(SHAPE_SPHERE, fRad, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE)
            : oTarget;
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur) && GetRacialType(oCur) != RACIAL_TYPE_DROID)
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                int nDmg = Sp_CalcDamage(oCur, nLevel, 3);
                if (FortitudeSave(oCur, nDC, SAVING_THROW_TYPE_NONE, oCaster))
                {{
                    Ov_CheckMatukaiPunish(oCur, oCaster);
                    nDmg = nDmg / 2;
                }}
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_DARK_SIDE), oCur);
                nTotalHeal += nDmg;
            }}
            if (fRad <= 0.0) break;
            oCur = GetNextObjectInShape(SHAPE_SPHERE, fRad, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE);
        }}
        if (nTotalHeal > 0)
        {{
            int nMissing = GetMaxHitPoints(oCaster) - GetCurrentHitPoints(oCaster);
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nTotalHeal), oCaster);
            if (nSpell == OV_SP_DEATH_FEAST && nTotalHeal > nMissing)
            {{
                int nOver = nTotalHeal - nMissing;
                Ov_RemoveTempHP(oCaster);
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectTemporaryHitpoints(nOver), oCaster, Sp_CalcDuration(24.0));
            }}
        }}
        return TRUE;
    }}

    // 5. LENTEUR / AFFLICTION / PESTE (Maladie contagieuse 42s, tick 6s, -3/-6/-9 caracs, propagation 5m)
    if (nSpell == FORCE_POWER_SLOW || nSpell == FORCE_POWER_AFFLICTION || nSpell == FORCE_POWER_PLAGUE)
    {{
        int nTier = (nSpell == FORCE_POWER_SLOW) ? 1 : ((nSpell == FORCE_POWER_AFFLICTION) ? 2 : 3);
        if (GetIsObjectValid(oTarget) && !GetIsDead(oTarget))
        {{
            SignalEvent(oTarget, EventSpellCastAt(oCaster, nSpell, TRUE));
            SetLocalNumber(oTarget, 26, 1);
            Ov_PlagueTick(oCaster, oTarget, nTier, 7);
        }}
        return TRUE;
    }}

    // 6. TOURBILLON L2 & VAGUE DE FORCE L3 (6 ticks de 1/3 Niv / 2s sur 12s = 2xNiv ; Reflexes reussie = 1xNiv immediat!)
    if (nSpell == FORCE_POWER_FORCE_WHIRLWIND || nSpell == FORCE_POWER_FORCE_WAVE)
    {{
        int bAoE = (nSpell == FORCE_POWER_FORCE_WAVE);
        object oCur = bAoE
            ? GetFirstObjectInShape(SHAPE_SPHERE, 6.0, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE)
            : oTarget;
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur))
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                int nHalfDmg = Sp_CalcDamage(oCur, 0, 0, nLevel);
                int nTickDmg = Sp_CalcDamage(oCur, 0, 0, nLevel) / 3;
                if (nTickDmg < 1) nTickDmg = 1;
                int bEvasion = GetHasFeat(FEAT_EVASION, oCur);
                if (ReflexSave(oCur, nDC, SAVING_THROW_TYPE_NONE, oCaster))
                {{
                    Ov_CheckMatukaiPunish(oCur, oCaster);
                    if (!(bAoE && bEvasion))
                    {{
                        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nHalfDmg, DAMAGE_TYPE_BLUDGEONING), oCur);
                    }}
                }}
                else
                {{
                    if (bAoE && bEvasion) nTickDmg = (nTickDmg + 1) / 2;
                    float fDur = Sp_CalcDuration(12.0);
                    int nTicks = FloatToInt(fDur / 2.0);
                    if (nTicks < 1) nTicks = 6;
                    effect eWhirl = EffectLinkEffects(EffectWhirlWind(), EffectVisualEffect(VFX_IMP_FORCE_WHIRLWIND));
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eWhirl, oCur, fDur);
                    Ov_WhirlwindTick(oCur, nTickDmg, nTicks);
                }}
            }}
            if (!bAoE) break;
            oCur = GetNextObjectInShape(SHAPE_SPHERE, 6.0, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE);
        }}
        return TRUE;
    }}

    // 7. BARRIERE DE FORCE & RESISTANCE A L'ENERGIE (Variante C3 : L1 RD 2, L2 RD 4, L3 RD 6 + icone portrait & VFX 3s vanilla)
    if (nSpell == FORCE_POWER_FORCE_BARRIER || nSpell == FORCE_POWER_IMPROVED_FORCE_BARRIER || nSpell == FORCE_POWER_MASTER_FORCE_BARRIER)
    {{
        int nRD = (nSpell == FORCE_POWER_FORCE_BARRIER) ? 2 : ((nSpell == FORCE_POWER_IMPROVED_FORCE_BARRIER) ? 4 : 6);
        int nBIc = (nSpell == FORCE_POWER_FORCE_BARRIER) ? 64 : ((nSpell == FORCE_POWER_IMPROVED_FORCE_BARRIER) ? 65 : 66);
        effect eB = EffectLinkEffects(EffectDamageResistance(DAMAGE_TYPE_BLUDGEONING, nRD), EffectDamageResistance(DAMAGE_TYPE_PIERCING, nRD));
        eB = EffectLinkEffects(eB, EffectDamageResistance(DAMAGE_TYPE_SLASHING, nRD));
        eB = SetEffectIcon(eB, nBIc);
        effect eBV = EffectLinkEffects(EffectVisualEffect(VFX_PRO_FORCE_ARMOR), EffectVisualEffect(VFX_PRO_FORCE_SHIELD));
        float fDur = Sp_CalcDuration(60.0);
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eB, oCaster, fDur);
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eBV, oCaster, 3.0);
        Ov_MirrorBuffViaEcho(oCaster, eB, fDur);
        return TRUE;
    }}
    if (nSpell == FORCE_POWER_RESIST_POISON_DISEASE_SONIC || nSpell == FORCE_POWER_RESIST_COLD_HEAT_ENERGY || nSpell == FORCE_POWER_MASTER_ENERGY_RESISTANCE)
    {{
        // nwscript.nss : 42 (RESIST_POISON_DISEASE_SONIC) = RESIST_ENERGY_1 (L1) ; 40 (RESIST_COLD_HEAT_ENERGY) = RESIST_ENERGY_2 (L2)
        int nRD = (nSpell == FORCE_POWER_RESIST_POISON_DISEASE_SONIC) ? 2 : ((nSpell == FORCE_POWER_RESIST_COLD_HEAT_ENERGY) ? 4 : 6);
        int nEIc = (nSpell == FORCE_POWER_RESIST_POISON_DISEASE_SONIC) ? 26 : ((nSpell == FORCE_POWER_RESIST_COLD_HEAT_ENERGY) ? 24 : 104);
        effect eE = EffectLinkEffects(EffectDamageResistance(DAMAGE_TYPE_BLASTER, nRD), EffectDamageResistance(DAMAGE_TYPE_FIRE, nRD));
        eE = EffectLinkEffects(eE, EffectDamageResistance(DAMAGE_TYPE_COLD, nRD));
        eE = EffectLinkEffects(eE, EffectDamageResistance(DAMAGE_TYPE_ELECTRICAL, nRD));
        eE = EffectLinkEffects(eE, EffectDamageResistance(DAMAGE_TYPE_SONIC, nRD));
        eE = SetEffectIcon(eE, nEIc);
        float fDur = Sp_CalcDuration(60.0);
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eE, oCaster, fDur);
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectVisualEffect(VFX_PRO_RESIST_ELEMENTS), oCaster, 3.0);
        Ov_MirrorBuffViaEcho(oCaster, eE, fDur);
        return TRUE;
    }}

    // 8. TALENT DE FORCE (+2/+3/+4 aux 6 caracs groupe + immunite Poison L2/L3 + icone portrait & VFX vanilla)
    if (nSpell == FORCE_POWER_FORCE_MIND || nSpell == FORCE_POWER_KNIGHT_MIND || nSpell == FORCE_POWER_MIND_MASTERY)
    {{
        int nBon = (nSpell == FORCE_POWER_FORCE_MIND) ? 2 : ((nSpell == FORCE_POWER_KNIGHT_MIND) ? 3 : 4);
        int nVIc = (nSpell == FORCE_POWER_FORCE_MIND) ? 10 : ((nSpell == FORCE_POWER_KNIGHT_MIND) ? 19 : 21);
        int nVVfx = (nSpell == FORCE_POWER_FORCE_MIND) ? VFX_IMP_MIND_FORCE : ((nSpell == FORCE_POWER_KNIGHT_MIND) ? 1033 : VFX_IMP_MIND_MASTERY);
        effect eV = EffectLinkEffects(EffectAbilityIncrease(ABILITY_STRENGTH, nBon), EffectAbilityIncrease(ABILITY_DEXTERITY, nBon));
        eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_CONSTITUTION, nBon));
        eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_INTELLIGENCE, nBon));
        eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_WISDOM, nBon));
        eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_CHARISMA, nBon));
        if (nBon >= 3) eV = EffectLinkEffects(eV, EffectImmunity(IMMUNITY_TYPE_POISON));
        eV = SetEffectIcon(eV, nVIc);
        float fDur = Sp_CalcDuration(20.0);
        int i = 0;
        while (i < 3)
        {{
            object oPM = GetPartyMemberByIndex(i);
            if (GetIsObjectValid(oPM) && !GetIsDead(oPM))
            {{
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(nVVfx), oPM);
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eV, oPM, fDur);
            }}
            i += 1;
        }}
        return TRUE;
    }}

    // 9. REVITALISATION I-III (10% 1 allie / 20% 2 allies / 30% tout le groupe)
    if (nSpell == 173 || nSpell == 174 || nSpell == 175)
    {{
        int nPct = (nSpell == 173) ? 10 : ((nSpell == 174) ? 20 : 30);
        int nMaxRev = (nSpell == 173) ? 1 : ((nSpell == 174) ? 2 : 3);
        int nRevived = 0;
        int i = 0;
        while (i < 3 && nRevived < nMaxRev)
        {{
            object oPM = GetPartyMemberByIndex(i);
            if (GetIsObjectValid(oPM) && GetIsDead(oPM))
            {{
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectResurrection(), oPM);
                int nH = (GetMaxHitPoints(oPM) * nPct) / 100;
                if (nH < 1) nH = 1;
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nH), oPM);
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_CURE), oPM);
                nRevived += 1;
            }}
            i += 1;
        }}
        if (nSpell == 175)
        {{
            i = 0;
            while (i < 3)
            {{
                object oPM = GetPartyMemberByIndex(i);
                if (GetIsObjectValid(oPM) && !GetIsDead(oPM))
                {{
                    int nH = (GetMaxHitPoints(oPM) * 30) / 100;
                    if (nH > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(nH), oPM);
                }}
                i += 1;
            }}
        }}
        return TRUE;
    }}

    // 10. CHAMP DE STASE L3 (zone 10m, max 36s / 6 rounds avec jet de Vigueur chaque round a DD -3/rd)
    if (nSpell == FORCE_POWER_SLEEP)
    {{
        object oCur = GetFirstObjectInShape(SHAPE_SPHERE, 10.0, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur) && GetRacialType(oCur) != RACIAL_TYPE_DROID)
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                if (FortitudeSave(oCur, nDC, SAVING_THROW_TYPE_PARALYSIS, oCaster))
                {{
                    Ov_CheckMatukaiPunish(oCur, oCaster);
                    effect eSl = EffectLinkEffects(EffectMovementSpeedDecrease(50), EffectACDecrease(2));
                    eSl = EffectLinkEffects(eSl, EffectAttackDecrease(2));
                    eSl = EffectLinkEffects(eSl, EffectSavingThrowDecrease(SAVING_THROW_REFLEX, 2));
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSl, oCur, Sp_CalcDuration(12.0));
                }}
                else
                {{
                    Ov_StasisTick(oCaster, oCur, nDC, 6);
                }}
            }}
            oCur = GetNextObjectInShape(SHAPE_SPHERE, 10.0, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE);
        }}
        return TRUE;
    }}

    // 11. MEDITATION DE COMBAT I-III (R1: +1/2 CHA 3 saves + regen, -1/2 CHA 3 saves ennemis 10m Vol; R2: +CHA Atq, 15m; R3: +1/2 CHA Degats <=5, 30s)
    if (nSpell == 138 || nSpell == 139 || nSpell == 140)
    {{
        int nCha = GetAbilityModifier(ABILITY_CHARISMA, oCaster);
        int nHalfCha = nCha / 2;
        if (nHalfCha < 2) nHalfCha = 2;
        int nFullCha = nCha;
        if (nFullCha < 2) nFullCha = 2;
        int nBMIc = (nSpell == 138) ? 67 : ((nSpell == 139) ? 68 : 69);
        int nBMVfx = (nSpell == 138) ? 9000 : ((nSpell == 139) ? 9001 : 9002);
        float fDur = Sp_CalcDuration((nSpell == 140) ? 30.0 : 20.0);
        // Allies (groupe) : R1 = +1/2 CHA (min +2) 3 sauvegardes + regen PV
        effect eB = EffectLinkEffects(EffectSavingThrowIncrease(SAVING_THROW_ALL, nHalfCha), EffectRegenerate(2, 6.0));
        // R2+ : +mod. CHA (min +2) Attaque
        if (nSpell == 139 || nSpell == 140)
        {{
            eB = EffectLinkEffects(eB, EffectAttackIncrease(nFullCha));
        }}
        // R3 : +1/2 CHA (min +2) Degats (tranches <= 5 anti-BUG-002)
        if (nSpell == 140)
        {{
            int nRemBM = nHalfCha;
            while (nRemBM > 0)
            {{
                int nChBM = (nRemBM > 5) ? 5 : nRemBM;
                eB = EffectLinkEffects(eB, EffectDamageIncrease(nChBM, DAMAGE_TYPE_UNIVERSAL));
                nRemBM -= nChBM;
            }}
        }}
        eB = SetEffectIcon(eB, nBMIc);
        int i = 0;
        while (i < 3)
        {{
            object oPM = GetPartyMemberByIndex(i);
            if (GetIsObjectValid(oPM) && !GetIsDead(oPM))
            {{
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(nBMVfx), oPM);
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eB, oPM, fDur);
            }}
            i += 1;
        }}
        // Ennemis (R1: 10m, R2/R3: 15m, Volonte annule) : uniquement -1/2 CHA (min -2) aux 3 sauvegardes
        float fRad = (nSpell == 138) ? 10.0 : 15.0;
        int nBMHostVfx = (nSpell == 140) ? 9004 : 9003;
        effect eD = SetEffectIcon(EffectSavingThrowDecrease(SAVING_THROW_ALL, nHalfCha), nBMIc);
        object oCur = GetFirstObjectInShape(SHAPE_SPHERE, fRad, GetLocation(oCaster), FALSE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur))
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                if (!WillSave(oCur, nDC, SAVING_THROW_TYPE_MIND_AFFECTING, oCaster))
                {{
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(nBMHostVfx), oCur);
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eD, oCur, fDur);
                }}
                else Ov_CheckMatukaiPunish(oCur, oCaster);
            }}
            oCur = GetNextObjectInShape(SHAPE_SPHERE, fRad, GetLocation(oCaster), FALSE, OBJECT_TYPE_CREATURE);
        }}
        return TRUE;
    }}

    // 12. LANCER DE SABRE LASER L1/L2 (1d4/Niv ; L1 Renversement Vig ; L2 3 cibles + ignore RD via ACID/Unstoppable)
    if (nSpell == FORCE_POWER_LIGHT_SABER_THROW || nSpell == FORCE_POWER_LIGHT_SABER_THROW_ADVANCED)
    {{
        if (GetIsObjectValid(oTarget) && !GetIsDead(oTarget))
        {{
            int bAdv = (nSpell == FORCE_POWER_LIGHT_SABER_THROW_ADVANCED);
            int nDmgType = bAdv ? DAMAGE_TYPE_ACID : DAMAGE_TYPE_BLASTER;
            object oT2 = OBJECT_INVALID;
            object oT3 = OBJECT_INVALID;
            if (bAdv)
            {{
                object oN = GetFirstObjectInShape(SHAPE_SPHERE, 5.0, GetLocation(oTarget), FALSE, OBJECT_TYPE_CREATURE);
                while (GetIsObjectValid(oN))
                {{
                    if (oN != oTarget && GetIsEnemy(oN, oCaster) && !GetIsDead(oN))
                    {{
                        if (!GetIsObjectValid(oT2)) oT2 = oN;
                        else if (!GetIsObjectValid(oT3)) {{ oT3 = oN; break; }}
                    }}
                    oN = GetNextObjectInShape(SHAPE_SPHERE, 5.0, GetLocation(oTarget), FALSE, OBJECT_TYPE_CREATURE);
                }}
            }}
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectLightsaberThrow(oTarget, oT2, oT3, 0), oCaster, 1.5);

            SignalEvent(oTarget, EventSpellCastAt(oCaster, nSpell, TRUE));
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Sp_CalcDamage(oTarget, nLevel, 4), nDmgType), oTarget);
            if (!bAdv)
            {{
                if (!FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, oCaster))
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectKnockdown(), oTarget, 6.0);
                else Ov_CheckMatukaiPunish(oTarget, oCaster);
            }}
            if (GetIsObjectValid(oT2))
            {{
                SignalEvent(oT2, EventSpellCastAt(oCaster, nSpell, TRUE));
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Sp_CalcDamage(oT2, nLevel, 4), nDmgType), oT2);
            }}
            if (GetIsObjectValid(oT3))
            {{
                SignalEvent(oT3, EventSpellCastAt(oCaster, nSpell, TRUE));
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(Sp_CalcDamage(oT3, nLevel, 4), nDmgType), oT3);
            }}
        }}
        return TRUE;
    }}

    // 13. ABSORPTION DE FORCE I-III (15/30/45 + Niv PF + moitie en degats directs aux utilisateurs de Force)
    if (nSpell == 153 || nSpell == 154 || nSpell == 155)
    {{
        int nBaseDrain = (nSpell == 153) ? 15 : ((nSpell == 154) ? 30 : 45);
        float fRad = (nSpell == 155) ? 10.0 : 0.0;
        int nTotalGain = 0;
        object oCur = (fRad > 0.0)
            ? GetFirstObjectInShape(SHAPE_SPHERE, fRad, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE)
            : oTarget;
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur))
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                int nDr = nBaseDrain + nLevel;
                if (WillSave(oCur, nDC, SAVING_THROW_TYPE_MIND_AFFECTING, oCaster))
                {{
                    Ov_CheckMatukaiPunish(oCur, oCaster);
                    nDr = nDr / 2;
                }}
                if (nDr > 0)
                {{
                    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamageForcePoints(nDr), oCur);
                    nTotalGain += nDr;
                    if (GetMaxForcePoints(oCur) > 0)
                    {{
                        int nHPDirect = Sp_CalcDamage(oCur, 0, 0, nDr / 2);
                        if (nHPDirect > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nHPDirect, DAMAGE_TYPE_DARK_SIDE), oCur);
                    }}
                }}
            }}
            if (fRad <= 0.0) break;
            oCur = GetNextObjectInShape(SHAPE_SPHERE, fRad, GetSpellTargetLocation(), FALSE, OBJECT_TYPE_CREATURE);
        }}
        if (nTotalGain > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHealForcePoints(nTotalGain), oCaster);
        return TRUE;
    }}

    // 14. CRI DE FORCE I-III (1d3/Niv -2 ; 1d4/Niv -4 ; 1d4/Niv sans cap -6 ; Volonte 1/2 & annule malus)
    if (nSpell == 159 || nSpell == 160 || nSpell == 161)
    {{
        int nDie = (nSpell == 159) ? 3 : 4;
        int nPen = (nSpell == 159) ? 2 : ((nSpell == 160) ? 4 : 6);
        int nShape = (nSpell == 161) ? SHAPE_SPHERE : SHAPE_SPELLCONE;
        float fSize = (nSpell == 161) ? 12.0 : 10.0;
        location lLoc = GetSpellTargetLocation();
        float fDur = Sp_CalcDuration(30.0);
        effect ePen = EffectLinkEffects(EffectAbilityDecrease(ABILITY_STRENGTH, nPen), EffectAbilityDecrease(ABILITY_DEXTERITY, nPen));
        ePen = EffectLinkEffects(ePen, EffectAbilityDecrease(ABILITY_CONSTITUTION, nPen));
        ePen = EffectLinkEffects(ePen, EffectAbilityDecrease(ABILITY_INTELLIGENCE, nPen));
        ePen = EffectLinkEffects(ePen, EffectAbilityDecrease(ABILITY_WISDOM, nPen));
        ePen = EffectLinkEffects(ePen, EffectAbilityDecrease(ABILITY_CHARISMA, nPen));

        object oCur = GetFirstObjectInShape(nShape, fSize, lLoc, FALSE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur))
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                int nDmg = Sp_CalcDamage(oCur, nLevel, nDie);
                int bEvasion = GetHasFeat(FEAT_EVASION, oCur);
                if (WillSave(oCur, nDC, SAVING_THROW_TYPE_SONIC, oCaster))
                {{
                    Ov_CheckMatukaiPunish(oCur, oCaster);
                    nDmg = bEvasion ? 0 : (nDmg / 2);
                }}
                else
                {{
                    if (bEvasion) nDmg = nDmg / 2;
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, ePen, oCur, fDur);
                }}
                if (nDmg > 0) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_SONIC), oCur);
            }}
            oCur = GetNextObjectInShape(nShape, fSize, lLoc, FALSE, OBJECT_TYPE_CREATURE);
        }}
        return TRUE;
    }}

    // 15. GRACE DU COTE LUMINEUX (lancer instantane + Vitesse plafonnee +1 atq/rd sous armure)
    if (nSpell == FORCE_POWER_FORCE_ENLIGHTENMENT)
    {{
        int nArmTier = Ov_GetArmorTier(oCaster);
        // Vitesse (plafonnee a +1 atq/rd si une armure est portee ; +2 uniquement en Robe)
        if (GetHasSpell(FORCE_POWER_SPEED_MASTERY, oCaster) || GetHasSpell(FORCE_POWER_KNIGHT_SPEED, oCaster) || GetHasSpell(FORCE_POWER_SPEED_BURST, oCaster))
        {{
            int nSpAC = GetHasSpell(FORCE_POWER_KNIGHT_SPEED, oCaster) ? 4 : 2;
            int nSpAtq = 0;
            int nSpIc = 2;
            if (GetHasSpell(FORCE_POWER_SPEED_MASTERY, oCaster)) {{ nSpAtq = (nArmTier == 0) ? 2 : 1; nSpIc = 22; }}
            else if (GetHasSpell(FORCE_POWER_KNIGHT_SPEED, oCaster)) {{ nSpAtq = 1; nSpIc = 20; }}
            effect eSp = EffectLinkEffects(EffectMovementSpeedIncrease(99), EffectACIncrease(nSpAC, AC_DODGE_BONUS));
            if (nSpAtq > 0) eSp = EffectLinkEffects(eSp, EffectModifyAttacks(nSpAtq));
            eSp = EffectLinkEffects(eSp, EffectVisualEffect(VFX_DUR_SPEED));
            eSp = SetEffectIcon(eSp, nSpIc);
            float fSpDur = Sp_CalcDuration(36.0);
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSp, oCaster, fSpDur);
            Ov_MirrorBuffViaEcho(oCaster, eSp, fSpDur);
        }}
        // Armure de Force
        if (GetHasSpell(FORCE_POWER_FORCE_ARMOR, oCaster) || GetHasSpell(FORCE_POWER_FORCE_SHIELD, oCaster) || GetHasSpell(FORCE_POWER_FORCE_AURA, oCaster))
        {{
            int nAr = GetHasSpell(FORCE_POWER_FORCE_ARMOR, oCaster) ? 6 : (GetHasSpell(FORCE_POWER_FORCE_SHIELD, oCaster) ? 4 : 2);
            int nArIc = GetHasSpell(FORCE_POWER_FORCE_ARMOR, oCaster) ? 7 : (GetHasSpell(FORCE_POWER_FORCE_SHIELD, oCaster) ? 12 : 8);
            int nArVfx = GetHasSpell(FORCE_POWER_FORCE_ARMOR, oCaster) ? VFX_PRO_FORCE_ARMOR : (GetHasSpell(FORCE_POWER_FORCE_SHIELD, oCaster) ? VFX_PRO_FORCE_SHIELD : VFX_PRO_FORCE_AURA);
            effect eAr = EffectLinkEffects(EffectACIncrease(nAr, AC_DODGE_BONUS), EffectSavingThrowIncrease(SAVING_THROW_ALL, nAr));
            eAr = SetEffectIcon(eAr, nArIc);
            float fArDur = Sp_CalcDuration(20.0);
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eAr, oCaster, fArDur);
            ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectVisualEffect(nArVfx), oCaster, 3.0);
            Ov_MirrorBuffViaEcho(oCaster, eAr, fArDur);
        }}
        // Talent de Force (+2/+3/+4)
        if (GetHasSpell(FORCE_POWER_MIND_MASTERY, oCaster) || GetHasSpell(FORCE_POWER_KNIGHT_MIND, oCaster) || GetHasSpell(FORCE_POWER_FORCE_MIND, oCaster))
        {{
            int nVal = GetHasSpell(FORCE_POWER_MIND_MASTERY, oCaster) ? 4 : (GetHasSpell(FORCE_POWER_KNIGHT_MIND, oCaster) ? 3 : 2);
            int nEnVIc = GetHasSpell(FORCE_POWER_MIND_MASTERY, oCaster) ? 21 : (GetHasSpell(FORCE_POWER_KNIGHT_MIND, oCaster) ? 19 : 10);
            effect eV = EffectLinkEffects(EffectAbilityIncrease(ABILITY_STRENGTH, nVal), EffectAbilityIncrease(ABILITY_DEXTERITY, nVal));
            eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_CONSTITUTION, nVal));
            eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_INTELLIGENCE, nVal));
            eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_WISDOM, nVal));
            eV = EffectLinkEffects(eV, EffectAbilityIncrease(ABILITY_CHARISMA, nVal));
            if (nVal >= 3) eV = EffectLinkEffects(eV, EffectImmunity(IMMUNITY_TYPE_POISON));
            eV = SetEffectIcon(eV, nEnVIc);
            float fValDur = Sp_CalcDuration(20.0);
            int i = 0;
            while (i < 3)
            {{
                object oPM = GetPartyMemberByIndex(i);
                if (GetIsObjectValid(oPM) && !GetIsDead(oPM)) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eV, oPM, fValDur);
                i += 1;
            }}
        }}
        return TRUE;
    }}

    // 16. ECHO DES LIENS I-III (partage buffs personnels + soins L3, sans restriction d'armure sur allies)
    if (nSpell == FORCE_POWER_INSPIRE_FOLLOWERS_I || nSpell == FORCE_POWER_INSPIRE_FOLLOWERS_II || nSpell == FORCE_POWER_INSPIRE_FOLLOWERS_III)
    {{
        int nTier = (nSpell == FORCE_POWER_INSPIRE_FOLLOWERS_I) ? 1 : ((nSpell == FORCE_POWER_INSPIRE_FOLLOWERS_II) ? 2 : 3);
        float fBase = (nTier == 1) ? 30.0 : ((nTier == 2) ? 45.0 : 60.0);
        float fDur = Sp_CalcDuration(fBase);
        SetLocalNumber(oCaster, 23, nTier);
        DelayCommand(fDur, Ov_ResetEchoLinks(oCaster));

        // Recopier immediatement les buffs personnels deja actifs sur le lanceur vers l'allie/le groupe
        if (GetHasSpellEffect(FORCE_POWER_SPEED_MASTERY, oCaster))
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectMovementSpeedIncrease(99), EffectModifyAttacks(2)), fDur);
        else if (GetHasSpellEffect(FORCE_POWER_KNIGHT_SPEED, oCaster))
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectMovementSpeedIncrease(99), EffectModifyAttacks(1)), fDur);
        else if (GetHasSpellEffect(FORCE_POWER_SPEED_BURST, oCaster))
            Ov_MirrorBuffViaEcho(oCaster, EffectMovementSpeedIncrease(99), fDur);

        if (GetHasSpellEffect(FORCE_POWER_FORCE_ARMOR, oCaster))
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectACIncrease(6, AC_DODGE_BONUS), EffectSavingThrowIncrease(SAVING_THROW_ALL, 6)), fDur);
        else if (GetHasSpellEffect(FORCE_POWER_FORCE_SHIELD, oCaster))
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectACIncrease(4, AC_DODGE_BONUS), EffectSavingThrowIncrease(SAVING_THROW_ALL, 4)), fDur);
        else if (GetHasSpellEffect(FORCE_POWER_FORCE_AURA, oCaster))
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectACIncrease(2, AC_DODGE_BONUS), EffectSavingThrowIncrease(SAVING_THROW_ALL, 2)), fDur);

        if (GetHasSpellEffect(FORCE_POWER_MASTER_FORCE_BARRIER, oCaster) || GetHasSpellEffect(FORCE_POWER_IMPROVED_FORCE_BARRIER, oCaster) || GetHasSpellEffect(FORCE_POWER_FORCE_BARRIER, oCaster))
        {{
            int nRD = GetHasSpellEffect(FORCE_POWER_MASTER_FORCE_BARRIER, oCaster) ? 6 : (GetHasSpellEffect(FORCE_POWER_IMPROVED_FORCE_BARRIER, oCaster) ? 4 : 2);
            int nBIc = GetHasSpellEffect(FORCE_POWER_MASTER_FORCE_BARRIER, oCaster) ? 66 : (GetHasSpellEffect(FORCE_POWER_IMPROVED_FORCE_BARRIER, oCaster) ? 65 : 64);
            effect eB = EffectLinkEffects(EffectDamageResistance(DAMAGE_TYPE_BLUDGEONING, nRD), EffectDamageResistance(DAMAGE_TYPE_PIERCING, nRD));
            eB = EffectLinkEffects(eB, EffectDamageResistance(DAMAGE_TYPE_SLASHING, nRD));
            eB = SetEffectIcon(eB, nBIc);
            Ov_MirrorBuffViaEcho(oCaster, eB, fDur);
        }}
        if (GetHasSpellEffect(FORCE_POWER_MASTER_ENERGY_RESISTANCE, oCaster) || GetHasSpellEffect(FORCE_POWER_RESIST_COLD_HEAT_ENERGY, oCaster) || GetHasSpellEffect(FORCE_POWER_RESIST_POISON_DISEASE_SONIC, oCaster))
        {{
            int nRD = GetHasSpellEffect(FORCE_POWER_MASTER_ENERGY_RESISTANCE, oCaster) ? 6 : (GetHasSpellEffect(FORCE_POWER_RESIST_COLD_HEAT_ENERGY, oCaster) ? 4 : 2);
            int nEIc = GetHasSpellEffect(FORCE_POWER_MASTER_ENERGY_RESISTANCE, oCaster) ? 104 : (GetHasSpellEffect(FORCE_POWER_RESIST_COLD_HEAT_ENERGY, oCaster) ? 24 : 26);
            effect eE = EffectLinkEffects(EffectDamageResistance(DAMAGE_TYPE_BLASTER, nRD), EffectDamageResistance(DAMAGE_TYPE_FIRE, nRD));
            eE = EffectLinkEffects(eE, EffectDamageResistance(DAMAGE_TYPE_COLD, nRD));
            eE = EffectLinkEffects(eE, EffectDamageResistance(DAMAGE_TYPE_ELECTRICAL, nRD));
            eE = EffectLinkEffects(eE, EffectDamageResistance(DAMAGE_TYPE_SONIC, nRD));
            eE = SetEffectIcon(eE, nEIc);
            Ov_MirrorBuffViaEcho(oCaster, eE, fDur);
        }}
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_CURE), oCaster);
        return TRUE;
    }}

    // 17. CICATRICE DE FORCE I-III (Maitre d'Armes : soin 2/4/6% PV max/rd + +1/+2/+3 saves + imm. Peur/Stun L2, Paralysie L3)
    if (nSpell == OV_SP_SCAR_1 || nSpell == OV_SP_SCAR_2 || nSpell == OV_SP_SCAR_3)
    {{
        int nTier = (nSpell == OV_SP_SCAR_1) ? 1 : ((nSpell == OV_SP_SCAR_2) ? 2 : 3);
        int nPct = nTier * 2;
        int nScIc = (nTier == 1) ? 64 : ((nTier == 2) ? 65 : 66);
        effect eSc = EffectSavingThrowIncrease(SAVING_THROW_ALL, nTier);
        if (nTier >= 2)
        {{
            eSc = EffectLinkEffects(eSc, EffectImmunity(IMMUNITY_TYPE_FEAR));
            eSc = EffectLinkEffects(eSc, EffectImmunity(IMMUNITY_TYPE_STUN));
        }}
        if (nTier >= 3)
        {{
            eSc = EffectLinkEffects(eSc, EffectImmunity(IMMUNITY_TYPE_PARALYSIS));
        }}
        eSc = SetEffectIcon(eSc, nScIc);
        float fDur = Sp_CalcDuration(30.0);
        int nTicks = FloatToInt(fDur / 6.0);
        if (nTicks < 1) nTicks = 5;
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_IMP_FORCE_PUSH), oCaster);
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectVisualEffect(VFX_DUR_SHIELD_RED_01), oCaster, 2.5);
        AssignCommand(oCaster, PlaySound("gen_shieldredon"));
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSc, oCaster, fDur);
        Ov_MirrorBuffViaEcho(oCaster, eSc, fDur);
        Ov_CicatriceTick(oCaster, nPct, nTicks);
        return TRUE;
    }}

    // 18. STIGMATE DE FORCE I-III (anti-cumul Vitesse + ticks dynamiques sur duree prolongee!)
    if (nSpell == FORCE_POWER_FURY || nSpell == FORCE_POWER_IMPROVED_FURY || nSpell == FORCE_POWER_MASTER_FURY)
    {{
        int nBon = (nSpell == FORCE_POWER_FURY) ? 2 : ((nSpell == FORCE_POWER_IMPROVED_FURY) ? 4 : 6);
        int nFIc = (nSpell == FORCE_POWER_FURY) ? 67 : ((nSpell == FORCE_POWER_IMPROVED_FURY) ? 68 : 69);
        effect eF = EffectLinkEffects(EffectAbilityIncrease(ABILITY_STRENGTH, nBon), EffectAbilityIncrease(ABILITY_DEXTERITY, nBon));
        if (!GetHasSpellEffect(FORCE_POWER_KNIGHT_SPEED, oCaster) && !GetHasSpellEffect(FORCE_POWER_SPEED_MASTERY, oCaster))
        {{
            eF = EffectLinkEffects(eF, EffectModifyAttacks(1));
        }}
        eF = EffectLinkEffects(eF, EffectImmunity(IMMUNITY_TYPE_PARALYSIS));
        eF = SetEffectIcon(eF, nFIc);
        float fDur = Sp_CalcDuration(30.0);
        int nTicks = FloatToInt(fDur / 6.0);
        if (nTicks < 1) nTicks = 5;
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(9000), oCaster);
        ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eF, oCaster, fDur);
        Ov_MirrorBuffViaEcho(oCaster, eF, fDur);
        DelayCommand(6.0, Ov_StigmateTick(oCaster, nTicks));
        return TRUE;
    }}

    // 19. ECRASEMENT DE FORCE (1d8/Niv degats purs ACID/Unstoppable ignorent RD & elem + Paralysie 6s)
    if (nSpell == FORCE_POWER_FORCE_CRUSH)
    {{
        if (GetIsObjectValid(oTarget) && !GetIsDead(oTarget))
        {{
            SignalEvent(oTarget, EventSpellCastAt(oCaster, nSpell, TRUE));
            int nDmg = Sp_CalcDamage(oTarget, nLevel, 8);
            int bSaved = FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_NONE, oCaster);
            if (bSaved)
            {{
                Ov_CheckMatukaiPunish(oTarget, oCaster);
                nDmg = nDmg / 2;
            }}
            ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_ACID), oTarget);
            if (!bSaved) ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectParalyze(), oTarget, 6.0);
        }}
        return TRUE;
    }}

    // 20. DECHIRURE DE LA FORCE I-III (-2/-4/-6 Atq, CA, Saves, 15m, 45s, Volonte annule)
    if (nSpell == FORCE_POWER_CRUSH_OPPOSITION_I || nSpell == FORCE_POWER_CRUSH_OPPOSITION_II || nSpell == FORCE_POWER_CRUSH_OPPOSITION_III)
    {{
        int nPen = (nSpell == FORCE_POWER_CRUSH_OPPOSITION_I) ? 2 : ((nSpell == FORCE_POWER_CRUSH_OPPOSITION_II) ? 4 : 6);
        effect eD = EffectLinkEffects(EffectAttackDecrease(nPen), EffectACDecrease(nPen));
        eD = EffectLinkEffects(eD, EffectSavingThrowDecrease(SAVING_THROW_ALL, nPen));
        float fDur = Sp_CalcDuration(45.0);
        object oCur = GetFirstObjectInShape(SHAPE_SPHERE, 15.0, GetLocation(oCaster), FALSE, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(oCur))
        {{
            if (GetIsEnemy(oCur, oCaster) && !GetIsDead(oCur))
            {{
                SignalEvent(oCur, EventSpellCastAt(oCaster, nSpell, TRUE));
                if (!WillSave(oCur, nDC, SAVING_THROW_TYPE_MIND_AFFECTING, oCaster))
                {{
                    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eD, oCur, fDur);
                }}
                else Ov_CheckMatukaiPunish(oCur, oCaster);
            }}
            oCur = GetNextObjectInShape(SHAPE_SPHERE, 15.0, GetLocation(oCaster), FALSE, OBJECT_TYPE_CREATURE);
        }}
        return TRUE;
    }}

    // 21. Echo des Liens actif : miroir automatique des buffs personnels vanilla (Vitesse, Aura/Bouclier/Armure)
    if (GetLocalNumber(oCaster, 23) > 0)
    {{
        if (nSpell == FORCE_POWER_SPEED_MASTERY)
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectMovementSpeedIncrease(99), EffectModifyAttacks(2)), Sp_CalcDuration(36.0));
        else if (nSpell == FORCE_POWER_KNIGHT_SPEED)
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectMovementSpeedIncrease(99), EffectModifyAttacks(1)), Sp_CalcDuration(36.0));
        else if (nSpell == FORCE_POWER_SPEED_BURST)
            Ov_MirrorBuffViaEcho(oCaster, EffectMovementSpeedIncrease(99), Sp_CalcDuration(36.0));
        else if (nSpell == FORCE_POWER_FORCE_ARMOR)
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectACIncrease(6, AC_DODGE_BONUS), EffectSavingThrowIncrease(SAVING_THROW_ALL, 6)), Sp_CalcDuration(20.0));
        else if (nSpell == FORCE_POWER_FORCE_SHIELD)
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectACIncrease(4, AC_DODGE_BONUS), EffectSavingThrowIncrease(SAVING_THROW_ALL, 4)), Sp_CalcDuration(20.0));
        else if (nSpell == FORCE_POWER_FORCE_AURA)
            Ov_MirrorBuffViaEcho(oCaster, EffectLinkEffects(EffectACIncrease(2, AC_DODGE_BONUS), EffectSavingThrowIncrease(SAVING_THROW_ALL, 2)), Sp_CalcDuration(20.0));
    }}

    return FALSE;
}}
'''
    (SRC_DIR / "ov_inc_powers.nss").write_text(code, encoding="latin1")
    return code


def build_force_powers(fids: dict[str, int], sids: dict[str, int]) -> None:
    """Patch k_inc_force.nss (Metamagie, Cristal Maitre Jedi/Seigneur Sith, Corps de Force DD,
    Matukai II punition, Esquive Totale 1/2 sur echec) et compile k_sp1_generic.ncs."""
    inc = (REF_SCRIPTS / "k_inc_force.nss").read_text(encoding="latin1")

    emp1, emp2, emp3 = fids["MOD_META_EMPOWER_1"], fids["MOD_META_EMPOWER_2"], fids["MOD_META_EMPOWER_3"]
    pen1, pen2, pen3 = fids["MOD_META_PENETRATE_1"], fids["MOD_META_PENETRATE_2"], fids["MOD_META_PENETRATE_3"]
    ext1 = fids["MOD_META_EXTEND"]
    mat2 = fids["MOD_MATUKAI_SAG_2"]

    # 1. Sp_CalcDamage : Pouvoir Amplifie I-III (+15% / +30% / +50%)
    dmg_anchor = "if( IsFormActive( OBJECT_SELF, FORM_FORCE_I_FOCUS ) )"
    assert dmg_anchor in inc, "Sp_CalcDamage anchor not found"
    emp_code = f'''// Overhaul Metamagie : Pouvoir Amplifie I-III (+15% / +30% / +50%)
    if (GetHasFeat({emp3}, OBJECT_SELF)) {{ nDamage = (nDamage * 150) / 100; }}
    else if (GetHasFeat({emp2}, OBJECT_SELF)) {{ nDamage = (nDamage * 130) / 100; }}
    else if (GetHasFeat({emp1}, OBJECT_SELF)) {{ nDamage = (nDamage * 115) / 100; }}
    ''' + dmg_anchor
    inc = inc.replace(dmg_anchor, emp_code, 1)

    # 2. Sp_CalcDuration : Pouvoir Prolonge (x2) + Cristal Maitre Jedi (+25% duree)
    dur_anchor = "if( IsFormActive( OBJECT_SELF, FORM_FORCE_IV_MASTERY ) )"
    assert dur_anchor in inc, "Sp_CalcDuration anchor not found"
    ext_code = f'''// Overhaul Metamagie : Pouvoir Prolonge (x2) + Cristal Maitre Jedi (+25% duree buffs)
    if (GetHasFeat({ext1}, OBJECT_SELF)) {{ fFinalDuration = fFinalDuration * 2.0f; }}
    if (OBJECT_SELF == GetFirstPC() && GetLevelByClass(CLASS_TYPE_JEDIMASTER, OBJECT_SELF) > 0) {{
        object oOvR = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, OBJECT_SELF);
        object oOvL = GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, OBJECT_SELF);
        if ((GetIsObjectValid(oOvR) && GetItemHasItemProperty(oOvR, 62)) || (GetIsObjectValid(oOvL) && GetItemHasItemProperty(oOvL, 62))) {{
            fFinalDuration = fFinalDuration * 1.25f;
        }}
    }}
    ''' + dur_anchor
    inc = inc.replace(dur_anchor, ext_code, 1)

    # 3. Sp_MySavingThrows : Pouvoir Penetrant I-III (+2/4/6 DD) + Cristal JMA/SLD (+2 DD) + Corps de Force (+2/4/6 DD)
    dc_anchor = "if( IsFormActive( OBJECT_SELF, FORM_FORCE_IV_MASTERY ) ) {\n        // +2 bonus to DC."
    if dc_anchor not in inc:
        dc_anchor = "if( IsFormActive( OBJECT_SELF, FORM_FORCE_IV_MASTERY ) ) {\r\n        // +2 bonus to DC."
    assert dc_anchor in inc, "Sp_MySavingThrows anchor not found"
    pen_code = f'''// Overhaul : Pouvoir Penetrant I-III (+2/4/6) + Cristal JMA/SLD (+2) + Corps de Force (+2/4/6)
    if (GetHasFeat({pen3}, OBJECT_SELF)) {{ nMod += 6; }}
    else if (GetHasFeat({pen2}, OBJECT_SELF)) {{ nMod += 4; }}
    else if (GetHasFeat({pen1}, OBJECT_SELF)) {{ nMod += 2; }}
    if (OBJECT_SELF == GetFirstPC() && (GetLevelByClass(CLASS_TYPE_JEDIMASTER, OBJECT_SELF) > 0 || GetLevelByClass(CLASS_TYPE_SITHLORD, OBJECT_SELF) > 0)) {{
        object oOvR2 = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, OBJECT_SELF);
        object oOvL2 = GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, OBJECT_SELF);
        if ((GetIsObjectValid(oOvR2) && GetItemHasItemProperty(oOvR2, 62)) || (GetIsObjectValid(oOvL2) && GetItemHasItemProperty(oOvL2, 62))) {{
            nMod += 2;
        }}
    }}
    if (GetHasSpellEffect(152, OBJECT_SELF)) {{ nMod += 6; }}
    else if (GetHasSpellEffect(151, OBJECT_SELF)) {{ nMod += 4; }}
    else if (GetHasSpellEffect(150, OBJECT_SELF)) {{ nMod += 2; }}
    ''' + dc_anchor
    inc = inc.replace(dc_anchor, pen_code, 1)

    # 4. Sp_MySavingThrows : Matukai II punition mod. SAG en cas de sauvegarde reussie (sur tous les sorts vanilla)
    mat_anchor = "DisplayFeedBackText(oTarget, 2);"
    assert mat_anchor in inc, "Sp_MySavingThrows Matukai anchor not found"
    mat_code = f'''DisplayFeedBackText(oTarget, 2);
        if (GetLocalNumber(oTarget, 22) == 5 && GetHasFeat({mat2}, oTarget) && GetIsEnemy(oTarget, OBJECT_SELF) && !GetIsDead(oTarget))
        {{
            int nOvWis = GetAbilityModifier(ABILITY_WISDOM, oTarget);
            if (nOvWis > 0)
            {{
                AssignCommand(oTarget, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nOvWis, DAMAGE_TYPE_BLUDGEONING), OBJECT_SELF));
            }}
        }}'''
    inc = inc.replace(mat_anchor, mat_code, 1)

    # 5. Esquive Totale (FEAT_EVASION) sur pouvoirs AoE vanilla restants (Droid Disable/Destroy, etc.) : 1/2 degats sur echec
    ev_pat = "effect eDamage = EffectDamage(nDamage, DAMAGE_TYPE_ELECTRICAL);;"
    if ev_pat in inc:
        inc = inc.replace(
            ev_pat,
            "int nFailDmg = GetHasFeat(FEAT_EVASION, oTarget) ? (nDamage / 2) : nDamage;\n            effect eDamage = EffectDamage(nFailDmg, DAMAGE_TYPE_ELECTRICAL);",
        )

    # 6. Fix bug vanilla Obsidian (FORCE_POWER_INSPIRE_FOLLOWERS_VI) : nBonus=6 -> DAMAGE_BONUS_1d4 au lieu de +6 fixe
    insp_pat = "eLink1 = EffectLinkEffects(eLink1, EffectDamageIncrease(nBonus));"
    assert insp_pat in inc, "INSPIRE_FOLLOWERS EffectDamageIncrease(nBonus) anchor not found"
    inc = inc.replace(
        insp_pat,
        "int nOvRemInsp = nBonus;\n"
        "            while (nOvRemInsp > 0) {\n"
        "                int nOvChInsp = (nOvRemInsp > 5) ? 5 : nOvRemInsp;\n"
        "                eLink1 = EffectLinkEffects(eLink1, EffectDamageIncrease(nOvChInsp, DAMAGE_TYPE_UNIVERSAL));\n"
        "                nOvRemInsp -= nOvChInsp;\n"
        "            }",
        1,
    )

    # 7. Support fallback armure dans Sp_RunForcePowers() (switch sur OV_EFFECTIVE_SPELL si >= 0)
    sw_pat = "switch (GetSpellId())"
    assert sw_pat in inc, "switch (GetSpellId()) anchor not found in k_inc_force.nss"
    inc = "int OV_EFFECTIVE_SPELL = -1;\n" + inc.replace(
        sw_pat,
        "switch ((OV_EFFECTIVE_SPELL >= 0) ? OV_EFFECTIVE_SPELL : GetSpellId())",
        1,
    )

    (SRC_DIR / "k_inc_force.nss").write_text(inc, encoding="latin1")
    build_ov_inc_powers(fids, sids)

    sp1 = (REF_SCRIPTS / "k_sp1_generic.nss").read_text(encoding="latin1")
    sp1 = sp1.replace('#include "k_inc_force"', '#include "k_inc_force"\n#include "ov_inc_powers"', 1)

    m_main = re.search(r"void\s+main\s*\(\s*\)\s*\{", sp1)
    assert m_main, "main() not found in k_sp1_generic.nss"
    dispatch_call = '''
    {
        int nOvOrigSp = GetSpellId();
        int nOvSp = Ov_ResolveArmorPowerFallback(OBJECT_SELF, nOvOrigSp);
        Ov_RefundArmorFallbackFP(OBJECT_SELF, nOvOrigSp, nOvSp);
        Ov_ApplyCastFPCostMods(OBJECT_SELF, nOvSp);
        OV_EFFECTIVE_SPELL = nOvSp;
        if (Ov_HandleCustomPower(nOvSp))
        {
            return;
        }
    }
'''
    sp1 = sp1[:m_main.end()] + dispatch_call + sp1[m_main.end():]
    compile_script("k_sp1_generic", sp1)


def build_personal_crystal_script() -> None:
    """Compile `a_q_cryst_change.ncs` ET `c_q_cryst_change.ncs` (fix BUG-001) :
    - `a_q_cryst_change` : attribue le Cristal personnel 3 paliers (`ov_crys_<tier>_<s1><s2>`),
      nettoie tout ancien cristal (`ov_crys_*` ou `qcrystal_*`) dans l'inventaire et encode
      `000_Quest_Crystal` dans `101..207` (sans débordement uint8 au palier 3 !).
    - `c_q_cryst_change` : remplace le conditionnel vanilla (qui cherchait `qcrystal_*` et
      bouclait sur « Retirez-le de votre sabre laser » dans `kreia.dlg`), en détectant
      directement `ov_crys_*` / `qcrystal_*` dans l'inventaire du PJ."""
    code = '''//:: a_q_cryst_change - Cristal personnel de l'Exile 3 paliers (Auto ou Choix manuel Kreia)
void main()
{
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC)) return;

    int nLvl = GetHitDice(oPC);
    int nTier = 1;
    if (nLvl >= 22) nTier = 3;
    else if (nLvl >= 15) nTier = 2;

    int nBest1 = -1;
    int nBest2 = -1;
    int p1 = GetScriptParameter(1);
    int p2 = GetScriptParameter(2);
    if (p1 >= 1 && p1 <= 6 && p2 >= 1 && p2 <= 6 && p1 != p2)
    {
        nBest1 = p1 - 1;
        nBest2 = p2 - 1;
    }
    else
    {
        nBest1 = 0;
        int nVal1 = -1;
        int i = 0;
        while (i < 6)
        {
            int v = GetAbilityScore(oPC, i);
            if (v > nVal1) { nVal1 = v; nBest1 = i; }
            i += 1;
        }
        nBest2 = (nBest1 == 0) ? 1 : 0;
        int nVal2 = -1;
        i = 0;
        while (i < 6)
        {
            if (i != nBest1)
            {
                int v2 = GetAbilityScore(oPC, i);
                if (v2 > nVal2) { nVal2 = v2; nBest2 = i; }
            }
            i += 1;
        }
    }

    // Retirer tout ancien cristal personnel dans l'inventaire (vanilla qcrystal_* ou overhaul ov_crys_*)
    object oIt = GetFirstItemInInventory(oPC);
    while (GetIsObjectValid(oIt))
    {
        string sTag = GetStringLowerCase(GetTag(oIt));
        if (GetStringLeft(sTag, 8) == "ov_crys_" || GetStringLeft(sTag, 9) == "qcrystal_")
        {
            DestroyObject(oIt);
        }
        oIt = GetNextItemInInventory(oPC);
    }

    // Encodage uint8 sur 101..207 : 100 + (nTier-1)*36 + nBest1*6 + nBest2 (jamais > 255 au palier 3!)
    string sRes = "ov_crys_" + IntToString(nTier) + "_" + IntToString(nBest1) + IntToString(nBest2);
    SetGlobalNumber("000_Quest_Crystal", 100 + ((nTier - 1) * 36) + (nBest1 * 6) + nBest2);
    CreateItemOnObject(sRes, oPC, 1);
}
'''
    compile_script("a_q_cryst_change", code)

    cond_code = '''//:: c_q_cryst_change - Conditionnel Kreia pour le Cristal personnel Overhaul (fix BUG-001)
//:: p1=0 : TRUE si le cristal peut etre accorde / ameliore au palier actuel (1 / 15+ / 22+)
//:: p1=1 : TRUE si eligible ET le cristal se trouve dans l'inventaire (non monte dans un sabre)
int Ov_CrystTargetTier(object oPC)
{
    int nLvl = GetHitDice(oPC);
    if (nLvl >= 22) return 3;
    if (nLvl >= 15) return 2;
    return 1;
}

object Ov_FindPersonalCrystalInInv(object oPC)
{
    object oIt = GetFirstItemInInventory(oPC);
    while (GetIsObjectValid(oIt))
    {
        string sTag = GetStringLowerCase(GetTag(oIt));
        if (GetStringLeft(sTag, 8) == "ov_crys_" || GetStringLeft(sTag, 9) == "qcrystal_")
            return oIt;
        oIt = GetNextItemInInventory(oPC);
    }
    return OBJECT_INVALID;
}

int Ov_CrystalCurrentTier(int nGlobal, object oInInv)
{
    // 1. Priorite a l'objet reel dans l'inventaire (recupere aussi les sauvegardes BUG-001)
    if (GetIsObjectValid(oInInv))
    {
        string sTag = GetStringLowerCase(GetTag(oInInv));
        if (GetStringLeft(sTag, 8) == "ov_crys_")
        {
            int nT = StringToInt(GetSubString(sTag, 8, 1));
            if (nT >= 1 && nT <= 3) return nT;
        }
        return 0; // ancien qcrystal_* vanilla -> eligible a la migration Overhaul
    }
    // 2. Sinon (cristal monte dans un sabre, absent de l'inventaire) : decoder 000_Quest_Crystal
    if (nGlobal <= 0) return 0;
    if (nGlobal >= 101 && nGlobal <= 207) return ((nGlobal - 100) / 36) + 1;
    if (nGlobal >= 208 && nGlobal <= 254) return 2; // retro-compat ancien encodage palier 2
    return 0; // vanilla 10..94 -> eligible
}

int StartingConditional()
{
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC)) return FALSE;

    int nLocal = GetScriptParameter(1);
    int nCur = GetGlobalNumber("000_Quest_Crystal");
    // Premiere harmonisation (cristal non encore accorde)
    if (nCur == 0) return TRUE;

    object oInInv = Ov_FindPersonalCrystalInInv(oPC);
    int nCurTier = Ov_CrystalCurrentTier(nCur, oInInv);
    int nTargetTier = Ov_CrystTargetTier(oPC);
    int bNeedsUpgrade = (nCurTier != nTargetTier);

    if (nLocal == 0) return bNeedsUpgrade;
    return (bNeedsUpgrade && GetIsObjectValid(oInInv));
}
'''
    compile_script("c_q_cryst_change", cond_code)


def build_gamorrean_swap_scripts(fids: dict[str, int]) -> None:
    """Génère `ov_inc_gamswap.nss` (mapping bidirectionnel exact des 69 armes 2M/D <-> 1M depuis
    `gamorrean_swap_map.json`) et compile les scripts de l'Adaptateur Gamorréen :
      - ov_gam_use.ncs    (impactscript de l'item ov_gam_adapt -> crée ov_gam_term + ouvre ov_gam_conv)
      - ov_gam_end.ncs    (détruit ov_gam_term en fin de dialogue)
      - ov_gam_c_can.ncs  (StartingConditional : Gamorréen II + hors combat + arme main droite convertible)
      - ov_gam_a_upgr.ncs (Option 1 : ouvre l'écran d'amélioration ShowUpgradeScreen, 0 globals)
      - ov_gam_a_swap.ncs (Option 2 : convertit 2M/D <-> 1M, rééquipe, planifie ov_gam_a_ref)
      - ov_gam_a_ref.ncs  (rafraîchit les passifs après conversion, 0 DelayCommand)"""
    gam2_id = fids["MOD_GAMORREAN_2"]
    swap_file = OUT_DIR / "gamorrean_swap_map.json"
    entries: list[dict[str, str]] = json.loads(swap_file.read_text(encoding="utf-8")) if swap_file.exists() else []

    lines: list[str] = [
        "//:: ov_inc_gamswap - Table bidirectionnelle 2M/D <-> 1M Gamorreen II (auto-generee)",
        "string Ov_GetGamMirrorResRef(string sTagLow)",
        "{",
    ]
    for e in entries:
        t2 = e["tag_2m"].replace('"', "")
        r2 = e["res_2m"].replace('"', "")
        t1 = e["tag_1m"].replace('"', "")
        r1 = e["res_1m"].replace('"', "")
        lines.append(f'    if (sTagLow == "{t2}") return "{r1}";')
        lines.append(f'    if (sTagLow == "{t1}") return "{r2}";')
    lines.extend([
        '    return "";',
        "}",
        "",
        "object Ov_GetGamAdapterUser()",
        "{",
        "    object oPC = GetFirstPC();",
        "    if (!GetIsObjectValid(oPC)) return OBJECT_INVALID;",
        "    int nIdx = GetLocalNumber(oPC, 13);",
        "    object oU = GetPartyMemberByIndex(nIdx);",
        "    if (GetIsObjectValid(oU)) return oU;",
        "    return GetPartyLeader();",
        "}",
        "",
        "// Verifie uniquement le vrai combat (bOnlyCountReal=TRUE), sans faux positif sur la posture arme degainee",
        "int Ov_IsPartyInRealCombat(object oUser)",
        "{",
        "    if (GetIsInCombat(oUser, TRUE)) return TRUE;",
        "    int i = 0;",
        "    while (i < 3)",
        "    {",
        "        object oPM = GetPartyMemberByIndex(i);",
        "        if (GetIsObjectValid(oPM) && GetIsInCombat(oPM, TRUE)) return TRUE;",
        "        i += 1;",
        "    }",
        "    return FALSE;",
        "}",
        "",
    ])
    (SRC_DIR / "ov_inc_gamswap.nss").write_text("\n".join(lines), encoding="latin1")

    use_code = '''//:: ov_gam_use - Activation de l'Adaptateur Gamorreen (2M <-> 1M)
#include "ov_inc_core"

void Ov_ReplenishGamAdapt()
{
    object oPC = GetFirstPC();
    if (GetIsObjectValid(oPC) && !GetIsObjectValid(GetItemPossessedBy(oPC, "ov_gam_adapt")))
    {
        CreateItemOnObject("ov_gam_adapt", oPC, 1, TRUE);
    }
}

void main()
{
    object oUser = GetSpellTargetObject();
    if (!GetIsObjectValid(oUser)) oUser = OBJECT_SELF;
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC) || !GetIsObjectValid(oUser)) return;

    // Garantir que l'adaptateur reste toujours en inventaire (reutilisable a l'infini)
    Ov_ReplenishGamAdapt();
    AssignCommand(oPC, DelayCommand(0.25, Ov_ReplenishGamAdapt()));

    int nIdx = 0;
    if (oUser == GetPartyMemberByIndex(1)) nIdx = 1;
    else if (oUser == GetPartyMemberByIndex(2)) nIdx = 2;
    SetLocalNumber(oPC, 13, nIdx);

    // Nettoyer un eventuel ancien terminal invisible residuel
    object oOld = GetObjectByTag("ov_gam_term");
    if (GetIsObjectValid(oOld)) DestroyObject(oOld);

    // Creer un terminal invisible a la position du personnage et ouvrir le dialogue COMPUTER
    object oLead = GetPartyMemberByIndex(0);
    if (!GetIsObjectValid(oLead)) oLead = oPC;
    object oTerm = CreateObject(OBJECT_TYPE_PLACEABLE, "ov_gam_term", GetLocation(oUser), FALSE);
    if (GetIsObjectValid(oTerm))
    {
        AssignCommand(oTerm, DelayCommand(0.05, ActionStartConversation(oLead, "ov_gam_conv", FALSE, CONVERSATION_TYPE_COMPUTER, TRUE)));
    }
}
'''
    compile_script("ov_gam_use", use_code)

    end_code = '''//:: ov_gam_end - Detruit le terminal invisible temporaire en fin de dialogue
void main()
{
    if (GetTag(OBJECT_SELF) == "ov_gam_term")
    {
        DelayCommand(0.5, DestroyObject(OBJECT_SELF));
    }
}
'''
    compile_script("ov_gam_end", end_code)

    cond_code = '''//:: ov_gam_c_can - Verifie si l'arme en main droite peut etre convertie (2M / 1M)
#include "ov_inc_core"
#include "ov_inc_gamswap"
int StartingConditional()
{
    object oUser = Ov_GetGamAdapterUser();
    if (!GetIsObjectValid(oUser) || Ov_IsPartyInRealCombat(oUser)) return FALSE;
    if (Ov_GetActiveCaracTree(oUser) != 1 || !GetHasFeat(OV_GAM_2, oUser)) return FALSE;
    object oRight = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oUser);
    if (!GetIsObjectValid(oRight)) return FALSE;
    string sMirror = Ov_GetGamMirrorResRef(GetStringLowerCase(GetTag(oRight)));
    return (sMirror != "");
}
'''
    compile_script("ov_gam_c_can", cond_code)

    wb_cond_code = '''//:: ov_gam_c_wb - Etabli portatif toujours disponible hors combat (quelle que soit l'arme equipee)
#include "ov_inc_core"
#include "ov_inc_gamswap"
int StartingConditional()
{
    object oUser = Ov_GetGamAdapterUser();
    if (!GetIsObjectValid(oUser) || Ov_IsPartyInRealCombat(oUser)) return FALSE;
    return (Ov_GetActiveCaracTree(oUser) == 1 && GetHasFeat(OV_GAM_2, oUser));
}
'''
    compile_script("ov_gam_c_wb", wb_cond_code)

    # Nettoyer les anciens scripts obsoletes
    for old_s in ("ov_gam_c_s2", "ov_gam_a_s1", "ov_gam_a_s2", "ov_gam_a_rst", "ov_gam_a_p3", "ov_gam_a_swup", "ov_gam_a_go", "ov_gam_a_p1", "ov_gam_a_p2"):
        for p_old in (OVR_DIR / f"{old_s}.ncs", SRC_DIR / f"{old_s}.nss"):
            if p_old.exists():
                p_old.unlink()

    upgr_code = '''//:: ov_gam_a_upgr - Ouvre l'ecran d'amelioration (ShowUpgradeScreen, 0 globals)
void main()
{
    object oPC = GetFirstPC();
    if (!GetIsObjectValid(oPC)) return;
    AssignCommand(oPC, DelayCommand(0.20, ShowUpgradeScreen(OBJECT_INVALID, oPC, TRUE, FALSE)));
}
'''
    compile_script("ov_gam_a_upgr", upgr_code)

    swap_code = f'''//:: ov_gam_a_swap - Convertit l'arme en main droite (2M/D - 1M), la reequipe et rafraichit les passifs
#include "ov_inc_gamswap"
void main()
{{
    object oPC = GetFirstPC();
    object oUser = Ov_GetGamAdapterUser();
    if (!GetIsObjectValid(oUser) || !GetIsObjectValid(oPC)) return;
    int nTreeU = GetLocalNumber(oUser, 22);
    if ((nTreeU > 0 && nTreeU != 1) || Ov_IsPartyInRealCombat(oUser) || !GetHasFeat({gam2_id}, oUser)) return;

    object oRight = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON, oUser);
    if (!GetIsObjectValid(oRight)) return;
    string sTagLow = GetStringLowerCase(GetTag(oRight));
    string sMirrorRes = Ov_GetGamMirrorResRef(sTagLow);
    if (sMirrorRes == "") return;

    // Si on reconvertit une arme 1M en 2M/Double alors que la main gauche est occupee, liberer la main gauche
    if (GetStringLeft(sTagLow, 5) == "ov1m_")
    {{
        object oLeft = GetItemInSlot(INVENTORY_SLOT_LEFTWEAPON, oUser);
        if (GetIsObjectValid(oLeft))
        {{
            AssignCommand(oUser, ActionUnequipItem(oLeft, TRUE));
        }}
    }}

    AssignCommand(oUser, ActionUnequipItem(oRight, TRUE));
    DestroyObject(oRight);

    object oNew = CreateItemOnObject(sMirrorRes, oUser, 1, FALSE);
    if (GetIsObjectValid(oNew))
    {{
        AssignCommand(oUser, ActionEquipItem(oNew, INVENTORY_SLOT_RIGHTWEAPON, TRUE));
        AssignCommand(oUser, DelayCommand(0.15, ActionEquipItem(oNew, INVENTORY_SLOT_RIGHTWEAPON, TRUE)));
        AssignCommand(oPC, DelayCommand(0.35, ExecuteScript("ov_gam_a_ref", oPC)));
    }}
}}
'''
    compile_script("ov_gam_a_swap", swap_code)

    ref_code = '''//:: ov_gam_a_ref - Rafraichit les passifs apres conversion 2M/D <-> 1M (0 DelayCommand)
#include "ov_inc_core"
#include "ov_inc_gamswap"
void main()
{
    object oUser = Ov_GetGamAdapterUser();
    if (GetIsObjectValid(oUser))
    {
        Ov_RefreshPassives(oUser);
    }
}
'''
    compile_script("ov_gam_a_ref", ref_code)


def build_scan_script() -> None:
    """Génère l'octroi du Scanner tactique, son impactscript et son pop-up."""
    scan_code = '''//:: ov_scan_use - Scanner tactique : pouvoir a 0 PF reserve au personnage joueur
//:: Affiche PV, CA, esquive, RD et immunites de la cible (pop-up DisplayMessageBox + pause).
//:: Chaines ASCII volontairement sans accents (convention des scripts du mod).
#include "ov_inc_core"

int Ov_ScanIsTarget(object oT)
{
    return (GetIsObjectValid(oT) && GetObjectType(oT) == OBJECT_TYPE_CREATURE && !GetIsDead(oT));
}

string Ov_ScanTrim(string s)
{
    int n = GetStringLength(s);
    while (n > 0 && GetSubString(s, n - 1, 1) == " ") n -= 1;
    return GetStringLeft(s, n);
}

string Ov_ScanAdd(string sList, string sItem)
{
    if (sItem == "") return sList;
    if (sList == "") return sItem;
    return sList + ", " + sItem;
}

// Immunites de statut : couvre le racial (droide), les effets et les proprietes d'objets
string Ov_ScanImmunities(object oT)
{
    string s = "";
    if (GetIsImmune(oT, IMMUNITY_TYPE_MIND_SPELLS)) s = Ov_ScanAdd(s, "Esprit");
    if (GetIsImmune(oT, IMMUNITY_TYPE_POISON)) s = Ov_ScanAdd(s, "Poison");
    if (GetIsImmune(oT, IMMUNITY_TYPE_DISEASE)) s = Ov_ScanAdd(s, "Maladie");
    if (GetIsImmune(oT, IMMUNITY_TYPE_FEAR)) s = Ov_ScanAdd(s, "Peur");
    if (GetIsImmune(oT, IMMUNITY_TYPE_PARALYSIS)) s = Ov_ScanAdd(s, "Paralysie");
    if (GetIsImmune(oT, IMMUNITY_TYPE_STUN)) s = Ov_ScanAdd(s, "Etourdissement");
    if (GetIsImmune(oT, IMMUNITY_TYPE_KNOCKDOWN)) s = Ov_ScanAdd(s, "Renversement");
    if (GetIsImmune(oT, IMMUNITY_TYPE_SNEAK_ATTACK)) s = Ov_ScanAdd(s, "Attaque sournoise");
    if (GetIsImmune(oT, IMMUNITY_TYPE_CRITICAL_HIT)) s = Ov_ScanAdd(s, "Coup critique");
    if (GetIsImmune(oT, IMMUNITY_TYPE_DEATH)) s = Ov_ScanAdd(s, "Mort");
    return s;
}

// Defenses portees par l'equipement : KotOR 2 n'expose que la presence des proprietes d'objet
// (GetItemHasItemProperty), jamais leur montant ; la valeur exacte reste dans le guide.
int Ov_ScanGearHasProp(object oT, int nProp)
{
    int k = 0;
    int nSlot;
    while (k < 10)
    {
        if (k == 0) nSlot = INVENTORY_SLOT_HEAD;
        else if (k == 1) nSlot = INVENTORY_SLOT_BODY;
        else if (k == 2) nSlot = INVENTORY_SLOT_HANDS;
        else if (k == 3) nSlot = INVENTORY_SLOT_LEFTARM;
        else if (k == 4) nSlot = INVENTORY_SLOT_RIGHTARM;
        else if (k == 5) nSlot = INVENTORY_SLOT_IMPLANT;
        else if (k == 6) nSlot = INVENTORY_SLOT_BELT;
        else if (k == 7) nSlot = INVENTORY_SLOT_CARMOUR;
        else if (k == 8) nSlot = INVENTORY_SLOT_LEFTWEAPON;
        else nSlot = INVENTORY_SLOT_RIGHTWEAPON;
        object oItem = GetItemInSlot(nSlot, oT);
        if (GetIsObjectValid(oItem) && GetItemHasItemProperty(oItem, nProp)) return TRUE;
        k += 1;
    }
    return FALSE;
}

void main()
{
    object oPC = GetFirstPC();
    // Reserve au personnage joueur : jamais les compagnons ni les PNJ
    if (!GetIsObjectValid(oPC) || OBJECT_SELF != oPC || !GetIsPlayerMadeCharacter(oPC)) return;

    // Garde-fou anti-reentree : empeche tout empilement de DisplayMessageBox (1 pop-up max / 1.5 s)
    if (GetLocalBoolean(oPC, 28)) return;
    SetLocalBoolean(oPC, 28, TRUE);
    AssignCommand(oPC, DelayCommand(1.5, SetLocalBoolean(oPC, 28, FALSE)));

    // Cible : cible directe du pouvoir hostile (GetSpellTargetObject), sinon cible active / ennemi visible le plus proche
    object oT = GetSpellTargetObject();
    if (!Ov_ScanIsTarget(oT)) oT = GetAttemptedAttackTarget();
    if (!Ov_ScanIsTarget(oT)) oT = GetAttemptedSpellTarget();
    if (!Ov_ScanIsTarget(oT))
    {
        int i = 1;
        int bSearching = TRUE;
        // Sortir par la condition garde la pile NCS equilibree dans les deux branches.
        while (i <= 15 && bSearching)
        {
            object oN = GetNearestCreature(CREATURE_TYPE_IS_ALIVE, TRUE, oPC, i);
            bSearching = GetIsObjectValid(oN);
            if (bSearching && GetIsEnemy(oN, oPC) && GetObjectSeen(oN, oPC) && !GetIsDead(oN))
            {
                oT = oN;
                bSearching = FALSE;
            }
            i += 1;
        }
    }
    if (!Ov_ScanIsTarget(oT))
    {
        SetCustomToken(9010, "Aucune cible a portee du scanner.");
        SetCustomToken(9011, "");
        SetCustomToken(9012, "");
        SetCustomToken(9013, "");
        DelayCommand(0.05, ExecuteScript("ov_scan_msg", OBJECT_SELF));
        return;
    }

    AssignCommand(oPC, PlaySound("as_el_cnsbeep_01"));
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectVisualEffect(VFX_DUR_HOLO_PROJECT), oT, 1.5);

    // Traits du Bestiaire : memes predicats et formules que Ov_RefreshPassives (ennemis seulement)
    int nRD; int nPhysRD; int nEnerFireImm; int nDodge;
    nRD = 0; nPhysRD = 0; nEnerFireImm = 0; nDodge = 0;
    if (GetIsEnemy(oT, oPC) && !Ov_IsPartyMember(oT))
    {
        int nPcLvl = GetHitDice(oPC);
        if (nPcLvl < 1) nPcLvl = 1;
        string sLowTag = GetStringLowerCase(GetTag(oT));
        string sHide = Ov_GetHideTag(oT);
        if (Ov_IsBoss(oT)) nRD = Ov_BestBossRD(nPcLvl);
        if (Ov_BestIsMando(oT, sLowTag, sHide)) nEnerFireImm = Ov_BestMandoImm(nPcLvl);
        else if (Ov_BestIsSoldier(oT, sLowTag, sHide)) nEnerFireImm = Ov_BestSoldierImm(nPcLvl);
        if (Ov_BestIsAssassin(oT, sLowTag, sHide)) nDodge = Ov_BestAssnDodge(nPcLvl);
        if (Ov_BestIsBeast(oT, sLowTag, sHide)) nPhysRD = Ov_BestBeastRD(nPcLvl);
    }

    // Ligne 1 : identite, PV, CA
    string sLine1 = Ov_ScanTrim(GetName(oT)) + " (Niv " + IntToString(GetHitDice(oT)) + ") - PV "
        + IntToString(GetCurrentHitPoints(oT)) + "/" + IntToString(GetMaxHitPoints(oT)) + " - CA " + IntToString(GetAC(oT));

    // Ligne 2 : esquive (% de chance de ratage des assassins sith + Esquive totale)
    string sEsq = "";
    if (nDodge > 0) sEsq = IntToString(nDodge) + " %";
    if (GetHasFeat(FEAT_EVASION, oT)) sEsq = Ov_ScanAdd(sEsq, "Esquive totale");
    if (sEsq == "") sEsq = "aucune";

    // Ligne 3 : reduction de degats (valeurs du Bestiaire + presence d'une RD d'equipement)
    string sRD = "";
    if (nRD > 0) sRD = IntToString(nRD) + "/- (tous degats)";
    if (nPhysRD > 0) sRD = Ov_ScanAdd(sRD, IntToString(nPhysRD) + "/- (physique)");
    if (Ov_ScanGearHasProp(oT, 17)) sRD = Ov_ScanAdd(sRD, "RD d'equipement (montant dans le guide)");
    if (sRD == "") sRD = "aucune";

    // Ligne 4 : resistances et immunites
    string sImm = "";
    if (nEnerFireImm > 0) sImm = "Energie/Feu " + IntToString(nEnerFireImm) + " %";
    if (Ov_ScanGearHasProp(oT, 14)) sImm = Ov_ScanAdd(sImm, "resist. d'equipement");
    sImm = Ov_ScanAdd(sImm, Ov_ScanImmunities(oT));
    if (sImm == "") sImm = "aucune";

    SetCustomToken(9010, sLine1);
    SetCustomToken(9011, "Esquive : " + sEsq);
    SetCustomToken(9012, "RD : " + sRD);
    SetCustomToken(9013, "Resist. / immunites : " + sImm);
    DelayCommand(0.05, ExecuteScript("ov_scan_msg", OBJECT_SELF));
}
'''
    compile_script("ov_scan_use", scan_code)

    # L'installateur EN pose cette variante sous le même resref ov_scan_use.
    scan_text_en = {
        "Aucune cible a portee du scanner.": "No target within scanner range.",
        " (Niv ": " (Lv. ",
        ") - PV ": ") - HP ",
        " - CA ": " - AC ",
        "Esquive totale": "Total Evasion",
        "aucune": "none",
        "/- (tous degats)": "/- (all damage)",
        "/- (physique)": "/- (physical)",
        "RD d'equipement (montant dans le guide)": "Equipment DR (see the guide)",
        "Energie/Feu ": "Energy/Fire ",
        "resist. d'equipement": "Equipment resistance",
        "Esquive : ": "Dodge: ",
        "RD : ": "DR: ",
        "Resist. / immunites : ": "Resistances / Immunities: ",
        "Esprit": "Mind-affecting",
        "Maladie": "Disease",
        "Peur": "Fear",
        "Paralysie": "Paralysis",
        "Etourdissement": "Stun",
        "Renversement": "Knockdown",
        "Attaque sournoise": "Sneak Attack",
        "Coup critique": "Critical Hits",
        "Mort": "Death",
    }
    scan_code_en = scan_code
    for french, english in scan_text_en.items():
        literal = json.dumps(french)
        if literal not in scan_code_en:
            raise ValueError(f"Scanner tactique : traduction orpheline pour {french!r}")
        scan_code_en = scan_code_en.replace(literal, json.dumps(english))
    compile_script("ov_scan_use_en", scan_code_en)

    sids: dict[str, int] = json.loads(SPELL_IDS_FILE.read_text(encoding="utf-8"))
    grant_code = """void main()
{
    if (OBJECT_SELF != GetFirstPC() || !GetIsPlayerMadeCharacter(OBJECT_SELF)) return;
    int nScan = SCAN_SPELL_ID;
    if (!GetHasSpell(nScan, OBJECT_SELF)) GrantSpell(nScan, OBJECT_SELF);
}
"""
    compile_script("ov_scan_grant", grant_code.replace("SCAN_SPELL_ID", str(sids["FORCE_POWER_TACTICAL_SCAN"])))
    (SRC_DIR / "ov_scan_grant_tsl.nss").write_text(
        grant_code.replace("SCAN_SPELL_ID", "#2DAMEMORY0#"), encoding="ascii"
    )

    # Wrapper minimal (4 lignes, zero #include) pour afficher le DisplayMessageBox :
    # - `ov_scan_msg.ncs` : compilé avec notre StrRef local (tests directs via install_to_game.py)
    # - `src/ov_scan_msg_tsl.nss` : gabarit autonome pour TSLPatcher [CompileList] (#StrRef0# dynamique
    #   sur tout dialog.tlk FR/EN/moddé, sans avoir à recompiler ov_scan_use ni embarquer ov_inc_core.nss).
    scan_msg_strref = sids["TLK_TACTICAL_SCAN_MSG"]
    msg_local = (
        "//:: ov_scan_msg - Affiche le pop-up du Scanner tactique (StrRef local)\n"
        "void main()\n"
        "{\n"
        f"    DisplayMessageBox({scan_msg_strref});\n"
        "}\n"
    )
    compile_script("ov_scan_msg", msg_local)
    msg_tsl = (
        "//:: ov_scan_msg - Gabarit TSLPatcher [CompileList] (StrRef dynamique dialog.tlk)\n"
        "void main()\n"
        "{\n"
        "    DisplayMessageBox(#StrRef0#);\n"
        "}\n"
    )
    (SRC_DIR / "ov_scan_msg_tsl.nss").write_text(msg_tsl, encoding="latin1")


def build_smoke_grenade_script() -> None:
    """Compile `ov_smoke_use.ncs` — impactscript de `ov_smoke_gren.uti` (Capsule fumigène tactique, Option B) :
      - Cooldown 30 s par personnage (OV_BOOL_SMOKE_CD = LocalBoolean 25) avec remboursement si relance trop tôt.
      - EffectInvisibility(INVISIBILITY_TYPE_NORMAL) 6 s + ClearAllActions sur les assaillants (15 m) + VFX fumée.
      - Aucun CancelCombat (préserve les scripts de boss).
      - Option B : si ceinture furtive (base_item == 88) OU Spectre de la Force (156..158) -> Ov_ApplyStealthAmbush(oU).
    """
    code = r'''#include "ov_inc_core"

void main()
{
    object oU = OBJECT_SELF;
    if (!GetIsObjectValid(oU) || GetIsDead(oU)) return;

    // Cooldown 30 s par personnage : rembourse la capsule si encore en recharge
    if (GetLocalBoolean(oU, OV_BOOL_SMOKE_CD))
    {
        CreateItemOnObject("ov_smoke_gren", oU, 1, TRUE);
        AssignCommand(oU, PlaySound("gui_error"));
        SendMessageToPC(GetFirstPC(), "Capsule fumigene tactique en recharge (30 s).");
        return;
    }

    SetLocalBoolean(oU, OV_BOOL_SMOKE_CD, TRUE);
    AssignCommand(oU, DelayCommand(30.0, Ov_ClearSmokeCD(oU)));

    // VFX nuage de fumee + son
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_FNF_GRENADE_POISON), oU);
    AssignCommand(oU, PlaySound("cb_gr_stun"));

    // Invisibilite normale 6 s (rompt l'aggro, declenche l'Attaque sournoise native, se dissipe au 1er coup)
    effect eInv = EffectLinkEffects(
        EffectInvisibility(INVISIBILITY_TYPE_NORMAL),
        EffectVisualEffect(VFX_DUR_INVISIBILITY)
    );
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eInv, oU, 6.0);

    // Force les ennemis ciblant oU a reevaluer leur cible (sans CancelCombat pour ne pas casser les boss)
    location lU = GetLocation(oU);
    object oE = GetFirstObjectInShape(SHAPE_SPHERE, 15.0, lU, FALSE, OBJECT_TYPE_CREATURE);
    while (GetIsObjectValid(oE))
    {
        if (GetIsEnemy(oE, oU) && !GetIsDead(oE))
        {
            if (GetAttackTarget(oE) == oU || GetAttemptedAttackTarget() == oU)
            {
                AssignCommand(oE, ClearAllActions());
            }
        }
        oE = GetNextObjectInShape(SHAPE_SPHERE, 15.0, lU, FALSE, OBJECT_TYPE_CREATURE);
    }

    // Option B (builds furtivite) : generateur de furtivite (Stealth_Unit = 88) OU Spectre de la Force I-III (156..158)
    object oBelt = GetItemInSlot(INVENTORY_SLOT_BELT, oU);
    int bStealthBuild = (GetIsObjectValid(oBelt) && GetBaseItemType(oBelt) == 88)
                     || GetHasSpell(156, oU) || GetHasSpell(157, oU) || GetHasSpell(158, oU);
    if (bStealthBuild)
    {
        Ov_ApplyStealthAmbush(oU);
    }
}
'''
    compile_script("ov_smoke_use", code)


def build_utility_r2_scripts() -> None:
    """Compile les 3 scripts d'objets infinis R2 (Infiltrateur II, Sapeur II, Émissaire II) :
      - `ov_u_shield.ncs` : Cellule déflectrice portable (cd 60 s, dur 24 s, 10 + 3*Niv/2 Énergie)
      - `ov_u_gren.ncs`   : Grenade tactique rechargeable (cd 45 s, 4m/6m, (Niv/2)d4 Perf, Réf 10+Niv+INT, -2 Réf 6s)
      - `ov_u_stim.ncs`   : Injecteur de terrain (cd 60 s, dur 24 s, +(1+Niv/10) aux 6 caracs, 0 soin)"""
    shield_code = '''//:: ov_u_shield - Cellule deflectrice portable (Infiltrateur II, cd 60s, dur 24s)
#include "ov_inc_core"

void main()
{
    object oU = OBJECT_SELF;
    if (!GetIsObjectValid(oU) || GetIsDead(oU)) return;
    AssignCommand(oU, DelayCommand(0.2, Ov_EnsureUtilItem(oU, "ov_u_shield")));

    if (!GetHasFeat(OV_INFIL_2, oU))
    {
        AssignCommand(oU, PlaySound("gui_error"));
        SendMessageToPC(GetFirstPC(), "Infiltrateur II requis pour utiliser la Cellule deflectrice portable.");
        return;
    }
    if (GetLocalBoolean(oU, OV_BOOL_INFIL_CD))
    {
        AssignCommand(oU, PlaySound("gui_error"));
        SendMessageToPC(GetFirstPC(), "Cellule deflectrice portable en recharge (60 s).");
        return;
    }

    SetLocalBoolean(oU, OV_BOOL_INFIL_CD, TRUE);
    AssignCommand(oU, DelayCommand(60.0, Ov_ClearUtilCD(oU, OV_BOOL_INFIL_CD)));

    int nLvl = GetHitDice(oU);
    if (nLvl < 1) nLvl = 1;
    int nAbs = 10 + (3 * nLvl) / 2;

    effect eSh = EffectLinkEffects(
        EffectDamageResistance(DAMAGE_TYPE_BLASTER, nAbs, nAbs),
        EffectLinkEffects(
            EffectDamageResistance(DAMAGE_TYPE_ELECTRICAL, nAbs, nAbs),
            EffectLinkEffects(
                EffectDamageResistance(DAMAGE_TYPE_FIRE, nAbs, nAbs),
                EffectDamageResistance(DAMAGE_TYPE_ION, nAbs, nAbs)
            )
        )
    );
    eSh = EffectLinkEffects(eSh, EffectVisualEffect(1019));
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSh, oU, 24.0);
    AssignCommand(oU, PlaySound("as_el_shield_01"));
}
'''
    compile_script("ov_u_shield", shield_code)

    gren_code = '''//:: ov_u_gren - Grenade tactique rechargeable (Sapeur II, cd 45s, 4m/6m, (Niv/2)d4 Perf, -2 Ref 6s)
#include "ov_inc_core"

void main()
{
    object oU = OBJECT_SELF;
    if (!GetIsObjectValid(oU) || GetIsDead(oU)) return;
    AssignCommand(oU, DelayCommand(0.2, Ov_EnsureUtilItem(oU, "ov_u_gren")));

    if (!GetHasFeat(OV_SAPPER_2, oU))
    {
        AssignCommand(oU, PlaySound("gui_error"));
        SendMessageToPC(GetFirstPC(), "Sapeur II requis pour utiliser la Grenade tactique rechargeable.");
        return;
    }
    if (GetLocalBoolean(oU, OV_BOOL_SAPPER_CD))
    {
        AssignCommand(oU, PlaySound("gui_error"));
        SendMessageToPC(GetFirstPC(), "Grenade tactique rechargeable en recharge (45 s).");
        return;
    }

    SetLocalBoolean(oU, OV_BOOL_SAPPER_CD, TRUE);
    AssignCommand(oU, DelayCommand(45.0, Ov_ClearUtilCD(oU, OV_BOOL_SAPPER_CD)));

    int nLvl = GetHitDice(oU);
    if (nLvl < 1) nLvl = 1;
    int nTree = Ov_GetActiveCaracTree(oU);
    int bGand1 = (nTree == 4 && GetHasFeat(OV_GAN_1, oU));
    int bGand3 = (nTree == 4 && GetHasFeat(OV_GAN_3, oU));
    int bUnb2  = GetHasFeat(OV_UNB_2, oU);
    int nDemo  = GetSkillRank(SKILL_DEMOLITIONS, oU);
    if (nDemo < 0) nDemo = 0;

    float fRad = bGand3 ? 6.0 : 4.0;
    int nDC = 10 + nLvl + GetAbilityModifier(ABILITY_INTELLIGENCE, oU);
    int nDice = nLvl / 2;
    if (nDice < 1) nDice = 1;

    location lLoc = GetSpellTargetLocation();
    ApplyEffectAtLocation(DURATION_TYPE_INSTANT, EffectVisualEffect(VFX_FNF_GRENADE_FRAGMENTATION), lLoc);
    AssignCommand(oU, PlaySound("cb_gr_frag"));

    object oT = GetFirstObjectInShape(SHAPE_SPHERE, fRad, lLoc, TRUE, OBJECT_TYPE_CREATURE);
    while (GetIsObjectValid(oT))
    {
        if (GetIsEnemy(oT, oU) && !GetIsDead(oT))
        {
            SignalEvent(oT, EventSpellCastAt(oU, GetSpellId(), TRUE));
            int nDmg = d4(nDice);
            if (bGand1 && nDemo > 0) nDmg = nDmg + (nDmg * nDemo * 5) / 100;
            if (bUnb2) nDmg = (nDmg * 125) / 100;

            int bSaved = ReflexSave(oT, nDC, SAVING_THROW_TYPE_NONE, oU);
            int bEva = (!bGand3 && GetHasFeat(FEAT_EVASION, oT));
            if (bSaved)
            {
                nDmg = bEva ? 0 : (nDmg / 2);
                Ov_CheckMatukaiPunish(oT, oU);
            }
            else
            {
                if (bEva) nDmg = nDmg / 2;
                ApplyEffectToObject(DURATION_TYPE_TEMPORARY, EffectSavingThrowDecrease(SAVING_THROW_REFLEX, 2), oT, 6.0);
            }
            if (nDmg > 0)
            {
                ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDmg, DAMAGE_TYPE_PIERCING), oT);
            }
        }
        oT = GetNextObjectInShape(SHAPE_SPHERE, fRad, lLoc, TRUE, OBJECT_TYPE_CREATURE);
    }
}
'''
    compile_script("ov_u_gren", gren_code)

    stim_code = '''//:: ov_u_stim - Injecteur de terrain (Emissaire II, cd 60s, dur 24s, +(1+Niv/10) 6 caracs, 0 soin)
#include "ov_inc_core"

void main()
{
    object oU = OBJECT_SELF;
    if (!GetIsObjectValid(oU) || GetIsDead(oU)) return;
    AssignCommand(oU, DelayCommand(0.2, Ov_EnsureUtilItem(oU, "ov_u_stim")));

    if (!GetHasFeat(OV_EMISS_2, oU))
    {
        AssignCommand(oU, PlaySound("gui_error"));
        SendMessageToPC(GetFirstPC(), "Emissaire II requis pour utiliser l'Injecteur de terrain.");
        return;
    }
    if (GetLocalBoolean(oU, OV_BOOL_EMISS_CD))
    {
        AssignCommand(oU, PlaySound("gui_error"));
        SendMessageToPC(GetFirstPC(), "Injecteur de terrain en recharge (60 s).");
        return;
    }

    SetLocalBoolean(oU, OV_BOOL_EMISS_CD, TRUE);
    AssignCommand(oU, DelayCommand(60.0, Ov_ClearUtilCD(oU, OV_BOOL_EMISS_CD)));

    int nLvl = GetHitDice(oU);
    if (nLvl < 1) nLvl = 1;
    int nBon = 1 + (nLvl / 10);

    effect eSt = EffectLinkEffects(
        EffectAbilityIncrease(ABILITY_STRENGTH, nBon),
        EffectLinkEffects(
            EffectAbilityIncrease(ABILITY_DEXTERITY, nBon),
            EffectLinkEffects(
                EffectAbilityIncrease(ABILITY_CONSTITUTION, nBon),
                EffectLinkEffects(
                    EffectAbilityIncrease(ABILITY_INTELLIGENCE, nBon),
                    EffectLinkEffects(
                        EffectAbilityIncrease(ABILITY_WISDOM, nBon),
                        EffectAbilityIncrease(ABILITY_CHARISMA, nBon)
                    )
                )
            )
        )
    );
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectVisualEffect(1014), oU);
    ApplyEffectToObject(DURATION_TYPE_TEMPORARY, eSt, oU, 24.0);
    AssignCommand(oU, PlaySound("gui_actuse"));
}
'''
    compile_script("ov_u_stim", stim_code)


def build_critical_feedback(sids: dict[str, int]) -> None:
    messages = (
        ("ov_crit_msg", "TLK_CRIT_HIT", "[D20-Overhaul] Critical hit!"),
        ("ov_crit_fail", "TLK_CRIT_FAILED", "[D20-Overhaul] Critical confirmation failed."),
    )
    for index, (name, key, fallback) in enumerate(messages):
        body = (
            "void main() {\n"
            "    string sMessage = GetStringByStrRef(CRIT_STRREF);\n"
            "    if (GetStringLeft(sMessage, 14) != \"[D20-Overhaul]\")\n"
            f"        sMessage = \"{fallback}\";\n"
            "    SendMessageToPC(OBJECT_SELF, sMessage);\n"
            "}\n"
        )
        compile_script(name, body.replace("CRIT_STRREF", str(sids[key])))
        (SRC_DIR / f"{name}_tsl.nss").write_text(
            body.replace("CRIT_STRREF", f"#StrRef{index}#"), encoding="latin1"
        )


def build_ataru_scripts(sids: dict[str, int]) -> None:
    """Compile ov_ataru_use et les 5 scripts vanilla d'apprentissage/dialogue pour OV_FORM_SABER_IV_ATARU."""
    ataru_id = sids["OV_FORM_SABER_IV_ATARU"]
    compile_script(
        "ov_ataru_use",
        '#include "ov_inc_core"\n'
        "void main() {\n"
        "    SetCurrentForm(OBJECT_SELF, OV_FORM_ATARU);\n"
        "    Ov_RefreshPassives(OBJECT_SELF);\n"
        "    Ov_AtaruSync();\n"
        "}\n",
    )
    for name in ("a_give_form", "a_set_form", "c_chkform_next"):
        src = (REF_SCRIPTS / f"{name}.nss").read_text(encoding="latin1")
        updated = re.sub(r"\b261\b", str(ataru_id), src)
        assert updated != src, f"261 not replaced in {name}.nss"
        compile_script(name, updated)
    # c_chkform et c_pc_form acceptent 261 ou ataru_id (compatibilite sauvegardes avant migration)
    chk = (REF_SCRIPTS / "c_chkform.nss").read_text(encoding="latin1")
    chk = chk.replace(
        "return (GetSpellAcquired(nFormToCheck, GetFirstPC()));",
        f"if (nFormToCheck == 261) return (GetSpellAcquired({ataru_id}, GetFirstPC()) || GetSpellAcquired(261, GetFirstPC()));\n"
        "return (GetSpellAcquired(nFormToCheck, GetFirstPC()));",
        1,
    )
    compile_script("c_chkform", chk)
    pcf = (REF_SCRIPTS / "c_pc_form.nss").read_text(encoding="latin1")
    pcf = pcf.replace(
        "if ( GetSpellAcquired ( 261, GetFirstPC () ) ) return TRUE;",
        f"if ( GetSpellAcquired ( {ataru_id}, GetFirstPC () ) || GetSpellAcquired ( 261, GetFirstPC () ) ) return TRUE;",
        1,
    )
    compile_script("c_pc_form", pcf)


def main() -> None:
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    OVR_DIR.mkdir(parents=True, exist_ok=True)
    fids: dict[str, int] = json.loads(FEAT_IDS_FILE.read_text(encoding="utf-8"))
    sids: dict[str, int] = json.loads(SPELL_IDS_FILE.read_text(encoding="utf-8"))
    print(f"=== Build Jalon 3 (NWScript .nss -> .ncs) -> {OVR_DIR} ===")
    build_droid_scripts(compile_script, SRC_DIR, sids["OV_TURRET_BOLT"])
    build_ov_inc_core(fids, sids)
    build_force_powers(fids, sids)
    build_wrappers()
    build_support_scripts()
    build_personal_crystal_script()
    build_gamorrean_swap_scripts(fids)
    build_scan_script()
    build_critical_feedback(sids)
    build_ataru_scripts(sids)
    build_smoke_grenade_script()
    build_utility_r2_scripts()
    print("=== Jalon 3 BUILD OK (tous les scripts compiles sans erreur) ===")


if __name__ == "__main__":
    main()
