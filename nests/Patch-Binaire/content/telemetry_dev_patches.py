"""Module de télémétrie texte dev-only pour swkotor2.exe (Steam Aspyr 1.0.2).

Patch réversible et séparé de `combat_log_all`, enregistré sous l'identifiant `telemetry_dev`
dans `k2_injector.PATCH_REGISTRY` (combinable avec `combat_log_all` ou applicable seul) :

  1. `feedback_log.txt` : capture en ajout continu tous les messages de la file Feedback
     (`CSWGuiManager::AddFeedbackMessage` @ `0x007BE090`, y compris `SendMessageToPC` /
     paquet Feedback sous-type 9), vidé une fois au démarrage de l'EXE, horodaté
     `[HH:MM:SS] <msg>\r\n` + flush, avec exclusion des entrées restaurées lors d'un
     chargement de sauvegarde (`LoadCombatMsgList` @ `0x005FCB87` -> retour `0x005FCB8C`).
  2. `game_state.txt` : snapshot `key=value\r\n` réécrit en place depuis l'offset 0 toutes
     les ~200 ms depuis `CSWGuiInGame::Update` (`0x0074C320`, chaîné proprement avec
     `combat_log_hud` s'il est déjà posé). Vérifie chaque pointeur intermédiaire avant
     déréférencement (zéro crash sur écran de chargement ou menu).

Variantes exclusives pour Kotor2-autoplay : v4 (menus) et v5 (menus et cap caméra).

100 % stdlib Python 3 (aucune dépendance externe pour l'injection).
"""

from __future__ import annotations

import struct
from typing import Dict, List

from combat_log_patches import (
    IAT_FLUSH_FILE_BUFFERS,
    IAT_GET_LOCAL_TIME,
    IAT_GET_TICK_COUNT,
    IAT_WRITE_FILE,
    LOG_ORIGINAL_ENTRY,
    LOG_PATH_CAPACITY,
    VA_GUIINGAME_FRAME,
    VA_CGUITEXT_SETTEXT,
    X86Builder,
    _ld_local,
    _mov_mem_imm,
    _mov_mem_r,
    _mov_local_imm,
    _mov_r_imm,
    _mov_r_mem,
    _st_local,
)
from k2_injector import PE32Error, PE32Image, PatchArena, PatchSpec, register_patch
from telemetry_camera_patches import (
    INVALID_YAW,
    OFF_CLIENTINT_MODULE,
    OFF_CLIENTINT_MOVIE_PLAYER,
    OFF_CLIENTINT_STARTING_MODULE,
    OFF_MOVIE_PLAYING,
    OFF_SWGUIMGR_INGAME,
    VT_HUD,
    emit_camera_yaw,
)
from telemetry_menu_patches import MENU_FILENAME, install_menu_state

# ---------------------------------------------------------------------------
# Adresses & offsets vérifiés sur Steam Aspyr Remaster 1.0.2 (ImageBase 0x400000)
# ---------------------------------------------------------------------------

VA_G_APP_MANAGER = 0x00A1B4A4             # CAppManager* (+4 CClientExoApp*, +8 CServerExoApp*)
VA_G_GUI_MANAGER = 0x00A1B49C             # CGuiManager* (+0x8C m_nPanels)

VA_ADD_FEEDBACK_HOOK = 0x007BE139         # Dans CSWGuiManager::AddFeedbackMessage (7 o)
VA_ADD_FEEDBACK_RESUME = 0x007BE140
VA_LOAD_FEEDBACK_RET = 0x005FCB8C         # Retour de CALL AddFeedbackMessage dans LoadCombatMsgList

VA_CLIENT_GET_PLAYER = 0x0073F450         # __thiscall CClientExoApp::GetPlayerCreature() -> CSWCCreature*
VA_CLIENT_GET_PLAYER_ID = 0x0073F470      # __thiscall CClientExoApp::GetPlayerCreatureId() -> OID client
VA_CLIENT_GET_OBJECT = 0x0073F4D0         # __thiscall CClientExoApp::GetObjectById(uint32 clientOid) -> CSWCObject*
VA_CCREATURE_GET_SERVER = 0x0077D800      # __thiscall CSWCCreature::GetServerCreature() -> CSWSCreature*
VA_COBJECT_GET_SERVER = 0x007F2540        # __thiscall CSWCObject::GetServerObject() -> CGameObject*
VA_CGUIMGR_IS_PANEL_OPEN = 0x00410800     # __thiscall CGuiManager::IsPanelOpen(CGuiPanel*) -> int (0|1)
VA_CREATURE_GET_MAX_FP = 0x0057ECA0       # __thiscall CSWSCreature::GetMaxForcePoints() -> int16
VA_PARTY_GET_CREATURE = 0x005FF2C0        # __thiscall CSWPartyTable::GetCreatureByIndex(int slot) -> CSWSCreature*

OFF_CLIENTINT_SWGUIMGR = 0x40             # CClientExoAppInternal::m_pGuiManager (CSWGuiManager*)
OFF_SERVERINT_MODULE = 0x10004            # CServerExoAppInternal::m_pModule (+0x104 CExoString name)
OFF_SERVERINT_PAUSE_BYTE = 0x10078        # CServerExoAppInternal::m_nPauseState (bit 1 = pause joueur)
OFF_SERVERINT_PARTY_TABLE = 0x1F0B4       # CServerExoAppInternal::m_PartyTable (CSWPartyTable embarqué)
OFF_SERVERINT_SOLO = 0x1F2EC              # m_pPartyTable (0x1F0B4) + 0x238 = m_bSoloMode
OFF_INGAME_OID_TARGET = 0x68              # CSWGuiInGame::m_oidTarget (OID client)
OFF_INGAME_TARGET_NAME_CSTR = 0x1824      # +0xCC (panel cible) + 0x1668 (LBL_NAME) + 0xF0 (CGuiText CExoString)
OFF_INGAME_HUD_BAR_PANEL = 0xFFB8         # Sous-panneau HUD actif testé par CSWGuiInGame::Update (0x74C42C)

OFF_SWGUIMGR_GUI_DIALOG = 0x40            # CSWGuiManager::m_pGuiDialog (CSWGuiDialog*, dialog_p)
OFF_SWGUIMGR_GUI_COMPUTER = 0x44          # CSWGuiManager::m_pGuiComputer (CSWGuiComputer*, computer_p)
OFF_SWGUIMGR_CUR_ENTRY_IDX = 0xE0         # CSWGuiManager::m_nCurrentEntryIndex (int32)
OFF_SWGUIMGR_HAS_ENTRIES = 0xE8           # CSWGuiManager::m_bHasEntries (int32)
OFF_SWGUIMGR_ENTRY_SPEAKERS = 0x140       # CSWGuiManager::m_pEntrySpeakers (uint32* client OIDs)
OFF_SWGUIMGR_DIALOG_OWNER = 0x190         # CSWGuiManager::m_oidDialogOwner (uint32 client OID)

OFF_GUIDLG_NUM_REPLIES = 0x70             # CSWGuiDialog::m_nNumReplies (int32, <= 30)
OFF_GUIDLG_REPLY_TEXT_BASE = 0x164        # +0x74 (array CGuiButton[30]) + 0xF0 (CGuiText CExoString)
OFF_GUIDLG_REPLY_STRIDE = 0x148           # Taille d'un élément de réponse dans CSWGuiDialog
OFF_GUIDLG_LBREPLIES_FLAGS = 0x27A8       # +0x2760 (LB_REPLIES) + 0x48 (flags; bit 1 = visible)
OFF_GUIDLG_ENTRY_TEXT_CSTR = 0x2BB0       # CSWGuiDialog::m_sEntryText (CExoString -> char* à +0x2BB0)

OFF_OBJ_TYPE = 0x08                       # CGameObject::m_nObjectType (> 4 => CSWSObject)
OFF_OBJ_TAG = 0x18                        # CSWSObject::m_sTag (CExoString -> char* à +0x18)
OFF_OBJ_POS_X = 0x94                      # CSWSObject::m_vPosition.{x, y, z} (3 floats)
OFF_OBJ_POS_Y = 0x98
OFF_OBJ_POS_Z = 0x9C
OFF_OBJ_ORI_X = 0xA0                      # CSWSObject::m_vOrientation.{x, y, z} (3 floats)
OFF_OBJ_ORI_Y = 0xA4
OFF_CREATURE_IN_COMBAT = 0x520            # CSWSCreature::m_bInCombat (int32)
OFF_CREATURE_STATS = 0x1198               # CSWSCreature::m_pStats (CSWSCreatureStats*)
OFF_STATS_CUR_FP = 0x130                  # int16 current FP
OFF_STATS_TEMP_FP = 0x132                 # uint16 temp FP

VT_AS_SW_OBJECT = 0x10                    # CGameObject::AsSWObject()
VT_GET_MAX_HP = 0x98                      # CSWSObject::GetMaxHitPoints(int) -> int16
VT_GET_CUR_HP = 0x9C                      # CSWSObject::GetCurrentHitPoints(int) -> int16

OID_INVALID = 0x7F000000
GAME_STATE_INTERVAL_MS = 200
FB_FILENAME = b"feedback_log.txt\0"
GS_FILENAME = b"game_state.txt\0"
FB_LINE_CAPACITY = 512
BARK_SET_TEXT = 0x008BE0B3  # CSWGuiBarkBubble::SetBark -> LBL_BARKTEXT
BARK_PREFIX = b"[BULLE] "
GS_BUF_CAPACITY = 4096
GS_V4_BUF_CAPACITY = 5120
DLG_MAX_REPLIES = 9
DLG_TEXT_MAX_CHARS = 384
DLG_REPLY_MAX_CHARS = 240


