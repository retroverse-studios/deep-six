#!/usr/bin/env python3
"""Gate 7 for Soundings: the trench can be dived, top to floor, to the hatch.

    python3 tools/prove_trench.py build/soundings.bin build/soundings.sym

The trench is the same in every game: only the generator steps the LFSR.
This makes all of it on the model, 1,200 rows and 600 bands, by diving
blind at the double rate with the tank kept full and the rock not solid,
until the floor comes up, and then proves on the rows and things that
came out. Rock is solid in
the game (decision 40), so a way down has to exist:

  1. A way down exists at the double rate, the hardest. The submarine is
     taken as its whole 8-pixel box. It may move 6 pixels across for each
     row that goes by, which at the double rate is 6 frames at a pixel a
     frame, well under its top speed of a pixel and a half. A place is
     allowed in a row only if the box clears that row's walls and pillar,
     and the row above's, and passes a mine in its band 4 pixels clear.
     Eels move, so they are not counted: they are the player's to dodge.
  2. Every open gap, between wall and wall or wall and pillar, is at least
     24 pixels: three submarines.
  3. No wall or pillar edge moves more than 4 pixels from one row to the
     next.
  4. Every thing is placed where the kernel can put it, 16 to 136, and
     clear of the walls and pillar of its band's two rows.
  5. The trench ends in a floor of solid rock, the last band above it
     holds the hatch and nothing else does, and the way down in 1 ends
     on the hatch.

The hatch's band has no pillar: a pillar above it ends there, which rule
3 allows for that one band, since rock that stops cannot trap.

It reports how the things fall by zone, and the longest stretch between
air vents in seconds at the normal rate, which section 6 of the spec asks
for. Those are the author's to tune, not a pass or a fail.
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import soundings_model as sm  # noqa: E402
from vcs import symbols  # noqa: E402

REACH = 6               # pixels across for each row, at the double rate
ZONES = ["Sunlight", "Twilight", "Midnight", "Abyss", "Hadal"]
KINDS = ["nothing", "mine", "eel", "vent", "jellyfish", "wreck", "hatch"]
SOLID = 20 << 3         # a row of the floor


def whole_trench():
    """-> rows [byte], bands [(kind, x, zone)], in order from the top."""
    s = sm.State()
    sm.new_game(s, 0)
    rows, bands = list(s.rowByte), [(0, 72, 0)] * 8
    solid, sm.solid = sm.solid, lambda *a: False        # blind, and through the rock: this only
    try:                                                # wants what the generator makes
        _dive(s, rows, bands)
    finally:
        sm.solid = solid
    return rows, bands


def _dive(s, rows, bands):
    while rows[-1] != SOLID:                            # until the floor has been made
        s.oxygen, z = sm.O2_FULL, sm.zone(s)
        was = s.flags & 0x40
        sm.step(s, 0, "D")
        if was:                                         # the slots moved up last frame: slot 7 is new
            rows += s.rowByte[14:16]
            bands.append((s.bandKind[7] & 7, s.bandX[7], z))
        if len(rows) > 1400:
            break


def main():
    rom, sym = sys.argv[1], symbols(sys.argv[2])
    tab = sm.Tables(open(rom, "rb").read(), sym)
    rows, bands = whole_trench()
    fails = []

    # 5: the floor and the hatch
    floor = rows[-2:] == [SOLID, SOLID]
    hatches = [k for k, (kind, _, _) in enumerate(bands) if kind == sm.HATCH]
    if not floor or SOLID in rows[:-2]:
        fails.append("the trench does not end in one band of floor")
    if hatches != [len(bands) - 2]:
        fails.append(f"the hatch is not in the last band above the floor, and only there: bands {hatches}")
    rows, bands, floor_rows = rows[:-2], bands[:-1], rows[-2:]

    def free(r, x):                                     # the 8-pixel box clears row r's rock
        wall = tab.wall_line(rows[r])
        return not any(wall[x:x + 8])

    # 2 and 3: gaps and steps
    least_gap = 999
    for r, b in enumerate(rows):
        w, p = b >> 3, b & 7
        gap = 4 * (20 - w - p) if p else 8 * (20 - w)
        least_gap = min(least_gap, gap)
        if gap < 24:
            fails.append(f"row {r}: a gap of {gap} pixels")
        ends = r == len(rows) - 2 and p == 0            # a pillar may end at the hatch's band
        if r and (abs(w - (rows[r - 1] >> 3)) > 1 or (abs(p - (rows[r - 1] & 7)) > 1 and not ends)):
            fails.append(f"row {r}: an edge moves more than 4 pixels")

    # 4: things
    for k, (kind, x, _) in enumerate(bands):
        if kind and not (16 <= x <= 136 and free(2 * k, x) and free(2 * k + 1, x)):
            fails.append(f"band {k}: a {KINDS[kind]} at x {x} is in rock or out of reach")

    # 1: a way down
    def allowed(r, x):
        if not free(r, x) or (r and not free(r - 1, x)):
            return False
        kind, mx, _ = bands[r // 2]
        return not (kind == sm.MINE and abs(mx - x) < 12)
    reach = {x for x in range(sm.SUB_MIN, sm.SUB_MAX + 1) if allowed(0, x)}
    tightest = (len(reach), 0)
    for r in range(1, len(rows)):
        reach = {x for x in range(sm.SUB_MIN, sm.SUB_MAX + 1)
                 if allowed(r, x) and any(x2 in reach for x2 in range(x - REACH, x + REACH + 1))}
        if not reach:
            fails.append(f"row {r} ({5 * r} fathoms): no way through at the double rate")
            break
        tightest = min(tightest, (len(reach), r))
    if hatches and not any(abs(x - bands[-1][1]) < 8 for x in reach):
        fails.append("the way down does not end on the hatch")

    for f in fails[:8]:
        print("  FAIL  " + f)
    by_zone = collections.defaultdict(collections.Counter)
    for kind, _, z in bands:
        by_zone[z][kind] += 1
    vents = [k for k, (kind, _, _) in enumerate(bands) if kind == sm.VENT]
    longest = max(b - a for a, b in zip([0] + vents, vents + [len(bands)]))
    print(f"gate 7: the trench, {len(rows)} rows and {len(bands)} bands to {5 * (len(rows) - 16)} fathoms: "
          f"{'a way down at the double rate to the hatch, every gap ' + str(least_gap) + ' pixels or more, every thing in open water' if not fails else str(len(fails)) + ' FAILED'}")
    print(f"  the tightest row is {tightest[1]}, {5 * tightest[1]} fathoms, with {tightest[0]} places the submarine can be")
    for z in range(5):
        c = by_zone[z]
        print(f"  {ZONES[z]:9s} {sum(c.values()):3d} bands: " + ", ".join(f"{KINDS[k]} {c[k]}" for k in range(1, 6)))
    print(f"  the floor is solid rock under row {len(rows) - 1}, and the hatch is on it at x {bands[-1][1]}")
    print(f"  {len(vents)} air vents; the longest stretch without one is {longest} bands, "
          f"{longest * 24 / 60:.0f} seconds at the normal rate. A tank lasts 68")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
