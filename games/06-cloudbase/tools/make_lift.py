"""Writes src/lift.inc: the lift under a wingtip, from tools/air_model.py.

    python3 tools/make_lift.py src/lift.inc

StageH holds hash8(stage, HASH_STAGE) for the 16 stages. The bands' hash
is worked out in the cartridge, by BandHash.

LiftK holds CORE[strength] / 64 * PROFILE[profile][i], one signed byte,
by row (profile * 3 + strength - 1) of 16 steps i of 4 pixels from the
column's middle. Eight times it is the model's lift_at() for one column,
(CORE[strength] * PROFILE[profile][i]) >> 3, exactly, while every CORE is a
whole number of 64ths. LiftRow gives a row's first index, by profile * 4 +
strength.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import air_model as m  # noqa: E402


def main(out):
    k = []
    for prof in range(3):
        for strength in (1, 2, 3):
            if m.CORE[strength] % 64:
                sys.exit(f"make_lift: CORE_{strength} is not a whole number of 64ths")
            for i in range(16):
                v = m.CORE[strength] // 64 * m.PROFILE[prof][i]
                if not -128 <= v <= 127 or v * 8 != (m.CORE[strength] * m.PROFILE[prof][i]) >> 3:
                    sys.exit(f"make_lift: a lift does not fit a byte: {v}")
                k.append(v & 0xFF)
    rows = []
    for prof in range(3):
        for strength in range(4):
            rows.append(((prof * 3 + strength - 1) * 16) if strength else 0)
    with open(out, "w") as f:
        f.write("; lift.inc: made by tools/make_lift.py from tools/air_model.py. Do not edit.\n")
        for name, vals in (("LiftK", k),):
            f.write(name + "\n")
            for k in range(0, len(vals), 16):
                f.write("        .byte " + ", ".join(f"${v:02X}" for v in vals[k:k + 16]) + "\n")
        sh = [m.hash8(st, m.T["HASH_STAGE"]) for st in range(16)]
        f.write("StageH\n        .byte " + ", ".join(f"${v:02X}" for v in sh) + "\n")
        f.write("LiftRow                         ; by profile * 4 + strength\n")
        f.write("        .byte " + ", ".join(str(r) for r in rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
