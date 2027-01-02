"""Test par émulation (Unicorn) du module `telemetry_dev` (feedback_log.txt + game_state.txt).

Valide sous Unicorn (x86 32-bit) sur une image patchée en mémoire (`combat_log_all` + `telemetry_dev`,
ainsi que `telemetry_dev` seul) :
  1. Chaînage du point d'entrée PE (`stub_telemetry_startup` -> `stub_combat_log_startup` -> CRT),
     ouverture & troncature de `feedback_log.txt` et `game_state.txt`, conservation de LastError.
  2. Export `feedback_log.txt` depuis `AddFeedbackMessage` (0x007BE139) : horodatage `[HH:MM:SS]`,
     sanitisation `\r`/`\n`, flush, et exclusion des entrées restaurées par `LoadCombatMsgList`
     (adresse de retour `0x005FCB8C`).
  3. Snapshot `game_state.txt` depuis `CSWGuiInGame::Update` (0x0074C320) :
     - Écran de chargement (`g_pAppManager == NULL`) -> `ingame=0`, zéro crash.
     - État complet (leader + cible, coordonnées/orientation négatives, HP/FP, module, pause, solo,
       combat, `hud_visible`, `gui_panels`, `target_name`).
     - Throttling 200 ms + chaînage vers `stub_hud_fade_tick`.
     - Réécriture en place plus courte (`SetFilePointer(0)` + `SetEndOfFile`, aucun résidu).
     - Résilience si `CreateFileA` échoue (`INVALID_HANDLE_VALUE`).

Usage :
    python emu_telemetry_test.py [--exe chemin/swkotor2.exe.orig]
"""

from __future__ import annotations

import argparse
import math
import os
import struct
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if os.environ.get("K2_PYLIBS"):
    sys.path.insert(0, os.environ["K2_PYLIBS"])

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32, Uc
    from unicorn.x86_const import (
        UC_X86_REG_EAX,
        UC_X86_REG_EBP,
        UC_X86_REG_ECX,
        UC_X86_REG_EIP,
        UC_X86_REG_ESP,
    )
except ImportError as exc:  # pragma: no cover
    print(f"Dépendance manquante : {exc}.", file=sys.stderr)
    raise SystemExit(2)

import combat_log_patches as C  # noqa: E402
import k2_injector as K  # noqa: E402
import telemetry_camera_patches as CAM  # noqa: E402
import telemetry_dev_patches as T  # noqa: E402
import telemetry_menu_patches as M  # noqa: E402

C.register_all_combat_log_patches()
T.register_telemetry_dev_patches()

PAGE = 0x1000
STUB_PAGE = 0x00D00000
HEAP_BASE = 0x00E00000
BUBBLE_HEAP = 0x00D20000
BUBBLE_HEAP_SIZE = 0x20000
HEAP_CANARY = b"\xA5" * 16
STACK_BASE = 0x00F00000
STACK_SIZE = 0x20000
STOP_VA = STUB_PAGE + 0xF00


def align_up(v: int, a: int = PAGE) -> int:
    return (v + a - 1) & ~(a - 1)


def read_cstr(uc: Uc, va: int, limit: int = 512) -> bytes:
    out = bytearray()
    for i in range(limit):
        b = uc.mem_read(va + i, 1)[0]
        if b == 0:
            break
        out.append(b)
    return bytes(out)


