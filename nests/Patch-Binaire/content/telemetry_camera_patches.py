"""Lecture de la direction de vue Steam Aspyr 817494."""
from __future__ import annotations

import struct

from combat_log_patches import X86Builder, _mov_r_imm, _mov_r_mem
from k2_injector import PE32Error, PE32Image, PatchArena
from telemetry_menu_patches import emit_active_panel_scan

VA_MODULE_IS_CAMERA_ANIMATED = 0x007F6C40
VA_CAMERA_MOUSE_DIR = 0x00480700
VT_CAMERA = 0x0098C45C
VT_CHASE_CAMERA = 0x009A1F70
VT_HUD = 0x0099DCC4
OFF_CAMERA_QUATERNION = 0xB4  # w, x, y, z
OFF_MODULE_CAMERA = 0x40
OFF_CLIENTINT_MODULE = 0x18
OFF_CLIENTINT_MOVIE_PLAYER = 0x130
OFF_CLIENTINT_STARTING_MODULE = 0x220
OFF_MOVIE_PLAYING = 0x30
OFF_SWGUIMGR_INGAME = 0x98
HUD_SUBPANEL_OFFSETS = (0xD588, 0x148B4)
INVALID_YAW = 0x80000000


def emit_camera_yaw(
    pe: PE32Image, arena: PatchArena, *, gui_manager: int, hud_bar_offset: int, to_milli: int,
) -> int:
    """ecx = module client, ebx = HUD. Renvoie un angle signé ou INVALID_YAW."""
    signatures = {
        VA_MODULE_IS_CAMERA_ANIMATED: "55 8b ec 51 89 4d fc 8b 45 fc 83 b8 30 01 00 00 00",
        0x0078182A: "8b 45 fc 8b 48 40",  # GetModuleCamera
        0x004807E5: "8b 4d 88 81 c1 b4 00 00 00",  # MouseDir lit le quaternion rendu
        0x0040D39E: "c7 41 30 01 00 00 00",  # début de lecture Bink
        0x007BC63E: "c7 01 4c 04 9a 00",  # vtable CSWGuiFade (fade_p)
        VT_CAMERA + 0x24: "40 ef 47 00",  # GetOrientation
        VT_CHASE_CAMERA + 0x08: "00 e2 7d 00",  # Control
    }
    for va, expected in signatures.items():
        signature = bytes.fromhex(expected)
        if pe.read_va(va, len(signature)) != signature:
            raise PE32Error(f"Signature caméra inattendue à 0x{va:08x}.")

    fn = X86Builder()
    fn.emit(b"\x53\x56\x57\x83\xEC\x04")  # préserve ebx/esi/edi; une case float temporaire
    fn.emit(b"\x89\xCF\x89\xD8")  # edi = module, eax = HUD
    _mov_r_mem(fn, "ecx", gui_manager)
    fn.emit(b"\x85\xC9").je("invalid")
    emit_active_panel_scan(fn, found="active", absent="invalid", unknown="invalid")
    _mov_r_imm(fn, "eax", INVALID_YAW)
    fn.jmp("done")

    fn.label("active").emit(b"\x39\xC3").je("hud_active")  # top == HUD
    for off in (hud_bar_offset, *HUD_SUBPANEL_OFFSETS):
        fn.emit(b"\x8D\x90" + struct.pack("<I", off) + b"\x39\xDA").je("hud_active")  # lea edx, [eax+off]; cmp edx, ebx
    fn.jmp("invalid")
    fn.label("hud_active")
    fn.emit(b"\x89\xF9").call(VA_MODULE_IS_CAMERA_ANIMATED)
    fn.emit(b"\x85\xC0").jne("invalid")
    fn.emit(b"\x8B\x77" + bytes([OFF_MODULE_CAMERA]) + b"\x85\xF6").je("invalid")
    fn.emit(b"\x81\x3E" + struct.pack("<I", VT_CAMERA)).jne("invalid")
    fn.emit(b"\x83\xBE\x98\x00\x00\x00\x00").je("invalid")  # scène utilisée par RenderScene
    fn.emit(b"\x8B\x86\xB8\x01\x00\x00\x85\xC0").je("invalid")  # comportement actif
    fn.emit(b"\x81\x38" + struct.pack("<I", VT_CHASE_CAMERA)).jne("invalid")
    fn.emit(b"\x81\xC6" + struct.pack("<I", OFF_CAMERA_QUATERNION))

    # Vérifie les quatre composantes finies et la norme du quaternion.
    for off in (0, 4, 8, 12):
        fn.emit(b"\x8B\x46" + bytes([off]) + b"\x25\xFF\xFF\xFF\x7F")
        fn.emit(b"\x3D" + struct.pack("<f", 1.01)).ja("invalid")
    fn.emit(b"\xD9\xEE")  # fldz
    for off in (0, 4, 8, 12):
        fn.emit(b"\xD9\x46" + bytes([off]) + b"\xD8\xC8\xDE\xC1")  # fld q; fmul st,st; faddp
    fn.emit(b"\xD9\x1C\x24\x8B\x04\x24")  # fstp dword [esp]; mov eax,[esp]
    fn.emit(b"\x3D" + struct.pack("<f", 0.99)).jb("invalid")
    fn.emit(b"\x3D" + struct.pack("<f", 1.01)).ja("invalid")

    # Rayon central de Camera::MouseDir, R(q) * (0, 0, -1).
    # Le facteur commun 2 s'annule pour atan2. Pile x87 finale : X, Y.
    fn.emit(b"\xD9\x06\xD8\x4E\x04\xD9\x46\x08\xD8\x4E\x0C\xDE\xE9")  # Y/2 = wx - yz
    fn.emit(b"\xD9\x06\xD8\x4E\x08\xD9\x46\x04\xD8\x4E\x0C\xDE\xC1\xD9\xE0")  # X/2 = -(wy + xz)
    fn.emit(b"\xD9\xC0\xD8\xC8\xD9\xC2\xD8\xC8\xDE\xC1\xD9\x1C\x24\x8B\x04\x24")
    fn.emit(b"\x3D" + struct.pack("<f", 2.5e-9)).jae("has_projection")
    fn.emit(b"\xDD\xD8\xDD\xD8").jmp("invalid")  # projection XY de norme < 1e-4
    fn.label("has_projection")
    fn.emit(b"\xD9\xF3\xD9\x1C\x24\x8B\xC4").call(to_milli)  # atan2(Y, X)
    fn.label("done").emit(b"\x83\xC4\x04\x5F\x5E\x5B\xC3")
    return fn.alloc_in(arena, "fn_telem_camera_yaw")
