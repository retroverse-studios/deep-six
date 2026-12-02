"""Rail Ghost's kernel and its write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table). Every
TIA write made by an instruction between the two labels must land inside
its register's window. See shared/tools/windows.py.

The lane kernel (src/kernel.inc) strobes HMOVE at cycle 3 of every line.
The playfield is reflected with PF0 always 0, so it is drawn from x 16 to
143: PF1 from cycle 28, PF2 from 33.3 for the left half. Writes land
before both, but on the sleepers' two lines, which write the right half
again so their pattern can move: PF2 at 48 exactly, between its halves,
and PF1 at 54. The cart is player 0 at x 32 to 64, twice as wide, from
cycle 33.3: its row and colour are written before it.

  GRP0, COLUP0   by 33
  GRP1           by 25: the object can be anywhere from x 8
  PF1            by 28, or at 54 on the sleepers' lines
  COLUPF         by 28
  PF2            by 33, or at 48 on the sleepers' lines
  NUSIZ1, COLUP1 any time: they change on a reposition pair, where the
                 object's row is 0
  RESP1          13 plus 5 a count, counts 0 to 12
  HMP1, HMCLR    27 or later: not for 24 cycles after HMOVE

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, HM_LATE, HMOVE_LINE_EARLY as EARLY, TEXT48

CART = [(1, 33)]
LANES = {
    "WSYNC": ANY, "HMOVE": [(3, 3)],
    "GRP0": CART, "COLUP0": CART, "GRP1": EARLY,
    "PF1": [(1, 28), (54, 54)], "PF2": [(1, 33), (48, 48)], "COLUPF": [(1, 28)],
    "NUSIZ1": ANY, "COLUP1": ANY,
    "RESP1": [(13 + 5 * n, 13 + 5 * n) for n in range(13)],
    "HMP1": HM_LATE, "HMCLR": HM_LATE,
}
# Lines 214 to 219: the cart cleared before its x, the playfield on line 218
# before it shows. GRP0 is written twice: the second is for the copy
# vertical delay keeps, which Text48 shows.
FOOT = {"WSYNC": ANY, "GRP0": [(1, 33)], "GRP1": ANY, "PF1": [(1, 28)], "PF2": [(1, 33)]}

KERNELS = {
    "lanes": ("LaneKernel", "LanesEnd", LANES),
    "lines 214 to 219": ("Footer", "FooterEnd", FOOT),
    "status strip": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 8          # three calls deep: Logic, Ride, Crash; or the test's Logic, Random, Rand16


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
            run.m.cx[2], run.m.cx[7] = (0x80 if hit & 0x80 else 0), (0x80 if hit & 0x40 else 0)
            stick = "U" if inputs.get("up") else ""
            run.frame(stick=stick, fire=inputs.get("fire", False), reset=inputs.get("reset", False),
                      select=inputs.get("select", False))
            g.frame(hit, inputs.get("up", False), False, inputs.get("fire", False), inputs.get("reset", False),
                    inputs.get("select", False))
            want, got = gate8.model_state(g), gate8.rom_state(run, sym)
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
    first = [ram("cartG"), ram("light"), ram("ghostLane")] + [ram("laneK", k) for k in range(3)] \
        + [ram("mask", k) for k in range(3)]
    say("power-on shows the first screen", first == [49, 4, 0, 0x17, 0x0F, 0x28, 0xF7, 0xFF, 0xF7], f"{first}")
    x0 = ram("objX")
    for _ in range(10):
        r.frame(stick="U")
    say("up raises the cart a pair a frame, and the objects scroll a pixel a frame",
        ram("cartG") == 39 and ram("objX") == (x0 - 10) % 160, f"{ram('cartG')}, {ram('objX')}")
    for _ in range(100):
        r.frame(stick="U")
    for _ in range(100):
        r.frame(stick="L")
    say("it stops at the top, and left turns the lantern out", (ram("cartG"), ram("light")) == (0, 0),
        f"{ram('cartG')}, {ram('light')}")
    say("in the dark every lane's mask is 0", [ram("mask", k) for k in range(3)] == [0, 0, 0])
    for _ in range(200):
        r.frame(stick="D")
    for _ in range(40):
        r.frame(stick="R")
    say("it stops at the bottom, and right turns the lantern up a level every 16 frames",
        (ram("cartG"), ram("light")) == (92, 3), f"{ram('cartG')}, {ram('light')}")
    say("the light falls off a level a lane from the cart's", [ram("mask", k) for k in range(3)] == [0xF1, 0xF3, 0xF7])
    if "Random" in sym:
        sweep_fire(r, ram, say)
    else:
        r.frame(fire=True)
        say("fire ducks", ram("pose") == 1)
        r.frame()
        say("and letting go stands up", ram("pose") == 0)
    n, g = ram("frameCnt"), ram("cartG")
    for _ in range(10):
        r.frame(select=True, stick="U")
    say("SELECT held keeps everything still, the frame count too", (ram("frameCnt"), ram("cartG")) == (n, g))
    r.frame(reset=True)
    r.frame()
    say("RESET brings back the first screen", (ram("cartG"), ram("light")) == (49, 4))


def sweep_fire(r, ram, say):
    """The SWEEP build: fire makes everything again at random, in range."""
    seen, ok = set(), True
    for _ in range(300):
        r.frame(fire=True)
        st = (ram("cartG"), ram("pose"), ram("ghostLane")) + tuple(ram(n, k) for n in ("objX", "laneK", "mask")
                                                                   for k in range(3))
        seen.add(st)
        ok &= st[0] <= 92 and st[1] < 2 and st[2] < 4 and all(x < 160 for x in st[3:6]) \
            and all(k >> 3 <= 8 for k in st[6:9]) and all(m in (0, 0xF1, 0xF3, 0xF7, 0xFF) for m in st[9:12])
    say("fire makes a new screen every frame, with everything in its range", ok and len(seen) == 300,
        f"{len(seen)} screens")