def _emit_helpers(arena: PatchArena) -> Dict[str, int]:
    """Alloue les petites routines utilitaires de formatage ASCII dans `.ovpatch`."""
    const_1000f = arena.alloc_bytes("telem_const_1000f", struct.pack("<f", 1000.0), align=4)

    # 1. fn_telem_append_cstr:
    #    Entrée : esi = const char* (ou 0), edi = dst, ecx = max_chars
    #    Copie jusqu'à max_chars octets non nuls en remplaçant \r/\n par espace. Avance edi.
    a = X86Builder()
    a.emit(b"\x85\xF6").je("done")               # test esi, esi ; je done
    a.emit(b"\x85\xC9").je("done")               # test ecx, ecx ; je done
    a.label("loop")
    a.emit(b"\x8A\x06")                          # mov al, [esi]
    a.emit(b"\x84\xC0").je("done")               # test al, al ; je done
    a.emit(b"\x3C\x0D").je("space")              # cmp al, '\r'
    a.emit(b"\x3C\x0A").jne("store")             # cmp al, '\n'
    a.label("space")
    a.emit(b"\xB0\x20")                          # mov al, ' '
    a.label("store")
    a.emit(b"\x88\x07")                          # mov [edi], al
    a.emit(b"\x46\x47\x49")                      # inc esi ; inc edi ; dec ecx
    a.jne("loop")
    a.label("done")
    a.emit(b"\xC3")                              # ret
    fn_append_cstr = a.alloc_in(arena, "fn_telem_append_cstr")

    # 2. fn_telem_append_u32 / fn_telem_append_i32:
    #    Entrée : eax = valeur, edi = dst. Préserve ebx, esi, ebp. Avance edi.
    a = X86Builder()
    a.emit(b"\x52\x51\x53")                      # push edx ; push ecx ; push ebx
    a.emit(b"\x83\xEC\x10")                      # sub esp, 16 (tampon chiffres inversés)
    a.emit(b"\x31\xC9")                          # xor ecx, ecx (nb chiffres)
    a.emit(b"\xBB\x0A\x00\x00\x00")              # mov ebx, 10
    a.label("div_loop")
    a.emit(b"\x31\xD2")                          # xor edx, edx
    a.emit(b"\xF7\xF3")                          # div ebx (eax = q, edx = r)
    a.emit(b"\x80\xC2\x30")                      # add dl, '0'
    a.emit(b"\x88\x14\x0C")                      # mov [esp+ecx], dl
    a.emit(b"\x41")                              # inc ecx
    a.emit(b"\x85\xC0").jne("div_loop")
    a.label("copy_loop")
    a.emit(b"\x49")                              # dec ecx
    a.emit(b"\x8A\x04\x0C")                      # mov al, [esp+ecx]
    a.emit(b"\x88\x07\x47")                      # mov [edi], al ; inc edi
    a.emit(b"\x85\xC9").jne("copy_loop")
    a.emit(b"\x83\xC4\x10")                      # add esp, 16
    a.emit(b"\x5B\x59\x5A\xC3")                  # pop ebx ; pop ecx ; pop edx ; ret
    fn_append_u32 = a.alloc_in(arena, "fn_telem_append_u32")

    a = X86Builder()
    a.emit(b"\x85\xC0").jns("pos")               # test eax, eax ; jns pos
    a.emit(b"\xC6\x07\x2D\x47")                  # mov byte [edi], '-' ; inc edi
    a.emit(b"\xF7\xD8")                          # neg eax
    a.label("pos")
    a.jmp(fn_append_u32)
    fn_append_i32 = a.alloc_in(arena, "fn_telem_append_i32")

    # 3. fn_telem_kv_i32 : esi = "key=", eax = int32, edi = dst -> "key=<i32>\r\n"
    a = X86Builder()
    a.emit(b"\x50")                              # push eax
    _mov_r_imm(a, "ecx", 64)
    a.call(fn_append_cstr)
    a.emit(b"\x58")                              # pop eax
    a.call(fn_append_i32)
    a.emit(b"\xC6\x07\x0D\xC6\x47\x01\x0A\x83\xC7\x02\xC3")  # "\r\n" ; add edi, 2 ; ret
    fn_kv_i32 = a.alloc_in(arena, "fn_telem_kv_i32")

    # 4. fn_telem_kv_u32 : esi = "key=", eax = uint32, edi = dst -> "key=<u32>\r\n"
    a = X86Builder()
    a.emit(b"\x50")
    _mov_r_imm(a, "ecx", 64)
    a.call(fn_append_cstr)
    a.emit(b"\x58")
    a.call(fn_append_u32)
    a.emit(b"\xC6\x07\x0D\xC6\x47\x01\x0A\x83\xC7\x02\xC3")
    fn_kv_u32 = a.alloc_in(arena, "fn_telem_kv_u32")

    # 5. fn_telem_kv_str_n : esi = "key=", eax = const char* (ou 0), edx = max_chars, edi = dst
    a = X86Builder()
    a.emit(b"\x50\x52")                          # push eax (val) ; push edx (max_chars)
    _mov_r_imm(a, "ecx", 64)
    a.call(fn_append_cstr)
    a.emit(b"\x59\x5E")                          # pop ecx (max_chars) ; pop esi (val)
    a.call(fn_append_cstr)
    a.emit(b"\xC6\x07\x0D\xC6\x47\x01\x0A\x83\xC7\x02\xC3")
    fn_kv_str_n = a.alloc_in(arena, "fn_telem_kv_str_n")

    # 5b. fn_telem_kv_str : esi = "key=", eax = const char* (ou 0), edi = dst -> "key=<str>\r\n" (max 63)
    a = X86Builder()
    _mov_r_imm(a, "edx", 63)
    a.jmp(fn_kv_str_n)
    fn_kv_str = a.alloc_in(arena, "fn_telem_kv_str")

    # 6. fn_telem_f32_to_milli : eax = float32* -> eax = round(*eax * 1000.0f)
    a = X86Builder()
    a.emit(b"\xD9\x00")                          # fld dword ptr [eax]
    a.emit(b"\xD8\x0D" + struct.pack("<I", const_1000f))  # fmul dword ptr [1000.0f]
    a.emit(b"\x83\xEC\x04")                      # sub esp, 4
    a.emit(b"\xDB\x1C\x24")                      # fistp dword ptr [esp]
    a.emit(b"\x58\xC3")                          # pop eax ; ret
    fn_f32_to_milli = a.alloc_in(arena, "fn_telem_f32_to_milli")

    return {
        "append_cstr": fn_append_cstr,
        "append_u32": fn_append_u32,
        "append_i32": fn_append_i32,
        "kv_i32": fn_kv_i32,
        "kv_u32": fn_kv_u32,
        "kv_str": fn_kv_str,
        "kv_str_n": fn_kv_str_n,
        "f32_to_milli": fn_f32_to_milli,
    }


