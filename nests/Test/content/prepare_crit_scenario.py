"""Préparateur déterministe de scénarios de validation des critiques portables (`000099 - TEST_AUTO`).

Exécuter avec `.venv\\Scripts\\python.exe` :
  .\\.venv\\Scripts\\python.exe nests/Test/content/prepare_crit_scenario.py etabli --name "CRIT_WB" --clean-inv --inv ov1m_055 u_m_edge_01 u_m_cell_04 u_m_edge_03 --feats 297 298 251 252 253 --str 24 --pc-hp 500 --npc-tag g_droid_mine_02 --npc-hp 500 --npc-ac 10 --npc-dex 10 --components 500 --chemicals 500
  .\\.venv\\Scripts\\python.exe nests/Test/content/prepare_crit_scenario.py avant-combat --name "CRIT_BLASTER_LOWAC" --equip right=w_blaste_03+keen --feats 251 252 253 --dex 24 --pc-hp 500 --npc-tag sith_boarder --npc-hp 600 --npc-ac 10 --npc-nat-ac 0 --npc-dex 10 --teleport 52.8 52.5 1.80 --face 53.05 48.16

Sécurité absolue :
  - Appelle `prepare_save._assert_safe_target(TARGET_DIR)` avant toute écriture.
  - Ne modifie JAMAIS `000000..000008` ni aucun autre dossier de `cloudsaves/`.
  - Ne modifie JAMAIS `mods/overhaul/Override/`.
"""

from __future__ import annotations

import argparse
import math
import shutil
import sys
from pathlib import Path
from typing import Any

from pykotor.common.language import LocalizedString
from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import (
    GFFFieldType,
    GFFList,
    GFFStruct,
    bytes_gff,
    read_gff,
    write_gff,
)
from pykotor.resource.type import ResourceType

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
for p_add in (str(SCRIPT_DIR), str(REPO_ROOT / "tools" / "utilitaire")):
    if p_add not in sys.path:
        sys.path.insert(0, p_add)

from kotor2_utilitaire.editor.archive import replace_resources  # noqa: E402
import prepare_save  # noqa: E402
import sector_map  # noqa: E402

OVERRIDE_DIR = REPO_ROOT / "mods" / "overhaul" / "Override"

# Slots d'équipement Odyssey (struct_id = 1 << slot_index)
EQUIP_SLOT_IDS: dict[str, int] = {
    "head": 0x01,
    "tete": 0x01,
    "body": 0x02,
    "corps": 0x02,
    "hands": 0x08,
    "gants": 0x08,
    "right": 0x10,
    "mainhand": 0x10,
    "arme_droite": 0x10,
    "left": 0x20,
    "offhand": 0x20,
    "arme_gauche": 0x20,
    "left_arm": 0x80,
    "right_arm": 0x100,
    "implant": 0x200,
    "belt": 0x400,
    "ceinture": 0x400,
}


def _find_uti_path(resref: str) -> Path:
    name = f"{resref.strip().lower()}.uti"
    p = OVERRIDE_DIR / name
    if p.is_file():
        return p
    # Repli sur le dossier Override du jeu installé (items vanilla non modifiés ex. a_gloves_01)
    game_ov = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II\override") / name
    if game_ov.is_file():
        return game_ov
    raise FileNotFoundError(f"Template UTI introuvable : {resref!r}")


def _extract_vanilla_uti(resref: str) -> GFFStruct | None:
    """Charge un UTI depuis le jeu (chitin.key + Override) via pykotor si absent en fichier libre."""
    from pykotor.extract.installation import Installation

    game_dir = Path(r"D:\SteamLibrary\steamapps\common\Knights of the Old Republic II")
    inst = Installation(game_dir)
    res = inst.resource(resref.strip().lower(), ResourceType.UTI)
    if res is None:
        return None
    return read_gff(res.data).root


def _load_item_template(resref: str) -> GFFStruct:
    try:
        return read_gff(_find_uti_path(resref)).root
    except FileNotFoundError:
        s = _extract_vanilla_uti(resref)
        if s is not None:
            return s
        raise


