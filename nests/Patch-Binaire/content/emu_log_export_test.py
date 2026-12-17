"""Émule le démarrage et les chemins natifs du journal sur un disque temporaire."""

from __future__ import annotations

import argparse
import struct
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory

from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32, Uc
from unicorn import x86_const as x86

import combat_log_patches as C
import k2_injector as K


class ExportSession:
    """Image mémoire neuve à chaque lancement, disque partagé entre les sessions."""

    executable = rb"C:\Steam Library\Knights of the Old Republic II\swkotor2.exe"
    stack = 0x02010000
    scratch = 0x02000000
    manager = scratch + 0x2000
    history = scratch + 0x4000
    live_call = 0x008175DB
    replay_args = 0x005FCE2B
    replay_return = 0x005FCE50
    handle = 0x100

    def __init__(self, pe, arena, directory, tick, *, fail=None):
        self.uc = Uc(UC_ARCH_X86, UC_MODE_32)
        self.uc.mem_map(pe.image_base, pe.size_of_image)
        for section in pe.sections:
            if section.raw_size:
                raw = pe.data[section.raw_ptr:section.raw_ptr + section.raw_size]
                self.uc.mem_write(pe.image_base + section.virtual_address, bytes(raw))
        self.uc.mem_map(self.scratch, 0x10000)
        self.uc.mem_map(self.stack, 0x10000)
        iat = pe.find_iat_imports({
            "GetLastError", "SetLastError", "GetModuleFileNameA", "CreateFileA", "CopyFileA",
            "GetSystemTimeAsFileTime", "GetCurrentProcessId", "SetEndOfFile", "CloseHandle",
            "GetLocalTime", "WriteFile", "FlushFileBuffers",
        })
        self.api_by_address = {}
        for index, (key, address) in enumerate(iat.items()):
            shim = self.scratch + index * 0x10
            self.write_word(address, shim)
            self.api_by_address[shim] = key.partition("!")[2]
        allocations = {label: va for label, va, _size in arena.allocations}
        self.api_by_address.update({
            0x0073F750: "GetGuiManager",
            0x007337C0: "AssignString",
            0x00733570: "ConstructString",
            0x00733780: "DestroyString",
            0x00733B60: "CompareString",
            allocations["fn_update_hud_live"]: "HudCallback",
        })
        self.uc.hook_add(UC_HOOK_CODE, self.dispatch)
        self.write_word(self.manager + 0x118, self.history)
        self.string_pool = self.scratch + 0x6000
        self.strings = {}
        self.hud_messages = []

        self.entry = pe.image_base + struct.unpack_from("<I", pe.data, pe.opt_off + 0x10)[0]
        assert self.entry == allocations["stub_combat_log_startup"]
        self.handle_slot = allocations["log_file_handle"]
        self.directory = directory
        self.log = directory / "combat_log.txt"
        self.backup = directory / f"combat_log.previous-{tick:016X}-00001234.bak"
        self.tick = tick
        self.fail = fail
        self.calls = []
        self.last_error = 123
        self.stream = None

    def read_word(self, address):
        return struct.unpack("<I", self.uc.mem_read(address, 4))[0]

    def write_word(self, address, value):
        self.uc.mem_write(address, struct.pack("<I", value))

    def cstring(self, address):
        return bytes(self.uc.mem_read(address, 512)).split(b"\0", 1)[0] if address else b""

    def set_string(self, address, text):
        if text not in self.strings:
            assert self.string_pool + len(text) + 512 < self.stack
            self.strings[text] = self.string_pool
            self.uc.mem_write(self.string_pool, text + b"\0")
            self.string_pool += len(text) + 1
        self.uc.mem_write(address, struct.pack("<II", self.strings[text], len(text)))

    def path(self, address):
        name = bytes(self.uc.mem_read(address, C.LOG_PATH_CAPACITY)).split(b"\0", 1)[0].decode("ascii")
        path = PureWindowsPath(name)
        assert path.parent == PureWindowsPath(self.executable.decode("ascii")).parent, path
        return self.directory / path.name

    def dispatch(self, uc, address, _size, _data):
        name = self.api_by_address.get(address)
        if name is None:
            return
        if address >= self.scratch:
            self.calls.append(name)  # Appels disque et Win32, hors shims moteur.
        stack = uc.reg_read(x86.UC_X86_REG_ESP)
        method = getattr(self, name)
        count = method.__code__.co_argcount - 1
        args = [self.read_word(stack + 4 + 4 * index) for index in range(count)]
        result = method(*args)
        uc.reg_write(x86.UC_X86_REG_EAX, result)
        uc.reg_write(x86.UC_X86_REG_ECX, 0xDDDDDDDD)
        uc.reg_write(x86.UC_X86_REG_EDX, 0xEEEEEEEE)
        uc.reg_write(x86.UC_X86_REG_EIP, self.read_word(stack))
        uc.reg_write(x86.UC_X86_REG_ESP, stack + 4 + count * 4)

    def GetLastError(self):
        return self.last_error

    def SetLastError(self, code):
        self.last_error = code
        return 0

    def GetModuleFileNameA(self, module, buffer, size):
        assert module == 0 and size == C.LOG_PATH_CAPACITY
        self.uc.mem_write(buffer, self.executable + b"\0")
        return len(self.executable)

    def CreateFileA(self, filename, access, sharing, security, disposition, attributes, template):
        assert (access, sharing, security, disposition, attributes, template) == (0xC0000000, 1, 0, 4, 0x80, 0)
        assert self.path(filename) == self.log and self.stream is None
        if self.fail == "open":
            self.last_error = 32
            return 0xFFFFFFFF
        existed = self.log.exists()
        self.stream = self.log.open("r+b" if existed else "w+b")
        self.last_error = 183 if existed else 0
        return self.handle

    def GetSystemTimeAsFileTime(self, destination):
        self.uc.mem_write(destination, struct.pack("<Q", self.tick))
        return 0

    def GetCurrentProcessId(self):
        return 0x1234

    def CopyFileA(self, source, destination, fail_if_exists):
        assert self.stream is not None and self.stream.tell() == 0
        assert self.path(source) == self.log and self.path(destination) == self.backup
        assert fail_if_exists == 1
        if self.fail == "copy":
            return 0
        with self.backup.open("xb") as output:
            output.write(self.log.read_bytes())
        return 1

    def SetEndOfFile(self, handle):
        assert handle == self.handle and self.stream.tell() == 0
        assert self.backup.read_bytes() == self.log.read_bytes()
        if self.fail == "truncate":
            return 0
        self.stream.truncate(0)
        return 1

    def CloseHandle(self, handle):
        assert handle == self.handle and self.stream is not None
        self.stream.close()
        self.stream = None
        return 1

    def GetLocalTime(self, destination):
        self.uc.mem_write(destination, struct.pack("<8H", 2026, 12, 1, 14, 9, 8, 7, 0))
        return 0

    def WriteFile(self, handle, buffer, count, written, overlapped):
        assert handle == self.handle and overlapped == 0
        size = self.stream.write(self.uc.mem_read(buffer, count))
        self.write_word(written, size)
        return 1

    def FlushFileBuffers(self, handle):
        assert handle == self.handle
        self.stream.flush()
        return 1

    def GetGuiManager(self):
        return self.manager

    def AssignString(self, source):
        destination = self.uc.reg_read(x86.UC_X86_REG_ECX)
        self.uc.mem_write(destination, bytes(self.uc.mem_read(source, 8)))
        return destination

    def ConstructString(self, source):
        destination = self.uc.reg_read(x86.UC_X86_REG_ECX)
        self.set_string(destination, self.cstring(source))
        return destination

    def DestroyString(self):
        return 0

    def CompareString(self, source):
        destination = self.uc.reg_read(x86.UC_X86_REG_ECX)
        return int(self.cstring(self.read_word(destination)) != self.cstring(source))

    def HudCallback(self, manager, message):
        assert manager == self.manager
        self.hud_messages.append(self.cstring(self.read_word(message)))
        return 0

    def start(self):
        initial = {
            x86.UC_X86_REG_EAX: 0x11111111, x86.UC_X86_REG_ECX: 0x22222222,
            x86.UC_X86_REG_EDX: 0x33333333, x86.UC_X86_REG_EBX: 0x44444444,
            x86.UC_X86_REG_EBP: 0x55555555, x86.UC_X86_REG_ESI: 0x66666666,
            x86.UC_X86_REG_EDI: 0x77777777, x86.UC_X86_REG_EFLAGS: 0x647,
            x86.UC_X86_REG_ESP: self.stack + 0x8000,
        }
        for register, value in initial.items():
            self.uc.reg_write(register, value)
        assert self.read_word(self.handle_slot) == 0 and self.calls == []
        self.uc.emu_start(self.entry, C.LOG_ORIGINAL_ENTRY, count=20000)
        assert self.uc.reg_read(x86.UC_X86_REG_EIP) == C.LOG_ORIGINAL_ENTRY
        assert all(self.uc.reg_read(register) == value for register, value in initial.items())
        assert self.last_error == 123

    def line(self, message, *, replay=False):
        stack = self.stack + 0x8000
        frame = stack + 0x400
        self.uc.reg_write(x86.UC_X86_REG_EBP, frame)
        if replay:
            # La boucle de chargement a décodé MSG, TYPE et COOR dans ces locales.
            self.set_string(frame - 0xA8, message)
            self.uc.mem_write(frame - 0xA9, b"\x05")
            self.write_word(frame - 0x60, 0x12345678)
            self.write_word(frame - 0x164, 0)
            entry, stop, returned_stack = self.replay_args, self.replay_return, stack
        else:
            # Un appel normal du moteur à AddCombatMessage, avec ses trois arguments.
            message_ptr = frame - 0xA8
            self.set_string(message_ptr, message)
            self.uc.mem_write(stack, struct.pack("<III", message_ptr, 0x12345678, 5))
            entry, stop, returned_stack = self.live_call, self.live_call + 5, stack + 12
        self.uc.reg_write(x86.UC_X86_REG_ESP, stack)
        self.uc.reg_write(x86.UC_X86_REG_ECX, self.manager)
        self.uc.reg_write(x86.UC_X86_REG_EFLAGS, 0x202)
        self.uc.emu_start(entry, stop, count=40000)
        assert self.uc.reg_read(x86.UC_X86_REG_EIP) == stop
        assert self.uc.reg_read(x86.UC_X86_REG_ESP) == returned_stack

    def load_history(self, messages):
        self.write_word(self.manager + 0x124, 0)
        for message in messages:
            self.line(message, replay=True)

    def native_history(self):
        count = self.read_word(self.manager + 0x124)
        return [self.cstring(self.read_word(self.history + index * 16)) for index in range(count)]