def _install_telemetry_startup(
    pe: PE32Image, arena: PatchArena, fb_handle_va: int, gs_handle_va: int,
    menu_handle_va: int = 0,
) -> int:
    """Chaîne l'ouverture initiale de `feedback_log.txt` et `game_state.txt` à l'entrée PE."""
    entry_offset = pe.opt_off + 0x10
    entry_rva = struct.unpack_from("<I", pe.data, entry_offset)[0]
    prev_entry_va = pe.image_base + entry_rva
    ovpatch = pe.get_section(".ovpatch")
    ov_lo = pe.image_base + ovpatch.virtual_address if ovpatch else 0
    ov_hi = ov_lo + ovpatch.virtual_size if ovpatch else 0
    if prev_entry_va != LOG_ORIGINAL_ENTRY and not (ov_lo <= prev_entry_va < ov_hi):
        raise PE32Error(
            f"Point d'entrée PE inattendu pour telemetry_dev : 0x{prev_entry_va:08x}."
        )

    names = {
        "GetModuleFileNameA",
        "GetLastError",
        "SetLastError",
        "CreateFileA",
        "SetEndOfFile",
    }
    imports = pe.find_iat_imports(names)
    iat = {name: imports.get(f"KERNEL32.dll!{name}", 0) for name in names}
    if missing := sorted(name for name, va in iat.items() if not va):
        raise PE32Error(f"Imports manquants pour telemetry_dev : {', '.join(missing)}")

    path_buf = arena.alloc_zero("telem_path", LOG_PATH_CAPACITY)
    fb_name = arena.alloc_bytes("telem_fb_filename", FB_FILENAME)
    gs_name = arena.alloc_bytes("telem_gs_filename", GS_FILENAME)
    if menu_handle_va:
        menu_name = arena.alloc_bytes("telem_menu_filename", MENU_FILENAME)

    asm = X86Builder()
    asm.emit(b"\x9C\x60\xFC")                     # pushfd ; pushad ; cld
    asm.call_iat(iat["GetLastError"])
    asm.emit(b"\x50")                             # sauve GetLastError()

    # Résout le dossier de l'exécutable dans path_buf
    asm.push_imm32(LOG_PATH_CAPACITY).push_imm32(path_buf).push_imm8(0)
    asm.call_iat(iat["GetModuleFileNameA"])
    asm.emit(b"\x85\xC0").je("resume")
    asm.emit(b"\x3D" + struct.pack("<I", LOG_PATH_CAPACITY)).jae("resume")
    asm.label("find_sep")
    asm.emit(b"\x48").jns("check_sep")
    asm.jmp("resume")
    asm.label("check_sep")
    asm.emit(b"\x80\xB8" + struct.pack("<I", path_buf) + b"\x5C").jne("find_sep")
    asm.emit(b"\x40")                             # conserve le '\\'
    max_name = max(len(FB_FILENAME), len(GS_FILENAME))
    if menu_handle_va:
        max_name = max(max_name, len(MENU_FILENAME))
    asm.emit(b"\x3D" + struct.pack("<I", LOG_PATH_CAPACITY - max_name)).ja("resume")
    asm.emit(b"\x89\xC5")                         # ebp = longueur du dossier

    # 1. Ouvre feedback_log.txt (OPEN_ALWAYS + FILE_SHARE_READ|WRITE = 3 + SetEndOfFile)
    asm.emit(b"\x8D\xBD" + struct.pack("<I", path_buf))  # lea edi, [ebp+path_buf]
    _mov_r_imm(asm, "esi", fb_name)
    _mov_r_imm(asm, "ecx", len(FB_FILENAME))
    asm.emit(b"\xF3\xA4")
    asm.push_imm8(0).push_imm32(0x80).push_imm8(4).push_imm8(0).push_imm8(3)
    asm.push_imm32(0x40000000).push_imm32(path_buf)      # GENERIC_WRITE
    asm.call_iat(iat["CreateFileA"])
    asm.emit(b"\x83\xF8\xFF").je("open_gs")
    asm.emit(b"\x89\xC3")                         # ebx = hFeedback
    asm.emit(b"\x53").call_iat(iat["SetEndOfFile"])
    _mov_mem_r(asm, fb_handle_va, "ebx")

    # 2. Ouvre game_state.txt (CREATE_ALWAYS=2 + FILE_SHARE_READ|WRITE=3)
    asm.label("open_gs")
    asm.emit(b"\x8D\xBD" + struct.pack("<I", path_buf))
    _mov_r_imm(asm, "esi", gs_name)
    _mov_r_imm(asm, "ecx", len(GS_FILENAME))
    asm.emit(b"\xF3\xA4")
    asm.push_imm8(0).push_imm32(0x80).push_imm8(2).push_imm8(0).push_imm8(3)
    asm.push_imm32(0x40000000).push_imm32(path_buf)
    asm.call_iat(iat["CreateFileA"])
    asm.emit(b"\x83\xF8\xFF").je("open_menu" if menu_handle_va else "resume")
    _mov_mem_r(asm, gs_handle_va, "eax")

    if menu_handle_va:
        asm.label("open_menu")
        asm.emit(b"\x8D\xBD" + struct.pack("<I", path_buf))
        _mov_r_imm(asm, "esi", menu_name)
        _mov_r_imm(asm, "ecx", len(MENU_FILENAME))
        asm.emit(b"\xF3\xA4")
        asm.push_imm8(0).push_imm32(0x80).push_imm8(2).push_imm8(0).push_imm8(3)
        asm.push_imm32(0x40000000).push_imm32(path_buf)
        asm.call_iat(iat["CreateFileA"])
        asm.emit(b"\x83\xF8\xFF").je("resume")
        _mov_mem_r(asm, menu_handle_va, "eax")

    asm.label("resume")
    asm.call_iat(iat["SetLastError"])             # consomme le GetLastError() empilé
    asm.emit(b"\x61\x9D")                         # popad ; popfd
    asm.jmp(prev_entry_va)

    stub_va = asm.alloc_in(arena, "stub_telemetry_startup")
    struct.pack_into("<I", pe.data, entry_offset, stub_va - pe.image_base)
    return stub_va


def _emit_feedback_line(
    arena: PatchArena, fb_handle_va: int, *, bubble_imports: Dict[str, int] | None = None,
) -> int:
    """eax = CExoString*. Les bulles allouent une ligne à la taille du texte natif."""
    if bubble_imports is None:
        line_buf = arena.alloc_zero("telem_fb_line_buf", FB_LINE_CAPACITY, align=4)
    L_WRITTEN = -0x14
    L_TEXT_SIZE = -0x18
    L_HEAP = -0x1C
    L_BUFFER = -0x20
    fn = X86Builder()
    fn.emit(b"\x55\x8B\xEC\x83\xEC" + bytes([0x20 if bubble_imports else 0x18]) + b"\x53\x56\x57")
    fn.emit(b"\x85\xC0").je("done")
    fn.emit(b"\x8B\x30")                              # mov esi, [eax] (const char*)
    fn.emit(b"\x85\xF6").je("done")
    fn.emit(b"\x80\x3E\x00").je("done")               # chaîne vide
    _mov_r_mem(fn, "ebx", fb_handle_va)
    fn.emit(b"\x85\xDB").je("done")
    if bubble_imports:
        # Le constructeur natif alimente CExoString+4 avec strlen + 1.
        fn.emit(b"\x8B\x40\x04\x83\xE8\x01").jbe("done")
        _st_local(fn, "eax", L_TEXT_SIZE)
        fn.emit(b"\x83\xC0" + bytes([11 + len(BARK_PREFIX) + 2])).jb("done")
        fn.emit(b"\x50").call_iat(bubble_imports["KERNEL32.dll!GetProcessHeap"])
        fn.emit(b"\x59\x85\xC0").je("done")
        _st_local(fn, "eax", L_HEAP)
        fn.emit(b"\x51").push_imm8(0).emit(b"\x50")
        fn.call_iat(bubble_imports["KERNEL32.dll!HeapAlloc"])
        fn.emit(b"\x85\xC0").je("done")
        _st_local(fn, "eax", L_BUFFER)

    # GetLocalTime([ebp-0x10])
    fn.emit(b"\x8D\x45\xF0\x50").call_iat(IAT_GET_LOCAL_TIME)

    # Formate "[HH:MM:SS] " dans line_buf
    if bubble_imports:
        _ld_local(fn, "edi", L_BUFFER)
    else:
        _mov_r_imm(fn, "edi", line_buf)
    fn.emit(b"\xC6\x07\x5B\x47")                      # '['
    for off, sep in ((0x08, 0x3A), (0x0A, 0x3A), (0x0C, 0x5D)):
        fn.emit(b"\x0F\xB7\x45" + struct.pack("<b", -0x10 + off))  # movzx eax, word [ebp-16+off]
        fn.emit(b"\xB1\x0A\xF6\xF1")                  # mov cl, 10 ; div cl (al=q, ah=r)
        fn.emit(b"\x04\x30\x88\x07\x47")              # add al, '0' ; mov [edi], al ; inc edi
        fn.emit(b"\x80\xC4\x30\x88\x27\x47")          # add ah, '0' ; mov [edi], ah ; inc edi
        fn.emit(b"\xC6\x07" + bytes([sep]) + b"\x47") # ':' ou ']'
    fn.emit(b"\xC6\x07\x20\x47")                      # ' '

    if bubble_imports:
        for ch in BARK_PREFIX:
            fn.emit(b"\xC6\x07" + bytes([ch]) + b"\x47")
        _ld_local(fn, "ecx", L_TEXT_SIZE)
    else:
        _mov_r_imm(fn, "ecx", FB_LINE_CAPACITY - 14)
    fn.label("copy")
    fn.emit(b"\x8A\x06\x84\xC0").je("end_copy")
    fn.emit(b"\x3C\x0D").je("sp")
    fn.emit(b"\x3C\x0A").jne("put")
    fn.label("sp")
    fn.emit(b"\xB0\x20")
    fn.label("put")
    fn.emit(b"\x88\x07\x46\x47\x49").jne("copy")
    fn.label("end_copy")
    fn.emit(b"\xC6\x07\x0D\xC6\x47\x01\x0A\x83\xC7\x02")  # "\r\n"

    if bubble_imports:
        _ld_local(fn, "esi", L_BUFFER)
        fn.emit(b"\x29\xF7")  # edi = octets restants; esi = début restant
        fn.label("write")
        _mov_local_imm(fn, L_WRITTEN, 0)
        fn.push_imm8(0).emit(b"\x8D\x45\xEC\x50\x57\x56\x53").call_iat(IAT_WRITE_FILE)
        fn.emit(b"\x85\xC0").je("flush")
        _ld_local(fn, "eax", L_WRITTEN)
        fn.emit(b"\x85\xC0").je("flush")
        fn.emit(b"\x39\xF8").jae("flush")
        fn.emit(b"\x01\xC6\x29\xC7").jmp("write")
        fn.label("flush")
    else:
        fn.emit(b"\x89\xF8\x2D" + struct.pack("<I", line_buf))  # eax = len
        fn.push_imm8(0).emit(b"\x8D\x4D\xEC\x51\x50").push_imm32(line_buf).emit(b"\x53")
        fn.call_iat(IAT_WRITE_FILE)
    fn.emit(b"\x53").call_iat(IAT_FLUSH_FILE_BUFFERS)
    if bubble_imports:
        _ld_local(fn, "eax", L_BUFFER)
        fn.emit(b"\x50").push_imm8(0)
        _ld_local(fn, "eax", L_HEAP)
        fn.emit(b"\x50").call_iat(bubble_imports["KERNEL32.dll!HeapFree"])

    fn.label("done")
    fn.emit(b"\x5F\x5E\x5B\x8B\xE5\x5D\xC3")          # pop edi/esi/ebx ; mov esp, ebp ; pop ebp ; ret
    return fn.alloc_in(arena, "fn_export_bark" if bubble_imports else "fn_export_feedback_line")


