#!/usr/bin/env python3
"""Gate 7 for Downclimb: the shovel can be brought out.

    python3 tools/prove_cave.py [--routes]

A search over where the climber is, which holes have ropes on them and
whether the shovel is held, on the model's cave and by the model's rules
(tools/downclimb_model.py). For each place the shovel can be, it finds the
fewest ropes that bring it out, proves that one fewer cannot, and gives the
shortest way with that many.

It passes if both shovels come out with game 1's three ropes or fewer,
no more than a quarter of the cave is out of reach, and no hole in the
bottom of a screen has a hole under it.

Coils of rope lying in the cave are not counted on: the proof is of the
ropes the climber starts with. A rotten floor is taken as one that can be
crossed. Inside a cell everything can be reached from everything, because
the hole is one jump wide: M4 checks that jump on the cartridge's numbers.
"""
import collections
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import downclimb_model as m  # noqa: E402

OUT = (-1, m.START_SHAFT)


def moves(level, shaft, hung):
    """-> [(how, level, shaft)]: where the climber can go from a cell."""
    out = []
    if m.door(level, shaft - 1):
        out.append(("left", level, shaft - 1))
    if m.door(level, shaft):
        out.append(("right", level, shaft + 1))
    if m.floor(level - 1, shaft) == m.LADDER:
        out.append(("up the ladder", level - 1, shaft))
    f = m.floor(level, shaft)
    if f == m.LADDER:
        out.append(("down the ladder", level + 1, shaft))
    if f == m.HOLE and m.floor(level + 1, shaft) != m.HOLE:
        out.append(("drop", level + 1, shaft))
    lips = [lv for lv, sh in hung if sh == shaft] + ([-1] if shaft == m.START_SHAFT else [])
    for lip in lips:
        foot = m.pitch_foot(lip, shaft)
        if lip <= level <= foot:
            for lv in range(max(lip, 0), foot + 1):
                if lv != level:
                    out.append(("up the rope" if lv < level else "down the rope", lv, shaft))
    return out


def solve(hard, ropes, cap=3_000_000):
    """-> the shortest way that brings the shovel out with at most `ropes`
    hung, as a list of (how, level, shaft), or None. Breadth first."""
    goal = (m.SHOVEL_LEVEL[hard], m.SHOVEL_SHAFT[hard])
    start = (0, m.START_SHAFT, False, frozenset())
    back = {start: None}
    todo = collections.deque([start])
    while todo:
        state = todo.popleft()
        level, shaft, held, hung = state
        if held and shaft == m.START_SHAFT and level <= m.pitch_foot(-1, shaft):
            way = []
            while back[state]:
                state, how = back[state]
                way.append(how)
            return way[::-1]
        nxt = [((lv, sh, held, hung), (how, lv, sh)) for how, lv, sh in moves(level, shaft, hung)]
        if not held and (level, shaft) == goal:
            nxt.append(((level, shaft, True, hung), ("take the shovel", level, shaft)))
        if m.floor(level, shaft) == m.HOLE and (level, shaft) not in hung and len(hung) < ropes:
            nxt.append(((level, shaft, held, hung | {(level, shaft)}), ("hang a rope", level, shaft)))
        for s, how in nxt:
            if s not in back:
                back[s] = (state, how)
                todo.append(s)
        if len(back) > cap:
            raise RuntimeError("the search is too large")
    return None


def reach():
    """The cells that can be got to at all, with a rope on every hole."""
    every = frozenset((lv, sh) for lv in range(16) for sh in range(16) if m.floor(lv, sh) == m.HOLE)
    seen, todo = {(0, m.START_SHAFT)}, [(0, m.START_SHAFT)]
    while todo:
        level, shaft = todo.pop()
        for _, lv, sh in moves(level, shaft, every):
            if (lv, sh) not in seen:
                seen.add((lv, sh))
                todo.append((lv, sh))
    return seen


def fewest(hard, most=4):
    for ropes in range(most + 1):
        way = solve(hard, ropes)
        if way is not None:
            return ropes, way
    return None, None


def main():
    fails = []
    seen = reach()
    if len(seen) < 192:
        fails.append(f"only {len(seen)} of 256 cells can be reached")
    blind = [(lv, sh) for lv in (3, 7, 11) for sh in range(16)
             if m.floor(lv, sh) == m.HOLE and m.floor(lv + 1, sh) == m.HOLE]
    if blind:
        fails.append(f"a hole under a hole in the bottom of a screen: {blind}")
    print(f"gate 7: the cave from constants ${m.K1:02X} and ${m.K2:02X}, the hatch over shaft {m.START_SHAFT}")
    floors = collections.Counter(m.floor(lv, sh) for lv in range(16) for sh in range(16))
    pitches = collections.Counter(m.pitch_foot(lv, sh) - lv for lv in range(16) for sh in range(16)
                                  if m.floor(lv, sh) == m.HOLE and m.floor(lv - 1, sh) != m.HOLE)
    things = collections.Counter(m.thing(lv, sh)[0] for lv in range(16) for sh in range(16))
    print(f"  {len(seen)} of 256 cells can be reached. Floors: {floors[m.SEALED]} sealed, {floors[m.LADDER]} with a ladder, "
          f"{floors[m.HOLE]} with a hole. {sum(m.door(lv, sh) for lv in range(16) for sh in range(16))} doorways")
    print("  drops by length, in levels: " + ", ".join(f"{n} of {k}" for k, n in sorted(pitches.items())))
    print("  in the cells: " + ", ".join(f"{things[k]} {m.KIND_NAMES[k]}" for k in (m.K_COIL, m.K_BAT, m.K_DRIP, m.K_ROTTEN)))
    for hard in (False, True):
        where = f"level {m.SHOVEL_LEVEL[hard]}, shaft {m.SHOVEL_SHAFT[hard]}"
        name = "A" if hard else "B"
        if (m.SHOVEL_LEVEL[hard], m.SHOVEL_SHAFT[hard]) not in seen:
            fails.append(f"the shovel at {where} cannot be reached")
            continue
        ropes, way = fewest(hard)
        if ropes is None or ropes > m.ROPES:
            fails.append(f"the shovel at {where} needs more than {m.ROPES} ropes")
            continue
        hangs = [f"level {lv} shaft {sh}" for how, lv, sh in way if how == "hang a rope"]
        drops = sum(1 for how, _, _ in way if how == "drop")
        print(f"  left difficulty {name}: the shovel at {where} comes out with {ropes} ropes and not with {ropes - 1}: "
              f"{len(way)} moves, {drops} drops that cannot be climbed back, ropes hung at {', '.join(hangs) or 'none'}")
        if "--routes" in sys.argv:
            print("    " + "; ".join(f"{how} to {lv},{sh}" if how not in ("hang a rope", "take the shovel") else how
                                     for how, lv, sh in way))
    for f in fails:
        print("  FAIL  " + f)
    print("gate 7: " + ("the shovel can be brought out from both places" if not fails else f"{len(fails)} FAILED"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
