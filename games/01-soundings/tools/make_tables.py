#!/usr/bin/env python3
"""Soundings' tables, worked out here and written to src/tables.inc.

    python3 tools/make_tables.py src/tables.inc      (and src/subrow.inc beside it)

The walls. A row's wall is w columns of 4 pixels in from each edge, 0 to
20. The playfield is reflected, so one set of PF0, PF1 and PF2 draws both
sides: PF0's bits 4 to 7 are columns 0 to 3, PF1's bits 7 to 0 are columns
4 to 11 and PF2's bits 0 to 7 are columns 12 to 19.

Pillars. A row's three-bit code puts rock in the middle of the trench:
bits of PF2, whose top bit is the column beside the centre line.

SubRow. The submarine's picture by pair, for the 84 pairs of the trench,
counted as the kernel counts them: 84 at the top down to 1. It sits at a
fixed height, so the kernel reads its row straight from this table.
"""
import sys

SUB_LO = 49                     # the pair, counted from the bottom, of the submarine's lowest row
SUB = [                         # top row first
    0b00011000,
    0b00011000,
    0b01111110,
    0b11111111,
    0b11111111,
    0b01111110,
    0b00100100,
    0b00000000,
]
PILLAR = [0x00, 0x80, 0xC0, 0xE0, 0x40, 0x60, 0x20, 0xF0]


def wall(w):
    cols = [c < w for c in range(20)]
    pf0 = sum(1 << (4 + c) for c in range(4) if cols[c])
    pf1 = sum(1 << (7 - c) for c in range(8) if cols[4 + c])
    pf2 = sum(1 << c for c in range(8) if cols[12 + c])
    return pf0, pf1, pf2


def rows(name, values, note):
    out = [f"{name:<32}; {note}"]
    for k in range(0, len(values), 8):
        out.append("        .byte " + ", ".join(f"${v:02X}" for v in values[k:k + 8]))
    return out


def main():
    walls = [wall(w) for w in range(32)]                # 5 bits of width: 21 to 31 are solid rock
    sub_row = [0] * 85
    for r, bits in enumerate(SUB):
        sub_row[SUB_LO + 7 - r] = bits
    lines = ["; tables.inc: made by tools/make_tables.py. Do not edit: change it and run make.", "",
             f"SUB_LO          = {SUB_LO}"]
    lines += rows("WallPF0", [w[0] for w in walls], "by wall width in columns")
    lines += rows("WallPF1", [w[1] for w in walls], "")
    lines += rows("WallPF2", [w[2] for w in walls], "")
    lines += rows("PillarPF2", PILLAR, "by pillar code: rock in the middle")
    open(sys.argv[1], "w").write("\n".join(lines) + "\n")
    lines = ["; subrow.inc: made by tools/make_tables.py. Do not edit: change it and run make.", ""]
    lines += rows("SubRow", sub_row, "the submarine's picture by pair, 84 down to 1")
    open(sys.argv[1].replace("tables.inc", "subrow.inc"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
