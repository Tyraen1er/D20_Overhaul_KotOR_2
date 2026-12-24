"""Test par émulation (Unicorn) des stubs `combat_log_hud` générés par combat_log_patches.py.

Valide la logique x86 des stubs sans lancer le jeu : image patchée construite en mémoire sur une
copie de `swkotor2.exe.orig`, faux `CSWGuiInGame` / labels / sprite de texte, fonctions moteur
remplacées par des crochets Python, et une reproduction de la mise en page texte d'Odyssey
(`0x47AF30`, voir `../documentation/odyssey_text_layout.md`). Les événements proviennent des
vraies lignes de `combat_log.txt`, complétées si nécessaire par des événements de test.

Usage :
    python emu_hud_test.py            (une dizaine de secondes)

Dépendances hors stdlib : `unicorn` (en plus de `capstone` déjà dans le `.venv`). Si elles ne sont
pas dans l'interpréteur, mettre dans `K2_PYLIBS` un dossier issu de `pip install --target <dossier> unicorn`.
"""

from __future__ import annotations

import argparse
import os
import random
import struct
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if os.environ.get("K2_PYLIBS"):
    sys.path.insert(0, os.environ["K2_PYLIBS"])

try:
    import capstone  # noqa: F401  (utilisé par k2_injector.selftest)
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_MEM_UNMAPPED, UC_MODE_32, Uc, UcError
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP
except ImportError as exc:  # pragma: no cover
    print(f"Dépendance manquante : {exc}. Installer `unicorn` (pip) ou définir K2_PYLIBS.", file=sys.stderr)
    raise SystemExit(2)

import k2_injector as K  # noqa: E402
import combat_log_patches as C  # noqa: E402

C.register_all_combat_log_patches()

ORIG = K.DEFAULT_EXE.with_name(K.DEFAULT_EXE.name + ".orig")
FONT = K.DEFAULT_EXE.parent / "Override" / "ov_hudfontb.tpc"
LOG = K.DEFAULT_EXE.parent / "combat_log.txt"
SCALE = 1.414  # échelle texte mesurée à 2560x1600 (cf. documentation)
RENDER_VTABLE = 0x009876B4  # vtable réel de l'objet de rendu embarqué (label+0xD8) : adresse NON mappée ici,
                           # pour qu'un `[[label+0xD8]+…]` par erreur fasse une faute de lecture


# ------------------------------------------------------------------ mise en page moteur
def load_font_widths() -> List[float]:
    d = FONT.read_bytes()
    i = d.find(b"numchars")
    txt = d[i:].decode("latin-1")
    a, b = txt.index("upperleftcoords"), txt.index("lowerrightcoords")
    ul = [tuple(map(float, l.split())) for l in txt[a:b].split("\n")[1:] if l.strip()]
    lr = [tuple(map(float, l.split())) for l in txt[b:].split("\n")[1:] if l.strip()]
    return [(lr[c][0] - ul[c][0]) * 256.0 for c in range(256)]


W: List[float] = []


def cw(c: int) -> float:
    return (W[c] + 0.25) * SCALE


def engine_layout(text: str, maxw: float) -> List[int]:
    """Reproduction simplifiée de `0x47AF30` : longueurs des lignes mises en page."""
    if maxw <= 0:
        return []
    lens: List[int] = []
    p, n = 0, len(text)
    while p < n:
        while p < n and text[p] == "\n":
            p += 1
            lens.append(0)
        if p >= n:
            break
        line_start = p
        cur = cw(ord(text[p]))
        last_brk: Optional[int] = None
        while cur < maxw:
            c = text[p]
            if c == " " or (c == "-" and p > 0 and p + 1 < n and text[p - 1].isalnum() and text[p + 1].isalnum()):
                last_brk = p
            p += 1
            if p >= n or text[p] == "\n":
                break
            cur += cw(ord(text[p]))
            if text[p] == " ":
                last_brk = p
        if p >= n or text[p] == "\n":
            lens.append(p - line_start)
            if p < n:
                p += 1
            continue
        if last_brk is None:
            if p == line_start:
                p += 1
            lens.append(-(p - line_start))
            continue
        lens.append(last_brk - line_start if text[last_brk] == " " else last_brk - line_start + 1)
        p = last_brk + 1
    return lens


# ------------------------------------------------------------------ référence Python du stub
def trunc(t: str) -> str:
    return t if len(t) <= C.HUD_MAX_EVENT_CHARS else t[: C.HUD_MAX_EVENT_CHARS] + "..."


