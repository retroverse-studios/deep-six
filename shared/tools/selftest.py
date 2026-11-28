#!/usr/bin/env python3
"""Checks the checkers, and the shared routines no game uses yet.

    python3 shared/tools/selftest.py

1. Builds selftest.asm plain and three broken ways. The gates' running
   checks must pass the plain ROM and catch each broken one. A gate that
   has never failed proves nothing.
2. NextRoom visits all 255 room seeds and comes back. PrevRoom undoes
   NextRoom from every seed.
3. Rand16 has period 65,535 from seed 1 and never returns zero.
4. PosObject, for every x from 0 to 159: the RESP0 strobe and the HMP0
   value put player 0 at x, by the rule that a player strobed at landing
   cycle L appears at pixel 3L - 63, before HMOVE. That rule is the one
   Text48 is built on, and gate 6 has measured it there, at x = 56 and
   64, in Gopher2600. The full sweep on screen is Piton's M1 test.
5. Mul8 gives the right product for all 65,536 pairs of bytes, and Div16
   the right quotient and remainder for 20,000 divisions whose quotient
   fits a byte.
"""
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from vcs import OPS, Machine, Run, TIA_REG, symbols  # noqa: E402
RMW_NAMES = {"ASL", "ROL", "LSR", "ROR", "DEC", "INC"}
from gates import session, check_frames  # noqa: E402
from windows import ANY  # noqa: E402

SHARED = os.path.dirname(HERE)
fails = []


def say(label, ok, detail=""):
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")
    if not ok:
        fails.append(label)


def dasm_inc():
    real = os.path.realpath(subprocess.run(["which", "dasm"], capture_output=True, text=True).stdout.strip())
    return os.path.join(os.path.dirname(os.path.dirname(real)), "machines", "atari2600")


def build(tmp, define=None):
    name = define or "plain"
    out, sym = os.path.join(tmp, name + ".bin"), os.path.join(tmp, name + ".sym")
    cmd = ["dasm", os.path.join(HERE, "selftest.asm"), f"-I{SHARED}", f"-I{dasm_inc()}",
           "-f3", "-v0", f"-o{out}", f"-s{sym}"]
    if define:
        cmd.append(f"-D{define}=1")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return open(out, "rb").read(), symbols(sym)


def call(m, addr, a=0, x=0, y=0, limit=100000):
    """Run the subroutine at addr until it returns to Sentinel."""
    sentinel = m.sym_sentinel
    m.a, m.x, m.y = a, x, y
    r = sentinel - 1
    m.push(r >> 8)
    m.push(r & 0xFF)
    m.pc = addr
    for _ in range(limit):
        if m.pc == sentinel:
            return
        m.step()
    raise RuntimeError(f"${addr:04X} did not return")


# The 6502 data sheet's cycle counts, without page crossings or branches taken.
DATASHEET = {}
for _n in ("ADC", "AND", "CMP", "EOR", "LDA", "ORA", "SBC"):
    DATASHEET.update({(_n, m): c for m, c in (("imm", 2), ("zp", 3), ("zpx", 4), ("abs", 4),
                                               ("abx", 4), ("aby", 4), ("izx", 6), ("izy", 5))})
DATASHEET.update({("STA", m): c for m, c in (("zp", 3), ("zpx", 4), ("abs", 4), ("abx", 5),
                                              ("aby", 5), ("izx", 6), ("izy", 6))})
for _n in ("ASL", "LSR", "ROL", "ROR"):
    DATASHEET.update({(_n, m): c for m, c in (("acc", 2), ("zp", 5), ("zpx", 6), ("abs", 6), ("abx", 7))})
for _n in ("INC", "DEC"):
    DATASHEET.update({(_n, m): c for m, c in (("zp", 5), ("zpx", 6), ("abs", 6), ("abx", 7))})