def _install_bubbles(pe: PE32Image, arena: PatchArena, handle_va: int) -> str:
    names = {"GetLastError", "SetLastError", "GetProcessHeap", "HeapAlloc", "HeapFree"}
    imports = pe.find_iat_imports(names)
    missing = {f"KERNEL32.dll!{name}" for name in names} - imports.keys()
    if missing:
        raise PE32Error(f"Imports manquants pour les bulles : {', '.join(sorted(missing))}")
    writer = _emit_feedback_line(arena, handle_va, bubble_imports=imports)
    hook = X86Builder()
    hook.emit(b"\x9C\x60").call_iat(imports["KERNEL32.dll!GetLastError"]).emit(b"\x50")
    # Le CALL natif a déjà empilé son retour. L'argument est ici à esp+44.
    hook.emit(b"\x8B\x44\x24\x2C").call(writer)
    hook.call_iat(imports["KERNEL32.dll!SetLastError"]).emit(b"\x61\x9D").jmp(VA_CGUITEXT_SETTEXT)
    stub = hook.alloc_in(arena, "stub_bark_export")
    pe.write_va(
        BARK_SET_TEXT,
        b"\xE8" + struct.pack("<i", stub - BARK_SET_TEXT - 5),
        expected=b"\xE8" + struct.pack("<i", VA_CGUITEXT_SETTEXT - BARK_SET_TEXT - 5),
    )
    return f"Bulles CSWGuiBarkBubble dans feedback_log.txt @ 0x{stub:08x}."


def _install_feedback_export(
    pe: PE32Image, arena: PatchArena, fb_handle_va: int
) -> tuple[int, int]:
    """Hook `CSWGuiManager::AddFeedbackMessage` (0x7BE139) -> `feedback_log.txt`."""
    fn_va = _emit_feedback_line(arena, fb_handle_va)

    # Trampoline @ 0x007BE139 (7 octets : 8b 55 08 52 8b 45 f0)
    hook = X86Builder()
    hook.emit(b"\x81\x7D\x04" + struct.pack("<I", VA_LOAD_FEEDBACK_RET))  # cmp [ebp+4], ret_load
    hook.je("skip_export")
    hook.emit(b"\x60\x9C")                            # pushad ; pushfd
    hook.emit(b"\x8B\x45\x08")                        # mov eax, [ebp+8] (CExoString* msg)
    hook.call(fn_va)
    hook.emit(b"\x9D\x61")                            # popfd ; popad
    hook.label("skip_export")
    hook.emit(bytes.fromhex("8b 55 08 52 8b 45 f0"))
    hook.jmp(VA_ADD_FEEDBACK_RESUME)
    stub_va = hook.alloc_in(arena, "stub_feedback_export_hook")

    pe.write_trampoline_jmp(
        VA_ADD_FEEDBACK_HOOK,
        stub_va,
        overwrite_len=7,
        expected=bytes.fromhex("8b 55 08 52 8b 45 f0"),
    )
    return fn_va, stub_va


