#!/usr/bin/env python3
"""Rail Ghost's lane objects, as src/objects.inc.

    python3 tools/make_tables.py src/objects.inc

A lane's object is player 1, read at its pointer plus Y for Y 26 to 0, one
row a pair of lines. Y counts up from the bottom of the lane's band:

    26 to 23   rock above the tunnel
    22 to 6    the tunnel. The cart's wheels ride on 6
    5          the rail
    4          the sleepers
    3 to 0     rock under them

Row 0 of every picture is blank. The kernel relies on it: player 1 is not
cleared on the reposition pair, so the last row it was given must be 0.

The pictures overlap where one's blank rows can be the next one's, which
saves about a fifth of the bytes. The kernel's (zp),y reads must not cross
a page, so the whole block is checked to sit in one page.
"""
import sys

ROWS = 27
H = 0xFF


def pic(rows):
    """rows: {Y: bits}. -> 27 values, index Y."""
    out = [0] * ROWS
    for y, v in rows.items():
        out[y] = v
    assert out[0] == 0
    return out


# kind number, name, picture. The order of the kinds is the segment code's.
KINDS = [
    (0, "Blank", pic({})),
    # a gap: the rail, the sleepers and two rows of rock under them are gone,
    # and the wheel row above, black on black, so the cart touches it
    (1, "Gap", pic({y: H for y in range(2, 7)})),
    # a beam across the tunnel at head height, hung from the roof at both ends.
    # The standing rider's helmet is on Y 15 and 14; ducking, his crown is on 13
    (2, "Beam", pic({15: H, 14: H, **{y: 0b10000001 for y in range(16, 23)}})),
    # a junction up: a second rail climbing away from this one, to the right
    (3, "JunctionUp", pic({6 + k: (0b11000000 >> k) & 0xFF for k in range(8)})),
    # a junction down: one falling away through the sleepers and the rock
    (4, "JunctionDown", pic({5 - k: 0b11000000 >> k for k in range(5)})),
    # a lantern on a chain, at the height of the rider's hands
    (5, "Lantern", pic({**{y: 0b00010000 for y in range(14, 23)},
                       13: 0b00111000, 12: 0b01111100, 11: 0b01101100, 10: 0b01111100, 9: 0b00111000})),
    # a gem, where the cart rides through it
    (6, "Gem", pic({10: 0b00010000, 9: 0b00111000, 8: 0b01111100, 7: 0b00111000, 6: 0b00010000})),
    # a barricade: a cross of planks over the rail, too tall to jump, too low to duck
    (7, "Barricade", pic({16: H, 15: 0b11000011, 14: 0b01100110, 13: 0b00111100, 12: 0b00011000,
                         11: 0b00111100, 10: 0b01100110, 9: 0b11000011, 8: H,
                         7: 0b01000010, 6: 0b01000010, 5: 0b01000010, 4: 0b01000010})),
]


def layout():
    """Greedy: each picture starts as far back over the block's tail as its
    leading values allow. -> (bytes, {name: offset})."""
    buf, where = [], {}
    for _, name, p in KINDS:
        best = len(buf)
        for start in range(max(0, len(buf) - ROWS), len(buf) + 1):
            tail = buf[start:]
            if tail == p[:len(tail)]:
                best = start
                break
        where[name] = best
        buf = buf[:best] + p
    return buf, where


def main():
    out = sys.argv[1]
    buf, where = layout()
    lines = [
        "; objects.inc: made by tools/make_tables.py. Do not edit.",
        "; The lane objects' pictures, row Y at the pointer plus Y, overlapping",
        f"; where their blank rows allow: {len(buf)} bytes for {len(KINDS)} pictures of {ROWS}.",
        "",
        "ObjPics",
    ]
    for k in range(0, len(buf), 16):
        lines.append("        .byte " + ", ".join(f"${v:02X}" for v in buf[k:k + 16]))
    lines.append("ObjPicsEnd")
    lines.append("        SAME_PAGE ObjPics, ObjPicsEnd-1")
    for _, name, _ in KINDS:
        lines.append(f"Obj{name:<14}= ObjPics + {where[name]}")
    open(out, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
