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
    "WSYNC": ANY, "COLUPF": [(1, 22)], "COLUBK": [(1, 22)], "PF0": [(1, 22)], "PF1": [(1, 27)], "PF2": [(1, 37), (60, 76)],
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

STACK_RESERVED = 12         # six calls deep: Creep, Shift, MakeRow, ClearCell, Cell, and one more for Supported's OpenCell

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
    """The game from power-on: the title, a game started by fire, digging, the
    creep, SELECT and RESET."""
    sym = run.sym

    def ram(name, k=0):
        return run.m.ram[(sym[name] & 0x7F) + k]

    r = run
    for _ in range(3):
        r.frame()
    say("power-on waits on the first screen, the title", ram("gState") == 1, f"state {ram('gState')}")
    for _ in range(2):
        r.frame(fire=True)
    r.frame()
    say("fire starts a game, the digger on the ledge in row 2, column 8",
        (ram("gState"), ram("digRow"), ram("digCol"), ram("stam")) == (0, 2, 8, 255),
        f"state {ram('gState')}, row {ram('digRow')} column {ram('digCol')}, stamina {ram('stam')}")
    s0, made0 = ram("scroll"), ram("madeLo")
    for _ in range(200):
        r.frame()
    say("the view creeps up", ram("scroll") != s0 or ram("madeLo") != made0, f"scroll {s0} then {ram('scroll')}")
    row0 = ram("digRow")
    for _ in range(40):
        r.frame(stick="D")
    say("down digs two bites and steps into the cell", ram("digRow") >= row0 + 1, f"row {row0} then {ram('digRow')}")
    r.frame(select=True)
    r.frame()
    r.frame()
    say("SELECT picks game 2, with full stamina, and waits", (ram("variation"), ram("stam"), ram("gState")) == (1, 255, 1),
        f"game {ram('variation') + 1}, stamina {ram('stam')}, state {ram('gState')}")
    r.frame(reset=True)
    r.frame()
    r.frame()
    say("RESET starts it", ram("gState") == 0, f"state {ram('gState')}")
