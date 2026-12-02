"""Lecture en lecture seule d'une sauvegarde KotOR 2 via `pykotor`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pykotor.resource.formats.erf import read_erf
from pykotor.resource.formats.gff import GFFStruct, read_gff

from .models import CharacterRecord, LevelHistoryEntry, SaveProfile, SaveSummary

# Seuils vanilla TSLRCM (cf. documentation.md : feat.2da=245, spells.2da=282)
VANILLA_MAX_FEAT_ID = 244
VANILLA_MAX_SPELL_ID = 281

# Noms de secours par index availnpc (si FirstName est un strref sans TLK chargé)
COMPANION_FALLBACK_NAMES: dict[int, str] = {
    0: "Atton",
    1: "Bao-Dur",
    2: "Mandalore",
    3: "G0-T0",
    4: "Servante / Handmaiden",
    5: "HK-47",
    6: "Kreia",
    7: "Mira",
    8: "T3-M4",
    9: "Visas Marr",
    10: "Hanharr",
    11: "Disciple",
}

ABILITY_KEYS: tuple[str, ...] = ("Str", "Dex", "Con", "Int", "Wis", "Cha")


def _extract_locstring_name(struct: GFFStruct, fallback: str, tlk: Any | None = None) -> str:
    """Extrait FirstName (+ LastName) d'un GFFStruct, avec résolution TLK optionnelle."""
    parts: list[str] = []
    for field_name in ("FirstName", "LastName"):
        if not struct.exists(field_name):
            continue
        loc = struct.get_locstring(field_name)
        if loc is None:
            continue
        text = ""
        # Chaîne embarquée (ex. nom saisi par le joueur pour l'Exilé)
        if hasattr(loc, "values"):
            for val in loc.values():
                if isinstance(val, str) and val.strip():
                    text = val.strip()
                    break
        if not text and tlk is not None and getattr(loc, "stringref", -1) >= 0:
            try:
                resolved = tlk.get(loc.stringref)
                if resolved and getattr(resolved, "text", ""):
                    text = resolved.text.strip()
            except Exception:
                pass
        if text:
            parts.append(text)
    return " ".join(parts) if parts else fallback


def _parse_level_history(struct: GFFStruct) -> list[LevelHistoryEntry]:
    """Extrait l'historique niveau par niveau depuis `LvlStatList`."""
    if not struct.exists("LvlStatList"):
        return []
    raw_list = struct.get_list("LvlStatList")
    if raw_list is None:
        return []

    history: list[LevelHistoryEntry] = []
    for idx, entry in enumerate(raw_list, start=1):
        class_id = int(entry.acquire("LvlStatClass", 0))
        hit_die = int(entry.acquire("LvlStatHitDie", 0))
        force_pts = int(entry.acquire("LvlStatForce", 0))
        skill_pts = int(entry.acquire("SkillPoints", 0))
        ability_inc = (
            int(entry.acquire("LvlStatAbility", 0))
            if entry.exists("LvlStatAbility")
            else None
        )

        skill_ranks: list[int] = []
        if entry.exists("SkillList"):
            s_list = entry.get_list("SkillList")
            if s_list is not None:
                skill_ranks = [int(s.acquire("Rank", 0)) for s in s_list]

        feats: list[int] = []
        if entry.exists("FeatList"):
            f_list = entry.get_list("FeatList")
            if f_list is not None:
                feats = [int(f.acquire("Feat", 0)) for f in f_list]

        spells: list[int] = []
        if entry.exists("KnownList0"):
            sp_list = entry.get_list("KnownList0")
            if sp_list is not None:
                spells = [int(sp.acquire("Spell", 0)) for sp in sp_list]

        history.append(
            LevelHistoryEntry(
                level=idx,
                class_id=class_id,
                hit_die=hit_die,
                force_points=force_pts,
                ability_increase=ability_inc,
                skill_points_left=skill_pts,
                skill_ranks=skill_ranks,
                feats=feats,
                spells=spells,
            )
        )
    return history


