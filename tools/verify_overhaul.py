"""Comprehensive verification suite for Passes 1, 2, and 3 of KotOR 2 D20 Overhaul."""
import configparser
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from pykotor.common.language import Gender, Language
from pykotor.resource.formats.gff import read_gff
from pykotor.resource.formats.ncs import read_ncs
from pykotor.resource.generics.dlg import read_dlg
from pykotor.resource.formats.tlk import read_tlk
from pykotor.resource.formats.tpc import read_tpc
from pykotor.resource.formats.twoda import read_2da
from pykotor.resource.generics.utc import read_utc
from pykotor.resource.generics.uti import read_uti

from paths import BASE_TLK, CSV_UPGRADES, INSTALLER_DIR, OUT_MOD as MOD, OVR_DIR as OVR, ROOT

SRC = MOD / "src"
TSL = INSTALLER_DIR / "tslpatchdata"

errors: list[str] = []
passed: list[str] = []

def check(cond: bool, msg: str) -> None:
    if cond:
        passed.append(msg)
    else:
        errors.append(msg)

fids = json.loads((MOD / "feat_ids.json").read_text(encoding="utf-8"))
sids = json.loads((MOD / "spell_ids.json").read_text(encoding="utf-8"))
tlk = read_tlk(MOD / "dialog.tlk")
critical_profiles = json.loads((MOD / "critical_profiles.json").read_text(encoding="utf-8"))
critical_layout = json.loads((MOD / "critical_properties.json").read_text(encoding="utf-8"))
critical_first = critical_layout["first_property"]
critical_stride = len(critical_layout["costs"])
critical_limit = critical_first + critical_stride * critical_layout["groups"]

# =========================================================================
# PASS 1 CHECKS
# =========================================================================
sp = read_2da(OVR / "spells.2da")
sp_by_lbl = {sp.get_row(i).get_string("label"): i for i in range(len(sp))}

# 1.1 Previously missed 17+6 spells synced cleanly
expected_spells = [
    ("FORCE_POWER_DROID_STUN", "0x0000", "10"),
    ("FORCE_POWER_DROID_DISABLE", "0x0000", "20"),
    ("FORCE_POWER_DROID_DESTROY", "0x0000", "35"),
    ("FORCE_POWER_LIGHTNING", "0x0030", "30"),
    ("FORCE_POWER_SPEED_BURST", "0x003c", "15"),
    ("FORCE_POWER_KNIGHT_SPEED", "0x003c", "30"),
    ("FORCE_POWER_SPEED_MASTERY", "0x003c", "45"),
    ("FORCE_POWER_MASS_STASIS", "0x0000", "50"),
    ("FORCE_POWER_RESIST_ENERGY_1", "0x0030", "15"),
    ("FORCE_POWER_RESIST_ENERGY_2", "0x0030", "25"),
    ("FORCE_POWER_MASTER_ENERGY_RESISTANCE", "0x0030", "35"),
    ("FORCE_POWER_RESIST_FORCE", "0x0000", "20"),
    ("FORCE_POWER_SUPRESS_FORCE", "0x003c", "20"),
    ("FORCE_POWER_BATTLE_MEDITATION_PC", "0x0000", "20"),
    ("FORCE_POWER_IMPROVED_BATTLE_MEDITATION_PC", "0x0000", "35"),
    ("FORCE_POWER_MASTER_BATTLE_MEDITATION_PC", "0x0000", "50"),
    ("FORCE_POWER_FORCE_CAMOUFLAGE", "0x0030", "0"),
    ("FORCE_POWER_IMPROVED_FORCE_CAMOUFLAGE", "0x0030", "0"),
    ("FORCE_POWER_MASTER_FORCE_CAMOUFLAGE", "0x0030", "0"),
    ("FORCE_POWER_MIND_TRICK", "0x0030", "15"),
    ("FORCE_POWER_CONFUSION", "0x0030", "35"),
    ("FORCE_POWER_DOMINATE", "0x0000", "0"),
    ("FORCE_POWER_FORCE_BODY", "0x0000", "0"),
    ("FORCE_POWER_FORCE_REPULSION", "0x0000", "0"),
    ("FORCE_POWER_FORCE_REDIRECTION", "0x0000", "0"),
    ("FORCE_POWER_BATTLE_PRECOGNITION", "0x0000", "0"),
    ("FORCE_POWER_PRECOGNITION", "0x0000", "0"),
    ("FORCE_POWER_DEATH_FIELD", "0x003f", "40"),
    ("FORCE_POWER_DEATH_FEAST", "0x003f", "55"),
    ("FORCE_POWER_FORCE_SCAR_I", "0x0000", "20"),
    ("FORCE_POWER_FORCE_SCAR_II", "0x0000", "30"),
    ("FORCE_POWER_FORCE_SCAR_III", "0x0000", "40"),
]
for lbl, exp_mask, exp_fp in expected_spells:
    r = sp.get_row(sp_by_lbl[lbl])
    check(r.get_string("forbiditemmask") == exp_mask and r.get_string("forcepoints") == exp_fp,
          f"spells.2da {lbl}: mask={r.get_string('forbiditemmask')}({exp_mask}) fp={r.get_string('forcepoints')}({exp_fp})")

# Enlightenment instant cast
r_enl = sp.get_row(180)
check(r_enl.get_string("conjtime") == "0" and r_enl.get_string("casttime") == "0",
      f"FORCE_ENLIGHTENMENT instant cast: conj={r_enl.get_string('conjtime')} cast={r_enl.get_string('casttime')}")

# Prestige names renamed in TLK & ranks IV-VI masked
for lbl, exp_nm in [
    ("FORCE_POWER_INSPIRE_FOLLOWERS_I", "Écho des Liens I"),
    ("FORCE_POWER_CRUSH_OPPOSITION_I", "Déchirure de la Force I"),
    ("FORCE_POWER_FURY", "Stigmate de Force I"),
    ("FORCE_POWER_FORCE_CAMOUFLAGE", "Spectre de la Force I"),
    ("FORCE_POWER_FORCE_SCAR_I", "Cicatrice de Force I"),
    ("FORCE_POWER_DEATH_FEAST", "Festin de mort"),
]:
    nm_ref = int(sp.get_row(sp_by_lbl[lbl]).get_string("name"))
    check(tlk.get(nm_ref).text == exp_nm, f"TLK rename {lbl} = {tlk.get(nm_ref).text!r}")
for dead_r in (147, 148, 149, 170, 171, 172):
    r = sp.get_row(dead_r)
    check(r.get_string("sithlord") == "-1" and r.get_string("jedimaster") == "-1" and r.get_string("prerequisites") == "",
          f"spells.2da row {dead_r} (rank IV-VI) masked")

# 1.2 classpowergain + featgain : BUG-004 (lv1=0 sur jgd/jsn/jcn, totaux 12/16/24 sur 2..30) & BUG-005 (0 niveau vide 2..30)
pg = read_2da(OVR / "classpowergain.2da")
fg_2da = read_2da(OVR / "featgain.2da")
for pcol, fcol, exp15, exp30 in (("jgd", "jgd_reg", 6, 12), ("jsn", "jsn_reg", 8, 16), ("jcn", "jcn_reg", 12, 24)):
    pvals = [int(pg.get_row(i).get_string(pcol)) for i in range(30)]
    fvals = [int(fg_2da.get_row(i).get_string(fcol)) for i in range(30)]
    empty = [i + 1 for i in range(1, 30) if pvals[i] + fvals[i] < 1]
    check(pvals[0] == 0 and sum(pvals[:15]) == exp15 and sum(pvals[:30]) == exp30 and not empty,
          f"classpowergain/featgain {pcol}: lv1={pvals[0]}(0), lv15={sum(pvals[:15])}({exp15}), lv30={sum(pvals[:30])}({exp30}), empty_2_30={empty}")

# 1.3 itemcreate.2da & itemcreatemira.2da + 2 missing weapon UTIs
ic = read_2da(OVR / "itemcreate.2da")
ic_map = {ic.get_row(i).get_string("label").lower(): ic.get_row(i) for i in range(len(ic))}
check("w_rocket_01" not in ic_map, "itemcreate.2da excludes Mira rockets")
for wrr, exp_sk in [("w_melee_01", "2"), ("w_melee_ww_base", "6"), ("w_brifle_hr_base", "8"), ("w_blaste_01", "2")]:
    check(wrr in ic_map and ic_map[wrr].get_string("group") == "4" and ic_map[wrr].get_string("skill") == exp_sk,
          f"itemcreate.2da {wrr}: grp={ic_map[wrr].get_string('group')} sk={ic_map[wrr].get_string('skill')}")
check((OVR / "w_melee_ww_base.uti").exists() and (OVR / "w_brifle_hr_base.uti").exists(),
      "2 missing craftable weapon UTIs generated")
icm = read_2da(OVR / "itemcreatemira.2da")
icm_map = {icm.get_row(i).get_string("label").lower(): icm.get_row(i) for i in range(len(icm))}
for rrr, exp_lv in [("w_rocket_01", "0"), ("w_rocket_02", "10"), ("w_rocket_03", "15"), ("w_rocket_04", "20"), ("w_rocket_05", "20")]:
    check(rrr in icm_map and icm_map[rrr].get_string("level") == exp_lv,
          f"itemcreatemira.2da {rrr}: level={icm_map[rrr].get_string('level')}({exp_lv})")

# 1.4 Enemy hides (continuous Niv. PJ scaling in ov_inc_core.nss; hides carry fixed Fear imm on beasts m/l & serve as family markers)
for hrr in ("ov_hide_sith_l1", "ov_hide_sith_l2", "ov_hide_sith_l3", "ov_hide_mando_m", "ov_hide_mando_l", "ov_hide_soldier", "ov_hide_beast_s", "ov_hide_assn"):
    u = read_uti(OVR / f"{hrr}.uti")
    check(len(u.properties) == 0, f"{hrr}: clean marker hide (scaling in runtime, 0 static props)")
for hrr in ("ov_hide_beast_m", "ov_hide_beast_l"):
    u = read_uti(OVR / f"{hrr}.uti")
    imm_subs = [p.subtype for p in u.properties if p.property_name == 24]
    has_regen = any(p.property_name == 35 for p in u.properties)
    check(imm_subs == [5] and not has_regen and len(u.properties) == 1, f"{hrr}: Fear immunity only (RD phys scaled in runtime)")

# 1.5 Items fixed (e_imp4_08 + 5 saber deflect penalties + Hold_Out_Blaster Massive Crits)
u_imp = read_uti(OVR / "e_imp4_08.uti")
ab_vals = sorted((p.subtype, p.cost_value) for p in u_imp.properties if p.property_name == 0)
check(ab_vals == [(i, 1) for i in range(6)], f"e_imp4_08 stats = {ab_vals}")

for srr, exp_pen in [("u_l_emit_04", 1), ("u_l_emit_08", 1), ("u_l_lens_03", 2), ("u_l_lens_08", 2), ("u_l_lens_13", 3)]:
    u = read_uti(OVR / f"{srr}.uti")
    pens = [(p.cost_table, p.cost_value) for p in u.properties if p.property_name == 56]
    check(pens == [(21, exp_pen)], f"{srr} deflect penalty = {pens} (expected [(21, {exp_pen})])")

for hrr, min_cv in [("w_blaste_03", 8), ("w_blaste_07", 8), ("g_w_hldoblstr002", 8), ("w_blaste_27", 10)]:
    u = read_uti(OVR / f"{hrr}.uti")
    mcs = [p.cost_value for p in u.properties if critical_first <= p.property_name < critical_limit]
    check(bool(mcs) and max(mcs) >= min_cv, f"{hrr} Massive Criticals cv={mcs} (>={min_cv})")

# =========================================================================
# PASS 2 CHECKS
# =========================================================================
ft = read_2da(OVR / "feat.2da")
ft_by_lbl = {ft.get_row(i).get_string("label"): i for i in range(len(ft))}

# Evasion selectable JWA/SAS/JSN(Visas) at Lv 15; its prerequisite sits in prereqfeat2, never prereqfeat1 (see R1 note below)
r_ev = ft.get_row(125)
check(r_ev.get_string("jwa_list") == "1" and r_ev.get_string("sas_list") == "1" and r_ev.get_string("jsn_list") == "1"
      and r_ev.get_string("mincharlevel") == "15"
      and r_ev.get_string("prereqfeat2") == str(fids["MOD_PRESTIGE_HYBRID"]) and r_ev.get_string("prereqfeat1") == "",
      "FEAT_EVASION configured for JWA/SAS/Visas Lv15 (prereq MOD_PRESTIGE_HYBRID in prereqfeat2)")

# Unbound Force auto-granted 1/5/9
for i, lvl in enumerate(("1", "5", "9"), 1):
    r = ft.get_row(fids[f"MOD_UNBOUND_FORCE_{i}"])
    check(r.get_string("jwa_list") == "4" and r.get_string("jwa_granted") == lvl,
          f"MOD_UNBOUND_FORCE_{i}: auto-granted jwa_granted={r.get_string('jwa_granted')}")

# R1 prereqs (armor & weapon proficiencies) live in prereqfeat2, NEVER in prereqfeat1: the KotOR 2 level-up GUI
# uses prereqfeat1 to group the ranks of a feat on a single line (vanilla convention: SUPER_WEAPON_FOCUS_LIGHTSABER_I,
# PRECISE_SHOT_IV), so an external prerequisite there conflicts with the vanilla GUI (commit 40416c6).
r1_prereq = {
    "MOD_ARMOR_LIGHT_1": "5",   # ARMOUR_PROF_LIGHT
    "MOD_ARMOR_MED_1": "6",     # ARMOUR_PROF_MEDIUM
    "MOD_ARMOR_HEAVY_1": "4",   # ARMOUR_PROF_HEAVY
    "MOD_SPEC_BLUNT_1": "44",   # WEAPON_PROF_MELEE_WEAPONS
    "MOD_SPEC_PRIM_1": "44",    # WEAPON_PROF_MELEE_WEAPONS
    "MOD_SPEC_VIBRO_1": "44",   # WEAPON_PROF_MELEE_WEAPONS
    "MOD_SPEC_LASER_1": "43",   # WEAPON_PROF_LIGHTSABER
}
for lbl, exp in r1_prereq.items():
    r = ft.get_row(fids[lbl])
    check(r.get_string("prereqfeat2") == exp and r.get_string("prereqfeat1") == "",
          f"{lbl} prereqfeat2={r.get_string('prereqfeat2')}({exp}), prereqfeat1={r.get_string('prereqfeat1')!r} (must stay empty)")

# Droid/Laser gating
check(ft.get_row(fids["MOD_SPEC_ASSAULT_1"]).get_string("orreqfeat0") == "39"
      and ft.get_row(fids["MOD_SPEC_ASSAULT_1"]).get_string("orreqfeat1") == "40", "MOD_SPEC_ASSAULT_1 orreq 39|40")

r_las3 = ft.get_row(fids["MOD_SPEC_LASER_3"])
check(r_las3.get_string("jwm_list") == "1" and r_las3.get_string("sma_list") == "1"
      and r_las3.get_string("sol_list") == "4" and r_las3.get_string("drc_list") == "4",
      "MOD_SPEC_LASER_3 restricted strictly to JWM/SMA")
r_vib3 = ft.get_row(fids["MOD_SPEC_VIBRO_3"])
check(r_vib3.get_string("drc_list") == "4" and r_vib3.get_string("drx_list") == "4", "Melee R3 blocks droids")
r_ass3 = ft.get_row(fids["MOD_SPEC_ASSAULT_3"])
check(r_ass3.get_string("drc_list") == "1" and r_ass3.get_string("drx_list") == "4", "Ranged R3 allows drc, blocks drx")

# forceshields.2da (Variante C3 : x1 / x1.25 / x1.5 / x1.875 / x2 / x2.5)
fs = read_2da(OVR / "forceshields.2da")
check(len(fs) == 126 and fs.get_row(6).get_string("amount") == "40"
      and fs.get_row(27).get_string("amount") == "50"
      and fs.get_row(48).get_string("amount") == "60"
      and fs.get_row(69).get_string("amount") == "75"
      and fs.get_row(90).get_string("amount") == "80"
      and fs.get_row(111).get_string("amount") == "100",
      f"forceshields.2da 126 rows with exact C3 x1/x1.25/x1.5/x1.875/x2/x2.5 amounts")

