"""Undercut's kernel and its write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table). Every
TIA write made by an instruction between the two labels must land inside
its register's window. See shared/tools/windows.py.

The Grid kernel (src/kernel.inc) draws a reflected playfield whose halves
differ. The left half shows PF1 from cycle 28 and PF2 from 38.7; the right
half shows PF2 from 49.3 and PF1 from 60. So in a body line:

  PF1   the left value by 27; the right value from 40 to 59
  PF2   the left value by 37; the right value at 48 exactly
  COLUPF  by 22, before the left wall
  GRP0  by 27: nothing is drawn left of pixel 16, which is cycle 28. The
        store also lets player 1's waiting picture through
  GRP1  any time: it waits behind vertical delay for the next GRP0 store

In a seam the playfield is black and both players are blank, so COLUPF by
22 is the only store that shows. HMOVE lands at 3. RESP1 lands at 19 plus
5 a count, counts 0 to 9. HMP1 is written a line before HMOVE.

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, TEXT48

BODY = {
    "WSYNC": ANY,
    "PF1": [(1, 27), (40, 59)],
    "PF2": [(1, 37), (48, 48)],
    "COLUPF": [(1, 22)],
    "GRP0": [(1, 27)],
    "GRP1": ANY,
}
SEAM = {
    "WSYNC": ANY,
    "HMP1": [(1, 76)], "COLUPF": [(1, 22)], "RESP1": [(19, 64)],
    "HMOVE": [(3, 3)], "COLUP1": ANY, "GRP1": ANY,
}
FOOT = {
    "WSYNC": ANY, "COLUPF": [(1, 22)], "PF0": [(1, 22)], "PF1": [(1, 27)], "PF2": [(1, 37)],
    "GRP0": [(1, 27)], "GRP1": [(1, 27)], "VDELP1": ANY, "CTRLPF": ANY,
}

KERNELS = {
    "line 40": ("GridKernel", "BodyW", {"WSYNC": ANY, "GRP1": ANY}),
    "body": ("BodyW", "Seam1", BODY),
    "seam": ("Seam1", "BotW", SEAM),
    "bottom row": ("BotW", "GridPageEnd", BODY),
    "footer": ("Footer", "GridEnd", FOOT),
    "status strip": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 6          # two calls deep: Random or World, NewRow, Rand16 is three: 6 bytes

WALK = [
    (120, {}),
    (60, {"stick": "R"}), (60, {"stick": "D"}), (120, {"stick": "L"}), (120, {"stick": "U"}),
    (1, {"reset": True}), (60, {}),
    (300, {"fire": True}),
    (60, {"select": True}), (60, {"left_a": True}), (60, {"right_a": True}), (60, {"bw": True}),
    (90, {"reset": True}),
    (1200, {}),
]


def check_walk(run, say):
    """The digger's cell, the scroll and the row shift."""
    sym = run.sym

    def ram(name, k=0):
        return run.m.ram[(sym[name] & 0x7F) + k]

    r = run
    for _ in range(3):
        r.frame()
    say("the digger starts at row 5, column 7", (ram("digRow"), ram("digCol")) == (5, 7),
        f"row {ram('digRow')} column {ram('digCol')}")
    s0 = ram("scroll")
    r.frame()
    say("the picture scrolls a line a frame", ram("scroll") == (s0 + 1) % 14, f"{s0} then {ram('scroll')}")
    while ram("scroll") != 13:
        r.frame()
    below = [ram(n, 1) for n in ("dirtA", "dirtB", "dirtC", "dirtD", "rowThing")]
    row = ram("digRow")
    r.frame()
    say("after 14 lines the rows move up a slot",
        ram("scroll") == 0 and [ram(n) for n in ("dirtA", "dirtB", "dirtC", "dirtD", "rowThing")] == below)
    say("and the digger goes up with his row", ram("digRow") == (row - 1) % 12, f"row {row} then {ram('digRow')}")
    col = ram("digCol")
    for _ in range(8):
        r.frame(stick="R")
    say("the stick moves the digger a cell", ram("digCol") == (col + 1) & 15, f"column {col} then {ram('digCol')}")
    seen = set()
    for _ in range(600):
        r.frame(fire=True)
        seen.add((ram("scroll"), ram("digCol"), ram("rowThing") & 15, ram("rowThing", 11) & 15))
    say("fire makes every scroll, 0 to 13", {s for s, _, _, _ in seen} == set(range(14)))
    say("and things and the digger at every column", all({v[k] for v in seen} == set(range(16)) for k in (1, 2, 3)))
