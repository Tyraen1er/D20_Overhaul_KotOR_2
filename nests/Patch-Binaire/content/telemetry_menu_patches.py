"""Relevés du gestionnaire GUI Steam Aspyr 817494, y compris avant le HUD."""
from __future__ import annotations

import struct

from combat_log_patches import (
    IAT_FLUSH_FILE_BUFFERS,
    IAT_GET_TICK_COUNT,
    IAT_WRITE_FILE,
    X86Builder,
    _ld_local,
    _mov_mem_r,
    _mov_r_imm,
    _mov_r_mem,
    _st_local,
)
from k2_injector import PE32Error, PE32Image, PatchArena

MENU_FILENAME = b"menu_state.txt\0"
# Vue historique v4, émise à la fin du traitement d'une entrée.
MENU_FRAME_HOOK = 0x00410FA9
MENU_FRAME_BYTES = bytes.fromhex("8b 4d f4 64 89 0d 00 00 00 00")
# v5 : fin de l'actualisation des panneaux ordinaires et modaux. L'épilogue
# complet restaure EBP et retourne directement à l'appelant (ret 4).
GUI_UPDATE_END = 0x00411A71
GUI_UPDATE_RETURN = bytes.fromhex("8b e5 5d c2 04 00")
MENU_INTERVAL_MS = 200
MENU_CAPACITY = 4096

# L'épilogue suit la purge des panneaux fermés.
# CGuiManager::RefreshActivePanels (0x411170) parcourt d'abord la pile
# modale, puis la liste générale, de la fin vers le début.
# fade_p (CSWGuiFade, vtable 0x9A044C) reste ouvert en permanence dans la liste
# générale avec flags=0x45 (bit 3 = 0, overlay non bloquant) au-dessus du HUD.
VT_FADE = 0x009A044C
PANEL_LISTS = ((0x94, 0x98), (0x88, 0x8C))
PANELS = {
    0x9AA714: "skchrgen_p",
    0x9AA924: "abchrgen_p",
    0x99E6A4: "message_box",
    0x9AA224: "maincg_p",
    0x9AA1AC: "leveluppnl_p",
    0x9AA434: "ftchrgen_p",
    0x9AA34C: "pwrlvlup_p",
    0x9A597C: "mainmenu_p",
    0x9A5C84: "loadscreen_p",
    0x9A3FBC: "saveload_p",
    0x9A3E7C: "character_p",
    0x9A24DC: "journal_p",
    0x99E5EC: "messages_p",
    0x9A67EC: "map_p",
    0x9A69B4: "galaxymap_p",
    0x9A72AC: "inventory_p",
    0x9A7624: "equip_p",
    0x9A77E4: "container_p",
    0x9A79B4: "store_p",
    0x9A701C: "optionsingame_p",
    0x9A7A74: "areatrans_p",
    0x9A7BAC: "pause_p",
    0x9A7C24: "dialog_p",
    0x9A7F3C: "computer_p",
    0x99DCC4: "hud",
}

# Ordre natif des tableaux de rangs/valeurs, offsets des tableaux de contrôles.
SKILLS = (
    ("computer_use", "COM", 0xEE8),
    ("demolitions", "DEM", 0x1030),
    ("stealth", "STE", 0x1178),
    ("awareness", "AWA", 0x12C0),
    ("persuade", "PER", 0x1408),
    ("repair", "REP", 0x1550),
    ("security", "SEC", 0x1698),
    ("treat_injury", "TRE", 0x17E0),
)
ABILITIES = ("str", "dex", "con", "wis", "int", "cha")
VA_RULES = 0xA1B4D0
VA_GET_LEVEL = 0x844860
VA_IS_CLASS_SKILL = 0x9103A0


def emit_active_panel_scan(asm: X86Builder, *, found: str, absent: str, unknown: str) -> None:
    """ecx = gestionnaire non nul, ebx = panneau actif. Modifie edx et esi."""
    for array, count in PANEL_LISTS:
        asm.emit(b"\x8B\x91" + struct.pack("<I", count))
        asm.emit(b"\x81\xFA\x00\x01\x00\x00").ja(unknown)
        asm.emit(b"\x85\xD2").je(f"end_{array}")
        asm.emit(b"\x8B\xB1" + struct.pack("<I", array))
        asm.emit(b"\x85\xF6").je(unknown)
        asm.label(f"scan_{array}").emit(b"\x4A\x8B\x1C\x96")  # --edx; ebx = panels[edx]
        asm.emit(b"\x85\xDB").je(f"next_{array}")
        asm.emit(b"\xF6\x43\x48\x04").je(f"next_{array}")
        asm.emit(b"\x81\x3B" + struct.pack("<I", VT_FADE)).jne(found)
        asm.label(f"next_{array}").emit(b"\x85\xD2").jne(f"scan_{array}")
        asm.label(f"end_{array}")
    asm.label(absent)


