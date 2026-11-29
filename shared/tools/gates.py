#!/usr/bin/env python3
"""Gates 1 to 5 of docs/04-verification-spec.md, for one ROM.

    python3 shared/tools/gates.py --rom build/piton.bin --sym build/piton.sym \\
        --lst build/piton.lst --rules tools/timing.py [--frames 5000] [--seeds 20]

Gate 1  size       4,096 bytes, bytes free, no bankswitch hotspot touched.
Gate 2  opcodes    every instruction in the listing is one of the 151
                   documented opcodes. The machine also stops on any other.
Gate 3  memory     writes only to RAM, TIA and RIOT registers; the stack
                   stays inside its reserve; a cold boot with random RAM and
                   registers runs exactly like one with zeroed RAM.
Gate 4  frame      every frame: VSYNC for 3 lines, VBLANK off on line 40 and
                   on again on line 232, 262 lines from VSYNC to VSYNC. Over
                   the scripted walk and over --seeds runs of --frames frames
                   of random input.
Gate 5  cycles     every TIA write inside a kernel lands inside its window,
                   and no frame's logic is still running when its timer
                   expires.

The rules file (a game's tools/timing.py) gives KERNELS, STACK_RESERVED,
WALK and optionally check_walk(run, say).

Exit status 0 when every gate passes.
"""
import argparse
import importlib.util
import multiprocessing as mp
import os
import random
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vcs import OPS, TIA_REG, TIA_WRITE, Run, Stop, symbols  # noqa: E402

FRAME_LINES, VSYNC_LINES, VBLANK_OFF, VBLANK_ON = 262, 3, 40, 232
VSYNC_BY = 10   # VSYNC on and off must land by this cycle of their line. Emulators
                # count a frame from different points of a VSYNC that starts late
                # in a line, and then disagree by a line. See decision 19.
ALL_MNEMONICS = {n.lower() for n, _ in OPS.values()} | {
    "lax", "sax", "dcp", "dcm", "isb", "isc", "ins", "rla", "rra", "slo", "aso", "sre", "lse",
    "anc", "alr", "asr", "arr", "xaa", "ane", "las", "lar", "tas", "shs", "shx", "sxa", "shy",
    "sya", "sha", "ahx", "axa", "sbx", "axs", "lxa", "oal", "jam", "kil", "hlt", "dop", "top",
    "skb", "skw", "usbc"}


