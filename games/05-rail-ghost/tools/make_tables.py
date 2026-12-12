#!/usr/bin/env python3
"""Rail Ghost's tables: the track's objects' pictures and the beam's tables,
as src/objects.inc, and the jump's arc from src/tune.inc, as src/tables.inc.

    python3 tools/make_tables.py src/objects.inc src/tables.inc

Player 1 is used twice down the band (decision 72), read at a pointer plus
Y, one row a pair of lines. Y counts up from the bottom of the band:

    26 to 8    the tunnel: the thing in the air, a dip in the roof, a bat
               or a flame, read at its own pointer. Its row 26 is also
               drawn over the roof's teeth above the band, so a dip hangs
               from the rock
    7          tunnel, and every picture is blank here
    6          the second reposition pair. The cart's wheels ride on 6
    5          the rail
    4          the sleepers
    3 to 0     rock under them. On 5 to 0 player 1 is the pit, read at the
               pit's pointer

So a picture in the air needs its rows 7 to 26 only, and a pit its rows 0
to 5. The pictures, the bats' two flaps and the beam's ramps share one
page, packed where one's bytes can be another's: the kernel's (zp),y and
abs,x reads must not cross a page. A bat is read at its picture less 0 to
BAT_HIGH + BAT_BOB rows, so that it can fly higher or lower: its picture
needs that many zeros before it as well.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = 27
H = 0xFF


AIR_FROM = 7            # a picture in the air is read on rows 7 to 26
PIT_ROWS = 6            # and a pit on rows 0 to 5


def pic(rows):
    """rows: {Y: bits}. -> 27 values, index Y."""
    out = [0] * ROWS
    for y, v in rows.items():
        out[y] = v
    return out


# A dip in the roof, from the top of the band down to head height (Y 14):
# rock four pixels a bit, 32 pixels wide at the roof and 8 at its tip.
DIP = [0xFF, 0xFF, 0xFF, 0x7F, 0x7E, 0x7E, 0x3E, 0x3C, 0x3C, 0x1C, 0x18, 0x18, 0x18]


def bat(rows):
    """A bat at the low bat's rows, 6 to 8: {Y: bits}."""
    return pic(rows)


# kind number, name, picture. The order of the kinds is the segment code's.
KINDS = [
    (0, "Blank", pic({})),
    # a gap: a hole 16 pixels long in the middle of the segment, through the
    # rail, the sleepers and two rows of rock. The cart touches it with its
    # wheels, on the rail's first line, only while it rides
    (1, "Gap", pic({y: 0b00111100 for y in range(2, 6)})),
    # a low hazard: the roof dips to head height (Y 14) and the cart ducks
    # under it. The standing rider's helmet is on Y 15 and 14; ducking, his
    # crown is on 13
    (2, "Low", pic({26 - i: v for i, v in enumerate(DIP)})),
    # bats: drawn through their own pointer (BatA, BatB), so these are blank
    (3, "BatLow", pic({})),
    (4, "BatHigh", pic({})),
    # a double gap: the whole segment
    (5, "GapDouble", pic({y: H for y in range(2, 6)})),
    # lamp fuel: a flame in the lamp's colour, hung at jump height (Y 18 to 22),
    (6, "Gem", pic({22: 0b00010000, 21: 0b00011000, 20: 0b00111000, 19: 0b01111100, 18: 0b00111000})),
    # the canopy, the relic this game ends on: it hangs at the mine's mouth
    # when a run rides out, twice as wide. A wing, its lines and the harness
    (7, "Canopy", pic({20: 0b00111100, 19: 0b01111110, 18: 0b11111111, 17: 0b10100101, 16: 0b01000010,
                       15: 0b01000010, 14: 0b00100100, 13: 0b00100100, 12: 0b00011000, 11: 0b00011000})),
]

# A bat: two flaps, eight frames each, at the low bat's height, Y 8 to 10,
# over the rail, where a cart riding or ducking meets it and a jumping one
# goes over it. The high bat is the same picture read 6 rows lower, so it
# flies at Y 14 to 16, where a standing rider's helmet meets it and a
# ducking one does not. Each bobs a row higher every other 16 pixels it
# flies.
BATS = [
    ("BatA", bat({10: 0b10000001, 9: 0b11011011, 8: 0b00111100})),    # wings up
    ("BatB", bat({10: 0b00011000, 9: 0b11111111, 8: 0b10000001})),    # wings down
]
BAT_HIGH = 6            # rows the high bat flies above the low one
BAT_BOB = 1             # and each bobs up a row and back as it flies


def beam_steps(t):
    """The beam's rows, by the cart's row r from 0 to 20 (4 and 5 are the
    lamp's): how many columns in front of the cart's front each starts, or
    None for no beam (the wheels' row). Decision 72: a cone, its point at
    the lamp, BEAM_FALL half columns later for each pair of lines below the
    lamp and BEAM_RISE half columns for each pair above it, so it opens
    out toward the light's reach, where every row ends."""
    out = [None]
    for r in range(1, 21):
        if r <= 3:
            out.append(((4 - r) * t["BEAM_FALL"]) >> 1)
        elif r <= 5:
            out.append(0)
        else:
            out.append(((r - 5) * t["BEAM_RISE"]) >> 1)
    return out


