"""Rail Ghost's kernel and its write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table). Every
TIA write made by an instruction between the two labels must land inside
its register's window. See shared/tools/windows.py.

The lane kernel (src/kernel.inc) strobes HMOVE at cycle 3 of every line.
The playfield is reflected with PF0 always 0, so it is drawn from x 16 to
143: PF1 from cycle 28, PF2 from 33.3 for the left half. Writes land
before both. The cart is player 0 at x 32, twice as wide, from cycle 33.3
to 38.7: its row and colour are written before it or after it.

  GRP0, COLUP0   by 33, or from 40: before or after the cart
  GRP1           by 25: the object can be anywhere from x 8
  PF1, COLUPF    by 28
  PF2            by 33
  NUSIZ1, COLUP1 any time: they change on a reposition pair, where the
                 object's row is 0
  RESP1          13 plus 5 a count, counts 0 to 12
  HMP1, HMCLR    27 or later: not for 24 cycles after HMOVE

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, HM_LATE, HMOVE_LINE_EARLY as EARLY, TEXT48

CART = [(1, 33), (40, 76)]
LANES = {
    "WSYNC": ANY, "HMOVE": [(3, 3)],
    "GRP0": CART, "COLUP0": CART, "GRP1": EARLY,
    "PF1": [(1, 28)], "PF2": [(1, 33)], "COLUPF": [(1, 28)],
    "NUSIZ1": ANY, "COLUP1": ANY,
    "RESP1": [(13 + 5 * n, 13 + 5 * n) for n in range(13)],
    "HMP1": HM_LATE, "HMCLR": HM_LATE,
}
# Lines 214 to 219: the cart cleared before its x, the playfield on line 218
# before it shows. GRP0 is written twice: the second is for the copy
# vertical delay keeps, which Text48 shows.
FOOT = {"WSYNC": ANY, "GRP0": [(1, 33)], "GRP1": ANY, "PF1": [(1, 28)], "PF2": [(1, 33)]}

KERNELS = {
    "lanes": ("LaneKernel", "Footer", LANES),
    "lines 214 to 219": ("Footer", "FooterEnd", FOOT),
    "status strip": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 8          # three calls deep in the test: Logic, Random, Rand16

WALK = [
    (60, {}),
    (100, {"stick": "D"}), (120, {"stick": "U"}), (100, {"stick": "L"}), (100, {"stick": "R"}),
    (60, {"fire": True}),
    (60, {"select": True}),
    (2, {"reset": True}), (60, {}),
    (300, {"stick": "DR", "fire": True}),
    (60, {"left_a": True}), (60, {"right_a": True}), (60, {"bw": True}),
]


def check_walk(run, say):
    """The test cartridge: its first screen, the stick, fire, SELECT and RESET."""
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
            and all(k < 64 for k in st[6:9]) and all(m in (0, 0xF1, 0xF3, 0xF7, 0xFF) for m in st[9:12])
    say("fire makes a new screen every frame, with everything in its range", ok and len(seen) == 300,
        f"{len(seen)} screens")