def _parse_item_spec(spec: str) -> tuple[str, list[str], int]:
    """Parse 'w_melee_11+keen+mc:83:13@2' -> (resref, ['keen', 'mc:83:13'], stack_size)."""
    stack = 1
    if "@" in spec:
        spec, s_qty = spec.rsplit("@", 1)
        stack = max(1, int(s_qty))
    parts = [p.strip() for p in spec.split("+") if p.strip()]
    return parts[0].lower(), parts[1:], stack


def _add_property(
    props: GFFList,
    *,
    prop_name: int,
    subtype: int = 0,
    cost_table: int = 0,
    cost_value: int = 0,
    param1: int = 255,
    param1_val: int = 0,
    upgrade_type: int = 255,
) -> None:
    pr = props.add(0)
    pr.set_uint16("PropertyName", int(prop_name))
    pr.set_uint16("Subtype", int(subtype))
    pr.set_uint8("CostTable", int(cost_table))
    pr.set_uint16("CostValue", int(cost_value))
    pr.set_uint8("Param1", int(param1))
    pr.set_uint8("Param1Value", int(param1_val))
    pr.set_uint8("ChanceAppear", 100)
    pr.set_uint8("UsesPerDay", 255)
    pr.set_uint8("Useable", 0)
    pr.set_uint8("UpgradeType", int(upgrade_type))
    pr.set_uint8("PropUpgrade", 255)


def _clone_properties(src: GFFStruct) -> GFFList:
    dst = GFFList()
    if not src.exists("PropertiesList"):
        return dst
    for p in src.get_list("PropertiesList"):
        _add_property(
            dst,
            prop_name=int(p.acquire("PropertyName", 0)),
            subtype=int(p.acquire("Subtype", 0)),
            cost_table=int(p.acquire("CostTable", 0)),
            cost_value=int(p.acquire("CostValue", 0)),
            param1=int(p.acquire("Param1", 255)),
            param1_val=int(p.acquire("Param1Value", 0)),
            upgrade_type=int(p.acquire("UpgradeType", 255)),
        )
    return dst