def tables_for(t):
    """Every table in the objects' page: name -> (first index, values), the
    values from that index on. Zeros on either side are part of each: a
    read past them would see whatever the packing put there."""
    out = {}
    for _, name, p in KINDS:
        if name in ("Gap", "GapDouble"):
            out[name] = (0, p[:PIT_ROWS])
        elif name == "Blank":
            out[name] = (0, p)
        else:
            out[name] = (AIR_FROM, p[AIR_FROM:])
    for name, p in BATS:
        n = BAT_HIGH + BAT_BOB
        out[name] = (AIR_FROM - n, [0] * n + p[AIR_FROM:])
    # the beam's ramps. With X = 32 less the column a row starts at, 0 to
    # 23: BeamL2,x is PF2's left half (columns 8 to 15, bit 0 first),
    # BeamR2,x its right half (16 to 23, bit 7 first), BeamR1,x PF1's right
    # half (24 to 31, bit 0 first), each the bits of the columns from the
    # row's start on. Us[i] is the top min(i - 16, 8) bits, so BeamL2 = Us
    # and BeamR1 = Us + 16; Ds[i] the low min(i - 8, 8) bits, BeamR2.
    us = [(0xFF << (8 - min(max(i - 16, 0), 8))) & 0xFF for i in range(40)]
    ds = [0xFF >> (8 - min(max(i - 8, 0), 8)) for i in range(24)]
    out["Us"] = (0, us)
    out["Ds"] = (0, ds)
    return out


def beam_pad(t):
    """Rows of no beam before row 0 of BeamRows: the lowest row read is the
    band's row 8 with the cart at the top of its jump."""
    return 27 - 8 - (21 - t["JUMP_HIGH"])


def beam_rows(t):
    """BeamRows, read at the cart's pointer plus Y like its picture: 255
    less the row's step, or 0 for no beam. The kernel adds 33 less the
    cart's front column, and a carry means the row starts at column 32 or
    before. Tunnel rows 26 to 8 with the cart 21 - JUMP_HIGH to 21 pairs
    into the band read rows -beam_pad to 20, and the list starts there."""
    return [0] * beam_pad(t) + [0 if s is None else 255 - s for s in beam_steps(t)]


def layout(t=None):
    """Packs every table into one block, each at the first place where it
    agrees with what is there. -> (bytes, {name: offset of its index 0})."""
    t = t or tune()
    buf, where = [], {}
    for name, (lo, vals) in tables_for(t).items():
        at = 0
        while True:
            ok = at + lo >= 0 and all(at + lo + i >= len(buf) or buf[at + lo + i] == v
                                      for i, v in enumerate(vals))
            if ok:
                break
            at += 1
        end = at + lo + len(vals)
        buf += [0] * max(0, end - len(buf))
        for i, v in enumerate(vals):
            buf[at + lo + i] = v
        where[name] = at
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


def tables(out):
    t = tune()
    lines = ["; tables.inc: made by tools/make_tables.py from src/tune.inc. Do not edit.",
             "JumpArc                         ; pairs above the rail, by the jump's pixels left / 4",
             "        .byte " + ", ".join(str(v) for v in jump_arc(t))]
    open(out, "w").write("\n".join(lines) + "\n")


def beam_file(out):
    """src/beam.inc: the beam's rows, 255 less each row's step. The kernel
    reads them at the cart's height less 27 plus Y, which must not cross a
    page: the cart's height is 15 to 21 and Y 8 to 26."""
    t = tune()
    rows, pad, top = beam_rows(t), beam_pad(t), 21 - t["JUMP_HIGH"]
    lines = ["; beam.inc: made by tools/make_tables.py from src/tune.inc. Do not edit.",
             f"BeamRowsData                    ; 255 less each row's step, or 0 for no beam: rows -{pad} to 20",
             "        .byte " + ", ".join(str(v) for v in rows),
             f"BeamRows         = BeamRowsData + {pad}",
             f"BEAM_TOP         = {top}            ; the cart's height at the top of its jump",
             f"        SAME_PAGE BeamRows-27+{top}, BeamRows+20"]
    open(out, "w").write("\n".join(lines) + "\n")


def main():
    out = sys.argv[1]
    if len(sys.argv) > 2:
        tables(sys.argv[2])
    if len(sys.argv) > 3:
        beam_file(sys.argv[3])
    t = tune()
    buf, where = layout(t)
    assert len(buf) <= 256, f"the objects' page is {len(buf)} bytes"
    lines = [
        "; objects.inc: made by tools/make_tables.py. Do not edit.",
        "; The track's objects' pictures, the bats' two flaps and the beam's",
        f"; tables, packed where their zeros allow: {len(buf)} bytes in one page.",
        "",
        "ObjPics",
    ]
    for k in range(0, len(buf), 16):
        lines.append("        .byte " + ", ".join(f"${v:02X}" for v in buf[k:k + 16]))
    lines.append("ObjPicsEnd")
    lines.append("        SAME_PAGE ObjPics, ObjPicsEnd-1")
    for _, name, _ in KINDS:
        lines.append(f"Obj{name:<14}= ObjPics + {where[name]}")
    lines += [f"BatA             = ObjPics + {where['BatA']}",
              f"BatB             = ObjPics + {where['BatB']}",
              f"BeamL2           = ObjPics + {where['Us']}",
              "BeamR1           = BeamL2 + 16",
              f"BeamR2           = ObjPics + {where['Ds']}"]
    open(out, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
