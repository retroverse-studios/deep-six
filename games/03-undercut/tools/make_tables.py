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


if __name__ == "__main__":
    main()