def _parse_character_struct(
    struct: GFFStruct,
    *,
    slot_id: str,
    is_pc: bool,
    npc_index: int | None,
    in_party: bool,
    fallback_name: str,
    source_location: str,
    tlk: Any | None = None,
) -> CharacterRecord:
    """Construit un `CharacterRecord` à partir d'un `GFFStruct` de créature."""
    classes: list[tuple[int, int]] = []
    spells: list[int] = []
    if struct.exists("ClassList"):
        c_list = struct.get_list("ClassList")
        if c_list is not None:
            for c_struct in c_list:
                c_id = int(c_struct.acquire("Class", 0))
                c_lvl = int(c_struct.acquire("ClassLevel", 0))
                classes.append((c_id, c_lvl))
                if c_struct.exists("KnownList0"):
                    k_list = c_struct.get_list("KnownList0")
                    if k_list is not None:
                        for sp in k_list:
                            sp_id = int(sp.acquire("Spell", 0))
                            if sp_id not in spells:
                                spells.append(sp_id)

    feats: list[int] = []
    if struct.exists("FeatList"):
        f_list = struct.get_list("FeatList")
        if f_list is not None:
            feats = [int(f.acquire("Feat", 0)) for f in f_list]

    skills: list[int] = []
    if struct.exists("SkillList"):
        s_list = struct.get_list("SkillList")
        if s_list is not None:
            skills = [int(s.acquire("Rank", 0)) for s in s_list]

    abilities = {k: int(struct.acquire(k, 10)) for k in ABILITY_KEYS}

    equipped: list[str] = []
    if struct.exists("Equip_ItemList"):
        eq_list = struct.get_list("Equip_ItemList")
        if eq_list is not None:
            for item in eq_list:
                resref = str(item.acquire("TemplateResRef", "")).strip()
                if resref:
                    equipped.append(resref)

    name = _extract_locstring_name(struct, fallback_name, tlk=tlk)
    tag = str(struct.acquire("Tag", ""))
    experience = int(struct.acquire("Experience", 0))
    total_level = sum(lvl for _, lvl in classes)

    return CharacterRecord(
        slot_id=slot_id,
        is_pc=is_pc,
        npc_index=npc_index,
        in_party=in_party,
        name=name,
        tag=tag,
        classes=classes,
        total_level=total_level,
        experience=experience,
        abilities=abilities,
        feats=feats,
        spells=spells,
        skills=skills,
        level_history=_parse_level_history(struct),
        equipped_resrefs=equipped,
        source_location=source_location,
    )


def _detect_profile(
    characters: list[CharacterRecord],
    shared_items: list[str],
) -> tuple[SaveProfile, list[str]]:
    """Détermine si la sauvegarde utilise D20-Overhaul ou Vanilla."""
    reasons: list[str] = []

    custom_feats: set[int] = set()
    custom_spells: set[int] = set()
    custom_items: set[str] = set()

    for ch in characters:
        for fid in ch.feats:
            if fid > VANILLA_MAX_FEAT_ID:
                custom_feats.add(fid)
        for sid in ch.spells:
            if sid > VANILLA_MAX_SPELL_ID:
                custom_spells.add(sid)
        for resref in ch.equipped_resrefs:
            if resref.lower().startswith(("ov1m_", "ov_crys_", "ov_hide_", "ov_gam_")):
                custom_items.add(resref)

    for resref in shared_items:
        if resref.lower().startswith(("ov1m_", "ov_crys_", "ov_hide_", "ov_gam_")):
            custom_items.add(resref)

    if custom_feats:
        reasons.append(f"{len(custom_feats)} don(s) Overhaul (ID > {VANILLA_MAX_FEAT_ID})")
    if custom_spells:
        reasons.append(f"{len(custom_spells)} pouvoir(s) Overhaul (ID > {VANILLA_MAX_SPELL_ID})")
    if custom_items:
        reasons.append(f"{len(custom_items)} objet(s) Overhaul (ov*)")

    if reasons:
        return SaveProfile.OVERHAUL, reasons
    if characters:
        return SaveProfile.VANILLA, ["Aucun don, pouvoir ou objet custom Overhaul détecté"]
    return SaveProfile.UNKNOWN, ["Aucun personnage trouvé dans la sauvegarde"]