def main(exe):
    K._load_external_patches()
    pe = K.PE32Image.from_file(exe)
    build = K.KNOWN_BUILDS[K.sha256_bytes(pe.data)]
    arena = K.PatchArena(pe, pe.add_section(".ovpatch", size=0x4000))
    for patch_id in K.COMBAT_LOG_ALL_IDS:
        K.PATCH_REGISTRY[patch_id].apply_fn(pe, arena, build)

    with TemporaryDirectory(prefix="k2-log-export-test-") as temp:
        directory = Path(temp)
        log = directory / "combat_log.txt"
        previous = b"Anciennes lignes\r\n"
        log.write_bytes(previous)
        backups = []
        timestamp = b"[09:08:07] "
        identical = b"Un critique confirme"
        enhanced = b"[CRIT] " + identical
        export_line = timestamp + enhanced + b"\r\n"
        saved = [identical] + [f"Ancienne ligne {index}".encode() for index in range(C.HISTORY_CAP - 1)]
        for launch, tick in enumerate((0x01DC010203040506, 0x01DC010203040607)):
            session = ExportSession(pe, arena, directory, tick)
            session.start()
            try:
                assert log.read_bytes() == b""
                assert session.backup.read_bytes() == previous
                assert session.calls.index("CopyFileA") < session.calls.index("SetEndOfFile")
                assert session.read_word(session.handle_slot) == session.handle
                written = b""
                if launch:
                    session.line(identical)
                    written = export_line
                for history in (saved, [identical, b"Deuxieme sauvegarde"], [identical, identical]):
                    before_hud = len(session.hud_messages)
                    before_disk = session.calls.copy()
                    session.load_history(history)
                    expected_history = [enhanced if msg == identical else msg for msg in history]
                    assert session.native_history() == expected_history
                    assert session.hud_messages[before_hud:] == expected_history
                    assert session.calls == before_disk and log.read_bytes() == written, "Historique rechargé exporté"
                    session.line(identical)
                    written += export_line
                    assert log.read_bytes() == written and session.hud_messages[-1] == enhanced
                    assert session.native_history() == (expected_history + [enhanced])[-C.HISTORY_CAP:]
                for operation in ("CreateFileA", "CopyFileA", "SetEndOfFile"):
                    assert session.calls.count(operation) == 1
                assert session.calls.count("FlushFileBuffers") == 3 + launch
                backups.append((session.backup, previous))
                previous = written
            finally:
                session.stream.close()
        assert all(path.read_bytes() == contents for path, contents in backups)
        print("2 lancements, 3 chargements chacun : archives et reset conservés, historique et HUD transmis.")
        print("Export sans réinjection, y compris 512 entrées chargées, et ajout des lignes réelles identiques.")

        for tick, failure in enumerate(("open", "copy", "truncate"), 1):
            session = ExportSession(pe, arena, directory, tick, fail=failure)
            session.start()
            assert session.read_word(session.handle_slot) == 0 and session.stream is None
            assert session.backup.exists() == (failure == "truncate")
            if session.backup.exists():
                assert session.backup.read_bytes() == previous
            calls_at_start = session.calls.copy()
            session.line(b"Premier message apres echec")
            session.line(b"Deuxieme message apres echec")
            assert log.read_bytes() == previous and session.calls == calls_at_start
        print("Échecs d’ouverture, de copie et de troncature : ancien fichier intact, aucun nouvel essai.")

        absent = directory / "premier_lancement"
        absent.mkdir()
        session = ExportSession(pe, arena, absent, 4)
        session.start()
        try:
            assert session.log.read_bytes() == b"" and not session.backup.exists()
            assert "CopyFileA" not in session.calls and "SetEndOfFile" not in session.calls
            session.line(b"Fichier cree avant la premiere entree")
            assert session.log.read_bytes() == timestamp + b"Fichier cree avant la premiere entree\r\n"
        finally:
            session.stream.close()
        print("Journal absent : création immédiate au lancement puis export normal.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=K.DEFAULT_EXE.with_suffix(".exe.orig"))
    main(parser.parse_args().exe)