def _build_item_struct(
    spec: str,
    *,
    struct_id: int = 0,
    include_object_id: bool = False,
    object_id: int = 0x7F000001,
) -> GFFStruct:
    resref, mods, stack_size = _parse_item_spec(spec)
    tpl = _load_item_template(resref)

    item = GFFStruct(struct_id)
    if include_object_id:
        item.set_uint32("ObjectId", int(object_id))
    item.set_int32("BaseItem", int(tpl.acquire("BaseItem", 0)))
    item.set_string("Tag", str(tpl.acquire("Tag", resref)))
    item.set_uint8("Identified", 1)

    for loc_field in ("Description", "DescIdentified", "LocalizedName"):
        if tpl.exists(loc_field):
            item.set_locstring(loc_field, tpl.get_locstring(loc_field))
        else:
            item.set_locstring(loc_field, LocalizedString(-1))

    item.set_uint16("StackSize", int(stack_size))
    item.set_uint8("Stolen", 0)
    item.set_uint32("Upgrades", int(tpl.acquire("Upgrades", 0)) if tpl.exists("Upgrades") else 0)
    item.set_uint8("UpgradeLevel", int(tpl.acquire("UpgradeLevel", 0)))
    for i in range(6):
        item.set_int32(f"UpgradeSlot{i}", -1)
    item.set_uint8("Dropable", 1)
    item.set_uint8("Pickpocketable", 0)
    item.set_uint8("ModelVariation", int(tpl.acquire("ModelVariation", 1)))
    if not include_object_id:
        item.set_uint8("BodyVariation", int(tpl.acquire("BodyVariation", 0)))
        item.set_uint8("TextureVar", int(tpl.acquire("TextureVar", 0)))
    item.set_uint8("Charges", int(tpl.acquire("Charges", 0)))
    item.set_uint8("MaxCharges", int(tpl.acquire("Charges", 0)))
    item.set_uint32("Cost", int(tpl.acquire("Cost", 0)))
    item.set_uint32("AddCost", int(tpl.acquire("AddCost", 0)))
    item.set_uint8("Plot", 0)

    props = _clone_properties(tpl)
    for mod in mods:
        low = mod.lower()
        if low == "keen":
            if not any(int(p.acquire("PropertyName", -1)) == 28 for p in props):
                _add_property(props, prop_name=28, subtype=0, cost_table=0, cost_value=0)
        elif low.startswith("mc:"):
            _, prop_id, cost_val = low.split(":")
            _add_property(props, prop_name=int(prop_id), subtype=0, cost_table=4, cost_value=int(cost_val))
        elif low.startswith("prop:"):
            vals = [int(v) for v in low.split(":")[1:]]
            while len(vals) < 4:
                vals.append(0)
            _add_property(props, prop_name=vals[0], subtype=vals[1], cost_table=vals[2], cost_value=vals[3])
        elif low == "nomc":
            kept = GFFList()
            for p in props:
                pn = int(p.acquire("PropertyName", -1))
                if pn == 49 or (70 <= pn <= 354):
                    continue
                _add_property(
                    kept,
                    prop_name=pn,
                    subtype=int(p.acquire("Subtype", 0)),
                    cost_table=int(p.acquire("CostTable", 0)),
                    cost_value=int(p.acquire("CostValue", 0)),
                    param1=int(p.acquire("Param1", 255)),
                    param1_val=int(p.acquire("Param1Value", 0)),
                    upgrade_type=int(p.acquire("UpgradeType", 255)),
                )
            props = kept
        elif low == "nokeen":
            kept = GFFList()
            for p in props:
                pn = int(p.acquire("PropertyName", -1))
                if pn == 28:
                    continue
                _add_property(
                    kept,
                    prop_name=pn,
                    subtype=int(p.acquire("Subtype", 0)),
                    cost_table=int(p.acquire("CostTable", 0)),
                    cost_value=int(p.acquire("CostValue", 0)),
                    param1=int(p.acquire("Param1", 255)),
                    param1_val=int(p.acquire("Param1Value", 0)),
                    upgrade_type=int(p.acquire("UpgradeType", 255)),
                )
            props = kept
        elif low == "clearprops":
            props = GFFList()
        else:
            raise ValueError(f"Modificateur d'objet inconnu : {mod!r}")
    item.set_list("PropertiesList", props)

    for pos_f in ("XPosition", "YPosition", "ZPosition", "XOrientation", "YOrientation", "ZOrientation"):
        item.set_single(pos_f, 0.0)
    item.set_uint8("NonEquippable", 0)
    item.set_uint8("NewItem", 0)
    item.set_uint8("DELETING", 0)
    return item


