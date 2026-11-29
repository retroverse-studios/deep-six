"""Soundings' kernel and its write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table). Every
TIA write made by an instruction between the two labels must land inside
its register's window. See shared/tools/windows.py.

The Band kernel (src/kernel.inc) strobes HMOVE at cycle 3 of every line,
which blanks pixels 0 to 7. The first pixel that shows is pixel 8, at
cycle 25.3:

  GRP0, GRP1   by 25, on line A
  COLUPF, PF0  by 25, on line B
  PF1          by 28: it starts at pixel 16
  PF2          by 33: it starts at pixel 32
  HMP1, HMCLR  27 or later: not for 24 cycles after HMOVE
  RESP1        16 plus 5 a count, counts 0 to 11
  COLUP1       any time: it changes on pair 3 of a band, where the thing is blank

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, HM_LATE, HMOVE_LINE_EARLY as EARLY, TEXT48

BAND = {
    "WSYNC": ANY, "HMOVE": [(3, 3)],
    "GRP0": EARLY, "GRP1": EARLY,
    "COLUPF": EARLY, "PF0": EARLY, "PF1": [(1, 28)], "PF2": [(1, 33)],
    "HMP1": HM_LATE, "HMCLR": HM_LATE,
    "RESP1": [(16, 71)], "COLUP1": ANY,
}
# The gauge, in repeat mode with different halves (docs/03-engine-spec.md, section 2).
# COLUPF is written on line 40, where the playfield registers are clear.
GAUGE = {
    "WSYNC": ANY, "COLUPF": ANY,
    "PF1": [(1, 27), (40, 53)],
    "PF2": [(1, 37), (51, 64)],
    "PF0": [(29, 48), (55, 76)],
}
FOOT = {"WSYNC": ANY, "HMOVE": [(3, 3)], "COLUPF": EARLY, "GRP0": EARLY, "GRP1": EARLY,
        "PF0": EARLY, "PF1": [(1, 28)], "PF2": [(1, 33)], "CTRLPF": ANY}

KERNELS = {
    "gauge": ("BandKernel", "GaugeEnd", GAUGE),
    "lines 46 to 50": ("GaugeEnd", "Footer", {
        "WSYNC": ANY, "HMOVE": [(3, 3)], "COLUPF": EARLY, "HMP1": HM_LATE,
        "PF0": ANY, "PF1": ANY, "PF2": ANY, "CTRLPF": ANY}),
    "trench": ("PairW", "BandPageEnd", BAND),
    "line 219": ("Footer", "BandEnd", FOOT),
    "status strip": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 6          # three calls deep: Random or World, NewBand, Rand16

WALK = [
    (120, {}),
    (120, {"stick": "R"}), (240, {"stick": "L"}), (60, {"stick": "U"}), (60, {"stick": "D"}),
    (1, {"reset": True}), (60, {}),
    (300, {"fire": True}),
    (60, {"select": True}), (60, {"left_a": True}), (60, {"right_a": True}), (60, {"bw": True}),
    (90, {"reset": True}),
    (1200, {}),
]


def check_walk(run, say):
    """The scroll, the band shift and the submarine."""
    sym = run.sym

    def ram(name, k=0):
        return run.m.ram[(sym[name] & 0x7F) + k]

    r = run
    for _ in range(3):
        r.frame()
    say("the submarine starts at x 76", ram("subX") == 76, f"x {ram('subX')}")
    s0 = ram("scroll")
    r.frame()
    r.frame()
    say("the trench scrolls a pair every second frame", ram("scroll") == (s0 + 1) % 12, f"{s0} then {ram('scroll')}")
    while ram("scroll") != 11:
        r.frame()
    below = [ram("bandX", 1), ram("bandKind", 1), ram("rowByte", 2), ram("rowByte", 3)]
    while ram("scroll") == 11:
        r.frame()
    say("after 12 pairs the bands move up a slot, with their rows",
        ram("scroll") == 0 and [ram("bandX"), ram("bandKind"), ram("rowByte"), ram("rowByte", 1)] == below)
    x = ram("subX")
    for _ in range(10):
        r.frame(stick="R")
    say("the stick steers the submarine a pixel a frame", ram("subX") == x + 10, f"x {x} then {ram('subX')}")
    for _ in range(200):
        r.frame(stick="R")
    say("and it stops at x 136", ram("subX") == 136, f"x {ram('subX')}")
    seen = set()
    for _ in range(600):
        r.frame(fire=True)
        seen.add((ram("scroll"), ram("bandKind"), ram("bandX")))
    say("fire makes every scroll, 0 to 11", {s for s, _, _ in seen} == set(range(12)))
    say("and things of every kind, from x 16 to 143",
        {k for _, k, _ in seen} == set(range(8)) and min(x for _, _, x in seen) == 16 and max(x for _, _, x in seen) == 143)