def reference(events: List[str], parities: List[int], maxw: float, sprite_ok: bool) -> Tuple[str, str, int, int]:
    """Ce que le stub doit produire : (texte cyan, texte blanc, N lignes, dirty)."""
    if not sprite_ok:
        f = "\n".join(e if p == 0 else "" for e, p in zip(events, parities))
        d = "\n".join(e if p == 1 else "" for e, p in zip(events, parities))
        return f, d, len(events), 1
    full = "\n".join(events)
    lens = engine_layout(full, maxw)
    starts, off = [], 0
    for e in events:
        starts.append(off)
        off += len(e) + 1
    fl: List[str] = []
    dl: List[str] = []
    pos, ev = 0, 0
    for ln in lens:
        if ln < 0:
            ln = -ln
        while ev + 1 < len(events) and starts[ev + 1] <= pos:
            ev += 1
        (fl if parities[ev] == 0 else dl).append(full[pos: pos + ln])
        (dl if parities[ev] == 0 else fl).append("")
        pos += ln
        if pos < len(full) and full[pos] in "\n ":
            pos += 1
    return "\n".join(fl), "\n".join(dl), len(lens), 0


# ------------------------------------------------------------------ monde émulé
PAGE = 0x1000
P_INGAME = 0x00300000
FG = P_INGAME + C.OFF_INGAME_CMBTACTIVE
DIM = P_INGAME + C.OFF_INGAME_CMBTMSGBG
SPRITE = 0x00310100          # champ direct [FG + OFF_TEXT_SPRITE] (objet de rendu embarqué en +0xD8)
LENS = 0x00310200
VANILLA_SPRITE_WIDTH = 1261  # largeur du bandeau vanilla (avant le premier rendu avec notre cadre)
P_MGR = 0x00310800
MSG = 0x00310900
MSGSTR = 0x00310A00
FAKE_TICK = 0x00320000
STACK_BASE, STACK_SIZE = 0x00100000, 0x00100000

ENGINE = {
    C.VA_CEXOSTRING_CTOR_CSTR: ("ctor", 4),
    C.VA_CEXOSTRING_DTOR: ("dtor", 0),
    C.VA_CGUITEXT_SETFONT: ("setfont", 4),
    C.VA_CGUITEXT_SETALIGN: ("setalign", 4),
    C.VA_CGUITEXT_SETTEXT: ("settext", 4),
    C.VA_CGUITEXT_SETCOLOR: ("setcolor", 4),
    C.VA_CGUILABEL_SETEXTENT: ("setextent", 4),
    C.VA_CGUILABEL_SETALPHA: ("setalpha", 4),
}
FRAME_RETURN = C.VA_GUIINGAME_FRAME + 9   # le stub de frame saute ici après le prologue d'origine


