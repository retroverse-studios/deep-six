#!/usr/bin/env python3
"""Charts of Rail Ghost's four lines from the model, for the author to judge
the generator before it goes into the cartridge.

    python3 tools/track_pictures.py track [build/routes]

track/game1.png to game4.png: the whole line, three lanes by 400 segments,
in four rows of 100, lane 0 at the top of each. Each segment is a cell in
the colour the cartridge gives its object: steel blue rail, black for a gap
with rail at its ends, all black for a double gap, peach for a beam, yellow
for a lantern, green for a gem, red for a barricade, and a junction as a
ramp drawn up or down. The white line is the way through that
tools/prove_track.py found, in the lane the cart is in at each segment.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import railghost_model as m  # noqa: E402
import ride_route as rr  # noqa: E402

PAPER, INK = (247, 243, 234), (60, 56, 50)
TUNNEL, RAIL, ROUTE = (24, 24, 30), (122, 140, 255), (255, 255, 255)
COL = {m.BEAM: (255, 190, 130), m.LANTERN: (255, 255, 41), m.GEM: (52, 163, 52), m.BARRICADE: (236, 51, 51)}
CW, LH, PER, ROWGAP, LEFT, TOP = 12, 16, 100, 30, 40, 30


def draw(game, route_dir, out):
    line = m.make_line(m.SEEDS[game - 1])
    lane_at = {}
    if route_dir and os.path.exists(os.path.join(route_dir, f"game{game}.txt")):
        for c in rr.ride(game, route_dir)[1]:
            s = ((c.pos >> 8) + m.MID) // m.SEG
            lane_at.setdefault(s, c.lane if not c.slide else (c.lane + c.to) / 2)
    rows = (len(line) + PER - 1) // PER
    h = TOP + rows * (3 * LH + ROWGAP) + 40
    im = Image.new("RGB", (LEFT + PER * CW + 20, h), PAPER)
    d = ImageDraw.Draw(im)
    n = m.counts(line)
    d.text((LEFT, 8), f"Rail Ghost, game {game}, seed ${m.SEEDS[game - 1]:04X}: " +
           ", ".join(f"{n[k]} {m.NAMES[k]}s" for k in (m.GAP, m.GAP2, m.BEAM, m.JUP, m.JDOWN, m.LANTERN, m.GEM,
                                                       m.BARRICADE)).replace("ys", "ies"), fill=INK)
    for s, seg in enumerate(line):
        r, col = divmod(s, PER)
        x0, y0 = LEFT + col * CW, TOP + r * (3 * LH + ROWGAP)
        if col == 0:
            d.text((4, y0 + LH), f"{s}", fill=INK)
        for ln, k in enumerate(seg):
            y = y0 + ln * LH
            d.rectangle([x0, y, x0 + CW - 1, y + LH - 1], fill=TUNNEL)
            rail = [x0, y + LH - 3, x0 + CW - 1, y + LH - 2]
            if k == m.GAP:
                d.rectangle([x0, rail[1], x0 + 1, rail[3]], fill=RAIL)
                d.rectangle([x0 + CW - 2, rail[1], x0 + CW - 1, rail[3]], fill=RAIL)
            elif k != m.GAP2:
                d.rectangle(rail, fill=RAIL)
            if k in COL:
                d.rectangle([x0 + 2, y + 2, x0 + CW - 3, y + LH - 5], fill=COL[k])
            elif k in (m.JUP, m.JDOWN):
                a, b = (y + LH - 3, y + 1) if k == m.JUP else (y + 1, y + LH - 3)
                d.line([x0, a, x0 + CW - 1, b], fill=RAIL, width=2)
        if s in lane_at:
            ln = lane_at[s]
            cy = int(y0 + ln * LH + LH // 2 - 1)
            d.rectangle([x0 + 4, cy, x0 + 7, cy + 1], fill=ROUTE)
    for r in range(rows):
        y0 = TOP + r * (3 * LH + ROWGAP)
        for t in range(0, PER + 1, 10):
            if r * PER + t <= len(line):
                d.line([LEFT + t * CW, y0 + 3 * LH, LEFT + t * CW, y0 + 3 * LH + 4], fill=INK)
    d.text((LEFT, h - 30), "blue rail, black gap, all black double gap, peach beam, ramp junction, yellow lantern, "
                           "green gem, red barricade; white: the proof's way through", fill=INK)
    im.save(out)


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "track"
    route_dir = sys.argv[2] if len(sys.argv) > 2 else "build/routes"
    os.makedirs(out_dir, exist_ok=True)
    for game in range(1, 5):
        path = os.path.join(out_dir, f"game{game}.png")
        draw(game, route_dir, path)
        print(path)


if __name__ == "__main__":
    main()
