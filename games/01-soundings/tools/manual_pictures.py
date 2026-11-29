#!/usr/bin/env python3
"""The manual's pictures, drawn from the cartridge.

    python3 tools/manual_pictures.py build/soundings.bin build/soundings.sym manual/pictures

Screens. Each is one of gate 6's approved pictures in tools/scenes: a frame
the ROM drew in Gopher2600, one value per TIA pixel and line. They are
scaled 5 across and 3 down, which is near the shape a television gives a
2600 pixel. A picture in the manual is therefore a frame the cartridge
really drew, and gate 6 fails if the cartridge stops drawing it.

The chart. The whole trench, made on the model the way gate 7 makes it:
every row's walls and pillar from the cartridge's own tables, and every
thing where the generator puts it. Gate 8 compares the model's rows and
things with the ROM's on every frame, so the chart is the cartridge's. An
eel is drawn where it starts: it swims from wall to wall.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import soundings_model as sm  # noqa: E402
import prove_trench as pt  # noqa: E402
from vcs import symbols  # noqa: E402

SCREENS = {                     # manual name: gate 6 scene
    "title": "g-title",
    "dive": "g-dive",
    "things": "g-things",
    "dark": "g-dark",
    "ping": "g-ping",
    "hatch": "g-hatch",
    "floor": "g-floor",
    "over": "g-over",
}

PAPER, INK, ROCK, WATER = (247, 243, 234), (60, 56, 50), (52, 72, 132), (12, 14, 26)
KIND = {sm.MINE: (216, 72, 56), sm.EEL: (96, 200, 96), sm.VENT: (236, 236, 236),
        sm.JELLY: (220, 110, 220), sm.WRECK: (232, 150, 60), sm.HATCH: (252, 252, 84)}
ZONES = ["Sunlight", "Twilight", "Midnight", "Midnight", "Abyss", "Hadal"]


def screens(out):
    for name, scene in SCREENS.items():
        im = Image.open(os.path.join(HERE, "scenes", scene + ".png")).convert("RGB")
        w, h = im.size
        im.resize((w * 5, h * 3), Image.NEAREST).save(os.path.join(out, name + ".png"))


def chart(tab, out):
    """Six columns of 1,000 fathoms, 200 rows each, at 2 pixels a row and one
    pixel for every 2 across."""
    rows, bands = pt.whole_trench()
    rows, bands = rows[16:], bands[8:]                  # from the first row made: 0 fathoms
    cw, rh, gap, top, left = 80, 2, 34, 22, 30
    im = Image.new("RGB", (left + 6 * (cw + gap), top + 200 * rh + 10), PAPER)
    d = ImageDraw.Draw(im)
    for col in range(6):
        x0 = left + col * (cw + gap)
        d.text((x0, 4), f"{ZONES[col]}, from {col},000" if col else "Sunlight, from 0", fill=INK)
        for r in range(200):
            n = col * 200 + r
            y = top + r * rh
            if n >= len(rows):
                d.rectangle([x0, y, x0 + cw - 1, y + rh - 1], fill=ROCK)
                continue
            wall = tab.wall_line(rows[n])
            for x in range(cw):
                d.rectangle([x0 + x, y, x0 + x, y + rh - 1], fill=ROCK if wall[2 * x] else WATER)
            if r % 20 == 0 and r:
                d.text((x0 - 28, y - 5), f"{5 * n}", fill=INK)
        for k in range(col * 100, min(len(bands), col * 100 + 100)):
            kind, x, _ = bands[k]
            if kind in KIND:
                y = top + (2 * (k - col * 100) + 1) * rh
                d.rectangle([x0 + x // 2, y - 1, x0 + x // 2 + 3, y + 2], fill=KIND[kind])
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(os.path.join(out, "chart.png"))
    return len(rows), len(bands)


def main():
    rom, sym = sys.argv[1], symbols(sys.argv[2])
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "manual", "pictures")
    os.makedirs(out, exist_ok=True)
    screens(out)
    tab = sm.Tables(open(rom, "rb").read(), sym)
    n_rows, n_bands = chart(tab, out)
    print(f"manual pictures: {len(SCREENS)} screens and the chart, {n_rows} rows and {n_bands} bands, in {out}")


if __name__ == "__main__":
    main()
