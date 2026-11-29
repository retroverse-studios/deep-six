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

STACK_RESERVED = 8          # four calls deep: the black frame's BuildScreen, Floor, its raw floor, Hash

WALK = [
    (30, {}), (2, {"fire": True}), (10, {}),
    (60, {"stick": "R"}), (2, {"stick": "R", "fire": True}), (40, {"stick": "R"}),
    (200, {"stick": "R"}), (120, {"stick": "D"}), (200, {"stick": "L"}), (120, {"stick": "U"}),
    (2, {"fire": True}), (30, {}),
    (1, {"select": True}), (30, {}),
    (400, {"stick": "DR"}), (300, {"stick": "DL"}),
    (60, {"left_a": True}), (60, {"right_a": True}), (60, {"bw": True}),
    (2, {"reset": True, "left_a": True}), (400, {"stick": "R"}),
]


def check_walk(run, say):
    """The first screen, walking, a jump, a doorway and the ladder under it."""
    sym = run.sym

    def ram(name, k=0):
        return run.m.ram[(sym[name] & 0x7F) + k]

    r = run
    for _ in range(3):
        r.frame()
    say("power-on waits on the first screen, the title, with the ping", ram("gState") == 1 and ram("snd1") > 0,
        f"state {ram('gState')}, ping {ram('snd1')}")
    for _ in range(30):
        r.frame()
    r.frame(fire=True)
    r.frame()
    first = [ram(n) for n in ("gState", "lives", "ropes", "top", "shaft", "lvl", "climbX", "climbG")]
    say("fire starts a game under the hatch", first == [0, 3, 3, 0, 10, 0, 48, 20], f"{first}")
    say("with the diggers' rope hanging to the first floor", ram("info") & 2 == 2 and ram("ropeX") == 51 and ram("ledge") == 5,
        f"info ${ram('info'):02X}, rope at {ram('ropeX')}, the ceiling ${ram('ledge'):02X}")
    for _ in range(20):
        r.frame(stick="R")
    say("the stick walks him a pixel a frame", ram("climbX") == 68, f"x {ram('climbX')}")
    r.frame(stick="R", fire=True)
    top = 20
    for _ in range(19):
        r.frame(stick="R")
        top = min(top, ram("climbG"))
    say("fire jumps: 19 pixels across and 5 pairs up", (ram("climbX"), ram("climbG"), ram("mode"), top) == (87, 20, 0, 15),
        f"x {ram('climbX')}, pair {ram('climbG')}, mode {ram('mode')}, as high as pair {top}")
    for _ in range(128 - 87):                           # to the ladder down, at x 128
        r.frame(stick="R")
    for _ in range(60):
        r.frame(stick="D")
    say("down at a ladder climbs it to the next floor", (ram("lvl"), ram("climbG"), ram("mode")) == (1, 41, 0),
        f"level {ram('lvl')}, pair {ram('climbG')}, mode {ram('mode')}")
    for _ in range(8 + 10):
        r.frame(stick="R")
    say("a doorway leads to the next shaft, on a black frame", (ram("shaft"), ram("lvl")) == (11, 1) and ram("climbX") < 40,
        f"shaft {ram('shaft')}, x {ram('climbX')}")
    c = ram("clockS")
    say("the clock counts seconds", c >= 2, f"{c:02X} s")
    r.frame(select=True)
    r.frame()
    say("SELECT picks game 2, with a rope more, and waits", (ram("variation"), ram("ropes"), ram("shaft"), ram("gState"))
        == (1, 4, 10, 1))
    r.frame(reset=True)
    r.frame()
    say("RESET starts it", (ram("ropes"), ram("climbX"), ram("lives"), ram("gState")) == (4, 48, 3, 0))
