"""Run the electrical powers from the compiled NCS with controlled engine actions."""

import argparse
from dataclasses import dataclass
from hashlib import sha256
import operator
from pathlib import Path

from pykotor.common.scriptdefs import TSL_FUNCTIONS
from pykotor.resource.formats.ncs import read_ncs


SHOCK, LIGHTNING, STORM = 43, 35, 25
SELF, INVALID = 0, 0x7F000000


@dataclass(frozen=True)
class Target:
    enemy: bool = True
    dead: bool = False
    resists: bool = False
    saves: bool = False
    evasion: bool = False


class Cast:
    def __init__(self, spell, armor, targets):
        self.spell = spell
        self.armor = armor
        self.targets = dict(enumerate(targets, start=10))
        self.trace = []
        self.cursor = iter(self.targets)

    def action(self, name, args):
        if name == "GetSpellId":
            return self.spell
        if name == "GetSpellTargetObject":
            return 10
        if name == "GetSpellTargetLocation":
            return "target location"
        if name == "GetItemInSlot":
            slot, owner = args
            assert owner == SELF
            return self.armor if slot == 1 and self.armor else INVALID
        if name == "GetBaseItemType":
            return args[0]
        if name == "GetIsObjectValid":
            return args[0] != INVALID
        if name == "GetIsEnemy":
            target, caster = args
            assert caster == SELF
            return self.targets[target].enemy
        if name == "GetIsDead":
            return args[0] != SELF and self.targets[args[0]].dead
        if name in ("GetFirstObjectInShape", "GetNextObjectInShape"):
            self.trace.append((name, *args))
            return next(self.cursor, INVALID)
        if name == "GetFirstPC":
            return 1
        if name in ("GetLevelByClass", "GetHasSpellEffect", "IsFormActive", "GetLocalNumber"):
            return 0
        if name == "GetHasFeat":
            feat, creature = args
            return feat == 125 and self.targets.get(creature, Target()).evasion
        if name == "GetHitDice":
            assert args == [SELF]
            return 6
        if name == "GetSpellSaveDC":
            return 18
        if name == "GetMaxForcePoints":
            return 100
        if name == "GetCurrentForcePoints":
            return 50
        if name == "d6":
            return 4 * args[0]
        if name == "EventSpellCastAt":
            caster, spell, harmful = args
            assert caster == SELF and harmful
            return spell
        if name == "SignalEvent":
            self.trace.append(("signal", *args))
            return None
        if name == "ResistForce":
            caster, target = args
            assert caster == SELF
            self.trace.append(("resistance", target))
            return self.targets[target].resists
        if name == "DisplayFeedBackText":
            self.trace.append(("feedback", *args))
            return None
        if name == "ReflexSave":
            target, dc, kind, caster = args
            assert (dc, kind, caster) == (18, 7, SELF)
            self.trace.append(("reflexes", target))
            return self.targets[target].saves
        if name in ("EffectDamage", "EffectForceResisted", "EffectHealForcePoints",
                    "EffectBeam", "EffectVisualEffect"):
            return (name, *args)
        if name == "ApplyEffectToObject":
            duration, effect, target, seconds = args
            self.trace.append(("apply", target, duration, seconds, effect))
            return None
        raise AssertionError((name, args))


