"""Modules de patchs binaires pour le journal de combat de swkotor2.exe (Steam Aspyr 1.0.2, FR).

Cinq modules indépendants et cumulables, enregistrés dans `k2_injector.PATCH_REGISTRY` :
  1. `combat_log_history` : étend l'historique du journal de combat de 64 à 512 entrées.
  2. `combat_log_export`  : export temps réel dans `combat_log.txt` avec horodatage `[HH:MM:SS]`.
  3. `combat_log_colors`  : coloration RGB par type d'événement FR dans `LB_COMBAT`.
  4. `combat_log_enrich`  : préfixes catégoriels FR (`[CRIT]`, `[RATÉ]`, `[PARADE]`, `[RD/RÉS]`, `[SOURN.]`, `[FORCE]`).
  5. `combat_log_hud`     : mini-journal « live » dans `LBL_CMBTMODEMSG` sur le HUD en jeu.
"""

from __future__ import annotations

import struct
from typing import Dict, List, Optional, Tuple

from k2_injector import PE32Image, PatchArena, PatchSpec, register_patch

# ---------------------------------------------------------------------------
# Constantes vérifiées sur Steam Aspyr Remaster 1.0.2 (ImageBase = 0x00400000)
# ---------------------------------------------------------------------------

HISTORY_CAP = 512  # 0x200 (vanilla = 64 = 0x40)

# Adresses moteur vérifiées par désassemblage Capstone
VA_CEXOSTRING_CTOR_CSTR = 0x00733570   # __thiscall CExoString::CExoString(const char*)
VA_CEXOSTRING_DTOR = 0x00733780        # __thiscall CExoString::~CExoString()
VA_CEXOSTRING_ASSIGN = 0x007337C0      # __thiscall CExoString::operator=(const CExoString&)
VA_CGUITEXT_SETFONT = 0x00416DE0       # __thiscall CGuiText::SetFont(CResRef*)
VA_CGUITEXT_UPDATE = 0x00416E10        # __thiscall CGuiText::Update()
VA_CGUITEXT_SETTEXT = 0x00416E30       # __thiscall CGuiText::SetText(CExoString*)
VA_CGUITEXT_SETALIGN = 0x00416FA0      # __thiscall CGuiText::SetAlignment(uint32)
VA_CGUITEXT_SETCOLOR = 0x00417010      # __thiscall CGuiText::SetColor(float* rgb)
VA_CGUILABEL_SETEXTENT = 0x004199A0    # __thiscall CGuiLabel::SetExtent(Rect*)
VA_CGUILABEL_SETALPHA = 0x00419880     # __thiscall CGuiLabel::SetAlpha(float)
VA_GUIINGAME_FRAME = 0x0074C320        # __thiscall CSWGuiInGame::Render/Update (9B prologue)

# Imports IAT KERNEL32.dll vérifiés
IAT_FLUSH_FILE_BUFFERS = 0x0098608C
IAT_SET_FILE_POINTER = 0x00986090
IAT_WRITE_FILE = 0x009860A8
IAT_GET_TICK_COUNT = 0x009860C4
IAT_GET_LOCAL_TIME = 0x00986140
IAT_CREATE_FILE_A = 0x00986210

# Offsets HUD CSWGuiInGame vérifiés
OFF_GUIMGR_GUIINGAME = 0x98
OFF_INGAME_MAPBORDER = 0x596C   # LBL_MAPBORDER (+0x04 = Rect {left, top, width, height})
OFF_INGAME_CMBTMODEMSG = 0x6F54
OFF_INGAME_CMBTMSGBG = 0x709C
OFF_INGAME_CMBTACTIVE = 0x71E4  # Bandeau actif affiché pendant le combat (0x752e10)
OFF_CTRL_FLAGS = 0x48
OFF_LABEL_TEXT = 0xF0  # +0xd8 (CGuiText) + 0x18 (buffer) -> +0x72d4 pour +0x71e4

NUM_CATEGORIES = 12  # 0..11

# Palette RGB (float r, g, b) indexée par catégorie (1..11)
CATEGORY_COLORS: Dict[int, Tuple[float, float, float]] = {
    1: (1.00, 0.85, 0.15),   # [CRIT] : Or vif
    2: (1.00, 0.35, 0.35),   # [RATÉ] : Rouge corail
    3: (0.40, 0.85, 1.00),   # [PARADE] : Cyan glacier
    4: (0.82, 0.50, 1.00),   # [RD/RÉS] : Violet améthyste
    5: (1.00, 0.62, 0.22),   # [SOURN.] : Orange
    6: (0.55, 0.72, 1.00),   # [FORCE] : Bleu Force
    7: (0.25, 1.00, 0.45),   # [KILL] : Vert émeraude
    8: (0.95, 0.92, 0.45),   # [SAUV.] : Jaune doux
    9: (0.55, 0.95, 0.55),   # Touche normale : Vert clair (couleur seule)
    10: (1.00, 0.55, 0.40),  # Dégâts directs infligés : Saumon (couleur seule)
    11: (0.62, 0.72, 0.80),  # Décomposition (détail) : Gris-bleu discret (couleur seule)
}

# Préfixes courts FR (seules les catégories 1..8 sont préfixées ; 9..11 restent sobres)
CATEGORY_PREFIXES: Dict[int, str] = {
    1: "[CRIT] ",
    2: "[RAT\xC9] ",       # [RATÉ] en cp1252
    3: "[PARADE] ",
    4: "[RD/R\xC9S] ",     # [RD/RÉS] en cp1252
    5: "[SOURN.] ",
    6: "[FORCE] ",
    7: "[KILL] ",
    8: "[SAUV.] ",
}

# Motifs FR en minuscules cp1252 (ordre de priorité)
FR_PATTERNS: List[Tuple[int, str]] = [
    (1, "critique"),
    (1, "but automatique"),
    (7, " a tu\xE9 "),     # " a tué "
    (2, " rate "),
    (2, "miss :"),
    (2, "rat\xE9"),        # raté
    (2, "manqu"),
    (2, "\xE9chou"),       # échou
    (3, "par\xE9"),        # paré
    (3, "parade"),
    (3, "renvoy"),
    (3, "d\xE9tourne"),    # détourne
    (4, "r\xE9sist"),      # résist
    (4, "r\xE9duction"),   # réduction
    (4, "immunit"),
    (5, "sournoise"),
    (6, "la force"),
    (6, "pouvoir"),
    (8, "jet de r\xE9flexes"),  # évite le faux positif sur "= jet de 15" en attaque
    (8, "jet de vigueur"),
    (8, "jet de volont\xE9"),
    (11, "d\xE9composition "),  # décomposition (avant hit/touche)
    (9, "r\xE9ussit son attaque"),
    (9, "hit :"),
    (10, " inflige "),
]


# ---------------------------------------------------------------------------
# Mini-assembleur x86 à 2 passes avec labels (zéro calcul manuel de rel32)
# ---------------------------------------------------------------------------