DATASHEET.update({("LDX", "imm"): 2, ("LDX", "zp"): 3, ("LDX", "zpy"): 4, ("LDX", "abs"): 4,
                  ("LDX", "aby"): 4, ("LDY", "imm"): 2, ("LDY", "zp"): 3, ("LDY", "zpx"): 4,
                  ("LDY", "abs"): 4, ("LDY", "abx"): 4, ("STX", "zp"): 3, ("STX", "zpy"): 4,
                  ("STX", "abs"): 4, ("STY", "zp"): 3, ("STY", "zpx"): 4, ("STY", "abs"): 4,
                  ("CPX", "imm"): 2, ("CPX", "zp"): 3, ("CPX", "abs"): 4, ("CPY", "imm"): 2,
                  ("CPY", "zp"): 3, ("CPY", "abs"): 4, ("BIT", "zp"): 3, ("BIT", "abs"): 4,
                  ("JMP", "abs"): 3, ("JMP", "ind"): 5, ("JSR", "jsr"): 6, ("RTS", "rts"): 6,
                  ("RTI", "rti"): 6, ("BRK", "imp"): 7, ("PHA", "imp"): 3, ("PHP", "imp"): 3,
                  ("PLA", "imp"): 4, ("PLP", "imp"): 4})


def cycle_table():
    """Run every documented opcode once and compare its cycles with the data
    sheet: not taken and taken for branches, and a page crossed for the
    indexed reads that pay for one."""
    bad = []
    for op, (name, mode) in sorted(OPS.items()):
        if name == "BRK":
            continue                                  # the harness stops on BRK
        cases = [(False, False)]
        if mode == "rel":
            cases = [(False, False), (True, False), (True, True)]
        elif mode in ("abx", "aby", "izy") and name not in ("STA",) and name not in RMW_NAMES:
            cases = [(False, False), (False, True)]
        for taken, cross in cases:
            rom = bytearray([0xEA] * 4096)
            at = 0xF0FD if (mode == "rel" and cross) else 0xF010
            rom[0xFFC], rom[0xFFD] = at & 0xFF, at >> 8
            rom[(at & 0xFFF)] = op
            operand = {"zp": [0x90], "zpx": [0x90], "zpy": [0x90], "izx": [0x90], "izy": [0x90],
                       "imm": [0x01], "abs": [0x90, 0x01], "abx": [0x90, 0x01], "aby": [0x90, 0x01],
                       "ind": [0x90, 0x01], "jsr": [0x00, 0xF8], "rel": [0x10]}.get(mode, [])
            if name == "JMP" and mode == "abs":
                operand = [0x00, 0xF8]
            for k, b in enumerate(operand):
                rom[(at + 1 + k) & 0xFFF] = b
            m = Machine(bytes(rom))
            m.ram[0x10], m.ram[0x11] = 0x90, 0x01         # the pointer at $90
            m.ram[0x12], m.ram[0x13] = 0x90, 0x01
            m.sp = 0xF0
            m.ram[0x71], m.ram[0x72], m.ram[0x73] = 0x00, 0x00, 0xF8   # what RTS and RTI pull
            m.x = m.y = 0xFF if cross else 0
            flags = {"BPL": "n", "BMI": "n", "BVC": "v", "BVS": "v", "BCC": "c", "BCS": "c",
                     "BNE": "z", "BEQ": "z"}
            if name in flags:
                set_means_taken = name in ("BMI", "BVS", "BCS", "BEQ")
                setattr(m, flags[name], int(taken == set_means_taken))
            c0 = m.clk
            m.step()
            got = m.clk - c0
            want = 2 + taken + (taken and cross) if mode == "rel" else DATASHEET.get((name, mode), 2) + cross   # other implied ones: 2
            if got != want:
                bad.append(f"${op:02X} {name} {mode}{' taken' if taken else ''}"
                           f"{' crossing' if cross else ''}: {got}, not {want}")
    return bad


