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
    "WSYNC": ANY, "COLUPF": ANY, "CXCLR": ANY,
    "PF1": [(1, 27), (40, 53)],
    "PF2": [(1, 37), (51, 64)],
    "PF0": [(29, 48), (55, 76)],
}
FOOT = {"WSYNC": ANY, "HMOVE": [(3, 3)], "COLUPF": EARLY, "GRP0": EARLY, "GRP1": EARLY,
        "PF0": EARLY, "PF1": [(1, 28)], "PF2": [(1, 33)], "CTRLPF": ANY}

KERNELS = {
    "gauge": ("BandKernel", "GaugeEnd", GAUGE),
    "lines 46 to 50": ("GaugeEnd", "ReposW", {
        "WSYNC": ANY, "HMOVE": [(3, 3)], "COLUPF": EARLY, "HMP1": HM_LATE,
        "PF0": ANY, "PF1": ANY, "PF2": ANY, "CTRLPF": ANY}),
    "trench": ("PairW", "BandPageEnd", BAND),
    "reposition pair": ("ReposW", "Footer", BAND),
    "line 219": ("Footer", "BandEnd", FOOT),
    "status strip": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 8          # four calls deep: Logic, NewBand, NextRow, Rand16


def collisions(n):
    """What the collision latches read in frame n of the gates' runs, which
    have no picture: the wall now and then, and a thing more rarely, so that
    every path a collision takes is run. CXP0FB is byte 2, CXPPMM byte 7."""
    cx = bytearray(8)
    if n * 7 % 13 < 3:
        cx[2] = 0x80
    if n % 53 < 2:
        cx[7] = 0x80
    return cx


WALK = [
    (60, {}),
    (2, {"fire": True}), (120, {}),
    (300, {"stick": "R"}), (300, {"stick": "L"}), (300, {"stick": "D"}), (300, {"stick": "U"}),
    (1, {"reset": True}), (60, {}),
    (1, {"select": True}), (30, {}), (2, {"fire": True}),
    (600, {"stick": "DR"}),
    (60, {"left_a": True}), (60, {"right_a": True}), (60, {"bw": True}),
    (90, {"reset": True}),
    (3000, {"stick": "D"}),
]


def check_walk(run, say):
    """Waiting, starting, steering, the dive and the switches."""
    sym = run.sym

    def ram(name, k=0):
        return run.m.ram[(sym[name] & 0x7F) + k]

    def depth():
        return ram("depthHi") << 8 | ram("depthLo")

    r = run
    for _ in range(3):
        r.frame()
    say("power-on waits", ram("gState") == 1, f"gState {ram('gState')}")
    say("with a full tank and one spare", (ram("oxygen"), ram("tanks")) == (64, 1), f"{ram('oxygen')}, {ram('tanks')}")
    say("and the title's ping going out", ram("ping") in (2, 3) and r.m.tia[0x15] & 15 == 12, f"ping {ram('ping')}, AUDC0 {r.m.tia[0x15] & 15}")
    for _ in range(60):
        r.frame()
    say("the ping runs out, and waiting, nothing moves", (ram("ping"), ram("scroll"), depth()) == (0, 0, 0), f"ping {ram('ping')}")
    r.frame(fire=True)
    say("fire starts a dive", ram("gState") == 0, f"gState {ram('gState')}")
    for _ in range(24):
        r.frame()
    say("the trench scrolls a pair every second frame", ram("scroll") == 0 and depth() == 0x10,
        f"scroll {ram('scroll')}, {depth():04X} fathoms")
    for _ in range(24):
        r.frame(stick="D")
    say("twice as fast with the stick down", depth() == 0x30, f"{depth():04X} fathoms")
    for _ in range(48):
        r.frame(stick="U")
    say("and half as fast with it up", depth() == 0x40, f"{depth():04X} fathoms")
    x = ram("subX")
    for _ in range(40):
        r.frame(stick="R")
    say("the stick steers the submarine", ram("subX") > x + 20, f"x {x} then {ram('subX')}")
    x = ram("subX")
    for _ in range(30):
        r.frame()
    say("and it drifts to a stop", ram("vx") == 0 and ram("subX") > x, f"x {x} then {ram('subX')}, speed {ram('vx')}")
    o = ram("oxygen")
    for _ in range(128):
        r.frame()
    say("oxygen drains a unit every 64 frames", ram("oxygen") == o - 2, f"{o} then {ram('oxygen')}")
    o = ram("oxygen")
    r.frame(fire=True)
    say("fire pings, for 2 units of oxygen", (ram("ping"), ram("oxygen")) == (1, o - 2), f"ping {ram('ping')}, oxygen {ram('oxygen')}")
    r.frame()
    seen = 0
    while ram("ping") and seen < 100:
        seen = max(seen, ram("ping"))
        r.frame(fire=True)                              # held: no second ping while one is going
    say("its front goes out a row every second frame, 8 rows and 7 steps more", seen == 16, f"to {seen}")
    say("and holding fire does not ping again", ram("oxygen") in (o - 2, o - 3), f"oxygen {ram('oxygen')}")
    def rows(first, byte):
        for k in range(first, 16):
            r.m.ram[(sym["rowByte"] & 0x7F) + k] = byte
    rows(0, 2 << 3)
    rows(8, 2 << 3 | 4)                                 # a pillar 32 pixels wide, below the submarine
    r.m.ram[sym["subX"] & 0x7F] = 76
    for _ in range(120):
        r.frame()
    d, o = depth(), ram("oxygen")
    for _ in range(128):
        r.frame()
    say("rock is solid: over a pillar the dive stops", depth() == d, f"{d:04X} then {depth():04X} fathoms")
    say("and resting on it costs only the time", ram("oxygen") == o - 2, f"oxygen {o} then {ram('oxygen')}")
    for _ in range(60):
        r.frame(stick="R")
    say("steered clear of it, the dive goes on", depth() > d and ram("subX") >= 96,
        f"x {ram('subX')}, {depth():04X} fathoms")
    r.m.ram[sym["subX"] & 0x7F] = 76                    # back to the middle, then walls 32 pixels wide
    r.m.ram[sym["vx"] & 0x7F] = 0
    rows(0, 8 << 3)
    for _ in range(200):
        r.frame(stick="RU")
    say("and a wall stops the submarine at its edge", ram("subX") == 152 - 32, f"x {ram('subX')}")
    r.frame(select=True)
    say("SELECT picks game 2, with two spare tanks, and waits",
        (ram("variation"), ram("tanks"), ram("gState")) == (1, 2, 1))
    r.frame()
    r.frame(reset=True)
    say("RESET starts a dive", (ram("gState"), depth()) == (0, 0))