class World:
    def __init__(self, sprite_ok: bool = True, width: int = 645, rendered: bool = True) -> None:
        """`rendered` : le label a déjà été rendu avec notre largeur (sinon le sprite garde la
        largeur du bandeau vanilla jusqu'à la première frame)."""
        pe = K.PE32Image.from_file(ORIG)
        build = K.KNOWN_BUILDS[K.sha256_bytes(pe.data)]
        sec = pe.add_section(".ovpatch", size=0x4000, characteristics=K.SEC_CHAR_RWX)
        arena = K.PatchArena(pe, sec)
        for pid in K.COMBAT_LOG_ALL_IDS:
            K.PATCH_REGISTRY[pid].apply_fn(pe, arena, build)
        self.allocs: Dict[str, Tuple[int, int]] = {label: (va, sz) for label, va, sz in arena.allocations}
        uc = self.uc = Uc(UC_ARCH_X86, UC_MODE_32)
        base = arena.base_va
        uc.mem_map(base, K.align_up(sec.raw_size, PAGE))
        uc.mem_write(base, pe.read_va(base, sec.raw_size))
        uc.mem_map(STACK_BASE, STACK_SIZE)
        uc.mem_map(P_INGAME, 0x20000)
        mapped = set()
        for page in (0x986000, C.VA_GUIINGAME_FRAME & ~(PAGE - 1), FAKE_TICK):
            uc.mem_map(page, PAGE)
            mapped.add(page)
        uc.mem_write(FAKE_TICK, b"\xC3")                       # GetTickCount factice
        uc.mem_write(C.IAT_GET_TICK_COUNT, struct.pack("<I", FAKE_TICK))
        for va, (_, n) in ENGINE.items():
            page = va & ~(PAGE - 1)
            if page not in mapped:
                uc.mem_map(page, PAGE)
                mapped.add(page)
            uc.mem_write(va, b"\xC3" if n == 0 else b"\xC2" + struct.pack("<H", n))
            uc.hook_add(UC_HOOK_CODE, self._on_code, begin=va, end=va)
        uc.hook_add(UC_HOOK_CODE, self._on_code, begin=FAKE_TICK, end=FAKE_TICK)
        uc.hook_add(UC_HOOK_CODE, self._on_code, begin=FRAME_RETURN, end=FRAME_RETURN)
        self.fault = None

        def _unmapped(uc_, access, address, size, value, ud):
            self.fault = (hex(address), size, hex(uc_.reg_read(UC_X86_REG_EIP)))
            return False

        uc.hook_add(UC_HOOK_MEM_UNMAPPED, _unmapped)
        self.tick = 1_000_000
        self.calls: list = []
        self.sprite_ok = sprite_ok
        self.bad_layout: Optional[List[int]] = None   # mise en page forcée (test des bornes)
        self.width = width
        self._w32(P_INGAME + 0x0C, 2560)
        self._w32(P_INGAME + 0x10, 1600)
        for k, v in enumerate((10, 10, 300, 360)):             # Rect de LBL_MAPBORDER
            self._w32(P_INGAME + C.OFF_INGAME_MAPBORDER + 4 + 4 * k, v)
        self._w32(FG + 0xD8, RENDER_VTABLE)         # objet de rendu embarqué : son vtable, pas un pointeur
        self._w32(FG + C.OFF_TEXT_SPRITE, SPRITE if sprite_ok else 0)
        self._w32(SPRITE + C.OFF_SPRITE_LENS, LENS)
        self._w32(SPRITE + C.OFF_SPRITE_COUNT, 0)
        self._w32(SPRITE + C.OFF_SPRITE_WIDTH, width if rendered else VANILLA_SPRITE_WIDTH)
        self._w32(P_MGR + C.OFF_GUIMGR_GUIINGAME, P_INGAME)
        self._w32(MSG, MSGSTR)

    def _w32(self, a: int, v: int) -> None:
        self.uc.mem_write(a, struct.pack("<I", v & 0xFFFFFFFF))

    def _r32(self, a: int) -> int:
        return struct.unpack("<I", self.uc.mem_read(a, 4))[0]

    def _cstr(self, a: int, maxlen: int = 4096) -> str:
        return bytes(self.uc.mem_read(a, maxlen)).split(b"\x00")[0].decode("cp1252", "replace")

    def _on_code(self, uc, address, size, ud) -> None:
        esp = uc.reg_read(UC_X86_REG_ESP)
        if address == FAKE_TICK:
            uc.reg_write(UC_X86_REG_EAX, self.tick)
            return
        if address == FRAME_RETURN:
            uc.emu_stop()
            return
        name, _ = ENGINE[address]
        ecx = uc.reg_read(UC_X86_REG_ECX)
        a0 = self._r32(esp + 4)
        if name == "ctor":
            uc.mem_write(ecx, struct.pack("<II", a0, len(self._cstr(a0))))
        elif name == "settext":
            s = self._cstr(self._r32(a0))
            label = ecx - C.OFF_LABEL_TEXT
            self.calls.append(("settext", label, s))
            if label == FG and self._r32(FG + C.OFF_TEXT_SPRITE) == SPRITE:
                # le moteur recalcule la mise en page du sprite de façon synchrone, avec SA largeur
                lens = self.bad_layout
                if lens is None:
                    lens = engine_layout(s, self._r32(SPRITE + C.OFF_SPRITE_WIDTH) - 4)
                assert 4 * len(lens) <= 400, "plus de 100 lignes"
                uc.mem_write(LENS, b"".join(struct.pack("<i", v) for v in lens))
                self._w32(SPRITE + C.OFF_SPRITE_COUNT, len(lens))
        elif name == "setextent":
            rect = bytes(uc.mem_read(a0, 16))
            uc.mem_write(ecx + 4, rect)
            self.calls.append(("setextent", ecx, struct.unpack("<iiii", rect)))
        elif name == "setalpha":
            self.calls.append(("setalpha", ecx, round(struct.unpack("<f", uc.mem_read(esp + 4, 4))[0], 3)))
        elif name == "setalign":
            self.calls.append(("setalign", ecx - C.OFF_LABEL_TEXT, a0))
        elif name == "setfont":
            self.calls.append(("setfont", ecx - C.OFF_LABEL_TEXT))
        elif name == "setcolor":
            rgb = struct.unpack("<fff", uc.mem_read(a0, 12))
            self.calls.append(("setcolor", ecx - C.OFF_LABEL_TEXT, tuple(round(v, 2) for v in rgb)))

    def call(self, va: int, args: Tuple[int, ...] = (), ecx: Optional[int] = None,
             count: int = 200000, check_stack: bool = True) -> Optional[str]:
        uc = self.uc
        esp = STACK_BASE + STACK_SIZE - 0x1000
        # Empoisonne la pile sous esp : toute lecture d'une locale non initialisée tombe sur un
        # pointeur non mappé (au lieu d'un zéro trompeur sur une pile vierge).
        uc.mem_write(esp - 0x800, b" stack-garbage-" * 64)
        uc.mem_write(esp, struct.pack("<I", 0xDEADBEEF))
        for i, a in enumerate(args):
            uc.mem_write(esp + 4 + 4 * i, struct.pack("<I", a & 0xFFFFFFFF))
        uc.reg_write(UC_X86_REG_ESP, esp)
        if ecx is not None:
            uc.reg_write(UC_X86_REG_ECX, ecx)
        self.fault = None
        try:
            uc.emu_start(va, 0xDEADBEEF, count=count)
        except UcError as e:
            return f"ERREUR {e} eip=0x{uc.reg_read(UC_X86_REG_EIP):08x} fault={self.fault}"
        if check_stack and uc.reg_read(UC_X86_REG_ESP) != esp + 4 + 4 * len(args):
            return f"PILE déséquilibrée esp=0x{uc.reg_read(UC_X86_REG_ESP):08x}"
        return None

    def message(self, text: str) -> Optional[str]:
        data = text.encode("cp1252", "replace") + b"\x00"
        self.uc.mem_write(MSGSTR, data)
        self._w32(MSG + 4, len(data) - 1)
        self.calls.clear()
        return self.call(self.allocs["fn_update_hud_live"][0], (P_MGR, MSG))

    def frame(self) -> Optional[str]:
        """Une frame : hook Update, puis « rendu » du label avant (recrée le sprite avec le Rect courant)."""
        self.calls.clear()
        err = self.call(self.allocs["stub_hud_fade_tick"][0], (), ecx=P_INGAME,
                        count=2_000_000, check_stack=False)
        if err is None and self.flags(FG) & 2:
            self._w32(FG + C.OFF_TEXT_SPRITE, SPRITE)
            self._w32(SPRITE + C.OFF_SPRITE_WIDTH, self._r32(FG + 0xC))   # largeur du Rect du label
        return err

    def flags(self, label: int) -> int:
        return self._r32(label + C.OFF_CTRL_FLAGS)

    def state(self) -> Dict[str, int]:
        return {k: self._r32(self.allocs[k][0]) for k in ("hud_event_count", "hud_event_seq", "hud_last_tick", "hud_dirty")}

    def extents(self) -> list:
        return [c[2] for c in self.calls if c[0] == "setextent"]

    def labels_settext(self, label: int) -> List[str]:
        return [c[2] for c in self.calls if c[0] == "settext" and c[1] == label]

    def cstr_at(self, key: str) -> str:
        return self._cstr(self.allocs[key][0])

    def data(self, key: str) -> bytes:
        va, sz = self.allocs[key]
        return bytes(self.uc.mem_read(va, sz))