def _install_game_state_hook(
    pe: PE32Image,
    arena: PatchArena,
    gs_handle_va: int,
    helpers: Dict[str, int],
    *, version: int = 3,
) -> tuple[int, int]:
    """Construit le relevé, appelé depuis le HUD (v3/v4) ou les menus (v5)."""
    v4 = version >= 4
    v5 = version == 5
    if v5 and pe.read_va(VA_CLIENT_GET_PLAYER_ID, 28) != bytes.fromhex(
        "55 8b ec 83 ec 08 89 4d f8 8b 45 f8 8b 48 04 8b 51 20 89 55 fc 8b 45 fc 8b e5 5d c3"
    ):
        raise PE32Error("Signature GetPlayerCreatureId inattendue.")
    names = {"SetFilePointer", "SetEndOfFile"}
    imports = pe.find_iat_imports(names)
    iat_set_fp = imports.get("KERNEL32.dll!SetFilePointer", 0)
    iat_set_eof = imports.get("KERNEL32.dll!SetEndOfFile", 0)
    if not iat_set_fp or not iat_set_eof:
        raise PE32Error("Imports SetFilePointer/SetEndOfFile introuvables.")

    gs_last_tick = arena.alloc_zero("telem_gs_last_tick", 4, align=4)
    capacity = GS_V4_BUF_CAPACITY if v4 else GS_BUF_CAPACITY
    gs_buf = arena.alloc_zero("telem_gs_out_buf", capacity, align=4)
    if v4:
        running_va = arena.alloc_zero("telem_unpaused_samples", 4, align=4)

    # Alloue toutes les clés ASCII "key=" une seule fois (v2 + v3 party + v3 dialog)
    key_names = [
        "tick", "ingame", "paused", "pause_mask", "solo", "hud_visible", "hud_bar_active",
        "gui_panels", "module", "leader_valid", "combat", "leader_x_mm", "leader_y_mm",
        "leader_z_mm", "leader_ox_milli", "leader_oy_milli", "leader_hp", "leader_hp_max",
        "leader_fp", "leader_fp_max", "target_valid", "target_x_mm", "target_y_mm",
        "target_hp", "target_hp_max", "target_name",
        "party_count",
        "party1_valid", "party1_name", "party1_hp", "party1_hp_max", "party1_fp",
        "party1_fp_max", "party1_x_mm", "party1_y_mm", "party1_combat",
        "party2_valid", "party2_name", "party2_hp", "party2_hp_max", "party2_fp",
        "party2_fp_max", "party2_x_mm", "party2_y_mm", "party2_combat",
        "dlg_active", "dlg_speaker", "dlg_text", "dlg_reply_count",
    ] + [f"dlg_reply_{i}" for i in range(1, DLG_MAX_REPLIES + 1)]
    if v4:
        key_names.extend(["telemetry_version", "unpaused_samples", "target_id", "target_tag", "dlg_kind", "snapshot_tick"])
    if v5:
        key_names.extend(["camera_valid", "camera_yaw_mrad", "leader_tag", "leader_id"])
    keys: Dict[str, int] = {
        k: arena.alloc_cstr(f"telem_k_{k}", f"{k}=") for k in key_names
    }
    reply_key_table = arena.alloc_bytes(
        "telem_dlg_reply_keys",
        struct.pack(
            f"<{DLG_MAX_REPLIES}I",
            *(keys[f"dlg_reply_{i}"] for i in range(1, DLG_MAX_REPLIES + 1)),
        ),
        align=4,
    )

    # fn_write_game_state(ebx = CSWGuiInGame*, eax = uint32 tick)
    # Locals : -0x04 pInGame, -0x08 tick, -0x0C pClientApp, -0x10 pServerApp,
    #          -0x14 pServerInt, -0x18 pLeader, -0x1C pTarget, -0x20 written,
    #          -0x24 pParty1, -0x28 pParty2, -0x2C pSWGuiMgr, -0x30 pActiveDlg,
    #          -0x34 dlgIdx, -0x38 dlgCnt
    L_INGAME = -0x04
    L_TICK = -0x08
    L_CLAPP = -0x0C
    L_SRVAPP = -0x10
    L_SRVINT = -0x14
    L_LEADER = -0x18
    L_TARGET = -0x1C
    L_WRITTEN = -0x20
    L_PARTY1 = -0x24
    L_PARTY2 = -0x28
    L_SWGUIMGR = -0x2C
    L_ACTIVEDLG = -0x30
    L_DLG_IDX = -0x34
    L_DLG_CNT = -0x38
    L_CAMERA_YAW = -0x3C

    fn = X86Builder()
    fn.emit(b"\x55\x8B\xEC\x83\xEC" + bytes([0x3C if v5 else 0x38]) + b"\x53\x56\x57")
    if v5:
        fn.emit(b"\x31\xDB")  # le hook commun ne fournit pas de pointeur HUD
        _mov_local_imm(fn, L_CAMERA_YAW, INVALID_YAW)
    _st_local(fn, "ebx", L_INGAME)
    _st_local(fn, "eax", L_TICK)
    fn.emit(b"\x31\xD2")                              # xor edx, edx
    for loc in (L_LEADER, L_TARGET, L_PARTY1, L_PARTY2, L_SWGUIMGR, L_ACTIVEDLG):
        _st_local(fn, "edx", loc)
    _mov_r_imm(fn, "edi", gs_buf)

    # tick=<u32>
    _mov_r_imm(fn, "esi", keys["tick"])
    fn.call(helpers["kv_u32"])

    if v4:
        _mov_r_imm(fn, "esi", keys["telemetry_version"])
        _mov_r_imm(fn, "eax", version)
        fn.call(helpers["kv_u32"])

    # Vérifie toute la chaîne g_pAppManager -> ClientApp/ClientInt & ServerApp/ServerInt
    _mov_r_mem(fn, "eax", VA_G_APP_MANAGER)
    fn.emit(b"\x85\xC0").je("not_ingame")
    fn.emit(b"\x8B\x48\x04")                          # mov ecx, [eax+4] (CClientExoApp*)
    fn.emit(b"\x85\xC9").je("not_ingame")
    _st_local(fn, "ecx", L_CLAPP)
    fn.emit(b"\x8B\x51\x04")                          # mov edx, [ecx+4] (CClientExoAppInternal*)
    fn.emit(b"\x85\xD2").je("not_ingame")
    if v5:
        fn.emit(b"\x83\xBA" + struct.pack("<I", OFF_CLIENTINT_STARTING_MODULE) + b"\x00").jne("not_ingame")
        fn.emit(b"\x83\x7A" + bytes([OFF_CLIENTINT_MODULE, 0])).je("not_ingame")
        fn.emit(b"\x8B\x4A" + bytes([OFF_CLIENTINT_SWGUIMGR]) + b"\x85\xC9").je("not_ingame")
        fn.emit(b"\x8B\x99" + struct.pack("<I", OFF_SWGUIMGR_INGAME) + b"\x85\xDB").je("not_ingame")
        fn.emit(b"\x81\x3B" + struct.pack("<I", VT_HUD)).jne("not_ingame")
        _st_local(fn, "ebx", L_INGAME)
    fn.emit(b"\x8B\x48\x08")                          # mov ecx, [eax+8] (CServerExoApp*)
    fn.emit(b"\x85\xC9").je("not_ingame")
    _st_local(fn, "ecx", L_SRVAPP)
    fn.emit(b"\x8B\x51\x04")                          # mov edx, [ecx+4] (CServerExoAppInternal*)
    fn.emit(b"\x85\xD2").je("not_ingame")
    _st_local(fn, "edx", L_SRVINT)
    fn.jmp("is_ingame")

    fn.label("not_ingame")
    for k in ("ingame", "leader_valid", "target_valid"):
        _mov_r_imm(fn, "esi", keys[k])
        fn.emit(b"\x31\xC0")
        fn.call(helpers["kv_i32"])
    fn.jmp("flush_buf")

    fn.label("is_ingame")
    _mov_r_imm(fn, "esi", keys["ingame"])
    _mov_r_imm(fn, "eax", 1)
    fn.call(helpers["kv_i32"])

    # paused = (byte [pServerInt + 0x10078] >> 1) & 1 ; pause_mask = byte [pServerInt + 0x10078]
    _ld_local(fn, "ebx", L_SRVINT)
    fn.emit(b"\x0F\xB6\x83" + struct.pack("<I", OFF_SERVERINT_PAUSE_BYTE))  # movzx eax, byte [ebx+0x10078]
    fn.emit(b"\x50")                                  # sauve pause_mask
    fn.emit(b"\xD1\xE8\x83\xE0\x01")                  # shr eax, 1 ; and eax, 1
    _mov_r_imm(fn, "esi", keys["paused"])
    fn.call(helpers["kv_i32"])
    fn.emit(b"\x58")                                  # restaure pause_mask
    if v4:
        # Compter les relevés où le masque effectivement publié est nul.
        fn.emit(b"\x85\xC0").jne("emit_mask")
        fn.emit(b"\xFF\x05" + struct.pack("<I", running_va))
        fn.label("emit_mask")
    _mov_r_imm(fn, "esi", keys["pause_mask"])
    fn.call(helpers["kv_u32"])

    if v4:
        _mov_r_mem(fn, "eax", running_va)
        _mov_r_imm(fn, "esi", keys["unpaused_samples"])
        fn.call(helpers["kv_u32"])

    # solo = dword [pServerInt + 0x1F2EC] & 1
    _ld_local(fn, "ebx", L_SRVINT)
    fn.emit(b"\x8B\x83" + struct.pack("<I", OFF_SERVERINT_SOLO))
    fn.emit(b"\x83\xE0\x01")
    _mov_r_imm(fn, "esi", keys["solo"])
    fn.call(helpers["kv_i32"])

    # hud_visible = CGuiManager::IsPanelOpen(pInGame)
    _mov_r_mem(fn, "ecx", VA_G_GUI_MANAGER)
    _ld_local(fn, "ebx", L_INGAME)
    fn.emit(b"\x31\xC0")
    fn.emit(b"\x85\xC9").je("emit_hud_vis")
    fn.emit(b"\x85\xDB").je("emit_hud_vis")
    fn.emit(b"\x53")                                  # push pInGame
    fn.call(VA_CGUIMGR_IS_PANEL_OPEN)
    fn.label("emit_hud_vis")
    _mov_r_imm(fn, "esi", keys["hud_visible"])
    fn.call(helpers["kv_i32"])

    # hud_bar_active = CGuiManager::IsPanelOpen(pInGame + 0xFFB8) (test exact de CSWGuiInGame::Update)
    _mov_r_mem(fn, "ecx", VA_G_GUI_MANAGER)
    _ld_local(fn, "ebx", L_INGAME)
    fn.emit(b"\x31\xC0")
    fn.emit(b"\x85\xC9").je("emit_hud_bar")
    fn.emit(b"\x85\xDB").je("emit_hud_bar")
    fn.emit(b"\x8D\x83" + struct.pack("<I", OFF_INGAME_HUD_BAR_PANEL))  # lea eax, [ebx+0xFFB8]
    fn.emit(b"\x50")                                  # push pInGame+0xFFB8
    fn.call(VA_CGUIMGR_IS_PANEL_OPEN)
    fn.label("emit_hud_bar")
    _mov_r_imm(fn, "esi", keys["hud_bar_active"])
    fn.call(helpers["kv_i32"])

    # gui_panels = [ [g_pGuiManager] + 0x8C ]
    _mov_r_mem(fn, "ecx", VA_G_GUI_MANAGER)
    fn.emit(b"\x31\xC0")
    fn.emit(b"\x85\xC9").je("emit_panels")
    fn.emit(b"\x8B\x81\x8C\x00\x00\x00")
    fn.label("emit_panels")
    _mov_r_imm(fn, "esi", keys["gui_panels"])
    fn.call(helpers["kv_i32"])

    # module = [ [pServerInt + 0x10004] + 0x104 ]
    _ld_local(fn, "ebx", L_SRVINT)
    fn.emit(b"\x8B\x83" + struct.pack("<I", OFF_SERVERINT_MODULE))
    fn.emit(b"\x85\xC0").je("emit_mod")
    fn.emit(b"\x8B\x80\x04\x01\x00\x00")              # mov eax, [eax+0x104] (CExoString.m_sString)
    fn.label("emit_mod")
    _mov_r_imm(fn, "esi", keys["module"])
    fn.call(helpers["kv_str"])

    # --- LEADER (chaîne native client -> serveur : GetPlayerCreature -> GetServerCreature) ---
    _ld_local(fn, "ecx", L_CLAPP)
    fn.call(VA_CLIENT_GET_PLAYER)                     # CSWCCreature*
    fn.emit(b"\x85\xC0").je("no_leader")
    fn.emit(b"\x89\xC1")                              # mov ecx, eax
    fn.call(VA_CCREATURE_GET_SERVER)                  # CSWSCreature*
    fn.emit(b"\x85\xC0").je("no_leader")
    _st_local(fn, "eax", L_LEADER)
    fn.emit(b"\x89\xC3")                              # ebx = pLeader

    _mov_r_imm(fn, "esi", keys["leader_valid"])
    _mov_r_imm(fn, "eax", 1)
    fn.call(helpers["kv_i32"])

    if v5:
        # Identifiant utilisé par GetPlayerCreature, dans le même espace client que target_id.
        _ld_local(fn, "ecx", L_CLAPP)
        fn.call(VA_CLIENT_GET_PLAYER_ID)
        fn.emit(b"\x89\xC2\x81\xE2\xFF\xFF\xFF\x7F")  # valide sans le drapeau client, publie eax intact
        fn.emit(b"\x85\xD2").je("check_leader_tag")
        fn.emit(b"\x81\xFA" + struct.pack("<I", OID_INVALID)).je("check_leader_tag")
        _mov_r_imm(fn, "esi", keys["leader_id"])
        fn.call(helpers["kv_u32"])

        fn.label("check_leader_tag")
        fn.emit(b"\x8B\x43" + struct.pack("<b", OFF_OBJ_TAG))  # CSWSObject::m_sTag, comme partyN_name
        fn.emit(b"\x85\xC0").je("leader_combat")
        fn.emit(b"\x80\x38\x00").je("leader_combat")
        _mov_r_imm(fn, "esi", keys["leader_tag"])
        fn.call(helpers["kv_str"])
        fn.label("leader_combat")

    # combat = ([pLeader + 0x520] != 0)
    fn.emit(b"\x31\xC0")
    fn.emit(b"\x83\xBB" + struct.pack("<I", OFF_CREATURE_IN_COMBAT) + b"\x00")
    fn.emit(b"\x0F\x95\xC0")                          # setne al
    _mov_r_imm(fn, "esi", keys["combat"])
    fn.call(helpers["kv_i32"])

    # leader_x_mm, leader_y_mm, leader_z_mm, leader_ox_milli, leader_oy_milli
    for k, off in (
        ("leader_x_mm", OFF_OBJ_POS_X),
        ("leader_y_mm", OFF_OBJ_POS_Y),
        ("leader_z_mm", OFF_OBJ_POS_Z),
        ("leader_ox_milli", OFF_OBJ_ORI_X),
        ("leader_oy_milli", OFF_OBJ_ORI_Y),
    ):
        fn.emit(b"\x8D\x83" + struct.pack("<I", off))  # lea eax, [ebx+off]
        fn.call(helpers["f32_to_milli"])
        _mov_r_imm(fn, "esi", keys[k])
        fn.call(helpers["kv_i32"])

    # leader_hp = vtable[+0x9C](0), leader_hp_max = vtable[+0x98](1)
    fn.push_imm8(0)
    fn.emit(b"\x89\xD9\x8B\x13\xFF\x92" + struct.pack("<I", VT_GET_CUR_HP))
    fn.emit(b"\x0F\xBF\xC0")                          # movsx eax, ax
    _mov_r_imm(fn, "esi", keys["leader_hp"])
    fn.call(helpers["kv_i32"])

    fn.push_imm8(1)
    fn.emit(b"\x89\xD9\x8B\x13\xFF\x92" + struct.pack("<I", VT_GET_MAX_HP))
    fn.emit(b"\x0F\xBF\xC0")
    _mov_r_imm(fn, "esi", keys["leader_hp_max"])
    fn.call(helpers["kv_i32"])

    # leader_fp = int16([pStats+0x130]) + uint16([pStats+0x132])
    fn.emit(b"\x8B\x8B" + struct.pack("<I", OFF_CREATURE_STATS))
    fn.emit(b"\x31\xC0")
    fn.emit(b"\x85\xC9").je("emit_lfp")
    fn.emit(b"\x0F\xBF\x81" + struct.pack("<I", OFF_STATS_CUR_FP))
    fn.emit(b"\x0F\xB7\x91" + struct.pack("<I", OFF_STATS_TEMP_FP))
    fn.emit(b"\x01\xD0")                              # add eax, edx
    fn.label("emit_lfp")
    _mov_r_imm(fn, "esi", keys["leader_fp"])
    fn.call(helpers["kv_i32"])

    # leader_fp_max = CSWSCreature::GetMaxForcePoints()
    fn.emit(b"\x89\xD9").call(VA_CREATURE_GET_MAX_FP)
    fn.emit(b"\x0F\xBF\xC0")
    _mov_r_imm(fn, "esi", keys["leader_fp_max"])
    fn.call(helpers["kv_i32"])
    fn.jmp("check_target")

    fn.label("no_leader")
    for k in ("leader_valid", "combat"):
        _mov_r_imm(fn, "esi", keys[k])
        fn.emit(b"\x31\xC0")
        fn.call(helpers["kv_i32"])

    # --- TARGET (chaîne native client -> serveur : GetObjectById -> GetServerObject -> AsSWObject) ---
    fn.label("check_target")
    _ld_local(fn, "ebx", L_INGAME)
    fn.emit(b"\x85\xDB").je("no_target")
    fn.emit(b"\x8B\x43" + struct.pack("<b", OFF_INGAME_OID_TARGET))
    fn.emit(b"\x85\xC0").je("no_target")
    fn.emit(b"\x3D" + struct.pack("<I", OID_INVALID)).je("no_target")
    if v4:
        # Conserver l'identifiant transmis au moteur, jamais le pointeur serveur.
        _st_local(fn, "eax", L_TARGET)
    fn.emit(b"\x50")                                  # push oidTarget (client OID)
    _ld_local(fn, "ecx", L_CLAPP)
    fn.call(VA_CLIENT_GET_OBJECT)                     # CSWCObject*
    fn.emit(b"\x85\xC0").je("no_target")
    fn.emit(b"\x89\xC1")                              # mov ecx, eax
    fn.call(VA_COBJECT_GET_SERVER)                    # CGameObject* (serveur)
    fn.emit(b"\x85\xC0").je("no_target")
    fn.emit(b"\x80\x78" + struct.pack("<b", OFF_OBJ_TYPE) + b"\x04").jbe("no_target")
    # pTarget = pObj->AsSWObject() (vtable[+0x10])
    fn.emit(b"\x89\xC1\x8B\x10\xFF\x52" + struct.pack("<b", VT_AS_SW_OBJECT))
    fn.emit(b"\x85\xC0").je("no_target")
    if not v4:
        _st_local(fn, "eax", L_TARGET)
    fn.emit(b"\x89\xC3")                              # ebx = pTarget

    _mov_r_imm(fn, "esi", keys["target_valid"])
    _mov_r_imm(fn, "eax", 1)
    fn.call(helpers["kv_i32"])

    if v4:
        _ld_local(fn, "eax", L_TARGET)
        _mov_r_imm(fn, "esi", keys["target_id"])
        fn.call(helpers["kv_u32"])
        fn.emit(b"\x8B\x43" + struct.pack("<b", OFF_OBJ_TAG))  # CSWSObject::m_sTag
        fn.emit(b"\x85\xC0").je("no_target_tag")            # CExoString non initialisée
        fn.emit(b"\x80\x38\x00").je("no_target_tag")        # tag vide
        _mov_r_imm(fn, "esi", keys["target_tag"])
        fn.call(helpers["kv_str"])
        fn.label("no_target_tag")

    for k, off in (("target_x_mm", OFF_OBJ_POS_X), ("target_y_mm", OFF_OBJ_POS_Y)):
        fn.emit(b"\x8D\x83" + struct.pack("<I", off))
        fn.call(helpers["f32_to_milli"])
        _mov_r_imm(fn, "esi", keys[k])
        fn.call(helpers["kv_i32"])

    fn.push_imm8(0)
    fn.emit(b"\x89\xD9\x8B\x13\xFF\x92" + struct.pack("<I", VT_GET_CUR_HP))
    fn.emit(b"\x0F\xBF\xC0")
    _mov_r_imm(fn, "esi", keys["target_hp"])
    fn.call(helpers["kv_i32"])

    fn.push_imm8(1)
    fn.emit(b"\x89\xD9\x8B\x13\xFF\x92" + struct.pack("<I", VT_GET_MAX_HP))
    fn.emit(b"\x0F\xBF\xC0")
    _mov_r_imm(fn, "esi", keys["target_hp_max"])
    fn.call(helpers["kv_i32"])

    # target_name = [pInGame + 0x1824]
    _ld_local(fn, "ebx", L_INGAME)
    fn.emit(b"\x8B\x83" + struct.pack("<I", OFF_INGAME_TARGET_NAME_CSTR))
    _mov_r_imm(fn, "esi", keys["target_name"])
    fn.call(helpers["kv_str"])
    fn.jmp("check_party")

    fn.label("no_target")
    _mov_r_imm(fn, "esi", keys["target_valid"])
    fn.emit(b"\x31\xC0")
    fn.call(helpers["kv_i32"])

    # --- PARTY (compagnons actifs hors leader : slots 1 et 2 via CSWPartyTable::GetCreatureByIndex) ---
    fn.label("check_party")
    for slot, loc in ((1, L_PARTY1), (2, L_PARTY2)):
        _ld_local(fn, "ecx", L_SRVINT)
        fn.emit(b"\x81\xC1" + struct.pack("<I", OFF_SERVERINT_PARTY_TABLE))  # add ecx, 0x1F0B4
        fn.push_imm8(slot)
        fn.call(VA_PARTY_GET_CREATURE)
        _st_local(fn, "eax", loc)

    # party_count = (pLeader != 0) + (pParty1 != 0) + (pParty2 != 0)
    fn.emit(b"\x31\xC0")                              # xor eax, eax
    for loc, lbl in ((L_LEADER, "pc_s0"), (L_PARTY1, "pc_s1"), (L_PARTY2, "pc_s2")):
        _ld_local(fn, "edx", loc)
        fn.emit(b"\x85\xD2").je(lbl)
        fn.emit(b"\x40")                              # inc eax
        fn.label(lbl)
    _mov_r_imm(fn, "esi", keys["party_count"])
    fn.call(helpers["kv_i32"])

    for p_idx, loc in ((1, L_PARTY1), (2, L_PARTY2)):
        p_pfx = f"party{p_idx}"
        _ld_local(fn, "ebx", loc)
        fn.emit(b"\x85\xDB").je(f"no_{p_pfx}")

        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_valid"])
        _mov_r_imm(fn, "eax", 1)
        fn.call(helpers["kv_i32"])

        # partyN_name = [pPartyN + OFF_OBJ_TAG] (CExoString m_sTag)
        fn.emit(b"\x8B\x43" + struct.pack("<b", OFF_OBJ_TAG))
        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_name"])
        fn.call(helpers["kv_str"])

        # partyN_hp / partyN_hp_max
        fn.push_imm8(0)
        fn.emit(b"\x89\xD9\x8B\x13\xFF\x92" + struct.pack("<I", VT_GET_CUR_HP))
        fn.emit(b"\x0F\xBF\xC0")
        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_hp"])
        fn.call(helpers["kv_i32"])

        fn.push_imm8(1)
        fn.emit(b"\x89\xD9\x8B\x13\xFF\x92" + struct.pack("<I", VT_GET_MAX_HP))
        fn.emit(b"\x0F\xBF\xC0")
        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_hp_max"])
        fn.call(helpers["kv_i32"])

        # partyN_fp = int16([pStats+0x130]) + uint16([pStats+0x132])
        fn.emit(b"\x8B\x8B" + struct.pack("<I", OFF_CREATURE_STATS))
        fn.emit(b"\x31\xC0")
        fn.emit(b"\x85\xC9").je(f"emit_{p_pfx}_fp")
        fn.emit(b"\x0F\xBF\x81" + struct.pack("<I", OFF_STATS_CUR_FP))
        fn.emit(b"\x0F\xB7\x91" + struct.pack("<I", OFF_STATS_TEMP_FP))
        fn.emit(b"\x01\xD0")
        fn.label(f"emit_{p_pfx}_fp")
        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_fp"])
        fn.call(helpers["kv_i32"])

        # partyN_fp_max = CSWSCreature::GetMaxForcePoints()
        fn.emit(b"\x89\xD9").call(VA_CREATURE_GET_MAX_FP)
        fn.emit(b"\x0F\xBF\xC0")
        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_fp_max"])
        fn.call(helpers["kv_i32"])

        # partyN_x_mm, partyN_y_mm
        for suffix, off in (("x_mm", OFF_OBJ_POS_X), ("y_mm", OFF_OBJ_POS_Y)):
            fn.emit(b"\x8D\x83" + struct.pack("<I", off))
            fn.call(helpers["f32_to_milli"])
            _mov_r_imm(fn, "esi", keys[f"{p_pfx}_{suffix}"])
            fn.call(helpers["kv_i32"])

        # partyN_combat = ([pPartyN + 0x520] != 0)
        fn.emit(b"\x31\xC0")
        fn.emit(b"\x83\xBB" + struct.pack("<I", OFF_CREATURE_IN_COMBAT) + b"\x00")
        fn.emit(b"\x0F\x95\xC0")
        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_combat"])
        fn.call(helpers["kv_i32"])
        fn.jmp(f"next_{p_pfx}")

        fn.label(f"no_{p_pfx}")
        _mov_r_imm(fn, "esi", keys[f"{p_pfx}_valid"])
        fn.emit(b"\x31\xC0")
        fn.call(helpers["kv_i32"])
        fn.label(f"next_{p_pfx}")

    # --- DIALOGUE / TERMINAL ACTIF (CSWGuiDialog dialog_p / CSWGuiComputer computer_p) ---
    fn.label("check_dialog")
    _ld_local(fn, "eax", L_CLAPP)
    fn.emit(b"\x8B\x40\x04")                          # mov eax, [eax+4] (CClientExoAppInternal*)
    fn.emit(b"\x8B\x40" + struct.pack("<b", OFF_CLIENTINT_SWGUIMGR))  # CSWGuiManager*
    fn.emit(b"\x85\xC0").je("no_dialog")
    _st_local(fn, "eax", L_SWGUIMGR)
    fn.emit(b"\x89\xC3")                              # ebx = pSWGuiMgr

    _mov_r_mem(fn, "ecx", VA_G_GUI_MANAGER)
    fn.emit(b"\x85\xC9").je("no_dialog")

    # Teste pGuiDialog (+0x40), puis pGuiComputer (+0x44) via CGuiManager::IsPanelOpen
    for off, lbl_next in (
        (OFF_SWGUIMGR_GUI_DIALOG, "try_computer_dlg"),
        (OFF_SWGUIMGR_GUI_COMPUTER, "no_dialog"),
    ):
        fn.emit(b"\x8B\x43" + struct.pack("<b", off))
        fn.emit(b"\x85\xC0").je(lbl_next)
        _st_local(fn, "eax", L_ACTIVEDLG)
        fn.emit(b"\x50")                              # push pDlg
        _mov_r_mem(fn, "ecx", VA_G_GUI_MANAGER)
        fn.call(VA_CGUIMGR_IS_PANEL_OPEN)
        if v4:
            fn.emit(b"\x85\xC0").je(lbl_next)
            _mov_r_imm(fn, "eax", 1 if off == OFF_SWGUIMGR_GUI_DIALOG else 2)
            _mov_r_imm(fn, "esi", keys["dlg_kind"])
            fn.call(helpers["kv_u32"])
            fn.jmp("has_dialog")
        else:
            fn.emit(b"\x85\xC0").jne("has_dialog")
        if lbl_next != "no_dialog":
            fn.label(lbl_next)

    fn.label("no_dialog")
    _mov_r_imm(fn, "esi", keys["dlg_active"])
    fn.emit(b"\x31\xC0")
    fn.call(helpers["kv_i32"])
    if v5:
        camera_yaw = emit_camera_yaw(
            pe, arena, gui_manager=VA_G_GUI_MANAGER, hud_bar_offset=OFF_INGAME_HUD_BAR_PANEL,
            to_milli=helpers["f32_to_milli"],
        )
        _ld_local(fn, "eax", L_LEADER)
        fn.emit(b"\x85\xC0").je("flush_buf")
        _ld_local(fn, "eax", L_SRVINT)
        fn.emit(b"\x80\xB8" + struct.pack("<I", OFF_SERVERINT_PAUSE_BYTE) + b"\x00").jne("flush_buf")
        _ld_local(fn, "ebx", L_INGAME)
        _ld_local(fn, "ecx", L_CLAPP)
        fn.emit(b"\x8B\x49\x04")
        fn.emit(b"\x8B\x81" + struct.pack("<I", OFF_CLIENTINT_MOVIE_PLAYER) + b"\x85\xC0").je("check_camera_module")
        fn.emit(b"\x8B\x00\x85\xC0").je("check_camera_module")
        fn.emit(b"\x83\x78" + bytes([OFF_MOVIE_PLAYING, 0])).jne("flush_buf")
        fn.label("check_camera_module").emit(b"\x8B\x49" + bytes([OFF_CLIENTINT_MODULE]) + b"\x85\xC9").je("flush_buf")
        fn.call(camera_yaw)
        _st_local(fn, "eax", L_CAMERA_YAW)
    fn.jmp("flush_buf")

    fn.label("has_dialog")
    _mov_r_imm(fn, "esi", keys["dlg_active"])
    _mov_r_imm(fn, "eax", 1)
    fn.call(helpers["kv_i32"])

    # dlg_speaker : résout le client OID locuteur (+0x190 ou override [+0x140 + idx*4]) -> CSWSObject::m_sTag
    _ld_local(fn, "ebx", L_SWGUIMGR)
    fn.emit(b"\x8B\x83" + struct.pack("<I", OFF_SWGUIMGR_DIALOG_OWNER))
    fn.emit(b"\x83\xBB" + struct.pack("<I", OFF_SWGUIMGR_HAS_ENTRIES) + b"\x00").je("resolve_dlg_speaker")
    fn.emit(b"\x8B\x93" + struct.pack("<I", OFF_SWGUIMGR_ENTRY_SPEAKERS))
    fn.emit(b"\x85\xD2").je("resolve_dlg_speaker")
    fn.emit(b"\x8B\x8B" + struct.pack("<I", OFF_SWGUIMGR_CUR_ENTRY_IDX))
    fn.emit(b"\x85\xC9").jl("resolve_dlg_speaker")
    fn.emit(b"\x8B\x0C\x8A")                          # mov ecx, [edx + ecx*4]
    fn.emit(b"\x85\xC9").je("resolve_dlg_speaker")
    fn.emit(b"\x81\xF9" + struct.pack("<I", OID_INVALID)).je("resolve_dlg_speaker")
    fn.emit(b"\x89\xC8")                              # mov eax, ecx

    fn.label("resolve_dlg_speaker")
    fn.emit(b"\x85\xC0").je("no_dlg_speaker")
    fn.emit(b"\x3D" + struct.pack("<I", OID_INVALID)).je("no_dlg_speaker")
    fn.emit(b"\x50")                                  # push oidSpeaker
    _ld_local(fn, "ecx", L_CLAPP)
    fn.call(VA_CLIENT_GET_OBJECT)
    fn.emit(b"\x85\xC0").je("no_dlg_speaker")
    fn.emit(b"\x89\xC1").call(VA_COBJECT_GET_SERVER)
    fn.emit(b"\x85\xC0").je("no_dlg_speaker")
    fn.emit(b"\x80\x78" + struct.pack("<b", OFF_OBJ_TYPE) + b"\x04").jbe("no_dlg_speaker")
    fn.emit(b"\x89\xC1\x8B\x10\xFF\x52" + struct.pack("<b", VT_AS_SW_OBJECT))
    fn.emit(b"\x85\xC0").je("no_dlg_speaker")
    fn.emit(b"\x8B\x40" + struct.pack("<b", OFF_OBJ_TAG))  # mov eax, [eax + 0x18] (m_sTag)
    fn.jmp("emit_dlg_speaker")

    fn.label("no_dlg_speaker")
    fn.emit(b"\x31\xC0")                              # eax = 0 (vide autorisé)
    fn.label("emit_dlg_speaker")
    _mov_r_imm(fn, "esi", keys["dlg_speaker"])
    fn.call(helpers["kv_str"])

    # dlg_text = [pActiveDlg + 0x2BB0] (CExoString m_sEntryText, commun dialog_p / computer_p)
    _ld_local(fn, "ebx", L_ACTIVEDLG)
    fn.emit(b"\x8B\x83" + struct.pack("<I", OFF_GUIDLG_ENTRY_TEXT_CSTR))
    _mov_r_imm(fn, "esi", keys["dlg_text"])
    _mov_r_imm(fn, "edx", DLG_TEXT_MAX_CHARS)
    fn.call(helpers["kv_str_n"])

    # dlg_reply_count : 0 si LB_REPLIES caché ([pActiveDlg + 0x27A8] & 2 == 0), sinon clamp([+0x70], 0..9)
    _ld_local(fn, "ebx", L_ACTIVEDLG)
    fn.emit(b"\x31\xC0")                              # xor eax, eax
    fn.emit(b"\xF6\x83" + struct.pack("<I", OFF_GUIDLG_LBREPLIES_FLAGS) + b"\x02").je("emit_dlg_rcnt")
    fn.emit(b"\x8B\x43" + struct.pack("<b", OFF_GUIDLG_NUM_REPLIES))
    fn.emit(b"\x85\xC0").jns("dlg_rcnt_nonneg")
    fn.emit(b"\x31\xC0")
    fn.label("dlg_rcnt_nonneg")
    fn.emit(b"\x83\xF8" + struct.pack("<b", DLG_MAX_REPLIES)).jbe("emit_dlg_rcnt")
    _mov_r_imm(fn, "eax", DLG_MAX_REPLIES)
    fn.label("emit_dlg_rcnt")
    _st_local(fn, "eax", L_DLG_CNT)
    _mov_r_imm(fn, "esi", keys["dlg_reply_count"])
    fn.call(helpers["kv_i32"])

    # dlg_reply_1 .. dlg_reply_N : [pActiveDlg + 0x164 + i * 0x148]
    fn.emit(b"\x31\xC0")
    _st_local(fn, "eax", L_DLG_IDX)
    fn.label("dlg_reply_loop")
    _ld_local(fn, "ecx", L_DLG_IDX)
    fn.emit(b"\x3B\x4D" + struct.pack("<b", L_DLG_CNT)).jae("flush_buf")
    fn.emit(b"\x8B\x34\x8D" + struct.pack("<I", reply_key_table))  # mov esi, [ecx*4 + reply_key_table]
    fn.emit(b"\x69\xC1" + struct.pack("<I", OFF_GUIDLG_REPLY_STRIDE))  # imul eax, ecx, 0x148
    _ld_local(fn, "ebx", L_ACTIVEDLG)
    fn.emit(b"\x8B\x84\x03" + struct.pack("<I", OFF_GUIDLG_REPLY_TEXT_BASE))  # mov eax, [ebx+eax+0x164]
    _mov_r_imm(fn, "edx", DLG_REPLY_MAX_CHARS)
    fn.call(helpers["kv_str_n"])
    fn.emit(b"\xFF\x45" + struct.pack("<b", L_DLG_IDX))  # inc dword [ebp + L_DLG_IDX]
    fn.jmp("dlg_reply_loop")

    # --- FLUSH game_state.txt depuis offset 0 ---
    fn.label("flush_buf")
    if v5:
        _ld_local(fn, "eax", L_CAMERA_YAW)
        fn.emit(b"\x3D" + struct.pack("<I", INVALID_YAW) + b"\x0F\x95\xC0\x0F\xB6\xC0")
        _mov_r_imm(fn, "esi", keys["camera_valid"])
        fn.call(helpers["kv_u32"])
        _ld_local(fn, "eax", L_CAMERA_YAW)
        fn.emit(b"\x3D" + struct.pack("<I", INVALID_YAW)).je("camera_done")
        _mov_r_imm(fn, "esi", keys["camera_yaw_mrad"])
        fn.call(helpers["kv_i32"])
        fn.label("camera_done")
    if v4:
        # Rejeter côté lecteur un export tronqué ou mélangé à l'état précédent.
        _ld_local(fn, "eax", L_TICK)
        _mov_r_imm(fn, "esi", keys["snapshot_tick"])
        fn.call(helpers["kv_u32"])
    _mov_r_mem(fn, "ebx", gs_handle_va)
    fn.emit(b"\x85\xDB").je("done")
    fn.emit(b"\x89\xF8\x2D" + struct.pack("<I", gs_buf))  # eax = len
    fn.emit(b"\x89\xC6")                                  # esi = len
    fn.push_imm8(0).push_imm8(0).push_imm8(0).emit(b"\x53")
    fn.call_iat(iat_set_fp)                               # SetFilePointer(h, 0, NULL, FILE_BEGIN)
    if v5:
        fn.emit(b"\x85\xC0").jne("done")
    fn.push_imm8(0)
    fn.emit(b"\x8D\x4D" + struct.pack("<b", L_WRITTEN) + b"\x51")
    fn.emit(b"\x56").push_imm32(gs_buf).emit(b"\x53")
    fn.call_iat(IAT_WRITE_FILE)
    fn.emit(b"\x53").call_iat(iat_set_eof)                # SetEndOfFile(h)
    fn.emit(b"\x53").call_iat(IAT_FLUSH_FILE_BUFFERS)

    fn.label("done")
    fn.emit(b"\x5F\x5E\x5B\x8B\xE5\x5D\xC3")
    fn_va = fn.alloc_in(arena, "fn_write_game_state")
    if v5:
        return fn_va, 0

    # Chaînage sur VA_GUIINGAME_FRAME (0x0074C320) : vanilla 9 octets OU déjà hooké par combat_log_hud
    vanilla_prologue = bytes.fromhex("55 8b ec 81 ec f8 00 00 00")
    cur_bytes = pe.read_va(VA_GUIINGAME_FRAME, 9)
    ovpatch = pe.get_section(".ovpatch")
    ov_lo = pe.image_base + ovpatch.virtual_address
    ov_hi = ov_lo + ovpatch.virtual_size
    prev_hook_va = 0
    if cur_bytes == vanilla_prologue:
        pass
    elif cur_bytes[0] == 0xE9:
        rel = struct.unpack_from("<i", cur_bytes, 1)[0]
        target = VA_GUIINGAME_FRAME + 5 + rel
        if ov_lo <= target < ov_hi:
            prev_hook_va = target
        else:
            raise PE32Error(f"Hook inconnu en 0x{VA_GUIINGAME_FRAME:08x} -> 0x{target:08x}.")
    else:
        raise PE32Error(f"Prologue inattendu en 0x{VA_GUIINGAME_FRAME:08x} : {cur_bytes.hex()}.")

    fasm = X86Builder()
    fasm.emit(b"\x60\x9C")                            # pushad ; pushfd
    fasm.emit(b"\x89\xCB")                            # mov ebx, ecx (CSWGuiInGame*)
    _mov_r_mem(fasm, "eax", gs_handle_va)
    fasm.emit(b"\x85\xC0").je("frame_ret")
    fasm.call_iat(IAT_GET_TICK_COUNT)                 # eax = tick
    _mov_r_mem(fasm, "edx", gs_last_tick)
    fasm.emit(b"\x85\xD2").je("do_write")             # premier snapshot immédiat
    fasm.emit(b"\x89\xC1\x29\xD1")                    # mov ecx, eax ; sub ecx, edx
    fasm.emit(b"\x81\xF9" + struct.pack("<I", GAME_STATE_INTERVAL_MS)).jb("frame_ret")
    fasm.label("do_write")
    _mov_mem_r(fasm, gs_last_tick, "eax")
    fasm.call(fn_va)
    fasm.label("frame_ret")
    fasm.emit(b"\x9D\x61")                            # popfd ; popad
    if prev_hook_va:
        fasm.jmp(prev_hook_va)
    else:
        fasm.emit(vanilla_prologue)
        fasm.jmp(VA_GUIINGAME_FRAME + 9)
    stub_va = fasm.alloc_in(arena, "stub_telemetry_frame")

    pe.write_trampoline_jmp(
        VA_GUIINGAME_FRAME,
        stub_va,
        overwrite_len=9,
        expected=cur_bytes,
    )
    return fn_va, stub_va


