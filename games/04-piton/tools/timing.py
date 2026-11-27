"""Piton's kernels and their write windows, for gate 5.

KERNELS: name -> (first label, label after the end, window table).
Every TIA write made by an instruction between the two labels must land
inside its register's window.

WALK: the scripted session for gates 3 and 4: (frames, inputs) pairs
that pass through every state of the game and every change of state.
"""
from windows import TEXT48

KERNELS = {
    "status strip": ("Text48", "Text48End", TEXT48),
}

STACK_RESERVED = 6

# M0 has one state. The walk presses every switch, alone and together.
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
    (60, {"stick": "UL", "fire": True}),
    (3700, {}),
]


def check_walk(run, say):
    """Things that must be true in M0 after the walk's switch presses.
    `say(label, ok, detail)` records a result."""
    sym = run.sym

    def ram(name):
        return run.m.ram[sym[name] & 0x7F]

    r = run
    for _ in range(3):
        r.frame()
    say("game number starts at 1", ram("variation") == 0)
    for k in range(5):
        r.frame(select=True)
        r.frame()
    say("SELECT five times: game 2", ram("variation") == 1, f"variation {ram('variation')}")
    for _ in range(30):
        r.frame(select=True)
    say("holding SELECT for 30 frames counts once: game 3", ram("variation") == 2, f"variation {ram('variation')}")
    for _ in range(130):
        r.frame()
    say("the clock counts seconds", ram("secLo") >= 0x02, f"secLo ${ram('secLo'):02X}")
    r.frame(reset=True)
    say("RESET clears the clock", ram("secLo") == 0 and ram("frameCnt") <= 1)
    say("RESET keeps the game number", ram("variation") == 2)
    for _ in range(60 * 10):
        r.frame()
    say("ten seconds later the clock reads 10", ram("secLo") == 0x10, f"secLo ${ram('secLo'):02X}")