class X86Builder:
    """Assembleur x86 32-bit minimaliste avec résolution automatique des labels et appels."""

    def __init__(self) -> None:
        self.buf = bytearray()
        self.labels: Dict[str, int] = {}
        self.fixups: List[Tuple[int, str, int]] = []  # (offset_in_buf, target_label_or_va, size)

    def emit(self, raw: bytes) -> "X86Builder":
        self.buf.extend(raw)
        return self

    def label(self, name: str) -> "X86Builder":
        if name in self.labels:
            raise ValueError(f"Label dupliqué : {name}")
        self.labels[name] = len(self.buf)
        return self

    def _rel32(self, opcode: bytes, target: str | int) -> "X86Builder":
        self.buf.extend(opcode)
        off = len(self.buf)
        self.buf.extend(b"\x00\x00\x00\x00")
        self.fixups.append((off, target, 4))
        return self

    def jmp(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\xE9", target)

    def call(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\xE8", target)

    def je(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x84", target)

    def jne(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x85", target)

    def jae(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x83", target)

    def jb(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x82", target)

    def jbe(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x86", target)

    def ja(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x87", target)

    def call_iat(self, iat_va: int) -> "X86Builder":
        return self.emit(b"\xFF\x15" + struct.pack("<I", iat_va))

    def push_imm32(self, val: int) -> "X86Builder":
        return self.emit(b"\x68" + struct.pack("<I", val & 0xFFFFFFFF))

    def push_imm8(self, val: int) -> "X86Builder":
        return self.emit(b"\x6A" + struct.pack("<b", val))

    def build(self, base_va: int) -> bytes:
        out = bytearray(self.buf)
        for off, target, size in self.fixups:
            assert size == 4
            target_va = base_va + self.labels[target] if isinstance(target, str) else target
            next_va = base_va + off + 4
            rel = target_va - next_va
            struct.pack_into("<i", out, off, rel)
        return bytes(out)

    def alloc_in(self, arena: PatchArena, label: str) -> int:
        # Réserve d'abord l'adresse alignée exacte puis résout les relocations
        from k2_injector import align_up
        va = arena.base_va + align_up(arena.cursor, 16)
        code = self.build(va)
        actual_va = arena.alloc_bytes(label, code, align=16)
        assert actual_va == va
        return actual_va


# ---------------------------------------------------------------------------
# Helpers partagés dans `.ovpatch` (alloués une seule fois par arène)
# ---------------------------------------------------------------------------

def _get_or_build_shared(arena: PatchArena) -> Dict[str, int]:
    """Construit à la demande les tables FR (couleurs, préfixes) et `classify_fr_event`."""
    cache = getattr(arena, "_combat_shared", None)
    if cache is not None:
        return cache

    # 1. Table des couleurs RGB (NUM_CATEGORIES entrées * 12 octets ; index 0 inutilisé)
    color_table_bytes = bytearray()
    for cat in range(NUM_CATEGORIES):
        r, g, b = CATEGORY_COLORS.get(cat, (1.0, 1.0, 1.0))
        color_table_bytes.extend(struct.pack("<fff", r, g, b))
    color_table_va = arena.alloc_bytes("fr_color_table", bytes(color_table_bytes), align=16)

    # 2. Table des préfixes FR (NUM_CATEGORIES pointeurs VA ; 0 = pas de préfixe)
    prefix_vas = [0] * NUM_CATEGORIES
    for cat, text in CATEGORY_PREFIXES.items():
        prefix_vas[cat] = arena.alloc_cstr(f"fr_prefix_{cat}", text)
    prefix_table_va = arena.alloc_bytes(
        "fr_prefix_table", struct.pack(f"<{NUM_CATEGORIES}I", *prefix_vas), align=4
    )

    # 3. Table des motifs (paires uint32 cat_id, uint32 pattern_va ; terminée par 0, 0)
    pat_entries = bytearray()
    for idx, (cat, pat) in enumerate(FR_PATTERNS):
        p_va = arena.alloc_cstr(f"fr_pat_{idx}", pat)
        pat_entries.extend(struct.pack("<II", cat, p_va))
    pat_entries.extend(struct.pack("<II", 0, 0))
    pat_table_va = arena.alloc_bytes("fr_pattern_table", bytes(pat_entries), align=4)

    # 4. Fonction `classify_fr_event(const char* s)` (__stdcall, ret 4) -> eax = 0..6
    #    Recherche insensible à la casse (ASCII A-Z + cp1252 É/À/Ê) des motifs FR.
    asm = X86Builder()
    asm.emit(b"\x55\x89\xE5")                  # push ebp; mov ebp, esp
    asm.emit(b"\x53\x56\x57")                  # push ebx; push esi; push edi
    asm.emit(b"\x8B\x5D\x08")                  # mov ebx, [ebp+8]  (const char* s)
    asm.emit(b"\x85\xDB").je("ret_zero")       # test ebx, ebx; je ret_zero
    asm.emit(b"\xBF" + struct.pack("<I", pat_table_va))  # mov edi, pat_table_va

    asm.label("pat_loop")
    asm.emit(b"\x8B\x07")                      # mov eax, [edi]    (cat_id)
    asm.emit(b"\x85\xC0").je("ret_zero")       # test eax, eax; je ret_zero
    asm.emit(b"\x8B\x57\x04")                  # mov edx, [edi+4]  (const char* pat)
    asm.emit(b"\x89\xDE")                      # mov esi, ebx      (cur pos in s)

    asm.label("hay_loop")
    asm.emit(b"\x8A\x06")                      # mov al, [esi]
    asm.emit(b"\x84\xC0").je("next_pat")       # test al, al; je next_pat
    asm.emit(b"\x56\x52")                      # push esi; push edx (save haystack & needle)

    asm.label("cmp_loop")
    asm.emit(b"\x8A\x22")                      # mov ah, [edx]     (needle char, already lower)
    asm.emit(b"\x84\xE4").je("match_found")    # test ah, ah; je match_found
    asm.emit(b"\x8A\x06")                      # mov al, [esi]     (haystack char)
    asm.emit(b"\x84\xC0").je("cmp_fail")       # test al, al; je cmp_fail
    # Lowercase ASCII 'A'..'Z'
    asm.emit(b"\x3C\x41").jb("check_accent")   # cmp al, 'A'; jb check_accent
    asm.emit(b"\x3C\x5A").ja("check_accent")   # cmp al, 'Z'; ja check_accent
    asm.emit(b"\x04\x20").jmp("do_cmp")        # add al, 0x20; jmp do_cmp
    asm.label("check_accent")
    # Lowercase cp1252 É(0xC9), À(0xC0), Ê(0xCA) -> +0x20
    asm.emit(b"\x3C\xC0").je("add20")
    asm.emit(b"\x3C\xC9").je("add20")
    asm.emit(b"\x3C\xCA").jne("do_cmp")
    asm.label("add20")
    asm.emit(b"\x04\x20")
    asm.label("do_cmp")
    asm.emit(b"\x38\xE0").jne("cmp_fail")      # cmp al, ah; jne cmp_fail
    asm.emit(b"\x46\x42").jmp("cmp_loop")      # inc esi; inc edx; jmp cmp_loop

    asm.label("cmp_fail")
    asm.emit(b"\x5A\x5E")                      # pop edx; pop esi
    asm.emit(b"\x46").jmp("hay_loop")          # inc esi; jmp hay_loop

    asm.label("next_pat")
    asm.emit(b"\x83\xC7\x08").jmp("pat_loop")  # add edi, 8; jmp pat_loop

    asm.label("match_found")
    asm.emit(b"\x5A\x5E")                      # pop edx; pop esi
    asm.emit(b"\x8B\x07").jmp("done")          # mov eax, [edi] (cat_id); jmp done

    asm.label("ret_zero")
    asm.emit(b"\x31\xC0")                      # xor eax, eax

    asm.label("done")
    asm.emit(b"\x5F\x5E\x5B")                  # pop edi; pop esi; pop ebx
    asm.emit(b"\x89\xEC\x5D\xC2\x04\x00")      # mov esp, ebp; pop ebp; ret 4

    classify_va = asm.alloc_in(arena, "fn_classify_fr_event")

    cache = {
        "color_table_va": color_table_va,
        "prefix_table_va": prefix_table_va,
        "classify_va": classify_va,
    }
    setattr(arena, "_combat_shared", cache)
    return cache


# ---------------------------------------------------------------------------
# Dispatcher partagé sur `AddCombatMessage` @ 0x007BE25F
# ---------------------------------------------------------------------------

def _get_or_init_add_msg_pipeline(pe: PE32Image, arena: PatchArena) -> Dict[str, object]:
    """Installe une seule fois le trampoline sur `0x007BE25F` avec 3 slots de callbacks."""
    pipe = getattr(arena, "_add_msg_pipe", None)
    if pipe is not None:
        return pipe

    # 3 pointeurs de callbacks (0 = inactif) exécutés dans l'ordre :
    #   [0] enrich_fn(CExoString* pMsg)
    #   [1] export_fn(CExoString* pMsg)
    #   [2] hud_fn(CSWGuiManager* pMgr, CExoString* pMsg)
    slots_va = arena.alloc_zero("add_msg_callback_slots", 12, align=4)

    asm = X86Builder()
    # Sauvegarde tous les registres avant d'appeler nos callbacks
    asm.emit(b"\x60\x9C")  # pushad; pushfd

    # Slot 0 : enrich_fn([ebp+8])
    asm.emit(b"\xA1" + struct.pack("<I", slots_va + 0))  # mov eax, [slots+0]
    asm.emit(b"\x85\xC0").je("skip_0")
    asm.emit(b"\xFF\x75\x08")                            # push dword ptr [ebp+8]
    asm.emit(b"\xFF\xD0")                                # call eax
    asm.label("skip_0")

    # Slot 1 : export_fn([ebp+8])
    asm.emit(b"\xA1" + struct.pack("<I", slots_va + 4))  # mov eax, [slots+4]
    asm.emit(b"\x85\xC0").je("skip_1")
    asm.emit(b"\xFF\x75\x08")                            # push dword ptr [ebp+8]
    asm.emit(b"\xFF\xD0")                                # call eax
    asm.label("skip_1")

    # Slot 2 : hud_fn([ebp-0x10], [ebp+8]) -> __stdcall: push pMsg; push pMgr
    asm.emit(b"\xA1" + struct.pack("<I", slots_va + 8))  # mov eax, [slots+8]
    asm.emit(b"\x85\xC0").je("skip_2")
    asm.emit(b"\xFF\x75\x08")                            # push dword ptr [ebp+8]
    asm.emit(b"\xFF\x75\xF0")                            # push dword ptr [ebp-0x10]
    asm.emit(b"\xFF\xD0")                                # call eax
    asm.label("skip_2")

    asm.emit(b"\x9D\x61")                                # popfd; popad
    # Instructions originales écrasées à 0x007BE25F (7 octets) :
    #   mov ecx, [ebp+8]; push ecx; mov edx, [ebp-0x10]
    asm.emit(b"\x8B\x4D\x08\x51\x8B\x55\xF0")
    asm.jmp(0x007BE266)

    disp_va = asm.alloc_in(arena, "stub_add_msg_dispatcher")
    pe.write_trampoline_jmp(
        0x007BE25F,
        disp_va,
        overwrite_len=7,
        expected=bytes.fromhex("8b 4d 08 51 8b 55 f0"),
    )

    pipe = {"slots_va": slots_va, "disp_va": disp_va}
    setattr(arena, "_add_msg_pipe", pipe)
    return pipe


# ---------------------------------------------------------------------------
# Module 1 : `combat_log_history` (64 -> 512 entrées)
# ---------------------------------------------------------------------------

def _apply_combat_log_history(pe: PE32Image, arena: PatchArena, _build: Dict[str, object]) -> List[str]:
    cap = HISTORY_CAP
    mgr_bytes = 4 + cap * 16
    gui_bytes = 4 + cap * 0x1C0

    # 1. CSWGuiManager ctor : alloc & cookie
    pe.write_va(
        0x007BD0CE,
        b"\x68" + struct.pack("<I", mgr_bytes),
        expected=bytes.fromhex("68 04 04 00 00"),
    )
    pe.write_va(
        0x007BD0EB,
        b"\xC7\x02" + struct.pack("<I", cap),
        expected=bytes.fromhex("c7 02 40 00 00 00"),
    )
    # 2. CSWGuiManager ctor : eh_vector_ctor count (push 0x40 -> push 0x200)
    a1 = X86Builder()
    a1.push_imm32(cap)
    a1.push_imm8(0x10)
    a1.emit(b"\x8B\x45\xCC")  # mov eax, [ebp-0x34]
    a1.jmp(0x007BD102)
    s1 = a1.alloc_in(arena, "stub_mgr_vcount")
    pe.write_trampoline_jmp(
        0x007BD0FB, s1, overwrite_len=7, expected=bytes.fromhex("6a 40 6a 10 8b 45 cc")
    )

    # 3. AddCombatMessage : cmp [eax+0x124], 0x40 -> 0x200 & shift 0x3f -> 0x1ff
    a2 = X86Builder()
    a2.emit(b"\x81\xB8\x24\x01\x00\x00" + struct.pack("<I", cap))
    a2.jmp(0x007BE1D8)
    s2 = a2.alloc_in(arena, "stub_add_msg_cap")
    pe.write_trampoline_jmp(
        0x007BE1D1, s2, overwrite_len=7, expected=bytes.fromhex("83 b8 24 01 00 00 40")
    )
    pe.write_va(
        0x007BE1E8,
        b"\xC7\x81\x24\x01\x00\x00" + struct.pack("<I", cap - 1),
        expected=bytes.fromhex("c7 81 24 01 00 00 3f 00 00 00"),
    )

    # 4. CSWGuiInGameMessages ctor : alloc +0x1068, cookie, eh_vector_ctor, init loop
    pe.write_va(
        0x007585D8,
        b"\x68" + struct.pack("<I", gui_bytes),
        expected=bytes.fromhex("68 04 70 00 00"),
    )
    pe.write_va(
        0x007585FE,
        b"\xC7\x02" + struct.pack("<I", cap),
        expected=bytes.fromhex("c7 02 40 00 00 00"),
    )
    a3 = X86Builder()
    a3.push_imm32(cap)
    a3.push_imm32(0x1C0)
    a3.jmp(0x00758615)
    s3 = a3.alloc_in(arena, "stub_gui_vcount")
    pe.write_trampoline_jmp(
        0x0075860E, s3, overwrite_len=7, expected=bytes.fromhex("6a 40 68 c0 01 00 00")
    )

    a4 = X86Builder()
    a4.emit(b"\x81\x7D\xF0" + struct.pack("<I", cap))  # cmp dword ptr [ebp-0x10], cap
    a4.jae(0x007586BA)
    a4.jmp(0x00758679)
    s4 = a4.alloc_in(arena, "stub_gui_init_loop")
    pe.write_trampoline_jmp(
        0x00758673, s4, overwrite_len=6, expected=bytes.fromhex("83 7d f0 40 73 41")
    )

    return [
        f"Capacité journal de combat étendue : 64 -> {cap} entrées "
        f"(CSWGuiManager +0x118 = {mgr_bytes} o, CSWGuiInGameMessages +0x1068 = {gui_bytes} o)."
    ]


# ---------------------------------------------------------------------------
# Module 2 : `combat_log_export` (export temps réel `combat_log.txt`)
# ---------------------------------------------------------------------------

def _apply_combat_log_export(pe: PE32Image, arena: PatchArena, _build: Dict[str, object]) -> List[str]:
    pipe = _get_or_init_add_msg_pipeline(pe, arena)
    fname_va = arena.alloc_cstr("log_filename", "combat_log.txt")
    crlf_va = arena.alloc_bytes("log_crlf", b"\r\n", align=2)
    handle_va = arena.alloc_zero("log_file_handle", 4, align=4)

    # fn_export_log_line(CExoString* pMsg) (__stdcall, ret 4)
    # Stack frame:
    #   [ebp - 0x10] : SYSTEMTIME (16 octets : +8 wHour, +10 wMinute, +12 wSecond)
    #   [ebp - 0x20] : char ts_buf[16]  -> "[HH:MM:SS] " (11 octets)
    #   [ebp - 0x24] : DWORD written
    asm = X86Builder()
    asm.emit(b"\x55\x89\xE5\x83\xEC\x28")            # push ebp; mov ebp, esp; sub esp, 0x28
    asm.emit(b"\x53\x56\x57")                        # push ebx; push esi; push edi

    # Récupère char* s = pMsg->m_sString
    asm.emit(b"\x8B\x45\x08")                        # mov eax, [ebp+8]
    asm.emit(b"\x85\xC0").je("done")
    asm.emit(b"\x8B\x30")                            # mov esi, [eax]
    asm.emit(b"\x85\xF6").je("done")

    # Vérifie si le HANDLE est déjà ouvert
    asm.emit(b"\x8B\x1D" + struct.pack("<I", handle_va))  # mov ebx, [handle_va]
    asm.emit(b"\x85\xDB").jne("have_handle")

    # CreateFileA("combat_log.txt", GENERIC_WRITE, FILE_SHARE_READ, NULL, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL)
    asm.push_imm8(0)                                 # hTemplateFile = NULL
    asm.push_imm32(0x80)                             # FILE_ATTRIBUTE_NORMAL
    asm.push_imm8(4)                                 # OPEN_ALWAYS
    asm.push_imm8(0)                                 # lpSecurityAttributes = NULL
    asm.push_imm8(1)                                 # FILE_SHARE_READ
    asm.push_imm32(0x40000000)                       # GENERIC_WRITE
    asm.push_imm32(fname_va)                         # lpFileName
    asm.call_iat(IAT_CREATE_FILE_A)
    asm.emit(b"\x83\xF8\xFF").je("done")             # cmp eax, -1 (INVALID_HANDLE_VALUE); je done
    asm.emit(b"\x89\xC3")                            # mov ebx, eax
    asm.emit(b"\xA3" + struct.pack("<I", handle_va)) # mov [handle_va], eax

    # SetFilePointer(h, 0, NULL, FILE_END=2)
    asm.push_imm8(2)
    asm.push_imm8(0)
    asm.push_imm8(0)
    asm.emit(b"\x53")                                # push ebx
    asm.call_iat(IAT_SET_FILE_POINTER)

    asm.label("have_handle")
    # GetLocalTime(&st)
    asm.emit(b"\x8D\x45\xF0\x50")                    # lea eax, [ebp-0x10]; push eax
    asm.call_iat(IAT_GET_LOCAL_TIME)

    # Formate "[HH:MM:SS] " dans [ebp-0x20]
    asm.emit(b"\x8D\x7D\xE0")                        # lea edi, [ebp-0x20]
    asm.emit(b"\xC6\x07\x5B")                        # mov byte ptr [edi], '['
    # Helper inline pour 2 chiffres décimaux : wHour(+8), wMinute(+10), wSecond(+12)
    for st_off, dst_off, sep in [(0xF8, 1, 0x3A), (0xFA, 4, 0x3A), (0xFC, 7, 0x5D)]:
        asm.emit(b"\x0F\xB7\x45" + struct.pack("<B", st_off))  # movzx eax, word ptr [ebp+st_off]
        asm.emit(b"\xB1\x0A\xF6\xF1")                          # mov cl, 10; div cl (al=tens, ah=ones)
        asm.emit(b"\x04\x30\x80\xC4\x30")                      # add al, '0'; add ah, '0'
        asm.emit(b"\x88\x47" + struct.pack("<B", dst_off))     # mov [edi+dst_off], al
        asm.emit(b"\x88\x67" + struct.pack("<B", dst_off + 1)) # mov [edi+dst_off+1], ah
        asm.emit(b"\xC6\x47" + struct.pack("<BB", dst_off + 2, sep))
    asm.emit(b"\xC6\x47\x0A\x20")                    # mov byte ptr [edi+10], ' '

    # WriteFile(h, ts_buf, 11, &written, NULL)
    asm.push_imm8(0)
    asm.emit(b"\x8D\x45\xDC\x50")                    # lea eax, [ebp-0x24]; push eax
    asm.push_imm8(11)
    asm.emit(b"\x57\x53")                            # push edi; push ebx
    asm.call_iat(IAT_WRITE_FILE)

    # Calcule strlen(esi) -> ecx
    asm.emit(b"\x31\xC9")                            # xor ecx, ecx
    asm.label("slen_loop")
    asm.emit(b"\x80\x3C\x0E\x00").je("slen_done")    # cmp byte ptr [esi+ecx], 0
    asm.emit(b"\x41").jmp("slen_loop")               # inc ecx
    asm.label("slen_done")
    asm.emit(b"\x85\xC9").je("write_crlf")

    # WriteFile(h, esi, ecx, &written, NULL)
    asm.push_imm8(0)
    asm.emit(b"\x8D\x45\xDC\x50")
    asm.emit(b"\x51\x56\x53")                        # push ecx; push esi; push ebx
    asm.call_iat(IAT_WRITE_FILE)

    asm.label("write_crlf")
    asm.push_imm8(0)
    asm.emit(b"\x8D\x45\xDC\x50")
    asm.push_imm8(2)
    asm.push_imm32(crlf_va)
    asm.emit(b"\x53")
    asm.call_iat(IAT_WRITE_FILE)

    # FlushFileBuffers(h) pour lecture temps réel
    asm.emit(b"\x53")
    asm.call_iat(IAT_FLUSH_FILE_BUFFERS)

    asm.label("done")
    asm.emit(b"\x5F\x5E\x5B")                        # pop edi; pop esi; pop ebx
    asm.emit(b"\x89\xEC\x5D\xC2\x04\x00")            # mov esp, ebp; pop ebp; ret 4

    fn_va = asm.alloc_in(arena, "fn_export_log_line")
    pe.write_va(pipe["slots_va"] + 4, struct.pack("<I", fn_va))
    return [f"Export disque temps réel (`combat_log.txt`) câblé @ 0x{fn_va:08x} (horodatage + flush)."]


# ---------------------------------------------------------------------------
# Module 3 : `combat_log_colors` (coloration RGB dans `LB_COMBAT`)
# ---------------------------------------------------------------------------

def _apply_combat_log_colors(pe: PE32Image, arena: PatchArena, _build: Dict[str, object]) -> List[str]:
    shared = _get_or_build_shared(arena)

    # Hook à 0x00759C89 dans CSWGuiInGameMessages::SetCombatMessages — APRÈS l'appel à
    # item->SetHighlight(0) (0x759C87 -> 0x419BE0) qui sinon réinitialise la couleur du texte
    # par défaut (bug vanilla qui rendait LB_COMBAT monochrome !).
    #   [ebp - 0x38] = char* (CExoString.m_sString du message courant)
    #   [ebp - 0x80] = item + 0xd8 -> +0x18 = &item->m_Text (CGuiText*)
    asm = X86Builder()
    asm.emit(b"\x50\x51\x52")                        # push eax; push ecx; push edx
    asm.emit(b"\xFF\x75\xC8")                        # push dword ptr [ebp-0x38] (char* s)
    asm.call(shared["classify_va"])                  # eax = 0..11
    asm.emit(b"\x85\xC0").je("skip_color")

    # Appelle CGuiText::SetColor(&color_table[eax * 12]) sur [ebp-0x80] + 0x18
    asm.emit(b"\x6B\xC0\x0C")                        # imul eax, eax, 12
    asm.emit(b"\x05" + struct.pack("<I", shared["color_table_va"]))
    asm.emit(b"\x50")                                # push pRgb
    asm.emit(b"\x8B\x4D\x80\x83\xC1\x18")            # mov ecx, [ebp-0x80]; add ecx, 0x18
    asm.call(VA_CGUITEXT_SETCOLOR)

    asm.label("skip_color")
    asm.emit(b"\x5A\x59\x58")                        # pop edx; pop ecx; pop eax
    # Instructions originales écrasées à 0x00759C89 (9 octets) :
    #   mov eax, [ebp-0x10]; imul eax, eax, 0x1c0
    asm.emit(b"\x8B\x45\xF0\x69\xC0\xC0\x01\x00\x00")
    asm.jmp(0x00759C92)

    stub_va = asm.alloc_in(arena, "stub_combat_log_colors")
    pe.write_trampoline_jmp(
        0x00759C89,
        stub_va,
        overwrite_len=9,
        expected=bytes.fromhex("8b 45 f0 69 c0 c0 01 00 00"),
    )
    return [
        f"Coloration FR (11 catégories RGB, post-SetHighlight @ 0x00759C89) câblée @ 0x{stub_va:08x}."
    ]


# ---------------------------------------------------------------------------
# Module 4 : `combat_log_enrich` (préfixes catégoriels FR dans `AddCombatMessage`)
# ---------------------------------------------------------------------------

def _apply_combat_log_enrich(pe: PE32Image, arena: PatchArena, _build: Dict[str, object]) -> List[str]:
    shared = _get_or_build_shared(arena)
    pipe = _get_or_init_add_msg_pipeline(pe, arena)

    # fn_enrich_msg_fr(CExoString* pMsg) (__stdcall, ret 4)
    # Stack frame :
    #   [ebp - 0x08] : CExoString tmp (8 octets)
    #   [ebp - 0x208] : char buf[512]
    asm = X86Builder()
    asm.emit(b"\x55\x89\xE5\x81\xEC\x08\x02\x00\x00")  # push ebp; mov ebp, esp; sub esp, 0x208
    asm.emit(b"\x53\x56\x57")                          # push ebx; push esi; push edi

    asm.emit(b"\x8B\x5D\x08")                          # mov ebx, [ebp+8] (CExoString* pMsg)
    asm.emit(b"\x85\xDB").je("done")
    asm.emit(b"\x8B\x33")                              # mov esi, [ebx]   (const char* s)
    asm.emit(b"\x85\xF6").je("done")
    # Évite le double préfixage (ex. chargement d'une sauvegarde déjà préfixée)
    asm.emit(b"\x80\x3E\x5B").je("done")               # cmp byte ptr [esi], '['; je done

    # Classifie le message FR
    asm.emit(b"\x56")                                  # push esi
    asm.call(shared["classify_va"])                    # eax = 0..6
    asm.emit(b"\x85\xC0").je("done")

    # Récupère prefix_ptr = prefix_table[eax]
    asm.emit(b"\x8B\x14\x85" + struct.pack("<I", shared["prefix_table_va"]))
    asm.emit(b"\x85\xD2").je("done")

    # Copie préfixe dans buf ([ebp - 0x208])
    asm.emit(b"\x8D\xBD\xF8\xFD\xFF\xFF")              # lea edi, [ebp-0x208]
    asm.label("copy_pref")
    asm.emit(b"\x8A\x02")                              # mov al, [edx]
    asm.emit(b"\x84\xC0").je("copy_msg_init")
    asm.emit(b"\x88\x07\x42\x47").jmp("copy_pref")     # mov [edi], al; inc edx; inc edi

    # Copie jusqu'à 480 octets de esi
    asm.label("copy_msg_init")
    asm.emit(b"\xB9\xE0\x01\x00\x00")                  # mov ecx, 480
    asm.label("copy_msg")
    asm.emit(b"\x8A\x06")                              # mov al, [esi]
    asm.emit(b"\x84\xC0").je("copy_end")
    asm.emit(b"\x88\x07\x46\x47")                      # mov [edi], al; inc esi; inc edi
    asm.emit(b"\x49").jne("copy_msg")                  # dec ecx; jne copy_msg
    asm.label("copy_end")
    asm.emit(b"\xC6\x07\x00")                          # mov byte ptr [edi], 0

    # Construit CExoString tmp(buf) avec l'allocateur natif du jeu
    asm.emit(b"\x8D\x85\xF8\xFD\xFF\xFF\x50")          # lea eax, [ebp-0x208]; push eax
    asm.emit(b"\x8D\x4D\xF8")                          # lea ecx, [ebp-8]
    asm.call(VA_CEXOSTRING_CTOR_CSTR)

    # *pMsg = tmp
    asm.emit(b"\x8D\x45\xF8\x50")                      # lea eax, [ebp-8]; push eax
    asm.emit(b"\x89\xD9")                              # mov ecx, ebx
    asm.call(VA_CEXOSTRING_ASSIGN)

    # ~CExoString(tmp)
    asm.emit(b"\x8D\x4D\xF8")                          # lea ecx, [ebp-8]
    asm.call(VA_CEXOSTRING_DTOR)

    asm.label("done")
    asm.emit(b"\x5F\x5E\x5B")                          # pop edi; pop esi; pop ebx
    asm.emit(b"\x89\xEC\x5D\xC2\x04\x00")              # mov esp, ebp; pop ebp; ret 4

    fn_va = asm.alloc_in(arena, "fn_enrich_msg_fr")
    pe.write_va(pipe["slots_va"] + 0, struct.pack("<I", fn_va))
    return [f"Enrichissement FR (préfixes [CRIT]/[RATÉ]/[PARADE]/[RD/RÉS]/[SOURN.]/[FORCE]) @ 0x{fn_va:08x}."]


# ---------------------------------------------------------------------------
# Module 5 : `combat_log_hud` (encadré réservé sous minimap, 5 lignes propres au premier plan, fade-out 8s)
# ---------------------------------------------------------------------------

def _apply_combat_log_hud(pe: PE32Image, arena: PatchArena, _build: Dict[str, object]) -> List[str]:
    pipe = _get_or_init_add_msg_pipeline(pe, arena)

    # État statique dans `.ovpatch` :
    #   hud_ring  : 5 slots * 128 octets (640 o) — chaque slot = char text[128] préfixé par "• "
    #   hud_count : uint32 (0..5)
    #   hud_tick  : uint32 (GetTickCount() du dernier message ; 0 = masqué)
    hud_ring_va = arena.alloc_zero("hud_ring_5x128", 5 * 128, align=16)
    hud_count_va = arena.alloc_zero("hud_line_count", 4, align=4)
    hud_tick_va = arena.alloc_zero("hud_last_tick", 4, align=4)
    hud_color_va = arena.alloc_bytes(
        "hud_sober_rgb", struct.pack("<fff", 0.94, 0.97, 1.00), align=4
    )
    # consts : [0]=1500.0f fade ms, [1]=0.85f alpha fond (+0x709c), [2]=0.96f alpha texte (+0x71e4)
    hud_consts_va = arena.alloc_bytes(
        "hud_fade_consts", struct.pack("<fff", 1500.0, 0.85, 0.96), align=4
    )
    hud_font_va = arena.alloc_bytes(
        "hud_font_resref", b"ov_hudfont".ljust(16, b"\x00"), align=4
    )
    hud_seq_va = arena.alloc_zero("hud_event_seq", 4, align=4)
    hud_decomp_pat_va = arena.alloc_cstr("hud_decomp_pat", "d\xE9composition ")
    hud_empty_va = arena.alloc_cstr("hud_empty", "")

    # 1) fn_update_hud_live(CSWGuiManager* pMgr, CExoString* pMsg) (__stdcall, ret 8)
    # Architecture 100 % premier plan (prouvée par captures) :
    #   - +0x709c (LBL_CMBTMSGBG) = cadre bordure rouge + fond noir (texte vidé, jamais de texte assombri)
    #   - +0x71e4 (LBL_CMBTACTIVE) = texte au premier plan (au-dessus du fond, jamais touché par les menus),
    #     avec Rect intérieur (left+8, top+6, width-16, height-26) pour supprimer tout débordement bas.
    # Stack frame (0x360 = 864 o) :
    #   [ebp - 0x08]  : CExoString tmp (8 o)
    #   [ebp - 0x18]  : Rect {left, top, width, height} (16 o)
    #   [ebp - 0x350] : char joined[816]
    asm = X86Builder()
    asm.emit(b"\x55\x89\xE5\x81\xEC\x60\x03\x00\x00")  # push ebp; mov ebp, esp; sub esp, 0x360
    asm.emit(b"\x53\x56\x57")                          # push ebx; push esi; push edi

    asm.emit(b"\x8B\x45\x08")                          # mov eax, [ebp+8]  (pMgr)
    asm.emit(b"\x85\xC0").je("done")
    asm.emit(b"\x8B\x98" + struct.pack("<I", OFF_GUIMGR_GUIINGAME))  # mov ebx, [eax+0x98] (pGuiInGame)
    asm.emit(b"\x85\xDB").je("done")
    asm.emit(b"\x8B\x75\x0C")                          # mov esi, [ebp+0xc] (CExoString* pMsg)
    asm.emit(b"\x85\xF6").je("done")
    asm.emit(b"\x8B\x36")                              # mov esi, [esi] (const char* s)
    asm.emit(b"\x85\xF6").je("done")

    # Filtre strictement toute ligne contenant "décomposition " (même si taggée [CRIT] !)
    asm.emit(b"\x56")
    asm.label("dc_hay")
    asm.emit(b"\x8A\x06")
    asm.emit(b"\x84\xC0").je("dc_not_found")
    asm.emit(b"\x56")
    asm.emit(b"\xBA" + struct.pack("<I", hud_decomp_pat_va))
    asm.label("dc_cmp")
    asm.emit(b"\x8A\x22")
    asm.emit(b"\x84\xE4").je("dc_matched")
    asm.emit(b"\x8A\x06")
    asm.emit(b"\x84\xC0").je("dc_fail")
    asm.emit(b"\x3C\x41").jb("dc_acc")
    asm.emit(b"\x3C\x5A").ja("dc_acc")
    asm.emit(b"\x04\x20").jmp("dc_chk")
    asm.label("dc_acc")
    asm.emit(b"\x3C\xC9").jne("dc_chk")
    asm.emit(b"\x04\x20")
    asm.label("dc_chk")
    asm.emit(b"\x38\xE0").jne("dc_fail")
    asm.emit(b"\x46\x42").jmp("dc_cmp")
    asm.label("dc_fail")
    asm.emit(b"\x5E\x46").jmp("dc_hay")
    asm.label("dc_matched")
    asm.emit(b"\x5E\x5E").jmp("done")
    asm.label("dc_not_found")
    asm.emit(b"\x5E")                                  # restaure esi (const char* s)

    # 1. Insère dans le ring-buffer de 5 événements (préfixé par "· " = 0xB7 0x20 pour repérer chaque event)
    asm.emit(b"\xA1" + struct.pack("<I", hud_count_va))
    asm.emit(b"\x83\xF8\x05").jb("no_shift")
    asm.emit(b"\x56")
    asm.emit(b"\xBF" + struct.pack("<I", hud_ring_va))
    asm.emit(b"\xBE" + struct.pack("<I", hud_ring_va + 128))
    asm.emit(b"\xB9\x80\x00\x00\x00\xFC\xF3\xA5")
    asm.emit(b"\x5E")
    asm.emit(b"\xB8\x04\x00\x00\x00").jmp("write_slot")
    asm.label("no_shift")
    asm.emit(b"\x8D\x48\x01")
    asm.emit(b"\x89\x0D" + struct.pack("<I", hud_count_va))

    asm.label("write_slot")
    asm.emit(b"\xC1\xE0\x07")
    asm.emit(b"\x8D\xB8" + struct.pack("<I", hud_ring_va))  # edi = slot_va
    # Alternance visuelle '> ' / '- ' un événement sur deux (100 % premier plan, zéro assombrissement)
    asm.emit(b"\xFF\x05" + struct.pack("<I", hud_seq_va))
    asm.emit(b"\xF6\x05" + struct.pack("<I", hud_seq_va) + b"\x01")
    asm.je("alt_even")
    asm.emit(b"\xC6\x07\x3E\xC6\x47\x01\x20").jmp("alt_done")  # "> "
    asm.label("alt_even")
    asm.emit(b"\xC6\x07\x2D\xC6\x47\x01\x20")                  # "- "
    asm.label("alt_done")
    asm.emit(b"\x83\xC7\x02")
    asm.emit(b"\xB9\x5F\x00\x00\x00")                  # max 95 caractères
    asm.label("copy_line")
    asm.emit(b"\x8A\x06")
    asm.emit(b"\x84\xC0").je("copy_line_end")
    asm.emit(b"\x88\x07\x46\x47")
    asm.emit(b"\x49").jne("copy_line")
    asm.emit(b"\xC7\x07\x2E\x2E\x2E\x00").jmp("build_joined")
    asm.label("copy_line_end")
    asm.emit(b"\xC6\x07\x00")

    # 2. Concatène les `hud_count` lignes avec '\n' dans [ebp - 0x350]
    asm.label("build_joined")
    asm.emit(b"\x8D\xBD\xB0\xFC\xFF\xFF")              # lea edi, [ebp-0x350]
    asm.emit(b"\x31\xD2")                              # xor edx, edx (i = 0)
    asm.label("join_loop")
    asm.emit(b"\x3B\x15" + struct.pack("<I", hud_count_va))
    asm.jae("join_done")
    asm.emit(b"\x85\xD2").je("no_nl")
    asm.emit(b"\xC6\x07\x0A\x47")                      # '\n'
    asm.label("no_nl")
    asm.emit(b"\x89\xD0\xC1\xE0\x07")
    asm.emit(b"\x8D\xB0" + struct.pack("<I", hud_ring_va))
    asm.label("join_copy")
    asm.emit(b"\x8A\x06")
    asm.emit(b"\x84\xC0").je("join_next")
    asm.emit(b"\x88\x07\x46\x47").jmp("join_copy")
    asm.label("join_next")
    asm.emit(b"\x42").jmp("join_loop")
    asm.label("join_done")
    asm.emit(b"\xC6\x07\x00")

    # 3. Positionne et dimensionne le cadre (+0x709c) proportionnellement à la résolution HUD
    asm.emit(b"\x8B\x83" + struct.pack("<I", OFF_INGAME_MAPBORDER + 4))
    asm.emit(b"\x89\x45\xE8")                          # bg.left = map.left
    asm.emit(b"\x8B\x83" + struct.pack("<I", OFF_INGAME_MAPBORDER + 8))
    asm.emit(b"\x03\x83" + struct.pack("<I", OFF_INGAME_MAPBORDER + 16))
    asm.emit(b"\x83\xC0\x08")
    asm.emit(b"\x89\x45\xEC")                          # bg.top = map.bottom + 8
    asm.emit(b"\x6B\x43\x0C\x1A")                      # width = max(360, screen_w * 26 / 100)
    asm.emit(b"\x99\xB9\x64\x00\x00\x00\xF7\xF9")
    asm.emit(b"\x3D" + struct.pack("<I", 360)).jae("w_ok")
    asm.emit(b"\xB8" + struct.pack("<I", 360))
    asm.label("w_ok")
    asm.emit(b"\x89\x45\xF0")
    asm.emit(b"\x6B\x43\x10\x18")                      # height = max(190, screen_h * 24 / 100)
    asm.emit(b"\x99\xB9\x64\x00\x00\x00\xF7\xF9")
    asm.emit(b"\x3D" + struct.pack("<I", 190)).jae("h_ok")
    asm.emit(b"\xB8" + struct.pack("<I", 190))
    asm.label("h_ok")
    asm.emit(b"\x89\x45\xF4")

    # Applique bg_rect sur le cadre +0x709c et vide son texte
    asm.emit(b"\x8D\x45\xE8\x50")
    asm.emit(b"\x8D\x8B" + struct.pack("<I", OFF_INGAME_CMBTMSGBG))
    asm.call(VA_CGUILABEL_SETEXTENT)
    asm.push_imm32(hud_empty_va)
    asm.emit(b"\x8D\x4D\xF8")
    asm.call(VA_CEXOSTRING_CTOR_CSTR)
    asm.emit(b"\x8D\xBB" + struct.pack("<I", OFF_INGAME_CMBTMSGBG + OFF_LABEL_TEXT))
    asm.emit(b"\x8D\x45\xF8\x50\x89\xF9")
    asm.call(VA_CGUITEXT_SETTEXT)
    asm.emit(b"\x89\xF9")
    asm.call(VA_CGUITEXT_UPDATE)
    asm.emit(b"\x8D\x4D\xF8")
    asm.call(VA_CEXOSTRING_DTOR)

    # Rect intérieur pour le texte premier plan +0x71e4 :
    #   Mesuré sur screenshot : +0x71e4 a un décalage vertical interne de +57 px par rapport à +0x709c !
    #   Donc top -= 52 (0x34) -> dessine à bg.top + 5 px (supprime le grand vide du haut)
    #   et height -= 16 (0x10) -> ancre basse à bg.bottom - 11 px (supprime tout débordement bas) !
    asm.emit(b"\x83\x45\xE8\x0A\x83\x6D\xEC\x34\x83\x6D\xF0\x14\x83\x6D\xF4\x10")
    asm.emit(b"\x8D\x45\xE8\x50")
    asm.emit(b"\x8D\x8B" + struct.pack("<I", OFF_INGAME_CMBTACTIVE))
    asm.call(VA_CGUILABEL_SETEXTENT)

    # 4. Applique police ov_hudfont, alignement BOTTOM|LEFT (0x21), texte & couleur sobre sur +0x71e4
    asm.emit(b"\x8D\x85\xB0\xFC\xFF\xFF\x50")
    asm.emit(b"\x8D\x4D\xF8")
    asm.call(VA_CEXOSTRING_CTOR_CSTR)

    asm.emit(b"\x8D\xBB" + struct.pack("<I", OFF_INGAME_CMBTACTIVE + OFF_LABEL_TEXT))
    asm.push_imm32(hud_font_va)
    asm.emit(b"\x89\xF9")
    asm.call(VA_CGUITEXT_SETFONT)
    asm.push_imm8(0x21)                                # BOTTOM (0x20) | LEFT (0x01)
    asm.emit(b"\x89\xF9")
    asm.call(VA_CGUITEXT_SETALIGN)
    asm.emit(b"\x8D\x45\xF8\x50\x89\xF9")
    asm.call(VA_CGUITEXT_SETTEXT)
    asm.emit(b"\x89\xF9")
    asm.call(VA_CGUITEXT_UPDATE)
    asm.push_imm32(hud_color_va)
    asm.emit(b"\x89\xF9")
    asm.call(VA_CGUITEXT_SETCOLOR)

    asm.emit(b"\x8D\x4D\xF8")
    asm.call(VA_CEXOSTRING_DTOR)

    # 5. Rend visibles +0x709c (cadre) et +0x71e4 (texte premier plan) et remet les alphas
    for ctrl_off, alpha_off in (
        (OFF_INGAME_CMBTMSGBG, 4),
        (OFF_INGAME_CMBTACTIVE, 8),
    ):
        asm.emit(b"\x83\x8B" + struct.pack("<I", ctrl_off + OFF_CTRL_FLAGS) + b"\x02")
        asm.emit(b"\xFF\x35" + struct.pack("<I", hud_consts_va + alpha_off))
        asm.emit(b"\x8D\x8B" + struct.pack("<I", ctrl_off))
        asm.call(VA_CGUILABEL_SETALPHA)

    # Enregistre GetTickCount() pour le timer de 8 s
    asm.call_iat(IAT_GET_TICK_COUNT)
    asm.emit(b"\x85\xC0").jne("store_tick")
    asm.emit(b"\x40")
    asm.label("store_tick")
    asm.emit(b"\xA3" + struct.pack("<I", hud_tick_va))

    asm.label("done")
    asm.emit(b"\x5F\x5E\x5B")
    asm.emit(b"\x89\xEC\x5D\xC2\x08\x00")

    fn_va = asm.alloc_in(arena, "fn_update_hud_live")
    pe.write_va(pipe["slots_va"] + 8, struct.pack("<I", fn_va))

    # 2) Hook par frame sur CSWGuiInGame (0x0074C320) pour le fade-out synchronisé après 8 s
    fasm = X86Builder()
    fasm.emit(b"\x60\x9C")
    fasm.emit(b"\x89\xCB")
    fasm.emit(b"\xA1" + struct.pack("<I", hud_tick_va))
    fasm.emit(b"\x85\xC0").je("fade_ret")
    fasm.emit(b"\x89\xC6")
    fasm.call_iat(IAT_GET_TICK_COUNT)
    fasm.emit(b"\x29\xF0")
    fasm.emit(b"\x3D" + struct.pack("<I", 8000)).jb("keep_visible")
    fasm.emit(b"\x3D" + struct.pack("<I", 9500)).jae("hide_box")

    fasm.emit(b"\xBA" + struct.pack("<I", 9500))
    fasm.emit(b"\x29\xC2\x52")
    fasm.emit(b"\xDB\x04\x24")
    fasm.emit(b"\xD8\x35" + struct.pack("<I", hud_consts_va + 0))
    fasm.emit(b"\xD9\x1C\x24\x5F")
    for ctrl_off, alpha_off in (
        (OFF_INGAME_CMBTMSGBG, 4),
        (OFF_INGAME_CMBTACTIVE, 8),
    ):
        fasm.emit(b"\x57\xD9\x04\x24")
        fasm.emit(b"\xD8\x0D" + struct.pack("<I", hud_consts_va + alpha_off))
        fasm.emit(b"\xD9\x1C\x24")
        fasm.emit(b"\x8D\x8B" + struct.pack("<I", ctrl_off))
        fasm.call(VA_CGUILABEL_SETALPHA)
    fasm.jmp("fade_ret")

    fasm.label("keep_visible")
    for ctrl_off in (OFF_INGAME_CMBTMSGBG, OFF_INGAME_CMBTACTIVE):
        fasm.emit(b"\x83\x8B" + struct.pack("<I", ctrl_off + OFF_CTRL_FLAGS) + b"\x02")
    fasm.jmp("fade_ret")

    fasm.label("hide_box")
    for ctrl_off in (OFF_INGAME_CMBTMSGBG, OFF_INGAME_CMBTACTIVE):
        fasm.emit(b"\x83\xA3" + struct.pack("<I", ctrl_off + OFF_CTRL_FLAGS) + b"\xFD")
    fasm.emit(b"\xC7\x05" + struct.pack("<I", hud_tick_va) + struct.pack("<I", 0))

    fasm.label("fade_ret")
    fasm.emit(b"\x9D\x61")
    fasm.emit(b"\x55\x8B\xEC\x81\xEC\xF8\x00\x00\x00")
    fasm.jmp(VA_GUIINGAME_FRAME + 9)

    fade_va = fasm.alloc_in(arena, "stub_hud_fade_tick")
    pe.write_trampoline_jmp(
        VA_GUIINGAME_FRAME,
        fade_va,
        overwrite_len=9,
        expected=bytes.fromhex("55 8b ec 81 ec f8 00 00 00"),
    )

    return [
        f"Encadré HUD réservé sous minimap (5 lignes premier plan +0x71e4, cadre +0x709c, fade-out 8s) @ 0x{fn_va:08x} & 0x{fade_va:08x}."
    ]


# ---------------------------------------------------------------------------
# Enregistrement dans k2_injector.PATCH_REGISTRY
# ---------------------------------------------------------------------------

def register_all_combat_log_patches() -> None:
    specs = [
        PatchSpec(
            patch_id="combat_log_history",
            name="Historique journal de combat étendu (64 -> 512)",
            description="Étend la capacité mémoire et GUI du journal de combat de 64 à 512 entrées.",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=_apply_combat_log_history,
        ),
        PatchSpec(
            patch_id="combat_log_export",
            name="Export temps réel combat_log.txt",
            description="Écrit chaque ligne du journal de combat horodatée [HH:MM:SS] dans combat_log.txt.",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=_apply_combat_log_export,
        ),
        PatchSpec(
            patch_id="combat_log_colors",
            name="Coloration FR dans LB_COMBAT",
            description="Colore chaque ligne selon son type (critique, raté, parade, RD, sournoise, Force).",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=_apply_combat_log_colors,
        ),
        PatchSpec(
            patch_id="combat_log_enrich",
            name="Enrichissement FR (préfixes catégoriels)",
            description="Ajoute un tag court FR ([CRIT], [RATÉ], [PARADE], [RD/RÉS], [SOURN.], [FORCE]).",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=_apply_combat_log_enrich,
        ),
        PatchSpec(
            patch_id="combat_log_hud",
            name="Mini-journal live sur le HUD",
            description="Affiche en direct la dernière ligne du journal de combat dans LBL_CMBTMODEMSG.",
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=_apply_combat_log_hud,
        ),
    ]
    for s in specs:
        register_patch(s)