def _apply_telemetry_dev(
    pe: PE32Image, arena: PatchArena, build: Dict[str, object], *, version: int = 3, bubbles: bool = False,
) -> List[str]:
    if any(label == "telem_gs_handle" for label, _, _ in arena.allocations):
        raise PE32Error("Choisir une seule variante de telemetry_dev.")
    fb_handle_va = arena.alloc_zero("telem_fb_handle", 4, align=4)
    gs_handle_va = arena.alloc_zero("telem_gs_handle", 4, align=4)

    helpers = _emit_helpers(arena)
    menu_handle_va = arena.alloc_zero("telem_menu_handle", 4, align=4) if version >= 4 else 0
    startup_va = _install_telemetry_startup(pe, arena, fb_handle_va, gs_handle_va, menu_handle_va)
    fb_fn_va, fb_stub_va = _install_feedback_export(pe, arena, fb_handle_va)
    gs_fn_va, gs_stub_va = _install_game_state_hook(pe, arena, gs_handle_va, helpers, version=version)
    hook_note = f"0x{gs_stub_va:08x}" if gs_stub_va else "gestionnaire GUI commun"

    notes = [
        f"Télémétrie dev : démarrage PE chaîné @ 0x{startup_va:08x} (`feedback_log.txt` + `game_state.txt`).",
        f"Export Feedback temps réel (`feedback_log.txt`, hors chargement save) @ 0x{fb_fn_va:08x} / hook 0x{fb_stub_va:08x}.",
        f"Snapshot état moteur (`game_state.txt`, ~{GAME_STATE_INTERVAL_MS} ms, v{version}) @ 0x{gs_fn_va:08x} / hook {hook_note}.",
    ]
    if version >= 4:
        notes.append(install_menu_state(
            pe, arena, menu_handle_va, helpers,
            game_state_writer=gs_fn_va if version == 5 else 0,
            game_state_handle=gs_handle_va,
        ))
    if bubbles:
        notes.append(_install_bubbles(pe, arena, fb_handle_va))
    return notes


