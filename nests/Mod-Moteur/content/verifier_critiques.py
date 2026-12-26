"""Compiler le vrai résolveur et exercer ses branches avec des actions moteur simulées."""

import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from pykotor.resource.formats.ncs import read_ncs

from verifier_bug008 import INVALID, run_ncs


ROOT = Path(__file__).resolve().parents[3]
MOD = ROOT / "mods" / "overhaul"
STAGE = MOD / "_compile_stage"
WEAPON, OFFHAND, VICTIM = 16, 17, 10
FIDS = json.loads((MOD / "feat_ids.json").read_text(encoding="utf-8"))


class Encounter:
    def __init__(self, *, roll=2, confirmation=10, defense=34, immune=False, weapon_properties=(), mode=0,
                 total_dealt=30, by_type=None, level=20, mods=(4, 4, 0, 0, 0, 0), main_base=5,
                 off_base=None, feats=(), form=0, tree=0, main_tag="w_melee_05", off_tag="w_melee_11"):
        self.rolls = iter((roll, confirmation))
        self.defense = defense
        self.immune = immune
        self.properties = set(weapon_properties)
        self.mode = mode
        self.total_dealt = total_dealt
        self.by_type = dict(by_type or {})
        self.trace = []
        self.flags = {}
        self.level = level
        self.mods = mods
        self.bases = {WEAPON: main_base, OFFHAND: off_base}
        self.feats = set(feats)
        if mode == 2:
            self.feats.add(FIDS["MOD_SPEC_ASSASSIN_3"])
        self.form = form
        self.tree = tree
        self.tags = {WEAPON: main_tag, OFFHAND: off_tag}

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
            return args[0] != INVALID
        if name == "GetItemInSlot":
            if args[0] == 4:
                return WEAPON
            if args[0] == 5 and self.bases[OFFHAND] is not None:
                return OFFHAND
            return INVALID
        if name == "GetBaseItemType":
            return self.bases[args[0]]
        if name == "GetAbilityModifier":
            return self.mods[args[0]]
        if name == "GetLevelByPosition":
            return self.level if args[0] == 1 else 0
        if name == "GetLevelByClass":
            return 0
        if name == "GetCreatureSize":
            return 3
        if name == "GetLocalNumber":
            return self.tree if args[1] == 22 else 0
        if name == "SetLocalNumber":
            self.trace.append(tuple(args[1:]))
            return None
        if name == "GetTag":
            return self.tags[args[0]]
        if name == "GetStringLowerCase":
            return args[0].lower()
        if name == "IsFormActive":
            return args[1] == self.form
        if name == "d20":
            value = next(self.rolls)
            kind = "confirmation" if self.trace else "threat"
            self.trace.append((kind, value))
            return value
        if name == "GetIsImmune":
            assert args[0] == VICTIM and args[1] == 31
            return self.immune
        if name == "GetAC":
            assert args == [VICTIM, 0]
            return self.defense
        if name == "GetPartyMemberByIndex":
            return VICTIM
        if name == "ExecuteScript":
            self.trace.append(("feedback", args[0], args[1]))
            return None
        if name == "GetHasFeat":
            return args[0] in self.feats
        if name == "GetItemHasItemProperty":
            if args[0] == INVALID:
                return False
            if args[0] == OFFHAND:
                return args[1] == 38
            assert args[0] == WEAPON, args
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
            Ov_ResolveWeaponCritical(oVictim, oW, 302, 8, nReal, 5, TRUE, FALSE, FALSE, FALSE, FALSE, 18);
        }
        return;
    }
    object oWeapon = GetItemInSlot(nCase == 7 ? INVENTORY_SLOT_LEFTWEAPON : INVENTORY_SLOT_RIGHTWEAPON);
    if (nCase == 6 || nCase == 7) {
        SetLocalNumber(oVictim, 12, Ov_EstimateWeaponAttack(OBJECT_SELF, oWeapon));
        SetLocalNumber(oVictim, 13, Ov_GetJuyoConfirmationBonus(OBJECT_SELF));
        return;
    }
    Ov_ResolveWeaponCritical(oVictim, oWeapon, 302, 8, 24, 5,
        nCase == 1, FALSE, nCase == 2, nCase == 2, FALSE, 18);
}
''',
            encoding="ascii",
        )
        subprocess.run(["./nwnnsscomp.exe", "-c", "crit_harness.nss", "-o", "crit_harness.ncs"],
                       executable=str(work / "nwnnsscomp.exe"), cwd=work, check=True, capture_output=True)
        instructions = read_ncs(work / "crit_harness.ncs").instructions

    positive = ("feedback", "ov_crit_msg", VICTIM)
    negative = ("feedback", "ov_crit_fail", VICTIM)
    threat = ("threat", 2)
    confirmation = ("confirmation", 10)
    damage = ("EffectDamage", 24, 8, 0)
    cases = (
        (Encounter(roll=6), [("threat", 6)]),
        (Encounter(confirmation=9), [threat, ("confirmation", 9), negative]),
        (Encounter(immune=True), [threat, negative]),
        (Encounter(weapon_properties=(78,), main_base=14), [threat, confirmation, positive, ("EffectDamage", 29, 8, 0)]),
        (Encounter(mode=1), [positive, damage]),
        (Encounter(mode=1, immune=True), [negative]),
        (Encounter(mode=2, weapon_properties=(78, 93)), [threat, confirmation, positive, ("EffectDamage", 90, 8, 0)]),
        (Encounter(mode=3), []),
        (Encounter(mode=4), [threat, confirmation, positive, damage]),
        (Encounter(mode=5, total_dealt=34, by_type={4: 6, 128: 4}), [positive, damage]),
        (Encounter(mode=5, total_dealt=6, by_type={4: 6}), []),
        (Encounter(mode=6, level=10, mods=(-1, 13, 0, 0, 0, 0), off_base=4, tree=2,
                   feats=(FIDS["MOD_AMBIDEXTRY_2"],)), [(12, 21), (13, 0)]),
        (Encounter(mode=7, level=10, mods=(-1, 13, 0, 0, 0, 0), off_base=4, tree=2,
                   feats=(FIDS["MOD_AMBIDEXTRY_2"],)), [(12, 20), (13, 0)]),
        (Encounter(mode=6, main_base=8, form=264), [(12, 24), (13, 4)]),
        (Encounter(mode=6, main_base=5, form=264), [(12, 24), (13, 0)]),
        (Encounter(mode=6, weapon_properties=(38,), main_base=4, main_tag="w_melee_11"), [(12, 25), (13, 0)]),
        (Encounter(mode=6, weapon_properties=(38,), main_base=4, main_tag="unknown_item"), [(12, 24), (13, 0)]),
        (Encounter(mode=6, level=26, mods=(9, 0, 0, 0, 0, 0), main_base=8,
                   main_tag="g_w_lghtsbr01"), [(12, 35), (13, 0)]),
        (Encounter(mode=6, level=26, mods=(9, 0, 0, 0, 0, 0), main_base=8,
                   main_tag="g_w_lghtsbr01", weapon_properties=(38,), form=264), [(12, 35), (13, 4)]),
    )
    for encounter, expected in cases:
        assert run_ncs(instructions, encounter) == expected, (encounter.trace, expected)
        if encounter.mode != 3:
            assert not any(encounter.flags.values())
    for level, defense, form, base, expected in (
        (20, 34, 0, 8, 11), (20, 34, 264, 8, 15), (20, 34, 264, 5, 11),
        (11, 36, 0, 5, 0), (12, 36, 0, 5, 1), (31, 36, 0, 5, 20),
    ):
        confirmed = 0
        for face in range(1, 21):
            encounter = Encounter(level=level, defense=defense, form=form, main_base=base, confirmation=face)
            trace = run_ncs(instructions, encounter)
            assert trace[:2] == [threat, ("confirmation", face)]
            confirmed += positive in trace
        assert confirmed == expected, (level, defense, form, base, confirmed, expected)
    print(f"{len(cases)} scenarios and 120 confirmation faces passed on compiled NWScript.")


if __name__ == "__main__":
    main()