class TelemetryHarness:
    def __init__(self, orig_exe: Path, game_dir: Path, patch_ids: List[str], fail_open: bool = False) -> None:
        self.game_dir = game_dir
        self.v5 = any(p in patch_ids for p in ("telemetry_dev_v5", "telemetry_dev_v5_bubbles"))
        self.fail_open = fail_open
        self.pe = K.PE32Image.from_file(orig_exe)
        build = K.KNOWN_BUILDS[K.sha256_bytes(self.pe.data)]
        sec = self.pe.add_section(".ovpatch", size=0x8000, characteristics=K.SEC_CHAR_RWX)
        arena = K.PatchArena(self.pe, sec)
        for pid in patch_ids:
            K.PATCH_REGISTRY[pid].apply_fn(self.pe, arena, build)
        self.allocs = {label: (va, sz) for label, va, sz in arena.allocations}
        self.entry_va = self.pe.image_base + struct.unpack_from("<I", self.pe.data, self.pe.opt_off + 0x10)[0]

        self.uc = Uc(UC_ARCH_X86, UC_MODE_32)
        self._map_pe()
        self.uc.mem_map(STUB_PAGE, 0x2000)
        self.uc.mem_map(HEAP_BASE, 0x60000)
        self.uc.mem_map(BUBBLE_HEAP, BUBBLE_HEAP_SIZE)
        self.uc.mem_map(STACK_BASE, STACK_SIZE)
        self.uc.mem_write(STOP_VA, b"\x90\xC3")

        # Etat Win32 simulé
        self.last_error = 0x1234
        self.tick = 1000
        self.local_time = (2026, 12, 24, 4, 19, 30, 45, 0)  # 19:30:45
        self.next_handle = 0x100
        self.files: Dict[int, object] = {}
        self.flushes: Dict[int, int] = {}
        self.stub_handlers: Dict[int, Tuple[str, int]] = {}
        self.engine_hooks: Dict[int, str] = {}
        self.chained_to_hud = False
        self.chained_to_crt = False
        self.write_limit: int | None = None
        self.fail_alloc = False
        self.heap_allocation_size = 0

        self._wire_iat()
        self._wire_engine_mocks()
        self.uc.hook_add(UC_HOOK_CODE, self._on_code)

    def _map_pe(self) -> None:
        base = self.pe.image_base
        end = max(s.virtual_address + max(s.virtual_size, s.raw_size) for s in self.pe.sections)
        self.uc.mem_map(base, align_up(end))
        self.uc.mem_write(base, bytes(self.pe.data[:0x400]))
        for s in self.pe.sections:
            raw = bytes(self.pe.data[s.raw_ptr:s.raw_ptr + s.raw_size])
            self.uc.mem_write(base + s.virtual_address, raw)

    def _wire_iat(self) -> None:
        names = {
            "GetModuleFileNameA": 12,
            "GetLastError": 0,
            "SetLastError": 4,
            "CreateFileA": 28,
            "CopyFileA": 12,
            "GetSystemTimeAsFileTime": 4,
            "GetCurrentProcessId": 0,
            "SetEndOfFile": 4,
            "SetFilePointer": 16,
            "CloseHandle": 4,
            "WriteFile": 20,
            "FlushFileBuffers": 4,
            "GetLocalTime": 4,
            "GetTickCount": 0,
            "GetProcessHeap": 0,
            "HeapAlloc": 12,
            "HeapFree": 12,
        }
        imports = self.pe.find_iat_imports(set(names.keys()))
        stub_va = STUB_PAGE
        for name, arg_bytes in names.items():
            iat_va = imports.get(f"KERNEL32.dll!{name}", 0)
            if not iat_va:
                continue
            self.uc.mem_write(iat_va, struct.pack("<I", stub_va))
            self.uc.mem_write(stub_va, b"\xC3" if arg_bytes == 0 else b"\xC2" + struct.pack("<H", arg_bytes))
            self.stub_handlers[stub_va] = (name, arg_bytes)
            stub_va += 8

    def _wire_engine_mocks(self) -> None:
        # Mocks pour les fonctions moteur appelées par game_state
        self.mock_client_leader_va = 0
        self.mock_leader_va = 0
        self.mock_client_target_va = 0
        self.mock_target_va = 0
        self.mock_party_slots: Dict[int, int] = {}
        self.mock_client_objects: Dict[int, Tuple[int, int]] = {}  # client_oid -> (cobj_va, srv_obj_va)
        self.mock_leader_hp = (85, 120)
        self.mock_leader_fp_max = 150
        self.mock_party_hp: Dict[int, Tuple[int, int]] = {}        # creature_va -> (cur, max)
        self.mock_party_fp_max: Dict[int, int] = {}                # creature_va -> max_fp
        self.mock_target_hp = (42, 60)
        self.open_panels: set[int] = set()

        for va, name in (
            (T.VA_CLIENT_GET_PLAYER, "client_get_player"),
            (T.VA_CCREATURE_GET_SERVER, "ccreature_get_server"),
            (T.VA_CLIENT_GET_OBJECT, "client_get_object"),
            (T.VA_COBJECT_GET_SERVER, "cobject_get_server"),
            (T.VA_CGUIMGR_IS_PANEL_OPEN, "is_panel_open"),
            (T.VA_CREATURE_GET_MAX_FP, "get_max_fp"),
            (T.VA_PARTY_GET_CREATURE, "party_get_creature"),
            (M.VA_GET_LEVEL, "menu_get_level"),
            (M.VA_IS_CLASS_SKILL, "menu_class_skill"),
        ):
            self.engine_hooks[va] = name

        # Vtable factice pour leader, party & target en HEAP_BASE + 0x50000
        self.vt_leader = HEAP_BASE + 0x50000
        self.vt_target = HEAP_BASE + 0x50200
        self.vt_party = HEAP_BASE + 0x50400
        vt_code = STUB_PAGE + 0x800
        for vt, tag in (
            (self.vt_leader, "leader"),
            (self.vt_target, "target"),
            (self.vt_party, "party"),
        ):
            for off, kind, argb in (
                (T.VT_AS_SW_OBJECT, f"{tag}_as_sw", 0),
                (T.VT_GET_CUR_HP, f"{tag}_cur_hp", 4),
                (T.VT_GET_MAX_HP, f"{tag}_max_hp", 4),
            ):
                self.uc.mem_write(vt + off, struct.pack("<I", vt_code))
                self.uc.mem_write(vt_code, b"\xC3" if argb == 0 else b"\xC2" + struct.pack("<H", argb))
                self.engine_hooks[vt_code] = kind
                vt_code += 8

    def _ret_stdcall(self, uc: Uc, ret_val: int, arg_bytes: int) -> None:
        esp = uc.reg_read(UC_X86_REG_ESP)
        ret_va = struct.unpack("<I", uc.mem_read(esp, 4))[0]
        uc.reg_write(UC_X86_REG_EAX, ret_val & 0xFFFFFFFF)
        uc.reg_write(UC_X86_REG_ESP, esp + 4 + arg_bytes)
        uc.reg_write(UC_X86_REG_EIP, ret_va)

    def _on_code(self, uc: Uc, address: int, size: int, user_data) -> None:
        if self.v5 and address in (0x004118E8, 0x00411967):
            # Update(float) virtuel d'un panneau. Le gestionnaire, ses deux
            # boucles, le prélèvement et le retour restent intégralement émulés.
            uc.reg_write(UC_X86_REG_ESP, uc.reg_read(UC_X86_REG_ESP) + 4)
            uc.reg_write(UC_X86_REG_EIP, address + size)
            return
        if address == C.LOG_ORIGINAL_ENTRY:
            self.chained_to_crt = True
            uc.emu_stop()
            return
        if "stub_hud_fade_tick" in self.allocs and address == self.allocs["stub_hud_fade_tick"][0]:
            self.chained_to_hud = True
            uc.emu_stop()
            return
        if address == T.VA_GUIINGAME_FRAME + 9 or address == T.VA_ADD_FEEDBACK_RESUME:
            uc.emu_stop()
            return

        if address in self.engine_hooks:
            kind = self.engine_hooks[address]
            esp = uc.reg_read(UC_X86_REG_ESP)
            if kind == "client_get_player":
                self._ret_stdcall(uc, self.mock_client_leader_va, 0)
            elif kind == "ccreature_get_server":
                ecx = uc.reg_read(UC_X86_REG_ECX)
                self._ret_stdcall(uc, self.mock_leader_va if ecx == self.mock_client_leader_va else 0, 0)
            elif kind == "client_get_object":
                oid = struct.unpack("<I", uc.mem_read(esp + 4, 4))[0]
                if oid == 0x80002002:
                    self._ret_stdcall(uc, self.mock_client_target_va, 4)
                elif oid in self.mock_client_objects:
                    self._ret_stdcall(uc, self.mock_client_objects[oid][0], 4)
                else:
                    self._ret_stdcall(uc, 0, 4)
            elif kind == "cobject_get_server":
                ecx = uc.reg_read(UC_X86_REG_ECX)
                if ecx == self.mock_client_target_va and ecx != 0:
                    self._ret_stdcall(uc, self.mock_target_va, 0)
                else:
                    srv = 0
                    for cva, sva in self.mock_client_objects.values():
                        if cva == ecx and ecx != 0:
                            srv = sva
                            break
                    self._ret_stdcall(uc, srv, 0)
            elif kind == "is_panel_open":
                panel = struct.unpack("<I", uc.mem_read(esp + 4, 4))[0]
                self._ret_stdcall(uc, 1 if panel in self.open_panels else 0, 4)
            elif kind == "get_max_fp":
                ecx = uc.reg_read(UC_X86_REG_ECX)
                if ecx in self.mock_party_fp_max:
                    self._ret_stdcall(uc, self.mock_party_fp_max[ecx], 0)
                else:
                    self._ret_stdcall(uc, self.mock_leader_fp_max, 0)
            elif kind == "party_get_creature":
                slot = struct.unpack("<I", uc.mem_read(esp + 4, 4))[0]
                self._ret_stdcall(uc, self.mock_party_slots.get(slot, 0), 4)
            elif kind == "menu_get_level":
                self._ret_stdcall(uc, 1, 0)
            elif kind == "menu_class_skill":
                skill = struct.unpack("<I", uc.mem_read(esp + 4, 4))[0]
                self._ret_stdcall(uc, int(skill in (0, 7)), 4)
            elif kind in ("leader_as_sw", "target_as_sw", "party_as_sw"):
                self._ret_stdcall(uc, uc.reg_read(UC_X86_REG_ECX), 0)
            elif kind == "leader_cur_hp":
                self._ret_stdcall(uc, self.mock_leader_hp[0], 4)
            elif kind == "leader_max_hp":
                self._ret_stdcall(uc, self.mock_leader_hp[1], 4)
            elif kind == "target_cur_hp":
                self._ret_stdcall(uc, self.mock_target_hp[0], 4)
            elif kind == "target_max_hp":
                self._ret_stdcall(uc, self.mock_target_hp[1], 4)
            elif kind == "party_cur_hp":
                ecx = uc.reg_read(UC_X86_REG_ECX)
                self._ret_stdcall(uc, self.mock_party_hp.get(ecx, (0, 0))[0], 4)
            elif kind == "party_max_hp":
                ecx = uc.reg_read(UC_X86_REG_ECX)
                self._ret_stdcall(uc, self.mock_party_hp.get(ecx, (0, 0))[1], 4)
            return

        if address not in self.stub_handlers:
            return
        name, arg_bytes = self.stub_handlers[address]
        esp = uc.reg_read(UC_X86_REG_ESP)
        args = [struct.unpack("<I", uc.mem_read(esp + 4 + i * 4, 4))[0] for i in range(arg_bytes // 4)]

        if name == "GetLastError":
            self._ret_stdcall(uc, self.last_error, 0)
        elif name == "SetLastError":
            self.last_error = args[0]
            self._ret_stdcall(uc, 0, 4)
        elif name == "GetTickCount":
            self._ret_stdcall(uc, self.tick, 0)
        elif name == "GetProcessHeap":
            self._ret_stdcall(uc, BUBBLE_HEAP, 0)
        elif name == "HeapAlloc":
            heap, flags, size = args
            assert (heap, flags) == (BUBBLE_HEAP, 0)
            assert self.heap_allocation_size == 0
            if self.fail_alloc:
                self.last_error = 8
                self._ret_stdcall(uc, 0, 12)
                return
            assert 0 < size <= BUBBLE_HEAP_SIZE - 2 * len(HEAP_CANARY)
            self.heap_allocation_size = size
            uc.mem_write(heap, HEAP_CANARY)
            uc.mem_write(heap + len(HEAP_CANARY) + size, HEAP_CANARY)
            self._ret_stdcall(uc, heap + len(HEAP_CANARY), 12)
        elif name == "HeapFree":
            heap, flags, ptr = args
            assert (heap, flags, ptr) == (BUBBLE_HEAP, 0, BUBBLE_HEAP + len(HEAP_CANARY))
            assert self.heap_allocation_size > 0
            assert uc.mem_read(heap, len(HEAP_CANARY)) == HEAP_CANARY
            assert uc.mem_read(ptr + self.heap_allocation_size, len(HEAP_CANARY)) == HEAP_CANARY
            self.heap_allocation_size = 0
            self._ret_stdcall(uc, 1, 12)
        elif name == "GetCurrentProcessId":
            self._ret_stdcall(uc, 0x1234, 0)
        elif name == "GetSystemTimeAsFileTime":
            uc.mem_write(args[0], struct.pack("<Q", 0x01DB500000000000))
            self._ret_stdcall(uc, 0, 4)
        elif name == "GetLocalTime":
            uc.mem_write(args[0], struct.pack("<8H", *self.local_time))
            self._ret_stdcall(uc, 0, 4)
        elif name == "GetModuleFileNameA":
            exe_str = str(self.game_dir / "swkotor2.exe").encode("cp1252") + b"\x00"
            uc.mem_write(args[1], exe_str[:args[2]])
            self._ret_stdcall(uc, len(exe_str) - 1, 12)
        elif name == "CreateFileA":
            if self.fail_open:
                self.last_error = 5
                self._ret_stdcall(uc, 0xFFFFFFFF, 28)
                return
            path = Path(read_cstr(uc, args[0]).decode("cp1252"))
            disp = args[4]  # 2=CREATE_ALWAYS, 4=OPEN_ALWAYS
            existed = path.exists()
            mode = "w+b" if disp == 2 or not existed else "r+b"
            fh = open(path, mode)
            h = self.next_handle
            self.next_handle += 4
            self.files[h] = fh
            self.flushes[h] = 0
            self.last_error = 183 if (disp == 4 and existed) else 0
            self._ret_stdcall(uc, h, 28)
        elif name == "CopyFileA":
            src = Path(read_cstr(uc, args[0]).decode("cp1252"))
            dst = Path(read_cstr(uc, args[1]).decode("cp1252"))
            dst.write_bytes(src.read_bytes())
            self._ret_stdcall(uc, 1, 12)
        elif name == "SetFilePointer":
            fh = self.files[args[0]]
            fh.seek(args[1], args[3])
            self._ret_stdcall(uc, fh.tell(), 16)
        elif name == "SetEndOfFile":
            fh = self.files[args[0]]
            fh.truncate()
            self._ret_stdcall(uc, 1, 4)
        elif name == "WriteFile":
            fh = self.files[args[0]]
            data = bytes(uc.mem_read(args[1], args[2]))
            if self.write_limit is not None:
                data = data[:self.write_limit]
            fh.write(data)
            if args[3]:
                uc.mem_write(args[3], struct.pack("<I", len(data)))
            self._ret_stdcall(uc, 1, 20)
        elif name == "FlushFileBuffers":
            fh = self.files[args[0]]
            fh.flush()
            self.flushes[args[0]] = self.flushes.get(args[0], 0) + 1
            self._ret_stdcall(uc, 1, 4)
        elif name == "CloseHandle":
            fh = self.files.pop(args[0], None)
            if fh:
                fh.close()
            self._ret_stdcall(uc, 1, 4)

    def close_all(self) -> None:
        for fh in list(self.files.values()):
            fh.close()
        self.files.clear()

    def run_startup(self) -> None:
        esp = STACK_BASE + STACK_SIZE - 0x100
        self.uc.reg_write(UC_X86_REG_ESP, esp)
        self.uc.emu_start(self.entry_va, STOP_VA, count=50000)

    def call_feedback(self, text: str, ret_addr: int) -> None:
        str_va = HEAP_BASE + 0x1000
        cexo_va = HEAP_BASE + 0x1400
        raw = text.encode("cp1252") + b"\x00"
        self.uc.mem_write(str_va, raw)
        self.uc.mem_write(cexo_va, struct.pack("<II", str_va, len(raw)))
        ebp = STACK_BASE + STACK_SIZE - 0x400
        esp = ebp - 0x20
        self.uc.mem_write(ebp + 4, struct.pack("<I", ret_addr))
        self.uc.mem_write(ebp + 8, struct.pack("<I", cexo_va))
        self.uc.mem_write(ebp - 0x10, struct.pack("<I", HEAP_BASE + 0x2000))
        self.uc.reg_write(UC_X86_REG_EBP, ebp)
        self.uc.reg_write(UC_X86_REG_ESP, esp)
        self.uc.emu_start(T.VA_ADD_FEEDBACK_HOOK, STOP_VA, count=50000)

    def call_frame(self, p_ingame: int) -> None:
        self.chained_to_hud = False
        esp = STACK_BASE + STACK_SIZE - 0x200
        self.uc.mem_write(esp, struct.pack("<II", STOP_VA, 0))
        self.uc.reg_write(UC_X86_REG_ESP, esp)
        self.uc.reg_write(UC_X86_REG_ECX, p_ingame)
        self.uc.emu_start(T.VA_GUIINGAME_FRAME, STOP_VA, count=100000)

    def call_bubble(self, text: str) -> None:
        raw = text.encode("cp1252") + b"\x00"
        data, arg, label = HEAP_BASE + 0x20000, HEAP_BASE + 0x4000, HEAP_BASE + 0x4200
        self.uc.mem_write(data, raw)
        self.uc.mem_write(arg, struct.pack("<II", data, len(raw)))
        esp = STACK_BASE + STACK_SIZE - 0x400
        self.uc.mem_write(esp, struct.pack("<I", arg))
        self.uc.reg_write(UC_X86_REG_ESP, esp)
        self.uc.reg_write(UC_X86_REG_ECX, label)
        error = self.last_error
        self.uc.emu_start(T.BARK_SET_TEXT, C.VA_CGUITEXT_SETTEXT, count=500000)
        assert self.uc.reg_read(UC_X86_REG_EIP) == C.VA_CGUITEXT_SETTEXT
        assert self.uc.reg_read(UC_X86_REG_ECX) == label
        assert self.uc.reg_read(UC_X86_REG_ESP) == esp - 4
        assert self.uc.mem_read(esp - 4, 8) == struct.pack("<II", T.BARK_SET_TEXT + 5, arg)
        assert self.uc.mem_read(data, len(raw)) == raw
        assert self.last_error == error
        assert self.heap_allocation_size == 0

    def call_menu_frame(self, manager: int) -> None:
        if self.v5:
            # Entrée native depuis la boucle client, sans synthétiser de touche.
            # Seule la mise à jour propre à chaque panneau est simulée.
            esp = STACK_BASE + STACK_SIZE - 0x800
            sentinel = 0x12345678
            self.uc.mem_write(esp, struct.pack("<If", STOP_VA, 1 / 60))
            self.uc.reg_write(UC_X86_REG_EBP, sentinel)
            self.uc.reg_write(UC_X86_REG_ESP, esp)
            self.uc.reg_write(UC_X86_REG_ECX, manager)
            self.uc.emu_start(0x00411870, STOP_VA, count=100000)
            assert self.uc.reg_read(UC_X86_REG_EIP) == STOP_VA
            assert self.uc.reg_read(UC_X86_REG_ESP) == esp + 8
            assert self.uc.reg_read(UC_X86_REG_EBP) == sentinel
            return
        # Le stub s'exécute dans l'épilogue natif et rejoue mov fs:[0], ecx.
        ebp = STACK_BASE + STACK_SIZE - 0x800
        self.uc.mem_write(ebp - 0x68, struct.pack("<I", manager))
        self.uc.mem_write(ebp - 0xC, struct.pack("<I", 0x12345678))
        self.uc.reg_write(UC_X86_REG_EBP, ebp)
        self.uc.reg_write(UC_X86_REG_ESP, ebp - 0x100)
        resume = M.MENU_FRAME_HOOK + len(M.MENU_FRAME_BYTES)
        self.uc.emu_start(M.MENU_FRAME_HOOK, resume, count=100000)
        assert self.uc.reg_read(UC_X86_REG_EIP) == resume
        assert self.uc.reg_read(UC_X86_REG_ECX) == 0x12345678
        assert self.uc.reg_read(UC_X86_REG_ESP) == ebp - 0x100

def parse_kv(text: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k] = v
    return out


def build_fake_world(h: TelemetryHarness) -> Dict[str, int]:
    uc = h.uc
    p_app = HEAP_BASE + 0x4000
    p_clapp = HEAP_BASE + 0x4100
    p_clint = HEAP_BASE + 0x4200
    p_srvapp = HEAP_BASE + 0x4300
    p_srvint = HEAP_BASE + 0x10000     # besoin de +0x1F2EC -> jusqu'à 0x2F300
    p_mod = HEAP_BASE + 0x4600
    p_mod_str = HEAP_BASE + 0x4800
    p_cguimgr = HEAP_BASE + 0x4900
    p_swguimgr = HEAP_BASE + 0x4A00    # besoin de +0x194
    p_ingame = HEAP_BASE + 0x5000      # besoin de +0x1824
    p_tgt_name = HEAP_BASE + 0x7000
    p_leader = HEAP_BASE + 0x7200      # besoin de +0x1198
    p_stats = HEAP_BASE + 0x9000
    p_target = HEAP_BASE + 0x9400

    # Compagnons (party1 & party2)
    p_party1 = HEAP_BASE + 0x30000     # besoin de +0x1198
    p_p1_stats = HEAP_BASE + 0x31400
    p_p1_tag = HEAP_BASE + 0x31800
    p_party2 = HEAP_BASE + 0x32000     # besoin de +0x1198
    p_p2_stats = HEAP_BASE + 0x33400
    p_p2_tag = HEAP_BASE + 0x33800

    # Dialog & Computer GUI + Speaker
    p_guidlg = HEAP_BASE + 0x34000     # besoin de +0x2BB4 -> 0x36BC0
    p_guicomp = HEAP_BASE + 0x38000    # besoin de +0x2BB4 -> 0x3ABC0
    p_spk_cobj = HEAP_BASE + 0x3C000
    p_spk_sobj = HEAP_BASE + 0x3C100
    p_spk_tag = HEAP_BASE + 0x3C200
    p_spk_arr = HEAP_BASE + 0x3C300
    p_str_pool = HEAP_BASE + 0x3D000

    uc.mem_write(T.VA_G_APP_MANAGER, struct.pack("<I", p_app))
    uc.mem_write(p_app + 4, struct.pack("<II", p_clapp, p_srvapp))
    uc.mem_write(p_clapp + 4, struct.pack("<I", p_clint))
    uc.mem_write(p_clint + T.OFF_CLIENTINT_SWGUIMGR, struct.pack("<I", p_swguimgr))
    uc.mem_write(p_srvapp + 4, struct.pack("<I", p_srvint))

    # CSWGuiManager -> pGuiDialog (+0x40), pGuiComputer (+0x44)
    uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_GUI_DIALOG, struct.pack("<I", p_guidlg))
    uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_GUI_COMPUTER, struct.pack("<I", p_guicomp))

    # Pause (bit 1 = pause joueur, bit 0 = 1 -> mask 3), solo=1
    uc.mem_write(p_srvint + T.OFF_SERVERINT_PAUSE_BYTE, b"\x03")
    uc.mem_write(p_srvint + T.OFF_SERVERINT_SOLO, struct.pack("<I", 1))

    # Module = "005EBO"
    uc.mem_write(p_mod_str, b"005EBO\x00")
    uc.mem_write(p_mod + 0x104, struct.pack("<I", p_mod_str))
    uc.mem_write(p_srvint + T.OFF_SERVERINT_MODULE, struct.pack("<I", p_mod))

    # CGuiManager : 2 panneaux ouverts
    uc.mem_write(T.VA_G_GUI_MANAGER, struct.pack("<I", p_cguimgr))
    uc.mem_write(p_cguimgr + 0x8C, struct.pack("<I", 2))

    # CSWGuiInGame : panneaux actifs dans CGuiManager, oidTarget = 0x80002002 (OID client), target_name
    h.open_panels = {p_ingame, p_ingame + T.OFF_INGAME_HUD_BAR_PANEL}
    uc.mem_write(p_ingame + T.OFF_INGAME_OID_TARGET, struct.pack("<I", 0x80002002))
    uc.mem_write(p_tgt_name, "Droïde assassin\n(hostile)".encode("cp1252") + b"\x00")
    uc.mem_write(p_ingame + T.OFF_INGAME_TARGET_NAME_CSTR, struct.pack("<I", p_tgt_name))

    # Leader : CSWCCreature -> CSWSCreature, combat = 1, pos = (-12.345, 45.678, -0.5), ori = (-0.707, 0.707)
    h.mock_client_leader_va = HEAP_BASE + 0x7100
    uc.mem_write(p_leader, struct.pack("<I", h.vt_leader))
    uc.mem_write(p_leader + T.OFF_OBJ_POS_X, struct.pack("<fff", -12.345, 45.678, -0.5))
    uc.mem_write(p_leader + T.OFF_OBJ_ORI_X, struct.pack("<ff", -0.707, 0.707))
    uc.mem_write(p_leader + T.OFF_CREATURE_IN_COMBAT, struct.pack("<I", 1))
    uc.mem_write(p_leader + T.OFF_CREATURE_STATS, struct.pack("<I", p_stats))
    uc.mem_write(p_stats + T.OFF_STATS_CUR_FP, struct.pack("<hH", 95, 10))  # 105 FP
    h.mock_leader_va = p_leader

    # Target : CSWCObject -> CSWSObject, type = 5 (CSWSCreature > 4), pos = (3.25, -8.5)
    h.mock_client_target_va = HEAP_BASE + 0x9300
    uc.mem_write(p_target, struct.pack("<I", h.vt_target))
    uc.mem_write(p_target + T.OFF_OBJ_TYPE, b"\x05")
    uc.mem_write(p_target + T.OFF_OBJ_TAG, struct.pack("<I", p_target + 0x200))
    uc.mem_write(p_target + 0x200, b"simulated_droid\0")
    uc.mem_write(p_target + T.OFF_OBJ_POS_X, struct.pack("<ff", 3.25, -8.5))
    h.mock_target_va = p_target

    # Party1 : atton (HP 70/90, FP 20/40, pos (1.5, -2.25), combat=1)
    uc.mem_write(p_p1_tag, b"atton\x00")
    uc.mem_write(p_party1, struct.pack("<I", h.vt_party))
    uc.mem_write(p_party1 + T.OFF_OBJ_TAG, struct.pack("<I", p_p1_tag))
    uc.mem_write(p_party1 + T.OFF_OBJ_POS_X, struct.pack("<ff", 1.5, -2.25))
    uc.mem_write(p_party1 + T.OFF_CREATURE_IN_COMBAT, struct.pack("<I", 1))
    uc.mem_write(p_party1 + T.OFF_CREATURE_STATS, struct.pack("<I", p_p1_stats))
    uc.mem_write(p_p1_stats + T.OFF_STATS_CUR_FP, struct.pack("<hH", 15, 5))  # 20 FP
    h.mock_party_hp[p_party1] = (70, 90)
    h.mock_party_fp_max[p_party1] = 40

    # Party2 : kreia (HP 55/60, FP 180/200, pos (-4.0, 6.125), combat=0)
    uc.mem_write(p_p2_tag, b"kreia\x00")
    uc.mem_write(p_party2, struct.pack("<I", h.vt_party))
    uc.mem_write(p_party2 + T.OFF_OBJ_TAG, struct.pack("<I", p_p2_tag))
    uc.mem_write(p_party2 + T.OFF_OBJ_POS_X, struct.pack("<ff", -4.0, 6.125))
    uc.mem_write(p_party2 + T.OFF_CREATURE_IN_COMBAT, struct.pack("<I", 0))
    uc.mem_write(p_party2 + T.OFF_CREATURE_STATS, struct.pack("<I", p_p2_stats))
    uc.mem_write(p_p2_stats + T.OFF_STATS_CUR_FP, struct.pack("<hH", 180, 0))
    h.mock_party_hp[p_party2] = (55, 60)
    h.mock_party_fp_max[p_party2] = 200

    h.mock_party_slots = {1: p_party1, 2: p_party2}

    # Speaker object pour dialogue (client OID 0x80003003 -> tag "kreia_dlg")
    uc.mem_write(p_spk_tag, b"kreia_dlg\x00")
    uc.mem_write(p_spk_sobj, struct.pack("<I", h.vt_target))
    uc.mem_write(p_spk_sobj + T.OFF_OBJ_TYPE, b"\x05")
    uc.mem_write(p_spk_sobj + T.OFF_OBJ_TAG, struct.pack("<I", p_spk_tag))
    h.mock_client_objects[0x80003003] = (p_spk_cobj, p_spk_sobj)

    return {
        "p_ingame": p_ingame,
        "p_srvint": p_srvint,
        "p_clint": p_clint,
        "p_cguimgr": p_cguimgr,
        "p_swguimgr": p_swguimgr,
        "p_guidlg": p_guidlg,
        "p_guicomp": p_guicomp,
        "p_party1": p_party1,
        "p_party2": p_party2,
        "p_spk_arr": p_spk_arr,
        "p_str_pool": p_str_pool,
    }


