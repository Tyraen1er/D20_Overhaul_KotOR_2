"""Backup horodaté automatique et écriture sûre des sauvegardes KotOR 2."""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import TYPE_CHECKING

from pykotor.common.language import LocalizedString
from pykotor.common.misc import ResRef
from pykotor.resource.formats.erf import bytes_erf, read_erf, write_erf
from pykotor.resource.formats.gff import (
    GFFFieldType,
    GFFList,
    GFFStruct,
    bytes_gff,
    read_gff,
    write_gff,
)
from pykotor.resource.type import ResourceType

if TYPE_CHECKING:
    from ..rules.loader import Ruleset
    from ..rules.reconstructor import CharacterBuild

BACKUP_ROOT_NAME = "_backups_d20_overhaul"


def create_backup(save_dir: Path, backup_root: Path | None = None) -> Path:
    """Crée un backup complet horodaté du dossier de sauvegarde avant toute écriture."""
    if not save_dir.is_dir():
        raise FileNotFoundError(f"Dossier de sauvegarde introuvable : {save_dir}")

    root = backup_root or (save_dir.parent / BACKUP_ROOT_NAME)
    root.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = root / f"{save_dir.name}_{stamp}"
    counter = 1
    while dest.exists():
        dest = root / f"{save_dir.name}_{stamp}_{counter}"
        counter += 1

    shutil.copytree(save_dir, dest)
    return dest


