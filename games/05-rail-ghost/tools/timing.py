"""Rail Ghost's kernel and its write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table). Every
TIA write made by an instruction between the two labels must land inside
its register's window. See shared/tools/windows.py.

The band kernel (src/kernel.inc) strobes HMOVE at cycle 3 of every line of
the band. The playfield is reflected with PF0 always 0, so it is drawn from
x 16 to 143: PF1 from cycle 28, PF2 from 33.3 for the left half. Writes
land before both, but on the lines that write the right half again (the
sleepers', so their pattern can move, the lit rows', so the light can end
anywhere, the beam's, and the roof's teeth and the bar, drawn by PFBody):
PF2 at 48 exactly, between its halves, and PF1 at 54 to 57. The cart is
player 0 at x 32 to 64, twice as wide, from cycle 33.3: its row and colour
are written before it.

  GRP0, COLUP0   by 33
  GRP1           by 25: player 1 can be anywhere from x 8. And at 71 on the
                 first reposition pair, pixel 145, past everything shown:
                 the thing's top row, for the teeth
  PF1            by 28, or at 54 to 57 for the right half
  COLUPF         by 28
  PF2            by 33, or at 48 for the right half
  NUSIZ1, COLUP1 any time: they change on a reposition pair, where player
                 1's row is 0
  RESP1          13 plus 5 a count, counts 0 to 12
  HMP1, HMCLR    27 or later: not for 24 cycles after HMOVE
  CXCLR          any time on pair 6, where nothing touches

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, HM_LATE, HMOVE_LINE_EARLY as EARLY, TEXT48

CART = [(1, 33)]
LANES = {
    "WSYNC": ANY, "HMOVE": [(3, 3)],
    "GRP0": CART, "COLUP0": CART, "GRP1": EARLY + [(71, 76)],
    "PF1": [(1, 28), (54, 57)], "PF2": [(1, 33), (48, 48)], "COLUPF": [(1, 28)],
    "NUSIZ1": ANY, "COLUP1": ANY,
    "RESP1": [(13 + 5 * n, 13 + 5 * n) for n in range(13)],
    "HMP1": HM_LATE, "HMCLR": HM_LATE, "CXCLR": ANY,
}
# The rock over the tunnel: solid, set before it shows.
ROCK = {"WSYNC": ANY, "COLUPF": [(1, 28)], "PF1": [(1, 28)], "PF2": [(1, 33)]}
# PFBody: a line of the roof's teeth or of the bar.
PFLINE = {"PF1": [(1, 28), (54, 57)], "PF2": [(1, 33), (48, 48)]}
# The bar's rails, and the hearts: PF1 for the left half only, off again before the right.
BAR = {"WSYNC": ANY, "COLUPF": ANY, "PF1": [(1, 28), (39, 54)], "PF2": [(1, 33)]}
# The ground under the track and the cavern under it, lines 161 to 219:
# every write before the playfield shows.
BELOW = {"WSYNC": ANY, "COLUPF": [(1, 28)], "PF1": [(1, 28)], "PF2": [(1, 33)]}
# Lines 158 to 160: the cart cleared before its x. GRP0 is written twice: the second is for the copy
# vertical delay keeps, which Text48 shows.
FOOT = {"WSYNC": ANY, "GRP0": [(1, 33)], "GRP1": ANY, "COLUPF": [(1, 28)], "PF1": [(1, 28)], "PF2": [(1, 33)]}

KERNELS = {
    "the rock": ("RockTop", "RockEnd", ROCK),
    "lanes": ("LaneKernel", "LanesEnd", LANES),
    "a playfield line": ("PFBody", "PFBodyEnd", PFLINE),
    "lines 158 to 160": ("Footer", "FooterEnd", FOOT),
    "the ground": ("Below", "BelowEnd", BELOW),
    "status strip": ("Text48", "Text48End", TEXT48),
    "the bar": ("Bar", "BarEnd", BAR),
}

STACK_RESERVED = 8          # three calls deep: Logic, Ride, Warn; or the test's Logic, Random, Rand16.
                            # In the kernel RockBlocks calls PFBody, which pushes one byte more: 5


def collisions(n):
    """What the latches read in frame n of the gates' random runs, which have
    no picture: the rail most frames and an object now and then, so that
    every path a collision takes is run. CXP0FB is byte 2, CXPPMM byte 7."""
    cx = bytearray(8)
    if n * 7 % 13 < 9:
        cx[2] = 0x80
    if n % 37 < 5:
        cx[7] = 0x80
    return cx


# The scripted walk. On the game: power-on, fire, a ride with jumps and
# ducks and fire, SELECT, RESET and the switches. On the SWEEP build the
# same inputs run the kernel's test.
WALK = [
    (60, {}),
    (2, {"fire": True}), (200, {}),
    (3, {"stick": "U"}), (40, {}), (30, {"stick": "D"}), (3, {"fire": True}), (60, {}),
    (100, {"stick": "D"}), (120, {"stick": "U"}), (100, {"stick": "L"}), (100, {"stick": "R"}),
    (60, {"fire": True}),
    (60, {"select": True}),
    (2, {"reset": True}), (300, {}),
    (300, {"stick": "DR", "fire": True}),
    (60, {"left_a": True}), (60, {"right_a": True}), (60, {"bw": True}),
]


def check_walk(run, say):
    """The game against the model, on a short script, or the SWEEP build's test."""
    if "Random" in run.sym:
        return check_test(run, say)
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gate8
    import railghost_model as m
    sym = run.sym
    g = m.Game(0)
    script = [({}, 30), ({"fire": True}, 1), ({}, 150), ({"up": True}, 1), ({}, 60), ({"fire": True}, 1),
              ({}, 40), ({"select": True}, 1), ({}, 20), ({"reset": True}, 1), ({}, 120)]
    seen, frame = set(), 0
    for inputs, n in script:
        for _ in range(n):
            hit = g.touch()
            prev_pic = gate8.model_pic(g)
            gate8.set_latches(run, hit)
            stick = "U" if inputs.get("up") else ""
            run.frame(stick=stick, fire=inputs.get("fire", False), reset=inputs.get("reset", False),
                      select=inputs.get("select", False))
            g.frame(hit, inputs.get("up", False), False, inputs.get("fire", False), inputs.get("reset", False),
                    inputs.get("select", False))
            want, got = gate8.model_state(g, prev_pic), gate8.rom_state(run, sym)
            if want != got:
                say("the walk's game is the model's, every frame", False,
                    f"frame {frame}: " + "; ".join(f"{k} {want[k]} {got[k]}" for k in want if want[k] != got[k])[:300])
                return
            seen.add(g.gState)
            frame += 1
    say("the walk's game is the model's, every frame: power-on, fire, a jump, SELECT, RESET",
        seen >= {m.WAIT, m.PLAY}, f"{frame} frames, states {sorted(seen)}")