def run_suite(orig_exe: Path) -> None:
    for variant in ("telemetry_dev", "telemetry_dev_v4"):
        _run_variant(orig_exe, variant)
    for variant in ("telemetry_dev_v4", "telemetry_dev_v5", "telemetry_dev_v5_bubbles"):
        _run_menu_suite(orig_exe, variant)
    for variant in ("telemetry_dev_v5", "telemetry_dev_v5_bubbles"):
        for patches in (list(K.COMBAT_LOG_ALL_IDS) + [variant], [variant]):
            _run_camera_suite(orig_exe, patches)
            if variant == "telemetry_dev_v5_bubbles":
                _run_bubble_suite(orig_exe, patches)


def _run_variant(orig_exe: Path, variant: str) -> None:
    v4 = variant == "telemetry_dev_v4"
    # 1. Test combiné combat_log_all + telemetry_dev
    with tempfile.TemporaryDirectory(prefix="k2_telem_test_") as td:
        gdir = Path(td)
        (gdir / "feedback_log.txt").write_bytes(b"OLD FEEDBACK\r\n")
        (gdir / "game_state.txt").write_bytes(b"OLD STATE\r\n")
        (gdir / "menu_state.txt").write_bytes(b"OLD MENU\r\n")

        h = TelemetryHarness(orig_exe, gdir, list(K.COMBAT_LOG_ALL_IDS) + [variant])
        try:
            h.run_startup()
            assert h.chained_to_crt, "Le démarrage PE n'a pas chaîné jusqu'au CRT !"
            assert h.last_error == 0x1234, f"GetLastError non préservé : {h.last_error:#x}"
            assert (gdir / "feedback_log.txt").read_bytes() == b"", "feedback_log.txt non vidé au démarrage !"
            assert (gdir / "game_state.txt").read_bytes() == b"", "game_state.txt non vidé au démarrage !"
            assert (gdir / "menu_state.txt").read_bytes() == (b"" if v4 else b"OLD MENU\r\n")

            # Feedback live vs restauré
            h.call_feedback("Verdict critique\r\n[CRIT x2]", ret_addr=0x0082E0AB)
            h.call_feedback("Ancien message restauré", ret_addr=T.VA_LOAD_FEEDBACK_RET)
            h.call_feedback("Scanner tactique : OK", ret_addr=0x0082E100)
            fb_lines = (gdir / "feedback_log.txt").read_bytes().decode("cp1252").splitlines()
            assert fb_lines == [
                "[19:30:45] Verdict critique  [CRIT x2]",
                "[19:30:45] Scanner tactique : OK",
            ], f"feedback_log inattendu : {fb_lines}"

            # game_state : écran de chargement (g_pAppManager == NULL)
            h.tick = 5000
            h.call_frame(p_ingame=0)
            assert h.chained_to_hud, "Le hook frame n'a pas chaîné vers stub_hud_fade_tick !"
            kv = parse_kv((gdir / "game_state.txt").read_bytes().decode("cp1252"))
            loading = {"tick": "5000", "ingame": "0", "leader_valid": "0", "target_valid": "0"}
            if v4:
                loading.update(telemetry_version="4", snapshot_tick="5000")
            assert kv == loading, kv

            # Throttling : t + 100 ms -> pas de réécriture
            w = build_fake_world(h)
            p_ingame = w["p_ingame"]
            h.tick = 5100
            h.call_frame(p_ingame)
            assert h.chained_to_hud
            kv_throttled = parse_kv((gdir / "game_state.txt").read_bytes().decode("cp1252"))
            assert kv_throttled["tick"] == "5000", "Throttling 200 ms non respecté !"

            # Snapshot complet v3 à t + 200 ms (26 clés v2 + 2 compagnons + dlg_active=0)
            h.tick = 5200
            h.call_frame(p_ingame)
            assert h.chained_to_hud
            kv_full = parse_kv((gdir / "game_state.txt").read_bytes().decode("cp1252"))
            expected = {
                "tick": "5200",
                "ingame": "1",
                "paused": "1",
                "pause_mask": "3",
                "solo": "1",
                "hud_visible": "1",
                "hud_bar_active": "1",
                "gui_panels": "2",
                "module": "005EBO",
                "leader_valid": "1",
                "combat": "1",
                "leader_x_mm": "-12345",
                "leader_y_mm": "45678",
                "leader_z_mm": "-500",
                "leader_ox_milli": "-707",
                "leader_oy_milli": "707",
                "leader_hp": "85",
                "leader_hp_max": "120",
                "leader_fp": "105",
                "leader_fp_max": "150",
                "target_valid": "1",
                "target_x_mm": "3250",
                "target_y_mm": "-8500",
                "target_hp": "42",
                "target_hp_max": "60",
                "target_name": "Droïde assassin (hostile)",
                "party_count": "3",
                "party1_valid": "1",
                "party1_name": "atton",
                "party1_hp": "70",
                "party1_hp_max": "90",
                "party1_fp": "20",
                "party1_fp_max": "40",
                "party1_x_mm": "1500",
                "party1_y_mm": "-2250",
                "party1_combat": "1",
                "party2_valid": "1",
                "party2_name": "kreia",
                "party2_hp": "55",
                "party2_hp_max": "60",
                "party2_fp": "180",
                "party2_fp_max": "200",
                "party2_x_mm": "-4000",
                "party2_y_mm": "6125",
                "party2_combat": "0",
                "dlg_active": "0",
            }
            if v4:
                expected.update(telemetry_version="4", snapshot_tick="5200", unpaused_samples="0",
                                target_id=str(0x80002002), target_tag="simulated_droid")
            assert kv_full == expected, f"Mismatch:\ngot={kv_full}\nexp={expected}"

            # Dialogue actif (dialog_p) en attente vocale : LB_REPLIES masqué (bit 1 = 0) -> dlg_reply_count=0
            p_guidlg = w["p_guidlg"]
            p_swguimgr = w["p_swguimgr"]
            pool = w["p_str_pool"]
            h.open_panels = {p_ingame, p_guidlg}
            h.uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_DIALOG_OWNER, struct.pack("<I", 0x7F000000))
            h.uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_HAS_ENTRIES, struct.pack("<I", 1))
            h.uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_CUR_ENTRY_IDX, struct.pack("<I", 1))
            h.uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_ENTRY_SPEAKERS, struct.pack("<I", w["p_spk_arr"]))
            h.uc.mem_write(w["p_spk_arr"], struct.pack("<II", 0x7F000000, 0x80003003))
            npc_line = "Écoutez-moi bien.\r\nLa Force vous appelle à Peragus."
            h.uc.mem_write(pool, npc_line.encode("cp1252") + b"\x00")
            h.uc.mem_write(p_guidlg + T.OFF_GUIDLG_ENTRY_TEXT_CSTR, struct.pack("<I", pool))
            h.uc.mem_write(p_guidlg + T.OFF_GUIDLG_NUM_REPLIES, struct.pack("<I", 3))
            h.uc.mem_write(p_guidlg + T.OFF_GUIDLG_LBREPLIES_FLAGS, struct.pack("<I", 0x00))  # caché
            h.tick = 5400
            h.call_frame(p_ingame)
            kv_dlg_wait = parse_kv((gdir / "game_state.txt").read_bytes().decode("cp1252"))
            if v4:
                assert kv_dlg_wait["dlg_kind"] == "1"
                assert kv_dlg_wait["unpaused_samples"] == "0"
            assert kv_dlg_wait["dlg_active"] == "1"
            assert kv_dlg_wait["dlg_speaker"] == "kreia_dlg"
            assert kv_dlg_wait["dlg_text"] == "Écoutez-moi bien.  La Force vous appelle à Peragus."
            assert kv_dlg_wait["dlg_reply_count"] == "0"
            assert "dlg_reply_1" not in kv_dlg_wait

            # Dialogue actif (dialog_p) avec 3 réponses visibles (bit 1 = 1)
            h.uc.mem_write(p_guidlg + T.OFF_GUIDLG_LBREPLIES_FLAGS, struct.pack("<I", 0x02))  # visible
            replies = [
                "1. Qui êtes-vous ?",
                "2. Où sommes-nous\nexactement ?",
                "3. [Partir.]",
            ]
            cursor = pool + 0x200
            for idx, rtxt in enumerate(replies):
                raw = rtxt.encode("cp1252") + b"\x00"
                h.uc.mem_write(cursor, raw)
                h.uc.mem_write(
                    p_guidlg + T.OFF_GUIDLG_REPLY_TEXT_BASE + idx * T.OFF_GUIDLG_REPLY_STRIDE,
                    struct.pack("<I", cursor),
                )
                cursor += len(raw) + 4
            h.tick = 5600
            h.call_frame(p_ingame)
            kv_dlg = parse_kv((gdir / "game_state.txt").read_bytes().decode("cp1252"))
            assert kv_dlg["dlg_active"] == "1"
            assert kv_dlg["dlg_reply_count"] == "3"
            assert kv_dlg["dlg_reply_1"] == "1. Qui êtes-vous ?"
            assert kv_dlg["dlg_reply_2"] == "2. Où sommes-nous exactement ?"
            assert kv_dlg["dlg_reply_3"] == "3. [Partir.]"
            assert "dlg_reply_4" not in kv_dlg

            # Terminal ordinateur (computer_p) avec 12 réponses -> borné à 9, speaker vide, long texte sans troncature
            p_guicomp = w["p_guicomp"]
            h.open_panels = {p_ingame, p_guicomp}
            h.uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_HAS_ENTRIES, struct.pack("<I", 0))
            h.uc.mem_write(p_swguimgr + T.OFF_SWGUIMGR_DIALOG_OWNER, struct.pack("<I", 0x7F000000))
            long_prompt = "TERMINAL DE SÉCURITÉ PERAGUS — " + ("Diagnostic système actif. " * 10)
            h.uc.mem_write(pool + 0x500, long_prompt.encode("cp1252") + b"\x00")
            h.uc.mem_write(p_guicomp + T.OFF_GUIDLG_ENTRY_TEXT_CSTR, struct.pack("<I", pool + 0x500))
            h.uc.mem_write(p_guicomp + T.OFF_GUIDLG_LBREPLIES_FLAGS, struct.pack("<I", 0x02))
            h.uc.mem_write(p_guicomp + T.OFF_GUIDLG_NUM_REPLIES, struct.pack("<I", 12))
            cursor = pool + 0x900
            for idx in range(9):
                raw = f"{idx + 1}. Option terminal #{idx + 1}".encode("cp1252") + b"\x00"
                h.uc.mem_write(cursor, raw)
                h.uc.mem_write(
                    p_guicomp + T.OFF_GUIDLG_REPLY_TEXT_BASE + idx * T.OFF_GUIDLG_REPLY_STRIDE,
                    struct.pack("<I", cursor),
                )
                cursor += len(raw) + 4
            h.tick = 5800
            h.call_frame(p_ingame)
            kv_comp = parse_kv((gdir / "game_state.txt").read_bytes().decode("cp1252"))
            if v4:
                assert kv_comp["dlg_kind"] == "2"
                assert kv_comp["snapshot_tick"] == "5800"
            assert kv_comp["dlg_active"] == "1"
            assert kv_comp["dlg_speaker"] == ""
            assert kv_comp["dlg_text"] == long_prompt
            assert kv_comp["dlg_reply_count"] == "9"
            for idx in range(1, 10):
                assert kv_comp[f"dlg_reply_{idx}"] == f"{idx}. Option terminal #{idx}"
            assert "dlg_reply_10" not in kv_comp

            # Réécriture plus courte (sous-écran ouvert, sans cible/leader/compagnons, pSWGuiMgr NULL) -> pas de résidu, zéro crash
            h.open_panels = set()
            h.mock_leader_va = 0
            h.mock_target_va = 0
            h.mock_party_slots = {}
            h.uc.mem_write(w["p_clint"] + T.OFF_CLIENTINT_SWGUIMGR, struct.pack("<I", 0))
            h.tick = 6000
            h.call_frame(p_ingame)
            raw_short = (gdir / "game_state.txt").read_bytes().decode("cp1252")
            kv_short = parse_kv(raw_short)
            assert kv_short["tick"] == "6000"
            assert kv_short["hud_visible"] == "0" and kv_short["hud_bar_active"] == "0"
            assert kv_short["leader_valid"] == "0" and kv_short["combat"] == "0"
            assert kv_short["target_valid"] == "0"
            assert kv_short["party_count"] == "0"
            assert kv_short["party1_valid"] == "0" and kv_short["party2_valid"] == "0"
            assert kv_short["dlg_active"] == "0"
            assert "target_name" not in kv_short, "Résidu d'ancien snapshot après SetEndOfFile !"
            assert "dlg_text" not in kv_short and "party1_name" not in kv_short
            if v4:
                assert "target_id" not in kv_short and "target_tag" not in kv_short and "dlg_kind" not in kv_short
                for tick, mask, count in [(6200, 0, 1), (6400, 2, 1), (6600, 4, 1), (6800, 0, 2)]:
                    h.uc.mem_write(w["p_srvint"] + T.OFF_SERVERINT_PAUSE_BYTE, bytes([mask]))
                    h.tick = tick
                    h.call_frame(p_ingame)
                    kv = parse_kv((gdir / "game_state.txt").read_bytes().decode("cp1252"))
                    assert kv["snapshot_tick"] == kv["tick"] == str(tick)
                    assert kv["unpaused_samples"] == str(count), kv
        finally:
            h.close_all()

    # 2. Test telemetry_dev seul + résilience échec CreateFileA
    with tempfile.TemporaryDirectory(prefix="k2_telem_solo_") as td:
        gdir = Path(td)
        h2 = TelemetryHarness(orig_exe, gdir, [variant])
        try:
            h2.run_startup()
            assert h2.chained_to_crt
            h2.call_feedback("Message du patch seul", ret_addr=0x0082E0AB)
            assert b"Message du patch seul" in (gdir / "feedback_log.txt").read_bytes()
            h2.call_frame(p_ingame=0)
            assert b"ingame=0\r\n" in (gdir / "game_state.txt").read_bytes()
            if v4:
                h2.uc.mem_map(0, PAGE)
                h2.call_menu_frame(0)
                assert b"menu_screen=none\r\n" in (gdir / "menu_state.txt").read_bytes()
        finally:
            h2.close_all()
    with tempfile.TemporaryDirectory(prefix="k2_telem_bad_open_") as td:
        gdir = Path(td)
        h2 = TelemetryHarness(orig_exe, gdir, [variant], fail_open=True)
        try:
            h2.run_startup()
            assert h2.chained_to_crt
            h2.call_feedback("Ignoré sans crash", ret_addr=0x0082E0AB)
            h2.tick = 9000
            h2.call_frame(p_ingame=0)
            assert not (gdir / "feedback_log.txt").exists()
            assert not (gdir / "game_state.txt").exists()
            assert not (gdir / "menu_state.txt").exists()
        finally:
            h2.close_all()

    print(f"{variant} OK (combiné + seul + échec ouverture)")