# baseitems.2da — Variante C3 (CA / Plafond DEX)
bi_c3 = read_2da(OVR / "baseitems.2da")
c3_armor_expected = {38: ("5", "10"), 102: ("5", "10"), 39: ("6", "8"), 98: ("6", "8"),
                     40: ("7", "5"), 41: ("8", "4"), 42: ("10", "1"), 43: ("11", "0")}
c3_armor_ok = all(
    bi_c3.get_row(bi_id).get_string("baseac") == ac and bi_c3.get_row(bi_id).get_string("dexbonus") == dx
    for bi_id, (ac, dx) in c3_armor_expected.items()
)
check(c3_armor_ok, "baseitems.2da C3 armor AC / max DEX grid (38/102: 5/+10, 39/98: 6/+8, 40: 7/+5, 41: 8/+4, 42: 10/+1, 43: 11/+0)")

# =========================================================================
# PASS 3 & SCRIPTS CHECKS
# =========================================================================
expected_ncs = [
    "k_sp1_generic.ncs", "k_hen_heartbt01.ncs", "k_def_heartbt01.ncs",
    "k_hen_damage01.ncs", "k_def_damage01.ncs", "k_hen_attacked01.ncs",
    "k_def_attacked01.ncs", "k_def_death01.ncs", "k_sup_bands.ncs",
    "ov_crit_msg.ncs", "ov_crit_fail.ncs",
    "k_sup_healing.ncs", "k_trp_generic.ncs", "k_sup_grenade.ncs",
    "a_addcombatpre.ncs", "a_q_cryst_change.ncs",
    "ov_gam_use.ncs", "ov_gam_end.ncs", "ov_gam_c_can.ncs", "ov_gam_a_upgr.ncs", "ov_gam_a_swap.ncs", "ov_gam_a_ref.ncs",
]
for ncs in expected_ncs:
    check((OVR / ncs).exists() and (OVR / ncs).stat().st_size >= 80, f"Compiled {ncs}")

core_txt = (SRC / "ov_inc_core.nss").read_text(encoding="latin1")
pow_txt = (SRC / "ov_inc_powers.nss").read_text(encoding="latin1")
sp1_txt = (SRC / "k_sp1_generic.nss").read_text(encoding="latin1")
gr_txt = (SRC / "k_sup_grenade.nss").read_text(encoding="latin1")

passives_src = core_txt.partition("void Ov_RefreshPassives(object oTarget)\n{")[2].partition("\n}")[0]
check(
    re.search(
        r"if \(GetIsObjectValid\(oRight\) && GetIsObjectValid\(oLeft\)\)\s*\{\s*(?://[^\n]*\n\s*)?"
        r"nAmbidexterityRank = Ov_GetAmbidexterityRank\(oTarget\);\s*"
        r"nTotalAC \+= 2 \* nAmbidexterityRank;",
        passives_src,
    ) is not None
    and all(line in passives_src for line in (
        "EffectAttackIncrease(Ov_GetAmbidexterityHandBonus(nAmbidexterityRank, FALSE), ATTACK_BONUS_ONHAND)",
        "EffectAttackIncrease(Ov_GetAmbidexterityHandBonus(nAmbidexterityRank, TRUE), ATTACK_BONUS_OFFHAND)",
        "EffectAttackIncrease(nTotalAtk)", "nTotalAtk = Ov_GetPassiveAttackBonus(",
    ))
    and "return bOffHand ? 2 * (nRank + 1) : 2 * (nRank - 1);" in core_txt
    and "if (nTree == 2 && !bRanged && nDex > nStr) nAttack += nDex - nStr;" in core_txt,
    "BUG-011a: Ambidexterity I-III grant 0/4, 2/6 and 4/8 attack by hand and retain shared attack and AC bonuses",
)

hen_damage_src = (SRC / "k_hen_damage01.nss").read_text(encoding="latin1")
hen_damage_ncs = OVR / "k_hen_damage01.ncs"
check(
    re.search(
        r'if \(GetModuleName\(\) == "003EBO"\s+&& OBJECT_SELF == GetObjectByTag\("VisasMarr"\)'
        r'\s+&& GetCurrentHitPoints\(OBJECT_SELF\) <= 1\)\s*\{\s*'
        r'SetGlobalNumber\("003_Visas_Trn_Won", 1\);\s*'
        r'ExecuteScript\("k_trainend", GetArea\(GetFirstPC\(\)\), 200\);\s*return;\s*\}\s*'
        r'Ov_OnDamageHook\(OBJECT_SELF\);\s*'
        r'ExecuteScript\("k_ai_master", OBJECT_SELF, KOTOR_HENCH_EVENT_ON_DAMAGE\);',
        hen_damage_src,
    ) is not None
    and hen_damage_ncs.is_file()
    and {"003EBO", "VisasMarr", "003_Visas_Trn_Won", "k_trainend", "k_ai_master"} <= {
        op.args[0] for op in read_ncs(hen_damage_ncs).instructions if op.ins_type.name == "CONSTS"
    },
    "Visas 003EBO: compiled training victory at 1 HP and standard damage/AI path for all other cases",
)

check("LocalNumber(oAtk, 29)" not in core_txt and ", 29)" not in core_txt, "No invalid LocalNumber 29 in ov_inc_core")
check("Ov_PartyTick6s" in core_txt and "GetTimeSecond()" in core_txt and "SetLocalNumber(oPC, 16, nSlot)" in core_txt, "1x/6s clock-based party tick gate active (save/load safe)")
check("Ov_HasPersonalCrystal" in core_txt and "GetItemHasItemProperty(oR, 62)" in core_txt, "Personal crystal checks prop 62 mounted")
check("Ov_IsRobeOnlyPower" not in sp1_txt, "Broken Ov_IsRobeOnlyPower removed from k_sp1_generic")
check("(nSpell == FORCE_POWER_RESIST_POISON_DISEASE_SONIC) ? 2 : ((nSpell == FORCE_POWER_RESIST_COLD_HEAT_ENERGY) ? 4 : 6)" in pow_txt
      and "(nSpell == FORCE_POWER_FORCE_BARRIER) ? 2 : ((nSpell == FORCE_POWER_IMPROVED_FORCE_BARRIER) ? 4 : 6)" in pow_txt
      and "GetHasSpellEffect(FORCE_POWER_MASTER_FORCE_BARRIER, oCaster) ? 6 : (GetHasSpellEffect(FORCE_POWER_IMPROVED_FORCE_BARRIER, oCaster) ? 4 : 2)" in pow_txt,
      "Force Barrier & Energy Resistance C3 RD 2/4/6 (cast + Echo mirror)")
check("nTotalAC += 4; nTotalDodge += 25;" in core_txt
      and "nTotalAC += 3; nTotalRD += 3;" in core_txt
      and "nTotalRD += 3; nTotalImm += 15;" in core_txt,
      "C3 armor feat trees in ov_inc_core (Light +2/+3/+4 CA 10/20/25%, Med RD 1/2/3, Heavy RD 1/2/3 5/10/15%)")
check("GetBaseItemType(oBodyAC) == 100 && nCha > nBaseACStat" in core_txt
      and "nTree == 5 && GetHasFeat(OV_MAT_3, oTarget) && nWis > nBaseACStat" in core_txt
      and "if (GetHasFeat(OV_NOM_3, oTarget) && nCha > 0) nTotalAC += nCha;" in core_txt
      and "if (nBaseACStat > nDex) nTotalAC += (nBaseACStat - nDex);" in core_txt,
      "Dancer outfit (baseitem 100) uses max(CHA, SAG, DEX) - DEX in nTotalAC and stacks with Grace twi'lek III (OV_NOM_3)")
check("SHAPE_SPELLCONE" in pow_txt and "16.0" in pow_txt, "Lightning restored to 16m cone")
check("DAMAGE_TYPE_ACID" in pow_txt, "Force Crush & Saber Throw L2 use Unstoppable (ACID)")
check("nSpell == 185 || (nSpell >= 190 && nSpell <= 199)" in gr_txt, "Rocket/Dart +2 DC fixed in k_sup_grenade")
check("Ov_GetGrenadeResRef" in gr_txt and "Ov_HasGand3" in gr_txt, "Gand III implemented in k_sup_grenade")
check("Ov_CheckMatukaiPunish" in core_txt and "Ov_CheckMatukaiPunish" in pow_txt and "Ov_CheckMatukaiPunish" in gr_txt, "Matukai II punish wired across combat/powers/grenades")

# kreia.dlg check
dlg_path = OVR / "kreia.dlg"
check(dlg_path.exists() and dlg_path.stat().st_size > 1_000_000, f"kreia.dlg generated ({dlg_path.stat().st_size if dlg_path.exists() else 0} bytes)")
if dlg_path.exists():
    g = read_gff(dlg_path)
    entries = g.root.get_list("EntryList")
    replies = g.root.get_list("ReplyList")
    e288 = entries.at(288)
    check(str(e288.get_resref("Script")) == "" and len(e288.get_list("RepliesList")) == 2,
          "kreia.dlg Entry[288] patched with 2 choices (Auto + Manual)")
    r_auto_i = e288.get_list("RepliesList").at(0).get_uint32("Index")
    r_man_i = e288.get_list("RepliesList").at(1).get_uint32("Index")
    check(r_auto_i < len(replies) and r_man_i < len(replies),
          f"kreia.dlg Reply indices valid ({r_auto_i}, {r_man_i} < {len(replies)})")
    # Walk manual choice tree: 6 primaries -> 5 secondaries = 30 pairs with ActionParam1/2
    r_man = replies.at(r_man_i)
    e_ask1_i = r_man.get_list("EntriesList").at(0).get_uint32("Index")
    e_ask1 = entries.at(e_ask1_i)
    pairs = set()
    for p_lk_i in range(6):
        rp_i = e_ask1.get_list("RepliesList").at(p_lk_i).get_uint32("Index")
        e_ask2_i = replies.at(rp_i).get_list("EntriesList").at(0).get_uint32("Index")
        e_ask2 = entries.at(e_ask2_i)
        for s_lk_i in range(len(e_ask2.get_list("RepliesList"))):
            rs_i = e_ask2.get_list("RepliesList").at(s_lk_i).get_uint32("Index")
            rs = replies.at(rs_i)
            if str(rs.get_resref("Script")) == "a_q_cryst_change":
                pairs.add((rs.get_int32("ActionParam1"), rs.get_int32("ActionParam2")))
    check(len(pairs) == 30, f"kreia.dlg manual crystal tree covers all 30 (s1,s2) pairs (found {len(pairs)})")
    dlg_obj = read_dlg(dlg_path)
    check(len(dlg_obj.starters) > 0, f"kreia.dlg loads cleanly via read_dlg (starters={len(dlg_obj.starters)})")

# Installer checks (multilingual EN + FR via namespaces.ini)
check(
    (TSL / "namespaces.ini").exists()
    and (TSL / "changes_en.ini").exists()
    and (TSL / "changes_fr.ini").exists()
    and (TSL / "append_en.tlk").exists()
    and (TSL / "append_fr.tlk").exists()
    and (TSL / "forceshields.2da").exists()
    and (TSL / "itemcreatemira.2da").exists()
    and (TSL / "kreia_en.dlg").exists()
    and (TSL / "kreia_fr.dlg").exists(),
    "Installer tslpatchdata contains multilingual namespaces.ini, changes/append/kreia EN+FR, forceshields.2da, itemcreatemira.2da",
)
info_fr = (TSL / "info_fr.rtf").read_text(encoding="ascii")
info_en = (TSL / "info_en.rtf").read_text(encoding="ascii")
check("24 nouvelles" not in info_fr and "60 am" in info_fr and "60 armor upgrades" in info_en,
      "info_fr.rtf & info_en.rtf updated (no obsolete '24 combinées')")

# EN/FR parity checks on installer TLK, dialogues & custom UTIs
tlk_en_app = read_tlk(TSL / "append_en.tlk")
tlk_fr_app = read_tlk(TSL / "append_fr.tlk")
check(len(tlk_en_app) == len(tlk_fr_app), f"append_en.tlk ({len(tlk_en_app)}) == append_fr.tlk ({len(tlk_fr_app)})")
en_amb_ok = all(
    any(f"Atk {penalty}, +{bonus} dodge AC" in entry.text and "shared +10 cap" in entry.text
        for _, entry in tlk_en_app)
    for penalty, bonus in (("-6/-6", 2), ("-4/-4", 4), ("-2/-2", 6))
)
check(en_amb_ok, "append_en.tlk Ambidexterity I-III synced to +2/+4/+6 dodge AC with the shared +10 cap")
gam_en_dlg = read_dlg(TSL / "ov_gam_conv_en.dlg")
gam_en_fr_leaks = [
    r.text.get(Language.ENGLISH, Gender.MALE)
    for r in gam_en_dlg.all_replies()
    if r.text.stringref == -1 and any(w in (r.text.get(Language.ENGLISH, Gender.MALE) or "") for w in ("Ouvrir", "Fermer", "Annuler", "Convertir"))
]
check(not gam_en_fr_leaks, f"ov_gam_conv_en.dlg has zero untranslated French replies (leaks={gam_en_fr_leaks})")

# No literal **** in any Override 2DA
for p2da in sorted(OVR.glob("*.2da")):
    t = read_2da(p2da)
    has_star = any(t.get_row(i).get_string(h) == "****" for i in range(len(t)) for h in t.get_headers())
    check(not has_star, f"No literal '****' in {p2da.name}")

# Check enemy UTCs count & MOD_BOSS_RD
from pykotor.extract.installation import Installation
from build_items import GAME_PATH, organic_source

# Independent fixture from the validated organic companion profiles (section 1).
organic_expected = {
    "p_atton": (10, 15, 12, 14, 10, 14),
    "p_baodur": (13, 9, 16, 17, 14, 8),
    "p_handmaiden": (14, 16, 14, 10, 14, 10),
    "p_disciple": (14, 9, 15, 12, 14, 15),
    "p_mira": (11, 15, 12, 14, 14, 10),
    "p_kreia": (8, 12, 12, 16, 18, 14),
    "p_visas": (12, 17, 12, 10, 14, 14),
    "p_mand": (15, 10, 16, 12, 10, 15),
    "p_hanharr": (20, 14, 20, 10, 10, 8),
}
organic_inst = Installation(GAME_PATH)
for rr, expected in organic_expected.items():
    original = organic_source(organic_inst, rr)
    path = OVR / f"{rr}.utc"
    actual = path.read_bytes() if path.exists() else b""
    fields = ("Str", "Dex", "Con", "Int", "Wis", "Cha")
    before = read_gff(original).root
    after = read_gff(actual).root if actual else None
    stats = tuple(after.value(k) for k in fields) if after else ()
    # Each changed BYTE accounts for exactly one binary difference.
    changes = sum(before.value(k) != v for k, v in zip(fields, expected))
    check(stats == expected and len(original) == len(actual)
          and sum(a != b for a, b in zip(original, actual)) == changes,
          f"{rr}: {stats} expected {expected}, only ability bytes changed")
del organic_inst

utc_files = [p for p in OVR.glob("*.utc") if not p.stem.lower().startswith("p_")]
boss_marked = sum(1 for p in utc_files if fids["MOD_BOSS_RD"] in read_utc(p).feats)
check(len(utc_files) >= 180 and boss_marked >= 50, f"Enemy UTCs={len(utc_files)}, boss_marked={boss_marked}")
check(not any(k in p.stem.lower() for p in utc_files for k in ("cut", "dead", "body", "dummy", "fakpc")), "Zero cutscene/dead/dummy UTCs in Override")

# =========================================================================
# DESIGN CHOICES CHECKS (RD 2/3/4/6/12 + GAMORREAN II ADAPTER 2M <-> 1M)
# =========================================================================
rc = read_2da(OVR / "iprp_resistcost.2da")
check(len(rc) == 12
      and rc.get_row(7).get_string("amount") == "2"
      and rc.get_row(8).get_string("amount") == "3"
      and rc.get_row(9).get_string("amount") == "4"
      and rc.get_row(10).get_string("amount") == "6"
      and rc.get_row(11).get_string("amount") == "12",
      "iprp_resistcost.2da extended cleanly with 2/3/4/6/12")

