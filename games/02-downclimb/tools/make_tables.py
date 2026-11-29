#!/usr/bin/env python3
"""Downclimb's tables: src/tables.inc and, beside it, src/cave.inc.

    python3 tools/make_tables.py src/tables.inc

A ledge is 32 columns of 4 pixels, x 16 to 143, in two halves of 16. Each
half takes one of eight patterns. The kernel draws ledge lines with the
playfield in repeat mode and writes each half's registers as the beam
reaches them, so the two halves are free of each other.

  left half   column c at x 16 + 4c: PF1 bit 7 - c, then PF2 bit c - 8
  right half  column c at x 80 + 4c: PF0 bit 4 + c, PF1 bit 11 - c,
              PF2 bit c - 12. PF2's bits 4 and 5 are the right wall, x 144
              to 151, on every ledge line

The cave's own numbers follow: the hash constants, where each shaft's hole
is, the climber's jump. They are read from tools/downclimb_model.py.

The patterns are the game's: a whole floor, one that has given way, and a
hole one jump wide in each of six places. tools/downclimb_model.py says
which a cell's floor is.
"""
import sys

PATTERNS = [
    "################",         # 0: whole
    "................",         # 1: gone: a rotten floor that has given way
    ".####...........".replace("#", "x").replace(".", "#").replace("x", "."),   # 2 to 7: a hole 4 columns
    "...####.........".replace("#", "x").replace(".", "#").replace("x", "."),   # wide, in one of six places
    ".....####.......".replace("#", "x").replace(".", "#").replace("x", "."),
    ".......####.....".replace("#", "x").replace(".", "#").replace("x", "."),
    ".........####...".replace("#", "x").replace(".", "#").replace("x", "."),
    "...........####.".replace("#", "x").replace(".", "#").replace("x", "."),
]
WALL_R = 0x30


def main():
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import downclimb_model as m

    out = [";;; made by tools/make_tables.py: do not edit", ""]
    cols = [[ch == "#" for ch in p] for p in PATTERNS]
    assert all(len(c) == 16 for c in cols) and len(cols) == 8

    def table(name, note, f):
        out.append(f"{name:<8}                ; {note}")
        out.append("        .byte " + ", ".join(f"${f(c):02X}" for c in cols))
    table("LedL1", "the left half: PF1", lambda c: sum(c[i] << (7 - i) for i in range(8)))
    table("LedL2", "and PF2", lambda c: sum(c[8 + i] << i for i in range(8)))
    table("LedR0", "the right half: PF0", lambda c: sum(c[i] << (4 + i) for i in range(4)))
    table("LedR1", "PF1", lambda c: sum(c[4 + i] << (7 - i) for i in range(8)))
    table("LedR2", "and PF2, with the right wall", lambda c: sum(c[12 + i] << i for i in range(4)) | WALL_R)
    out.append("LedEnd")
    open(sys.argv[1], "w").write("\n".join(out) + "\n")

    # The cave's numbers, from the model, so that the cartridge cannot drift
    # from it. They go in a file of their own: the kernel does not read them,
    # so they need not share its tables' page.
    def row(name, note, values, fmt="{}"):
        out.append(f"{name:<8}                ; {note}")
        out.append("        .byte " + ", ".join(fmt.format(v) for v in values))
    out = [";;; made by tools/make_tables.py from tools/downclimb_model.py: do not edit", ""]
    for name, v in (("START_SHAFT", m.START_SHAFT), ("START_X", m.hole_x(m.START_SHAFT) + 4), ("ROPES", m.ROPES),
                    ("LIVES", m.LIVES), ("MAX_HUNG", m.MAX_HUNG), ("JUMP_T", m.JUMP_T), ("FALL_DEAD", m.FALL_DEAD),
                    ("HATCH_G", m.HATCH_G), ("REACH_LADDER", m.REACH_LADDER), ("REACH_ROPE", m.REACH_ROPE),
                    ("BAT_UP", m.BAT_UP), ("DRIP_TOP", m.DRIP_TOP), ("DRIP_FALL", m.DRIP_FALL),
                    ("DRIP_EVERY", m.DRIP_EVERY), ("SND_JUMP", m.SND_JUMP), ("SND_LAND", m.SND_LAND),
                    ("SND_HANG", m.SND_HANG), ("SND_COIL", m.SND_COIL), ("SND_SHOVEL", m.SND_SHOVEL),
                    ("SND_KNOCKED", m.SND_KNOCKED), ("SND_LOST", m.SND_LOST), ("SND_OUT", m.SND_OUT),
                    ("PING_TONE", m.PING_TONE), ("PING_NEAR", m.PING_NEAR)):
        out.append(f"{name:<15} = {v}")
    row("HashK", "the two hashes' constants", [m.K1, m.K2], "${:02X}")
    row("Floors", "a floor, by two bits of the first hash: sealed, a ladder, a hole", m.FLOORS)
    row("Things", "a cell's thing, by three more. A rotten floor is M5's", [k if k != m.K_ROTTEN else 0 for k in m.THINGS])
    row("HoleX", "a shaft's hole: its left edge", [m.hole_x(s) for s in range(16)])
    row("HoleLedge", "and the ledge byte of a floor with it", [(2 + m.hole_place(s)) << (3 if m.hole_half(s) else 0) for s in range(16)],
        "${:02X}")
    row("ShovelCell", "the shovel's cell: left difficulty B, A",
        [m.SHOVEL_LEVEL[h] << 4 | m.SHOVEL_SHAFT[h] for h in (False, True)], "${:02X}")
    row("FloorG", "the pair the climber's boots are on, standing on each floor", m.FLOOR_G)
    row("JumpArc", "a jump's height, by frame", [v & 0xFF for v in m.JUMP_ARC], "${:02X}")
    open(os.path.join(os.path.dirname(sys.argv[1]), "cave.inc"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
