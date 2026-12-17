"""Exercise the actual BUG-007 function in each of the two compiled heartbeats."""
import argparse
from collections import deque
import json
import operator
from pathlib import Path

from pykotor.resource.formats.ncs import read_ncs

TAG = "ov_drd_console"
PC = 1
T3, HK, G0 = 2, 3, 4
INVALID = 0
HEARTBEATS = {"k_def_heartbt01.ncs", "k_hen_heartbt01.ncs"}
OTHER_CONSUMERS = {"k_def_damage01.ncs", "k_hen_damage01.ncs", "k_def_death01.ncs",
                   "a_addcombatpre.ncs", "ov_gam_a_ref.ncs"}


class Inventory:
    def __init__(self, *, given, party=(), stock=(), equipped=(), quota=None):
        self.given = given
        self.party = (PC, *party)
        self.stock = list(stock)
        self.belts = {member: 100 + member for member in equipped}
        self.quota = quota
        self.created = 0
        self.attempted = 0
        self.cursor = 0

    def snapshot(self):
        return self.given, sum(size for tag, size in self.stock if tag == TAG), self.created

    def action(self, action, args):
        if action == 679:
            assert args == [PC, 29]
            return self.given
        if action == 680:
            assert args == [PC, 29, 1]
            self.given = True
            return None
        if action == 577:
            index, = args
            return self.party[index] if index < len(self.party) else INVALID
        if action == 155:
            slot, member = args
            assert slot == 10, slot
            return self.belts.get(member, INVALID)
        if action == 42:
            return args[0] != INVALID
        if action == 168:
            obj, = args
            if obj in self.belts.values():
                return TAG
            if obj >= 1000:
                return self.stock[obj - 1000][0]
            return {PC: "player", T3: "T3M4", HK: "HK47", G0: "G0T0"}.get(obj, "human")
        if action == 61:
            return args[0].lower()
        if action == 339 or action == 340:
            assert args == [PC]
            self.cursor = 0 if action == 339 else self.cursor + 1
            return self.cursor + 1000 if self.cursor < len(self.stock) else INVALID
        if action == 138:
            return self.stock[args[0] - 1000][1]
        if action == 31:
            assert args == [TAG, PC, 1, 1], args
            self.attempted += 1
            if self.quota is not None and self.created >= self.quota:
                return INVALID
            self.stock.append((TAG, 1))
            self.created += 1
            return 999 + len(self.stock)
        raise AssertionError((action, args))


def execute(instructions, state):
    addresses = {id(op): i for i, op in enumerate(instructions)}
    source, = (i for i, op in enumerate(instructions) if op.args == [TAG])
    entry = source - 1
    assert instructions[entry].ins_type.name == "RSADDS"
    callers = [i for i, op in enumerate(instructions)
               if op.ins_type.name == "JSR" and addresses[id(op.jump)] == entry]
    caller, = callers
    # The main group tick checks for a living PC just upstream of the call.
    assert any(op.ins_type.name == "ACTION" and op.args == [140, 1]
               for op in instructions[caller - 8:caller])
    assert not run_segment(instructions, state, entry, [PC])