rd_expected = [
    ("e_imp2_08", 7), ("e_imp3_08", 7), ("a_gloves_19", 7), ("a_belt_17", 7),
    ("a_helmet_28", 8), ("a_belt_28", 8), ("g_i_cermshield", 8), ("a_heavy_12", 8), ("a_light_11", 8),
    ("a_light_10", 11), ("a_light_15", 11), ("a_medium_12", 11), ("g_a_armrdfsuit", 11),
]
for rrr, exp_cv in rd_expected:
    u = read_uti(OVR / f"{rrr}.uti")
    rd_cvs = {p.cost_value for p in u.properties if p.property_name == 17}
    check(rd_cvs == {exp_cv}, f"{rrr} RD cost_values={rd_cvs} (expected {{{exp_cv}}})")

check(
    (TSL / "iprp_resistcost.2da").exists()
    and (TSL / "ov_gam_adapt.uti").exists()
    and (TSL / "ov_gam_term.utp").exists()
    and (TSL / "ov_gam_conv_en.dlg").exists()
    and (TSL / "ov_gam_conv_fr.dlg").exists()
    and (TSL / "ov_gam_end.ncs").exists(),
    "Installer includes iprp_resistcost.2da, ov_gam_adapt.uti, ov_gam_term.utp, ov_gam_conv_en/fr.dlg, ov_gam_end.ncs",
)

u_adapt = read_uti(OVR / "ov_gam_adapt.uti")
adapt_name_fr = u_adapt.name.get(Language.FRENCH, Gender.MALE) or ""
adapt_desc_fr = u_adapt.description.get(Language.FRENCH, Gender.MALE) or ""
check((not u_adapt.plot) and u_adapt.base_item == 54 and u_adapt.charges == 1 and any(p.property_name == 10 and p.subtype == sids["ITEM_ABILITY_GAMORREAN_ADAPT"] and p.cost_table == 3 and p.cost_value == 13 for p in u_adapt.properties),
      f"ov_gam_adapt.uti bi={u_adapt.base_item} (54=Combat_Shots), chg={u_adapt.charges}, Unlimited_Use (cv=13), plot=False")
check("<" not in adapt_name_fr and ">" not in adapt_name_fr and "Adaptateur Gamorréen" in adapt_name_fr,
      f"ov_gam_adapt.uti clean name without token brackets: {adapt_name_fr!r}")
check("établi de campagne" in adapt_desc_fr and "posture hors combat" in adapt_desc_fr and "Raffinement Gamorréen II" in adapt_desc_fr,
      "ov_gam_adapt.uti description includes Gamorrean lore + HRP instructions + posture hors combat")

gam2_desc_ref = int(ft.get_row(fids["MOD_GAMORREAN_2"]).get_string("description"))
gam2_desc_txt = tlk.get(gam2_desc_ref).text
check(not gam2_desc_txt.startswith("[Mod D20-Overhaul]") and "Adaptateur Gamorréen" in gam2_desc_txt and "Validé en jeu" not in gam2_desc_txt,
      "MOD_GAMORREAN_2 TLK description aligned cleanly (CSV col 8 fixed, no dev note or mod tag leak)")

r_gam_sp = sp.get_row(sids["ITEM_ABILITY_GAMORREAN_ADAPT"])
check(r_gam_sp.get_string("category") == "0x1808" and r_gam_sp.get_string("impactscript") == "ov_gam_use",
      f"ITEM_ABILITY_GAMORREAN_ADAPT category={r_gam_sp.get_string('category')} (0x1808 stim) impactscript={r_gam_sp.get_string('impactscript')}")

from pykotor.resource.generics.utp import read_utp
u_term = read_utp(OVR / "ov_gam_term.utp")
check(u_term.tag == "ov_gam_term" and str(u_term.conversation) == "ov_gam_conv" and not u_term.useable and not u_term.static,
      f"ov_gam_term.utp invisible terminal valid (app={u_term.appearance_id}, conv={u_term.conversation})")

gam_dlg_gff = read_gff(OVR / "ov_gam_conv.dlg")
check(str(gam_dlg_gff.root.get_resref("EndConversation")) == "ov_gam_end" and str(gam_dlg_gff.root.get_resref("EndConverAbort")) == "ov_gam_end",
      "ov_gam_conv.dlg cleans up ov_gam_term on EndConversation & EndConverAbort")
gam_dlg = read_dlg(OVR / "ov_gam_conv.dlg")
e0_txt = next(iter(gam_dlg.starters[0].node.text._substrings.values()), "")
check(len(gam_dlg.starters) == 3
      and [str(st.active1) for st in gam_dlg.starters] == ["ov_gam_c_can", "ov_gam_c_wb", ""]
      and [str(lk.node.script1) for lk in gam_dlg.starters[0].node.links] == ["ov_gam_a_upgr", "ov_gam_a_swap", ""]
      and [str(lk.node.script1) for lk in gam_dlg.starters[1].node.links] == ["ov_gam_a_upgr", ""]
      and "DÉFINITIVEMENT PERDUES" in e0_txt,
      "ov_gam_conv.dlg has 3 starters (full menu / always-available workbench / fallback) with explicit warning")
check((OVR / "ov_gam_c_wb.ncs").exists() and (OVR / "ov_gam_c_wb.ncs").stat().st_size > 100,
      "ov_gam_c_wb.ncs compiled (portable workbench always available out of real combat)")
check(not any((OVR / f"{x}.ncs").exists() for x in ("ov_gam_c_s2", "ov_gam_a_s1", "ov_gam_a_s2", "ov_gam_a_rst", "ov_gam_a_p3", "ov_gam_a_swup", "ov_gam_a_go", "ov_gam_a_p1", "ov_gam_a_p2")),
      "Zero obsolete ov_gam_* ghost scripts")
for fn in ("ov_gam_a_upgr.ncs", "ov_gam_a_swap.ncs"):
    ncs_obj = read_ncs(OVR / fn)
    bad_ss = [ins for ins in ncs_obj.instructions if "STORE_STATE" in str(ins) and ins.args[0] != 0]
    check(not bad_ss, f"{fn} has 0 global bytes in STORE_STATE")
ref_ncs = read_ncs(OVR / "ov_gam_a_ref.ncs")
check(not any("STORE_STATE" in str(ins) for ins in ref_ncs.instructions),
      "ov_gam_a_ref.ncs has zero STORE_STATE/DelayCommand")
check("GetLocalBoolean(oPC, 21)" in core_txt,
      "ov_inc_core uses collision-free LocalBoolean 21 for one-time adapter refresh")

# Global zero-<Unrecognized Token> check across ALL added TLK strings & Override UTI/DLG/UTP
import re
base_tlk_len = len(read_tlk(BASE_TLK))
scan_msg_ref = sids.get("TLK_TACTICAL_SCAN_MSG", -1)
# Seules exceptions : le pop-up du Scanner tactique (<CUSTOM9010..9013>) et les 9 en-tetes de Console/Charges0/Mise a jour Droide (<CUSTOM9020..9022>)
allowed_custom_refs = {
    scan_msg_ref,
    *(sids.get(k, -1) for k in (
        "TLK_DROID_CONV_T3", "TLK_DROID_CONV_G0T0", "TLK_DROID_CONV_HK47",
        "TLK_DROID_NOCHG_T3", "TLK_DROID_NOCHG_G0T0", "TLK_DROID_NOCHG_HK47",
        "TLK_DROID_LVL_T3", "TLK_DROID_LVL_G0T0", "TLK_DROID_LVL_HK47",
    )),
}
bad_tlk_tokens = [i for i in range(base_tlk_len, len(tlk)) if i not in allowed_custom_refs and re.search(r"<[^>]*>", tlk.get(i).text)]
check(not bad_tlk_tokens, f"Zero <...> pseudo-tokens in all added TLK strings (bad={bad_tlk_tokens})")
bad_cp1252_q = [i for i in range(base_tlk_len, len(tlk)) if re.search(r"(?:\s\?\s|\?\s*\d)", tlk.get(i).text)]
check(not bad_cp1252_q, f"Zero CP1252 '?' corruption in added TLK strings (bad={bad_cp1252_q})")
check('sHide == "ov_hide_mando_m"' in core_txt and 'sHide == "ov_hide_assn"' in core_txt and 'sHide == "ov_hide_beast_l"' in core_txt,
      "Enemy runtime traits in ov_inc_core match creature hides (mando/assn/beast_l) cleanly")
bad_gff_tokens = []
crystal_source_tlks = {Language.FRENCH: tlk}
for ext in ("*.uti", "*.dlg", "*.utp"):
    for pf in sorted(OVR.glob(ext)):
        raw = pf.read_bytes()
        if b"<" in raw and b">" in raw:
            gg = read_gff(raw)
            def _scan_tok(st):
                for label, _t, v in st:
                    if hasattr(v, "_substrings"):
                        for language, _, txt in v:
                            # The nine stock quest crystals already carried <FullName>
                            # by StrRef. Allow it only in the exact inherited description.
                            if ("<FullName>" in txt and label == "DescIdentified"
                                    and re.fullmatch(r"qcrystal_[1-9]_0\.uti", pf.name)
                                    and language in (Language.FRENCH, Language.ENGLISH)):
                                if language not in crystal_source_tlks:
                                    crystal_source_tlks[language] = read_tlk(
                                        ROOT / "_reference" / "autres_mods" / "Ultimate Balancing Mod" / "dialog.tlk"
                                    )
                                source_tlk = crystal_source_tlks[language]
                                if 0 <= v.stringref < len(source_tlk):
                                    original = source_tlk.get(v.stringref).text.rstrip("\n")
                                    if original and txt.startswith(original + "\n\n"):
                                        txt = txt.replace("<FullName>", "", original.count("<FullName>"))
                            if re.search(r"<[^>]*>", txt):
                                bad_gff_tokens.append(f"{pf.name}:{txt[:40]}")
                    elif hasattr(v, "_structs"):
                        for sub in v._structs:
                            _scan_tok(sub)
            _scan_tok(gg.root)
check(not bad_gff_tokens, f"Zero <...> pseudo-tokens in all Override UTI/DLG/UTP (bad={bad_gff_tokens})")

bi_tbl = read_2da(OVR / "baseitems.2da")
mmap_1m = json.loads((MOD / "baseitem_1m_map.json").read_text(encoding="utf-8"))
ranged_1m_ok = all(
    bi_tbl.get_row(mmap_1m[lbl]).get_string("weaponwield") == "4"
    and bi_tbl.get_row(mmap_1m[lbl]).get_string("weaponsize") == "3"
    and bi_tbl.get_row(mmap_1m[lbl]).get_string("equipableslots") == "0x00030"
    for lbl in ("Blaster_Rifle", "Blaster_Carbine", "Repeating_Blaster", "Heavy_Repeating_Blaster", "Disrupter_Rifle", "Sonic_Rifle", "Ion_Rifle", "Bowcaster", "Adv_Mining_Laser_1M")
)
check(ranged_1m_ok, "All 9 ranged 2M/Haute-Cadence 1M mirrors (incl. Adv_Mining_Laser_1M) have weaponwield=4, weaponsize=3, slots=0x00030")
check("GetBaseItemType(oAd) != 54" in core_txt, "Ov_EnsureAutoGrants auto-migrates old bi=55 ov_gam_adapt in existing saves")

swap_map = json.loads((MOD / "gamorrean_swap_map.json").read_text(encoding="utf-8"))
# BaseItem identifies both the native damage dice and the scripted critical profile.
expected_pairs = {21: 4, 18: 5, 77: 5, 20: 2, 3: 5, 23: 4, 9: 13}
weapon_profiles = {
    "Disrupter_Rifle": (21, "w_brifle_13", (1, 12, 1, 3)),
    "Ion_Rifle": (18, "w_brifle_02", (2, 6, 2, 2)),
    "Blaster_Rifle": (77, "w_brifle_04", (1, 12, 1, 2)),
    "Blaster_Carbine": (20, "w_brifle_01", (2, 8, 1, 2)),
    "Vibro_Sword": (3, "w_melee_06", (2, 6, 1, 2)),
    "Repeating_Blaster": (23, "w_brifle_10", (2, 8, 1, 2)),
    "Double_Bladed_Lightsaber": (9, None, (2, 6, 1, 2)),
}
def weapon_profile(idx):
    row = bi_tbl.get_row(idx)
    profile = critical_profiles[str(idx)]
    return int(row.get_string("numdice")), int(row.get_string("dietoroll")), profile["threat"], profile["multiplier"]


damage_bases = {str(index) for index in range(len(bi_tbl))
                if int(bi_tbl.get_row(index).get_string("damageflags") or "0")}
check(damage_bases == set(critical_profiles) - {"-1"}
      and all(bi_tbl.get_row(int(key)).get_string("critthreat") == "0"
          for key in critical_profiles if key != "-1")
      and not bi_tbl.get_row(45).get_string("critthreat")
      and critical_profiles["-1"]["threat"] == 2,
      "Native weapon threat disabled across the generated profiles, with the unarmed script profile and glove fallback preserved")
check(all("double critique" in tlk.get(int(ft.get_row(feat).get_string("description"))).text
          for feat in (212, 213, 214)),
      "All three Unarmed Specialist descriptions explain the double critical rule")

critical_defs = read_2da(OVR / "itempropdef.2da")
critical_records = json.loads((MOD / "critical_migration.json").read_text(encoding="utf-8"))
critical_native = []
critical_actual = set()
for path in OVR.glob("*.uti"):
    for index, prop in enumerate(read_uti(path).properties):
        if prop.property_name == 49:
            critical_native.append(path.name)
        if critical_first <= prop.property_name < critical_limit:
            critical_actual.add((path.stem, index, prop.property_name, prop.cost_value,
                                 255 if prop.upgrade_type is None else prop.upgrade_type))
critical_expected = {(record["resref"], record["index"], record["property_name"],
                      record["cost_value"], record["upgrade_type"]) for record in critical_records}
armor_dex_data = json.loads((MOD / "armor_dex_caps.json").read_text(encoding="utf-8"))
armor_dex_markers = {int(bonus): prop_id for bonus, prop_id in armor_dex_data["markers"].items()}
check(not critical_native and len(critical_expected) >= 98 and critical_actual == critical_expected
      and len(critical_defs) == critical_limit + len(armor_dex_markers)
      and all(critical_defs.get_row(prop_id).get_string("label") ==
              f"OV_Massive_Criticals_{(prop_id - critical_first) // critical_stride}_{(prop_id - critical_first) % critical_stride}"
              for prop_id in range(critical_first, critical_limit)),
      f"Massive Criticals: native property 49 removed, {len(critical_actual)} migrated properties match the manifest")
check(critical_layout["costs"][4] == {"dice": 0, "sides": 0, "flat": 4}
      and critical_layout["costs"][8] == {"dice": 1, "sides": 8, "flat": 0}
      and critical_layout["costs"][10] == {"dice": 2, "sides": 6, "flat": 0}
      and critical_layout["costs"][13] == {"dice": 2, "sides": 10, "flat": 0},
      "Massive Criticals preserves flat and dice outcomes from iprp_damagecost")

with CSV_UPGRADES.open(encoding="utf-8-sig", newline="") as stream:
    critical_csv_resrefs = {row["ResRef"].strip().lower() for row in csv.DictReader(stream)}
label_slots: dict[str, dict[int, set[int]]] = {}
for entry in critical_records:
    if entry["resref"] not in critical_csv_resrefs:
        label_slots.setdefault(entry["resref"], {}).setdefault(entry["upgrade_type"], set()).add(entry["cost_value"])

