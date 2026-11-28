#!/usr/bin/env python3
"""Gate 8 for Piton: the ROM against the physics model, frame by frame.

    python3 tools/gate8.py build/piton.bin build/piton.sym [--frames 3000] [--seeds 12]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/piton_model.py, and after every frame compares the climber's whole
state and the roof's rock. Any difference fails the gate, and the report
shows the frame, the input and both states.

The frame RESET is pressed builds the room and the climber afresh, and the
climber does not move in it. In every other frame the model takes one step.

Two kinds of player:
  random    sticks and fire held for random lengths, and now and then RESET
  climber   plays the game: walks to a spot, throws, climbs, pumps with the
            swing (sometimes by climbing at the bottom too), lets go at a
            random point, and starts again. It reads the model's state to
            decide, which is fair while the two agree, and they must.
Both count what they did, so a pass shows what was covered. The players
reach the costliest frames, such as a piton holding in mid-air, more often
than gates 4 and 5's random input does, so this gate also fails on any
frame whose logic outlasts its timer or that is not 262 lines, and on
the stack going past its reserved bytes.

    --mutate NAME=VALUE   changes one of the model's constants first. The
                          gate must then fail: a check of the checker.
"""
import argparse
import multiprocessing as mp
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import piton_model as pm  # noqa: E402
from vcs import Run, Stop, symbols  # noqa: E402
from timing import STACK_RESERVED  # noqa: E402

MODES = [pm.GROUND, pm.AIR, pm.ROPE, pm.TIED, pm.DEAD]
STICKS = ["", "", "L", "R", "U", "D", "UL", "UR", "DL", "DR", "LR"]


def s16(lo, hi):
    v = hi << 8 | lo
    return v - 0x10000 if v & 0x8000 else v


def rom_state(run, sym):
    """The ROM's state, in the model's terms."""
    def b(n):
        return run.m.ram[sym[n] & 0x7F]

    def u(n):
        return b(n + "Hi") << 8 | b(n + "Lo")

    def s(n):
        return s16(b(n + "Lo"), b(n + "Hi"))

    mode = b("pMode")
    out = {
        "mode": MODES[mode] if mode < len(MODES) else f"bad mode {mode}",
        "x": u("cx"), "y": u("cy"), "vx": s("vx"), "vy": s("vy"),
        "facing": 1 if b("facing") == 1 else -1 if b("facing") == 0xFF else f"bad {b('facing')}",
        "ax": b("ancX"), "ay": b("ancY"), "L": b("ropeL"),
        "angle": s("ang"), "w": s("w"),
        "piton": None if b("pDir") == 0 else (u("px"), u("py"), b("pDir") - 2),
        "last_fire": bool(b("firePrev") & 0x80),
        "dead_time": b("deadTime"),
        "parity": b("tick") & 1,
    }
    roof = sym["roofPF0"] & 0x7F
    out["roof"] = [pm.pf_bits(run.m.ram[roof + r], run.m.ram[roof + 4 + r], run.m.ram[roof + 8 + r])
                   for r in range(4)]
    return out


def model_state(s, room):
    return {
        "mode": s.mode, "x": s.x & 0xFFFF, "y": s.y, "vx": s.vx, "vy": s.vy, "facing": s.facing,
        "ax": s.ax, "ay": s.ay, "L": s.L, "angle": s.angle, "w": s.w,
        "piton": s.piton, "last_fire": s.last_fire, "dead_time": s.dead_time,
        "parity": s.frame & 1, "roof": room.roof,
    }


def in_range(st):
    """The model's numbers must fit the ROM's bytes."""
    bad = []
    for k in ("vx", "vy", "angle", "w"):
        if not -0x8000 <= st[k] < 0x8000:
            bad.append(k)
    if not 0 <= st["y"] < 0x10000:
        bad.append("y")
    return bad


class Player:
    """Random: runs of a stick and fire, now and then RESET."""
    def __init__(self, seed):
        self.q = random.Random(seed)
        self.left = 0
        self.inputs = {}

    def __call__(self, s):
        if self.left == 0:
            q = self.q
            if q.random() < 0.03:
                self.inputs, self.left = {"reset": True}, q.randint(1, 3)
            else:
                self.inputs = {"stick": q.choice(STICKS), "fire": q.random() < 0.4}
                self.left = q.randint(1, 90)
        self.left -= 1
        return self.inputs


