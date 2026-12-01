#!/usr/bin/env python3
"""Undercut's tables, worked out here and written to src/tables.inc.

    python3 tools/make_tables.py src/tables.inc

PosTab. A thing in column c sits at x = 16 + 8c. In a seam the kernel
writes the byte to HMP1, counts its low four bits down in a 5-cycle loop
and strobes RESP1, which lands at cycle 19 + 5n. A strobe landing at cycle
C puts a player at x = 3C - 63 (shared/pos.inc lands at 23 for x = 6), so
count n gives x = 15n - 6, and HMOVE on the next line moves it the rest:
the high four bits, where a positive number moves left.
"""
import os
import sys

STROBE0 = 19                    # the strobe's landing cycle with a count of 0


def pos_byte(col):
    x = 16 + 8 * col
    n = round((x - (3 * STROBE0 - 63)) / 15)
    left = (3 * (STROBE0 + 5 * n) - 63) - x
    assert -8 <= left <= 7 and 0 <= n <= 9, (col, n, left)
    return (left & 15) << 4 | n


def main():
    lines = ["; tables.inc: made by tools/make_tables.py. Do not edit: change it and run make.", "",
             "PosTab                          ; by column: fine shift, count"]
    lines.append("        .byte " + ", ".join(f"${pos_byte(c):02X}" for c in range(8)))
    lines.append("        .byte " + ", ".join(f"${pos_byte(c):02X}" for c in range(8, 16)))
    open(sys.argv[1], "w").write("\n".join(lines) + "\n")
    rules(os.path.join(os.path.dirname(sys.argv[1]), "rules.inc"))


def masks(col):
    """A cell's two playfield bits: (left half, right half). dirtA and dirtC
    run left to right from bit 7, dirtB and dirtD from bit 0."""
    k, j = col >> 2, col & 3
    if k in (0, 2):
        return 1 << (7 - 2 * j), 1 << (6 - 2 * j)
    return 1 << (2 * j), 1 << (2 * j + 1)


def rules(path):
    """The game's numbers and tables, from tools/undercut_model.py, so that
    the cartridge cannot drift from the model. The logic alone reads them."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import undercut_model as m
    out = [";;; made by tools/make_tables.py from tools/undercut_model.py: do not edit", ""]
    for name in ("SEED", "START_OPEN", "END_ROW", "SCROLL_LINES", "POCKET_SHARE", "STEP_MOVE", "STEP_DIG",
                 "BOULDER_EVERY", "WOBBLE_EVERY", "DIAMOND_FALL", "GRUB_STEP", "GRUB_FRAME", "CATCH_UP", "CREEP_A", "GRACE",
                 "END_WAIT", "SCORE_GEM", "SCORE_DIAMOND", "SCORE_GRUB", "F_DUG", "F_WORM_R", "F_PICK",
                 "CAVE_FROM", "PICK_ROW", "STEP_PICK", "TIRED_EXTRA", "STAM_START", "TIRED", "GEM_STAM",
                 "DIAMOND_STAM", "CRUSH_STAM", "HURT_ROOF", "HURT_BOULDER", "HURT_GRUB", "HURT_WORM",
                 "WORM_FRAME", "WORM_PHASE",
                 "SND_BITE", "SND_PUSH", "SND_WOBBLE", "SND_LAND", "SND_SHATTER", "SND_DIAMOND", "SND_GEM",
                 "SND_GRUB", "SND_LOST", "SND_OUT", "RUMBLE", "RUMBLE_N", "BITE_N", "PUSH_N", "WOBBLE_N", "LONG"):
        out.append(f"{name:<15} = {getattr(m, name)}")

    def row(name, note, values):
        out.append(f"{name:<15} ; {note}")
        out.append("        .byte " + ", ".join(f"${v:02X}" for v in values))
    row("ColOff", "a column's byte: dirtA + this + the row", [(c >> 2) * m.ROWS for c in range(16)])
    row("LeftBit", "a cell's left half", [masks(c)[0] for c in range(16)])
    row("RightBit", "and its right half", [masks(c)[1] for c in range(16)])
    row("Both", "both", [masks(c)[0] | masks(c)[1] for c in range(16)])
    row("CreepTab", "256ths of a line a frame, by depth band", m.CREEP)
    row("BoulderShare", "a new row's boulder, out of 256, by depth band", m.BOULDER_SHARE)
    row("ThingShare", "and a boulder or a gem", [b + g for b, g in zip(m.BOULDER_SHARE, m.GEM_SHARE)])
    row("RockShare", "and a boulder, a gem or a rock",
        [b + g + r for b, g, r in zip(m.BOULDER_SHARE, m.GEM_SHARE, m.ROCK_SHARE)])
    bar = [min(n, 8) for n in range(16)], [max(0, n - 8) for n in range(16)]
    row("BarL", "the stamina bar's PF1, by its length: the low bits, by the middle",
        [(1 << k) - 1 for k in bar[1]])
    row("BarR", "and its PF2: the high bits", [(0xFF << (8 - k)) & 0xFF for k in bar[0]])
    open(path, "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