critical_label_errors = []
for resref, slots in label_slots.items():
    description = read_uti(OVR / f"{resref}.uti").description
    expected_by_label = Counter()
    for slot, ids in slots.items():
        counts = Counter()
        for cost in ids:
            effect = critical_layout["costs"][cost]
            counts[effect["sides"]] += effect["dice"] or effect["flat"]
        expected_by_label[slot != 255, tuple(sorted((sides, count) for sides, count in counts.items() if count))] += 1
    for language, prefix, condition in (
        (Language.FRENCH, "Critiques massifs : ", " (si composant monté)"),
        (Language.ENGLISH, "Massive Criticals: ", " (with component installed)"),
    ):
        text = description.get(language, Gender.MALE) or ""
        actual_by_label = Counter()
        for line in text.splitlines():
            if not line.startswith(prefix):
                continue
            conditional = line.endswith(condition)
            amount = line.removeprefix(prefix)
            if conditional:
                amount = amount.removesuffix(condition)
            if not re.fullmatch(r"\+\d+(?:d\d+)?(?: \+\d+(?:d\d+)?)*", amount):
                critical_label_errors.append((resref, language.name, line))
                continue
            counts = Counter()
            for count, sides in re.findall(r"\+(\d+)(?:d(\d+))?", amount):
                counts[int(sides or 0)] += int(count)
            actual_by_label[conditional, tuple(sorted((sides, count) for sides, count in counts.items() if count))] += 1
        if actual_by_label != expected_by_label:
            critical_label_errors.append((resref, language.name, "wrong or missing damage label"))
check(len(label_slots) == 74 and not critical_label_errors,
      f"Massive Criticals: {len(label_slots)} non-CSV items have accurate bilingual labels ({critical_label_errors})")

check(set(armor_dex_markers.values()) == set(range(critical_limit, len(critical_defs)))
      and all(critical_defs.get_row(prop_id).get_string("label") == f"OV_ArmorDexUnderlay_{bonus}"
              and not critical_defs.get_row(prop_id).get_string("name")
              and critical_defs.get_row(prop_id).get_string("cost") == "0"
              for bonus, prop_id in armor_dex_markers.items()),
      "D3: non-stat underlay markers follow the existing item property IDs")
for resref, bonus in armor_dex_data["underlays"].items():
    props = read_uti(OVR / f"{resref}.uti").properties
    check(sum(p.cost_value for p in props if p.property_name == 68) == bonus
          and [(p.property_name, p.cost_value, p.upgrade_type) for p in props
               if p.property_name in armor_dex_markers.values()] == [(armor_dex_markers[bonus], 0, None)],
          f"D3: {resref} keeps native DEX cap +{bonus} and exactly one mountable marker")

def intrinsic_armor_dex_bonus(resref):
    armor = read_uti(OVR / f"{resref}.uti")
    return sum(p.cost_value for p in armor.properties if p.property_name == 68)

check(bi_tbl.get_row(40).get_string("dexbonus") == "5"
      and intrinsic_armor_dex_bonus("a_medium_07") == 0
      and intrinsic_armor_dex_bonus("a_medium_05") == 4
      and all(intrinsic_armor_dex_bonus(entry["tag"]) == entry["bonus"]
              for entry in armor_dex_data["intrinsic"])
      and {"base_item": 40, "tag": "a_medium_05", "bonus": 4} in armor_dex_data["intrinsic"],
      "D3: ordinary armor has no intrinsic increase; a_medium_05 admits 5 + 4 DEX")
check(all(text in core_txt for text in ("nTotalAC += Ov_GetEchaniDexCompensation(oTarget, nDex);",
                                       "nTotalAC += 2 * nAmbidexterityRank;",
                                       "EffectACIncrease(nTotalAC, AC_DODGE_BONUS)")),
      "D3: Echani III and Ambidexterity still share the native dodge cap")

crit_resolver = core_txt.partition("void Ov_ResolveWeaponCritical(")[2].partition("\n}")[0]
crit_actions = [
    {op.args[0] for op in read_ncs(OVR / name).instructions if op.ins_type.name == "ACTION"}
    for name in ("k_hen_damage01.ncs", "k_def_damage01.ncs")
]
check("return nRoll + nAttack + nJuyo >= nDefense;" in core_txt
      and "const int OV_TRACE_CONFIRMATION = FALSE;" in core_txt
      and "return IsFormActive(oAtk, FORM_SABER_VII_JUYO) ? 4 : 0;" in core_txt
      and "Ov_ConfirmWeaponThreat(d20(), Ov_EstimateWeaponAttack(oAtk, oWeapon)," in crit_resolver
      and "Ov_GetJuyoConfirmationBonus(oAtk), GetAC(oVictim))" in crit_resolver
      and "TouchAttack" not in crit_resolver
      and all({102, 116} <= actions and not {146, 147} & actions for actions in crit_actions),
      "D2: both damage hooks use an ordinary confirmation d20, GetAC and the Juyo bonus")

for index, (name, key, fr, en) in enumerate((
    ("ov_crit_msg", "TLK_CRIT_HIT", "Critique !", "Critical hit!"),
    ("ov_crit_fail", "TLK_CRIT_FAILED", "Critique non confirmé.", "Critical confirmation failed."),
)):
    ncs = read_ncs(OVR / f"{name}.ncs")
    template = (SRC / f"{name}_tsl.nss").read_text(encoding="latin1")
    check(tlk.get(sids[key]).text == f"[D20-Overhaul] {fr}"
          and f"GetStringByStrRef(#StrRef{index}#)" in template
          and f"[D20-Overhaul] {en}" in template
          and any(sids[key] in op.args for op in ncs.instructions if op.ins_type.name == "CONSTI"),
          f"{name}: current TLK StrRef, distributable template and English fallback")

swap_bases = {e["res_2m"]: (read_uti(OVR / (e["res_2m"] + ".uti")).base_item,
                            read_uti(OVR / (e["res_1m"] + ".uti")).base_item)
              for e in swap_map}
for label, (native, recipe, profile) in weapon_profiles.items():
    mirror = mmap_1m[label]
    pairs = {rr: dst for rr, (src, dst) in swap_bases.items() if src == native}
    check(bi_tbl.get_row(native).get_string("label") == label
          and weapon_profile(native) == weapon_profile(mirror) == profile
          and len(pairs) == expected_pairs[native] and set(pairs.values()) == {mirror},
          f"{label} {native}/{mirror}: dice and critical {profile}, {len(pairs)} adapted UTIs")
    if recipe:
        check(recipe in ic_map and recipe in icm_map and recipe in pairs,
              f"{recipe}: both workbenches, native {native} and adapted {mirror}")

gamswap_txt = (SRC / "ov_inc_gamswap.nss").read_text(encoding="latin1")
check(len(swap_map) == 72, f"gamorrean_swap_map covers all 72 playable 2M/Double weapons incl. 3 T3 masterwork (found {len(swap_map)})")
check(all((OVR / f"{e['res_1m']}.uti").exists() and e["tag_2m"] in gamswap_txt and e["tag_1m"] in gamswap_txt for e in swap_map),
      "All 72 1M mirror UTIs exist and are mapped bidirectionally in ov_inc_gamswap.nss")
for per_rr in ("heavymininglaser", "advancedminingla", "guidonbeacon"):
    check((OVR / f"{per_rr}.uti").exists() and any(e["res_2m"] == per_rr for e in swap_map),
          f"Peragus module 2M/D weapon {per_rr} present in Override/ and gamorrean_swap_map")
gam2_fid = fids["MOD_GAMORREAN_2"]
all_have_req_prop = all(
    not any(p.property_name == 57 and p.subtype == gam2_fid for p in read_uti(OVR / f"{e['res_1m']}.uti").properties)
    and bi_tbl.get_row(read_uti(OVR / f"{e['res_1m']}.uti").base_item).get_string("reqfeat0") == str(gam2_fid)
    for e in swap_map
)
check(all_have_req_prop, f"All {len(swap_map)} ov1m_*.uti single-gated via baseitems reqfeat0={gam2_fid} (no duplicate prop 57)")
utis_with_cr = [
    p.name for p in OVR.glob("*.uti")
    if any("\r" in txt for _, _, txt in (read_gff(p).root.get_locstring("DescIdentified") or []))
]
check(not utis_with_cr, f"Zero .uti files contain raw CR (\\r) in DescIdentified (found {len(utis_with_cr)})")
hc_labels_v = {"Quarter_Staff", "Double_Bladed_Sword", "Vibro_Double_Blade", "Double_Bladed_Lightsaber", "Wookie_Warblade", "Repeating_Blaster", "Heavy_Repeating_Blaster"}
hc_entries = [e for e in swap_map if e["baseitem_label"] in hc_labels_v]
all_hc_have_note = all(
    "main principale" in (read_uti(OVR / f"{e['res_1m']}.uti").description.get(Language.FRENCH, Gender.MALE) or "")
    and "main gauche" in (read_uti(OVR / f"{e['res_1m']}.uti").description.get(Language.FRENCH, Gender.MALE) or "")
    for e in hc_entries
)
check(len(hc_entries) >= 20 and all_hc_have_note, f"All {len(hc_entries)} high-cadence 1M UTIs state main-hand-only bonus attack (no off-hand bonus)")
check("nTree == 1 && GetIsObjectValid(oRight) && Ov_IsDouble1MMirrorBaseItem(nBI)" in core_txt
      and "Ov_GetActiveCaracTree(oTarget) == 1 && GetHasFeat(OV_GAM_2, oTarget)" in core_txt,
      "Option B & Adaptateur Gamorréen gated by Ov_GetActiveCaracTree == 1 (strict 6-tree mutual exclusion)")
check(not list(OVR.glob("m_w_*_1m.uti")), "Zero obsolete m_w_*_1m.uti ghost files")

# =========================================================================
# CATÉGORIES D'ARMES DANS LES DESCRIPTIONS (famille de spécialisation + tenue/posture)
# =========================================================================
from weapon_taxonomy import FAMILY_TEXT, WIELD_TEXT, build_taxonomy, classify

tax = build_taxonomy(mmap_1m)
cat_count = 0
cat_wrong: list[str] = []
cat_missing: list[str] = []
cat_by_baseitem: dict[int, int] = {}
for pf in sorted(OVR.glob("*.uti")):
    u = read_uti(pf)
    cls = classify(tax, u.base_item)
    if cls is None:
        continue
    fam, wield = cls
    cat_count += 1
    cat_by_baseitem[u.base_item] = cat_by_baseitem.get(u.base_item, 0) + 1
    d_fr = u.description.get(Language.FRENCH, Gender.MALE) or ""
    d_en = u.description.get(Language.ENGLISH, Gender.MALE) or ""
    want_fr = (f"Famille : {FAMILY_TEXT[fam][0]}", f"Maniement : {WIELD_TEXT[wield][0]}")
    want_en = (f"Family: {FAMILY_TEXT[fam][1]}", f"Wielding: {WIELD_TEXT[wield][1]}")
    forbid_fr = ("(don :", "posture :", "[Mod D20-Overhaul")
    forbid_en = ("(feat:", "stance:", "[Mod D20-Overhaul")
    if (not all(w in d_fr for w in want_fr) or not all(w in d_en for w in want_en)
            or any(b in d_fr for b in forbid_fr) or any(b in d_en for b in forbid_en)):
        cat_wrong.append(pf.name)
    if d_fr.count("Famille : ") != 1 or d_en.count("Family: ") != 1:
        cat_missing.append(pf.name)
check(cat_count >= 200 and not cat_wrong,
      f"All {cat_count} weapon UTIs in Override/ state minimalist Family + Wielding (FR/EN, no [Mod D20-Overhaul] tag) (bad={cat_wrong[:4]})")
check(not cat_missing, f"Exactly one weapon Family/Wielding block per weapon UTI, no duplicate (bad={cat_missing[:4]})")
sabers_tagged = sum(cat_by_baseitem.get(b, 0) for b in (8, 9, 10))
check(sabers_tagged >= 35, f"Lightsabers (baseitems 8/9/10) carry the weapon block too (found {sabers_tagged})")
check(not (OVR / "vibrocutter.uti").exists(), "Peragus vibrocutter tool is not shipped as a tagged weapon")
for bi_idx, fam, wield in ((93, 1, "2M"), (0, 1, "HC"), (1, 1, "1M_BAL"), (3, 3, "2M"), (7, 3, "HC"), (8, 4, "1M"), (9, 4, "HC"), (10, 4, "1M_BAL"),
                           (20, 5, "2M"), (23, 5, "HC"), (13, 6, "1M"), (24, 6, "HC"), (14, 8, "1M_BAL"), (21, 8, "2M")):
    check(classify(tax, bi_idx) == (fam, wield), f"Taxonomy: baseitem {bi_idx} -> family {fam}, wield {wield}")
check(classify(tax, mmap_1m["Vibro_Double_Blade"]) == (3, "1M_HC") and classify(tax, mmap_1m["Vibro_Sword"]) == (3, "1M_ADAPT"),
      "Taxonomy: 1M Gamorrean mirrors classified 1M_HC (High-Rate variant) / 1M_ADAPT (2H variant)")

# =========================================================================
# ARMURES & BURES : PRÉSERVATION TEXTE VANILLA FR/EN + LIGNE CATÉGORIE/RD/FORCE
# =========================================================================
from build_items import ARMOR_CATEGORY_TEXT as _ARMOR_CAT_TEXT

armor_tagged_cnt = 0
armor_bad: list[str] = []
for pf in sorted(OVR.glob("*.uti")):
    u = read_uti(pf)
    if u.base_item not in _ARMOR_CAT_TEXT:
        continue
    armor_tagged_cnt += 1
    c_fr, c_en = _ARMOR_CAT_TEXT[u.base_item]
    d_fr = u.description.get(Language.FRENCH, Gender.MALE) or ""
    d_en = u.description.get(Language.ENGLISH, Gender.MALE) or ""
    if c_fr not in d_fr or c_en not in d_en or "[Mod D20-Overhaul" in d_fr or "[Mod D20-Overhaul" in d_en:
        armor_bad.append(pf.name)
    if d_fr.count("Catégorie : ") != 1 or d_en.count("Category: ") != 1:
        armor_bad.append(f"{pf.name}(dup)")
check(armor_tagged_cnt >= 95 and not armor_bad,
      f"All {armor_tagged_cnt} armor/robe UTIs in Override/ have exactly one Category/DR/Force block FR+EN without [Mod D20-Overhaul] (bad={armor_bad[:4]})")

# Vérifier que le texte vanilla FR et EN est préservé avant le bloc catégorie sur les armures modifiées + Tenue de danse
vanilla_preserved_ok = True
for rr_chk, exp_fr_note, exp_en_note in (
    ("a_light_09", "FOR +2", "STR +2"),
    ("a_medium_11", "SAG +2", "WIS +2"),
    ("a_heavy_10", "CHA +2", "CHA +2"),
    ("a_robe_10", "CON +1", "CON +1"),
    ("g_danceroutfit", "CA sur CHA (si CHA > DEX)", "AC from CHA (if CHA > DEX)"),
):
    u_chk = read_uti(OVR / f"{rr_chk}.uti")
    d_fr = u_chk.description.get(Language.FRENCH, Gender.MALE) or ""
    d_en = u_chk.description.get(Language.ENGLISH, Gender.MALE) or ""
    idx_fr = d_fr.find("Catégorie : ")
    idx_en = d_en.find("Category: ")
    if not (idx_fr > 20 and idx_en > 20 and exp_fr_note in d_fr[idx_fr:] and exp_en_note in d_en[idx_en:] and d_fr[:idx_fr] != d_en[:idx_en]):
        vanilla_preserved_ok = False
        break
check(vanilla_preserved_ok, "Modified armors (a_light_09/medium_11/heavy_10/robe_10) & g_danceroutfit preserve distinct vanilla FR/EN text before Category/DR/Force + Notable properties")

# =========================================================================
# SCANNER TACTIQUE (pouvoir actif à 0 PF, accordé au seul PJ par script)
# =========================================================================
r_scan = sp.get_row(sids["FORCE_POWER_TACTICAL_SCAN"])
spell_class_cols = ["guardian", "consular", "sentinel", "weapmstr", "jedimaster", "watchman", "marauder", "sithlord", "assassin", "inate"]
check(r_scan.get_string("label") == "FORCE_POWER_TACTICAL_SCAN" and r_scan.get_string("forcepoints") == "0"
      and r_scan.get_string("category") == "0x1201" and r_scan.get_string("range") == "L" and r_scan.get_string("usertype") == "1"
      and r_scan.get_string("impactscript") == "ov_scan_use" and r_scan.get_string("forbiditemmask") == "0x0000"
      and r_scan.get_string("hostilesetting") == "1" and r_scan.get_string("forcehostile") == "25"
      and r_scan.get_string("exclusion") == "0x00",
      "spells.2da: FORCE_POWER_TACTICAL_SCAN is an active hostile universal power (0 FP, any armor, forcehostile=25, organics+droids)")