class Climber:
    """Plays: walk, throw, climb, pump, let go."""
    def __init__(self, seed):
        self.q = random.Random(seed)
        self.plan = None
        self.t = 0

    def new_plan(self):
        q = self.q
        self.plan = {
            "spot": q.randint(4, 154), "up": q.random() < 0.7,
            "climb": q.choice([0, 0, 6, 16, 30]), "pump": q.choice([0, 30, 90, 180, 400]),
            "reel": q.choice(["", "", "timed", "hard"]), "let_go": q.randint(-56, 56),
        }
        if self.plan["reel"] == "hard":                      # long enough to reach W_MAX
            self.plan["pump"] = max(self.plan["pump"], 300)
        self.t = 0

    def __call__(self, s):
        p = self.plan
        self.t += 1
        if p is None or self.t > 1500:
            self.new_plan()
            p = self.plan
        if s.mode == pm.DEAD:
            self.plan = None
            return {}
        if s.mode == pm.GROUND:
            hx = s.x >> 8
            if abs(hx - p["spot"]) > 1 and self.t < 400:
                return {"stick": "R" if hx < p["spot"] else "L"}
            if s.piton:
                return {}
            return {"stick": "U" if p["up"] else "", "fire": self.t % 2 == 0}
        if s.mode == pm.TIED:
            if self.t % 97 == 0 and self.q.random() < 0.3:
                return {"fire": True}                        # let go of the rope
            if p["climb"] > 0:
                p["climb"] -= 1
                return {"stick": "U"}
            return {"stick": "R" if p["spot"] < 80 else "L"}  # walk off toward the pit
        if s.mode == pm.ROPE:
            if p["pump"] > 0:
                p["pump"] -= 1
                stick = "R" if s.w >= 0 else "L"
                if p["reel"] == "timed":                     # climb at the bottom, slide at the ends
                    a = abs(s.angle >> 8)
                    stick += "U" if a < 8 else "D" if abs(s.w) < 0x80 else ""
                elif p["reel"] == "hard":                    # climb all the way: the fastest swing
                    stick += "U"
                return {"stick": stick}
            if (s.angle >> 8) * (1 if s.w >= 0 else -1) >= p["let_go"]:
                self.plan = None
                return {"fire": True}
            return {"stick": "R" if s.w >= 0 else "L"}
        # in the air: often throw again
        if self.q.random() < 0.15 and not s.piton:
            return {"fire": True, "stick": self.q.choice(["", "U"])}
        return {}