FAILS: List[str] = []


def check(cond: bool, msg: str) -> bool:
    if not cond:
        FAILS.append(msg)
        print("   ÉCHEC :", msg)
    return cond


def expect_layout(w: World, events: List[str], parities: List[int], sprite_ok: bool, tag: str,
                  maxw: int = 645 - 4) -> int:
    ref = reference(events, parities, maxw, sprite_ok)
    f, d = w.cstr_at("hud_text_fg"), w.cstr_at("hud_text_dim")
    check(f == ref[0], f"{tag}: texte cyan != référence\n   obtenu  {f!r}\n   attendu {ref[0]!r}")
    check(d == ref[1], f"{tag}: texte blanc != référence\n   obtenu  {d!r}\n   attendu {ref[1]!r}")
    n = ref[2]
    ext = w.extents()
    check(len(ext) == 2 and ext[0] == ext[1], f"{tag}: 2 SetExtent identiques attendus : {ext}")
    if len(ext) == 2 and ext[0] == ext[1]:
        check(ext[0] == (20, 326, 645, n * 24 + 16), f"{tag} rect {ext[0]} attendu (20, 326, 645, {n * 24 + 16})")
    check(w.state()["hud_dirty"] == ref[3], f"{tag}: dirty {w.state()['hud_dirty']} attendu {ref[3]}")
    fl, dl = f.split("\n"), d.split("\n")
    for a, b in zip(fl, dl):
        check((a == "") != (b == ""), f"{tag}: ligne dans les 2 couches ou dans aucune : {a!r} / {b!r}")
    check(abs(len(fl) - len(dl)) <= 1, f"{tag}: nb lignes cyan {len(fl)} vs blanc {len(dl)}")
    return n


