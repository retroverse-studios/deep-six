#!/usr/bin/env python3
"""Charts of Rail Ghost's four lines from the model, for the author to judge
the generator before it goes into the cartridge.

    python3 tools/track_pictures.py track [build/routes]

track/game1.png to game3.png: the whole line, 400 segments of the one track
in four rows of 100. Each segment is a cell: steel blue rail, black for a
gap with rail at its ends, all black for a double gap, brown hanging from
the top for a low hazard, violet low or high for a bat (where it starts:
it flies at the cart), and green high for lamp fuel. Under each row, the
way through that tools/prove_track.py found: blue where it jumps, yellow
where it ducks, and a grey bar for how much fuel the lamp has.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import railghost_model as m  # noqa: E402
import ride_route as rr  # noqa: E402

PAPER, INK = (247, 243, 234), (60, 56, 50)
TUNNEL, RAIL = (24, 24, 30), (122, 140, 255)
LOW_COL, BAT_COL, FUEL_COL = (110, 110, 110), (190, 90, 220), (52, 163, 52)
JUMP_COL, DUCK_COL, LAMP_COL = (40, 90, 210), (230, 170, 20), (150, 150, 150)
CW, LH, PER, ROWGAP, LEFT, TOP = 12, 24, 100, 26, 40, 30


def draw(game, route_dir, out):
    line2 = m.line2_of(game)
    line = [k for k, _ in line2]
    by_seg = {}
    if route_dir and os.path.exists(os.path.join(route_dir, f"game{game}.txt")):
        for c in rr.ride(game, route_dir)[1]:
            s = (c.px + m.MID) // m.SEG
            st = by_seg.setdefault(s, {"jump": False, "duck": False, "fuel": c.fuel})
            st["jump"] |= c.air > 0
            st["duck"] |= c.pose == 1
    rows = (len(line) + PER - 1) // PER
    h = TOP + rows * (LH + ROWGAP) + 40
    im = Image.new("RGB", (LEFT + PER * CW + 20, h), PAPER)
    d = ImageDraw.Draw(im)
    n = m.counts(line)
    d.text((LEFT, 8), f"Rail Ghost, game {game}, seed ${m.SEEDS[game - 1]:04X}: " +
           ", ".join(f"{n[k]} {m.NAMES[k]}s" for k in (m.GAP, m.GAP2, m.LOW, m.BATL, m.BATH, m.GEM)), fill=INK)
    for s, (k, c) in enumerate(line2):
        r, col = divmod(s, PER)
        x0, y0 = LEFT + col * CW, TOP + r * (LH + ROWGAP)
        if col == 0:
            d.text((4, y0 + LH // 2 - 5), f"{s}", fill=INK)
        d.rectangle([x0, y0, x0 + CW - 1, y0 + LH - 1], fill=TUNNEL)
        rail = [x0, y0 + LH - 3, x0 + CW - 1, y0 + LH - 2]
        if k == m.GAP:
            d.rectangle([x0, rail[1], x0 + 1, rail[3]], fill=RAIL)
            d.rectangle([x0 + CW - 2, rail[1], x0 + CW - 1, rail[3]], fill=RAIL)
        elif k != m.GAP2:
            d.rectangle(rail, fill=RAIL)
        if k == m.LOW:
            d.rectangle([x0 + 2, y0, x0 + CW - 3, y0 + LH // 2], fill=LOW_COL)
        elif k in m.BATS:
            yb = y0 + LH - 9 if k == m.BATL else y0 + LH // 2 - 4
            d.rectangle([x0 + 3, yb, x0 + CW - 4, yb + 3], fill=BAT_COL)
            if c:                                       # bats in company: a mark for each more
                for i in range(2 if c == 3 else 1):
                    d.rectangle([x0 + 3 + 4 * i, yb - 3, x0 + 5 + 4 * i, yb - 2], fill=BAT_COL)
        elif k == m.GEM:
            d.rectangle([x0 + 4, y0 + 2, x0 + CW - 5, y0 + 6], fill=FUEL_COL)
        st = by_seg.get(s)
        if st:
            yb = y0 + LH + 2
            if st["jump"]:
                d.rectangle([x0 + 1, yb, x0 + CW - 2, yb + 2], fill=JUMP_COL)
            if st["duck"]:
                d.rectangle([x0 + 1, yb + 3, x0 + CW - 2, yb + 5], fill=DUCK_COL)
            d.rectangle([x0, yb + 7, x0 + st["fuel"] * (CW - 1) // 255, yb + 9], fill=LAMP_COL)
    d.text((LEFT, h - 30), "blue rail, black gap, all black double gap, grey dip in the roof, violet bat (low or high, a mark over it "
                           "for each more in its company), "
                           "green fuel; under the track: blue jump, yellow duck, grey the lamp's fuel", fill=INK)
    im.save(out)


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "track"
    route_dir = sys.argv[2] if len(sys.argv) > 2 else "build/routes"
    os.makedirs(out_dir, exist_ok=True)
    for game in range(1, m.GAMES + 1):
        path = os.path.join(out_dir, f"game{game}.png")
        draw(game, route_dir, path)
        print(path)


if __name__ == "__main__":
    main()