def main():
    print("selftest: the harness's cycle count for every documented opcode")
    bad = cycle_table()
    say("all 151 opcodes take the data sheet's cycles, branches and page crossings included",
        not bad, "; ".join(bad[:6]))
    kernels = {"test kernel": ("Kernel", "KernelEnd", {"WSYNC": ANY, "GRP0": [(1, 20)]})}
    script = [(300, {})]
    with tempfile.TemporaryDirectory() as tmp:
        print("selftest: the gates catch what they are for")
        rom, sym = build(tmp)
        r = session(rom, sym, kernels, script)
        say("plain ROM: 300 frames, all 262 lines, every write in its window, no overrun",
            not r["stop"] and not r["bad_frames"] and not r["violations"] and not r["overruns"]
            and r["kernel_writes"] > 0,
            f"{len(r['bad_frames'])} bad frames, {len(r['violations'])} late writes, "
            f"{len(r['overruns'])} overruns, {r['kernel_writes']} kernel writes")
        rom_l, sym_l = build(tmp, "LATE_WRITE")
        r = session(rom_l, sym_l, kernels, script)
        say("LATE_WRITE: gate 5 reports GRP0 outside its window",
            any(v[1] == "GRP0" and v[2] > 20 for v in r["violations"]),
            str(r["violations"][:1]))
        rom_f, sym_f = build(tmp, "LONG_FRAME")
        r = session(rom_f, sym_f, kernels, script)
        say("LONG_FRAME: gate 4 reports frames of 263 lines",
            any(b[1] == 263 for b in r["bad_frames"]), str(r["bad_frames"][:1]))
        rom_o, sym_o = build(tmp, "OVERRUN")
        r = session(rom_o, sym_o, kernels, script)
        say("OVERRUN: gate 5 reports logic past the timer", bool(r["overruns"]), str(r["overruns"][:1]))

        print("selftest: rand.inc")
        m = Machine(rom)
        m.sym_sentinel = sym["Sentinel"]
        seed_addr = sym["roomSeed"] & 0x7F
        seen, s = [], 1
        m.ram[seed_addr] = 1
        for _ in range(255):
            call(m, sym["NextRoom"])
            seen.append(m.ram[seed_addr])
        say("NextRoom visits all 255 non-zero seeds and returns to 1",
            len(set(seen)) == 255 and seen[-1] == 1 and 0 not in seen)
        bad = []
        for s in range(1, 256):
            m.ram[seed_addr] = s
            call(m, sym["NextRoom"])
            call(m, sym["PrevRoom"])
            if m.ram[seed_addr] != s:
                bad.append(s)
        say("PrevRoom undoes NextRoom from every seed", not bad, f"fails from {bad[:5]}")
        lo, hi = sym["randLo"] & 0x7F, sym["randHi"] & 0x7F
        m.ram[lo], m.ram[hi] = 1, 0
        period, zero = None, False
        for k in range(1, 65537):
            call(m, sym["Rand16"])
            v = m.ram[lo] | m.ram[hi] << 8
            zero |= v == 0
            if v == 1:
                period = k
                break
        say("Rand16 from 1 has period 65,535 and never reaches 0", period == 65535 and not zero,
            f"period {period}")

        print("selftest: pos.inc")
        bad = []
        for x in range(160):
            m = Machine(rom)
            m.sym_sentinel = sym["Sentinel"]
            m.logging = True
            call(m, sym["PosObject"], a=x, x=0)
            resp = [w for w in m.writes if w[2] == TIA_REG["RESP0"]]
            hm = [w for w in m.writes if w[2] == TIA_REG["HMP0"]]
            landing, shift = resp[-1][1], hm[-1][3] >> 4
            left = shift - 16 if shift >= 8 else shift
            if 3 * landing - 63 - left != x:
                bad.append((x, landing, left))
        say("PosObject puts player 0 at every x from 0 to 159", not bad,
            "; ".join(f"x {x}: RESP0 at {L}, HM {h:+d}" for x, L, h in bad[:4]))
        print("selftest: math.inc")
        m = Machine(rom)
        m.sym_sentinel = sym["Sentinel"]
        lo, hi, dv = sym["mulLo"] & 0x7F, sym["mulHi"] & 0x7F, sym["divisor"] & 0x7F
        bad = []
        for a in range(256):
            for x in range(256):
                call(m, sym["Mul8"], a=a, x=x)
                got = m.ram[hi] << 8 | m.ram[lo]
                if got != a * x:
                    bad.append((a, x, got))
        say("Mul8: A times X, all 65,536 pairs", not bad,
            "; ".join(f"{a} x {x} gave {g}" for a, x, g in bad[:4]))
        q = random.Random(7)
        bad = []
        for _ in range(20000):
            d = q.randint(1, 255)
            n = q.randint(0, d * 256 - 1)
            m.ram[hi], m.ram[lo], m.ram[dv] = n >> 8, n & 0xFF, d
            call(m, sym["Div16"])
            if (m.ram[lo], m.a, m.ram[hi]) != (n // d, n % d, n % d):
                bad.append((n, d, m.ram[lo], m.a))
        say("Div16: quotient and remainder, 20,000 divisions", not bad,
            "; ".join(f"{n} / {d} gave {g} r {r}" for n, d, g, r in bad[:4]))
    print(f"selftest: {'all pass' if not fails else str(len(fails)) + ' FAILED'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