def load_log_lines() -> List[str]:
    if not LOG.exists():
        return []
    log = LOG.read_bytes().decode("cp1252", "replace")
    return [trunc(l[11:]) for l in log.splitlines() if l.startswith("[") and "composition " not in l]


def section1(lines: List[str]) -> World:
    print("== 1. Premier message sans sprite (repli) puis relayout par frame ==")
    w = World(sprite_ok=False)
    err = w.message(lines[0])
    check(err is None, f"message 1 : {err}")
    expect_layout(w, [lines[0]], [0], sprite_ok=False, tag="msg1/repli")
    st = w.state()
    check(st["hud_event_count"] == 1 and st["hud_event_seq"] == 1 and st["hud_last_tick"] == w.tick, f"état après msg1 : {st}")
    check(w.flags(FG) & 2 and w.flags(DIM) & 2, "les 2 couches doivent être visibles")
    check(w.labels_settext(FG) == [lines[0], lines[0]], f"SetText fg attendus [FULL, F] : {w.labels_settext(FG)}")
    check(w.labels_settext(DIM) == [""], f"SetText dim attendus [''] : {w.labels_settext(DIM)}")
    check(any(c[0] == "setcolor" and c[1] == FG and c[2] == tuple(round(v, 2) for v in C.HUD_COLOR_FG) for c in w.calls), "couleur cyan sur la couche avant")
    check(any(c[0] == "setcolor" and c[1] == DIM and c[2] == (1.0, 1.0, 1.0) for c in w.calls), "couleur blanche sur la couche arrière")
    check(sorted((c[1], c[2]) for c in w.calls if c[0] == "setalign") == [(DIM, 0x09), (FG, 0x09)], "alignement HAUT|GAUCHE sur les 2 couches")
    # frame 1 : dirty -> relayout, mais le sprite n'existe pas encore (label jamais rendu) -> repli ;
    #            puis le « rendu » crée le sprite avec la largeur de notre cadre
    err = w.frame()
    check(err is None, f"frame 1 : {err}")
    check(w.state()["hud_dirty"] == 1 and w.labels_settext(FG) == [lines[0], lines[0]], "frame 1 : repli tant que le sprite n'existe pas")
    check(w.flags(FG) & 2 and w.flags(DIM) & 2, "visible après frame keep_visible")
    check(w._r32(FG + C.OFF_TEXT_SPRITE) == SPRITE and w._r32(SPRITE + C.OFF_SPRITE_WIDTH) == 645, "rendu : sprite créé avec notre largeur")
    # frame 2 : relayout avec la vraie mise en page
    err = w.frame()
    check(err is None, f"frame 2 : {err}")
    expect_layout(w, [lines[0]], [0], sprite_ok=True, tag="frame2/relayout")
    check(w.state()["hud_dirty"] == 0, "frame 2 : dirty remis à 0")
    w.calls.clear()
    check(w.frame() is None and not w.labels_settext(FG), "frame 3 : plus de relayout si dirty == 0")
    return w


