#!/usr/bin/env python3
"""The manual's pictures, drawn from the cartridge.

    python3 tools/manual_pictures.py manual/pictures

Screens. Each is one of gate 6's approved pictures in tools/scenes: a frame
the ROM drew in Gopher2600, one value per TIA pixel and line. They are
scaled 5 across and 3 down, which is near the shape a television gives a
2600 pixel. A picture in the manual is therefore a frame the cartridge
really drew, and gate 6 fails if the cartridge stops drawing it.
tools/manual_scenes.py finds the moments they show.

The map. The whole shaft, made by the model's generator the way gate 7
walks it. Gate 8 compares the model's rows with the ROM's on every frame,
so the map is the cartridge's shaft.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import undercut_model as m  # noqa: E402

SCREENS = {                     # manual name: gate 6 scene
    "title": "g-start",
    "dig": "g-dig",
    "fall": "g-fall",
    "grub": "g-grub",
    "worm": "g-worm",
    "hit": "g-hit",
    "cavern": "g-cavern",
    "rock": "g-rock",
    "tired": "g-tired",
    "through": "g-through",
    "worn": "g-worn",
}

PAPER, INK = (247, 243, 234), (60, 56, 50)
DIRT, OPEN, START = (150, 96, 40), (14, 12, 10), (252, 252, 84)
THING = {m.BOULDER: (150, 150, 150), m.GEM: (200, 40, 40), m.ROCK: (40, 60, 150), m.PICK: (252, 160, 40)}


def font(size):
    for path in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def chart(path):
    """Four columns of 251 rows, a cell 8 pixels wide and a row 3 high."""
    rows = m.whole_shaft()[:m.END_ROW + 1]
    per, cw, rh, gap, top, left = 251, 8, 3, 70, 34, 46
    cols = (len(rows) + per - 1) // per
    im = Image.new("RGB", (left + cols * (16 * cw + gap) - gap + 90, top + per * rh + 14), PAPER)
    d = ImageDraw.Draw(im)
    f, small = font(15), font(13)
    for n, (cells, t) in enumerate(rows):
        x0, y = left + n // per * (16 * cw + gap), top + n % per * rh
        if n % per == 0:
            d.text((x0, 8), f"rows {n} to {min(n + per, len(rows)) - 1}", fill=INK, font=f)
        if n % 50 == 0 and n % per:
            d.text((x0 - 34, y - 7), str(n), fill=INK, font=small)
            d.line([(x0 - 6, y), (x0 - 2, y)], fill=INK)
        for c in range(16):
            colour = DIRT if cells[c] else OPEN
            if t and t & 15 == c:
                colour = THING[t >> 4]
            if n == m.START_OPEN - 1 and c == 8:
                colour = START
            d.rectangle([x0 + c * cw, y, x0 + c * cw + cw - 1, y + rh - 1], fill=colour)
        if t >> 4 == m.PICK:
            x = x0 + 16 * cw + 4
            d.line([(x0 + (t & 15) * cw + cw + 1, y + 1), (x + 10, y + 1)], fill=INK, width=2)
            d.text((x + 13, y - 8), "the pick", fill=INK, font=f)
        if n == m.END_ROW - 1:
            x = x0 + 16 * cw + 4
            d.text((x + 4, y - 8), "the Hollow", fill=INK, font=f)
    im.save(path)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, scene in SCREENS.items():
        im = Image.open(os.path.join(HERE, "scenes", scene + ".png")).convert("RGB")
        w, h = im.size
        im.resize((w * 5, h * 3), Image.NEAREST).save(os.path.join(out, name + ".png"))
    chart(os.path.join(out, "map.png"))
    print(f"manual pictures: {len(SCREENS)} screens and the map in {out}")


if __name__ == "__main__":
    main()