def install_menu_state(
    pe: PE32Image, arena: PatchArena, handle_va: int, helpers: dict[str, int],
    *, game_state_writer: int = 0, game_state_handle: int = 0,
) -> str:
    if game_state_writer:
        for va, expected in (
            (0x007836E5, "e8 86 e1 c8 ff"),                 # appel client de Update(float)
            (0x00411870, "55 8b ec 83 ec 20 89 4d e4"),     # gestionnaire dans [ebp-1c]
            (0x004118E5, "8b 50 38 ff d2"),                 # panneau ordinaire
            (0x00411964, "8b 42 38 ff d0"),                 # panneau modal
        ):
            signature = bytes.fromhex(expected)
            if pe.read_va(va, len(signature)) != signature:
                raise PE32Error(f"Signature de la boucle GUI inattendue à 0x{va:08x}.")
    imports = pe.find_iat_imports({"SetFilePointer", "SetEndOfFile"})
    try:
        seek = imports["KERNEL32.dll!SetFilePointer"]
        truncate = imports["KERNEL32.dll!SetEndOfFile"]
    except KeyError as exc:
        raise PE32Error(f"Import manquant pour menu_state : {exc}") from exc

    last_tick = arena.alloc_zero("telem_menu_last_tick", 4, align=4)
    sampled = arena.alloc_zero("telem_menu_sampled", 4, align=4)
    buffer = arena.alloc_zero("telem_menu_buffer", MENU_CAPACITY, align=4)
    keys: dict[str, int] = {}
    common_widths: dict[str, int] = {}
    panel_widths: dict[str, dict[str, int]] = {}
    widths = common_widths
    snapshot = X86Builder()

    def field(name: str, kind: str, limit: int = 0) -> None:
        if name not in keys:
            keys[name] = arena.alloc_cstr(f"menu_k_{name}", name + "=")
        widths[name] = max(widths.get(name, 0), len(name) + 3 + (limit or 11))
        _mov_r_imm(snapshot, "esi", keys[name])
        if limit:
            _mov_r_imm(snapshot, "edx", limit)
        snapshot.call(helpers[kind])

    def text_field(name: str, offset: int, limit: int) -> None:
        snapshot.emit(b"\x8B\x83" + struct.pack("<I", offset))  # eax = [panel + offset]
        field(name, "kv_str_n", limit)

    def number_field(name: str, offset: int) -> None:
        snapshot.emit(b"\x8B\x83" + struct.pack("<I", offset))
        field(name, "kv_i32")

    def control(tag: str, offset: int, *, with_label: bool = False) -> None:
        # CGuiControl hit-test (0x418D20) exige visible (bit 1) et non désactivé (bit 5).
        snapshot.emit(b"\x8B\x83" + struct.pack("<I", offset + 0x48))
        snapshot.emit(b"\x83\xE0\x22\x83\xF8\x02\x0F\x94\xC0\x0F\xB6\xC0")
        field(f"control_{tag}_enabled", "kv_u32")
        if with_label:
            text_field(f"control_{tag}_label", offset + 0x178, 40)

    # Appel depuis le stub avec ecx = CGuiManager, eax = GetTickCount().
    # Les registres non volatils restent disponibles pour les appels natifs.
    snapshot.emit(b"\x55\x8B\xEC\x83\xEC\x18\x53\x56\x57")  # frame, locales, push ebx/esi/edi
    _st_local(snapshot, "eax", -4)  # tick
    _st_local(snapshot, "ecx", -8)  # manager
    _mov_r_imm(snapshot, "edi", buffer)
    field("tick", "kv_u32")
    _mov_r_imm(snapshot, "eax", 1)
    field("menu_version", "kv_u32")
    _ld_local(snapshot, "ecx", -8)
    snapshot.emit(b"\x85\xC9").je("no_panel")  # manager absent
    emit_active_panel_scan(snapshot, found="identify_panel", absent="no_panel", unknown="unknown_panel")
    _mov_r_imm(snapshot, "eax", arena.alloc_cstr("menu_none", "none"))
    snapshot.jmp("screen")

    snapshot.label("identify_panel").emit(b"\x8B\x0B")  # ecx = vtable
    for vtable, name in PANELS.items():
        snapshot.emit(b"\x81\xF9" + struct.pack("<I", vtable)).je(name)
    snapshot.label("unknown_panel")
    _mov_r_imm(snapshot, "eax", arena.alloc_cstr("menu_unknown", "unknown"))
    snapshot.jmp("screen")

    for name in PANELS.values():
        widths = panel_widths.setdefault(name, {})
        snapshot.label(name)
        _mov_r_imm(snapshot, "eax", arena.alloc_cstr(f"menu_screen_{name}", name))
        if name == "message_box":
            field("menu_screen", "kv_str_n", 24)
            text_field("menu_alert_text", 0x168, 512)
            control("BTN_OK", 0x308, with_label=True)
            control("BTN_CANCEL", 0x4D8, with_label=True)
            snapshot.jmp("flush")
        elif name == "container_p":
            field("menu_screen", "kv_str_n", 24)
            # 0x8B2A17 stocke l'OID reçu; 0x8B2A8A le convertit côté serveur.
            snapshot.emit(b"\x8B\x43\x68\x85\xC0").je("flush")
            snapshot.emit(b"\x3D\x00\x00\x00\x7F").je("flush")
            field("menu_object_id", "kv_u32")
            snapshot.jmp("flush")
        elif name not in ("skchrgen_p", "abchrgen_p"):
            snapshot.jmp("screen")
        else:
            skills = name == "skchrgen_p"
            row_count = len(SKILLS) if skills else len(ABILITIES)
            field("menu_screen", "kv_str_n", 24)
            text_field("menu_title", 0x450, 64)
            number_field("menu_points", 0x4CE8 if skills else 0x4848)
            snapshot.emit(b"\x8B\x83" + struct.pack("<I", 0x4CEC if skills else 0x487C))
            snapshot.emit(b"\x83\xF8" + bytes([row_count])).jae(f"rows_{name}")
            field("menu_focus_index", "kv_u32")
            snapshot.label(f"rows_{name}")
            for tag, offset in zip(
                ("BTN_ACCEPT", "BTN_BACK", "BTN_RECOMMENDED"),
                (0x27A8, 0x2978, 0x2B48) if skills else (0x2030, 0x2200, 0x23D0),
            ):
                control(tag, offset, with_label=True)

            if skills:
                # CSWCCreature::m_pStats puis le tableau de rangs signé (+0x90).
                snapshot.emit(b"\x8B\x43\x68\x85\xC0").je("flush")
                snapshot.emit(b"\x8B\x80\x10\x03\x00\x00\x85\xC0").je("flush")
                _st_local(snapshot, "eax", -12)  # stats
                snapshot.emit(b"\x8B\x80\x90\x00\x00\x00\x85\xC0").je("flush")
                _st_local(snapshot, "eax", -16)  # rangs
                _mov_r_mem(snapshot, "ecx", VA_RULES)
                snapshot.emit(b"\x85\xC9").je("flush")
                snapshot.emit(b"\x80\xB9\x23\x01\x00\x00\x08").jb("flush")
                snapshot.emit(b"\x83\xB9\x24\x01\x00\x00\x00").je("flush")
                _ld_local(snapshot, "ecx", -12)
                snapshot.call(VA_GET_LEVEL)
                snapshot.emit(b"\x0F\xB6\xC0\x83\xC0\x03")  # niveau + 3
                _st_local(snapshot, "eax", -20)

            _mov_r_imm(snapshot, "eax", row_count)
            field("menu_row_count", "kv_u32")
            for i in range(row_count):
                row = f"menu_row_{i + 1}"
                if skills:
                    row_id, tag_prefix, label_offset = SKILLS[i]
                    select_tag = row_id.upper() + "_POINTS_BTN"
                    select, plus, minus = 0x1928 + i * 0x1D0, 0x2D18 + i * 0x1D0, 0x3B98 + i * 0x1D0
                else:
                    row_id = ABILITIES[i]
                    tag_prefix = row_id.upper()
                    select_tag = tag_prefix + "_POINTS_BTN"
                    label_offset = 0xDA0 + i * 0x148
                    select, plus, minus = 0x1550 + i * 0x1D0, 0x25A0 + i * 0x1D0, 0x3080 + i * 0x1D0
                _mov_r_imm(snapshot, "eax", arena.alloc_cstr(f"menu_id_{row_id}", row_id))
                field(f"{row}_id", "kv_str_n", 16)
                text_field(f"{row}_label", label_offset + 0xF0, 64)
                control(select_tag, select)
                control(tag_prefix + "_PLUS_BTN", plus)
                control(tag_prefix + "_MINUS_BTN", minus)
                if skills:
                    _ld_local(snapshot, "eax", -16)
                    snapshot.emit(b"\x0F\xBE\x40" + bytes([i]))  # movsx eax, byte [eax+i]
                    field(f"{row}_value", "kv_i32")
                    snapshot.emit(b"\x31\xC0\xF6\x83\xF8\x4C\x00\x00\x01").je(f"skill_min_{i}")
                    snapshot.emit(b"\x0F\xB6\x83" + struct.pack("<I", 0x4CF0 + i))
                    snapshot.label(f"skill_min_{i}")
                    field(f"{row}_min", "kv_u32")
                    snapshot.emit(b"\x89\xD9").push_imm8(i).call(VA_IS_CLASS_SKILL)
                    snapshot.emit(b"\x85\xC0")
                    _ld_local(snapshot, "eax", -20)
                    snapshot.jne(f"skill_max_{i}").emit(b"\xD1\xE8")  # hors classe : division entière par deux
                    snapshot.label(f"skill_max_{i}")
                    field(f"{row}_max", "kv_u32")
                else:
                    number_field(f"{row}_value", 0x484C + i * 4)
                    snapshot.emit(b"\x83\xBB\x80\x48\x00\x00\x00").je(f"ability_creation_{i}")
                    snapshot.emit(b"\x8B\x83" + struct.pack("<I", 0x4864 + i * 4))
                    snapshot.jmp(f"ability_min_{i}")
                    snapshot.label(f"ability_creation_{i}")
                    _mov_r_imm(snapshot, "eax", 8)
                    snapshot.label(f"ability_min_{i}")
                    field(f"{row}_min", "kv_i32")
                    snapshot.emit(b"\x83\xBB\x80\x48\x00\x00\x00").jne(f"ability_end_{i}")
                    _mov_r_imm(snapshot, "eax", 18)
                    field(f"{row}_max", "kv_u32")
                    snapshot.label(f"ability_end_{i}")
            snapshot.jmp("flush")

    widths = common_widths
    snapshot.label("screen")
    field("menu_screen", "kv_str_n", 24)
    snapshot.label("flush")
    _ld_local(snapshot, "eax", -4)
    field("snapshot_tick", "kv_u32")
    if max(sum((common_widths | fields).values()) for fields in panel_widths.values()) > MENU_CAPACITY:
        raise PE32Error("La taille maximale de menu_state dépasse son tampon.")

    _mov_r_mem(snapshot, "ebx", handle_va)
    snapshot.emit(b"\x81\xEF" + struct.pack("<I", buffer))  # edi = longueur
    snapshot.push_imm8(0).push_imm8(0).push_imm8(0).emit(b"\x53").call_iat(seek)
    snapshot.emit(b"\x85\xC0").jne("done")
    snapshot.push_imm8(0).emit(b"\x8D\x45\xE8\x50\x57").push_imm32(buffer).emit(b"\x53")
    snapshot.call_iat(IAT_WRITE_FILE)
    # En cas d'écriture partielle, la troncature retire la fin du relevé précédent.
    snapshot.emit(b"\x53").call_iat(truncate)
    snapshot.emit(b"\x53").call_iat(IAT_FLUSH_FILE_BUFFERS)
    snapshot.label("done").emit(b"\x5F\x5E\x5B\x8B\xE5\x5D\xC3")
    snapshot_va = snapshot.alloc_in(arena, "fn_write_menu_state")

    hook = X86Builder()
    hook.emit(b"\x60\x9C")  # pushad; pushfd
    _mov_r_mem(hook, "eax", handle_va)
    if game_state_writer:
        hook.emit(b"\x0B\x05" + struct.pack("<I", game_state_handle))  # or eax, [game_state_handle]
    hook.emit(b"\x85\xC0").je("resume")
    hook.call_iat(IAT_GET_TICK_COUNT)
    hook.emit(b"\x83\x3D" + struct.pack("<I", sampled) + b"\x00").je("sample")
    hook.emit(b"\x89\xC2\x2B\x15" + struct.pack("<I", last_tick))
    hook.emit(b"\x81\xFA" + struct.pack("<I", MENU_INTERVAL_MS)).jb("resume")
    hook.label("sample")
    _mov_mem_r(hook, last_tick, "eax")
    hook.emit(b"\xC7\x05" + struct.pack("<II", sampled, 1))
    if game_state_writer:
        hook.emit(b"\x83\x3D" + struct.pack("<I", game_state_handle) + b"\x00").je("sample_menu")
        hook.emit(b"\x50").call(game_state_writer).emit(b"\x58")  # même tick pour les deux fichiers
        hook.label("sample_menu")
        hook.emit(b"\x83\x3D" + struct.pack("<I", handle_va) + b"\x00").je("resume")
    _ld_local(hook, "ecx", -0x1C if game_state_writer else -0x68)
    hook.call(snapshot_va)
    site, original = ((GUI_UPDATE_END, GUI_UPDATE_RETURN) if game_state_writer
                      else (MENU_FRAME_HOOK, MENU_FRAME_BYTES))
    hook.label("resume").emit(b"\x9D\x61").emit(original)
    if not game_state_writer:
        hook.jmp(site + len(original))
    stub_va = hook.alloc_in(arena, "stub_telemetry_menu_frame")
    pe.write_trampoline_jmp(
        site, stub_va, overwrite_len=len(original), expected=original,
    )
    return f"Snapshot GUI hors HUD (menu_state.txt, {MENU_INTERVAL_MS} ms) @ 0x{stub_va:08x}."