def section1b(lines: List[str]) -> None:
    print("== 1b. Sprite vanilla déjà présent (bandeau du haut, largeur 1261) ==")
    w = World(sprite_ok=True, rendered=False)
    err = w.message(lines[5])
    check(err is None, f"1b message : {err}")
    expect_layout(w, [lines[5]], [0], sprite_ok=False, tag="1b/msg1")   # repli : largeur périmée
    check(w.state()["hud_dirty"] == 1, "1b : dirty posé (largeur du sprite != cadre)")
    err = w.frame()
    check(err is None, f"1b frame 1 : {err}")
    check(w.state()["hud_dirty"] == 1 and w._r32(SPRITE + C.OFF_SPRITE_WIDTH) == 645, "1b : frame 1 repli, puis rendu avec notre largeur")
    err = w.frame()
    check(err is None, f"1b frame 2 : {err}")
    expect_layout(w, [lines[5]], [0], sprite_ok=True, tag="1b/frame2")
    check(w.state()["hud_dirty"] == 0, "1b : dirty remis à 0")
    # tolérance : le Rect du sprite (intersection) peut être un peu plus étroit que le cadre
    w._w32(SPRITE + C.OFF_SPRITE_WIDTH, 645 - 4)
    evs, pars = [lines[5]], [0]
    par = w.state()["hud_event_seq"] & 1
    evs, pars = evs + [lines[6]], pars + [par]
    err = w.message(lines[6])
    check(err is None, f"1b message 2 : {err}")
    expect_layout(w, evs, pars, sprite_ok=True, tag="1b/largeur-4", maxw=645 - 4 - 4)
    w._w32(SPRITE + C.OFF_SPRITE_WIDTH, 1261)
    par = w.state()["hud_event_seq"] & 1
    err = w.message(lines[7])
    check(err is None and w.state()["hud_dirty"] == 1, "1b : largeur périmée => repli + dirty")

    print("== 1c. Mise en page incohérente (lens périmé) : le balayage reste borné à FULL ==")
    w = World(sprite_ok=True, rendered=False)
    check(w.message(lines[5]) is None and w.frame() is None and w.frame() is None, "1c : mise en route")
    check(w.state()["hud_dirty"] == 0, "1c : relayout nominal avant l'anomalie")
    w.bad_layout = [5000] * 60            # 60 « lignes » de 5000 caractères
    evs, pars = [lines[5]], [0]
    for i in range(3):
        par = w.state()["hud_event_seq"] & 1
        evs = (evs + [lines[6 + i]])[-5:]
        pars = (pars + [par])[-5:]
        err = w.message(lines[6 + i])
        check(err is None, f"1c message {i} : {err}")
    full = w.cstr_at("hud_text_full")
    f, d = w.cstr_at("hud_text_fg"), w.cstr_at("hud_text_dim")
    check(len(f) + len(d) <= len(full) + 2 * 60 + 2 and set(f) <= set(full) | {"\n"} and set(d) <= set(full) | {"\n"},
          f"1c : F/D bornés à FULL (tailles {len(f)}, {len(d)}, FULL {len(full)})")
    for name in ("hud_text_full", "hud_text_fg", "hud_text_dim"):
        va, _ = w.allocs[name]
        check(set(bytes(w.uc.mem_read(va + 1000, 24))) <= {0}, f"1c : tampon {name} débordé")
    rect_va, _ = w.allocs["hud_rect_ref"]
    data = struct.pack("<fff", *C.HUD_COLOR_FG) + struct.pack("<fff", *C.HUD_COLOR_DIM) + struct.pack("<fff", 1500.0, 1.00, 0.96)
    check(bytes(w.uc.mem_read(rect_va + 16, 36)) == data, "1c : données intactes après les tampons")


def section2(w: World, lines: List[str]) -> None:
    print("== 2. 8 messages avec sprite (alternance, débordement du ring) ==")
    evs, pars = [lines[0]], [0]
    for i in range(8):
        par = w.state()["hud_event_seq"] & 1
        evs = (evs + [lines[i + 1]])[-5:]
        pars = (pars + [par])[-5:]
        err = w.message(lines[i + 1])
        check(err is None, f"message {i + 2} : {err}")
        expect_layout(w, evs, pars, sprite_ok=True, tag=f"msg{i + 2}")
        check(w.labels_settext(FG) == ["\n".join(evs), w.cstr_at("hud_text_fg")], f"msg{i + 2}: SetText fg = [FULL, F]")
        check(w.flags(DIM) & 2, f"msg{i + 2}: couche arrière visible")


