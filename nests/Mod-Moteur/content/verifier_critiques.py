"""Compiler le vrai résolveur et exercer ses branches avec des actions moteur simulées."""

import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from pykotor.resource.formats.ncs import read_ncs

from verifier_bug008 import run_ncs


ROOT = Path(__file__).resolve().parents[3]
MOD = ROOT / "mods" / "overhaul"
STAGE = MOD / "_compile_stage"
WEAPON, VICTIM = 16, 10


class Encounter:
    def __init__(self, *, roll=2, contact=True, immune=False, weapon_properties=(), mode=0,
                 total_dealt=30, by_type=None):
        self.roll = roll
        self.contact = contact
        self.immune = immune
        self.properties = set(weapon_properties)
        self.mode = mode
        self.total_dealt = total_dealt
        self.by_type = dict(by_type or {})
        self.trace = []
        self.flags = {}

    def action(self, name, args):
        if name == "GetTotalDamageDealt":
            return self.total_dealt
        if name == "GetDamageDealtByType":
            return self.by_type.get(args[0], -1)
        if name == "GetScriptParameter":
            return self.mode
        if name == "GetFirstPC":
            return VICTIM
        if name == "GetIsPlayerMadeCharacter":
            return True
        if name == "GetIsDead":
            return False
        if name == "GetIsObjectValid":
            return True
        if name == "GetItemInSlot":
            return WEAPON
        if name == "d20":
            self.trace.append(("threat", self.roll))
            return self.roll
        if name == "GetIsImmune":
            assert args[0] == VICTIM and args[1] == 31
            return self.immune
        if name in ("TouchAttackMelee", "TouchAttackRanged"):
            assert args == [VICTIM, 0]
            self.trace.append(("confirmation", name))
            return int(self.contact)
        if name == "GetPartyMemberByIndex":
            return VICTIM
        if name == "ExecuteScript":
            self.trace.append(("feedback", args[0], args[1]))
            return None
        if name == "GetHasFeat":
            return self.mode == 2
        if name == "GetItemHasItemProperty":
            assert args[0] == WEAPON
            return args[1] in self.properties
        if name == "Random":
            return args[0] // 2
        if name == "d6":
            return 4 * args[0]
        if name == "GetLocalBoolean":
            return self.flags.get(tuple(args), False)
        if name == "SetLocalBoolean":
            self.flags[tuple(args[:2])] = bool(args[2])
            return None
        if name in ("EffectDamage", "EffectVisualEffect"):
            return (name, *args)
        if name == "ApplyEffectToObject":
            if args[1][0] == "EffectDamage":
                assert self.flags[(VICTIM, 35)]
                self.trace.append(args[1])
            return None
        raise AssertionError((name, args))


def main():
    with TemporaryDirectory(prefix="_verify_crit_", dir=MOD) as temp:
        work = Path(temp).resolve()
        assert work.parent == MOD.resolve()
        for name in ("nwnnsscomp.exe", "nwscript.nss", "ov_inc_core.nss", "ov_inc_droids.nss"):
            shutil.copyfile(STAGE / name, work / name)
        (work / "crit_harness.nss").write_text(
            '''#include "ov_inc_core"
void main() {
    object oVictim = GetFirstPC();
    int nCase = GetScriptParameter(1);
    if (nCase == 3) {
        SetLocalBoolean(oVictim, OV_BOOL_DAMAGE_FROM_HOOK, TRUE);
        Ov_OnDamageHook(oVictim);
        return;
    }
    if (nCase == 5) {
        int nReal = Ov_GetRealDamageDealt();
        if (nReal > 0) {
            object oW = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON);
            Ov_ResolveWeaponCritical(oVictim, oW, 302, 8, nReal, 5, TRUE, TRUE, FALSE, FALSE, FALSE, FALSE, 18);
        }
        return;
    }
    object oWeapon = GetItemInSlot(INVENTORY_SLOT_RIGHTWEAPON);
    Ov_ResolveWeaponCritical(oVictim, oWeapon, 302, 8, 24, 5,
        nCase != 1 && nCase != 4, nCase == 1, FALSE, nCase == 2, nCase == 2, FALSE, 18);
}
''',
            encoding="ascii",
        )
        subprocess.run(["./nwnnsscomp.exe", "-c", "crit_harness.nss", "-o", "crit_harness.ncs"],
                       executable=str(work / "nwnnsscomp.exe"), cwd=work, check=True, capture_output=True)
        instructions = read_ncs(work / "crit_harness.ncs").instructions

    ranged = ("confirmation", "TouchAttackRanged")
    positive = ("feedback", "ov_crit_msg", VICTIM)
    negative = ("feedback", "ov_crit_fail", VICTIM)
    cases = (
        (Encounter(roll=6), [("threat", 6)]),
        (Encounter(contact=False), [("threat", 2), ranged, negative]),
        (Encounter(immune=True), [("threat", 2), negative]),
        (Encounter(weapon_properties=(78,)), [("threat", 2), ranged, positive, ("EffectDamage", 29, 8, 0)]),
        (Encounter(mode=1, contact=False), [positive, ("EffectDamage", 24, 8, 0)]),
        (Encounter(mode=2, weapon_properties=(78, 93)), [("threat", 2), ranged, positive, ("EffectDamage", 90, 8, 0)]),
        (Encounter(mode=3), []),
        (Encounter(mode=4), [("threat", 2), ("confirmation", "TouchAttackMelee"), positive, ("EffectDamage", 24, 8, 0)]),
        (Encounter(mode=5, total_dealt=34, by_type={4: 6, 128: 4}), [positive, ("EffectDamage", 24, 8, 0)]),
        (Encounter(mode=5, total_dealt=6, by_type={4: 6}), []),
    )
    for encounter, expected in cases:
        assert run_ncs(instructions, encounter) == expected, (encounter.trace, expected)
        if encounter.mode != 3:
            assert not any(encounter.flags.values())
    print(f"{len(cases)} scenarios valides sur le resolveur NWScript compile.")


if __name__ == "__main__":
    main()