check(all(r_scan.get_string(c) == "-1" for c in spell_class_cols) and r_scan.get_string("prerequisites") == "",
      "spells.2da: tactical scan has no class column nor prerequisite (granted to the PC only, by script)")
check(tlk.get(int(r_scan.get_string("name"))).text == "Scanner tactique"
      and "Sans coût de points" in tlk.get(int(r_scan.get_string("spelldesc"))).text,
      "dialog.tlk: tactical scan has its FR name and description")
scan_msg = tlk.get(sids["TLK_TACTICAL_SCAN_MSG"]).text
check(scan_msg == "Scanner tactique\n<CUSTOM9010>\n<CUSTOM9011>\n<CUSTOM9012>\n<CUSTOM9013>",
      "dialog.tlk: tactical scan pop-up StrRef uses only the dedicated high-index tokens 9010..9013")
scan_ncs = OVR / "ov_scan_use.ncs"
check(scan_ncs.exists() and scan_ncs.stat().st_size > 2000, "ov_scan_use.ncs compiled (tactical scan impact script)")
scan_src = (SRC / "ov_scan_use.nss").read_text(encoding="latin1")
check("OBJECT_SELF != oPC || !GetIsPlayerMadeCharacter(oPC)) return;" in scan_src
      and 'ExecuteScript("ov_scan_msg", OBJECT_SELF)' in scan_src
      and "GetLocalBoolean(oPC, 28)" in scan_src
      and "DisplayMessageBox(" not in scan_src
      and 'if (sItem == "") return sList;' in scan_src
      and all(f"SetCustomToken({n}" in scan_src for n in (9010, 9011, 9012, 9013)),
      "ov_scan_use: PC-only guard, no hardcoded StrRef (delegates to ov_scan_msg), clean Ov_ScanAdd, tokens 9010..9013")
scan_msg_ncs = OVR / "ov_scan_msg.ncs"
scan_msg_tsl = (SRC / "ov_scan_msg_tsl.nss").read_text(encoding="latin1")
check(scan_msg_ncs.exists() and scan_msg_ncs.stat().st_size > 20
      and "DisplayMessageBox(#StrRef0#);" in scan_msg_tsl and "#include" not in scan_msg_tsl,
      "ov_scan_msg: local .ncs compiled + standalone 4-line TSLPatcher [CompileList] template (#StrRef0#)")
check(all(k in scan_src for k in ("GetAC(", "GetCurrentHitPoints(", "GetMaxHitPoints(", "FEAT_EVASION",
                                  "Ov_BestBossRD(", "Ov_BestBeastRD(", "GetIsImmune(")),
      "ov_scan_use: reports PV, CA, esquive, RD and immunities")
scan_en_ncs = OVR / "ov_scan_use_en.ncs"
scan_en_ops = read_ncs(scan_en_ncs).instructions if scan_en_ncs.is_file() else []
scan_fr_ops = read_ncs(scan_ncs).instructions if scan_ncs.is_file() else []
scan_en_strings = {op.args[0] for op in scan_en_ops if op.ins_type.name == "CONSTS"}
check(
    {"No target within scanner range.", " (Lv. ", ") - HP ", " - AC ", "Dodge: ", "DR: ",
     "Resistances / Immunities: ", "Total Evasion", "Equipment DR (see the guide)",
     "none", "Critical Hits", "ov_scan_msg"} <= scan_en_strings
    and not {"Aucune cible a portee du scanner.", ") - PV ", " - CA ", "Esquive : ",
             "RD : ", "Resist. / immunites : ", "aucune"} & scan_en_strings
    and [(op.ins_type, op.args) for op in scan_en_ops if op.ins_type.name != "CONSTS"]
    == [(op.ins_type, op.args) for op in scan_fr_ops if op.ins_type.name != "CONSTS"],
    "Tactical Scan EN: compiled English result strings with the same actions and operands as the FR script",
)
check('if (oTarget == oPC) ExecuteScript("ov_scan_grant", oPC);' in core_txt and "OV_SP_SCAN" not in core_txt,
      "ov_inc_core: tactical scan grant delegates to the installer-compiled script for the PC")
scan_grant_tsl = (SRC / "ov_scan_grant_tsl.nss").read_text(encoding="ascii")
check((OVR / "ov_scan_grant.ncs").is_file()
      and scan_grant_tsl.count("#2DAMEMORY0#") == 1
      and "#include" not in scan_grant_tsl
      and "OBJECT_SELF != GetFirstPC() || !GetIsPlayerMadeCharacter(OBJECT_SELF)" in scan_grant_tsl
      and "!GetHasSpell(nScan, OBJECT_SELF)) GrantSpell(nScan, OBJECT_SELF)" in scan_grant_tsl,
      "ov_scan_grant: standalone 2DA row template with a PC-only grant and an existing-spell guard")
check(all(f"int Ov_Best{name}(int nPcLvl)" in core_txt
          for name in ("BossRD", "MandoImm", "SoldierImm", "AssnDodge", "AssnRef", "BeastRD")),
      "ov_inc_core: bestiary formulas factored into Ov_Best* (single source for passives and scanner)")

# =========================================================================
# CUSTOM FEAT ICONS & RENAMED STAT SPECIALIZATIONS (18 feats, 6 trees)
# =========================================================================
expected_custom_icons = {
    "MOD_GAMORREAN_1":   ("if_gamorrean01", "Raffinement Gamorréen I"),
    "MOD_GAMORREAN_2":   ("if_gamorrean02", "Raffinement Gamorréen II"),
    "MOD_GAMORREAN_3":   ("if_gamorrean03", "Raffinement Gamorréen III"),
    "MOD_ECHANI_1":      ("if_echani01",    "Techniques Echanis I"),
    "MOD_ECHANI_2":      ("if_echani02",    "Techniques Echanis II"),
    "MOD_ECHANI_3":      ("if_echani03",    "Techniques Echanis III"),
    "MOD_KRAITH_CON_1":  ("if_zabrak01",    "Résilience Zabrak I"),
    "MOD_KRAITH_CON_2":  ("if_zabrak02",    "Résilience Zabrak II"),
    "MOD_KRAITH_CON_3":  ("if_zabrak03",    "Résilience Zabrak III"),
    "MOD_GAND_1":        ("if_gand01",      "Chasseur de prime Gand I"),
    "MOD_GAND_2":        ("if_gand02",      "Chasseur de prime Gand II"),
    "MOD_GAND_3":        ("if_gand03",      "Chasseur de prime Gand III"),
    "MOD_MATUKAI_SAG_1": ("if_ithorian01",  "Sérénité Ithorienne I"),
    "MOD_MATUKAI_SAG_2": ("if_ithorian02",  "Sérénité Ithorienne II"),
    "MOD_MATUKAI_SAG_3": ("if_ithorian03",  "Sérénité Ithorienne III"),
    "MOD_NOMI_1":        ("if_twilek01",    "Grâce twi'lek I"),
    "MOD_NOMI_2":        ("if_twilek02",    "Grâce twi'lek II"),
    "MOD_NOMI_3":        ("if_twilek03",    "Grâce twi'lek III"),
}
custom_icons_2da_ok = all(
    len(resref) <= 16 and ft.get_row(fids[lbl]).get_string("icon") == resref
    for lbl, (resref, _nm) in expected_custom_icons.items()
)
check(custom_icons_2da_ok, "feat.2da binds all 18 stat-tree feats to custom icons (if_gamorrean/echani/zabrak/gand/ithorian/twilek 01..03, <=16 chars)")
custom_names_tlk_ok = all(
    tlk.get(int(ft.get_row(fids[lbl]).get_string("name"))).text == exp_nm
    for lbl, (_resref, exp_nm) in expected_custom_icons.items()
)
check(custom_names_tlk_ok, "dialog.tlk has all 18 updated FR stat-tree names (Gamorréen, Echanis, Zabrak, Gand, Ithorienne, twi'lek)")
custom_icons_tga_ok = True
for resref, _nm in expected_custom_icons.values():
    tga_path = OVR / f"{resref}.tga"
    if not tga_path.exists():
        custom_icons_tga_ok = False
        break
    hdr = tga_path.read_bytes()[:18]
    tpc_obj = read_tpc(tga_path)
    if not (len(hdr) == 18 and hdr[2] == 2 and hdr[16] == 32 and hdr[17] == 0x08 and tpc_obj.dimensions() == (32, 32)):
        custom_icons_tga_ok = False
        break
check(custom_icons_tga_ok, "All 18 custom feat .tga icons exist in Override/ as valid 32x32 32-bit uncompressed BGRA TGAs (KotOR 2 & KSE safe)")

expected_reassigned_vanilla_icons = {
    "MOD_DOUBLE_WEAPON_1": "if_sfoc2wep01", "MOD_DOUBLE_WEAPON_2": "if_sfoc2wep02", "MOD_DOUBLE_WEAPON_3": "if_sfoc2wep03",
    "MOD_SPEC_LASER_1":    "if_sfoclsab01", "MOD_SPEC_LASER_2":    "if_sfoclsab02", "MOD_SPEC_LASER_3":    "if_sfoclsab03",
    "MOD_ARMOR_MED_1":     "if_mcraftar01", "MOD_ARMOR_MED_2":     "if_mcraftar02", "MOD_ARMOR_MED_3":     "if_mcraftar03",
    "MOD_SPEC_PRIM_1":     "if_mcraftwp01", "MOD_SPEC_PRIM_2":     "if_mcraftwp02", "MOD_SPEC_PRIM_3":     "if_mcraftwp03",
}
reassigned_vanilla_ok = all(
    ft.get_row(fids[lbl]).get_string("icon") == resref
    for lbl, resref in expected_reassigned_vanilla_icons.items()
)
check(reassigned_vanilla_ok, "feat.2da binds 4 deduplicated vanilla 3-rank icon triplets (sfoc2wep, sfoclsab, mcraftar, mcraftwp)")

# =========================================================================
# CRAFTABLE WEAPON PRICES & ADD_COST INTEGRITY
# =========================================================================
check(u_adapt.cost == 0 and u_adapt.add_cost == 0,
      f"ov_gam_adapt.uti has cost=0 and add_cost=0 (got cost={u_adapt.cost}, add_cost={u_adapt.add_cost})")

expected_craft_prices = {
    "w_melee_05": 100, "w_blaste_05": 100, "w_blaste_06": 100,
    "w_melee_06": 150, "w_melee_07": 150, "w_melee_09": 150, "w_melee_14": 150,
    "w_melee_ww_base": 150, "w_brifle_05": 150, "w_brifle_10": 150,
    "w_melee_15": 200, "w_brifle_13": 200, "w_brifle_hr_base": 200,
}
ic_tbl = read_2da(OVR / "itemcreate.2da")
ic_weapons = [
    ic_tbl.get_row(i).get_string("label").strip().lower()
    for i in range(len(ic_tbl))
    if ic_tbl.get_row(i).get_string("label").strip().lower().startswith(("w_melee", "w_blaste", "w_brifle"))
]
all_ic_cost_synced = (
    len(ic_weapons) == 28
    and all(
        (OVR / f"{rr}.uti").exists()
        and read_uti(OVR / f"{rr}.uti").cost == read_uti(OVR / f"{rr}.uti").add_cost
        for rr in ic_weapons
    )
)
check(all_ic_cost_synced, f"All {len(ic_weapons)} craftable weapons in itemcreate.2da have cost == add_cost in Override/")
all_13_prices_ok = all(
    read_uti(OVR / f"{rr}.uti").cost == price and read_uti(OVR / f"{rr}.uti").add_cost == price
    for rr, price in expected_craft_prices.items()
)
check(all_13_prices_ok, "All 13 harmonized Niv. 1 craftable base weapons match exact cost == add_cost grid (100/150/200 cr)")

# =========================================================================
# ARMOR ITEMS : 20 STAT VARIANTS & 54 HARMONIZED PRICES (Cost == AddCost)
# =========================================================================
import csv as _csv
from paths import CSV_FR_DIR as _CSV_FR_DIR

expected_armor_stats_20 = {
    "a_light_09":  {0: 2},          # FOR +2
    "a_light_10":  {2: 2},          # CON +2
    "a_light_13":  {3: 2},          # INT +2
    "a_light_14":  {0: 2, 2: 1},    # FOR +2, CON +1
    "a_medium_11": {4: 2},          # SAG +2
    "a_medium_12": {5: 2},          # CHA +2
    "a_medium_13": {1: 2, 3: 1},    # DEX +2, INT +1
    "a_medium_14": {2: 2},          # CON +2
    "a_medium_15": {0: 2},          # FOR +2 (Revalorisation palier 15)
    "a_heavy_09":  {3: 2},          # INT +2
    "a_heavy_10":  {5: 2},          # CHA +2
    "a_heavy_12":  {2: 2, 0: 1},    # CON +2, FOR +1
    "a_heavy_14":  {1: 2, 4: 1},    # DEX +2, SAG +1
    "a_heavy_15":  {4: 2, 3: 1},    # SAG +2, INT +1
    "a_robe_10":   {2: 1},          # CON +1
    "a_robe_13":   {1: 2},          # DEX +2
    "a_robe_14":   {1: 2},          # DEX +2
    "a_robe_17":   {3: 2},          # INT +2
    "a_robe_18":   {3: 2},          # INT +2
    "a_robe_20":   {5: 3, 4: 2},    # CHA +3, SAG +2 (Plafonnement + Revalorisation)
}
bad_armor_stats = []
for rr, want_stats in expected_armor_stats_20.items():
    p_uti = OVR / f"{rr}.uti"
    if not p_uti.exists():
        bad_armor_stats.append((rr, "missing"))
        continue
    u_arm = read_uti(p_uti)
    got_stats = {p.subtype: p.cost_value for p in u_arm.properties if p.property_name == 0}
    if any(got_stats.get(sub) != val for sub, val in want_stats.items()):
        bad_armor_stats.append((rr, got_stats, want_stats))
check(not bad_armor_stats, f"All 20 armor/robe stat variants & revalorisations applied cleanly (bad={bad_armor_stats[:3]})")

armor_prices_csv: dict[str, int] = {}
with open(_CSV_FR_DIR / "Kotor 2 - rééquilibrage - Armures items.csv", encoding="utf-8-sig", newline="") as _fh:
    _rows = list(_csv.reader(_fh))
_hdr = {c.strip(): i for i, c in enumerate(_rows[0])}
for _r in _rows[1:]:
    if not _r or not _r[0].strip():
        continue
    _chg = _r[_hdr["Changement (mod)"]].strip() if len(_r) > _hdr["Changement (mod)"] else ""
    _m = re.search(r"Prix harmonis[eé]\s*:\s*(\d+)\s*cr", _chg, re.IGNORECASE)
    if _m:
        armor_prices_csv[_r[0].strip().lower()] = int(_m.group(1))
bad_armor_prices = []
for rr, exp_p in armor_prices_csv.items():
    p_uti = OVR / f"{rr}.uti"
    if not p_uti.exists():
        bad_armor_prices.append((rr, "missing"))
        continue
    u_arm = read_uti(p_uti)
    if u_arm.cost != exp_p or u_arm.add_cost != exp_p:
        bad_armor_prices.append((rr, u_arm.cost, u_arm.add_cost, exp_p))
check(len(armor_prices_csv) == 58 and not bad_armor_prices,
      f"All {len(armor_prices_csv)} harmonized armor/robe prices match cost == add_cost == CSV (bad={bad_armor_prices[:3]})")

