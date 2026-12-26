"""Exercise the compiled D3 helper against original Steam/Aspyr item routines."""

import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from pefile import PE
from pykotor.resource.formats.ncs import read_ncs
from pykotor.resource.formats.twoda import read_2da
from pykotor.resource.generics.uti import read_uti
from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32, Uc
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP

from verifier_bug008 import INVALID, run_ncs


ROOT = Path(__file__).resolve().parents[3]
MOD = ROOT / "mods" / "overhaul"
STAGE = MOD / "_compile_stage"
ARMOR = 0x1001000
UNDERLAY = 0x1002000
STATS = 0x1003000
CREATURE = 0x1004000
BASE_ROW = 0x1006000
PROP_DISPATCH = 0x1009000
PROP_HANDLERS = 0x100A000
STACK = 0x1020000
STOP = 0x1022000
PROP_SIZE = 0x1C
PARTY_MEMBER = 11


class ArmorAssembly:
    def __init__(self, exe):
        data = exe.read_bytes()
        assert sha256(data).hexdigest() == "6a522e71631dcee93467bd2010f3b23d9145326e1e2e89305f13ab104dbbffef"
        image = PE(data=data)
        base = image.OPTIONAL_HEADER.ImageBase
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        self.cpu.mem_map(base, (image.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
        self.cpu.mem_write(base, image.get_memory_mapped_image())
        self.cpu.mem_map(0x1000000, 0x100000)
        self.heap = 0x1030000
        self.write(0xA1B4A4, 0x1007000)
        self.write(STATS + 0x24, CREATURE)
        self.write(CREATURE + 0x1150, 0x1008000)
        self.write(PROP_DISPATCH + 4, PROP_HANDLERS)
        self.write(PROP_HANDLERS + 4 * 68, 0x5B2B70)
        self.calls = {
            0x919723: (0, self.allocate),
            0x91DBA0: (0, self.memcpy),
            0x9196FD: (0, lambda *_: 0),
            0x6FDAF0: (4, lambda dest, *_: self.vm_pop(dest, ARMOR)),
            0x6FD9A0: (4, lambda dest, *_: self.vm_pop(dest, self.query)),
            0x51C0E0: (4, lambda obj, *_: obj),
            0x6FD9C0: (4, self.vm_push),
            0x6DAA00: (4, lambda *_: 0),
            0x6D0620: (4, lambda *_: ARMOR),
            0x6046C0: (0, lambda *_: 1),
            0x6D6E30: (0, lambda *_: BASE_ROW),
        }
        self.cpu.hook_add(UC_HOOK_CODE, self.intercept)

    def write(self, addr, value):
        self.cpu.mem_write(addr, struct.pack("<I", value))

    def read(self, addr):
        return int.from_bytes(self.cpu.mem_read(addr, 4), "little")

    def allocate(self, size, *_):
        address = self.heap
        self.heap += max(16, (size + 15) & ~15)
        return address

    def memcpy(self, dest, source, size):
        if size:
            self.cpu.mem_write(dest, bytes(self.cpu.mem_read(source, size)))
        return dest

    def vm_pop(self, address, value):
        self.write(address, value)
        return 1

    def vm_push(self, value, *_):
        self.query_result = value
        return 1

    def intercept(self, cpu, addr, size, _):
        if addr in self.calls:
            arg_bytes, callback = self.calls[addr]
            sp = cpu.reg_read(UC_X86_REG_ESP)
            cpu.reg_write(UC_X86_REG_EAX, callback(*(self.read(sp + n) for n in (4, 8, 12))))
            self.write(sp + arg_bytes, self.read(sp))
            cpu.reg_write(UC_X86_REG_ESP, sp + arg_bytes)
            # Only the external services are replaced. The return executes at the
            # plain RET helper, leaving the original code and calling convention intact.
            cpu.reg_write(UC_X86_REG_EIP, STOP + 1)

    def call(self, routine, this, *args):
        self.cpu.mem_write(STOP + 1, b"\xc3")
        self.cpu.reg_write(UC_X86_REG_ESP, STACK)
        self.cpu.reg_write(UC_X86_REG_ECX, this)
        for offset, value in enumerate((STOP, *args)):
            self.write(STACK + 4 * offset, value)
        self.cpu.emu_start(routine, STOP, count=12000)
        assert self.cpu.reg_read(UC_X86_REG_EIP) == STOP
        return self.cpu.reg_read(UC_X86_REG_EAX)

    def load(self, obj, props):
        self.cpu.mem_write(obj, bytes(0x400))
        address = self.allocate(PROP_SIZE * len(props))
        self.write(obj + 0x28C, len(props))
        self.write(obj + 0x294, address)
        for index, (prop, cost) in enumerate(props):
            self.cpu.mem_write(address + PROP_SIZE * index, struct.pack("<H4xH9xBH8x", prop, cost, 255, 0))

    def has_property(self, prop):
        self.query = prop
        self.query_result = None
        self.call(0x6806A0, 0, 0, 2)
        assert self.query_result in (0, 1)
        return self.query_result

    def dex_admitted(self, cap, dex):
        self.cpu.mem_write(BASE_ROW + 0xAD, bytes([cap]))
        self.cpu.mem_write(STATS + 0xF0, bytes([dex]))
        return self.call(0x6B5DB0, STATS, 1) & 255

    def recalculate_properties(self):
        self.write(ARMOR + 0x2EC, 0)
        props = self.read(ARMOR + 0x294)
        for index in range(self.read(ARMOR + 0x28C)):
            entry = props + index * PROP_SIZE
            self.call(0x5AAA10, PROP_DISPATCH, ARMOR, entry, 0, 0, 0)


class Actor:
    def __init__(self, engine, armor, dex):
        self.engine, self.armor, self.dex = engine, armor, dex
        self.trace = []

    def action(self, name, args):
        if name == "GetFirstPC":
            return PARTY_MEMBER
        if name == "GetItemInSlot":
            assert args == [1, PARTY_MEMBER]
            return ARMOR if self.armor else INVALID
        if name == "GetIsObjectValid":
            return args[0] == ARMOR
        if name == "GetBaseItemType":
            return self.armor.base_item
        if name == "GetTag":
            return self.armor.tag
        if name == "GetStringLowerCase":
            return args[0].lower()
        if name == "GetItemHasItemProperty":
            assert args[0] == ARMOR
            return self.engine.has_property(args[1])
        if name == "GetAbilityModifier":
            assert args == [1, PARTY_MEMBER]
            return self.dex
        if name == "SetLocalNumber":
            assert args[0] == PARTY_MEMBER
            self.trace.append(tuple(args[1:]))
            return None
        raise AssertionError((name, args))


def compile_harness():
    with TemporaryDirectory(prefix="_verify_d3_", dir=MOD) as scratch:
        work = Path(scratch)
        for name in ("nwnnsscomp.exe", "nwscript.nss", "ov_inc_core.nss", "ov_inc_droids.nss"):
            shutil.copyfile(STAGE / name, work / name)
        source = work / "d3_harness.nss"
        source.write_text('''#include "ov_inc_core"
void main() {
    object oPC = GetFirstPC();
    int nDex = GetAbilityModifier(ABILITY_DEXTERITY, oPC);
    SetLocalNumber(oPC, 12, Ov_GetArmorDexCap(oPC));
    SetLocalNumber(oPC, 13, Ov_GetEchaniDexCompensation(oPC, nDex));
}
''', encoding="ascii")
        subprocess.run([str(work / "nwnnsscomp.exe"), "-c", source.name, "-o", "d3_harness.ncs"],
                       cwd=work, check=True, capture_output=True)
        return read_ncs(work / "d3_harness.ncs").instructions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", type=Path)
    engine = ArmorAssembly(parser.parse_args().exe)
    instructions = compile_harness()
    override = MOD / "Override"
    baseitems = read_2da(override / "baseitems.2da")

    def item(name):
        return read_uti(override / f"{name}.uti")

    def property_data(uti):
        return [(p.property_name, p.cost_value) for p in uti.properties]

    def check(label, armor, dex, expected):
        engine.recalculate_properties()
        actual = run_ncs(instructions, Actor(engine, armor, dex))
        assert actual == [(12, expected[0]), (13, expected[1])], (label, actual, expected)
        if armor:
            cap = int(baseitems.get_row(armor.base_item).get_string("dexbonus"))
            assert engine.dex_admitted(cap, dex) == min(dex, expected[0]), label
        print(f"{label}: cap {expected[0]:+d}, compensation {expected[1]:+d}")

    ordinary = item("a_medium_07")
    intrinsic = item("a_medium_05")
    one = item("u_a_unde_05")
    two = item("u_a_unde_23")
    engine.load(ARMOR, property_data(ordinary))
    check("ordinary before mount", ordinary, 10, (5, 5))
    for underlay, bonus in ((one, 1), (two, 2)):
        engine.load(UNDERLAY, property_data(underlay))
        engine.call(0x615D60, ARMOR, UNDERLAY, 1)
        check(f"ordinary with underlay +{bonus}", ordinary, 10, (5 + bonus, 5 - bonus))
        engine.call(0x615E90, ARMOR, UNDERLAY, 1)
        check(f"ordinary after removing +{bonus}", ordinary, 10, (5, 5))
    engine.load(ARMOR, property_data(intrinsic))
    check("intrinsic", intrinsic, 13, (9, 4))
    engine.call(0x615D60, ARMOR, UNDERLAY, 1)
    check("intrinsic and underlay combined", intrinsic, 13, (11, 2))
    check("no compensation below effective cap", intrinsic, 10, (11, 0))
    engine.call(0x615E90, ARMOR, UNDERLAY, 1)
    check("intrinsic after removing underlay", intrinsic, 13, (9, 4))
    check("no armor", None, 13, (-1, 0))

    # Pre-D3 copies can have identical property IDs with different native amounts.
    # The public boolean cannot tell which amount was saved on the equipped armor.
    for bonus in (1, 2):
        engine.load(ARMOR, property_data(ordinary))
        engine.load(UNDERLAY, [(68, bonus), (0, 1), (27, 1)])
        engine.call(0x615D60, ARMOR, UNDERLAY, 1)
        engine.recalculate_properties()
        assert run_ncs(instructions, Actor(engine, ordinary, 10)) == [(12, 5), (13, 5)]
        assert engine.dex_admitted(5, 10) == 5 + bonus
    print("Pre-D3 underlays: unmarked amounts 1 and 2 are indistinguishable to NWScript")


if __name__ == "__main__":
    main()
