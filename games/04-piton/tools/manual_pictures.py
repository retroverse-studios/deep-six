#!/usr/bin/env python3
"""The manual's pictures, drawn from the cartridge.

    python3 tools/manual_pictures.py manual/pictures

Screens. Each is one of gate 6's approved pictures in tools/scenes: a frame
the ROM drew in Gopher2600, one value per TIA pixel and line. They are
scaled 5 across and 3 down, which is near the shape a television gives a
2600 pixel. A picture in the manual is therefore a frame the cartridge
really drew, and gate 6 fails if the cartridge stops drawing it.

The map. The first 64 chambers each way from the first, drawn from the
physics model's rooms: the roof's grey and brown rock, the floor and its
pit, and what is in each chamber. Gate 8 compares the model's roof and
floor with the ROM's on every frame, so the map is the cartridge's.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import piton_model as pm  # noqa: E402

SCREENS = {                     # manual name: gate 6 scene
    "waiting": "m5-room",
    "throw": "m4-throw",
    "tied": "m4-tied",
    "swing": "m4-swing",
    "relic": "m5-relic",
    "hazards": "m5-hazards",
    "between-lives": "m5-dead",
    "echo": "m5-echo",
    "over": "m5-over",
}

# The 2600's colours as the scenes show them, for the map.
GREY, BROWN, BLUE, PIT = (136, 136, 136), (120, 84, 28), (36, 36, 200), (168, 24, 24)
WHITE, YELLOW, BLACK, PAPER = (236, 236, 236), (252, 252, 84), (8, 8, 8), (247, 243, 234)


def screens(out):
    for name, scene in SCREENS.items():
        im = Image.open(os.path.join(HERE, "scenes", scene + ".png")).convert("RGB")
        w, h = im.size
        im.resize((w * 5, h * 3), Image.NEAREST).save(os.path.join(out, name + ".png"))


def chamber(seed, echo):
    """One chamber at a quarter size: 40 by 26."""
    room = pm.Room()
    room.load(seed, echo=echo)
    im = Image.new("RGB", (40, 26), BLACK)
    px = im.load()
    for y in range(8, 19):
        for x in range(40):
            px[x, y] = BLUE
    for r in range(4):                          # roof rows, 4 pairs each, drawn 2 pixels each
        for x in range(40):
            if room.roof[r][x * 4 + 2]:
                px[x, 2 * r] = px[x, 2 * r + 1] = GREY if r < 2 else BROWN
    for x in range(40):                         # the floor, or the pit's glow below it
        on = room.floor[x * 4 + 2]
        for y in (19, 20, 21):
            px[x, y] = BROWN if on else BLACK
        for y in (22, 23):
            px[x, y] = PIT
    d = ImageDraw.Draw(im)
    quiet = echo or seed >> 5 == 0b101
    if echo:                                    # the rail end, hanging from the roof
        d.line([(19, 4), (19, 11)], fill=WHITE)
        d.line([(17, 12), (21, 12)], fill=WHITE)
    elif seed >> 5 == 0b101:                    # a relic
        d.polygon([(19, 9), (22, 12), (19, 15), (16, 12)], fill=WHITE)
    if not quiet and seed & 0x10:               # a bat: a W at its height
        d.line([(26, 10), (28, 13), (30, 11), (32, 13), (34, 10)], fill=WHITE)
    if not quiet and seed & 0x08:               # a drip, where it falls
        x = ((seed & 0x7C) + 16) // 4
        d.line([(x, 9), (x, 10)], fill=YELLOW)
        d.line([(x, 14), (x, 15)], fill=YELLOW)
    return im


def ring_map(out):
    """Two maps, one each way, of 64 chambers in four rows of 16. Chamber 0
    is the first. The echo is chamber 32 with the left difficulty at B and
    64 at A, and the map shows both."""
    for name, step in (("map-right", pm.next_room), ("map-left", pm.prev_room)):
        cells, seed = [], pm.START_ROOM
        for n in range(65):
            cells.append(chamber(seed, echo=n in (32, 64)))
            seed = step(seed)
        cw, ch, gap, label = 40, 26, 4, 10
        cols, rows = 13, 5
        im = Image.new("RGB", (cols * (cw + gap) + gap, rows * (ch + gap + label) + gap), PAPER)
        d = ImageDraw.Draw(im)
        for n, cell in enumerate(cells):
            r, c = divmod(n, cols)
            if name == "map-left":
                c = cols - 1 - c                # going left reads right to left
            x, y = gap + c * (cw + gap), gap + r * (ch + gap + label)
            d.text((x, y - 1), str(n), fill=(60, 56, 50))
            im.paste(cell, (x, y + label))
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        im.save(os.path.join(out, name + ".png"))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "manual", "pictures")
    os.makedirs(out, exist_ok=True)
    screens(out)
    ring_map(out)
    print(f"manual pictures: {len(SCREENS)} screens and 2 maps in {out}")


if __name__ == "__main__":
    main()
