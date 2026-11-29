"""Downclimb's kernel and its write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table). Every
TIA write made by an instruction between the two labels must land inside
its register's window. See shared/tools/windows.py.

The cave kernel (src/kernel.inc) strobes HMOVE at cycle 3 of every line,
which blanks pixels 0 to 7. The first pixel that shows is pixel 8, at
cycle 25.3. Open space is drawn with the playfield reflected and a ledge
with it repeated, each half written as the beam reaches it:

  GRP0, GRP1   by 25
  PF0          by 25 for the left wall; 29 to 48 for the right wall or the
               right half of a ledge; 55 or later to put the left wall back
  PF1          by 28 for the left half; 40 to 53 for the right
  PF2          by 37 for the left half; 51 to 64 for the right
  CTRLPF       by 48: the modes differ only in the right half
  HMP1, HMCLR  27 or later: not for 24 cycles after HMOVE
  RESP1        16 plus 5 a count, counts 0 to 11
  COLUP1       any time: it changes on a reposition pair, where the object is blank
  ENABL        any time: the rope is the ball

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, HM_LATE, HMOVE_LINE_EARLY as EARLY, TEXT48

CAVE = {
    "WSYNC": ANY, "HMOVE": [(3, 3)],
    "GRP0": EARLY, "GRP1": EARLY,
    "PF0": [(1, 25), (29, 48), (55, 76)],
    "PF1": [(1, 28), (40, 53)],
    "PF2": [(1, 37), (51, 64)],
    "CTRLPF": [(1, 48)],
    "HMP1": HM_LATE, "HMCLR": HM_LATE,
    "RESP1": [(16, 71)], "COLUP1": ANY, "ENABL": ANY,
}
# Lines 217 to 219: everything is cleared before the first pixel that shows.
# GRP0 is written twice: the second is for the copy vertical delay keeps.
FOOT = {"WSYNC": ANY, "PF0": EARLY, "PF1": [(1, 28)], "PF2": [(1, 37)], "GRP0": [(1, 25), (30, 76)], "GRP1": ANY,
        "ENABL": EARLY, "CTRLPF": ANY}

KERNELS = {
    "cave": ("CaveKernel", "Footer", CAVE),
    "lines 217 to 219": ("Footer", "CaveEnd", FOOT),
    "status strip": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 8          # four calls deep in the test: Logic, Random, its x, Rand16

WALK = [
    (60, {}),
    (120, {"stick": "R"}), (120, {"stick": "D"}), (200, {"stick": "L"}), (200, {"stick": "U"}),
    (300, {"fire": True}),
    (60, {"select": True}),
    (2, {"reset": True}), (60, {}),
    (300, {"stick": "DR", "fire": True}),
    (60, {"left_a": True}), (60, {"right_a": True}), (60, {"bw": True}),
]


def check_walk(run, say):
    """The test cartridge: its first room, the stick, fire and RESET."""
    sym = run.sym

    def ram(name, k=0):
        return run.m.ram[(sym[name] & 0x7F) + k]

    r = run
    for _ in range(3):
        r.frame()
    first = [ram("climbX"), ram("climbG")] + [ram("info", k) for k in range(5)] + [ram("kind", k) for k in range(4)]
    say("power-on shows the first room", first == [60, 41, 0xF2, 0xF0, 0xF0, 0xC0, 0x00, 1, 4, 2, 3], f"{first}")
    for _ in range(20):
        r.frame(stick="R")
    for _ in range(10):
        r.frame(stick="U")
    say("the stick moves the climber", (ram("climbX"), ram("climbG")) == (80, 31), f"{ram('climbX')}, {ram('climbG')}")
    for _ in range(200):
        r.frame(stick="L")
    for _ in range(100):
        r.frame(stick="D")
    say("and stops him at the edges", (ram("climbX"), ram("climbG")) == (16, 87), f"{ram('climbX')}, {ram('climbG')}")
    seen = set()
    for _ in range(200):
        r.frame(fire=True)
        seen.add((ram("climbX"), ram("climbG"), ram("ledge")))
        ok = 16 <= ram("climbX") <= 136 and 9 <= ram("climbG") <= 87 and all(ram("kind", k) < 6 for k in range(4)) \
            and all(16 <= ram("objX", k) <= 136 for k in range(4)) and 16 <= ram("ropeX") <= 143 and ram("hazOff") < 16
        if not ok:
            break
    say("fire makes a new room every frame, with everything in its range", ok and len(seen) > 190, f"{len(seen)} rooms")
    r.frame(reset=True)
    r.frame()
    say("RESET brings back the first room", (ram("climbX"), ram("climbG"), ram("ledge")) == (60, 41, 0b011010))