# =========================================================================
# LOT 3 : 5 ARMES T3 DE MAÎTRE, BOUTIQUES .UTM, w_blaste_30 & a_robe_29
# =========================================================================
t3_specs = {
    "ov_w_dbl_t3": (6,  2, 7000, "Double-lame de maître",       "Masterwork Double-Bladed Sword"),
    "ov_w_ssw_t3": (4,  2, 6500, "Épée courte de maître",       "Masterwork Short Sword"),
    "ov_w_vsw_t3": (3,  3, 7500, "Vibro-épée de maître",        "Masterwork Vibrosword"),
    "ov_w_bow_t3": (19, 3, 7500, "Arbalète wookiee de maître",  "Masterwork Bowcaster"),
    "ov_w_ion_t3": (15, 1, 6000, "Blaster à ions de maître",    "Masterwork Ion Blaster"),
}
t3_ok = True
for rr, (bi, ulvl, price, n_fr, n_en) in t3_specs.items():
    p_u = OVR / f"{rr}.uti"
    if not p_u.exists():
        t3_ok = False
        break
    u = read_uti(p_u)
    if not (u.base_item == bi and u.upgrade_level == ulvl and u.cost == price and u.add_cost == price
            and u.name.get(Language.FRENCH, Gender.MALE) == n_fr
            and u.name.get(Language.ENGLISH, Gender.MALE) == n_en):
        t3_ok = False
        break
check(t3_ok, "All 5 T3 masterwork weapons exist with exact baseitem, ulvl, cost==add_cost, and EN+FR names")

ic_lbls = {ic_tbl.get_row(i).get_string("label").strip().lower(): ic_tbl.get_row(i).get_string("level") for i in range(len(ic_tbl))}
icm_tbl = read_2da(OVR / "itemcreatemira.2da")
icm_lbls = {icm_tbl.get_row(i).get_string("label").strip().lower(): icm_tbl.get_row(i).get_string("level") for i in range(len(icm_tbl))}
check(all(ic_lbls.get(rr) == "20" and icm_lbls.get(rr) == "20" for rr in t3_specs),
      "itemcreate.2da & itemcreatemira.2da include all 5 T3 masterwork weapons at level 20")
check(all(any(e["res_2m"] == rr for e in swap_map) for rr in ("ov_w_dbl_t3", "ov_w_vsw_t3", "ov_w_bow_t3")),
      "All 3 2H/Double T3 masterwork weapons have Gamorrean 1M mirrors in gamorrean_swap_map")

utm_expected = {
    "kexsstore001": ["ov_w_dbl_t3", "ov_w_ssw_t3"],
    "kodinstore":   ["ov_w_ion_t3"],
    "store_adum001":["ov_w_ion_t3", "ov_w_bow_t3"],
    "store_adum":   ["ov_w_vsw_t3"],
    "margar_store": ["ov_w_vsw_t3", "ov_w_dbl_t3"],
    "store_geg":    ["ov_w_bow_t3", "ov_w_ssw_t3"],
}
utms_ok = True
for utm_rr, items in utm_expected.items():
    p_utm = OVR / f"{utm_rr}.utm"
    if not p_utm.exists():
        utms_ok = False
        break
    g = read_gff(p_utm)
    il = g.root.get_list("ItemList")
    inv = {str(il.at(i).get_resref("InventoryRes")).lower() for i in range(len(il))}
    if not all(it in inv for it in items):
        utms_ok = False
        break
check(utms_ok, "All 6 endgame TSLRCM merchant .utm stores exist in Override/ and stock the 5 T3 masterwork weapons")

u_b30 = read_uti(OVR / "w_blaste_30.uti")
b30_props = {(p.property_name, p.subtype, p.cost_value) for p in u_b30.properties}
check(u_b30.upgrade_level == 0
      and (11, 12, 9) in b30_props and (38, 0, 4) in b30_props
      and (28, 0, 0) in b30_props and (critical_first + 8, 0, 8) in b30_props,
      "w_blaste_30 (Freedon Nadd Blaster) has ulvl=0, +1d10 Energy, +4 Atk, Keen, Massive Criticals +1d8")

u_r29 = read_uti(OVR / "a_robe_29.uti")
r29_stats = {p.subtype: p.cost_value for p in u_r29.properties if p.property_name == 0}
r29_ac = [p.cost_value for p in u_r29.properties if p.property_name == 1]
r29_has_malus = any(p.property_name in (18, 19, 20, 21) for p in u_r29.properties)
r29_has_ds = any(p.property_name == 43 and p.subtype == 3 for p in u_r29.properties)
check(r29_stats == {0: 3, 2: 2} and r29_ac == [3] and not r29_has_malus and r29_has_ds
      and u_r29.cost == 24000 and u_r29.add_cost == 24000,
      "a_robe_29 (Crado's Robe) has STR+3, CON+2, AC+3, no penalty, Dark Side restriction, cost==add_cost==24000")

# =========================================================================
# BUG-001 : CRISTAL PERSONNEL (upgrade.2da + c_q_cryst_change + encodage uint8)
# =========================================================================
up_tbl = read_2da(OVR / "upgrade.2da")
up_map = {
    up_tbl.get_row(i).get_string("template").strip().lower(): (
        up_tbl.get_row(i).get_string("label").strip(),
        up_tbl.get_row(i).get_string("upgradetype").strip(),
    )
    for i in range(len(up_tbl))
}
expected_crys = [f"ov_crys_{t}_{s1}{s2}" for t in (1, 2, 3) for s1 in range(6) for s2 in range(6) if s1 != s2]
check(all(up_map.get(rr) == ("questcrystal", "0") for rr in expected_crys),
      f"BUG-001: upgrade.2da registers all {len(expected_crys)} ov_crys_* personal crystals (label=questcrystal, upgradetype=0)")
c_cryst_ncs = OVR / "c_q_cryst_change.ncs"
c_cryst_src = (SRC / "c_q_cryst_change.nss").read_text(encoding="latin1")
a_cryst_src = (SRC / "a_q_cryst_change.nss").read_text(encoding="latin1")
check(c_cryst_ncs.exists() and c_cryst_ncs.stat().st_size >= 200
      and '"ov_crys_"' in c_cryst_src and "Ov_FindPersonalCrystalInInv" in c_cryst_src,
      "BUG-001: c_q_cryst_change.ncs compiled and checks ov_crys_* / qcrystal_* in PC inventory (fixes Kreia loop)")
check("100 + ((nTier - 1) * 36) + (nBest1 * 6) + nBest2" in a_cryst_src
      and "(nTier * 100)" not in a_cryst_src,
      "BUG-001: a_q_cryst_change encodes 000_Quest_Crystal in uint8-safe range 101..207 (no Tier 3 byte overflow)")

# =========================================================================
# BUG-003 : ICÔNES PORTRAIT (SetEffectIcon) & VFX COURTS VANILLA SUR BUFFS
# =========================================================================
check("eB = SetEffectIcon(eB, nBIc);" in pow_txt
      and "VFX_PRO_FORCE_ARMOR" in pow_txt and "VFX_PRO_FORCE_SHIELD" in pow_txt
      and "eE = SetEffectIcon(eE, nEIc);" in pow_txt and "VFX_PRO_RESIST_ELEMENTS" in pow_txt
      and "eB = SetEffectIcon(eB, nBMIc);" in pow_txt and "EffectVisualEffect(nBMVfx)" in pow_txt
      and "eV = SetEffectIcon(eV, nVIc);" in pow_txt and "eSc = SetEffectIcon(eSc, nScIc);" in pow_txt
      and "eF = SetEffectIcon(eF, nFIc);" in pow_txt,
      "BUG-003: Force Barrier, Energy Resist, Battle Meditation, Valor, Enlightenment, Scar & Fury apply vanilla SetEffectIcon + short VFX")

# =========================================================================
# ARMURES DE BASE CRAFTABLES NIV. 1 (ov_a_robe/light/med/heavy_base)
# =========================================================================
base_armor_specs = [
    ("ov_a_robe_base",  35, 9, 1, 0,  60, "2", True),
    ("ov_a_light_base", 38, 3, 1, 1,  80, "3", False),
    ("ov_a_med_base",   40, 5, 1, 6, 120, "4", False),
    ("ov_a_heavy_base", 42, 7, 1, 2, 160, "5", False),
]
base_armors_uti_ok = True
for rr, bi_id, bvar, tvar, ulvl, price, _sk, is_robe in base_armor_specs:
    p = OVR / f"{rr}.uti"
    if not p.exists():
        base_armors_uti_ok = False
        break
    u = read_uti(p)
    n_fr = u.name.get(Language.FRENCH, Gender.MALE) or ""
    n_en = u.name.get(Language.ENGLISH, Gender.MALE) or ""
    d_fr = u.description.get(Language.FRENCH, Gender.MALE) or ""
    d_en = u.description.get(Language.ENGLISH, Gender.MALE) or ""
    props = [(pr.property_name, pr.subtype, pr.cost_table, pr.cost_value) for pr in u.properties]
    props_ok = (len(props) == 0) if is_robe else ((20, 2, 20, 1) in props and (45, 6, 0, 0) in props and len(props) == 2)
    # Vérifier absence de duplication du texte d'ambiance dans le bloc catégorie
    fr_parts = d_fr.split("Catégorie : ")
    en_parts = d_en.split("Category: ")
    desc_ok = (
        len(fr_parts) == 2 and len(en_parts) == 2
        and len(fr_parts[0].strip()) > 40 and len(en_parts[0].strip()) > 40
        and fr_parts[0].strip() not in fr_parts[1]
        and en_parts[0].strip() not in en_parts[1]
    )
    if not (u.base_item == bi_id and u.body_variation == bvar and u.texture_variation == tvar
            and u.upgrade_level == ulvl and u.cost == price and u.add_cost == price
            and props_ok and n_fr and n_en and desc_ok):
        base_armors_uti_ok = False
        break
check(base_armors_uti_ok,
      "4 craftable Lv1 base armors (ov_a_robe/light/med/heavy_base) have exact baseitem/visual/ulvl/cost/props & clean FR/EN tags")

base_armors_2da_ok = True
for fn in ("itemcreate.2da", "itemcreatemira.2da"):
    tbl = read_2da(OVR / fn)
    rows_by_lbl = {tbl.get_row(i).get_string("label").strip().lower(): tbl.get_row(i) for i in range(len(tbl))}
    for rr, _bi, _bv, _tv, _ul, _pr, sk, _ir in base_armor_specs:
        row = rows_by_lbl.get(rr)
        if not row or row.get_string("group") != "4" or row.get_string("level") != "0" \
                or row.get_string("base_skill") != "5" or row.get_string("skill") != sk:
            base_armors_2da_ok = False
            break
check(base_armors_2da_ok,
      "itemcreate.2da & itemcreatemira.2da register all 4 ov_a_*_base recipes (grp=4, lvl=0, base_skill=5, Repair 2/3/4/5)")

# =========================================================================
# BUG-002 : DÉCOUPAGE EffectDamageIncrease/Decrease EN TRANCHES <= 5 (DAMAGE_BONUS_1..5)
# =========================================================================
k_inc_f_txt = (SRC / "k_inc_force.nss").read_text(encoding="latin1")
check("EffectDamageIncrease(nTotalDmg" not in core_txt
      and "int nChunk = (nRemDmg > 5) ? 5 : nRemDmg;" in core_txt
      and "EffectDamageIncrease(nBon," not in pow_txt
      and "EffectDamageDecrease(nBon," not in pow_txt
      and "int nChBM = (nRemBM > 5) ? 5 : nRemBM;" in pow_txt
      and "EffectDamageIncrease(nBonus)" not in k_inc_f_txt
      and "int nOvChInsp = (nOvRemInsp > 5) ? 5 : nOvRemInsp;" in k_inc_f_txt,
      "BUG-002: Ov_RefreshPassives, Battle Meditation & vanilla Inspire Followers VI chunk EffectDamageIncrease/Decrease into <=5 blocks")

# =========================================================================
# REFONTE DROÏDES (T3-M4, G0-T0, HK-47 — socle .2da/.utc, Console & 9×3)
# =========================================================================
from pykotor.resource.generics.utc import read_utc as _read_utc
cl_2da = read_2da(OVR / "classes.2da")
check(cl_2da.get_row(6).get_string("skillpointbase") == "2"
      and cl_2da.get_row(7).get_string("skillpointbase") == "3",
      "classes.2da: CombatDroid skillpointbase=2, ExpertDroid skillpointbase=3")

sk_2da = read_2da(OVR / "skills.2da")
check([sk_2da.get_row(i).get_string("drx_class") for i in range(8)] == ["1", "1", "0", "1", "0", "1", "1", "0"]
      and [sk_2da.get_row(i).get_string("drc_class") for i in range(8)] == ["0", "1", "0", "1", "0", "1", "0", "0"]
      and all(sk_2da.get_row(i).get_string("droidcanuse") == "0" for i in (2, 4, 7)),
      "skills.2da: drx_class=5/5, drc_class=3/5 (Demo/Vig/Rep), Stealth/Persuade/TreatInjury droidcanuse=0")

bi_drd = read_2da(OVR / "baseitems.2da")
check((bi_drd.get_row(66).get_string("baseac"), bi_drd.get_row(66).get_string("dexbonus")) == ("5", "10")
      and (bi_drd.get_row(67).get_string("baseac"), bi_drd.get_row(67).get_string("dexbonus")) == ("7", "5")
      and (bi_drd.get_row(68).get_string("baseac"), bi_drd.get_row(68).get_string("dexbonus")) == ("10", "1"),
      "baseitems.2da: droid platings 66/67/68 aligned C3 (5/+10, 7/+5, 10/+1)")

droid_banned_feats = [
    "MOD_GAMORREAN_1", "MOD_ECHANI_1", "MOD_KRAITH_CON_1", "MOD_GAND_1", "MOD_MATUKAI_SAG_1", "MOD_NOMI_1",
    "MOD_ARMOR_LIGHT_1", "MOD_ARMOR_MED_1", "MOD_ARMOR_HEAVY_1",
]
check(all(ft.get_row(fids[lbl]).get_string("drx_list") == "4" and ft.get_row(fids[lbl]).get_string("drc_list") == "4" for lbl in droid_banned_feats)
      and ft.get_row(185).get_string("drx_list") == "4" and ft.get_row(185).get_string("drc_list") == "4",
      "feat.2da: 6 organic Carac specs, MOD_ARMOR_*_1 & CLASS_SKILL_DEMOLITIONS hidden for droids")

# Ports d'armure sans cascade (4/5/6) + octrois Niv. 1 + 3 arbres d'armures ouverts I-III à tous les organiques
organic_list_cols = ("jgd_list", "jsn_list", "jcn_list", "jwm_list", "sma_list", "jwa_list", "sas_list", "jma_list", "sld_list", "sol_list", "sct_list", "scd_list", "tec_list")
prof_grants_want = {
    5: {"sol", "jcn", "scd", "sct"},
    6: {"sol", "jsn", "tec"},
    4: {"sol", "jgd"},
}
armor_prof_ok = True
for pid, want_g in prof_grants_want.items():
    pr = ft.get_row(pid)
    if pr.get_string("prereqfeat1") != "" or pr.get_string("prereqfeat2") != "" or pr.get_string("successor") != "" or pr.get_string("pips") != "1":
        armor_prof_ok = False
    if pr.get_string("drx_list") != "4" or pr.get_string("drc_list") != "4":
        armor_prof_ok = False
    for c in organic_list_cols:
        pref = c[:-5]
        exp_l = "3" if pref in want_g else "1"
        exp_g = "1" if pref in want_g else "-1"
        if pr.get_string(c) != exp_l or pr.get_string(f"{pref}_granted") != exp_g:
            armor_prof_ok = False
        if pref in ("jgd", "jsn", "jcn") and pr.get_string(f"{pref}_pc_granted") != exp_g:
            armor_prof_ok = False
check(armor_prof_ok, "feat.2da: armor proficiencies 4/5/6 decoupled (0 cascade) & exact Lv1 grants (sol=L+M+H, jgd=H, jsn/tec=M, jcn/scd/sct=L)")

armor_item_requirements = {
    38: "5", 39: "5", 98: "5", 102: "5",
    40: "6", 41: "6",
    42: "4", 43: "4",
    66: "", 67: "", 68: "",
}
for row, feat in armor_item_requirements.items():
    actual = [bi_drd.get_row(row).get_string(f"reqfeat{index}") for index in range(5)]
    check(actual == [feat, "", "", "", ""], f"BUG-006: baseitems.2da row {row} has the expected armor proficiency")