def check_test(run, say):
    """The SWEEP build: its first screen, the stick, fire, SELECT and RESET."""
    sym = run.sym

    def ram(name, k=0):
        return run.m.ram[(sym[name] & 0x7F) + k]

    r = run
    for _ in range(3):
        r.frame()
    first = [ram("cartG"), ram("light"), ram("laneK"), ram("pitPtr"), ram("mask")]
    say("power-on shows the first screen: the cart riding, a gap coming, the lantern full",
        first == [21, 4, 0, sym["ObjGap"] & 0xFF, 0xFF], f"{first}")
    x0 = ram("pitX")
    for _ in range(10):
        r.frame(stick="U")
    say("up raises the cart a pair a frame, and the pit scrolls a pixel a frame",
        ram("cartG") == 11 and ram("pitX") == (x0 - 10) % 160, f"{ram('cartG')}, {ram('pitX')}")
    for _ in range(100):
        r.frame(stick="U")
    for _ in range(100):
        r.frame(stick="L")
    say("it stops at the top, and left turns the lantern out", (ram("cartG"), ram("light")) == (0, 0),
        f"{ram('cartG')}, {ram('light')}")
    say("in the dark the track's mask is 0", ram("mask") == 0)
    for _ in range(200):
        r.frame(stick="D")
    for _ in range(40):
        r.frame(stick="R")
    say("it stops at the bottom, height 36 (G_MAX, only the helmet showing), and right turns the lantern up "
        "a level every 16 frames", (ram("cartG"), ram("light")) == (36, 3), f"{ram('cartG')}, {ram('light')}")
    say("the mask follows the lantern", ram("mask") == 0xF7)
    sweep_fire(r, ram, say)
    n, g = ram("frameCnt"), ram("cartG")
    for _ in range(10):
        r.frame(select=True, stick="U")
    say("SELECT held keeps everything still, the frame count too", (ram("frameCnt"), ram("cartG")) == (n, g))
    r.frame(reset=True)
    r.frame()
    say("RESET brings back the first screen", (ram("cartG"), ram("light")) == (21, 4))


def sweep_fire(r, ram, say):
    """The SWEEP build: fire makes everything again at random, in range."""
    seen, ok = set(), True
    for _ in range(300):
        r.frame(fire=True)
        st = tuple(ram(n) for n in ("cartG", "pose", "cartX", "objX", "laneK", "objPtr", "mask", "litLo", "litHi",
                                    "pitX"))
        seen.add(st)
        ok &= st[0] <= 36 and st[1] < 2 and 32 <= st[2] <= 96 and st[3] < 160 and st[4] >> 3 <= 7 \
            and st[5] < 256 and st[6] in (0, 0xF1, 0xF3, 0xF7, 0xFF) and st[7] <= st[8] <= 31 and st[9] < 160
    say("fire makes a new screen every frame, with everything in its range", ok and len(seen) == 300,
        f"{len(seen)} screens")