def _run_menu_suite(orig_exe: Path, variant: str) -> None:
    with tempfile.TemporaryDirectory(prefix="k2_telem_menu_") as tmp:
        root = Path(tmp)
        h = TelemetryHarness(orig_exe, root, list(K.COMBAT_LOG_ALL_IDS) + [variant])
        h.uc.mem_map(0, PAGE)
        menu_heap = 0x01000000
        h.uc.mem_map(menu_heap, 0x50000)
        manager, panels, modal, attr, skills, alert, other, creature, stats, ranks, rules, text_base = (
            menu_heap + off for off in (
                0x30000, 0x30100, 0x30200, 0x31000, 0x37000, 0x3D000,
                0x3E000, 0x3F000, 0x40000, 0x41000, 0x42000, 0x43000,
            )
        )

        def write(va: int, n: int) -> None:
            h.uc.mem_write(va, struct.pack("<I", n))

        def put_text(va: int, slot: int, value: str) -> None:
            address = text_base + slot * 0x400
            h.uc.mem_write(address, value.encode("cp1252") + b"\0")
            write(va, address)

        def panel(va: int, vtable: int, flags: int = 0x44) -> None:
            write(va, vtable)
            write(va + 0x48, flags)

        def sample(tick: int, mgr: int = manager) -> tuple[dict[str, str], bytes]:
            h.tick = tick
            h.call_menu_frame(mgr)
            raw = (root / "menu_state.txt").read_bytes()
            return parse_kv(raw.decode("cp1252")), raw

        try:
            h.run_startup()
            # Attributs au démarrage, avant la création du module et du HUD.
            write(T.VA_G_APP_MANAGER, 0)
            write(manager + 0x88, panels)
            write(manager + 0x8C, 2)
            write(manager + 0x94, modal)
            write(panels, attr)
            write(panels + 4, other)
            panel(attr, 0x9AA924)
            panel(other, 0x9A72AC, 0)
            write(attr + 0x4848, 3)
            write(attr + 0x484C, 14)
            put_text(attr + 0x450, 0, "Attributs")
            put_text(attr + 0xDA0 + 0xF0, 1, "Force")
            put_text(attr + 0x2030 + 0x178, 2, "Valider")
            write(attr + 0x25A0 + 0x48, 2)
            write(attr + 0x3080 + 0x48, 0x22)
            write(attr + 0x2030 + 0x48, 2)
            buf, size = h.allocs["telem_menu_buffer"]
            h.uc.mem_write(buf, b"\xCC" * size)
            kv, attr_raw = sample(0)
            assert kv["menu_screen"] == "abchrgen_p"
            assert kv["menu_title"] == "Attributs" and kv["menu_focus_index"] == "0"
            assert kv["menu_points"] == "3" and kv["menu_row_count"] == "6"
            assert (kv["menu_row_1_id"], kv["menu_row_1_label"], kv["menu_row_1_value"]) == ("str", "Force", "14")
            assert (kv["menu_row_1_min"], kv["menu_row_1_max"]) == ("8", "18")
            assert kv["control_STR_PLUS_BTN_enabled"] == "1" and kv["control_STR_MINUS_BTN_enabled"] == "0"
            assert kv["control_BTN_ACCEPT_label"] == "Valider" and kv["control_BTN_ACCEPT_enabled"] == "1"
            assert h.uc.mem_read(buf + len(attr_raw), 8) == b"\xCC" * 8
            assert sample(199)[1] == attr_raw

            # Alerte modale hors HUD, puis fermeture avec suppression du texte.
            panel(alert, 0x99E6A4)
            write(modal, alert)
            write(manager + 0x98, 1)
            put_text(alert + 0x168, 3, "Il reste des points.\r\n" + "é" * 600)
            kv, raw = sample(200)
            assert kv["menu_screen"] == "message_box"
            assert kv["menu_alert_text"] == ("Il reste des points.  " + "é" * 600)[:512]
            assert kv["tick"] == kv["snapshot_tick"] == "200"
            assert raw.endswith(b"snapshot_tick=200\r\n") and "menu_row_count" not in kv

            write(manager + 0x98, 0)
            write(attr + 0x4880, 1)
            write(attr + 0x4864, 13)
            kv, _ = sample(400)
            assert kv["menu_row_1_min"] == "13" and "menu_row_1_max" not in kv
            assert "menu_alert_text" not in kv

            # Compétences en cours de partie sous pause, HUD toujours absent.
            world = build_fake_world(h)
            h.uc.mem_write(world["p_srvint"] + T.OFF_SERVERINT_PAUSE_BYTE, b"\x02")
            write(panels, skills)
            panel(skills, 0x9AA714)
            write(skills + 0x68, creature)
            write(creature + 0x310, stats)
            write(stats + 0x90, ranks)
            h.uc.mem_write(ranks, bytes((3, 1, 0, 2, 0, 0, 0, 4)))
            write(M.VA_RULES, rules)
            write(rules + 0x123, 8)
            write(rules + 0x124, rules + 0x180)
            write(skills + 0x4CE8, 2)
            write(skills + 0x4CEC, 7)
            write(skills + 0x4CF8, 1)
            h.uc.mem_write(skills + 0x4CF0, bytes((1, 0, 0, 1, 0, 0, 0, 2)))
            put_text(skills + 0xEE8 + 0xF0, 4, "Informatique")
            put_text(skills + 0x17E0 + 0xF0, 5, "Premiers secours")
            write(skills + 0x2D18 + 0x48, 2)
            kv, _ = sample(600)
            assert kv["menu_screen"] == "skchrgen_p" and kv["menu_focus_index"] == "7"
            assert kv["menu_points"] == "2" and kv["menu_row_count"] == "8"
            assert (kv["menu_row_1_label"], kv["menu_row_1_value"], kv["menu_row_1_min"]) == ("Informatique", "3", "1")
            assert kv["menu_row_1_max"] == "4" and kv["menu_row_2_max"] == "2"
            assert kv["menu_row_8_id"] == "treat_injury" and kv["menu_row_8_value"] == "4"
            assert kv["control_COM_PLUS_BTN_enabled"] == "1"
            game = (root / "game_state.txt").read_bytes()
            if h.v5:
                assert parse_kv(game.decode("ascii")) == {
                    "tick": "600", "telemetry_version": "5", "ingame": "0", "leader_valid": "0",
                    "target_valid": "0", "camera_valid": "0", "snapshot_tick": "600",
                }
            else:
                assert game == b""

            panel(other, 0x9A5C84)
            kv, _ = sample(800)
            assert kv == {"tick": "800", "menu_version": "1", "menu_screen": "loadscreen_p", "snapshot_tick": "800"}
            write(other, 0x9F1234)
            assert sample(1000)[0]["menu_screen"] == "unknown"
            panel(other, 0x9A77E4)
            write(other + 0x68, 0x80002002)
            kv, _ = sample(1200)
            assert kv["menu_screen"] == "container_p" and kv["menu_object_id"] == str(0x80002002)
            panel(other, 0x99DCC4)
            kv, _ = sample(1400)
            assert kv["menu_screen"] == "hud" and "menu_object_id" not in kv
            write(manager + 0x8C, 0)
            assert sample(1600)[0]["menu_screen"] == "none"
            h.write_limit = 10
            kv, raw = sample(1800)
            assert len(raw) == 10 and "snapshot_tick" not in kv
            h.write_limit = None
            assert sample(2000, 0)[0]["menu_screen"] == "none"
            if h.v5:
                # Menu immobile sans clavier ni souris, puis écran de chargement.
                write(manager + 0x8C, 1)
                write(panels, other)
                panel(other, 0x9A597C)
                for tick in (2200, 2400, 2600):
                    menu, _ = sample(tick)
                    game = parse_kv((root / "game_state.txt").read_text("cp1252"))
                    assert menu["menu_screen"] == "mainmenu_p"
                    assert menu["snapshot_tick"] == game["snapshot_tick"] == str(tick)
                panel(other, 0x9A3FBC)
                assert sample(2800)[0]["menu_screen"] == "saveload_p"
        finally:
            h.close_all()
    print("menu_state OK (création sans HUD, pause, alerte, transition, fermeture et écriture partielle)")