def section3() -> World:
    print("== 3. Événements longs (troncature 95 + '...'), lignes courtes, ligne filtrée ==")
    w = World(sprite_ok=True)
    texts = [
        "[RATÉ] Droïde excavateur T1 rate son attaque contre Ilmiane. Miss : 2 contre une défense de 15 : 0 points de dégâts.",
        "x",
        "Ilmiane réussit son attaque contre Droïde mineur T1. HIT : 16 contre une défense de 9 : 9 points de dégâts.",
        "Décomposition de l'attaque : Main directrice 16 = jet de 2",   # filtrée
        "[KILL] " + "Très longue ligne " * 12,
        "encore",
        "[SAUV.] IlmianeJet de Vigueur  : succès ! 26  (jet de 20 + base : 6) contre un DD de 10",
        "Droïde de maintenance T1 utilise Bouclier de Droïde de Péragus.",
    ]
    evs: List[str] = []
    pars: List[int] = []
    for i, t in enumerate(texts):
        w.calls.clear()
        par = w.state()["hud_event_seq"] & 1
        before = w.state()["hud_event_count"]
        err = w.message(t)
        check(err is None, f"long {i} : {err}")
        if "Décomposition" in t:
            check(w.state()["hud_event_count"] == before, f"long {i}: ligne décomposition filtrée")
            check(not w.calls, f"long {i}: aucun appel moteur pour une ligne filtrée")
            continue
        evs = (evs + [trunc(t)])[-5:]
        pars = (pars + [par])[-5:]
        expect_layout(w, evs, pars, sprite_ok=True, tag=f"long{i}")
    check(b"..." in w.data("hud_ring_5x128"), "troncature '...' présente dans le ring")
    return w


def section4(w: World) -> None:
    print("== 4. Canaris : rien n'est écrit au-delà des tampons ==")
    for name in ("hud_text_full", "hud_text_fg", "hud_text_dim"):
        va, _ = w.allocs[name]
        tail = bytes(w.uc.mem_read(va + 1000, 24))
        check(set(tail) <= {0}, f"tampon {name} : octets non nuls près de la fin : {tail.hex()}")
    rect_va, _ = w.allocs["hud_rect_ref"]
    data = struct.pack("<fff", *C.HUD_COLOR_FG) + struct.pack("<fff", *C.HUD_COLOR_DIM) + struct.pack("<fff", 1500.0, 1.00, 0.96)
    check(bytes(w.uc.mem_read(rect_va + 16, 36)) == data, "données (couleurs, consts) intactes après hud_rect_ref")
    check(bytes(w.uc.mem_read(rect_va, 16)) == struct.pack("<iiii", *w.extents()[0]), "hud_rect_ref = dernier Rect posé")


def section5(lines: List[str]) -> None:
    print("== 5. Fondu / masquage ==")
    w = World(sprite_ok=True)
    check(w.message(lines[0]) is None, "fondu : message")
    t0 = w.state()["hud_last_tick"]
    for delta, visible in ((0, True), (7999, True), (8100, True), (9400, True), (9600, False)):
        w.tick = t0 + delta
        w.calls.clear()
        w._w32(FG + C.OFF_CTRL_FLAGS, w.flags(FG) & ~2)      # le moteur cache les contrôles (menu, fin de combat)
        w._w32(DIM + C.OFF_CTRL_FLAGS, w.flags(DIM) & ~2)
        err = w.frame()
        check(err is None, f"frame delta {delta} : {err}")
        ok = (w.flags(FG) & 2 == 2) and (w.flags(DIM) & 2 == 2)
        check(ok == visible, f"delta {delta}: visibilité {ok} attendue {visible}")
        alphas = sorted(c[2] for c in w.calls if c[0] == "setalpha")
        if 8000 <= delta < 9500:
            check(len(alphas) == 2 and 0 < alphas[0] <= 1.0, f"delta {delta}: alphas du fondu {alphas}")
        else:
            check(not alphas, f"delta {delta}: pas de SetAlpha hors fondu : {alphas}")
    check(w.state()["hud_last_tick"] == 0, "tick remis à 0 après masquage")
    w.calls.clear()
    w._w32(FG + C.OFF_CTRL_FLAGS, 2)       # le moteur ré-affiche +0x71e4 (0x752E10)
    check(w.frame() is None and not (w.flags(FG) & 2), "tick==0 : le cadre reste masqué même si le moteur le ré-affiche")

    print("== 5b. Garde-fou : le moteur déplace la couche arrière entre deux frames ==")
    check(w.message(lines[3]) is None, "garde : message")
    ref_rect = w.extents()[0]
    w.uc.mem_write(DIM + 4, struct.pack("<iiii", 100, 3, 400, 30))   # bandeau vanilla fictif
    w.calls.clear()
    err = w.frame()
    check(err is None, f"garde : frame : {err}")
    ext = [(c[1], c[2]) for c in w.calls if c[0] == "setextent"]
    check(ext == [(DIM, ref_rect)], f"garde: SetExtent attendu uniquement sur DIM avec {ref_rect} : {ext}")
    check(bytes(w.uc.mem_read(DIM + 4, 16)) == struct.pack("<iiii", *ref_rect), "garde: rect de DIM restauré")
    w.calls.clear()
    check(w.frame() is None and not [c for c in w.calls if c[0] == "setextent"], "garde: rien à reposer si les rects sont bons")