def run_ncs(instructions, cast):
    """Interpret the opcodes used by the tested paths, starting at script entry."""
    locations = {id(op): n for n, op in enumerate(instructions)}
    stack, returns = [], []
    ip = base = 0
    binary = {
        "ADDII": operator.add, "SUBII": operator.sub, "MULII": operator.mul,
        "DIVII": lambda a, b: int(a / b), "MODII": operator.mod, "LTII": operator.lt, "LTFF": operator.lt,
        "LEQII": operator.le, "LEQFF": operator.le, "GEQII": operator.ge,
        "GTII": operator.gt, "GTFF": operator.gt, "EQUALII": operator.eq,
        "EQUALOO": operator.eq, "EQUALSS": operator.eq, "NEQUALII": operator.ne, "NEQUALOO": operator.ne,
        "LOGANDII": lambda a, b: bool(a and b), "LOGORII": lambda a, b: bool(a or b),
    }
    for _ in range(25_000):
        op = instructions[ip]
        code, args = op.ins_type.name, op.args
        ip += 1
        if code.startswith("RSADD"):
            stack.append(0)
        elif code in ("CONSTI", "CONSTF", "CONSTO", "CONSTS"):
            stack.append(args[0])
        elif code == "SAVEBP":
            old_base, base = base, len(stack)
            stack.append(old_base)
        elif code == "RESTOREBP":
            base = stack.pop()
        elif code in ("CPTOPSP", "CPDOWNSP", "CPTOPBP", "CPDOWNBP"):
            start = (base if code.endswith("BP") else len(stack)) + args[0] // 4
            length = args[1] // 4
            assert 0 <= start <= len(stack) - length
            if code.startswith("CPTOP"):
                stack.extend(stack[start:start + length])
            else:
                stack[start:start + length] = stack[-length:]
        elif code == "MOVSP":
            assert args[0] < 0 and -args[0] // 4 <= len(stack)
            del stack[args[0] // 4:]
        elif code in ("INCxSP", "INCxBP"):
            offset = args[0] if args[0] < 2**31 else args[0] - 2**32
            index = (base if code.endswith("BP") else len(stack)) + offset // 4
            stack[index] += 1
        elif code in ("JZ", "JNZ", "JMP", "JSR"):
            if code == "JSR":
                returns.append(ip)
            if code in ("JMP", "JSR") or bool(stack.pop()) == (code == "JNZ"):
                ip = locations[id(op.jump)]
        elif code == "RETN":
            if not returns:
                assert not stack and not base
                return cast.trace
            ip = returns.pop()
        elif code in binary:
            right = stack.pop()
            stack[-1] = binary[code](stack[-1], right)
        elif code in ("NEGI", "NOTI"):
            stack[-1] = -stack[-1] if code == "NEGI" else int(not stack[-1])
        elif code == "ACTION":
            func = TSL_FUNCTIONS[args[0]]
            params = [tuple(stack.pop() for _ in range(3)) if p.datatype.name == "VECTOR"
                      else stack.pop() for p in func.params[:args[1]]]
            result = cast.action(func.name, params)
            if result is not None:
                stack.append(result)
        else:
            raise AssertionError((ip - 1, code, args))
    raise AssertionError("Instruction limit")


def check_cast(instructions, original, armor, effective, refund, targets, *, legacy):
    trace = run_ncs(instructions, Cast(original, armor, targets))
    shape = {LIGHTNING: (3, 16.0), STORM: (4, 10.0)}.get(effective)
    expected = []
    if refund:
        expected.append(("apply", SELF, 0, 0.0, ("EffectHealForcePoints", refund)))
    shape_args = (*shape, "target location", 0, 1, (0.0, 0.0, 0.0)) if shape else ()
    if shape:
        expected.append(("GetFirstObjectInShape", *shape_args))
    for target, state in enumerate(targets, start=10):
        if state.enemy and not state.dead:
            expected.append(("signal", target, effective))
            if not legacy:
                expected.append(("resistance", target))
            if state.resists and not legacy:
                expected.extend([("feedback", target, 0),
                                 ("apply", target, 0, 0.0, ("EffectForceResisted", SELF))])
            else:
                expected.extend([("reflexes", target),
                                 ("apply", target, 1, 1.0, ("EffectBeam", 2038, SELF, 0, 0)),
                                 ("apply", target, 0, 0.0, ("EffectVisualEffect", 1021, 0))])
                damage = 0 if state.saves and state.evasion else (
                    12 if state.saves or (state.evasion and shape) else 24
                )
                if damage:
                    expected.append(("apply", target, 0, 0.0, ("EffectDamage", damage, 128, 0)))
        if shape:
            expected.append(("GetNextObjectInShape", *shape_args))
    assert trace == expected, (original, armor, targets, trace, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ncs", type=Path)
    parser.add_argument("--legacy", action="store_true", help="Expect the former resistance bypass")
    args = parser.parse_args()
    data = args.ncs.read_bytes()
    instructions = read_ncs(data).instructions
    mixed = (Target(resists=True), Target(enemy=False), Target(saves=True), Target(dead=True),
             Target(saves=True, evasion=True), Target(resists=True), Target(evasion=True), Target())
    count = 0
    for original, armor, effective, refund in (
        (SHOCK, 0, SHOCK, 0), (LIGHTNING, 0, LIGHTNING, 0), (STORM, 0, STORM, 0),
        (LIGHTNING, 38, LIGHTNING, 0), (STORM, 38, LIGHTNING, 20),
        (LIGHTNING, 40, SHOCK, 15), (STORM, 40, SHOCK, 35),
    ):
        cases = ((Target(resists=True),), (Target(),), (Target(saves=True),),
                 (Target(evasion=True),), (Target(saves=True, evasion=True),),
                 (Target(enemy=False),), (Target(dead=True),)) if effective == SHOCK else (
            mixed, (Target(resists=True), Target(resists=True)),
            (Target(), Target(saves=True), Target(evasion=True)),
        )
        for targets in cases:
            check_cast(instructions, original, armor, effective, refund, targets, legacy=args.legacy)
            count += 1
    print(f"{args.ncs} | SHA-256 {sha256(data).hexdigest()} | {count} casts passed")


if __name__ == "__main__":
    main()
