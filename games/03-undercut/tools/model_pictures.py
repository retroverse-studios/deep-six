#!/usr/bin/env python3
"""Pictures of Undercut from the model, for the author to judge the rules
before they go into the cartridge.

    python3 tools/model_pictures.py shaft

chart.png    the whole shaft, top to bottom in columns of 200 rows: brown is
             dirt, black open, grey a boulder, blue a gem, yellow the start
dig.gif      the first minute of tools/dig_route.py's careful digger on the
             model, drawn the way the kernel draws a frame: twelve rows of
             16 cells, the top and bottom ones in part, lighter at the top of
             each row, with the series' figure as the digger
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import undercut_model as m  # noqa: E402
import dig_route as dr  # noqa: E402

PAPER, INK = (247, 243, 234), (60, 56, 50)
DIRT, OPEN, BOULDER, GEM, START = (150, 96, 40), (14, 12, 10), (120, 120, 124), (80, 140, 230), (250, 240, 80)
SHADE = [None] + [(70 + 13 * i, 40 + 8 * i, 10 + 4 * i) for i in range(14)]     # by body line, 1 at the bottom
WALL = (110, 70, 30)
COL = {m.BOULDER: (110, 110, 114), m.WOBBLE1: (140, 140, 144), m.WOBBLE2: (170, 170, 174), m.WOBBLE3: (200, 200, 204),
       m.GEM: (80, 140, 230), m.DIAMOND: (225, 215, 255), m.FALLING: (110, 110, 114), m.GRUB_L: (90, 200, 90),
       m.GRUB_R: (90, 200, 90), m.ROCK: (60, 70, 120), m.PICK: (230, 150, 60), m.WORM: (230, 110, 200)}
# shapes as Y = 1 (the bottom) to 14, as the kernel reads them
FIGURE = [0, 0b01100110, 0b00100100, 0b00100100, 0b00011000, 0b00011000, 0b00111100, 0b00011000, 0b00100100,
          0b00100100, 0b00011000, 0, 0, 0]
SHAPES = {
    m.BOULDER: [0, 0b00111100, 0b01111110] + [0b11111111] * 8 + [0b01111110, 0b00111100, 0],
    m.GEM: [0, 0, 0b00011000, 0b00111100, 0b01111110, 0b11111111, 0b11111111, 0b01111110, 0b00111100, 0b00011000, 0, 0, 0, 0],
    m.GRUB_L: [0, 0, 0, 0b01111110, 0b11111111, 0b11111111, 0b10110111, 0b11111111, 0b01111110, 0, 0, 0, 0, 0],
}
SHAPES[m.GRUB_R] = [int(f"{b:08b}"[::-1], 2) for b in SHAPES[m.GRUB_L]]
for k in (m.WOBBLE1, m.WOBBLE2, m.WOBBLE3, m.FALLING):
    SHAPES[k] = SHAPES[m.BOULDER]
SHAPES[m.DIAMOND] = SHAPES[m.GEM]
SHAPES[m.ROCK] = [0, 0b01111110] + [0b11111111] * 10 + [0b01111110, 0]
SHAPES[m.PICK] = [0, 0, 0b00010000, 0b00010000, 0b00010000, 0b00010000, 0b00010000, 0b00010000, 0b10010001, 0b01111110,
                  0b00111100, 0, 0, 0]
SHAPES[m.WORM] = [0, 0, 0, 0, 0, 0b01101101, 0b11111111, 0b11011011, 0, 0, 0, 0, 0, 0]


def chart(out):
    rows = m.whole_shaft()
    per, cw, rh, gap, top, left = 200, 4, 2, 30, 20, 28
    cols = (len(rows) + per - 1) // per
    im = Image.new("RGB", (left + cols * (16 * cw + gap), top + per * rh + 8), PAPER)
    d = ImageDraw.Draw(im)
    for n, (cells, t) in enumerate(rows):
        x0, y = left + n // per * (16 * cw + gap), top + n % per * rh
        if n % per == 0:
            d.text((x0, 4), f"rows {n} to {min(n + per, len(rows)) - 1}", fill=INK)
        if n % 50 == 0 and n % per:
            d.text((x0 - 26, y - 5), str(n), fill=INK)
        for c in range(16):
            colour = DIRT if cells[c] else OPEN
            if t and t & 15 == c:
                colour = {m.BOULDER: BOULDER, m.GEM: GEM, m.ROCK: (60, 70, 120), m.PICK: (230, 150, 60)}[t >> 4]
            if n == m.START_OPEN - 1 and c == 8:
                colour = START
            d.rectangle([x0 + c * cw, y, x0 + c * cw + cw - 1, y + rh - 1], fill=colour)
    im.save(os.path.join(out, "chart.png"))


def frame(s):
    """One frame as the kernel would draw it, 160 by 176."""
    tall = Image.new("RGB", (160, 16 * m.ROWS), (0, 0, 0))
    px = tall.load()
    movers = [(f.row, f.col, m.FALLING) for f in s.fallers if f] + ([(s.grub.row, s.grub.col, s.grub.kind)] if s.grub else []) \
        + ([(s.worm.row, s.worm.col, m.WORM)] if s.worm else [])
    for r in range(m.ROWS):
        things = []
        if s.thing[r]:
            things.append((s.thing[r] & 15, s.thing[r] >> 4))
        things += [(c, k) for rr, c, k in movers if rr == r]
        if r == s.row:
            things.append((s.col, "digger"))
        for k_line in range(14):                        # body lines, top first
            y, Y = 16 * r + 2 + k_line, 14 - k_line
            for x in list(range(16)) + list(range(144, 160)):
                px[x, y] = WALL
            for c in range(16):
                v = s.dirt[r][c]
                for half, bit in ((0, 2), (1, 1)):
                    if v & bit:
                        for x in range(16 + 8 * c + 4 * half, 16 + 8 * c + 4 * half + 4):
                            px[x, y] = SHADE[Y]
            for c, k in things:
                shape = FIGURE if k == "digger" else SHAPES.get(k)
                if not shape:
                    continue
                bits = shape[Y - 1]
                colour = START if k == "digger" else COL[k]
                for i in range(8):
                    if bits >> (7 - i) & 1:
                        px[16 + 8 * c + i, y] = colour
    return tall.crop((0, s.scroll + 2, 160, s.scroll + 2 + 176))


def gif(out, seconds=60, every=3):
    frames = []

    def watch(s, f):
        if f % every == 0 and f < seconds * 60:
            frames.append(frame(s).resize((320, 352), Image.NEAREST))
    dr.run(False, frames=seconds * 60, watch=watch)
    frames[0].save(os.path.join(out, "dig.gif"), save_all=True, append_images=frames[1:], duration=1000 * every // 60, loop=0)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    chart(out)
    gif(out)
    print(f"model pictures: chart.png and dig.gif in {out}")


if __name__ == "__main__":
    main()