def section6(lines: List[str]) -> None:
    print("== 6. 300 messages aléatoires, frames entrecroisées, état moteur hostile ==")
    w = World(sprite_ok=True, rendered=False)
    random.seed(7)
    pool = lines + [l * 2 for l in lines[:20]] + ["a", "", " "] + [l[:30] for l in lines[20:40]]
    frames = 0
    for i in range(300):
        err = w.message(random.choice(pool))
        if err:
            check(False, f"boucle 300 : {err}")
            break
        if i % 2 == 0:
            # le moteur cache les contrôles, déplace la couche arrière, le sprite change de largeur
            w._w32(FG + C.OFF_CTRL_FLAGS, w.flags(FG) & ~2)
            w._w32(DIM + C.OFF_CTRL_FLAGS, w.flags(DIM) & ~2)
            w.uc.mem_write(DIM + 4, struct.pack("<iiii", 100, 3, 400, 30))
            w._w32(SPRITE + C.OFF_SPRITE_WIDTH, random.choice([0, 1, 641, 645, 660, 1261]))
            w.tick = 1_000_000 + random.choice([0, 4000, 8500, 9200, 9700])
            err = w.frame()
            frames += 1
            if err:
                check(False, f"boucle 300 (frame {frames}) : {err}")
                break
    else:
        print(f"   300 messages + {frames} frames OK")
    for name in ("hud_text_full", "hud_text_fg", "hud_text_dim"):
        va, _ = w.allocs[name]
        check(set(bytes(w.uc.mem_read(va + 1000, 24))) <= {0}, f"boucle : tampon {name} déborde")
    rect_va, _ = w.allocs["hud_rect_ref"]
    data = struct.pack("<fff", *C.HUD_COLOR_FG) + struct.pack("<fff", *C.HUD_COLOR_DIM) + struct.pack("<fff", 1500.0, 1.00, 0.96)
    check(bytes(w.uc.mem_read(rect_va + 16, 36)) == data, "boucle : données intactes après les tampons")
    # le code du relayout n'a pas été écrasé
    va, sz = w.allocs["fn_hud_relayout"]
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    decoded = sum(ins.size for ins in md.disasm(bytes(w.uc.mem_read(va, sz)), va))
    check(decoded == sz, "boucle : fn_hud_relayout toujours 100 % décodable (code intact)")


def main() -> int:
    global ORIG, FONT, LOG, W
    parser = argparse.ArgumentParser(description="Émulation HUD sur la copie originale du jeu")
    parser.add_argument("--exe", type=Path, default=ORIG, help="Chemin de swkotor2.exe.orig")
    ORIG = parser.parse_args().exe
    FONT = ORIG.parent / "Override" / "ov_hudfontb.tpc"
    LOG = ORIG.parent / "combat_log.txt"
    if not ORIG.exists():
        print(f"Backup vanilla introuvable : {ORIG}", file=sys.stderr)
        return 2
    W = load_font_widths()
    lines = load_log_lines()
    print(f"{len(lines)} lignes de journal réelles exploitables ({LOG.name})")
    # Les sections 1 et 2 consomment les neuf premières lignes. L'export est
    # remis à zéro au démarrage, y compris si aucun combat n'a encore eu lieu.
    if len(lines) < 9:
        print(f"Complément en mémoire de {9 - len(lines)} événements synthétiques.")
        lines.extend([
            "Ilmiane utilise Grenade à fragmentation.",
            "[SAUV.] Fantassin d'assaut Sith, jet de Réflexes : échec ! (contre un DD de 19)",
            "Fantassin d'assaut Sith subit 20 (20 tranchants).",
            "[CRIT] Attaque réussie contre Droïde mineur.",
            "[PARADE] Attaque déviée.",
            "[RATÉ] Droïde excavateur T1 rate son attaque contre Ilmiane.",
            "Ilmiane réussit son attaque contre Droïde mineur T1. 16 contre une défense de 9.",
            "[RD/RÉS] Résistance aux dégâts.",
            "[KILL] Droïde mineur détruit.",
        ][:9 - len(lines)])
    w = section1(lines)
    section1b(lines)
    section2(w, lines)
    section4(section3())
    section5(lines)
    section6(lines)
    print()
    if FAILS:
        print(f"{len(FAILS)} ÉCHEC(S)")
        return 1
    print("TOUS LES TESTS D'ÉMULATION PASSENT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