def play(args):
    rom, sym_path, kind, seed, frames, mutate = args
    for name, value in mutate:
        setattr(pm, name, value)
    sym = symbols(sym_path)
    run = Run(open(rom, "rb").read(), sym)
    room, s = pm.Room.m1(), pm.State()
    player = (Player if kind == "random" else Climber)(seed)
    seen = {m: 0 for m in MODES}
    events = {"w at its limit": 0, "landings over 3.0": 0, "throws": 0, "attaches standing": 0, "attaches in the air": 0, "releases": 0,
              "side exits": 0, "rock broken": 0, "landings": 0, "deaths": 0, "respawns": 0, "resets": 0}
    reset_prev = False
    hold = False
    for f in range(frames):
        inp = player(s)
        stick, fire, reset = inp.get("stick", ""), inp.get("fire", False), inp.get("reset", False)
        if kind == "climber":                               # a press needs a release between
            fire, hold = fire and not hold, fire and not hold
        before = (s.mode, s.piton is not None, sum(map(sum, room.roof)), s.exits)
        vy0 = s.vy + pm.G
        if reset and not reset_prev:                        # the RESET frame starts afresh, still
            room, s = pm.Room.m1(), pm.State()
            events["resets"] += 1
        else:
            pm.step(s, room, stick, fire)
        reset_prev = reset
        try:
            run.frame(stick=stick, fire=fire, reset=reset)
        except Stop as e:
            return {"kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        want, got = model_state(s, room), rom_state(run, sym)
        oob = in_range(want)
        diff = [k for k in want if want[k] != got[k]]
        if oob or diff:
            lines = [f"frame {f}, input stick '{stick}' fire {fire} reset {reset}"]
            if oob:
                lines.append(f"  the model's {', '.join(oob)} do not fit the ROM's bytes")
            for k in diff:
                if k == "roof":
                    lines.append("  roof differs")
                else:
                    lines.append(f"  {k}: model {want[k]!r}, ROM {got[k]!r}")
            return {"kind": kind, "seed": seed, "fail": "\n".join(lines)}
        seen[s.mode] += 1
        if abs(s.w) == pm.W_MAX and s.mode == pm.ROPE:
            events["w at its limit"] += 1
        if before[0] == pm.AIR and vy0 > 0x300 and (s.mode == pm.GROUND or
                                                    s.mode == pm.DEAD and s.died.startswith("landed")):
            events["landings over 3.0"] += 1
        m0, flying0, rock0, exits0 = before
        if not flying0 and s.piton and s.mode in (pm.GROUND, pm.AIR):
            events["throws"] += 1
        if m0 == pm.GROUND and s.mode == pm.TIED:
            events["attaches standing"] += 1
        if m0 == pm.AIR and s.mode == pm.ROPE:
            events["attaches in the air"] += 1
        if m0 == pm.ROPE and s.mode == pm.AIR:
            events["releases"] += 1
        if s.exits > exits0:
            events["side exits"] += 1
        if sum(map(sum, room.roof)) < rock0:
            events["rock broken"] += 1
        if m0 == pm.AIR and s.mode == pm.GROUND:
            events["landings"] += 1
        if m0 != pm.DEAD and s.mode == pm.DEAD:
            events["deaths"] += 1
        if m0 == pm.DEAD and s.mode == pm.GROUND:
            events["respawns"] += 1
    m = run.m
    if m.timer_overruns or len(set(m.vsync_lines[i + 1] - m.vsync_lines[i]
                                   for i in range(len(m.vsync_lines) - 1))) > 1:
        return {"kind": kind, "seed": seed,
                "fail": f"timing: overruns {m.timer_overruns[:3]}, a frame not 262 lines"}
    if 0xFF - m.sp_low > STACK_RESERVED:
        return {"kind": kind, "seed": seed,
                "fail": f"the stack went to ${m.sp_low:02X}, more than {STACK_RESERVED} bytes"}
    head = {"stack": 0xFF - m.sp_low}
    for pc, h in m.timer_headroom:
        head[pc] = min(h, head.get(pc, h))
    return {"kind": kind, "seed": seed, "fail": None, "seen": seen, "events": events, "head": head}


def main():
    ap = argparse.ArgumentParser(description="Gate 8: Piton's ROM against its physics model")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--frames", type=int, default=3000)
    ap.add_argument("--seeds", type=int, default=12, help="seeds of each player")
    ap.add_argument("--mutate", action="append", default=[], help="NAME=VALUE, for checking the gate")
    args = ap.parse_args()
    mutate = [(m.split("=")[0], int(m.split("=")[1], 0)) for m in args.mutate]
    jobs = [(os.path.abspath(args.rom), os.path.abspath(args.sym), kind, seed, args.frames, mutate)
            for kind in ("random", "climber") for seed in range(1, args.seeds + 1)]
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(play, jobs)
    fails = [r for r in results if r["fail"]]
    for r in fails[:4]:
        print(f"  FAIL  {r['kind']} seed {r['seed']}: {r['fail']}")
    ok = [r for r in results if not r["fail"]]
    seen = {m: sum(r["seen"][m] for r in ok) for m in MODES}
    events = {k: sum(r["events"][k] for r in ok) for k in (ok[0]["events"] if ok else {})}
    total = sum(seen.values())
    print(f"gate 8: {len(results)} runs of {args.frames:,} frames, {len(fails)} failed. "
          f"Frames compared: {total:,}")
    if ok:
        head = {}
        stack = max(r["head"].pop("stack") for r in ok)
        for r in ok:
            for pc, h in r["head"].items():
                head[pc] = min(h, head.get(pc, h))
        print(f"  stack: at most {stack} of {STACK_RESERVED} bytes")
        sym = symbols(args.sym)
        where = {v: k for k, v in sym.items()}
        print("  timer headroom: " + ", ".join(
            f"{'overscan' if pc > sym['KernelDone'] else 'vertical blank'} at least {h} cycles ({h / 76:.1f} lines)"
            for pc, h in sorted(head.items())))
        print("  frames by mode: " + ", ".join(f"{m} {n:,}" for m, n in seen.items()))
        print("  events: " + ", ".join(f"{k} {n:,}" for k, n in events.items()))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