def _patch_character(
    char_struct: GFFStruct,
    *,
    hp: int | None = None,
    stats: dict[str, int],
    feats: list[int],
    remove_feats: list[int],
    spells: list[int],
    current_form: int | None,
    equip_specs: list[tuple[str, str]],
    clear_equip: bool,
    jedi_class: int | None = None,
    teleport_xy: tuple[float, float] | None = None,
    teleport_z: float | None = None,
    face_xy: tuple[float, float] | None = None,
) -> dict[str, Any]:
    report: dict[str, Any] = {}
    if hp is not None:
        for f in ("HitPoints", "CurrentHitPoints", "MaxHitPoints"):
            if char_struct.exists(f):
                char_struct.set_int16(f, int(hp))
        report["hp"] = int(hp)

    for k, v in stats.items():
        if v is not None:
            char_struct.set_uint8(k, int(v))
            report[k] = int(v)

    if feats or remove_feats:
        fl = char_struct.get_list("FeatList") if char_struct.exists("FeatList") else GFFList()
        existing = [int(f.acquire("Feat", -1)) for f in fl]
        rem_set = set(remove_feats)
        new_fl = GFFList()
        kept_ids: set[int] = set()
        for fid in existing:
            if fid >= 0 and fid not in rem_set and fid not in kept_ids:
                entry = new_fl.add(1)
                entry.set_uint16("Feat", fid)
                kept_ids.add(fid)
        for fid in feats:
            if fid not in kept_ids:
                entry = new_fl.add(1)
                entry.set_uint16("Feat", int(fid))
                kept_ids.add(fid)
        char_struct.set_list("FeatList", new_fl)
        report["feats_added"] = [f for f in feats if f not in existing]
        report["feats_removed"] = [f for f in remove_feats if f in existing]

    if jedi_class is not None and char_struct.exists("ClassList"):
        cl = char_struct.get_list("ClassList")
        if len(cl) > 0:
            cl[0].set_int32("Class", int(jedi_class))
            char_struct.set_list("ClassList", cl)
            report["class0"] = int(jedi_class)

    if spells and char_struct.exists("ClassList"):
        cl = char_struct.get_list("ClassList")
        if len(cl) > 0:
            c0 = cl[0]
            kl = c0.get_list("KnownList0") if c0.exists("KnownList0") else GFFList()
            known = {int(s.acquire("Spell", -1)) for s in kl}
            added_sp: list[int] = []
            for sid in spells:
                if sid not in known:
                    se = kl.add(3)
                    se.set_uint16("Spell", int(sid))
                    known.add(sid)
                    added_sp.append(sid)
            c0.set_list("KnownList0", kl)
            char_struct.set_list("ClassList", cl)
            report["spells_added"] = added_sp

    if current_form is not None and char_struct.exists("CurrentForm"):
        ft = char_struct.what_type("CurrentForm")
        if ft == GFFFieldType.UInt32:
            char_struct.set_uint32("CurrentForm", int(current_form))
        else:
            char_struct.set_int32("CurrentForm", int(current_form))
        report["current_form"] = int(current_form)

    if clear_equip or equip_specs:
        eql = GFFList() if clear_equip else (
            char_struct.get_list("Equip_ItemList") if char_struct.exists("Equip_ItemList") else GFFList()
        )
        # Remplacer les slots explicitement demandés
        req_slot_ids = {EQUIP_SLOT_IDS[slot_name] for slot_name, _ in equip_specs}
        kept_eq = GFFList()
        for existing_item in eql:
            if existing_item.struct_id not in req_slot_ids:
                kept_eq._structs.append(existing_item)
        oid = 0x7F010000
        equipped_desc: list[str] = []
        for slot_name, spec in equip_specs:
            sid = EQUIP_SLOT_IDS[slot_name]
            built = _build_item_struct(spec, struct_id=sid, include_object_id=True, object_id=oid)
            oid += 1
            kept_eq._structs.append(built)
            equipped_desc.append(f"{slot_name}={spec}")
        char_struct.set_list("Equip_ItemList", kept_eq)
        report["equipped"] = equipped_desc

    if teleport_xy is not None:
        tx, ty = float(teleport_xy[0]), float(teleport_xy[1])
        char_struct.set_single("XPosition", tx)
        char_struct.set_single("YPosition", ty)
        if teleport_z is not None:
            char_struct.set_single("ZPosition", float(teleport_z))
        if face_xy is not None:
            dx = float(face_xy[0]) - tx
            dy = float(face_xy[1]) - ty
            norm = math.hypot(dx, dy)
            if norm > 1e-4:
                char_struct.set_single("XOrientation", dx / norm)
                char_struct.set_single("YOrientation", dy / norm)
        report["teleported"] = [round(tx, 3), round(ty, 3)]
    return report


def _patch_inventory(
    inv_gff: Any,
    *,
    clean_inv: bool,
    inv_specs: list[str],
) -> int:
    il = GFFList() if clean_inv else (
        inv_gff.root.get_list("ItemList") if inv_gff.root.exists("ItemList") else GFFList()
    )
    for spec in inv_specs:
        built = _build_item_struct(spec, struct_id=0, include_object_id=False)
        il._structs.append(built)
    inv_gff.root.set_list("ItemList", il)
    return len(il)


