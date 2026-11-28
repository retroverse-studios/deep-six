#!/usr/bin/env python3
"""Write src/tables.inc from the physics model, so the ROM's constants and
tables are the model's and cannot drift from them.

    python3 tools/make_tables.py src/tables.inc
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piton_model as pm  # noqa: E402


def row(values):
    return "        .byte " + ", ".join(f"{v}" for v in values)


def main():
    out = sys.argv[1]
    k_lo, k_hi = pm.L_MIN >> 2, pm.L_MAX >> 2
    lines = [
        "; tables.inc: made by tools/make_tables.py from tools/piton_model.py.",
        "; Do not edit: change the model and run make.",
        "",
        f"G_LO            = {pm.G & 0xFF}",
        f"PUMP            = {pm.PUMP}",
        f"HOOK_HI         = {pm.HOOK >> 8}             ; the piton moves whole pairs and pixels",
        f"SPLAT_HI        = {pm.SPLAT >> 8}             ; SPLAT has a zero low byte",
        f"W_MAX_HI        = {pm.W_MAX >> 8}             ; so has W_MAX",
        f"WALK_HI         = {pm.WALK >> 8}",
        f"L_MIN           = {pm.L_MIN}",
        f"L_MAX           = {pm.L_MAX}",
        f"ANGLE_MAX       = {pm.ANGLE_MAX}",
        f"HEIGHT          = {pm.HEIGHT}",
        f"FLOOR_TOP       = {pm.FLOOR_TOP}",
        f"PIT_DEPTH       = {pm.PIT_TOP + 5}            ; feet this low: in the pit",
        f"STAND_Y         = {pm.FLOOR_TOP - pm.HEIGHT}",
        f"START_X         = {pm.START_X}",
        f"RESPAWN         = {pm.RESPAWN}",
        f"WIDTH_HI        = {pm.WIDTH >> 8}",
        f"ROOF_TAPS       = ${pm.ROOF_TAPS:02X}",
        f"LIVES           = {pm.LIVES}",
        f"ECHO_NEAR       = {pm.ECHO_NEAR}",
        f"ECHO_FAR        = {pm.ECHO_FAR}",
        f"RELIC_X         = {pm.RELIC_X}",
        f"RELIC_P         = {pm.RELIC_P}",
        f"RAIL_X          = {pm.RAIL_X}",
        f"RAIL_P          = {pm.RAIL_P}",
        f"TOUCH_X         = {pm.TOUCH_X}",
        f"TOUCH_P         = {pm.TOUCH_P}",
        f"BAT_P           = {pm.BAT_P}",
        f"START_ROOM_BACK = ${pm.prev_room(pm.START_ROOM):02X}             ; one room back from the first, ${pm.START_ROOM:02X}",
        f"ROOF_XOR        = ${pm.ROOF_XOR:02X}",
        f"SND_THROW       = ${pm.SND_THROW:02X}             ; sound: tone in the low four bits, pitch in the low five",
        f"SND_STRIKE      = ${pm.SND_STRIKE:02X}",
        f"SND_BREAK       = ${pm.SND_BREAK:02X}",
        f"SND_LAND        = ${pm.SND_LAND:02X}",
        f"SND_DIE         = ${pm.SND_DIE:02X}",
        f"SND_RELIC       = ${pm.SND_RELIC:02X}",
        f"SND_ECHO        = ${pm.SND_ECHO:02X}",
        f"CREAK           = ${pm.CREAK:02X}",
        f"PING            = ${pm.PING:02X}             ; tone and count in one",
        "",
        "; the floor's PF1 and PF2 by room bits 1-2; PF0 is always $F0, the ledges",
        "FloorPF1",
        row([f[1] for f in pm.FLOORS]),
        "FloorPF2",
        row([f[2] for f in pm.FLOORS]),
        "",
        "; 127 sin(2 i units), i = 0 to 32: index with |angle unit| / 2",
        "SinTab",
        row(pm.SIN[:17]),
        row(pm.SIN[17:]),
        "",
        "; atan(r / 32) in angle units, r = 0 to 32",
        "AtanTab",
        row(pm.ATAN[:17]),
        row(pm.ATAN[17:]),
        "",
        f"; 1794 / L for every fourth length: index with L / 4, from {k_lo}",
        f"KTab = * - {k_lo}",
        row([pm.KTAB[k] for k in range(k_lo, k_hi + 1)]),
        "",
    ]
    for v in pm.SIN + pm.ATAN + list(pm.KTAB.values()):
        assert 0 <= v < 256
    assert pm.SPLAT & 0xFF == 0 and pm.W_MAX & 0xFF == 0 and pm.HOOK & 0xFF == 0 and pm.WALK & 0xFF == 0
    assert pm.G < 256
    assert pm.PING & 15 == 12 and pm.PING < 32 and pm.W_MAX >> 7 < 16
    assert all(f[0] == 0xF0 for f in pm.FLOORS)
    open(out, "w").write("\n".join(lines))


if __name__ == "__main__":
    main()