def _replace_savegame(save_dir: Path, original: bytes, updated: bytes) -> Path:
    """Sauvegarde le dossier puis remplace atomiquement son archive SAVEGAME.sav."""
    path = save_dir / "SAVEGAME.sav"
    temporary_path = None
    try:
        with NamedTemporaryFile(dir=save_dir.parent, suffix=".sav.tmp", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(updated)
        if path.read_bytes() != original:
            raise RuntimeError("SAVEGAME.sav a changé pendant la préparation de la réparation.")
        backup = create_backup(save_dir)
        if (backup / path.name).read_bytes() != original or path.read_bytes() != original:
            raise RuntimeError("SAVEGAME.sav a changé pendant la copie de sécurité.")
        temporary_path.replace(path)
        return backup
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def _set_int_preserving_type(struct: GFFStruct, label: str, value: int, default_type: GFFFieldType) -> None:
    """Écrit un entier en conservant le `GFFFieldType` déjà présent sur le champ."""
    ftype = struct.what_type(label) if struct.exists(label) else default_type
    if ftype == GFFFieldType.UInt8:
        struct.set_uint8(label, max(0, min(255, value)))
    elif ftype == GFFFieldType.Int8:
        struct.set_int8(label, max(-128, min(127, value)))
    elif ftype == GFFFieldType.UInt16:
        struct.set_uint16(label, max(0, min(65535, value)))
    elif ftype == GFFFieldType.Int16:
        struct.set_int16(label, max(-32768, min(32767, value)))
    elif ftype == GFFFieldType.UInt32:
        struct.set_uint32(label, max(0, value))
    else:
        struct.set_int32(label, value)


def _apply_build_to_creature_struct(
    struct: GFFStruct, build: CharacterBuild, ruleset: Ruleset
) -> None:
    """Applique un `CharacterBuild` sur un `GFFStruct` de créature SANS toucher `Experience`."""
    summary = build.final_summary(ruleset)
    abilities: dict[str, int] = summary["abilities"]  # type: ignore[assignment]
    classes: list[tuple[int, int]] = summary["classes"]  # type: ignore[assignment]
    feats: list[int] = summary["feats"]  # type: ignore[assignment]
    spells: list[int] = summary["spells"]  # type: ignore[assignment]
    skills: list[int] = summary["skills"]  # type: ignore[assignment]
    leftover_sp: int = summary["skill_points"]  # type: ignore[assignment]
    hp: int = summary["hit_points"]  # type: ignore[assignment]
    fp: int = summary["force_points"]  # type: ignore[assignment]
    fort: int = summary["fort_save"]  # type: ignore[assignment]
    ref: int = summary["ref_save"]  # type: ignore[assignment]
    will: int = summary["will_save"]  # type: ignore[assignment]

    # 0. Nom du personnage (uniquement si modifié explicitement par l'utilisateur)
    new_name = build.name.strip()
    if new_name and new_name != build.original_name:
        struct.set_locstring("FirstName", LocalizedString.from_english(new_name))
        if struct.exists("LastName"):
            struct.set_locstring("LastName", LocalizedString.from_invalid())

    # 1. Caractéristiques
    for key in ("Str", "Dex", "Con", "Int", "Wis", "Cha"):
        _set_int_preserving_type(struct, key, abilities[key], GFFFieldType.UInt8)

    # 2. PV, PF et jets de sauvegarde de base
    for field in ("HitPoints", "CurrentHitPoints", "MaxHitPoints"):
        _set_int_preserving_type(struct, field, hp, GFFFieldType.Int16)
    for field in ("ForcePoints", "CurrentForce", "MaxForcePoints"):
        if struct.exists(field) or fp > 0:
            _set_int_preserving_type(struct, field, fp, GFFFieldType.Int16)

    if struct.exists("FortSaveThrow"):
        _set_int_preserving_type(struct, "FortSaveThrow", fort, GFFFieldType.Int16)
    if struct.exists("RefSaveThrow"):
        _set_int_preserving_type(struct, "RefSaveThrow", ref, GFFFieldType.Int16)
    if struct.exists("WillSaveThrow"):
        _set_int_preserving_type(struct, "WillSaveThrow", will, GFFFieldType.Int16)

    # 3. SkillPoints & SkillList
    _set_int_preserving_type(struct, "SkillPoints", leftover_sp, GFFFieldType.UInt16)
    skill_list = GFFList()
    for rank in skills:
        s = skill_list.add(0)
        s.set_uint8("Rank", max(0, min(255, rank)))
    struct.set_list("SkillList", skill_list)

    # 4. FeatList
    feat_list = GFFList()
    for fid in feats:
        f = feat_list.add(1)
        f.set_uint16("Feat", fid)
    struct.set_list("FeatList", feat_list)

    # 5. ClassList (avec KnownList0 sur la première classe utilisateur de Force, ou la première classe)
    spell_holder_idx = 0
    for idx, (cid, _) in enumerate(classes):
        if ruleset.get_class(cid).is_force_user:
            spell_holder_idx = idx
            break

    class_list = GFFList()
    for idx, (cid, clvl) in enumerate(classes):
        c = class_list.add(2)
        c.set_int32("Class", cid)
        c.set_int16("ClassLevel", clvl)
        if idx == spell_holder_idx and spells:
            k_list = GFFList()
            for sid in spells:
                sp = k_list.add(3)
                sp.set_uint16("Spell", sid)
                sp.set_uint8("SpellFlags", 1)
                sp.set_uint8("SpellMetaMagic", 0)
            c.set_list("KnownList0", k_list)
    struct.set_list("ClassList", class_list)

    # 6. LvlStatList (reconstruit proprement pour le PC ou tout personnage ayant un historique)
    if build.is_pc or (struct.exists("LvlStatList") and len(struct.get_list("LvlStatList") or []) > 0):
        lsl = GFFList()
        for i, lb in enumerate(build.levels):
            entry = lsl.add(0)
            cdef = ruleset.get_class(lb.class_id)
            entry.set_uint8("LvlStatHitDie", max(1, min(255, cdef.hit_die)))
            entry.set_uint8("LvlStatForce", max(0, min(255, cdef.force_die)))
            entry.set_uint8("LvlStatClass", max(0, min(255, lb.class_id)))
            if lb.ability_inc is not None:
                entry.set_uint8("LvlStatAbility", max(0, min(5, lb.ability_inc)))
            rem_sp = max(0, build.skill_budget_at(i, ruleset))
            entry.set_uint16("SkillPoints", min(65535, rem_sp))

            sl = GFFList()
            for r in lb.skill_ranks:
                sr = sl.add(0)
                sr.set_uint8("Rank", max(0, min(255, r)))
            entry.set_list("SkillList", sl)

            fl = GFFList()
            lvl_feats = list(build.auto_granted_feats_at(i, ruleset))
            for fid in lb.chosen_feats:
                if fid not in lvl_feats:
                    lvl_feats.append(fid)
            for fid in lvl_feats:
                fr = fl.add(0)
                fr.set_uint16("Feat", fid)
            entry.set_list("FeatList", fl)

            if lb.chosen_spells:
                kl = GFFList()
                for sid in lb.chosen_spells:
                    kr = kl.add(0)
                    kr.set_uint16("Spell", sid)
                entry.set_list("KnownList0", kl)
        struct.set_list("LvlStatList", lsl)


def _rewrite_item_list_for_vanilla(
    item_list: GFFList, swap_map: dict[str, str]
) -> tuple[int, int, int]:
    """Convertit les `ov1m_*` et supprime les autres objets custom.
    Retourne `(nb_convertis, nb_supprimes, gold_rembourse)`.
    """
    from ..rules.converter import _item_purchase_price, is_custom_overhaul_item

    converted = 0
    removed = 0
    refund = 0
    new_structs: list[GFFStruct] = []

    for it in item_list:
        resref = str(it.acquire("TemplateResRef", "")).strip().lower()
        if not is_custom_overhaul_item(resref):
            new_structs.append(it)
            continue
        if resref in swap_map:
            target = swap_map[resref]
            it.set_resref("TemplateResRef", ResRef(target))
            if it.exists("Tag"):
                it.set_string("Tag", target)
            new_structs.append(it)
            converted += 1
        else:
            refund += _item_purchase_price(it)
            removed += 1

    # Reconstruire la liste en place
    while len(item_list) > 0:
        item_list.remove(0)
    for st in new_structs:
        item_list._structs.append(st)  # noqa: SLF001

    return converted, removed, refund


def apply_builds_to_save(
    save_dir: Path,
    last_module: str,
    builds: list[CharacterBuild],
    target_ruleset: Ruleset,
    *,
    convert_items_to_vanilla: bool = False,
    swap_map: dict[str, str] | None = None,
    backup_root: Path | None = None,
) -> tuple[Path, int]:
    """Crée un backup horodaté automatique puis écrit un ou plusieurs `CharacterBuild`
    (Exilé et/ou compagnons) ainsi que la conversion/remboursement des objets custom
    vers Vanilla dans la sauvegarde.

    Retourne `(chemin_backup, gold_rembourse)`.
    """
    backup_path = create_backup(save_dir, backup_root=backup_root)

    sav_path = save_dir / "SAVEGAME.sav"
    sav = read_erf(sav_path)
    total_refund = 0
    smap = swap_map or {}
    handled_npc_slots: set[str] = set()

    for build in builds:
        if build.is_pc:
            target_mod_name = ""
            if ".sav/" in build.source_location:
                target_mod_name = build.source_location.split(".sav/", 1)[0].lower()
            elif last_module:
                target_mod_name = last_module.lower()

            if target_mod_name:
                mod_res = next(
                    (
                        r
                        for r in sav
                        if str(r.resref).lower() == target_mod_name
                        and r.restype.extension == "sav"
                    ),
                    None,
                )
                if mod_res is not None:
                    mod_erf = read_erf(mod_res.data)
                    ifo_res = next((r for r in mod_erf if r.restype.extension == "ifo"), None)
                    if ifo_res is not None:
                        ifo_gff = read_gff(ifo_res.data)
                        if ifo_gff.root.exists("Mod_PlayerList"):
                            pl = ifo_gff.root.get_list("Mod_PlayerList")
                            if pl is not None and len(pl) > 0:
                                _apply_build_to_creature_struct(pl[0], build, target_ruleset)
                                if convert_items_to_vanilla and pl[0].exists("Equip_ItemList"):
                                    _, _, ref = _rewrite_item_list_for_vanilla(
                                        pl[0].get_list("Equip_ItemList"), smap
                                    )
                                    total_refund += ref
                                mod_erf.set_data(
                                    str(ifo_res.resref), ResourceType.IFO, bytes_gff(ifo_gff)
                                )
                                sav.set_data(
                                    str(mod_res.resref), ResourceType.SAV, bytes_erf(mod_erf)
                                )

            pc_res = next(
                (r for r in sav if str(r.resref).lower() == "pc" and r.restype.extension == "utc"),
                None,
            )
            if pc_res is not None:
                pc_gff = read_gff(pc_res.data)
                _apply_build_to_creature_struct(pc_gff.root, build, target_ruleset)
                if convert_items_to_vanilla and pc_gff.root.exists("Equip_ItemList"):
                    _rewrite_item_list_for_vanilla(pc_gff.root.get_list("Equip_ItemList"), smap)
                sav.set_data(str(pc_res.resref), ResourceType.UTC, bytes_gff(pc_gff))
        else:
            slot_lower = build.slot_id.lower()
            handled_npc_slots.add(slot_lower)
            npc_res = next(
                (
                    r
                    for r in sav
                    if str(r.resref).lower() == slot_lower
                    and r.restype.extension == "utc"
                ),
                None,
            )
            if npc_res is None:
                continue
            npc_gff = read_gff(npc_res.data)
            _apply_build_to_creature_struct(npc_gff.root, build, target_ruleset)
            if convert_items_to_vanilla and npc_gff.root.exists("Equip_ItemList"):
                _, _, ref = _rewrite_item_list_for_vanilla(
                    npc_gff.root.get_list("Equip_ItemList"), smap
                )
                total_refund += ref
            sav.set_data(str(npc_res.resref), ResourceType.UTC, bytes_gff(npc_gff))

    if convert_items_to_vanilla:
        inv_res = next(
            (
                r
                for r in sav
                if str(r.resref).lower() == "inventory" and r.restype.extension == "res"
            ),
            None,
        )
        if inv_res is not None:
            inv_gff = read_gff(inv_res.data)
            if inv_gff.root.exists("ItemList"):
                _, _, ref = _rewrite_item_list_for_vanilla(
                    inv_gff.root.get_list("ItemList"), smap
                )
                total_refund += ref
                sav.set_data(str(inv_res.resref), ResourceType.RES, bytes_gff(inv_gff))

        # Nettoyer l'équipement d'éventuels autres compagnons non présents dans `builds`
        for res in list(sav):
            ref_low = str(res.resref).lower()
            if (
                res.restype.extension == "utc"
                and ref_low.startswith("availnpc")
                and ref_low not in handled_npc_slots
            ):
                g = read_gff(res.data)
                if g.root.exists("Equip_ItemList"):
                    c, rem, ref = _rewrite_item_list_for_vanilla(
                        g.root.get_list("Equip_ItemList"), smap
                    )
                    if c or rem:
                        total_refund += ref
                        sav.set_data(str(res.resref), ResourceType.UTC, bytes_gff(g))

    write_erf(sav, sav_path)

    # Vérifier si l'Exilé a été renommé (pour synchroniser savenfo.res et PARTYTABLE.res)
    renamed_pc: str | None = None
    for b in builds:
        if b.is_pc:
            cand = b.name.strip()
            if cand and cand != b.original_name:
                renamed_pc = cand
                break

    if renamed_pc:
        nfo_path = save_dir / "savenfo.res"
        if nfo_path.is_file():
            nfo_gff = read_gff(nfo_path)
            nfo_gff.root.set_string("PCNAME", renamed_pc)
            write_gff(nfo_gff, nfo_path)

    if total_refund > 0 or renamed_pc:
        pt_path = save_dir / "PARTYTABLE.res"
        if pt_path.is_file():
            pt_gff = read_gff(pt_path)
            if total_refund > 0:
                cur_gold = int(pt_gff.root.acquire("PT_GOLD", 0))
                pt_gff.root.set_uint32("PT_GOLD", cur_gold + total_refund)
            if renamed_pc:
                pt_gff.root.set_string("PT_PCNAME", renamed_pc)
            write_gff(pt_gff, pt_path)

    return backup_path, total_refund


def apply_character_build_to_save(
    save_dir: Path,
    last_module: str,
    build: CharacterBuild,
    target_ruleset: Ruleset,
    *,
    convert_items_to_vanilla: bool = False,
    swap_map: dict[str, str] | None = None,
    backup_root: Path | None = None,
) -> tuple[Path, int]:
    """Wrapper mono-personnage autour de `apply_builds_to_save`."""
    return apply_builds_to_save(
        save_dir,
        last_module,
        [build],
        target_ruleset,
        convert_items_to_vanilla=convert_items_to_vanilla,
        swap_map=swap_map,
        backup_root=backup_root,
    )


def roundtrip_copy_save(src_save_dir: Path, dst_save_dir: Path) -> Path:
    """Copie une sauvegarde puis réécrit `PARTYTABLE.res`, `SAVEGAME.sav` (et `Module.ifo` + `.utc`)
    via `pykotor` sans altérer leurs données, pour valider l'aller-retour lecture/écriture.
    """
    if dst_save_dir.exists():
        shutil.rmtree(dst_save_dir)
    shutil.copytree(src_save_dir, dst_save_dir)

    pt_path = dst_save_dir / "PARTYTABLE.res"
    if pt_path.is_file():
        write_gff(read_gff(pt_path), pt_path)

    nfo_path = dst_save_dir / "savenfo.res"
    last_module = ""
    if nfo_path.is_file():
        nfo_gff = read_gff(nfo_path)
        last_module = str(nfo_gff.root.acquire("LASTMODULE", ""))
        write_gff(nfo_gff, nfo_path)

    sav_path = dst_save_dir / "SAVEGAME.sav"
    sav = read_erf(sav_path)

    for res in list(sav):
        if res.restype.extension == "utc":
            sav.set_data(str(res.resref), ResourceType.UTC, bytes_gff(read_gff(res.data)))
        elif (
            last_module
            and str(res.resref).lower() == last_module.lower()
            and res.restype.extension == "sav"
        ):
            mod_erf = read_erf(res.data)
            ifo_res = next((r for r in mod_erf if r.restype.extension == "ifo"), None)
            if ifo_res is not None:
                mod_erf.set_data(
                    str(ifo_res.resref), ResourceType.IFO, bytes_gff(read_gff(ifo_res.data))
                )
            sav.set_data(str(res.resref), ResourceType.SAV, bytes_erf(mod_erf))

    write_erf(sav, sav_path)
    return dst_save_dir
