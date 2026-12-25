"""Préparateur déterministe des scénarios Ataru C (`000099 - TEST_AUTO`).

Exécuter avec `.venv\\Scripts\\python.exe` :
  .\\.venv\\Scripts\\python.exe nests/Test/content/prepare_ataru_scenario.py s1_bearer_first

Sécurité absolue :
  - Appelle `prepare_save._assert_safe_target(TARGET_DIR)` avant toute écriture.
  - Ne modifie JAMAIS `000000..000008` ni aucun autre dossier de `cloudsaves/`.
  - Ne modifie JAMAIS `mods/overhaul/Override/` ni `D:\\SteamLibrary\\...\\Override/`.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path
from typing import Any

from pykotor.common.language import LocalizedString
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import GFFFieldType, GFFList, bytes_gff, read_gff
from pykotor.resource.type import ResourceType

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
for p_add in (str(SCRIPT_DIR), str(REPO_ROOT / "tools" / "utilitaire")):
    if p_add not in sys.path:
        sys.path.insert(0, p_add)

from kotor2_utilitaire.editor.archive import replace_resources  # noqa: E402
import prepare_crit_scenario as pcs  # noqa: E402
import prepare_save  # noqa: E402

SRC_GAME6 = prepare_save.CLOUDSAVES_DIR / "000007 - Game6"
TARGET_DIR = prepare_save.TARGET_DIR


def _set_name(c: Any, text: str) -> None:
    ls = LocalizedString(-1)
    ls.set_data(0, 0, text)
    c.set_locstring("FirstName", ls)


def _clear_active_tree_slot(c: Any) -> None:
    if c.exists("SWVarTable"):
        sw = c.get_struct("SWVarTable")
        if sw.exists("ByteArray"):
            ba = sw.get_list("ByteArray")
            if len(ba) > 22:
                ba[22].set_uint8("Variable", 0)
                sw.set_list("ByteArray", ba)
                c.set_struct("SWVarTable", sw)


def _boost_hitdie(c: Any, hitdie: int = 100) -> None:
    if c.exists("LvlStatList"):
        ll = c.get_list("LvlStatList")
        for st in ll:
            st.set_uint8("LvlStatHitDie", int(hitdie))
        c.set_list("LvlStatList", ll)


def _set_party_solo(pt_root: Any, solo: bool) -> None:
    pt_root.set_uint8("PT_SOLO", 1 if solo else 0)


def _remove_saber_tree_conflicts(c: Any) -> None:
    # Retire les arbres concurrents (Gamorréen, Ambidextrie, Armures...) mais garde 43 (sabre laser)
    rem = list(range(245, 257)) + list(range(281, 290)) + list(range(297, 315)) + [113, 114, 115]
    pcs._patch_character(
        c,
        stats={},
        feats=[43],  # WEAPON_PROF_LIGHTSABER
        remove_feats=rem,
        spells=[],
        current_form=None,
        equip_specs=[],
        clear_equip=False,
    )


def _set_form_and_spells(c: Any, form_id: int, spells: list[int], *, force_jedi_class: int | None = None) -> None:
    if force_jedi_class is not None and c.exists("ClassList"):
        cl = c.get_list("ClassList")
        if len(cl) > 0:
            cl[0].set_int32("Class", int(force_jedi_class))
            c.set_list("ClassList", cl)
    pcs._patch_character(
        c,
        stats={},
        feats=[],
        remove_feats=[],
        spells=spells,
        current_form=None,
        equip_specs=[],
        clear_equip=False,
    )
    if c.exists("CurrentForm"):
        if c.what_type("CurrentForm") == GFFFieldType.UInt32:
            c.set_uint32("CurrentForm", int(form_id))
        else:
            c.set_int32("CurrentForm", int(form_id))
    else:
        c.set_uint32("CurrentForm", int(form_id))


def prepare_scenario(name: str, *, mode: str) -> dict[str, Any]:
    prepare_save._assert_safe_target(TARGET_DIR)
    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR)
    shutil.copytree(SRC_GAME6, TARGET_DIR)

    # Configurations par scénario
    solo = True
    pc_xy = (53.05, 49.45)
    face_xy = (53.05, 48.16)
    pc_form = 300
    pc_saber = "g_w_lghtsbr01"
    pc_dex = 18
    pc_str = 18
    atton_bearer = False
    atton_xy: tuple[float, float] | None = None
    a_xy = (53.05, 48.16)
    b_xy = (55.55, 47.85)
    a_hp = 600
    b_hp = 600
    a_ac = 10
    b_ac = 10

    if mode == "s1_bearer_first":
        # PC au corps-à-corps contre Sith A (53.05, 48.16), frappe immédiatement
        pc_xy = (53.05, 49.40)
        face_xy = a_xy
        solo = True
    elif mode == "s1_shooter_first":
        # PC à distance (~4.5 m) de Sith A (tireur blaster), laisse Sith A tirer en premier
        pc_xy = (53.05, 53.20)
        face_xy = a_xy
        solo = True
    elif mode == "s2_ally_1bearer":
        # Ilmiane (porteur) + Atton (NON porteur, placé tout près de Sith A pour que A attaque Atton)
        pc_xy = (53.05, 49.50)
        face_xy = a_xy
        solo = False
        atton_bearer = False
        atton_xy = (52.40, 49.30)
    elif mode == "s2_2bearers":
        # Ilmiane (porteur 1) + Atton (porteur 2, sabre + forme Ataru 300)
        pc_xy = (53.05, 49.50)
        face_xy = a_xy
        solo = False
        atton_bearer = True
        atton_xy = (55.55, 49.20)
    elif mode == "s3_expire_60s":
        # Solo, PC marque Sith A puis on stoppe l'attaque et on laisse tourner > 62 s
        pc_xy = (53.05, 49.40)
        face_xy = a_xy
        solo = True
        a_hp = 1200
        b_hp = 1200
    elif mode == "s3_early_removal":
        # Même setup propre pour tester retrait par changement de forme et par retrait du sabre
        pc_xy = (53.05, 49.40)
        face_xy = a_xy
        solo = True
        a_hp = 1200
        b_hp = 1200
    else:
        raise ValueError(f"Mode inconnu : {mode!r}")

    # 1. Mettre à jour savenfo.res (ligne 1 garantie dans Charger)
    nfo_path = TARGET_DIR / "savenfo.res"
    nfo = read_gff(nfo_path.read_bytes())
    nfo.root.set_string("SAVEGAMENAME", name)
    nfo.root.set_uint32("SAVENUMBER", 99)
    if nfo.root.exists("TIMESTAMP"):
        filetime_now = int((time.time() + 11644473600) * 10_000_000)
        nfo.root.set_uint64("TIMESTAMP", filetime_now)
    nfo_path.write_bytes(bytes_gff(nfo))

    # 2. Mettre à jour PARTYTABLE.res (solo + brouillard)
    pt_path = TARGET_DIR / "PARTYTABLE.res"
    pt = read_gff(pt_path.read_bytes())
    _set_party_solo(pt.root, solo)
    pt_path.write_bytes(bytes_gff(pt))

    # 3. Mettre à jour SAVEGAME.sav -> 005ebo.sav -> module.ifo + 005ebo.git + availnpc0.utc
    sav_path = TARGET_DIR / "SAVEGAME.sav"
    sav_bytes = sav_path.read_bytes()
    sav = read_erf(sav_bytes)
    sub_bytes = sav.get("005ebo", ResourceType.SAV)
    sub = read_erf(sub_bytes)

    # 3a. PC (Mod_PlayerList[0] dans module.ifo)
    ifo = read_gff(sub.get("module", ResourceType.IFO))
    pl = ifo.root.get_list("Mod_PlayerList")
    pc = pl[0]
    _boost_hitdie(pc, 100)
    _remove_saber_tree_conflicts(pc)
    _clear_active_tree_slot(pc)
    _set_form_and_spells(pc, pc_form, [258, 259, 300])
    pcs._patch_character(
        pc,
        hp=900,
        stats={"Str": pc_str, "Dex": pc_dex, "Con": 26},
        feats=[43],
        remove_feats=[],
        spells=[],
        current_form=None,
        equip_specs=[("right", pc_saber)],
        clear_equip=True,
        teleport_xy=pc_xy,
        teleport_z=1.80,
        face_xy=face_xy,
    )
    # Inventaire épuré : juste un sabre
    inv = GFFList()
    inv._structs.append(pcs._build_item_struct(pc_saber, struct_id=0, include_object_id=True, object_id=0x7F020001))
    pc.set_list("ItemList", inv)
    pl[0] = pc
    ifo.root.set_list("Mod_PlayerList", pl)

    # 3b. Créatures de 005ebo.git : garder uniquement [14] (Sith A) et [15] (Sith B)
    git_res = next(r for r in sub if r.restype == ResourceType.GIT)
    git = read_gff(git_res.data)
    cl = git.root.get_list("Creature List")
    for idx, c in enumerate(cl):
        tag = str(c.acquire("Tag", "")).lower()
        if idx == 14:
            _set_name(c, "Sith A")
            c.set_single("XPosition", float(a_xy[0]))
            c.set_single("YPosition", float(a_xy[1]))
            c.set_single("ZPosition", 1.80)
            c.set_uint8("Dex", 10)
            c.set_uint8("NaturalAC", int(a_ac))
            for f in ("HitPoints", "CurrentHitPoints", "MaxHitPoints"):
                if c.exists(f):
                    c.set_int16(f, int(a_hp))
        elif idx == 15:
            if mode == "s3_expire_60s":
                # Isoler un seul ennemi (Sith A) pour éviter le ping-pong de transfert A <-> B
                c.set_single("XPosition", 10.0)
                c.set_single("YPosition", 10.0)
                c.set_single("ZPosition", 1.80)
                c.set_list("Equip_ItemList", GFFList())
            else:
                _set_name(c, "Sith B")
                c.set_single("XPosition", float(b_xy[0]))
                c.set_single("YPosition", float(b_xy[1]))
                c.set_single("ZPosition", 1.80)
                c.set_uint8("Dex", 10)
                c.set_uint8("NaturalAC", int(b_ac))
                for f in ("HitPoints", "CurrentHitPoints", "MaxHitPoints"):
                    if c.exists(f):
                        c.set_int16(f, int(b_hp))
        elif "sith" in tag:
            # Éloigner et désarmer les autres Sith pour des logs 100 % propres
            c.set_single("XPosition", 10.0)
            c.set_single("YPosition", 10.0)
            c.set_single("ZPosition", 1.80)
            c.set_list("Equip_ItemList", GFFList())
    git.root.set_list("Creature List", cl)

    # 3c. Atton (availnpc0 dans SAVEGAME.sav) si mode non-solo
    sav_updates: dict[tuple[str, ResourceType], bytes] = {}
    if not solo:
        an_res = next(r for r in sav if str(r.resref).lower() == "availnpc0")
        atton = read_gff(an_res.data)
        _boost_hitdie(atton.root, 100)
        _remove_saber_tree_conflicts(atton.root)
        _clear_active_tree_slot(atton.root)
        if atton_bearer:
            _set_form_and_spells(atton.root, 300, [258, 300], force_jedi_class=4)
            atton_eq = [("right", "g_w_lghtsbr02")]
        else:
            _set_form_and_spells(atton.root, 0, [])
            atton_eq = [("right", "w_blaste_01")]
        pcs._patch_character(
            atton.root,
            hp=900,
            stats={"Str": 16, "Dex": 16, "Con": 26},
            feats=[43],
            remove_feats=[],
            spells=[],
            current_form=None,
            equip_specs=atton_eq,
            clear_equip=True,
            teleport_xy=atton_xy,
            teleport_z=1.80,
            face_xy=a_xy if not atton_bearer else b_xy,
        )
        sav_updates[(str(an_res.resref), an_res.restype)] = bytes_gff(atton)

    # Réassembler 005ebo.sav et SAVEGAME.sav
    new_sub = replace_resources(
        sub_bytes,
        {
            ("module", ResourceType.IFO): bytes_gff(ifo),
            (str(git_res.resref), ResourceType.GIT): bytes_gff(git),
        },
    )
    sav_updates[("005ebo", ResourceType.SAV)] = new_sub
    new_sav = replace_resources(sav_bytes, sav_updates)
    sav_path.write_bytes(new_sav)

    return {
        "name": name,
        "mode": mode,
        "solo": solo,
        "pc_xy": pc_xy,
        "pc_form": pc_form,
        "atton_bearer": atton_bearer,
        "atton_xy": atton_xy,
        "a_xy": a_xy,
        "b_xy": b_xy,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=[
        "s1_bearer_first",
        "s1_shooter_first",
        "s2_ally_1bearer",
        "s2_2bearers",
        "s3_expire_60s",
        "s3_early_removal",
    ])
    ap.add_argument("--name", default="")
    args = ap.parse_args()
    nm = args.name or f"ATARUC_{args.mode.upper()}"
    rep = prepare_scenario(nm, mode=args.mode)
    print(f"[OK] {rep}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