def load_rules(path):
    spec = importlib.util.spec_from_file_location("rules", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Report:
    def __init__(self):
        self.results = []

    def say(self, gate, label, ok, detail=""):
        self.results.append((gate, label, ok, detail))
        print(f"  {'ok  ' if ok else 'FAIL'}  gate {gate}: {label}{(' - ' + detail) if detail else ''}")

    def failed(self):
        return [r for r in self.results if not r[2]]


# ---------------------------------------------------------------------
# Gates 1 and 2: the file and the listing.
# ---------------------------------------------------------------------
LST_LINE = re.compile(r"^\s*\d+\s+([0-9a-fA-F]{4})\s+((?:[0-9a-fA-F]{2} )+)\s*(.*)$")


def static_gates(rom, sym, lst_path, rep):
    rep.say(1, "the ROM is exactly 4,096 bytes", len(rom) == 4096, f"{len(rom)} bytes")
    if "CodeEnd" in sym:
        free = 0xFFE0 - sym["CodeEnd"]                  # nothing may read $FFE0 to $FFF9: see below
        rep.say(1, f"bytes free below the hotspot area at $FFE0: {free}", free >= 0)
    checked, bad = 0, []
    for raw in open(lst_path, errors="replace"):
        m = LST_LINE.match(raw.rstrip("\n"))
        if not m:
            continue
        addr, byts, src = m.group(1), m.group(2).split(), m.group(3)
        src = src.split(";")[0]
        tokens = src.replace("\t", " ").split()
        mnem = next((t for t in tokens if t.split(".")[0].lower() in ALL_MNEMONICS), None)
        if mnem is None:
            continue                                    # data, or a directive
        base = mnem.split(".")[0].lower()
        op = int(byts[0], 16)
        checked += 1
        if base not in {n.lower() for n, _ in OPS.values()}:
            bad.append(f"${addr} {src.strip()}: {base} is not documented")
        elif op not in OPS or OPS[op][0].lower() != base:
            bad.append(f"${addr} {src.strip()}: opcode ${op:02X} is not a documented {base}")
    rep.say(2, f"all {checked} instructions in the listing are documented opcodes", not bad,
            "; ".join(bad[:5]))


# ---------------------------------------------------------------------
# Gates 3 to 5: running the ROM.
# ---------------------------------------------------------------------
class Watch:
    """Hooked into a Machine: checks kernel writes and collects frames."""

    def __init__(self, sym, kernels):
        self.ranges = []
        for name, (first, last, table) in kernels.items():
            win = {}
            for reg, spans in table.items():
                win[TIA_REG[reg]] = spans
            self.ranges.append((sym[first], sym[last], name, win))
        self.violations = []        # (kernel, reg, landing, pc, frame)
        self.counted = 0
        self.frame = 0

    def __call__(self, line, landing, reg, value, pc):
        for lo, hi, name, win in self.ranges:
            if lo <= pc < hi:
                self.counted += 1
                spans = win.get(reg)
                if spans is None or not any(a <= landing <= b for a, b in spans):
                    if len(self.violations) < 50:
                        self.violations.append((name, TIA_WRITE[reg], landing, pc, self.frame))
                return


def check_frames(m, first, last):
    """Frame shape for frames between VSYNC index first and last."""
    bad = []
    v = m.vsync_lines
    for i in range(first, last):
        start = v[i]
        length = v[i + 1] - start
        offs = [x - start for x in m.vsync_off_lines if start <= x < v[i + 1]]
        vb_off = [x - start for x in m.vblank_off_lines if start <= x < v[i + 1]]
        vb_on = [x - start for x in m.vblank_on_lines if start <= x < v[i + 1]]
        late = [c for ln, c in m.vsync_cycles if start <= ln < v[i + 1] and c > VSYNC_BY]
        if (length != FRAME_LINES or offs != [VSYNC_LINES] or vb_off != [VBLANK_OFF]
                or vb_on != [VBLANK_ON] or late):
            bad.append((i, length, offs, vb_off, vb_on + [f"VSYNC at cycle {c}" for c in late]))
    return bad


def random_inputs(seed, n):
    """frame -> inputs: stick and fire in runs, switches tapped and held."""
    q = random.Random(seed)
    out, f = [], 0
    left_a = right_a = bw = False
    while f < n:
        kind = q.random()
        if kind < 0.04:
            left_a = not left_a
        elif kind < 0.06:
            right_a = not right_a
        elif kind < 0.07:
            bw = not bw
        base = {"left_a": left_a, "right_a": right_a, "bw": bw}
        if kind < 0.10:
            seg = (q.randint(1, 3), dict(base, reset=True))
        elif kind < 0.20:
            seg = (q.randint(1, 40), dict(base, select=True))
        elif kind < 0.22:
            seg = (q.randint(1, 5), dict(base, reset=True, select=True))
        else:
            stick = q.choice(["", "", "L", "R", "U", "D", "UL", "UR", "DL", "DR", "LR"])
            seg = (q.randint(1, 90), dict(base, stick=stick, fire=q.random() < 0.4))
        out.append(seg)
        f += seg[0]
    return out


def session(rom, sym, kernels, script, ram_fill=None, seed=None, record=False, limit=None, cx=None):
    """Play `script`. -> dict of what the gates need. `cx`, if a game's rules
    have one, is called with the frame number and gives the eight bytes the
    collision latches read as in that frame, so that the paths a collision
    takes are run too."""
    run = Run(rom, sym, ram_fill=ram_fill, seed=seed)
    watch = Watch(sym, kernels)
    run.m.on_tia = watch
    trace = []
    first = len(run.m.vsync_lines) - 1
    n = 0
    try:
        for frames, inputs in script:
            for _ in range(frames):
                if limit is not None and n >= limit:
                    raise StopIteration
                watch.frame = run.frames
                if cx:
                    run.m.cx[:] = cx(n)
                run.frame(**inputs)
                n += 1
                if record:
                    trace.append(bytes(run.m.ram) + bytes(run.m.tia[:0x2D]))
    except StopIteration:
        pass
    except Stop as e:
        return {"stop": str(e), "frames": n}
    m = run.m
    return {
        "stop": None, "frames": n,
        "bad_frames": check_frames(m, first, len(m.vsync_lines) - 1),
        "bad_writes": m.bad_writes[:10], "bad_reads": m.bad_reads[:10],
        "sp_low": m.sp_low, "overruns": m.timer_overruns[:10],
        "headroom": min((h for _, h in m.timer_headroom), default=None),
        "headroom_by_pc": _min_by_pc(m.timer_headroom),
        "violations": watch.violations, "kernel_writes": watch.counted,
        "trace": trace, "run": run if record else None,
    }


def _min_by_pc(pairs):
    out = {}
    for pc, h in pairs:
        out[pc] = min(h, out.get(pc, h))
    return out


def _seed_job(args):
    rom, sym, rules_path, seed, frames = args
    rules = load_rules(rules_path)
    res = session(rom, sym, rules.KERNELS, random_inputs(seed, frames), limit=frames,
                  cx=getattr(rules, "collisions", None))
    res.pop("run", None)
    res.pop("trace", None)
    res["seed"] = seed
    return res


def running_gates(rom, sym, rules, rules_path, rep, frames, seeds):
    reserve = getattr(rules, "STACK_RESERVED", 6)
    sp_floor = 0xFF - reserve

    # the scripted walk, from a zeroed console
    t0 = time.time()
    walk = session(rom, sym, rules.KERNELS, rules.WALK, record=True, cx=getattr(rules, "collisions", None))
    if walk["stop"]:
        rep.say(3, "the scripted walk runs", False, walk["stop"])
        return
    nwalk = walk["frames"]

    # a cold boot with junk in RAM and the registers, same walk
    same = True
    detail = ""
    for s in range(5):
        junk = session(rom, sym, rules.KERNELS, rules.WALK, cx=getattr(rules, "collisions", None), ram_fill="random", seed=1000 + s,
                       record=True, limit=600)
        if junk["stop"] or junk["trace"] != walk["trace"][:len(junk["trace"])]:
            same = False
            k = next((i for i, (a, b) in enumerate(zip(junk["trace"], walk["trace"])) if a != b), None)
            detail = junk["stop"] or f"boot seed {1000 + s} differs from a zeroed boot at frame {k}"
            break
    rep.say(3, "a cold boot with random RAM and registers runs exactly like a zeroed one, "
               "600 frames, 5 boots", same, detail)

    # random input, in parallel
    jobs = [(rom, sym, rules_path, 1 + s, frames) for s in range(seeds)]
    with mp.Pool(min(seeds, os.cpu_count() or 1)) as pool:
        results = pool.map(_seed_job, jobs)
    stops = [r for r in results if r["stop"]]
    allres = [walk] + [r for r in results if not r["stop"]]
    nframes = sum(r["frames"] for r in allres)
    rep.say(3, "no run stopped on an unknown opcode, BRK or a runaway frame", not stops,
            "; ".join(f"seed {r['seed']}: {r['stop']}" for r in stops[:3]))

    bw = [w for r in allres for w in r["bad_writes"]]
    rep.say(3, "every write goes to RAM, a TIA register or a RIOT register", not bw,
            "; ".join(f"${pc:04X} wrote ${v:02X} to ${a:04X}" for pc, a, v in bw[:5]))
    br = [w for r in allres for w in r["bad_reads"]]
    rep.say(1, "no read of the bankswitch hotspot area $1FE0-$1FFB", not br,
            "; ".join(f"${pc:04X} read ${a:04X}" for pc, a in br[:5]))
    low = min(r["sp_low"] for r in allres)
    rep.say(3, f"the stack stays inside its {reserve} reserved bytes (lowest SP ${low:02X}, "
               f"{0xFF - low} bytes used)", low >= sp_floor)

    bad = [(r.get("seed", "walk"), b) for r in allres for b in r["bad_frames"]]
    rep.say(4, f"all {nframes:,} frames are 262 lines: VSYNC 3 from early in line 0, VBLANK off at 40, on at 232 "
               f"(the walk, {nwalk} frames, and {len(results) - len(stops)} seeds of {frames:,})",
            not bad, "; ".join(f"seed {s} frame {b[0]}: {b[1]} lines, VSYNC off {b[2]}, "
                               f"VBLANK off {b[3]} on {b[4]}" for s, b in bad[:3]))

    viol = [v for r in allres for v in r["violations"]]
    kw = sum(r["kernel_writes"] for r in allres)
    rep.say(5, f"all {kw:,} kernel writes land inside their windows", not viol,
            "; ".join(f"{k}: {reg} at cycle {c} from ${pc:04X}" for k, reg, c, pc, _ in viol[:5]))
    ov = [o for r in allres for o in r["overruns"]]
    rep.say(5, "no frame's logic outlasts its timer", not ov,
            "; ".join(f"${pc:04X} on line {ln}" for pc, ln in ov[:5]))
    by_pc = {}
    for r in allres:
        for pc, h in r["headroom_by_pc"].items():
            by_pc[pc] = min(h, by_pc.get(pc, h))
    for pc, h in sorted(by_pc.items()):
        name = next((k for k, v in sym.items() if v == pc and not k[0].isdigit()), f"${pc:04X}")
        print(f"        timer headroom at {name}: at least {h} cycles, {h / 76:.1f} lines")

    if hasattr(rules, "check_walk"):
        run = Run(rom, sym)
        run.m.on_tia = Watch(sym, rules.KERNELS)
        rules.check_walk(run, lambda label, ok, detail="": rep.say("walk", label, ok, detail))
    print(f"  ({nframes:,} frames in {time.time() - t0:.0f} s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rom", required=True)
    ap.add_argument("--sym", required=True)
    ap.add_argument("--lst", required=True)
    ap.add_argument("--rules", required=True)
    ap.add_argument("--frames", type=int, default=5000, help="frames per random seed (5,000)")
    ap.add_argument("--seeds", type=int, default=20, help="random seeds (20)")
    args = ap.parse_args()
    rom = open(args.rom, "rb").read()
    sym = symbols(args.sym)
    rules = load_rules(args.rules)
    rep = Report()
    print(f"gates 1 to 5: {args.rom}")
    static_gates(rom, sym, args.lst, rep)
    if len(rom) == 4096:
        running_gates(rom, sym, rules, args.rules, rep, args.frames, args.seeds)
    bad = rep.failed()
    print(f"gates 1 to 5: {'all pass' if not bad else str(len(bad)) + ' FAILED'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
