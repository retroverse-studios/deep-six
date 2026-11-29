#!/usr/bin/env python3
"""Downclimb's tables: src/tables.inc.

    python3 tools/make_tables.py src/tables.inc

A ledge is 32 columns of 4 pixels, x 16 to 143, in two halves of 16. Each
half takes one of eight patterns. The kernel draws ledge lines with the
playfield in repeat mode and writes each half's registers as the beam
reaches them, so the two halves are free of each other.

  left half   column c at x 16 + 4c: PF1 bit 7 - c, then PF2 bit c - 8
  right half  column c at x 80 + 4c: PF0 bit 4 + c, PF1 bit 11 - c,
              PF2 bit c - 12. PF2's bits 4 and 5 are the right wall, x 144
              to 151, on every ledge line

LedBits is the same patterns for the game's logic: two bytes, the left
column in bit 7 of the first.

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
    table("LedBitsA", "for the logic: columns 0 to 7, the left in bit 7", lambda c: sum(c[i] << (7 - i) for i in range(8)))
    table("LedBitsB", "and 8 to 15", lambda c: sum(c[8 + i] << (7 - i) for i in range(8)))
    open(sys.argv[1], "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