armor_trees_open_ok = all(
    all(ft.get_row(fids[f"MOD_ARMOR_{fam}_{rk}"]).get_string(c) == "1" for c in organic_list_cols)
    and ft.get_row(fids[f"MOD_ARMOR_{fam}_{rk}"]).get_string("drx_list") == "4"
    and ft.get_row(fids[f"MOD_ARMOR_{fam}_{rk}"]).get_string("drc_list") == "4"
    and ft.get_row(fids[f"MOD_ARMOR_{fam}_{rk}"]).get_string("orreqfeat0") == ""
    and ft.get_row(fids[f"MOD_ARMOR_{fam}_{rk}"]).get_string("orreqfeat1") == ""
    for fam in ("LIGHT", "MED", "HEAVY") for rk in (1, 2, 3)
)
check(armor_trees_open_ok, "feat.2da: all 3 armor trees (MOD_ARMOR_LIGHT/MED/HEAVY I-III) open to all organic classes, hidden for droids")

droid_unique_lbls = [f"MOD_{d}_UNIQUE_{r}" for d in ("T3", "G0T0", "HK47") for r in (1, 2, 3)]
check(all(lbl in fids and ft.get_row(fids[lbl]).get_string("allclassescanuse") == "0" for lbl in droid_unique_lbls),
      "feat.2da: all 9 unique droid feats (T3/G0-T0/HK-47 x 3 tiers) present & auto-granted only")

droid_utc_want = {
    "p_t3m4": (8, 14, 14, 17, 12, 11),
    "p_g0t0": (8, 14, 16, 18, 12, 12),
    "p_hk47": (12, 16, 14, 14, 10, 14),
}
droid_utc_ok = True
for rn, want in droid_utc_want.items():
    p_c = OVR / f"{rn}.utc"
    if not p_c.exists():
        droid_utc_ok = False
        break
    uc = _read_utc(p_c)
    if (uc.strength, uc.dexterity, uc.constitution, uc.intelligence, uc.wisdom, uc.charisma) != want:
        droid_utc_ok = False
        break
check(droid_utc_ok, "Droid companion .utc stats match spec (T3 8/14/14/17/12/11, G0-T0 8/14/16/18/12/12, HK-47 12/16/14/14/10/14)")

console_sp = sids.get("ITEM_ABILITY_DROID_CONSOLE", -1)
u_con_chk = read_uti(OVR / "ov_drd_console.uti") if (OVR / "ov_drd_console.uti").exists() else None
vanilla_shlds_untouched = all(
    not (OVR / f"{sh}.uti").exists()
    for sh in ("d_shield_01", "d_shield_02", "d_shield_03", "d_shield_04", "d_shield_05", "d_shield_06", "d_t3m4_03")
)
check(console_sp >= 0 and sp.get_row(console_sp).get_string("impactscript") == "ov_drd_menu"
      and u_con_chk is not None and u_con_chk.base_item == 75 and bool(u_con_chk.plot)
      and u_con_chk.cost == 0 and u_con_chk.add_cost == 0
      and len(u_con_chk.properties) == 1 and u_con_chk.properties[0].subtype == console_sp
      and u_con_chk.properties[0].cost_value == 13
      and vanilla_shlds_untouched,
      "ov_drd_console.uti (Plot=1, Cost=0, bi=75, unlimited use) & vanilla droid shields untouched")

console_grant = core_txt.partition("void Ov_EnsureDroidConsoles(object oPC)")[2].partition("\n}")[0]
party_tick = core_txt.partition("void Ov_PartyTick6s()")[2].partition("\n}")[0]
check("GetIsPlayerMadeCharacter(oPC)" in party_tick
      and "Ov_EnsureDroidConsoles(oPC);" in party_tick
      and "int nMissing = (bGranted ? nDroids : 3) - nEquipped;" in console_grant
      and "GetItemInSlot(INVENTORY_SLOT_BELT, oMember)" in console_grant
      and "GetItemStackSize(oItem)" in console_grant
      and re.search(
          r"if \(!GetIsObjectValid\(CreateItemOnObject\(sConsole, oPC, 1, TRUE\)\)\) return;"
          r".*SetLocalBoolean\(oPC, OV_BOOL_DRD_CONSOLES_GIVEN, TRUE\);",
          console_grant,
          re.S,
      ) is not None,
      "BUG-007: party heartbeat grants three interfaces and retries missing copies without duplicating equipped ones")

drd_dlgs_ok = True
for dn, exp_entries, exp_replies in (("ov_drd_conv.dlg", 6, 8), ("ov_drd_lvl.dlg", 33, 12)):
    p_d = OVR / dn
    if not p_d.exists():
        drd_dlgs_ok = False
        break
    gd = read_gff(p_d)
    el = gd.root.get_list("EntryList")
    rl = gd.root.get_list("ReplyList")
    if (gd.root.get_int32("ConversationType") != 1 or gd.root.get_string("VO_ID") != ""
            or len(el) != exp_entries or len(rl) != exp_replies
            or any(el.at(i).get_uint32("Delay") != 0 or el.at(i).get_locstring("Text").stringref < 0 for i in range(len(el)))
            or any(rl.at(i).get_uint32("Delay") != 0 or rl.at(i).get_locstring("Text").stringref < 0 for i in range(len(rl)))):
        drd_dlgs_ok = False
        break
check(drd_dlgs_ok, "ov_drd_conv.dlg (6 entries, 8 replies w/ nochg+per-droid quit) & ov_drd_lvl.dlg (3-step: 33 entries, 12 replies) valid COMPUTER DLGs")

hostile_sp_lbls = ("DROID_CAP_IEM", "DROID_CAP_BALISE", "DROID_CAP_ANCRE", "DROID_CAP_OPTIQUE", "DROID_CAP_CHAINE", "DROID_CAP_RAYON")
check(all(lbl in sids and sp.get_row(sids[lbl]).get_string("usertype") == "4"
          and sp.get_row(sids[lbl]).get_string("category") == "0x8000"
          and sp.get_row(sids[lbl]).get_string("hostilesetting") == "1"
          for lbl in hostile_sp_lbls),
      "spells.2da: 6 hostile droid capacities (usertype=4, 0x8000, hostilesetting=1) for 2nd enemy HUD slot")

dh_ok = all((OVR / f"ov_dh_{m:02d}.uti").exists() for m in range(1, 64))
if dh_ok:
    u63 = read_uti(OVR / "ov_dh_63.uti")
    dh_ok = (u63.base_item == 84 and len(u63.properties) == 6 and all(p.cost_value == 13 for p in u63.properties))
check(dh_ok, "63 invisible droid hostile hides ov_dh_01..63.uti (base_item=84, Unlimited_Use) generated")

eic_2da = read_2da(OVR / "effecticon.2da")
check(len(eic_2da) >= 120
      and eic_2da.get_row(114).get_string("label") == "DROID_CAP_DOME" and eic_2da.get_row(114).get_string("good") == "1"
      and eic_2da.get_row(115).get_string("label") == "DROID_CAP_NANOBOTS" and eic_2da.get_row(115).get_string("good") == "1"
      and all(eic_2da.get_row(r).get_string("good") == "0" for r in (116, 117, 118, 119)),
      "effecticon.2da: 6 custom droid effect icons 114..119 (2 good=1 buffs + 4 good=0 debuffs)")

drd_ncs_expected = [
    "ov_drd_menu", "ov_drd_end", "ov_drd_lend", "ov_drd_is_t3", "ov_drd_is_g0t0", "ov_drd_is_hk47",
    "ov_drd_t3_0", "ov_drd_g0_0", "ov_drd_hk_0",
    "ov_drd_nxt_t3", "ov_drd_nxt_g0", "ov_drd_nxt_hk",
    "ov_drd_c_wb", "ov_drd_a_wb",
    "ov_drd_c_lvl", "ov_drd_a_lvl", "ov_drd_lvl_chk",
    "ov_drd_cur0", "ov_drd_cur1", "ov_drd_lconf",
    *(f"ov_drd_c{i}" for i in (3, 4, 8)),
    *(f"ov_drd_u{i}" for i in range(1, 10)),
    *(f"ov_drd_lc{i}" for i in range(1, 10)),
    *(f"ov_drd_s{i}" for i in range(1, 10)),
]
missing_drd_ncs = [n for n in drd_ncs_expected if not (OVR / f"{n}.ncs").exists()]
check(not missing_drd_ncs, f"All {len(drd_ncs_expected)} droid overhaul .ncs scripts compiled (missing={missing_drd_ncs[:5]})")

inc_drd_src = (SRC / "ov_inc_droids.nss").read_text(encoding="latin1")
u3_src = (SRC / "ov_drd_u3.nss").read_text(encoding="latin1")
u4_src = (SRC / "ov_drd_u4.nss").read_text(encoding="latin1")
u6_src = (SRC / "ov_drd_u6.nss").read_text(encoding="latin1")
u8_src = (SRC / "ov_drd_u8.nss").read_text(encoding="latin1")
menu_src = (SRC / "ov_drd_menu.nss").read_text(encoding="latin1")
lvl_chk_src = (SRC / "ov_drd_lvl_chk.nss").read_text(encoding="latin1")
lconf_src = (SRC / "ov_drd_lconf.nss").read_text(encoding="latin1")
check("SetLocalBoolean(oE, OV_DRD_BOOL_OPTIC_FF, TRUE);" in u6_src
      and "GetLocalBoolean(oVictim, OV_DRD_BOOL_OPTIC_FF)" in core_txt
      and "GetHasFeat(59 + nSD, oAtk)" in core_txt
      and "if (nWantPen > nEstRD) nWantPen = nEstRD;" in core_txt
      and "int nWantPen = (nBalPen > nCutPen) ? nBalPen : nCutPen;" in core_txt
      and all(dt in u8_src for dt in ("DAMAGE_TYPE_BLASTER", "DAMAGE_TYPE_ELECTRICAL", "DAMAGE_TYPE_FIRE", "DAMAGE_TYPE_ION"))
      and "SetLocalBoolean(oPM, OV_DRD_BOOL_DOME_REFL, TRUE);" in u8_src
      and "GetLocalBoolean(oVictim, OV_DRD_BOOL_DOME_REFL)" in core_txt
      and "SetEffectIcon(" in u8_src and ", 114)" in u8_src
      and "SetEffectIcon(EffectRegenerate(1, 3.0), 115)" in inc_drd_src
      and "Ov_DroidSyncOffHide(" in inc_drd_src,
      "Droid Overhaul: balance fixes, portrait/journal SetEffectIcon (114..119) & hostile HUD sync")

# Audits B1-B7 & I1 : garde de camp, AssignCommand sur DelayCommand, anti-reentrance, zero slot brut
raw_slot_re = re.compile(r"\b(?:Get|Set)Local(?:Number|Boolean)\s*\([^,]+,\s*\d+")
drd_src_files = [SRC / "ov_inc_droids.nss", *(SRC / f"{n}.nss" for n in drd_ncs_expected)]
raw_slot_hits = [p.name for p in drd_src_files if raw_slot_re.search(p.read_text(encoding="latin1"))]
check(not raw_slot_hits, f"Droid Overhaul (B1-B4): zero raw LocalNumber/LocalBoolean slot numbers in droid scripts (hits={raw_slot_hits})")
check("if (Ov_IsPartyMember(oVictim) && GetLocalBoolean(oVictim, OV_DRD_BOOL_DOME_REFL)" in core_txt
      and "GetIsEnemy(oAtk, oVictim)" in core_txt
      and "if (!Ov_IsPartyMember(oVictim))" in core_txt
      and "if (!Ov_IsPartyMember(oDead) && Ov_DroidGetBaliseTier(oDead) == 3)" in core_txt
      and "Ov_DroidFindEnemyNear(oRef, oDead, 18.0)" in core_txt
      and "GetDamageDealtByType(DAMAGE_TYPE_UNIVERSAL)" in core_txt
      and "OV_DRD_BOOL_DMG_LOCK" in core_txt,
      "Droid Overhaul (B3/B4/B6/B7): camp guards, Balise III ally-relative transfer & OnDamaged re-entrancy guard")
check("AssignCommand(oD, DelayCommand(" in u3_src
      and "AssignCommand(oD, DelayCommand(" in u4_src
      and "AssignCommand(oD, DelayCommand(" in u8_src
      and "AssignCommand(oD, DelayCommand(3.0, Ov_DroidNanobotTick(" in inc_drd_src
      and "AssignCommand(oD, DelayCommand(3.0, Ov_DroidTurretTick(" in inc_drd_src
      and "OV_DRD_BOOL_LVL_PEND" in inc_drd_src and "OV_DRD_BOOL_LVL_PEND" in lvl_chk_src
      and "DelayCommand(30.0, DestroyObject(oTerm" not in menu_src
      and "DelayCommand(30.0, DestroyObject(oTerm" not in lvl_chk_src
      and "GetHitDice(" not in inc_drd_src and "GetLevelByPosition(1, oD)" in inc_drd_src
      and "SendMessageToPC(" not in inc_drd_src and "SendMessageToPC(" not in lconf_src,
      "Droid Overhaul (B5/I1): AssignCommand on DelayCommand in u3/u4/u8/ticks, no 30s term self-destruct, real class level, single lvl_chk chain & no debug")

# Arbitrages D1 & D2 : tourelle visible 8m (3/4 cibles), plafond DEX Optique, IEM 40/60/80 cap 100, HK-47 nTotalThreat, TLK resync
tur_utp = read_gff(OVR / "ov_drd_turret.utp")
plc_2da = read_2da(OVR / "placeables.2da")
tur_plc_id = sids.get("PLC_DROID_TURRET", -1)
t3_u1_desc = tlk.get(int(ft.get_row(fids["MOD_T3_UNIQUE_1"]).get_string("description"))).text
g0_u1_desc = tlk.get(int(ft.get_row(fids["MOD_G0T0_UNIQUE_1"]).get_string("description"))).text
check(tur_plc_id >= 0 and tur_utp.root.get_uint32("Appearance") == tur_plc_id
      and plc_2da.get_row(tur_plc_id).get_string("modelname") == "C_Turret01"
      and "float fRng = (nTier == 1) ? 15.0 : 8.0;" in inc_drd_src
      and "int nMaxHits = (nTier == 1) ? 1 : ((nTier == 2) ? 3 : 4);" in inc_drd_src
      and "Ov_DroidArmorDexCap(oE)" in u6_src
      and "(nEst * 40) / 100" in inc_drd_src and "(nEst * 60) / 100" in inc_drd_src
      and "(nEst * 80) / 100" in inc_drd_src and "if (nBonus > 100) nBonus = 100;" in inc_drd_src
      and "if (!bCritical || GetIsDead(oVictim)) return;" in core_txt
      and "if (nUsedHK < nCapHK && nCurHK < nMaxHK)" in core_txt
      and "Taris" not in t3_u1_desc and "Peragus" not in t3_u1_desc and "République" not in g0_u1_desc
      and all(tlk.get(sids[f"TLK_DROID_L{i}"]).text.startswith("[Voir détail]") for i in range(1, 10)),
      "Droid Overhaul (D1/D2): visible turret 8m (3/4 targets), Optic DEX cap, IEM 40/60/80(100), HK-47 shared verdict, TLK resync & [Voir détail] buttons")

# CAPSULE FUMIGÈNE TACTIQUE (ov_smoke_gren — Option B, Laboratoire Grenades / Démolition 8, cd 30 s)
chem_2da = read_2da(OVR / "chemicalcreate.2da")
chem_smoke = [
    chem_2da.get_row(i) for i in range(len(chem_2da))
    if chem_2da.get_row(i).get_string("label").lower() == "ov_smoke_gren"
]
smoke_sp = sids.get("OV_SP_SMOKE_GREN", -1)
smoke_uti = read_uti(OVR / "ov_smoke_gren.uti") if (OVR / "ov_smoke_gren.uti").exists() else None
smoke_src = (SRC / "ov_smoke_use.nss").read_text(encoding="latin1") if (SRC / "ov_smoke_use.nss").exists() else ""
check(len(chem_smoke) == 1
      and chem_smoke[0].get_string("skilllevel") == "8"
      and chem_smoke[0].get_string("group") == "3"
      and chem_smoke[0].get_string("base_skill") == "1",
      "chemicalcreate.2da: ov_smoke_gren recipe present (Grenades group=3, Demolitions base_skill=1, threshold=8)")
