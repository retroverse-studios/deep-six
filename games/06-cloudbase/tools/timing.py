"""Cloudbase's kernel and its write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table). Every
TIA write made by an instruction between the two labels must land inside
its register's window. See shared/tools/windows.py.

The Band kernel (src/kernel.inc) strobes HMOVE at cycle 3 of every line,
which blanks pixels 0 to 7. The first pixel that shows is pixel 8, at
cycle 25.3. The playfield is reflected or repeated, never changed mid-line.

  COLUP0, COLUBK  by 25, on line A: they show from pixel 8
  GRP0            by 25, on line A. It also shows player 1's row, which
                  line B put in GRP1's delayed copy (VDELP1), so GRP1 may
                  be written at any time
  PF0, PF1, PF2   by 25, 28 and 33, on line B
  CTRLPF          by 47, before the right half starts at pixel 80
  COLUPF          any time: it changes on pair 10, two pairs before the
                  band whose colour it is, where no playfield shows in
                  another colour (src/tables1.inc)
  HMP1, HMCLR     27 or later: not for 24 cycles after HMOVE
  RESP1           16 plus 5 a count, counts 2 to 11
  COLUP1, NUSIZ1  any time: they change on pair 3, where the thing is blank

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, HM_LATE, HMOVE_LINE_EARLY as EARLY, TEXT48

BAND = {
    "WSYNC": ANY, "HMOVE": [(3, 3)],
    "COLUP0": EARLY, "COLUBK": EARLY, "GRP0": EARLY, "GRP1": ANY,
    "PF0": EARLY, "PF1": [(1, 28)], "PF2": [(1, 33)], "CTRLPF": [(1, 47)],
    "COLUPF": ANY, "HMP1": HM_LATE, "HMCLR": HM_LATE,
    "RESP1": [(26, 71)], "COLUP1": ANY, "NUSIZ1": ANY,
}
WAY_IN = {
    "WSYNC": ANY, "CXCLR": ANY, "PF0": ANY, "PF1": ANY, "PF2": ANY, "CTRLPF": ANY,
    "COLUPF": ANY, "GRP1": ANY, "HMP1": ANY,
}
# The bars, in repeat mode with different halves (docs/03-engine-spec.md, section 2).
FOOT = {
    "WSYNC": ANY, "HMOVE": [(3, 3)], "COLUBK": ANY, "COLUPF": ANY, "GRP0": ANY, "GRP1": ANY,
    "VDELP1": ANY, "CTRLPF": ANY, "REFP0": ANY,
    "PF1": [(1, 27), (40, 53), (60, 76)],
    "PF2": [(1, 37), (51, 64), (60, 76)],
    "PF0": [(1, 25), (29, 48), (55, 76)],
}

KERNELS = {
    "line A's and the reposition pair": ("PairsA", "PairsAEnd", BAND),
    "line B": ("LineB", "LineBEnd", BAND),
    "lines 40 and 41": ("Kernel", "Footer", WAY_IN),
    "line 222 and the bars": ("Footer", "KernelEnd", FOOT),
    "the title card's name": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 10         # Prepare, MakeSlot, StaticAt or ColMid: four calls deep

WALK = [
    (60, {}), (1, {"fire": True}), (5, {}),
    (900, {"stick": "U"}), (300, {"stick": "UR"}), (300, {"stick": "UL"}),
    (120, {"fire": True}), (120, {"fire": True, "stick": "L"}),
    (1400, {"stick": "U"}), (600, {"stick": "D"}), (60, {}),
    (1, {"reset": True}), (60, {}),
    (2400, {"stick": "D"}),
]
