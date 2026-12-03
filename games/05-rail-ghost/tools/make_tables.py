#!/usr/bin/env python3
"""Rail Ghost's tables: the lane objects' pictures, as src/objects.inc, and
the jump's arc and the slide's steps from src/tune.inc, as src/tables.inc.

    python3 tools/make_tables.py src/objects.inc src/tables.inc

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
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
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
    # a gap: a hole 16 pixels long in the middle of the segment, through the
    # rail, the sleepers and two rows of rock. The cart touches it with its
    # wheels, on the rail's first line, only while it rides
    (1, "Gap", pic({y: 0b00111100 for y in range(2, 6)})),
    # a slipped rail: a bent length of broken rail hanging down from the pit
    # above, with sleeper notches along its top (Y 16) and a solid bar across
    # the tunnel at head height (Y 15 and 14). The standing rider's helmet is
    # on Y 15 and 14; ducking, his crown is on 13
    (2, "Beam", pic({22: 0b11000000, 21: 0b11000000, 20: 0b01100000, 19: 0b01100000,
                     18: 0b00110000, 17: 0b00110000, 16: 0b01010101, 15: H, 14: H})),
    # a junction: a signal post standing on the rail, as tall as the tunnel,
    # with an arrow over it, a row apart, pointing to the lane the junction
    # leads to. White, so it reads as a sign and not as more rail
    (3, "JunctionUp", pic({**{y: 0b00011000 for y in range(6, 14)},
                          21: 0b00011000, 20: 0b00111100, 19: 0b01111110, 18: 0b11111111,
                          17: 0b00011000, 16: 0b00011000, 15: 0b00011000})),
    (4, "JunctionDown", pic({**{y: 0b00011000 for y in range(6, 14)},
                            21: 0b00011000, 20: 0b00011000, 19: 0b00011000,
                            18: 0b11111111, 17: 0b01111110, 16: 0b00111100, 15: 0b00011000})),
    # a lantern on a chain, at the height of the rider's hands
    (5, "Lantern", pic({**{y: 0b00010000 for y in range(14, 23)},
                       13: 0b00111000, 12: 0b01111100, 11: 0b01101100, 10: 0b01111100, 9: 0b00111000})),
    # a gem, where the cart rides through it
    (6, "Gem", pic({10: 0b00010000, 9: 0b00111000, 8: 0b01111100, 7: 0b00111000, 6: 0b00010000})),
    # a barricade: a cross of planks over the rail, too tall to jump, too low to duck
    (7, "Barricade", pic({16: H, 15: 0b11000011, 14: 0b01100110, 13: 0b00111100, 12: 0b00011000,
                         11: 0b00111100, 10: 0b01100110, 9: 0b11000011, 8: H,
                         7: 0b01000010, 6: 0b01000010, 5: 0b01000010, 4: 0b01000010})),
    # a double gap: the whole segment
    (8, "GapDouble", pic({y: H for y in range(2, 6)})),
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


def tune():
    """src/tune.inc's numbers, by name."""
    out = {}
    for raw in open(os.path.join(HERE, "..", "src", "tune.inc")):
        mt = re.match(r"^(\w+)\s*=\s*(\d+)", raw)
        if mt:
            out[mt.group(1)] = int(mt.group(2))
    return out


def jump_arc(t):
    """Pairs of lines above the rail, by what is left of the jump in 4-pixel steps."""
    n = t["JUMP_PX"] // 4
    return [round(4 * t["JUMP_HIGH"] * (1 - i / n) * (i / n)) for i in range(n + 1)]


def slide_steps(t):
    """Pairs the cart has moved toward the next lane, by frames into a slide."""
    n = t["LANE_CHANGE"]
    return [round(28 * k / n) for k in range(n + 1)]


def tables(out):
    t = tune()
    lines = ["; tables.inc: made by tools/make_tables.py from src/tune.inc. Do not edit.",
             "JumpArc                         ; pairs above the rail, by the jump's pixels left / 4",
             "        .byte " + ", ".join(str(v) for v in jump_arc(t)),
             "SlideG                          ; pairs toward the next lane, by frames into a slide",
             "        .byte " + ", ".join(str(v) for v in slide_steps(t))]
    open(out, "w").write("\n".join(lines) + "\n")


def main():
    out = sys.argv[1]
    if len(sys.argv) > 2:
        tables(sys.argv[2])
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