def _patch_npcs(
    git_gff: Any,
    *,
    npc_tag: str | None,
    npc_hp: int | None,
    npc_ac: int | None,
    npc_nat_ac: int | None,
    npc_dex: int | None,
    npc_str: int | None,
    npc_con: int | None,
    npc_keep_first_near: tuple[float, float] | None,
    npc_banish_far: bool,
    npc_crit_immune: bool,
    move_first_npc: tuple[float, float, float] | None = None,
    npc_disarm: bool = False,
) -> int:
    if not npc_tag or not git_gff.root.exists("Creature List"):
        return 0
    cl = git_gff.root.get_list("Creature List")
    target_low = npc_tag.strip().lower()
    modified = 0
    for c in cl:
        tag = str(c.acquire("Tag", "")).strip().lower()
        if tag != target_low:
            continue
        if modified == 0 and move_first_npc is not None:
            c.set_single("XPosition", float(move_first_npc[0]))
            c.set_single("YPosition", float(move_first_npc[1]))
            c.set_single("ZPosition", float(move_first_npc[2]))
        if npc_disarm and c.exists("Equip_ItemList"):
            eql = c.get_list("Equip_ItemList")
            kept = GFFList()
            for eq in eql:
                if eq.struct_id not in (0x10, 0x20):
                    kept._structs.append(eq)
            c.set_list("Equip_ItemList", kept)
        if npc_hp is not None:
            for f in ("HitPoints", "CurrentHitPoints", "MaxHitPoints"):
                if c.exists(f):
                    c.set_int16(f, int(npc_hp))
        if npc_ac is not None and c.exists("ArmorClass"):
            c.set_int16("ArmorClass", int(npc_ac))
        if npc_nat_ac is not None and c.exists("NaturalAC"):
            c.set_uint8("NaturalAC", int(npc_nat_ac))
        if npc_dex is not None and c.exists("Dex"):
            c.set_uint8("Dex", int(npc_dex))
        if npc_str is not None and c.exists("Str"):
            c.set_uint8("Str", int(npc_str))
        if npc_con is not None and c.exists("Con"):
            c.set_uint8("Con", int(npc_con))
        if npc_crit_immune and c.exists("Equip_ItemList"):
            # Ajouter ou créer une peau créature portant IMMUNITY_TYPE_CRITICAL_HIT (prop 37, subtype 0)
            eql = c.get_list("Equip_ItemList")
            hide = next((x for x in eql if x.struct_id == 0x20000), None)
            if hide is None:
                hide = _build_item_struct("g_i_crhide008", struct_id=0x20000, include_object_id=True, object_id=0x7F020000 + modified)
                eql._structs.append(hide)
            pl = hide.get_list("PropertiesList") if hide.exists("PropertiesList") else GFFList()
            _add_property(pl, prop_name=37, subtype=0, cost_table=0, cost_value=0)
            hide.set_list("PropertiesList", pl)
            c.set_list("Equip_ItemList", eql)
        modified += 1
    git_gff.root.set_list("Creature List", cl)
    return modified


