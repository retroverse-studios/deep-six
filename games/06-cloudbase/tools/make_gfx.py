"""Writes src/gfx.inc: the page of pictures the kernel reads with (zp),y.

    python3 tools/make_gfx.py src/gfx.inc

The kernel reads a picture through a pointer and the pair count Y, so each
picture sits in a run of zero bytes that covers every Y it can be read at.
The layout, from the page's start:

  0 to 158    the wing. Its pointer is Pics for the level pose and
              Pics + 68 for the tilted one, and Y runs 1 to 90, so the
              level rows sit at 23 to 30 and the tilted rows at 91 to 98,
              each outside the other's reach.
  a thing     8 rows, stored bottom row first, with 3 zero bytes below it
              and 4 above. Its pointer is shape + 8 - Y at pair 3, and it
              is read from pair 1 of the next band at the latest. Shapes
              start at 96 or more, so that shape + 8 - 90 cannot borrow.
"""
import sys

WING_LEVEL = [        # rows from the top: four of wing, the lines, the pilot
    0b00111100,
    0b01111110,
    0b11111111,
    0b10000001,
    0b01000010,
    0b00100100,
    0b00011000,
    0b00011000,
]
WING_TILT = [         # the left tip high; REFP0 makes the right tip high
    0b01110000,
    0b11111100,
    0b11111111,
    0b10000011,
    0b01000010,
    0b00100100,
    0b00011000,
    0b00011000,
]
THINGS = [            # kind: rows from the top
    ("none", [0] * 8),
    ("bird, wings up", [0, 0, 0b10000001, 0b01000010, 0b00100100, 0b00011000, 0, 0]),
    ("bird, wings level", [0, 0, 0, 0b00011000, 0b01111110, 0b10000001, 0, 0]),
    ("cloud cap", [0, 0, 0b00011000, 0b00111100, 0b01111110, 0b11111111, 0b11111111, 0]),
]
TILT_AT = 68


def main(out):
    page = [0] * 256
    for r, v in enumerate(WING_LEVEL):
        page[30 - r] = v
    for r, v in enumerate(WING_TILT):
        page[TILT_AT + 30 - r] = v
    shapes = []
    a = 163
    none_at = 103                       # inside the wing's zeros, 99 to 158
    for name, rows in THINGS:
        at = none_at if name == "none" else a
        for j, v in enumerate(rows):
            page[at + 7 - j] = v
        shapes.append(at)
        if name != "none":
            a += 12
    end = a + 4
    assert end <= 256 and all(s >= 96 for s in shapes)
    for s in shapes:                    # the zeros a pointer reaches
        assert all(page[i] == 0 for i in list(range(s - 3, s)) + list(range(s + 8, s + 12)))
    with open(out, "w") as f:
        f.write("; gfx.inc: made by tools/make_gfx.py. Do not edit.\n")
        f.write("Pics\n")
        for i in range(0, end, 16):
            f.write("        .byte " + ", ".join(f"${v:02X}" for v in page[i:min(i + 16, end)]) + "\n")
        f.write(f"PICS_TILT       = {TILT_AT}\n")
        f.write("KShape                          ; shape + 8, by kind\n")
        f.write("        .byte " + ", ".join(f"<(Pics+{s + 8})" for s in shapes + shapes[1:3]) + "\n")
        f.write("                                ; 4 and 5: an eagle, the bird's two pictures\n")


if __name__ == "__main__":
    main(sys.argv[1])
