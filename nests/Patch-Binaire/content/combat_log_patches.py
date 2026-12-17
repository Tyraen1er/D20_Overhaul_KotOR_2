"""Modules de patchs binaires pour le journal de combat de swkotor2.exe (Steam Aspyr 1.0.2, FR).

Cinq modules indépendants et cumulables, enregistrés dans `k2_injector.PATCH_REGISTRY` :
  1. `combat_log_history` : étend l'historique du journal de combat de 64 à 512 entrées.
  2. `combat_log_export`  : export temps réel dans `combat_log.txt` avec horodatage `[HH:MM:SS]`.
  3. `combat_log_colors`  : coloration RGB par type d'événement FR dans `LB_COMBAT`.
  4. `combat_log_enrich`  : préfixes catégoriels FR (`[CRIT]`, `[RATÉ]`, `[PARADE]`, `[RD/RÉS]`, `[SOURN.]`, `[FORCE]`).
  5. `combat_log_hud`     : mini-journal « live » sous la minimap (5 événements, 2 couches cyan / blanc sombre,
                            hauteur du cadre ajustée au nombre de lignes, fade-out 8 s).
"""

from __future__ import annotations

import struct
from typing import Dict, List, Optional, Tuple

from k2_injector import PE32Error, PE32Image, PatchArena, PatchSpec, register_patch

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
VA_LOAD_COMBAT_MESSAGE_CALL = 0x005FCE4B  # LoadCombatMsgList → AddCombatMessage

# Imports IAT KERNEL32.dll vérifiés
IAT_FLUSH_FILE_BUFFERS = 0x0098608C
IAT_WRITE_FILE = 0x009860A8
IAT_GET_TICK_COUNT = 0x009860C4
IAT_GET_LOCAL_TIME = 0x00986140