def _run_camera_suite(orig_exe: Path, patches: list[str]) -> None:
    with tempfile.TemporaryDirectory(prefix="k2_telem_camera_") as tmp:
        root = Path(tmp)
        h = TelemetryHarness(orig_exe, root, patches)
        uc = h.uc
        uc.mem_map(0, PAGE)
        h.run_startup()
        try:
            world = build_fake_world(h)
            hud, gui, client, server = (
                world[key] for key in ("p_ingame", "p_cguimgr", "p_clint", "p_srvint")
            )
            module, camera, behavior, panels, modal, menu, ray = (
                HEAP_BASE + off for off in (0x4A000, 0x4A200, 0x4A600, 0x4A800, 0x4A900, 0x4AA00, 0x4AC00)
            )

            def put(va: int, n: int) -> None:
                uc.mem_write(va, struct.pack("<I", n))

            def snapshot(*, ingame: str = "1", screen: str = "hud") -> dict[str, str]:
                h.tick += 200
                h.call_menu_frame(gui)
                raw = (root / "game_state.txt").read_bytes()
                gs = parse_kv(raw.decode("cp1252"))
                ms = parse_kv((root / "menu_state.txt").read_bytes().decode("cp1252"))
                assert gs["telemetry_version"] == "5" and gs["ingame"] == ingame
                assert ms["menu_version"] == "1" and ms["menu_screen"] == screen
                assert gs["tick"] == gs["snapshot_tick"] == ms["tick"] == ms["snapshot_tick"] == str(h.tick)
                assert raw.endswith(f"snapshot_tick={h.tick}\r\n".encode())
                return gs

            def sample(expected: int | None, *, ingame: str = "1", screen: str = "hud") -> None:
                gs = snapshot(ingame=ingame, screen=screen)
                if expected is None:
                    assert gs["camera_valid"] == "0" and "camera_yaw_mrad" not in gs, gs
                else:
                    assert gs["camera_valid"] == "1" and int(gs["camera_yaw_mrad"]) == expected, gs
                    assert gs["leader_ox_milli"] == "-707" and gs["leader_oy_milli"] == "707", gs

            def native_yaw() -> int:
                # Exécute la seconde moitié de MouseDir avec un rayon au centre.
                # Le préfixe utilise le viewport et calcule les deux offsets, ici nuls.
                ebp = STACK_BASE + STACK_SIZE - 0x500
                put(ebp - 0x78, camera)
                put(ebp - 0x3C, 0)
                put(ebp - 0x38, 0)
                put(ebp + 4, STOP_VA)
                put(ebp + 8, ray)
                uc.reg_write(UC_X86_REG_EBP, ebp)
                uc.reg_write(UC_X86_REG_ESP, ebp - 0x7C)
                uc.emu_start(CAM.VA_CAMERA_MOUSE_DIR + 0xD0, STOP_VA, count=5000)
                assert uc.reg_read(UC_X86_REG_EIP) == STOP_VA
                x, y, _ = struct.unpack("<fff", uc.mem_read(ray, 12))
                return round(1000 * math.atan2(y, x))

            def quaternion(w: float, x: float, y: float, z: float) -> None:
                uc.mem_write(camera + CAM.OFF_CAMERA_QUATERNION, struct.pack("<ffff", w, x, y, z))

            put(world["p_swguimgr"] + CAM.OFF_SWGUIMGR_INGAME, hud)
            put(client + CAM.OFF_CLIENTINT_MODULE, module)
            put(module + CAM.OFF_MODULE_CAMERA, camera)
            put(camera, CAM.VT_CAMERA)
            put(camera + 0x98, 1)  # présence de scène
            put(camera + 0x1B8, behavior)
            put(behavior, CAM.VT_CHASE_CAMERA)
            put(hud, CAM.VT_HUD)
            put(hud + 0x48, 4)
            put(gui + 0x88, panels)
            put(gui + 0x8C, 1)
            put(gui + 0x94, modal)
            put(panels, hud)
            put(menu, 0x9A72AC)
            put(menu + 0x48, 4)
            put(modal, menu)
            uc.mem_write(server + T.OFF_SERVERINT_PAUSE_BYTE, b"\x00")

            # Un axe de tangage détermine +X/+Y/-X/-Y avec différents Z.
            for yaw in (0.0, math.pi / 4, math.pi / 2, math.pi, -math.pi / 2, -2.4):
                for pitch in (0.5, 1.1):
                    half = pitch / 2
                    quaternion(math.cos(half), math.sin(yaw) * math.sin(half),
                               -math.cos(yaw) * math.sin(half), 0.0)
                    observed = native_yaw()
                    assert observed == round(1000 * yaw), (yaw, observed)
                    sample(observed)
            quaternion(0.5, 0.5, 0.5, 0.5)  # z du quaternion non nul
            sample(native_yaw())
            for w in (1.0, 0.0, float("nan"), float("inf")):
                quaternion(w, 0.0, 0.0, 0.0)
                sample(None)
            quaternion(math.sqrt(0.5), 0.0, -math.sqrt(0.5), 0.0)
            sample(0)

            # Overlay fade_p (0x9A044C, flags=0x45) au-dessus du HUD dans la liste générale (cas réel 001ebo).
            fade = HEAP_BASE + 0x4B200
            put(fade, M.VT_FADE)
            put(fade + 0x48, 0x45)
            put(hud + 0x48, 0x45)
            put(panels + 4, fade)
            put(gui + 0x8C, 2)
            sample(0, screen="hud")
            # Sous-panneau HUD embarqué (ex. +0xD588) au-dessus du HUD.
            sub_hud = hud + 0xD588
            put(sub_hud, 0x0099DC00)
            put(sub_hud + 0x48, 0x45)
            put(panels + 4, sub_hud)
            put(panels + 8, fade)
            put(gui + 0x8C, 3)
            sample(0, screen="unknown")
            put(gui + 0x8C, 1)

            put(gui + 0x98, 1)
            sample(None, screen="inventory_p")
            put(gui + 0x98, 0)
            for key, screen, vtable in (("p_guidlg", "dialog_p", 0x9A7C24), ("p_guicomp", "computer_p", 0x9A7F3C)):
                dlg = world[key]
                put(dlg, vtable)
                put(dlg + 0x48, 4)
                put(modal, dlg)
                put(gui + 0x98, 1)
                h.open_panels.add(dlg)
                sample(None, screen=screen)
                h.open_panels.remove(dlg)
                put(gui + 0x98, 0)

            uc.mem_write(server + T.OFF_SERVERINT_PAUSE_BYTE, b"\x01")
            sample(None)
            uc.mem_write(server + T.OFF_SERVERINT_PAUSE_BYTE, b"\x00")
            put(behavior, 0x009A8438)  # caméra de dialogue
            sample(None)
            put(behavior, CAM.VT_CHASE_CAMERA)
            movie_wrapper, movie_inner = HEAP_BASE + 0x4AD00, HEAP_BASE + 0x4AE00
            put(client + CAM.OFF_CLIENTINT_MOVIE_PLAYER, movie_wrapper)
            put(movie_wrapper, movie_inner)
            put(movie_inner + CAM.OFF_MOVIE_PLAYING, 1)
            sample(None)
            put(movie_inner + CAM.OFF_MOVIE_PLAYING, 0)
            sample(0)

            model, model_vt, animation_query = HEAP_BASE + 0x4AF00, HEAP_BASE + 0x4B000, STUB_PAGE + 0x1000
            put(module + 0x130, model)
            put(model, model_vt)
            put(model_vt + 0x1C, animation_query)
            uc.mem_write(animation_query, b"\xB8\x01\x00\x00\x00\xC2\x0C\x00")
            sample(None)  # modèle animé, avec le HUD et la caméra de suivi encore présents
            put(module + 0x130, 0)

            put(camera + 0x98, 0)
            sample(None)
            put(camera + 0x98, 1)
            put(module + CAM.OFF_MODULE_CAMERA, 0)
            sample(None)
            put(module + CAM.OFF_MODULE_CAMERA, camera)
            put(gui + 0x8C, 0)
            sample(None, screen="none")  # le hook commun récrit sans HUD actif
            put(gui + 0x8C, 1)
            sample(0)
            put(client + CAM.OFF_CLIENTINT_STARTING_MODULE, 1)
            sample(None, ingame="0")
            put(client + CAM.OFF_CLIENTINT_STARTING_MODULE, 0)
            put(client + CAM.OFF_CLIENTINT_MODULE, 0)
            sample(None, ingame="0")
            put(client + CAM.OFF_CLIENTINT_MODULE, module)
            sample(0)

            # Exécute GetPlayerCreature et son cache natifs, avec la table d'objets simulée.
            del h.engine_hooks[T.VA_CLIENT_GET_PLAYER]
            h.engine_hooks[0x0073F550] = "client_get_object"  # GetCreatureByObjectId
            t3_oid, atton_oid = 0x80000003, 0x80004002
            atton_client, atton_server = HEAP_BASE + 0x4B400, world["p_party1"]
            t3_tag = HEAP_BASE + 0x4B440
            uc.mem_write(t3_tag, b"t3m4\0")
            put(h.mock_leader_va + T.OFF_OBJ_TAG, t3_tag)
            h.mock_client_objects[t3_oid] = (h.mock_client_leader_va, h.mock_leader_va)
            h.mock_client_objects[atton_oid] = (atton_client, atton_server)
            put(client + 0x20, t3_oid)
            state = snapshot()
            assert (state["leader_tag"], state["leader_id"], state["target_id"]) == (
                "t3m4", str(t3_oid), str(0x80002002),
            )

            put(client + 0x20, atton_oid)
            h.mock_client_leader_va, h.mock_leader_va = atton_client, atton_server
            state = snapshot()
            assert state["leader_tag"] == state["party1_name"] == "atton"
            assert state["leader_id"] == str(atton_oid) and state["target_id"] == str(0x80002002)
            assert snapshot()["leader_id"] == str(atton_oid)  # même OID, cache natif

            tag = struct.unpack("<I", uc.mem_read(atton_server + T.OFF_OBJ_TAG, 4))[0]
            for empty_tag in (0, t3_tag + len(b"t3m4")):
                put(atton_server + T.OFF_OBJ_TAG, empty_tag)
                state = snapshot()
                assert state["leader_id"] == str(atton_oid) and "leader_tag" not in state
            put(atton_server + T.OFF_OBJ_TAG, tag)

            for invalid in (0, 0x80000000, T.OID_INVALID, T.OID_INVALID | 0x80000000):
                # Résolution simulée malgré la sentinelle pour éprouver le garde d'export.
                h.mock_client_objects[invalid] = (atton_client, atton_server)
                put(client + 0x20, invalid)
                state = snapshot()
                assert state["leader_tag"] == "atton" and "leader_id" not in state

            put(client + 0x20, atton_oid)
            h.mock_leader_va = 0
            state = snapshot()
            assert state["leader_valid"] == "0" and "leader_tag" not in state and "leader_id" not in state
            h.mock_leader_va = atton_server
            assert snapshot()["leader_id"] == str(atton_oid)
            put(client + CAM.OFF_CLIENTINT_STARTING_MODULE, 1)
            state = snapshot(ingame="0")
            assert state["leader_valid"] == "0" and "leader_tag" not in state and "leader_id" not in state
        finally:
            h.close_all()

    print(f"Télémétrie v5 : caméra, identité contrôlée et invalidation OK ({'avec journal' if len(patches) > 1 else 'seul'}).")