check(smoke_sp >= 0
      and sp.get_row(smoke_sp).get_string("usertype") == "4"
      and sp.get_row(smoke_sp).get_string("hostilesetting") == "0"
      and sp.get_row(smoke_sp).get_string("impactscript") == "ov_smoke_use"
      and smoke_uti is not None and smoke_uti.cost == 300 and smoke_uti.add_cost == 300 and smoke_uti.base_item == 53
      and len(smoke_uti.properties) == 1 and smoke_uti.properties[0].subtype == smoke_sp and smoke_uti.properties[0].cost_value == 1,
      "ov_smoke_gren.uti + OV_SP_SMOKE_GREN: self-cast single-use consumable (300 cr, hostilesetting=0, base_item=53)")
check(smoke_src != "" and (OVR / "ov_smoke_use.ncs").exists()
      and "OV_BOOL_SMOKE_CD" in smoke_src
      and "EffectInvisibility(INVISIBILITY_TYPE_NORMAL)" in smoke_src
      and "GetBaseItemType(oBelt) == 88" in smoke_src
      and "GetHasSpell(156, oU)" in smoke_src
      and "Ov_ApplyStealthAmbush(oU);" in smoke_src
      and "CancelCombat(" not in smoke_src,
      "ov_smoke_use.ncs: 30s cooldown, Invis NORMAL 6s, Option B Stealth_Unit/Spectre ambush & zero CancelCombat")

# RESTRICTION D'ARMURE GRADUELLE SUR 10 LIGNÉES (forbiditemmask ouvert au max L1 + fallback scripté + remboursement PF)
gradual_armor_lineages = [
    (("FORCE_POWER_SPEED_BURST", "FORCE_POWER_KNIGHT_SPEED", "FORCE_POWER_SPEED_MASTERY"), "0x003c", ("15", "30", "45")),
    (("FORCE_POWER_FORCE_PUSH", "FORCE_POWER_FORCE_WHIRLWIND", "FORCE_POWER_FORCE_WAVE"), "0x0000", ("15", "25", "40")),
    (("FORCE_POWER_FEAR", "FORCE_POWER_HORROR", "FORCE_POWER_INSANITY"), "0x0000", ("15", "25", "45")),
    (("FORCE_POWER_WOUND", "FORCE_POWER_CHOKE", "FORCE_POWER_KILL"), "0x0000", ("15", "30", "45")),
    (("FORCE_POWER_STUN", "FORCE_POWER_STASIS", "FORCE_POWER_MASS_STASIS"), "0x0000", ("15", "30", "50")),
    (("FORCE_POWER_SHOCK", "FORCE_POWER_LIGHTNING", "FORCE_POWER_FORCE_STORM"), "0x0030", ("15", "30", "50")),
    (("FORCE_POWER_DROID_STUN", "FORCE_POWER_DROID_DISABLE", "FORCE_POWER_DROID_DESTROY"), "0x0000", ("10", "20", "35")),
    (("FORCE_POWER_SLOW", "FORCE_POWER_AFFLICTION", "FORCE_POWER_PLAGUE"), "0x0000", ("15", "25", "35")),
    (("FORCE_POWER_FORCE_SCREAM", "FORCE_POWER_IMPROVED_FORCE_SCREAM", "FORCE_POWER_MASTER_FORCE_SCREAM"), "0x0030", ("15", "25", "40")),
    (("FORCE_POWER_BATTLE_MEDITATION_PC", "FORCE_POWER_IMPROVED_BATTLE_MEDITATION_PC", "FORCE_POWER_MASTER_BATTLE_MEDITATION_PC"), "0x0000", ("20", "35", "50")),
]
gradual_2da_ok = all(
    sp.get_row(sp_by_lbl[lbl]).get_string("forbiditemmask") == mask
    and sp.get_row(sp_by_lbl[lbl]).get_string("forcepoints") == fp
    for lbls, mask, fps in gradual_armor_lineages
    for lbl, fp in zip(lbls, fps)
)
sp1_src = (SRC / "k_sp1_generic.nss").read_text(encoding="latin1")
pow_src = (SRC / "ov_inc_powers.nss").read_text(encoding="latin1")
kinc_src = (SRC / "k_inc_force.nss").read_text(encoding="latin1")
check(gradual_2da_ok, "spells.2da: all 10 gradual armor power lineages (30 spells) match exact L1 max mask & FP costs")
check("Ov_ResolveArmorPowerFallback(" in sp1_src
      and "Ov_RefundArmorFallbackFP(" in sp1_src
      and "OV_EFFECTIVE_SPELL = nOvSp;" in sp1_src
      and "EffectHealForcePoints(nDiff)" in pow_src
      and "switch ((OV_EFFECTIVE_SPELL >= 0) ? OV_EFFECTIVE_SPELL : GetSpellId())" in kinc_src,
      "k_sp1_generic/ov_inc_powers/k_inc_force: gradual armor fallback & instant FP refund wired for custom + vanilla powers")
bm_block = pow_src[pow_src.find("if (nSpell == 138 || nSpell == 139 || nSpell == 140)"):pow_src.find("// 12. LANCER DE SABRE LASER")]
check("EffectSavingThrowIncrease(SAVING_THROW_ALL, nHalfCha)" in bm_block
      and "EffectSavingThrowDecrease(SAVING_THROW_ALL, nHalfCha)" in bm_block
      and "EffectAttackIncrease(nFullCha)" in bm_block
      and "Sp_CalcDuration((nSpell == 140) ? 30.0 : 20.0)" in bm_block
      and "EffectAttackDecrease(" not in bm_block
      and "EffectDamageDecrease(" not in bm_block
      and "if (nSpell == 140)" in pow_src[:pow_src.find("int Ov_GetBaseSpellFPCost")],
      "Battle Meditation I-III overhaul: +1/2 CHA 3 saves & regen (R1, 10m), +CHA Atk (R2, 15m), +1/2 CHA Dmg <=5 (R3, 30s), enemy -1/2 CHA 3 saves only, fallback 140->139/138")

# =========================================================================
# ABSENCE TOTALE DU TAG [Mod D20-Overhaul...] DANS dialog.tlk ET LES .uti
# =========================================================================
tlk_leaks = [i for i in range(len(tlk)) if "[Mod D20-Overhaul" in (tlk.get(i).text or "")]
uti_leaks: list[str] = []
for pf in sorted(OVR.glob("*.uti")):
    u = read_uti(pf)
    d_fr = u.description.get(Language.FRENCH, Gender.MALE) or ""
    d_en = u.description.get(Language.ENGLISH, Gender.MALE) or ""
    if "[Mod D20-Overhaul" in d_fr or "[Mod D20-Overhaul" in d_en:
        uti_leaks.append(pf.name)
check(not tlk_leaks, f"dialog.tlk: 0 remaining [Mod D20-Overhaul...] tag (leaks={tlk_leaks[:5]})")
check(not uti_leaks, f"Override/*.uti: 0 remaining [Mod D20-Overhaul...] tag in FR/EN descriptions (leaks={uti_leaks[:5]})")

# Logo d'écran d'accueil kotor2logo.tga (badge D20 Overhaul V. X.Y sous TSLRCM)
logo_p = OVR / "kotor2logo.tga"
logo_ok = False
if logo_p.exists():
    from PIL import Image
    _lim = Image.open(logo_p)
    _badge_px = sum(1 for y in range(768, 808, 2) for x in range(280, 744, 4) if _lim.getpixel((x, y))[0] > 180)
    logo_ok = (_lim.size == (1024, 1024) and _lim.mode == "RGBA" and _badge_px > 50)
check(logo_ok, "Override/kotor2logo.tga: 1024x1024 RGBA main menu logo with D20 Overhaul version badge")

# Descriptions individuelles par rang dans spells.2da / dialog.tlk (split \n---\n)
per_tier_ok = True
for lbls, _, _ in gradual_armor_lineages:
    refs = [int(sp.get_row(sp_by_lbl[lbl]).get_string("spelldesc")) for lbl in lbls]
    txts = [tlk.get(r).text for r in refs]
    if len(set(refs)) != len(lbls) or any("\n---\n" in t for t in txts) or not all(len(t) > 40 for t in txts):
        per_tier_ok = False
        break
check(per_tier_ok, "spells.2da/dialog.tlk: all 10 gradual lineages have distinct per-tier spelldesc StrRefs (no '---' leak)")

# Scaling DD des Mines posées par le groupe + correctifs FLASH_STUN & POISON_GAS (k_trp_generic.nss)
trp_src = (SRC / "k_trp_generic.nss").read_text(encoding="latin1")
check("int Ov_CalcMineDC(int nVanillaDC, int nDemoSkill)" in trp_src
      and "return (15 + nTier) + nLvl + nIntMod;" in trp_src
      and trp_src.count("nDC = Ov_CalcMineDC(nDC, nDemoSkill);") == 5
      and "WillSave(oTarget, 15)" not in trp_src
      and "WillSave(oTarget, nDC, SAVING_THROW_TYPE_MIND_AFFECTING)" in trp_src
      and "FortitudeSave(oTarget, nDC, SAVING_THROW_TYPE_POISON)" in trp_src,
      "k_trp_generic.nss: player mines DC = (15+Tier)+Niv+INT on all 5 types, FLASH_STUN uses nDC, POISON_GAS rolls FortitudeSave(nDC)")

# =========================================================================
# REFONTE DONS SECONDAIRES / UTILITAIRES (PRECISE_SHOT, QoL 196, 19 masqués + 6 nouveaux + 3 objets R2)
# =========================================================================
ps_ok = (
    ft.get_row(240).get_string("mincharlevel") == "1"
    and ft.get_row(241).get_string("mincharlevel") == "8"
    and ft.get_row(242).get_string("mincharlevel") == "15"
    and ft.get_row(242).get_string("successor") == ""
    and all(ft.get_row(fid).get_string(c) == "4" for fid in (243, 244) for c in ("sol_list", "sct_list", "scd_list", "jgd_list", "jsn_list", "jcn_list", "drx_list", "drc_list"))
    and all(ft.get_row(fid).get_string("sct_granted") == "" for fid in (243, 244))
)
check(ps_ok, "feat.2da: PRECISE_SHOT I-III at Lv 1/8/15, IV-V (243/244) hidden & Scout/Mira auto-grants removed")

qol_ok = (
    all(ft.get_row(143).get_string(c) == "4" for c in ("sol_list", "jgd_list", "jsn_list", "jcn_list", "drx_list", "drc_list"))
    and ft.get_row(196).get_string("mincharlevel") == "4"
    and ft.get_row(196).get_string("drx_list") == "4" and ft.get_row(196).get_string("drc_list") == "4"
    and all(ft.get_row(196).get_string(c) == "1" for c in ("sol_list", "sct_list", "scd_list", "tec_list", "jgd_list", "jsn_list", "jcn_list"))
    and "GrantFeat(143, oTarget);" in core_txt
    and "EffectMovementSpeedIncrease(99)" in core_txt
)
check(qol_ok, "Don QoL hors combat: 143 hidden, 196 organic Lv 4+, GrantFeat(143) + EffectMovementSpeedIncrease(99) out-of-combat only")

old19_hidden = all(
    ft.get_row(fid).get_string(c) == "4"
    for fid in (7, 10, 12, 13, 21, 22, 117, 118, 119, 120, 121, 122, 183, 184, 185, 186, 187, 188, 189)
    for c in ("sol_list", "jgd_list", "jsn_list", "jcn_list", "drx_list", "drc_list")
)
util6_ok = (
    all(k in fids and fids[k] >= 332 for k in ("MOD_INFILTRATOR_1", "MOD_INFILTRATOR_2", "MOD_SAPPER_1", "MOD_SAPPER_2", "MOD_EMISSARY_1", "MOD_EMISSARY_2"))
    and ft.get_row(fids["MOD_INFILTRATOR_2"]).get_string("mincharlevel") == "10"
    and ft.get_row(fids["MOD_INFILTRATOR_2"]).get_string("prereqfeat1") == str(fids["MOD_INFILTRATOR_1"])
    and ft.get_row(fids["MOD_INFILTRATOR_1"]).get_string("drx_list") == "1"
    and ft.get_row(fids["MOD_SAPPER_1"]).get_string("drc_list") == "1"
    and ft.get_row(fids["MOD_EMISSARY_1"]).get_string("drx_list") == "4"
    and ft.get_row(fids["MOD_EMISSARY_2"]).get_string("drc_list") == "4"
)
check(old19_hidden and util6_ok, "feat.2da: 19 legacy utility feats hidden & 6 new feats (Infiltrator/Sapper/Emissary I-II) added at 332..337")

util_assets_ok = True
for rr, bi_exp, sp_k, ncs_n, guard_feat in (
    ("ov_u_shield", 54, "OV_SP_INFIL_SHIELD", "ov_u_shield", "OV_INFIL_2"),
    ("ov_u_gren",   25, "OV_SP_SAPPER_GREN",  "ov_u_gren",   "OV_SAPPER_2"),
    ("ov_u_stim",   53, "OV_SP_EMISS_STIM",   "ov_u_stim",   "OV_EMISS_2"),
):
    up = OVR / f"{rr}.uti"
    np = OVR / f"{ncs_n}.ncs"
    sp_src = (SRC / f"{ncs_n}.nss").read_text(encoding="latin1") if (SRC / f"{ncs_n}.nss").exists() else ""
    if not (up.exists() and np.exists() and np.stat().st_size > 500 and sp_k in sids):
        util_assets_ok = False
        break
    uu = read_uti(up)
    if not (uu.base_item == bi_exp and uu.cost == 0 and uu.add_cost == 0
            and any(p.property_name == 10 and p.subtype == sids[sp_k] and p.cost_value == 13 for p in uu.properties)
            and f"GetHasFeat({guard_feat}, oU)" in sp_src):
        util_assets_ok = False
        break
check(util_assets_ok, "Utility R2 infinite items: ov_u_shield/gren/stim (.uti + spells.2da + .ncs) compiled with 0 cr, Unlimited_Use & GetHasFeat guard")

# Ataru C (remplacement portable de la forme 261 : ligne 300 OV_FORM_SABER_IV_ATARU + 6 NCS + marque -5 Atq 60s)
ataru_idx = sids.get("OV_FORM_SABER_IV_ATARU")
ataru_row_ok = (
    isinstance(ataru_idx, int)
    and ataru_idx >= 300
    and ataru_idx < len(sp)
    and sp.get_row(ataru_idx).get_string("label") == "OV_FORM_SABER_IV_ATARU"
    and sp.get_row(ataru_idx).get_string("usertype") == "6"
    and sp.get_row(ataru_idx).get_string("formmask") == "0x40"
    and sp.get_row(ataru_idx).get_string("impactscript") == "ov_ataru_use"
    and sp.get_row(261).get_string("usertype") == "0"
    and sp.get_row(261).get_string("formmask") == ""
)
ataru_ncs_ok = all(
    (OVR / f"{nm}.ncs").exists() and (OVR / f"{nm}.ncs").stat().st_size > 100
    for nm in ("ov_ataru_use", "a_give_form", "a_set_form", "c_chkform", "c_chkform_next", "c_pc_form")
)
core_src = (SRC / "ov_inc_core.nss").read_text(encoding="latin1") if (SRC / "ov_inc_core.nss").exists() else ""
ataru_code_ok = (
    "Ov_IsAtaruActive(" in core_src
    and "EffectBlasterDeflectionDecrease(4)" in core_src
    and "EffectAttackDecrease(5)" in core_src
    and "IMMUNITY_TYPE_ATTACK_DECREASE" in core_src
    and "[D20-Ataru]" not in core_src
)
check(ataru_row_ok and ataru_ncs_ok and ataru_code_ok,
      f"Ataru C portable (spells.2da row {ataru_idx}, row 261 masked, 6 NCS compiled, -2 AC / -4 defl / -5 Atq 60s single mark)")

print(f"\n=== VERIFICATION SUMMARY: {len(passed)} PASSED, {len(errors)} FAILED ===")
if errors:
    print("FAILURES:")
    for e in errors:
        print("  [FAIL]", e)
    sys.exit(1)
else:
    print("ALL CHECKS PASSED 100%!")
