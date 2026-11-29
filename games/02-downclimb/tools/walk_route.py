#!/usr/bin/env python3
"""Walks the proof's routes on the model's own movement.

    python3 tools/walk_route.py

tools/prove_cave.py proves the shovel can be brought out by moving from
cell to cell. This plays those moves with a stick and a button, a frame at
a time, on the climber's rules in tools/downclimb_model.py: it walks,
jumps each hole in its way, climbs each ladder, hangs each rope and goes
down and up it. If the rules of moving did not allow something the proof
took for granted, such as a hole too wide to jump or a rope out of reach
from its lip, this is where it would show.

It passes if both routes are walked to their end, the shovel taken and
carried up out of the hatch, with no life lost. It gives the time each
takes, which the clock's marks in section 2 of the spec are measured
against. Bats and drips are in the cave as it plays. The pilot waits for a
drip to fall before it walks under one, and for a bat to be well away
before it climbs past the bat's height on a rope. If either could not be
passed that way, this would say so.

`pilot(game, way)` is also gate 8's player: it yields (stick, fire) a
frame at a time.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import downclimb_model as m  # noqa: E402
import prove_cave as pc  # noqa: E402

LIMIT = 3000            # frames one move may take


def walk_to(s, target, careful=True):
    """Yield inputs until the climber stands at x = target, jumping the hole if it is between."""
    hx = s.scr.ropeX - 7
    while s.x != target or s.mode != m.WALK:
        if s.mode != m.WALK:
            yield "", False
            continue
        d = "R" if target > s.x else "L"
        holed = s.scr.ledge[s.lvl + 1] != 0
        nxt = s.x + (1 if d == "R" else -1)
        if careful and s.scr.kind[s.lvl] == m.K_DRIP and abs(s.x - s.scr.objX[s.lvl]) >= 6 > abs(nxt - s.scr.objX[s.lvl]):
            phase = s.frameCnt & m.DRIP_EVERY            # about to walk under a drip: only just after
            if not m.DRIP_FALL <= phase < 100:           # one has fallen
                yield "", False
                continue
        if holed and hx - 1 <= nxt <= hx + 9:           # the next step is into the hole: jump it
            yield d, True
            yield d, False
        else:
            yield d, False


def lip(s, side=None):
    """The nearest place to stand at the hole's edge, or the one on `side`."""
    hx = s.scr.ropeX - 7
    left, right = max(m.X_MIN, hx - 2), min(m.X_MAX, hx + 10)
    if side:
        return left if side == "L" else right
    return left if s.x <= hx + 4 else right


def pilot(s, way, careful=True):
    """Inputs that play the route `way` on game `s`: a generator of (stick, fire).
    A careless one does not wait for drips or bats."""
    def walk_to(s, target):
        return globals()["walk_to"](s, target, careful)
    for n, (how, lv, sh) in enumerate(way):
        if how in ("left", "right"):
            d = "L" if how == "left" else "R"
            yield from walk_to(s, m.X_MIN if d == "L" else m.X_MAX)
            while s.shaft != sh:
                yield d, False
        elif how == "up the ladder":
            yield from walk_to(s, s.scr.objX[s.lvl])
            while not (s.mode == m.WALK and s.level == lv):
                yield "U", False
        elif how == "down the ladder":
            yield from walk_to(s, s.scr.objX[s.lvl + 1])
            while not (s.mode == m.WALK and s.level == lv):
                yield "D", False
        elif how == "drop":
            yield from walk_to(s, lip(s))
            hx = s.scr.ropeX - 7
            d = "R" if s.x < hx else "L"
            while not (s.mode == m.WALK and s.level == lv):
                yield (d if s.mode == m.WALK else ""), False
        elif how == "hang a rope":
            yield from walk_to(s, lip(s))
            ropes = s.ropes
            while s.ropes == ropes:
                yield "D", False
                yield "", False
        elif how in ("down the rope", "up the rope"):
            yield from walk_to(s, lip(s) if s.scr.ledge[s.lvl + 1] else s.scr.ropeX - 3)
            d = "D" if how.startswith("down") else "U"
            while not (s.mode == m.ON_ROPE and s.level == lv and s.g == m.FLOOR_G[s.lvl]) \
                    and not (s.mode == m.WALK and s.level == lv):
                up = m.FLOOR_G[s.lvl] - s.g                 # a bat in this cell: past its height only
                edge = up in (15, 16) if d == "D" else up in (0, 1)    # while it is well away
                if careful and s.mode == m.ON_ROPE and s.lvl < 4 and s.scr.kind[s.lvl] == m.K_BAT and edge \
                        and abs(s.scr.objX[s.lvl] - s.x) < 44:
                    yield "", False
                else:
                    yield d, False
            if s.mode == m.ON_ROPE:                     # at a floor with a hole in it: step off toward what is next
                nxt = way[n + 1] if n + 1 < len(way) else ("", 0, 0)
                side = "L" if nxt[0] == "left" else "R" if nxt[0] == "right" else \
                    ("L" if s.scr.objX[s.lvl] < s.x else "R")
                while s.mode != m.WALK:
                    yield side, False
        elif how == "take the shovel":
            yield from walk_to(s, s.scr.objX[s.lvl])
            if not s.held:
                raise RuntimeError("the shovel was not picked up")
        else:
            raise ValueError(how)
        if (s.level, s.shaft) != (lv, sh):
            raise RuntimeError(f"move {n}, {how}: at level {s.level} shaft {s.shaft}, not {lv}, {sh}")
    yield from walk_to(s, s.scr.ropeX - 3)             # and out: up the diggers' rope to the hatch
    while s.gState == m.PLAY:
        yield "U", False


def play(hard):
    """-> (frames, the game at the end, the move it failed on or None)."""
    ropes, way = pc.fewest(hard)
    s = m.new_game(0, hard)
    frames, moves = 0, 0
    try:
        for stick, fire in pilot(s, way):
            m.step(s, stick, fire)
            frames += 1
            if s.lives < m.LIVES or frames > LIMIT * len(way):
                return frames, s, "a life was lost" if s.lives < m.LIVES else "it took too long"
    except RuntimeError as e:
        return frames, s, str(e)
    if s.gState != m.OVER or not s.mark:
        return frames, s, "the shovel was not brought out of the hatch"
    return frames, s, None


def main():
    ok = True
    for hard in (False, True):
        frames, s, fault = play(hard)
        name = "A" if hard else "B"
        if fault:
            ok = False
            print(f"  FAIL  the shovel at {name}: {fault}, after {frames} frames, at level {s.level} shaft {s.shaft} x {s.x}")
        else:
            print(f"  the shovel at {name}: the proof's route walked and the shovel brought out of the hatch in {frames} "
                  f"frames, {s.clockM:X} min {s.clockS:02X} s on the clock, with no life lost, {s.ropes} ropes left of "
                  f"{m.ROPES}, and a mark of {s.mark}")
    print("walk: " + ("both routes can be walked on the model's movement" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