# Offsets HUD CSWGuiInGame vérifiés
OFF_GUIMGR_GUIINGAME = 0x98
OFF_INGAME_MAPBORDER = 0x596C   # LBL_MAPBORDER (+0x04 = Rect {left, top, width, height})
OFF_INGAME_CMBTMODEMSG = 0x6F54
OFF_INGAME_CMBTMSGBG = 0x709C
OFF_INGAME_CMBTACTIVE = 0x71E4  # Bandeau actif affiché pendant le combat (0x752e10)
OFF_CTRL_FLAGS = 0x48
OFF_LABEL_TEXT = 0xF0  # CGuiText du label
OFF_TEXT_SPRITE = 0xEC  # label+0xD8 = objet de rendu texte EMBARQUÉ ; son champ +0x14 = sprite de texte
OFF_SPRITE_WIDTH = 0x0C  # largeur du Rect du sprite (celle utilisée par la mise en page)
OFF_SPRITE_LENS = 0x48  # sprite+0x48 = pointeur vers int lens[] (longueur de chaque ligne)
OFF_SPRITE_COUNT = 0x4C  # sprite+0x4C = nombre de lignes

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

    def jl(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x8C", target)

    def jge(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x8D", target)

    def jg(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x8F", target)

    def jns(self, target: str | int) -> "X86Builder":
        return self._rel32(b"\x0F\x89", target)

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
# Petits helpers d'encodage x86 (registre 32 bits <-> [adresse] / [ebp+disp8])
# ---------------------------------------------------------------------------

_X86_REG = {"eax": 0, "ecx": 1, "edx": 2, "ebx": 3, "esp": 4, "ebp": 5, "esi": 6, "edi": 7}


def _mov_r_imm(asm: X86Builder, reg: str, imm: int) -> None:
    """mov reg32, imm32"""
    asm.emit(bytes([0xB8 + _X86_REG[reg]]) + struct.pack("<I", imm & 0xFFFFFFFF))


def _mov_r_mem(asm: X86Builder, reg: str, va: int) -> None:
    """mov reg32, [va]"""
    asm.emit(bytes([0x8B, (_X86_REG[reg] << 3) | 5]) + struct.pack("<I", va))


def _mov_mem_imm(asm: X86Builder, va: int, imm: int) -> None:
    """mov dword [va], imm32"""
    asm.emit(b"\xC7\x05" + struct.pack("<II", va, imm & 0xFFFFFFFF))


def _mov_mem_r(asm: X86Builder, va: int, reg: str) -> None:
    """mov [va], reg32"""
    asm.emit(bytes([0x89, (_X86_REG[reg] << 3) | 5]) + struct.pack("<I", va))


def _st_local(asm: X86Builder, reg: str, disp: int) -> None:
    """mov [ebp+disp8], reg32  (disp négatif)"""
    assert -128 <= disp <= -1
    asm.emit(bytes([0x89, (_X86_REG[reg] << 3) | 0x45]) + struct.pack("<b", disp))


def _ld_local(asm: X86Builder, reg: str, disp: int) -> None:
    """mov reg32, [ebp+disp8]  (disp négatif)"""
    assert -128 <= disp <= -1
    asm.emit(bytes([0x8B, (_X86_REG[reg] << 3) | 0x45]) + struct.pack("<b", disp))


def _mov_local_imm(asm: X86Builder, disp: int, imm: int) -> None:
    """mov dword [ebp+disp8], imm32"""
    assert -128 <= disp <= -1
    asm.emit(b"\xC7\x45" + struct.pack("<bI", disp, imm & 0xFFFFFFFF))


def _cmp_local_r(asm: X86Builder, disp: int, reg: str) -> None:
    """cmp [ebp+disp8], reg32"""
    assert -128 <= disp <= -1
    asm.emit(bytes([0x39, (_X86_REG[reg] << 3) | 0x45]) + struct.pack("<b", disp))


def _disp8(disp: int) -> bytes:
    assert -128 <= disp <= -1
    return struct.pack("<b", disp)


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

    # L'adresse de retour distingue ce CALL direct de toutes les nouvelles entrées.
    if pe.read_va(VA_LOAD_COMBAT_MESSAGE_CALL, 5) != bytes.fromhex("e8 60 13 1c 00"):
        raise PE32Error("Appel de réinjection du journal introuvable dans LoadCombatMsgList.")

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

    # Slot 1 : omet seulement l'export lors de la restauration de PT_COM_MSG_LIST.
    # EBP est toujours celui d'AddCombatMessage, même après le callback d'enrichissement.
    asm.emit(b"\x81\x7D\x04" + struct.pack("<I", VA_LOAD_COMBAT_MESSAGE_CALL + 5)).je("skip_1")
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

LOG_FILENAME = b"combat_log.txt\0"
LOG_BACKUP_TEMPLATE = b"combat_log.previous-0000000000000000-00000000.bak\0"
LOG_PATH_CAPACITY = 260  # Limite des API de fichiers ANSI employées dans ce build.
LOG_ORIGINAL_ENTRY = 0x0091D5A2


def _install_log_startup(pe: PE32Image, arena: PatchArena, handle_va: int) -> int:
    # Le loader a résolu l'IAT à l'entrée PE, avant le CRT et le chargement d'une partie.
    entry_offset = pe.opt_off + 0x10
    entry_rva = struct.unpack_from("<I", pe.data, entry_offset)[0]
    if pe.image_base + entry_rva != LOG_ORIGINAL_ENTRY or pe.read_va(
        LOG_ORIGINAL_ENTRY, 10
    ) != bytes.fromhex("e8 e0 da 00 00 e9 78 fe ff ff"):
        raise PE32Error("Point d’entrée Aspyr inattendu pour le journal de combat.")

    names = {
        "GetModuleFileNameA", "GetLastError", "SetLastError", "CreateFileA",
        "CopyFileA", "GetSystemTimeAsFileTime", "GetCurrentProcessId", "SetEndOfFile",
        "CloseHandle",
    }
    imports = pe.find_iat_imports(names)
    iat = {name: imports.get(f"KERNEL32.dll!{name}", 0) for name in names}
    if missing := sorted(name for name, va in iat.items() if not va):
        raise PE32Error(f"Imports manquants pour le journal de combat : {', '.join(missing)}")

    log_path = arena.alloc_zero("log_path", LOG_PATH_CAPACITY)
    backup_path = arena.alloc_zero("log_backup_path", LOG_PATH_CAPACITY)
    filename = arena.alloc_bytes("log_filename", LOG_FILENAME)
    backup_template = arena.alloc_bytes("log_backup_template", LOG_BACKUP_TEMPLATE)
    filetime = arena.alloc_zero("log_backup_time", 8, align=4)

    asm = X86Builder()
    asm.emit(b"\x9C\x60\xFC")                         # pushfd; pushad; cld
    asm.call_iat(iat["GetLastError"])
    asm.emit(b"\x50")                                 # Sauvegarde le dernier état Win32 du thread.

    # Ancre les deux chemins dans le dossier du jeu, même si le dossier courant diffère.
    asm.push_imm32(LOG_PATH_CAPACITY).push_imm32(log_path).push_imm8(0)
    asm.call_iat(iat["GetModuleFileNameA"])
    asm.emit(b"\x85\xC0").je("resume")                 # eax = longueur, 0 en cas d'échec.
    asm.emit(b"\x3D" + struct.pack("<I", LOG_PATH_CAPACITY)).jae("resume")
    asm.label("find_directory")
    asm.emit(b"\x48").jns("check_separator")           # dec eax, sans sortir du tampon.
    asm.jmp("resume")
    asm.label("check_separator")
    asm.emit(b"\x80\xB8" + struct.pack("<I", log_path) + b"\x5C").jne("find_directory")
    asm.emit(b"\x40")                                 # inc eax, conserver le séparateur.
    asm.emit(b"\x3D" + struct.pack("<I", LOG_PATH_CAPACITY - len(LOG_BACKUP_TEMPLATE))).ja("resume")
    asm.emit(b"\x89\xC5")                             # ebp = longueur du dossier.
    _mov_r_imm(asm, "esi", log_path)
    _mov_r_imm(asm, "edi", backup_path)
    asm.emit(b"\x89\xE9\xF3\xA4")                    # mov ecx, ebp; rep movsb
    _mov_r_imm(asm, "esi", backup_template)
    _mov_r_imm(asm, "ecx", len(LOG_BACKUP_TEMPLATE))
    asm.emit(b"\xF3\xA4")                             # Ajoute le nom de la copie de secours.
    asm.emit(b"\x8D\xBD" + struct.pack("<I", log_path)) # lea edi, [ebp+log_path]
    _mov_r_imm(asm, "esi", filename)
    _mov_r_imm(asm, "ecx", len(LOG_FILENAME))
    asm.emit(b"\xF3\xA4")

    # Verrouille le journal en écriture. Si un autre processus écrit déjà, il garde sa session.
    # OPEN_ALWAYS crée un journal absent et laisse intact un journal existant.
    asm.push_imm8(0).push_imm32(0x80).push_imm8(4).push_imm8(0).push_imm8(1)
    asm.push_imm32(0xC0000000).push_imm32(log_path)   # GENERIC_READ | GENERIC_WRITE
    asm.call_iat(iat["CreateFileA"])
    asm.emit(b"\x83\xF8\xFF").je("resume")             # INVALID_HANDLE_VALUE
    asm.emit(b"\x89\xC3")                             # ebx = handle à conserver jusqu'à la sortie.
    asm.call_iat(iat["GetLastError"])
    asm.emit(b"\x85\xC0").je("publish_handle")           # Nouveau fichier déjà vide.
    asm.emit(b"\x3D\xB7\x00\x00\x00").jne("close")  # ERROR_ALREADY_EXISTS

    # Une copie par lancement, suffixée FILETIME et PID. Un nom déjà pris bloque le reset.
    asm.push_imm32(filetime).call_iat(iat["GetSystemTimeAsFileTime"])
    time_offset = LOG_BACKUP_TEMPLATE.index(b"0")
    asm.emit(b"\x8D\xBD" + struct.pack("<I", backup_path + time_offset))
    asm.emit(b"\xA1" + struct.pack("<I", filetime + 4)).call("write_hex32")
    asm.emit(b"\xA1" + struct.pack("<I", filetime)).call("write_hex32")
    asm.emit(b"\x47")                                 # Saute le tiret dans le modèle de nom.
    asm.call_iat(iat["GetCurrentProcessId"]).call("write_hex32")
    asm.push_imm8(1).push_imm32(backup_path).push_imm32(log_path)
    asm.call_iat(iat["CopyFileA"])
    asm.emit(b"\x85\xC0").je("close")
    asm.emit(b"\x53").call_iat(iat["SetEndOfFile"])    # Position initiale du handle : zéro.
    asm.emit(b"\x85\xC0").je("close")

    asm.label("publish_handle")
    asm.emit(b"\x89\x1D" + struct.pack("<I", handle_va)).jmp("resume")
    asm.label("close")
    asm.emit(b"\x53").call_iat(iat["CloseHandle"])      # Garde l'export désactivé après un échec.
    asm.label("resume")
    asm.call_iat(iat["SetLastError"])
    asm.emit(b"\x61\x9D").jmp(LOG_ORIGINAL_ENTRY)        # popad; popfd; reprend le CRT intact.

    asm.label("write_hex32")                         # EAX vers 8 chiffres à [EDI], avance EDI.
    _mov_r_imm(asm, "ecx", 8)
    asm.label("hex_digit")
    asm.emit(b"\xC1\xC0\x04\x89\xC2\x83\xE2\x0F") # rol eax,4; mov edx,eax; and edx,15
    asm.emit(b"\x80\xC2\x30\x80\xFA\x39").jbe("hex_write")
    asm.emit(b"\x80\xC2\x07")                        # add dl, 7 pour A–F
    asm.label("hex_write")
    asm.emit(b"\x88\x17\x47\x49").jne("hex_digit")   # mov [edi],dl; inc edi; dec ecx
    asm.emit(b"\xC3")

    startup_va = asm.alloc_in(arena, "stub_combat_log_startup")
    struct.pack_into("<I", pe.data, entry_offset, startup_va - pe.image_base)
    return startup_va


def _apply_combat_log_export(pe: PE32Image, arena: PatchArena, _build: Dict[str, object]) -> List[str]:
    pipe = _get_or_init_add_msg_pipeline(pe, arena)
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

    # Le démarrage ouvre le seul handle d'export. Le dispatcher n'ouvre ni ne vide le fichier.
    asm.emit(b"\x8B\x1D" + struct.pack("<I", handle_va))  # mov ebx, [handle_va]
    asm.emit(b"\x85\xDB").je("done")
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
    startup_va = _install_log_startup(pe, arena, handle_va)
    return [
        f"Journal archivé puis réinitialisé une fois au point d’entrée PE @ 0x{startup_va:08x}.",
        f"Export disque temps réel (`combat_log.txt`) @ 0x{fn_va:08x}, hors historique rechargé.",
    ]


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
# Module 5 : `combat_log_hud` (encadré sous la minimap, 2 couches de texte, hauteur ajustée, fade-out 8 s)
# ---------------------------------------------------------------------------

# Géométrie du texte `ov_hudfont` mesurée sur captures 2560x1600 (voir documentation.md) :
#   pas de ligne 24 px, haut de capitale 15 px sous le haut du rectangle, bas de descendante 12 px.
#   Valeurs exprimées en fraction de screen_h (24/1600, 16/1600) pour suivre la résolution.
HUD_LINE_PITCH = (3, 200)        # pas de ligne = screen_h * 3 / 200
HUD_FRAME_BASE_DEN = 100         # marge haute + basse = screen_h / 100 (15 + 12 + 13 px à 1600p)
HUD_FRAME_WIDTH_MIN = 360
HUD_FRAME_WIDTH_PCT = 26
HUD_FRAME_INSET_X = 10           # retrait gauche / droite du cadre dans la largeur calculée
HUD_FRAME_GAP_BOTTOM = 44        # cadre.top = bas de LBL_MAPBORDER - 44
HUD_ALIGN_TOP_LEFT = 0x09        # TOP (0x08) | LEFT (0x01)
HUD_SPRITE_WIDTH_TOLERANCE = 16  # écart admis entre la largeur du sprite et celle du cadre
HUD_MAX_EVENT_CHARS = 95
HUD_SLOT_SIZE = 128              # octets par événement du ring ; byte [127] = parité (0 = cyan, 1 = blanc)
HUD_PARITY_OFFSET = 127

# Couleurs : avant = cyan KotOR ; arrière = blanc pur, assombri (~70 %) par le fond translucide du cadre
HUD_COLOR_FG = (0.25, 0.90, 1.00)
HUD_COLOR_DIM = (1.00, 1.00, 1.00)


def _lea_local(asm: X86Builder, reg: str, disp: int) -> None:
    """lea reg32, [ebp+disp8]  (disp négatif)"""
    assert -128 <= disp <= -1
    asm.emit(bytes([0x8D, (_X86_REG[reg] << 3) | 0x45]) + struct.pack("<b", disp))


def _inc_local(asm: X86Builder, disp: int) -> None:
    """inc dword [ebp+disp8]"""
    asm.emit(b"\xFF\x45" + _disp8(disp))


def _add_local_r(asm: X86Builder, disp: int, reg: str) -> None:
    """add [ebp+disp8], reg32"""
    asm.emit(bytes([0x01, (_X86_REG[reg] << 3) | 0x45]) + _disp8(disp))


def _sub_r_local(asm: X86Builder, reg: str, disp: int) -> None:
    """sub reg32, [ebp+disp8]"""
    asm.emit(bytes([0x2B, (_X86_REG[reg] << 3) | 0x45]) + _disp8(disp))


def _build_hud_relayout(arena: PatchArena, hud: Dict[str, int]) -> int:
    """Assemble `hud_relayout(CSWGuiInGame* pInGame)` (__stdcall, ret 4).

    a. concatène les événements du ring dans FULL en mémorisant l'adresse de départ de chacun ;
    b. SetText(FULL) sur +0x71e4 : le moteur recalcule sa mise en page (lignes coupées) de façon
       synchrone dans le sprite de texte [label+0xEC] (objet de rendu embarqué en +0xD8, champ
       +0x14) -> tableau lens[] (+0x48), count (+0x4c) ; accepté seulement si sa largeur est
       proche de celle du cadre (sinon : sprite du bandeau vanilla / jamais rendu => repli) ;
    c. redistribue chaque ligne mise en page à sa couche (cyan ou blanc) selon la parité de l'événement ;
    d. SetText des deux couches, puis SetExtent identique (même largeur de coupe, même origine)
       avec hauteur = N * pas + marges.
    Si le sprite n'existe pas encore (1er message), chaque événement vaut 1 ligne et hud_dirty=1 :
    le hook par frame relance hud_relayout à l'image suivante.
    """
    FG_LABEL, DIM_LABEL = OFF_INGAME_CMBTACTIVE, OFF_INGAME_CMBTMSGBG
    L_FG, L_DIM = -0x34, -0x38          # CGuiLabel* couche avant / arrière
    L_COUNT, L_N, L_LENS = -0x14, -0x20, -0x30
    L_LEN, L_EV, L_POS, L_J = -0x24, -0x28, -0x18, -0x1C
    L_END = -0x3C                        # adresse du '\0' de FULL (borne du balayage)
    L_SRC, L_REM = -0x58, -0x5C
    L_RECT = -0x50                      # Rect {left, top, width, height} (16 o)

    def text_ptr(reg: str, label_local: int) -> None:
        """mov reg, [ebp+label_local] ; add reg, OFF_LABEL_TEXT"""
        _ld_local(R, reg, label_local)
        R.emit(bytes([0x81, 0xC0 | _X86_REG[reg]]) + struct.pack("<I", OFF_LABEL_TEXT))

    R = X86Builder()
    R.emit(b"\x55\x89\xE5\x81\xEC\x60\x00\x00\x00")  # push ebp; mov ebp, esp; sub esp, 0x60
    R.emit(b"\x53\x56\x57")                          # push ebx; push esi; push edi
    R.emit(b"\x8B\x5D\x08")                          # mov ebx, [ebp+8] (pInGame)
    R.emit(b"\x8D\x83" + struct.pack("<I", FG_LABEL))
    _st_local(R, "eax", L_FG)
    R.emit(b"\x8D\x83" + struct.pack("<I", DIM_LABEL))
    _st_local(R, "eax", L_DIM)

    # 0. Rect commun (hors hauteur) : left = map.left + inset ; top = map.bottom - gap ;
    #    width = max(360, screen_w * 26 %) - 2*inset. La largeur sert aussi à valider le sprite.
    R.emit(b"\x8B\x83" + struct.pack("<I", OFF_INGAME_MAPBORDER + 4))
    R.emit(b"\x83\xC0" + bytes([HUD_FRAME_INSET_X]))
    _st_local(R, "eax", L_RECT)
    R.emit(b"\x8B\x83" + struct.pack("<I", OFF_INGAME_MAPBORDER + 8))
    R.emit(b"\x03\x83" + struct.pack("<I", OFF_INGAME_MAPBORDER + 16))
    R.emit(b"\x83\xE8" + bytes([HUD_FRAME_GAP_BOTTOM]))
    _st_local(R, "eax", L_RECT + 4)
    R.emit(b"\x6B\x43\x0C" + bytes([HUD_FRAME_WIDTH_PCT]))   # imul eax, [ebx+0xc], 26
    R.emit(b"\x99\xB9\x64\x00\x00\x00\xF7\xF9")              # cdq ; mov ecx, 100 ; idiv ecx
    R.emit(b"\x3D" + struct.pack("<I", HUD_FRAME_WIDTH_MIN)).jae("w_ok")
    _mov_r_imm(R, "eax", HUD_FRAME_WIDTH_MIN)
    R.label("w_ok")
    R.emit(b"\x83\xE8" + bytes([2 * HUD_FRAME_INSET_X]))
    _st_local(R, "eax", L_RECT + 8)

    # a. FULL + STARTS
    _mov_r_imm(R, "edi", hud["full"])
    R.emit(b"\x31\xF6")                              # xor esi, esi (i = 0)
    _mov_r_mem(R, "ecx", hud["count"])
    _st_local(R, "ecx", L_COUNT)
    R.label("b_loop")
    R.emit(b"\x39\xCE").jae("b_done")                # cmp esi, ecx
    R.emit(b"\x89\x3C\xB5" + struct.pack("<I", hud["starts"]))  # mov [starts+esi*4], edi
    R.emit(b"\x85\xF6").je("no_sep")
    R.emit(b"\xC6\x07\x0A\x47")                      # '\n' ; inc edi
    R.label("no_sep")
    R.emit(b"\x8B\xD6\xC1\xE2\x07")                  # mov edx, esi ; shl edx, 7
    R.emit(b"\x81\xC2" + struct.pack("<I", hud["ring"]))
    R.label("s_copy")
    R.emit(b"\x8A\x02\x84\xC0").je("s_done")         # mov al, [edx] ; test al, al
    R.emit(b"\x88\x07\x42\x47").jmp("s_copy")        # mov [edi], al ; inc edx ; inc edi
    R.label("s_done")
    R.emit(b"\x46").jmp("b_loop")                    # inc esi
    R.label("b_done")
    R.emit(b"\xC6\x07\x00")                          # *edi = 0
    _st_local(R, "edi", L_END)

    # b. police + alignement de la couche avant, puis SetText(FULL) pour déclencher la mise en page
    text_ptr("ecx", L_FG)
    R.push_imm32(hud["font"])
    R.call(VA_CGUITEXT_SETFONT)
    text_ptr("ecx", L_FG)
    R.push_imm8(HUD_ALIGN_TOP_LEFT)
    R.call(VA_CGUITEXT_SETALIGN)
    R.push_imm32(hud["full"])
    R.emit(b"\x8D\x4D\xF8")                          # lea ecx, [ebp-8]
    R.call(VA_CEXOSTRING_CTOR_CSTR)
    R.emit(b"\x8D\x45\xF8\x50")
    text_ptr("ecx", L_FG)
    R.call(VA_CGUITEXT_SETTEXT)
    R.emit(b"\x8D\x4D\xF8")
    R.call(VA_CEXOSTRING_DTOR)

    # sprite de texte : champ direct [fg + OFF_TEXT_SPRITE] (l'objet de rendu est embarqué en +0xD8).
    # lens = [sprite+0x48], N = [sprite+0x4c]. Un sprite absent, vide ou dimensionné sur un autre
    # Rect (bandeau vanilla / 0×0 avant le premier rendu avec notre cadre) => repli + hud_dirty.
    # Tolérance : le Rect du sprite est une intersection, il peut être un peu plus étroit.
    _ld_local(R, "eax", L_FG)
    R.emit(b"\x8B\x80" + struct.pack("<I", OFF_TEXT_SPRITE))  # mov eax, [eax+OFF_TEXT_SPRITE]
    R.emit(b"\x85\xC0").je("fallback")
    R.emit(b"\x8B\x50" + bytes([OFF_SPRITE_WIDTH]))   # mov edx, [eax+0xc]  (largeur du sprite)
    _sub_r_local(R, "edx", L_RECT + 8)                # sub edx, largeur du cadre
    R.emit(b"\x83\xFA" + bytes([HUD_SPRITE_WIDTH_TOLERANCE])).jg("fallback")
    R.emit(b"\x83\xFA" + struct.pack("<b", -HUD_SPRITE_WIDTH_TOLERANCE)).jl("fallback")
    R.emit(b"\x8B\x48" + bytes([OFF_SPRITE_COUNT]))  # mov ecx, [eax+0x4c]
    R.emit(b"\x85\xC9").je("fallback")
    R.emit(b"\x8B\x50" + bytes([OFF_SPRITE_LENS]))   # mov edx, [eax+0x48]
    R.emit(b"\x85\xD2").je("fallback")
    _st_local(R, "ecx", L_N)
    _st_local(R, "edx", L_LENS)
    _mov_mem_imm(R, hud["dirty"], 0)
    R.jmp("have_layout")
    R.label("fallback")
    _ld_local(R, "eax", L_COUNT)
    _st_local(R, "eax", L_N)                         # 1 ligne par événement
    _mov_local_imm(R, L_LENS, 0)                     # pas de lens : balayage de FULL jusqu'à '\n'
    _mov_mem_imm(R, hud["dirty"], 1)
    R.label("have_layout")

    # c. construit F (couche cyan, esi) et D (couche blanche, edi) ligne par ligne
    _mov_r_imm(R, "esi", hud["f"])
    _mov_r_imm(R, "edi", hud["d"])
    _mov_local_imm(R, L_POS, hud["full"])
    _mov_local_imm(R, L_EV, 0)
    _mov_local_imm(R, L_J, 0)
    R.label("L_loop")
    _ld_local(R, "eax", L_N)
    _cmp_local_r(R, L_J, "eax")
    R.jae("L_done")
    _ld_local(R, "eax", L_POS)
    R.emit(b"\x3B\x45" + _disp8(L_END))              # cmp eax, [ebp+L_END]
    R.ja("L_done")                                   # pos > fin de FULL : mise en page incohérente
    _ld_local(R, "eax", L_LENS)
    R.emit(b"\x85\xC0").je("len_scan")
    _ld_local(R, "ecx", L_J)
    R.emit(b"\x8B\x04\x88")                          # mov eax, [eax+ecx*4]  (lens[j])
    R.jns("len_have")
    R.emit(b"\xF7\xD8")                              # neg eax (coupure sur trait d'union)
    R.jmp("len_have")
    R.label("len_scan")                              # fallback : longueur jusqu'au prochain '\n'
    _ld_local(R, "ecx", L_POS)
    R.emit(b"\x31\xC0")                              # xor eax, eax
    R.label("scan_loop")
    R.emit(b"\x80\x39\x00").je("scan_end")
    R.emit(b"\x80\x39\x0A").je("scan_end")
    R.emit(b"\x41\x40").jmp("scan_loop")             # inc ecx ; inc eax
    R.label("scan_end")
    R.label("len_have")
    _st_local(R, "eax", L_LEN)
    # borne : pos + len <= fin de FULL (une mise en page périmée ne peut pas faire déborder F / D)
    _ld_local(R, "eax", L_POS)
    R.emit(b"\x03\x45" + _disp8(L_LEN))              # add eax, [ebp+L_LEN]
    R.emit(b"\x3B\x45" + _disp8(L_END))              # cmp eax, [ebp+L_END]
    R.jbe("len_ok")
    _ld_local(R, "eax", L_END)
    R.emit(b"\x2B\x45" + _disp8(L_POS))              # sub eax, [ebp+L_POS]
    _st_local(R, "eax", L_LEN)
    R.label("len_ok")
    # avance l'index d'événement jusqu'à celui qui contient pos
    R.label("E_loop")
    _ld_local(R, "eax", L_EV)
    R.emit(b"\x40")                                  # inc eax
    _cmp_local_r(R, L_COUNT, "eax")
    R.jbe("E_done")                                  # ev + 1 >= count : dernier événement
    R.emit(b"\x8B\x04\x85" + struct.pack("<I", hud["starts"]))  # mov eax, [starts+eax*4]
    _cmp_local_r(R, L_POS, "eax")
    R.jb("E_done")
    _inc_local(R, L_EV)
    R.jmp("E_loop")
    R.label("E_done")
    _ld_local(R, "eax", L_EV)
    R.emit(b"\xC1\xE0\x07")
    R.emit(b"\x05" + struct.pack("<I", hud["ring"]))
    R.emit(b"\x0F\xB6\x40" + bytes([HUD_PARITY_OFFSET]))  # parité = ring[ev][127]
    _ld_local(R, "ecx", L_POS)
    _st_local(R, "ecx", L_SRC)
    _ld_local(R, "edx", L_LEN)
    _st_local(R, "edx", L_REM)
    R.emit(b"\x85\xC0").jne("copy_d")
    R.label("copy_f")                                # ligne cyan -> F (esi)
    _ld_local(R, "edx", L_REM)
    R.emit(b"\x85\xD2").je("c_done")
    _ld_local(R, "ecx", L_SRC)
    R.emit(b"\x8A\x01\x88\x06\x41\x46")              # mov al,[ecx] ; mov [esi],al ; inc ecx ; inc esi
    _st_local(R, "ecx", L_SRC)
    _ld_local(R, "edx", L_REM)
    R.emit(b"\x4A")                                  # dec edx
    _st_local(R, "edx", L_REM)
    R.jmp("copy_f")
    R.label("copy_d")                                # ligne blanche -> D (edi)
    _ld_local(R, "edx", L_REM)
    R.emit(b"\x85\xD2").je("c_done")
    _ld_local(R, "ecx", L_SRC)
    R.emit(b"\x8A\x01\x88\x07\x41\x47")              # mov al,[ecx] ; mov [edi],al ; inc ecx ; inc edi
    _st_local(R, "ecx", L_SRC)
    _ld_local(R, "edx", L_REM)
    R.emit(b"\x4A")
    _st_local(R, "edx", L_REM)
    R.jmp("copy_d")
    R.label("c_done")
    _ld_local(R, "eax", L_N)
    R.emit(b"\x83\xE8\x01")                          # dec eax
    _cmp_local_r(R, L_J, "eax")
    R.jae("no_nl")
    R.emit(b"\xC6\x06\x0A\x46\xC6\x07\x0A\x47")      # '\n' dans F et D
    R.label("no_nl")
    _ld_local(R, "eax", L_LEN)
    _add_local_r(R, L_POS, "eax")
    _ld_local(R, "eax", L_POS)
    R.emit(b"\x0F\xB6\x00\x3C\x0A").je("skip_c")     # *pos == '\n' ?
    R.emit(b"\x3C\x20").jne("skip_done")             # *pos == ' ' (espace de coupure) ?
    R.label("skip_c")
    _inc_local(R, L_POS)
    R.label("skip_done")
    _inc_local(R, L_J)
    R.jmp("L_loop")
    R.label("L_done")
    R.emit(b"\xC6\x06\x00\xC6\x07\x00")              # *esi = 0 ; *edi = 0

    # d. applique F (cyan) sur +0x71e4 et D (blanc) sur +0x709c
    R.push_imm32(hud["f"])
    R.emit(b"\x8D\x4D\xF8")
    R.call(VA_CEXOSTRING_CTOR_CSTR)
    R.emit(b"\x8D\x45\xF8\x50")
    text_ptr("ecx", L_FG)
    R.call(VA_CGUITEXT_SETTEXT)
    R.emit(b"\x8D\x4D\xF8")
    R.call(VA_CEXOSTRING_DTOR)
    R.push_imm32(hud["rgb_fg"])
    text_ptr("ecx", L_FG)
    R.call(VA_CGUITEXT_SETCOLOR)

    text_ptr("ecx", L_DIM)
    R.push_imm32(hud["font"])
    R.call(VA_CGUITEXT_SETFONT)
    text_ptr("ecx", L_DIM)
    R.push_imm8(HUD_ALIGN_TOP_LEFT)
    R.call(VA_CGUITEXT_SETALIGN)
    R.push_imm32(hud["d"])
    R.emit(b"\x8D\x4D\xF8")
    R.call(VA_CEXOSTRING_CTOR_CSTR)
    R.emit(b"\x8D\x45\xF8\x50")
    text_ptr("ecx", L_DIM)
    R.call(VA_CGUITEXT_SETTEXT)
    R.emit(b"\x8D\x4D\xF8")
    R.call(VA_CEXOSTRING_DTOR)
    R.push_imm32(hud["rgb_dim"])
    text_ptr("ecx", L_DIM)
    R.call(VA_CGUITEXT_SETCOLOR)

    # e. hauteur du Rect = N * (screen_h * 3 / 200) + screen_h / 100  (left/top/width : étape 0)
    R.emit(b"\x8B\x43\x10\x99")                              # mov eax, [ebx+0x10] (screen_h) ; cdq
    _mov_r_imm(R, "edi", HUD_FRAME_BASE_DEN)
    R.emit(b"\xF7\xFF\x89\xC7")                              # idiv edi ; mov edi, eax  (base)
    R.emit(b"\x8B\x43\x10")                                  # mov eax, [ebx+0x10]
    R.emit(b"\x6B\xC0" + bytes([HUD_LINE_PITCH[0]]))         # imul eax, eax, 3
    R.emit(b"\x99")
    _mov_r_imm(R, "esi", HUD_LINE_PITCH[1])
    R.emit(b"\xF7\xFE")                                      # cdq ; mov esi, 200 ; idiv esi  (pas)
    R.emit(b"\x0F\xAF\x45" + _disp8(L_N))                    # imul eax, [ebp+L_N]
    R.emit(b"\x03\xC7")                                      # add eax, edi
    _st_local(R, "eax", L_RECT + 12)
    # Rect de référence mémorisé : le hook par frame le repose si le moteur déplace une couche
    _lea_local(R, "esi", L_RECT)
    R.emit(b"\xBF" + struct.pack("<I", hud["rect"]))  # mov edi, hud_rect
    R.emit(b"\xB9\x10\x00\x00\x00\xFC\xF3\xA4")       # mov ecx, 16 ; cld ; rep movsb
    for label_local in (L_FG, L_DIM):
        _lea_local(R, "eax", L_RECT)
        R.emit(b"\x50")                                      # push eax
        _ld_local(R, "ecx", label_local)
        R.call(VA_CGUILABEL_SETEXTENT)
    R.emit(b"\x5F\x5E\x5B\x89\xEC\x5D\xC2\x04\x00")          # pop edi ; pop esi ; pop ebx ; mov esp, ebp ; pop ebp ; ret 4
    return R.alloc_in(arena, "fn_hud_relayout")


def _apply_combat_log_hud(pe: PE32Image, arena: PatchArena, _build: Dict[str, object]) -> List[str]:
    pipe = _get_or_init_add_msg_pipeline(pe, arena)

    # État statique dans `.ovpatch` :
    #   hud_ring  : 5 slots * 128 o — char text (≤ 95 car. + "..."), byte [127] = parité
    #   hud_count : uint32 (0..5)   hud_seq : compteur d'événements (parité = seq & 1)
    #   hud_tick  : GetTickCount() du dernier message (0 = masqué)   hud_dirty : relayout requis
    hud = {
        "ring": arena.alloc_zero("hud_ring_5x128", 5 * HUD_SLOT_SIZE, align=16),
        "count": arena.alloc_zero("hud_event_count", 4, align=4),
        "seq": arena.alloc_zero("hud_event_seq", 4, align=4),
        "tick": arena.alloc_zero("hud_last_tick", 4, align=4),
        "dirty": arena.alloc_zero("hud_dirty", 4, align=4),
        # Tampons de travail : texte complet (1 passe de mise en page moteur), puis texte cyan / blanc
        "full": arena.alloc_zero("hud_text_full", 1024, align=16),
        "f": arena.alloc_zero("hud_text_fg", 1024, align=16),
        "d": arena.alloc_zero("hud_text_dim", 1024, align=16),
        "starts": arena.alloc_zero("hud_event_starts", 5 * 4, align=4),
        "rect": arena.alloc_zero("hud_rect_ref", 16, align=4),
        "rgb_fg": arena.alloc_bytes("hud_rgb_fg", struct.pack("<fff", *HUD_COLOR_FG), align=4),
        "rgb_dim": arena.alloc_bytes("hud_rgb_dim", struct.pack("<fff", *HUD_COLOR_DIM), align=4),
        # consts : [0]=1500.0f durée fade ms, [1]=1.00f alpha couche arrière (+0x709c),
        #          [2]=0.96f alpha cadre + texte avant (+0x71e4)
        "consts": arena.alloc_bytes("hud_fade_consts", struct.pack("<fff", 1500.0, 1.00, 0.96), align=4),
        "font": arena.alloc_bytes("hud_font_resref", b"ov_hudfont".ljust(16, b"\x00"), align=4),
        "decomp": arena.alloc_cstr("hud_decomp_pat", "d\xE9composition "),
    }
    relay_va = _build_hud_relayout(arena, hud)

    # 1) fn_update_hud_live(CSWGuiManager* pMgr, CExoString* pMsg) (__stdcall, ret 8)
    #    Filtre les lignes « Décomposition », insère l'événement dans le ring (parité = seq & 1),
    #    relance la mise en page, réaffiche les 2 couches et arme le timer de 8 s.
    L_PARITY, L_SLOT = -0x10, -0x14
    asm = X86Builder()
    asm.emit(b"\x55\x89\xE5\x83\xEC\x20")            # push ebp; mov ebp, esp; sub esp, 0x20
    asm.emit(b"\x53\x56\x57")                        # push ebx; push esi; push edi
    asm.emit(b"\x8B\x45\x08")                        # mov eax, [ebp+8]  (pMgr)
    asm.emit(b"\x85\xC0").je("done")
    asm.emit(b"\x8B\x98" + struct.pack("<I", OFF_GUIMGR_GUIINGAME))  # mov ebx, [eax+0x98] (pGuiInGame)
    asm.emit(b"\x85\xDB").je("done")
    asm.emit(b"\x8B\x75\x0C")                        # mov esi, [ebp+0xc] (CExoString* pMsg)
    asm.emit(b"\x85\xF6").je("done")
    asm.emit(b"\x8B\x36")                            # mov esi, [esi] (const char* s)
    asm.emit(b"\x85\xF6").je("done")

    # Filtre strictement toute ligne contenant "décomposition " (même si taggée [CRIT] !)
    asm.emit(b"\x56")
    asm.label("dc_hay")
    asm.emit(b"\x8A\x06")
    asm.emit(b"\x84\xC0").je("dc_not_found")
    asm.emit(b"\x56")
    asm.emit(b"\xBA" + struct.pack("<I", hud["decomp"]))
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
    asm.emit(b"\x5E")                                # restaure esi (const char* s)

    # Parité de l'événement (stable par événement : les lignes gardent leur couleur en défilant)
    _mov_r_mem(asm, "eax", hud["seq"])
    asm.emit(b"\x8B\xC8\x40")                        # mov ecx, eax ; inc eax
    _mov_mem_r(asm, hud["seq"], "eax")
    asm.emit(b"\x83\xE1\x01")                        # and ecx, 1
    _st_local(asm, "ecx", L_PARITY)

    # Insertion dans le ring de 5 événements (décalage des slots quand plein)
    _mov_r_mem(asm, "eax", hud["count"])
    asm.emit(b"\x83\xF8\x05").jb("no_shift")
    asm.emit(b"\x56")
    _mov_r_imm(asm, "edi", hud["ring"])
    _mov_r_imm(asm, "esi", hud["ring"] + HUD_SLOT_SIZE)
    asm.emit(b"\xB9\x80\x00\x00\x00\xFC\xF3\xA5")    # mov ecx, 128 ; cld ; rep movsd
    asm.emit(b"\x5E")
    asm.emit(b"\xB8\x04\x00\x00\x00").jmp("write_slot")
    asm.label("no_shift")
    asm.emit(b"\x8D\x48\x01")
    asm.emit(b"\x89\x0D" + struct.pack("<I", hud["count"]))
    asm.label("write_slot")
    asm.emit(b"\xC1\xE0\x07")                        # shl eax, 7
    asm.emit(b"\x8D\xB8" + struct.pack("<I", hud["ring"]))  # lea edi, [eax + ring]
    _st_local(asm, "edi", L_SLOT)
    asm.emit(b"\xB9" + struct.pack("<I", HUD_MAX_EVENT_CHARS))
    asm.label("copy_line")
    asm.emit(b"\x8A\x06")
    asm.emit(b"\x84\xC0").je("copy_line_end")
    asm.emit(b"\x88\x07\x46\x47")
    asm.emit(b"\x49").jne("copy_line")
    asm.emit(b"\xC7\x07\x2E\x2E\x2E\x00").jmp("copy_done")
    asm.label("copy_line_end")
    asm.emit(b"\xC6\x07\x00")
    asm.label("copy_done")
    _ld_local(asm, "eax", L_SLOT)
    _ld_local(asm, "ecx", L_PARITY)
    asm.emit(b"\x88\x48" + bytes([HUD_PARITY_OFFSET]))  # mov [eax+127], cl
    asm.emit(b"\x53")                                # push ebx (pInGame)
    asm.call(relay_va)                               # hud_relayout (stdcall, ret 4)

    # Rend visibles les 2 couches et remet leurs alphas
    for ctrl_off, alpha_off in ((OFF_INGAME_CMBTMSGBG, 4), (OFF_INGAME_CMBTACTIVE, 8)):
        asm.emit(b"\x83\x8B" + struct.pack("<I", ctrl_off + OFF_CTRL_FLAGS) + b"\x02")
        asm.emit(b"\xFF\x35" + struct.pack("<I", hud["consts"] + alpha_off))
        asm.emit(b"\x8D\x8B" + struct.pack("<I", ctrl_off))
        asm.call(VA_CGUILABEL_SETALPHA)

    # Enregistre GetTickCount() pour le timer de 8 s
    asm.call_iat(IAT_GET_TICK_COUNT)
    asm.emit(b"\x85\xC0").jne("store_tick")
    asm.emit(b"\x40")
    asm.label("store_tick")
    asm.emit(b"\xA3" + struct.pack("<I", hud["tick"]))
    asm.label("done")
    asm.emit(b"\x5F\x5E\x5B")
    asm.emit(b"\x89\xEC\x5D\xC2\x08\x00")            # mov esp, ebp ; pop ebp ; ret 8
    fn_va = asm.alloc_in(arena, "fn_update_hud_live")
    pe.write_va(pipe["slots_va"] + 8, struct.pack("<I", fn_va))

    # 2) Hook par frame sur CSWGuiInGame::Update (0x0074C320) :
    #    relayout si demandé, puis visible 0-8 s, fade-out 8-9,5 s, masqué au-delà (et forcé tant que
    #    hud_tick == 0 : le moteur peut réafficher +0x709c / +0x71e4 de lui-même).
    fasm = X86Builder()
    fasm.emit(b"\x60\x9C")                           # pushad ; pushfd
    fasm.emit(b"\x89\xCB")                           # mov ebx, ecx
    _mov_r_mem(fasm, "eax", hud["dirty"])
    fasm.emit(b"\x85\xC0").je("no_relayout")
    fasm.emit(b"\x53")                               # push ebx
    fasm.call(relay_va)
    fasm.label("no_relayout")
    _mov_r_mem(fasm, "eax", hud["tick"])
    fasm.emit(b"\x85\xC0").je("hide_box")
    fasm.emit(b"\x89\xC6")                           # mov esi, eax
    fasm.call_iat(IAT_GET_TICK_COUNT)
    fasm.emit(b"\x29\xF0")                           # sub eax, esi
    fasm.emit(b"\x3D" + struct.pack("<I", 8000)).jb("keep_visible")
    fasm.emit(b"\x3D" + struct.pack("<I", 9500)).jae("hide_box")

    fasm.emit(b"\xBA" + struct.pack("<I", 9500))
    fasm.emit(b"\x29\xC2\x52")                       # sub edx, eax ; push edx
    fasm.emit(b"\xDB\x04\x24")                       # fild dword [esp]
    fasm.emit(b"\xD8\x35" + struct.pack("<I", hud["consts"] + 0))  # fdiv 1500.0
    fasm.emit(b"\xD9\x1C\x24\x5F")                   # fstp dword [esp] ; pop edi
    for ctrl_off, alpha_off in (
        (OFF_INGAME_CMBTMSGBG, 4),
        (OFF_INGAME_CMBTACTIVE, 8),
    ):
        fasm.emit(b"\x57\xD9\x04\x24")               # push edi ; fld dword [esp]
        fasm.emit(b"\xD8\x0D" + struct.pack("<I", hud["consts"] + alpha_off))
        fasm.emit(b"\xD9\x1C\x24")
        fasm.emit(b"\x83\x8B" + struct.pack("<I", ctrl_off + OFF_CTRL_FLAGS) + b"\x02")  # visible
        fasm.emit(b"\x8D\x8B" + struct.pack("<I", ctrl_off))
        fasm.call(VA_CGUILABEL_SETALPHA)
    fasm.jmp("guard")

    fasm.label("keep_visible")
    for ctrl_off in (OFF_INGAME_CMBTMSGBG, OFF_INGAME_CMBTACTIVE):
        fasm.emit(b"\x83\x8B" + struct.pack("<I", ctrl_off + OFF_CTRL_FLAGS) + b"\x02")
    fasm.jmp("guard")

    # Garde-fou : si le moteur a déplacé/redimensionné une couche, repose le Rect de référence
    fasm.label("guard")
    for ctrl_off in (OFF_INGAME_CMBTMSGBG, OFF_INGAME_CMBTACTIVE):
        fasm.emit(b"\x8D\xB3" + struct.pack("<I", ctrl_off + 4))              # lea esi, [ebx+ctrl+4]
        _mov_r_imm(fasm, "edi", hud["rect"])
        fasm.emit(b"\xB9\x04\x00\x00\x00\xFC\xF3\xA7")                        # mov ecx, 4 ; cld ; rep cmpsd
        fasm.emit(b"\x85\xC9").je(f"guard_ok_{ctrl_off:x}")                  # ecx == 0 : identiques
        fasm.push_imm32(hud["rect"])
        fasm.emit(b"\x8D\x8B" + struct.pack("<I", ctrl_off))
        fasm.call(VA_CGUILABEL_SETEXTENT)
        fasm.label(f"guard_ok_{ctrl_off:x}")
    fasm.jmp("fade_ret")

    fasm.label("hide_box")
    for ctrl_off in (OFF_INGAME_CMBTMSGBG, OFF_INGAME_CMBTACTIVE):
        fasm.emit(b"\x83\xA3" + struct.pack("<I", ctrl_off + OFF_CTRL_FLAGS) + b"\xFD")
    _mov_mem_imm(fasm, hud["tick"], 0)
    _mov_mem_imm(fasm, hud["dirty"], 0)             # masqué : pas de relayout à relancer

    fasm.label("fade_ret")
    fasm.emit(b"\x9D\x61")                           # popfd ; popad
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
        f"Mini-journal HUD 2 couches (cadre+cyan +0x71e4, blanc sombre +0x709c, alignement haut, "
        f"hauteur ajustée au nombre de lignes, fade-out 8 s) @ 0x{fn_va:08x} / relayout 0x{relay_va:08x} / 0x{fade_va:08x}."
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
            description=(
                "Affiche les 5 derniers événements du journal de combat sous la minimap "
                "(alternance cyan / blanc sombre par événement, cadre ajusté au texte, fade-out 8 s)."
            ),
            target_builds=["steam_aspyr_1_0_2"],
            apply_fn=_apply_combat_log_hud,
        ),
    ]
    for s in specs:
        register_patch(s)