def read_save_summary(save_dir: Path, tlk: Any | None = None) -> SaveSummary:
    """Lit une sauvegarde KotOR 2 complète sans rien modifier sur le disque."""
    savenfo_path = save_dir / "savenfo.res"
    partytable_path = save_dir / "PARTYTABLE.res"
    savegame_path = save_dir / "SAVEGAME.sav"

    nfo = read_gff(savenfo_path).root
    save_name = str(nfo.acquire("SAVEGAMENAME", save_dir.name))
    pc_name = str(nfo.acquire("PCNAME", "Exilé"))
    area_name = str(nfo.acquire("AREANAME", ""))
    last_module = str(nfo.acquire("LASTMODULE", ""))
    time_played = int(nfo.acquire("TIMEPLAYED", 0))

    gold = 0
    xp_pool = 0
    party_member_ids: set[int] = set()
    if partytable_path.is_file():
        pt = read_gff(partytable_path).root
        gold = int(pt.acquire("PT_GOLD", 0))
        xp_pool = int(pt.acquire("PT_XP_POOL", 0))
        if pt.exists("PT_MEMBERS"):
            m_list = pt.get_list("PT_MEMBERS")
            if m_list is not None:
                for m in m_list:
                    party_member_ids.add(int(m.acquire("PT_MEMBER_ID", -1)))

    sav = read_erf(savegame_path)
    characters: list[CharacterRecord] = []

    # 1. Exilé : priorité à <LASTMODULE>.sav -> Module.ifo -> Mod_PlayerList[0]
    pc_struct: GFFStruct | None = None
    pc_source = ""
    if last_module:
        mod_res = next(
            (
                r
                for r in sav
                if str(r.resref).lower() == last_module.lower()
                and r.restype.extension == "sav"
            ),
            None,
        )
        if mod_res is not None:
            mod_erf = read_erf(mod_res.data)
            ifo_res = next((r for r in mod_erf if r.restype.extension == "ifo"), None)
            if ifo_res is not None:
                ifo_root = read_gff(ifo_res.data).root
                if ifo_root.exists("Mod_PlayerList"):
                    p_list = ifo_root.get_list("Mod_PlayerList")
                    if p_list is not None and len(p_list) > 0:
                        pc_struct = p_list[0]
                        pc_source = f"{last_module}.sav/Module.ifo:Mod_PlayerList[0]"

    # Repli sur les autres modules .sav (cas d'un AUTOSAVE créé pendant une transition
    # avant l'écriture de <LASTMODULE>.sav) puis sur pc.utc : on prend la copie la plus avancée.
    if pc_struct is None:
        candidates: list[tuple[int, int, GFFStruct, str]] = []
        pc_res = next(
            (
                r
                for r in sav
                if str(r.resref).lower() == "pc" and r.restype.extension == "utc"
            ),
            None,
        )
        if pc_res is not None:
            st = read_gff(pc_res.data).root
            candidates.append((int(st.acquire("Experience", 0)), 0, st, "pc.utc"))

        for res in sav:
            if res.restype.extension != "sav":
                continue
            mod_erf = read_erf(res.data)
            ifo_res = next((r for r in mod_erf if r.restype.extension == "ifo"), None)
            if ifo_res is None:
                continue
            ifo_root = read_gff(ifo_res.data).root
            if not ifo_root.exists("Mod_PlayerList"):
                continue
            p_list = ifo_root.get_list("Mod_PlayerList")
            if p_list is None or len(p_list) == 0:
                continue
            st = p_list[0]
            # Ignorer les segments où un compagnon (ex. T3-M4) est temporairement joueur
            cand_name = _extract_locstring_name(st, "", tlk=tlk)
            if pc_name and cand_name and cand_name.lower() != pc_name.lower():
                continue
            xp = int(st.acquire("Experience", 0))
            lsl = st.get_list("LvlStatList") if st.exists("LvlStatList") else None
            hist_len = len(lsl) if lsl is not None else 0
            candidates.append(
                (xp, hist_len, st, f"{res.resref}.sav/Module.ifo:Mod_PlayerList[0]")
            )

        if candidates:
            candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
            _, _, pc_struct, pc_source = candidates[0]

    if pc_struct is not None:
        characters.append(
            _parse_character_struct(
                pc_struct,
                slot_id="pc",
                is_pc=True,
                npc_index=None,
                in_party=True,
                fallback_name=pc_name,
                source_location=pc_source,
                tlk=tlk,
            )
        )

    # 2. Compagnons : availnpc<0..11>.utc
    npc_resources: list[tuple[int, Any]] = []
    for res in sav:
        if res.restype.extension != "utc":
            continue
        ref = str(res.resref).lower()
        if ref.startswith("availnpc"):
            suffix = ref[len("availnpc") :]
            if suffix.isdigit():
                npc_resources.append((int(suffix), res))

    for npc_idx, res in sorted(npc_resources, key=lambda pair: pair[0]):
        gff = read_gff(res.data)
        fallback = COMPANION_FALLBACK_NAMES.get(npc_idx, f"Compagnon #{npc_idx}")
        characters.append(
            _parse_character_struct(
                gff.root,
                slot_id=f"availnpc{npc_idx}",
                is_pc=False,
                npc_index=npc_idx,
                in_party=(npc_idx in party_member_ids),
                fallback_name=fallback,
                source_location=f"{res.resref}.utc",
                tlk=tlk,
            )
        )

    # 3. Inventaire partagé : inventory.res
    shared_items: list[str] = []
    inv_res = next(
        (
            r
            for r in sav
            if str(r.resref).lower() == "inventory" and r.restype.extension == "res"
        ),
        None,
    )
    if inv_res is not None:
        inv_root = read_gff(inv_res.data).root
        if inv_root.exists("ItemList"):
            it_list = inv_root.get_list("ItemList")
            if it_list is not None:
                for it in it_list:
                    resref = str(it.acquire("TemplateResRef", "")).strip()
                    if resref:
                        shared_items.append(resref)

    profile, reasons = _detect_profile(characters, shared_items)
    mtime = savegame_path.stat().st_mtime

    return SaveSummary(
        save_dir=save_dir,
        folder_name=save_dir.name,
        save_name=save_name,
        pc_name=pc_name,
        area_name=area_name,
        last_module=last_module,
        time_played_seconds=time_played,
        modified_timestamp=mtime,
        gold=gold,
        xp_pool=xp_pool,
        profile=profile,
        profile_reasons=reasons,
        characters=characters,
        shared_inventory_resrefs=shared_items,
    )
