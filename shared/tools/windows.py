"""Write windows for the shared kernels, used by gate 5.

A window table maps a TIA register name to the landing cycles a write to
it may have, as a list of (first, last) pairs, inclusive. Landing cycles
run 1 to 76; see vcs.py. A register missing from a kernel's table may
not be written by that kernel at all. ANY allows the whole line.

A game's tools/timing.py lists its kernels as code ranges, each with a
table, and may import these.
"""

ANY = [(1, 76)]

# shared/text48.inc. The player copies sit at x = 56 to 103, which is
# colour clock 124 to 171, cycle 41.3 to 57. A write changes what the
# TIA shows from somewhere in the last cycle of the instruction, so a
# write landing at L takes effect between colour clocks 3L - 3 and 3L.
#   d0, d1, d2 before P0 copy 0 starts at clock 124:     L <= 41
#   d3 (GRP1) after P0 copy 0 ends at 132, before 140:    45 to 46
#   d4 (GRP0) after P1 copy 0 ends at 140, before 148:    48 to 49
#   d5 (GRP1) after P0 copy 1 ends at 148, before 156:    51 to 52
#   last GRP0 after P1 copy 1 ends at 156, before 164:    53 to 54
TEXT48 = {
    "WSYNC": ANY,
    "COLUP0": ANY, "COLUP1": ANY,
    "HMP0": [(1, 37)], "HMP1": [(1, 37)],
    "RESP0": [(40, 40)], "RESP1": [(43, 43)],
    "HMOVE": [(3, 3)],
    "HMCLR": [(27, 76)],
    "NUSIZ0": ANY, "NUSIZ1": ANY, "VDELP0": ANY, "VDELP1": ANY,
    "GRP0": [(1, 41), (48, 49), (53, 54)],
    "GRP1": [(1, 41), (45, 46), (51, 52)],
}

# Lines that strobe HMOVE at cycle 3 blank pixels 0 to 7, so the first
# visible pixel is pixel 8, colour clock 76, cycle 25.3. Writes that change
# what pixel 8 shows land by 25. PF1 starts at pixel 16 (cycle 28) and PF2
# at pixel 32 (cycle 33.3). HM registers may not be written for 24 cycles
# after HMOVE, so HMBL and HMCLR land at 27 or later.
HMOVE_LINE_EARLY = [(1, 25)]
HM_LATE = [(27, 76)]
