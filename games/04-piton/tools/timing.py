"""Piton's kernels and their write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table).
Every TIA write made by an instruction between the two labels must land
inside its register's window. See shared/tools/windows.py.

The Cave kernel (src/kernel.inc, src/kernel2.inc) shows every object from
the start of line B and every playfield row from the start of line A.
GRP0 and ENABL are behind vertical delay, so when they are written in a
pair does not show: any cycle is allowed. ENAM0 and ENAM1 are written by
`php` with the stack pointer in the TIA.

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs.
"""
from windows import ANY, HM_LATE, HMOVE_LINE_EARLY as EARLY, TEXT48

OBJECTS = {
    "WSYNC": ANY, "HMOVE": [(3, 3)],
    "HMBL": HM_LATE, "HMCLR": HM_LATE,
    "GRP1": EARLY, "ENAM0": EARLY, "ENAM1": EARLY,
    "GRP0": ANY, "ENABL": ANY,
}
PLAYFIELD = {"COLUPF": EARLY, "PF0": EARLY, "PF1": [(1, 28)], "PF2": [(1, 33)]}

KERNELS = {
    "status strip": ("Text48", "Text48End", TEXT48),
    "roof": ("RoofA", "RoofEnd", {**OBJECTS, **PLAYFIELD}),
    "cave": ("CaveA", "CaveEnd", {**OBJECTS, **PLAYFIELD, "COLUBK": EARLY}),
    "floor": ("FloorA", "FloorEnd", {**OBJECTS, **PLAYFIELD, "COLUBK": EARLY}),
    "pit": ("PitA", "PitEnd", {**OBJECTS, **PLAYFIELD, "COLUBK": EARLY}),
    "line 219": ("PitEnd", "KernelEnd", {
        "WSYNC": ANY, "HMOVE": [(3, 3)],
        "COLUPF": EARLY, "COLUBK": EARLY, "GRP1": EARLY, "ENAM0": EARLY, "ENAM1": EARLY,
        "GRP0": ANY, "ENABL": ANY, "PF0": ANY, "PF1": ANY, "PF2": ANY,
        "VDELP0": ANY, "VDELBL": ANY, "REFP0": ANY, "REFP1": ANY}),
}

STACK_RESERVED = 8          # four calls deep: Physics, WFromVx, SMul, Mul8 (ToRope is reached by jmp)

WALK = [
    (120, {}),
    (1, {"select": True}), (30, {}),
    (1, {"select": True}), (30, {}),
    (1, {"select": True}), (30, {}),
    (1, {"select": True}), (30, {}),
    (1, {"select": True}), (30, {}),
    (60, {"select": True}),
    (60, {"left_a": True}),
    (60, {"right_a": True}),
    (60, {"bw": True}),
    (1, {"reset": True}), (60, {}),
    (90, {"reset": True}),
    (30, {"reset": True, "select": True}),
    (400, {"fire": True}),                  # a new rope every frame
    (60, {"stick": "UL", "fire": True}),
    (3300, {}),
]


def check_walk(run, say):
    """The switches, the clock and the run's states."""
    sym = run.sym

    def ram(name):
        return run.m.ram[sym[name] & 0x7F]

    r = run
    for _ in range(3):
        r.frame()
    say("game number starts at 1", ram("variation") == 0)
    say("power-on waits for RESET", ram("gState") == 1, f"gState {ram('gState')}")
    for k in range(5):
        r.frame(select=True)
        r.frame()
    say("SELECT five times: game 2", ram("variation") == 1, f"variation {ram('variation')}")
    for _ in range(30):
        r.frame(select=True)
    say("holding SELECT for 30 frames counts once: game 3", ram("variation") == 2,
        f"variation {ram('variation')}")
    for _ in range(130):
        r.frame()
    say("waiting, the clock stands still at game 3's 8:00",
        ram("secHi") == 8 and ram("secLo") == 0 and ram("frameCnt") == 0,
        f"{ram('secHi')}:{ram('secLo'):02X}")
    r.frame(reset=True)
    say("RESET starts a run", ram("gState") == 0, f"gState {ram('gState')}")
    say("RESET keeps the game number", ram("variation") == 2)
    say("game 3's clock starts at 8:00", ram("secHi") == 8 and ram("secLo") == 0,
        f"{ram('secHi')}:{ram('secLo'):02X}")
    for _ in range(60 * 10):
        r.frame()
    say("ten seconds later the clock reads 7:50", ram("secHi") == 7 and ram("secLo") == 0x50,
        f"{ram('secHi')}:{ram('secLo'):02X}")
    say("three lives", ram("lives") == 3, f"lives {ram('lives')}")