def register_telemetry_dev_patches() -> None:
    register_patch(
        PatchSpec(
            patch_id="telemetry_dev",
            name="Télémétrie texte dev-only (feedback_log.txt + game_state.txt)",
            description=(
                "Exporte la file Feedback dans feedback_log.txt (hors chargement save) et "
                "écrit un snapshot key=value dans game_state.txt toutes les ~200 ms."
            ),
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=_apply_telemetry_dev,
        )
    )
    register_patch(
        PatchSpec(
            patch_id="telemetry_dev_v4",
            name="Télémétrie v4 optionnelle pour Kotor2-autoplay",
            description="État moteur v4 et menu_state.txt (y compris la création du personnage).",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=lambda pe, arena, build: _apply_telemetry_dev(pe, arena, build, version=4),
        )
    )
    register_patch(
        PatchSpec(
            patch_id="telemetry_dev_v5",
            name="Télémétrie v5 optionnelle pour Kotor2-autoplay",
            description="État moteur v5 avec cap caméra et menu_state.txt v1.",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=lambda pe, arena, build: _apply_telemetry_dev(pe, arena, build, version=5),
        )
    )
    register_patch(
        PatchSpec(
            patch_id="telemetry_dev_v5_bubbles",
            name="Télémétrie v5 et messages de bulles",
            description="Ajoute les bulles horodatées au journal feedback_log.txt.",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=lambda pe, arena, build: _apply_telemetry_dev(pe, arena, build, version=5, bubbles=True),
        )
    )
