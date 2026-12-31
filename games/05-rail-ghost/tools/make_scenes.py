#!/usr/bin/env python3
"""Writes tools/scenes.txt, gate 6's scenes for Rail Ghost's game, from the
way through game 1 that tools/prove_track.py keeps in build/routes.

    python3 tools/make_scenes.py [build/routes] > tools/scenes.txt

Run it again when the line or the route changes, look at every picture,
and approve them. Gopher2600 numbers frames from power-on. Each run is
game 1, started with fire on frame 10, so the route's frame p, counted
from 1, is pressed on frame p + 10 and its state is drawn on frame p + 10.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402
import ride_route as rr  # noqa: E402

START = ["BREAK FR 10", "RUN", "STICK LEFT FIRE", "BREAK FR 12", "RUN", "STICK LEFT NOFIRE"]


def ride_to(route, p, poke=()):
    """The commands that ride the route to the picture of its frame p."""
    out, up, down, at = list(START), False, False, 12
    for i, (u, d, _) in enumerate(route[:p]):
        f = i + 1 + 10
        want_up = u or (i > 0 and route[i - 1][0])      # an up is held for two frames
        if (want_up, d) != (up, down):
            out += [f"BREAK FR {f}", "RUN"]
            at = f
            if want_up != up:
                out.append("STICK LEFT " + ("UP" if want_up else "NOUP"))
            if d != down:
                out.append("STICK LEFT " + ("DOWN" if d else "NODOWN"))
            up, down = want_up, d
    last = p + 8 if poke else p + 10
    if last > at:                                       # a break on the frame it stands on never comes
        out += [f"BREAK FR {last}", "RUN"]
    if poke:
        out += [f"POKE {{{k}}} ${v:02X}" for k, v in poke] + ["STEP FRAME", "STEP FRAME"]
    return out


def main():
    route_dir = sys.argv[1] if len(sys.argv) > 1 else "build/routes"
    route = rr.read_route(os.path.join(route_dir, "game1.txt"))
    gs = rr.play(1, route)
    blank = m.PIC_AT[m.PLAIN]

    def first(cond, lo=1):
        return next(p for p in range(lo, len(gs)) if cond(gs[p], gs[p - 1]))

    def lit(g):                                         # the pit wholly inside the lamp's light
        return g.litHi * 4 + 16 >= g.pitX + 40

    pit = first(lambda g, o: g.pitPtr != blank and 92 <= g.pitX <= 108 and g.laneK == 0 and lit(g))
    flame = first(lambda g, o: g.fuel > o.fuel + 1) - 1
    high = first(lambda g, o: g.laneK >> 3 == m.BATH and 76 <= g.objX <= 92 and g.pose == 1)
    group = first(lambda g, o: g.laneK >> 3 == m.BATH and g.laneK & 7 in (1, 3) and 76 <= g.objX <= 92 and g.pose == 1)
    low = first(lambda g, o: g.laneK >> 3 == m.BATL and 104 <= g.objX <= 124)
    jump = first(lambda g, o: g.laneK >> 3 == m.BATL and 68 <= g.objX <= 76 and g.air > 0)
    dip = first(lambda g, o: g.laneK >> 3 == m.LOW and 62 <= g.objX <= 82 and g.pose == 1)
    both = first(lambda g, o: g.laneK >> 3 in m.DEADLY and g.pitPtr != blank and 80 <= g.pitX <= 136
                 and 72 <= g.objX <= 140 and g.litHi * 4 + 16 >= g.pitX + 16, 1500)
    g = m.Game(0)
    g.new_run(m.PLAY)
    crash = 0
    while g.gState == m.PLAY:
        g.frame(g.touch())
        crash += 1
    over = crash
    while g.gState != m.OVER:
        g.frame(g.touch())
        over += 1
    still = [(False, False, False)] * len(route)
    nudge = START + ["BREAK FR 60", "RUN", "STICK LEFT RIGHT", "BREAK FR 120", "RUN"]
    select = []
    for f in (10, 14):
        select += [f"BREAK FR {f}", "RUN", "PANEL HOLD SELECT", f"BREAK FR {f + 2}", "RUN", "PANEL RELEASE SELECT"]
    scenes = [
        ("m72-title", "Power-on: the series' title card, the name between two rolling bands",
         ["BREAK FR 60", "RUN"]),
        ("m72-wait", "Two seconds on, the card's turn over: game 1, waiting under the rock and its teeth, the\n"
                     "# game's number in the strip", ["BREAK FR 200", "RUN"]),
        ("m72-beam-full", "The lamp full: the beam opens out from the lamp, in warm yellow, to the light's\n"
                          "# dithered end at the right of the rail. The bar under the track has begun to fill",
         ride_to(still, 110, [("fuel", 0xFF)])),
        ("m72-beam-half", "The lamp half full (fuel = 128): the beam orange and shorter",
         ride_to(still, 110, [("fuel", 0x80)])),
        ("m72-beam-low", "The lamp nearly out (fuel = 24): the beam is gone, and the rail is lit only a little\n"
                         "# way ahead", ride_to(still, 110, [("fuel", 0x18)])),
        ("m72-low-bat", "A low bat flying at the cart in the beam, just over the rail", ride_to(route, low)),
        ("m72-low-bat-dark", "The same moment with the lamp nearly out (fuel = 24): the bat is beyond the light,\n"
                             "# so it is not drawn", ride_to(route, low, [("fuel", 0x18)])),
        ("m72-low-bat-jump", "Up pressed for the low bat: the cart going over it", ride_to(route, jump)),
        ("m72-flame-jump", "The jump for a flame: the cart in the air at the flame, which hangs at jump height",
         ride_to(route, flame)),
        ("m72-high-bat", "A high bat at the cart's helmet: the rider ducks under it", ride_to(route, high)),
        ("m72-pit", "A pit coming in the light", ride_to(route, pit)),
        ("m72-dip", "A dip in the roof, hanging from its teeth to head height: the rider ducks under it",
         ride_to(route, dip)),
        ("m72-high-bats", "Late in the run: high bats in company, the rider ducking, the bar most of the way\n"
                          "# along", ride_to(route, group)),
        ("m72-two", "Late in the run: a pit and a thing in the air on the track together", ride_to(route, both)),
        ("m72-daylight", "The mouth of the tunnel: daylight, the bar full, and the canopy hanging there. On\n"
                         "# daylight's turn: the ending's card takes the other 128 frames of every 256",
         ride_to(route, len(route) + 5 + 128)),
        ("m72-end", "The ending, which takes turns with daylight after a run that rides out with a heart left:\n"
                    "# the card, with the canopy and the words that hand on to Cloudbase (decision 87)",
         ride_to(route, len(route) + 5, poke=[("frameCnt", 0x00)])),
        ("m72-ghost", "The ghost close behind (gap 40, shown 5 pixels back) with the lamp out: a pale cart, drawn\n"
                      "# on this odd frame in place of the cart",
         START + ["BREAK FR 118", "RUN", "POKE {fuel} $00", "POKE {ghostD} $28", "STEP FRAME", "STEP FRAME",
                  "STEP FRAME"]),
        ("m72-ghost-next", "A frame before, an even one: the cart, whose latches count, and no ghost",
         START + ["BREAK FR 118", "RUN", "POKE {fuel} $00", "POKE {ghostD} $28", "STEP FRAME", "STEP FRAME"]),
        ("m72-ghost-far", "The ghost at its furthest, at the cave's left edge: drawn a frame in 4",
         START + ["BREAK FR 119", "RUN"]),
        ("m72-back", "Left held for a second: the cart nudged back toward the ghost",
         START + ["BREAK FR 60", "RUN", "STICK LEFT LEFT", "BREAK FR 120", "RUN"]),
        ("m72-crash", "Hands off, into the first thing on the line: a heart lost, the track flashing",
         START + [f"BREAK FR {crash + 20}", "RUN"]),
        ("m72-over", "The third heart lost and the flash over: the run stands where it ended, and fire starts again",
         START + [f"BREAK FR {over + 20}", "RUN"]),
        ("m72-game3", "SELECT twice: game 3, the hard one, waiting", select + ["BREAK FR 30", "RUN"]),
        ("m72-nudge", "Right held for a second: the cart nudged forward to the front of its window, 32\n"
                      "# pixels ahead of its rest place, its beam with it", nudge),
    ]
    print("# Gate 6 scenes for Rail Ghost's game (decision 72). Made by tools/make_scenes.py\n"
          "# from build/routes/game1.txt: do not edit. See shared/tools/scenes.py. The\n"
          "# SWEEP build's kernel test has its own, in scenes-sweep.txt.\n"
          "#\n"
          "# Gopher2600 numbers frames from power-on. Each run is game 1 (seed "
          f"${m.SEEDS[0]:04X}),\n"
          "# started with fire on frame 10: the way through's frame p is pressed on frame\n"
          "# p + 10 and drawn on frame p + 10. POKE sets a byte, by its name in the symbol\n"
          "# file, to show the lamp or the ghost at a level the way through does not reach\n"
          "# there.")
    for name, about, cmds in scenes:
        print(f"\n# {about}\n[{name}]")
        print("\n".join(cmds))


if __name__ == "__main__":
    main()