def parse_kv_equip(raw_list: list[str]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for entry in raw_list:
        if "=" not in entry:
            raise ValueError(f"Format --equip invalide (attendu slot=resref[+mods]) : {entry!r}")
        slot, spec = entry.split("=", 1)
        sk = slot.strip().lower()
        if sk not in EQUIP_SLOT_IDS:
            raise ValueError(f"Slot inconnu {sk!r}. Valides : {sorted(EQUIP_SLOT_IDS)}")
        out.append((sk, spec.strip()))
    return out


def main() -> int:
    p = argparse.ArgumentParser(description="Prépare un scénario de validation critiques sur 000099 - TEST_AUTO")
    p.add_argument("source", help="avant-combat | etabli | dossier cloudsaves")
    p.add_argument("--name", required=True)
    p.add_argument("--solo", action="store_true", default=True)
    p.add_argument("--clean-inv", action="store_true", help="Vider inventory.res avant d'injecter --inv")
    p.add_argument("--inv", nargs="*", default=[], help="Liste d'objets à ajouter à inventory.res (resref[+keen][+mc:prop:cost][@qty])")
    p.add_argument("--clear-equip", action="store_true", help="Vider Equip_ItemList du PJ avant --equip")
    p.add_argument("--equip", nargs="*", default=[], help="Équipement PJ slot=resref[+keen][+mc:prop:cost]")
    p.add_argument("--feats", nargs="*", type=int, default=[], help="Dons à ajouter")
    p.add_argument("--remove-feats", nargs="*", type=int, default=[], help="Dons à retirer")
    p.add_argument("--spells", nargs="*", type=int, default=[], help="Pouvoirs/formes (ex. 261 Ataru, 262 Shien, 264 Juyo)")
    p.add_argument("--current-form", type=int, default=None, help="Forme de sabre active (CurrentForm)")
    p.add_argument("--jedi-class", type=int, default=None, help="Remplacer ClassList[0].Class (ex. 4=Jedi Consular, 5=Guardian)")
    p.add_argument("--pc-hp", type=int, default=None)
    p.add_argument("--str", dest="stat_str", type=int, default=None)
    p.add_argument("--dex", dest="stat_dex", type=int, default=None)
    p.add_argument("--con", dest="stat_con", type=int, default=None)
    p.add_argument("--int", dest="stat_int", type=int, default=None)
    p.add_argument("--wis", dest="stat_wis", type=int, default=None)
    p.add_argument("--cha", dest="stat_cha", type=int, default=None)
    p.add_argument("--components", type=int, default=None)
    p.add_argument("--chemicals", type=int, default=None)
    p.add_argument("--npc-tag", default=None)
    p.add_argument("--npc-hp", type=int, default=None)
    p.add_argument("--npc-ac", type=int, default=None)
    p.add_argument("--npc-nat-ac", type=int, default=None)
    p.add_argument("--npc-dex", type=int, default=None)
    p.add_argument("--npc-str", type=int, default=None)
    p.add_argument("--npc-con", type=int, default=None)
    p.add_argument("--npc-crit-immune", action="store_true")
    p.add_argument("--move-first-npc", nargs=3, type=float, default=None, metavar=("NX", "NY", "NZ"))
    p.add_argument("--npc-disarm", action="store_true")
    p.add_argument("--pc-hitdie", type=int, default=None)
    p.add_argument("--teleport", nargs=3, type=float, default=None, metavar=("X", "Y", "Z"))
    p.add_argument("--face", nargs=2, type=float, default=None, metavar=("FX", "FY"))
    p.add_argument("--map-out", default=str(sector_map.DEFAULT_MAP_JSON))
    args = p.parse_args()

    label, src = prepare_save.resolve_source(args.source)
    target = prepare_save.TARGET_DIR
    prepare_save._assert_safe_target(target)
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(src, target)

    _, area_name, last_module = prepare_save.set_save_name(target, args.name)
    prepare_save.set_solo_mode(target, True)

    pt_path = target / "PARTYTABLE.res"
    if pt_path.is_file() and (args.components is not None or args.chemicals is not None):
        pt_gff = read_gff(pt_path)
        if args.components is not None:
            pt_gff.root.set_uint32("PT_ITEM_COMPONEN", int(args.components))
        if args.chemicals is not None:
            pt_gff.root.set_uint32("PT_ITEM_CHEMICAL", int(args.chemicals))
        write_gff(pt_gff, pt_path)

    sav_path = target / "SAVEGAME.sav"
    sav_bytes = sav_path.read_bytes()
    sav_erf = read_erf(sav_bytes)
    top_replacements: dict[tuple[str, object], bytes] = {}

    # 1. Inventaire partagé
    inv_count = -1
    if args.clean_inv or args.inv:
        inv_res = next(r for r in sav_erf if str(r.resref).lower() == "inventory" and r.restype.extension == "res")
        inv_gff = read_gff(inv_res.data)
        inv_count = _patch_inventory(inv_gff, clean_inv=args.clean_inv, inv_specs=args.inv)
        top_replacements[(str(inv_res.resref).lower(), inv_res.restype)] = bytes_gff(inv_gff)

    equip_specs = parse_kv_equip(args.equip)
    stats = {
        k: v
        for k, v in (
            ("Str", args.stat_str),
            ("Dex", args.stat_dex),
            ("Con", args.stat_con),
            ("Int", args.stat_int),
            ("Wis", args.stat_wis),
            ("Cha", args.stat_cha),
        )
        if v is not None
    }
    tx_ty = (args.teleport[0], args.teleport[1]) if args.teleport else None
    tz = args.teleport[2] if args.teleport else None
    fxy = (args.face[0], args.face[1]) if args.face else None

    # 2. Module actif : reveal map, PC vivant (Mod_PlayerList[0]), PNJ (GIT)
    mod_res = next(
        r for r in sav_erf if str(r.resref).lower() == last_module.lower() and r.restype.extension == "sav"
    )
    mod_bytes = bytes(mod_res.data)
    mod_erf = read_erf(mod_bytes)
    mod_replacements: dict[tuple[str, object], bytes] = {}

    ifo_res = next(r for r in mod_erf if r.restype.extension == "ifo")
    ifo_gff = read_gff(ifo_res.data)
    plist = ifo_gff.root.get_list("Mod_PlayerList")
    if args.pc_hitdie is not None and plist[0].exists("LvlStatList"):
        lsl = plist[0].get_list("LvlStatList")
        for st in lsl:
            if st.exists("LvlStatHitDie"):
                st.set_uint8("LvlStatHitDie", int(args.pc_hitdie))
        plist[0].set_list("LvlStatList", lsl)
    pc_report = _patch_character(
        plist[0],
        hp=args.pc_hp,
        stats=stats,
        feats=args.feats,
        remove_feats=args.remove_feats,
        spells=args.spells,
        current_form=args.current_form,
        equip_specs=equip_specs,
        clear_equip=args.clear_equip,
        jedi_class=args.jedi_class,
        teleport_xy=tx_ty,
        teleport_z=tz,
        face_xy=fxy,
    )
    ifo_gff.root.set_list("Mod_PlayerList", plist)
    mod_replacements[(str(ifo_res.resref).lower(), ifo_res.restype)] = bytes_gff(ifo_gff)

    git_res = next(r for r in mod_erf if r.restype.extension == "git")
    git_gff = read_gff(git_res.data)
    if git_gff.root.exists("AreaMap"):
        am = git_gff.root.get_struct("AreaMap")
        sz = int(am.acquire("AreaMapDataSize", 0))
        if sz > 0:
            am.set_binary("AreaMapData", b"\xff" * sz)
            git_gff.root.set_struct("AreaMap", am)
    npc_count = _patch_npcs(
        git_gff,
        npc_tag=args.npc_tag,
        npc_hp=args.npc_hp,
        npc_ac=args.npc_ac,
        npc_nat_ac=args.npc_nat_ac,
        npc_dex=args.npc_dex,
        npc_str=args.npc_str,
        npc_con=args.npc_con,
        npc_keep_first_near=None,
        npc_banish_far=False,
        npc_crit_immune=args.npc_crit_immune,
        move_first_npc=tuple(args.move_first_npc) if args.move_first_npc else None,
        npc_disarm=args.npc_disarm,
    )
    mod_replacements[(str(git_res.resref).lower(), git_res.restype)] = bytes_gff(git_gff)

    new_mod_bytes = replace_resources(mod_bytes, mod_replacements)  # type: ignore[arg-type]
    top_replacements[(str(mod_res.resref).lower(), mod_res.restype)] = new_mod_bytes

    if args.pc_hitdie is not None:
        if plist[0].exists("LvlStatList"):
            pass
    # 3. Miroir pc.utc (pour cohérence)
    pc_res = next((r for r in sav_erf if str(r.resref).lower() == "pc" and r.restype.extension == "utc"), None)
    if pc_res is not None:
        pc_gff = read_gff(pc_res.data)
        _patch_character(
            pc_gff.root,
            hp=args.pc_hp,
            stats=stats,
            feats=args.feats,
            remove_feats=args.remove_feats,
            spells=args.spells,
            current_form=args.current_form,
            equip_specs=equip_specs,
            clear_equip=args.clear_equip,
            jedi_class=args.jedi_class,
            teleport_xy=None,
        )
        top_replacements[(str(pc_res.resref).lower(), pc_res.restype)] = bytes_gff(pc_gff)

    new_sav_bytes = replace_resources(sav_bytes, top_replacements)  # type: ignore[arg-type]
    sav_path.write_bytes(new_sav_bytes)

    map_out = Path(args.map_out)
    amap = sector_map.extract_area_map_from_save(target, out_json=map_out)
    prepare_save._touch_save_slot(target)

    print(f"[OK] Scenario pret : {args.name!r} (src={src.name}, mod={last_module}, secteur={amap.pc_initial.get('sector')})")
    print(f"     PC report     : {pc_report}")
    print(f"     Inv count     : {inv_count} | NPCs patches ({args.npc_tag}): {npc_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