def _run_bubble_suite(orig_exe: Path, patches: list[str]) -> None:
    for fail_open in (False, True):
        with tempfile.TemporaryDirectory(prefix="k2_telem_bubbles_") as tmp:
            root = Path(tmp)
            h = TelemetryHarness(orig_exe, root, patches, fail_open=fail_open)
            path = root / "feedback_log.txt"
            try:
                h.run_startup()
                h.call_bubble("")
                h.call_bubble("Une brèche !\r\nActionnez le levier.")
                h.call_feedback("Objet récupéré", 0x0082E0AB)
                h.call_bubble("Événement autonome.")
                h.call_bubble("Événement autonome.")

                h.fail_alloc = True
                h.call_bubble("Cette allocation échoue.")
                h.fail_alloc = False
                h.write_limit = 137
                long_text = "éàœç " * 2048 + "fin"
                h.call_bubble(long_text)
                h.write_limit = 0
                h.call_bubble("Cette écriture ne progresse pas.")
                h.write_limit = None
                h.call_bubble("Retour à la normale.")

                if fail_open:
                    assert not path.exists()
                else:
                    prefix = "[19:30:45] [BULLE] "
                    expected = [
                        prefix + "Une brèche !  Actionnez le levier.",
                        "[19:30:45] Objet récupéré",
                        prefix + "Événement autonome.",
                        prefix + "Événement autonome.",
                        prefix + long_text,
                        prefix + "Retour à la normale.",
                    ]
                    assert path.read_bytes() == ("\r\n".join(expected) + "\r\n").encode("cp1252")
                    feedback_handle = next(k for k, f in h.files.items() if Path(f.name) == path)
                    assert h.flushes[feedback_handle] == 7  # cinq bulles, un feedback et une écriture sans progrès
            finally:
                h.close_all()
    print("Bulles intégrales, ordre, répétitions, CP1252, échecs récupérables et retour UI validés.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Test Unicorn du module telemetry_dev")
    parser.add_argument("--exe", type=Path, default=K.DEFAULT_EXE.with_name(K.DEFAULT_EXE.name + ".orig"))
    args = parser.parse_args()
    if not args.exe.exists():
        print(f"Backup vanilla introuvable : {args.exe}", file=sys.stderr)
        return 2
    run_suite(args.exe)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