def run_segment(instructions, state, entry, stack, stop=None):
    addresses = {id(op): i for i, op in enumerate(instructions)}
    returns = []
    binary = {
        "SUBII": operator.sub, "GTII": operator.gt, "LTII": operator.lt,
        "LEQII": operator.le, "EQUALII": operator.eq, "EQUALSS": operator.eq, "NEQUALII": operator.ne,
        "EQUALOO": operator.eq, "LOGANDII": lambda a, b: bool(a and b),
    }
    ip = entry
    for _ in range(10_000):
        if ip == stop:
            return stack
        instruction = instructions[ip]
        opcode, args = instruction.ins_type.name, instruction.args
        ip += 1
        if opcode in ("RSADDI", "RSADDO", "RSADDS"):
            stack.append(0)
        elif opcode in ("CONSTI", "CONSTS"):
            stack.append(args[0])
        elif opcode == "JSR":
            returns.append(ip)
            ip = addresses[id(instruction.jump)]
        elif opcode == "RETN":
            if not returns:
                assert stop is None, (ip - 1, stop)
                return stack
            ip = returns.pop()
        elif opcode == "JMP":
            ip = addresses[id(instruction.jump)]
        elif opcode == "JZ":
            if not stack.pop():
                ip = addresses[id(instruction.jump)]
        elif opcode in ("CPTOPSP", "CPDOWNSP"):
            start = len(stack) + args[0] // 4
            length = args[1] // 4
            assert 0 <= start <= len(stack) - length
            if opcode == "CPTOPSP":
                stack.extend(stack[start:start + length])
            else:
                stack[start:start + length] = stack[-length:]
        elif opcode == "MOVSP":
            assert args[0] < 0 and -args[0] // 4 <= len(stack)
            del stack[args[0] // 4:]
        elif opcode in ("INCxSP", "DECxSP"):
            offset = args[0] if args[0] < 2**31 else args[0] - 2**32
            stack[offset // 4] += 1 if opcode == "INCxSP" else -1
        elif opcode in binary:
            right = stack.pop()
            stack[-1] = int(binary[opcode](stack[-1], right))
        elif opcode == "NOTI":
            stack[-1] = int(not stack[-1])
        elif opcode == "ACTION":
            outcome = state.action(args[0], [stack.pop() for _ in range(args[1])])
            if outcome is not None:
                stack.append(outcome)
        else:
            raise AssertionError((ip - 1, opcode, args))
    raise AssertionError("Instruction limit")


def call_path(instructions, destination):
    """Find a statically accessible path and report its subroutine entries."""
    addresses = {id(op): i for i, op in enumerate(instructions)}
    parents = {0: (None, False)}
    pending = deque([0])
    while pending:
        index = pending.popleft()
        if index == destination:
            break
        op = instructions[index]
        opcode = op.ins_type.name
        if opcode in ("JMP", "JSR", "JZ", "JNZ"):
            target = addresses[id(op.jump)]
            if target not in parents:
                parents[target] = (index, opcode == "JSR")
                pending.append(target)
        if opcode not in ("RETN", "JMP") and index + 1 < len(instructions) and index + 1 not in parents:
            parents[index + 1] = (index, False)
            pending.append(index + 1)
    path = []
    index = destination
    while index is not None:
        parent, is_call = parents[index]
        if is_call:
            path.append(index)
        index = parent
    return list(reversed(path))


def verify_removed_grant(before, after):
    """Verify that the old grant is reachable and the only bytecode block removed."""
    def signature(op):
        return op.ins_type.name, tuple(op.args)

    grants = [i for i, op in enumerate(before) if op.args == [TAG]]
    assert len(grants) == 3 and all(signature(before[i + 1]) == ("ACTION", (31, 4)) for i in grants)
    start = grants[0] - 18
    end = start + len(before) - len(after)
    assert end - start == 34
    assert grants[-1] < end
    kept = (*before[:start], *before[end:])
    assert [signature(op) for op in kept] == [signature(op) for op in after]
    original_addresses = {id(op): i for i, op in enumerate(before)}
    patched_addresses = {id(op): i for i, op in enumerate(after)}
    for old, new in zip(kept, after, strict=True):
        if old.jump is not None:
            target = original_addresses[id(old.jump)]
            expected = target if target < start else max(start, target - (end - start))
            assert patched_addresses[id(new.jump)] == expected
    assert not any(op.args == [TAG] for op in after)
    calls = call_path(before, grants[0])
    assert len(calls) >= 3, calls
    return start, end, calls


def execute_precombat(instructions, block, state, *, legacy):
    start, end, _ = block
    predecessor = instructions[start - 1]
    assert predecessor.ins_type.name == "JMP" and predecessor.jump is instructions[start]
    if legacy:
        # Enter the guarded grant with oTarget == oPC after unrelated passives.
        first, second = instructions[start:start + 2]
        assert first.ins_type.name == second.ins_type.name == "CPTOPSP"
        assert first.args == [-44, 4] and second.args == [-40, 4]
    frame = [PC, 0, PC, *([0] * 8)]
    boundary = end if legacy else start
    assert run_segment(instructions, state, start - 1, frame.copy(), stop=boundary) == frame


def verify(path, original_precombat, patched_precombat, legacy_block):
    instructions = read_ncs(path).instructions
    cases = (
        ("fresh party", dict(given=False), (True,3,3)),
        ("fresh with T3", dict(given=False,party=(T3,)), (True,3,3)),
        ("fresh partial stack", dict(given=False,stock=((TAG,2),("unrelated",4))), (True,3,1)),
        ("fresh stock complete", dict(given=False,stock=((TAG,3),)), (True,3,0)),
        ("fresh equipped T3", dict(given=False,party=(T3,),equipped=(T3,)), (True,2,2)),
        ("marked zero with T3", dict(given=True,party=(T3,)), (True,1,1)),
        ("marked zero with two droids", dict(given=True,party=(T3,HK)), (True,2,2)),
        ("marked partial with two droids", dict(given=True,party=(T3,G0),stock=((TAG,1),)), (True,2,1)),
        ("marked partial and one equipped", dict(given=True,party=(T3,HK),equipped=(T3,),stock=((TAG,1),)), (True,1,0)),
        ("marked equipped T3", dict(given=True,party=(T3,),equipped=(T3,)), (True,0,0)),
        ("marked without droid", dict(given=True,party=(5,)), (True,0,0)),
        ("marked stock surplus", dict(given=True,party=(T3,HK),stock=((TAG,4),)), (True,4,0)),
    )
    for label, inputs, expected in cases:
        state = Inventory(**inputs)
        execute(instructions, state)
        assert state.snapshot() == expected, (label, state.snapshot(), expected)
        execute(instructions, state)
        assert state.snapshot() == expected, (label, "second tick", state.snapshot(), expected)
    state = Inventory(given=False, quota=1)
    execute(instructions, state)
    assert state.snapshot() == (False, 1, 1)
    execute(instructions, state)
    assert state.snapshot() == (False, 1, 1)
    state.quota = None
    execute(instructions, state)
    assert state.snapshot() == (True, 3, 3)
    execute(instructions, state)
    assert state.snapshot() == (True, 3, 3)
    state = Inventory(given=True, party=(T3,), quota=0)
    execute(instructions, state)
    assert state.snapshot() == (True, 0, 0)
    state.quota = None
    execute(instructions, state)
    assert state.snapshot() == (True, 1, 1)
    execute(instructions, state)
    assert state.snapshot() == (True, 1, 1)
    state = Inventory(given=True, party=(T3,), equipped=(T3,))
    execute(instructions, state)
    assert state.snapshot() == (True, 0, 0)
    state.party = (PC, T3, HK)
    execute(instructions, state)
    assert state.snapshot() == (True, 1, 1)
    state.party = (PC, HK)
    execute(instructions, state)
    assert state.snapshot() == (True, 1, 1)

    for quota_after_precombat, legacy_outcome in ((1, (True, 1, 1)), (None, (True, 4, 4))):
        state = Inventory(given=False, quota=1)
        execute(instructions, state)
        assert state.snapshot() == (False, 1, 1)
        state.quota = quota_after_precombat
        attempts_before_precombat = state.attempted
        execute_precombat(original_precombat, legacy_block, state, legacy=True)
        assert state.attempted - attempts_before_precombat == 3
        assert state.snapshot() == legacy_outcome
        state.quota = None
        execute(instructions, state)
        assert state.snapshot() == legacy_outcome

        state = Inventory(given=False, quota=1)
        execute(instructions, state)
        state.quota = quota_after_precombat
        # The verified splice connects the entry of the removed grant to its
        # successor in the corrected pre-combat script.
        start, _, _ = legacy_block
        assert call_path(patched_precombat, start) == legacy_block[2]
        attempts_before_precombat = state.attempted
        execute_precombat(patched_precombat, legacy_block, state, legacy=False)
        assert state.attempted == attempts_before_precombat
        assert state.snapshot() == (False, 1, 1)
        state.quota = None
        execute(instructions, state)
        assert state.snapshot() == (True, 3, 3)
        execute(instructions, state)
        assert state.snapshot() == (True, 3, 3)
    return len(cases) + 5


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", type=Path)
    folder = parser.parse_args().candidates
    results = {}
    for candidate in sorted(p for p in folder.iterdir() if (p / "replacement").is_dir()):
        replacement = candidate / "replacement"
        assert {file.name for file in replacement.glob("*.ncs")} == HEARTBEATS | OTHER_CONSUMERS
        sources = {}
        blocks = {}
        for name in sorted(OTHER_CONSUMERS):
            original = candidate / "installer/tslpatchdata" / name
            sources[name] = (read_ncs(original).instructions, read_ncs(replacement / name).instructions)
            blocks[name] = verify_removed_grant(*sources[name])
        precombat = "a_addcombatpre.ncs"
        results[candidate.name] = {
            "heartbeat_scenarios": {
                name: verify(replacement / name, *sources[precombat], blocks[precombat])
                for name in sorted(HEARTBEATS)
            },
            "legacy_entry_paths": {name: block[2] for name, block in blocks.items()},
        }
    assert results, folder
    print(json.dumps(results, indent=2))

