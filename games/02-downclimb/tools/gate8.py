#!/usr/bin/env python3
"""Gate 8 for Downclimb: the ROM against the model, byte for byte.

    python3 tools/gate8.py build/downclimb.bin build/downclimb.sym [--frames 4000] [--seeds 6]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/downclimb_model.py, and after every frame compares every byte of the
game's state: where the climber is and what he is doing, his ropes and
lives, the ropes hung and the coils taken, and the screen's 21 bytes, which
are the cave as the cartridge made it from its hashes, against the model's
screen(). Any difference fails the gate, and the report shows the frame,
the input and both values.

The cartridge makes a screen on a black frame, one frame after the model
does. On that one frame the screen's bytes are not compared: the flag that
asks for the black frame is, and the logic never runs between the two.

Three kinds of player:
  random   sticks and fire held for random lengths, now and then RESET or
           SELECT or the left difficulty switch
  pilot    tools/walk_route.py's: it plays the proof's route for the
           shovel, at B and at A, with stick and button
  rambler  the pilot's route with wrong turns: every so often it does
           something at random for a while and then goes on, so that the
           route is left
  faller   is put at the lip of a drop of two levels or more, in the model
           and the ROM alike, and walks off it, until its lives are gone

    --mutate NAME=VALUE   changes one of the model's numbers first. The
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
import downclimb_model as m  # noqa: E402
import prove_cave as pc  # noqa: E402
import walk_route as wr  # noqa: E402
from vcs import Run, Stop, symbols  # noqa: E402
from timing import STACK_RESERVED  # noqa: E402

STICKS = ["", "", "L", "R", "U", "D", "L", "R", "UL", "UR", "DL", "DR"]
MODES = ["walking", "falling", "jumping", "on a ladder", "on a rope"]


def rom_state(run, sym):
    ram = run.m.ram

    def at(name, n=1):
        a = sym[name] & 0x7F
        return ram[a] if n == 1 else list(ram[a:a + n])
    st = {n: at(n) for n in ("frameCnt", "gState", "lives", "ropes", "firePrev", "top", "shaft", "lvl", "mode", "tmr",
                             "jdir", "safeCell", "safeX", "pose", "climbX", "climbG", "variation")}
    st["building"] = bool(at("building"))
    st["hard"] = bool(at("flags") & 0x40)
    st["hung"] = sorted((c >> 4, c & 15) for c in at("hung", m.MAX_HUNG)[:at("nHung")])
    coils = at("coils", 4)
    st["taken"] = sorted(b for b in range(32) if coils[b >> 3] >> (b & 7) & 1)
    if not st["building"]:
        st.update(info=at("info", 5), ledge=at("ledge", 5), kind=at("kind", 5), objX=at("objX", 5), ropeX=at("ropeX"))
        if st["kind"][4] != m.K_LADDER:
            st["objX"][4] = None
    return st


def model_state(s):
    st = dict(frameCnt=s.frameCnt, gState=s.gState, lives=s.lives, ropes=s.ropes, firePrev=s.firePrev, top=s.top,
              shaft=s.shaft, lvl=s.lvl, mode=s.mode, tmr=s.t, jdir=s.jdir & 0xFF, safeCell=s.safeCell, safeX=s.safeX,
              pose=s.pose, climbX=s.x, climbG=s.g, variation=s.variation, building=s.building, hard=s.hard,
              hung=sorted(s.hung), taken=sorted(s.taken))
    if not s.building:
        c = s.scr
        st.update(info=list(c.info), ledge=list(c.ledge), kind=list(c.kind), objX=list(c.objX), ropeX=c.ropeX)
        if st["kind"][4] != m.K_LADDER:
            st["objX"][4] = None
    return st


class Random:
    def __init__(self, seed):
        self.q, self.left, self.inputs, self.hard = random.Random(seed), 0, {}, False

    def __call__(self, s):
        if self.left == 0:
            q, r = self.q, self.q.random()
            if q.random() < 0.05:
                self.hard = not self.hard
            if r < 0.02 or s.gState != m.PLAY and r < 0.5:
                self.inputs, self.left = {"reset": True}, q.randint(1, 3)
            elif r < 0.03:
                self.inputs, self.left = {"select": True}, q.randint(1, 3)
            else:
                self.inputs, self.left = {"stick": q.choice(STICKS), "fire": q.random() < 0.15}, q.randint(1, 60)
        self.left -= 1
        return dict(self.inputs, left_a=self.hard)


class Pilot:
    """The proof's route, played. `wander` is how often it goes wrong."""
    def route(self, s):
        yield from wr.pilot(s, pc.fewest(self.hard)[1] or [])
        yield from wr.walk_to(s, s.scr.ropeX - 3)
        for _ in range(70):
            yield "U", False

    def __init__(self, seed, hard, wander=0.0):
        self.q, self.hard, self.wander = random.Random(seed), hard, wander
        self.gen, self.lost, self.started = None, 0, False

    def __call__(self, s):
        if not self.started or s.gState != m.PLAY or self.gen is None:
            self.started, self.gen = True, False
            return {"reset": True, "left_a": self.hard}
        if self.gen is False:                           # the frame after RESET: the route, from the top,
            self.gen = self.route(s)                    # and then up the hatch's rope as far as it goes
        if self.lost:
            self.lost -= 1
            if self.lost == 0:
                self.gen = None                         # and start again
            return dict(self.rand, left_a=self.hard)
        if self.q.random() < self.wander:
            self.lost = self.q.randint(20, 200)
            self.rand = {"stick": self.q.choice(STICKS), "fire": self.q.random() < 0.3}
        try:
            stick, fire = next(self.gen)
        except (StopIteration, RuntimeError):
            self.gen = None
            return {"left_a": self.hard}
        return {"stick": stick, "fire": fire, "left_a": self.hard}


class Faller:
    """Walks off long drops. `place` is where gate 8 is to put it next, or None."""
    def __init__(self, seed):
        self.q, self.place, self.wait = random.Random(seed), None, 0
        self.lips = [(lv, sh) for lv in range(15) for sh in range(16)
                     if m.floor(lv, sh) == m.HOLE and m.floor(lv + 1, sh) == m.HOLE]

    def __call__(self, s):
        self.place = None
        if s.gState != m.PLAY:
            self.wait = 0
            return {"reset": self.q.random() < 0.5}
        self.wait -= 1
        if self.wait < 0:                               # a new lip, or the same one again after a life
            self.wait = 300
            self.place = self.q.choice(self.lips)
            return {}
        return {"stick": "R"}


def put(s, run, sym, level, shaft):
    """Stand the climber at the left lip of a cell's hole, in both."""
    s.top, s.lvl, s.shaft = level & ~3, level & 3, shaft
    s.x, s.g, s.mode, s.t = max(m.X_MIN, m.hole_x(shaft) - 2), m.FLOOR_G[level & 3], m.WALK, 0
    s.build()
    for name, v in (("top", s.top), ("lvl", s.lvl), ("shaft", s.shaft), ("climbX", s.x), ("climbG", s.g),
                    ("mode", s.mode), ("tmr", 0), ("building", 1)):
        run.m.ram[sym[name] & 0x7F] = v


def play(args):
    rom, sym_path, kind, seed, frames, mutate = args
    for name, value in mutate:
        setattr(m, name, value)
    sym = symbols(sym_path)
    run = Run(open(rom, "rb").read(), sym)
    s = m.new_game()
    player = Random(seed) if kind == "random" else Faller(seed) if kind == "faller" else \
        Pilot(seed, kind.endswith("A"), 0.004 if kind.startswith("rambler") else 0)
    ev = {"frames": 0, **{f"frames {k}": 0 for k in MODES}, "screens made": 0, "doorways": 0, "screens up": 0,
          "screens down": 0, "ropes hung": 0, "coils taken": 0, "jumps": 0, "jumps into the hole": 0, "safe falls": 0,
          "lives lost": 0, "games over": 0, "resets": 0, "selects": 0, "games at A": 0, "ladders up": 0, "ladders down": 0,
          "onto a rope": 0, "off a rope at a hole": 0, "routes finished": 0,
          "frames stopped under the hatch": 0}
    reset_prev = select_prev = False
    for f in range(frames):
        inp = player(s)
        if kind == "faller" and player.place:
            put(s, run, sym, *player.place)
        stick, fire = inp.get("stick", ""), inp.get("fire", False)
        reset, select, left_a = inp.get("reset", False), inp.get("select", False), inp.get("left_a", False)
        was = (s.top, s.shaft, s.lvl, s.mode, s.ropes, s.lives, len(s.taken), s.gState, s.g)
        new_sel, new_res = select and not select_prev, reset and not reset_prev
        select_prev, reset_prev = select, reset
        if new_sel:
            s = m.new_game((s.variation + 1) & 3, left_a)
            ev["selects"] += 1
        elif new_res:
            s = m.new_game(s.variation, left_a)
            ev["resets"] += 1
            ev["games at A"] += left_a
        else:
            m.step(s, stick, fire)
        try:
            run.frame(stick=stick, fire=fire, reset=reset, select=select, left_a=left_a)
        except Stop as e:
            return {"kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        want, got = model_state(s), rom_state(run, sym)
        diff = [k for k in want if want[k] != got.get(k)]
        if diff:
            lines = [f"frame {f}, stick '{stick}' fire {fire} reset {reset} select {select}, was (top, shaft, lvl, mode, "
                     f"ropes, lives, coils, state, pair) {was}"]
            lines += [f"  {k}: model {want[k]!r}, ROM {got.get(k)!r}" for k in diff[:6]]
            return {"kind": kind, "seed": seed, "fail": "\n".join(lines)}
        if new_sel or new_res:
            continue
        top0, shaft0, lvl0, mode0, ropes0, lives0, coils0, g0, pair0 = was
        ev["frames"] += 1
        ev[f"frames {MODES[s.mode]}"] += 1
        ev["screens made"] += s.building
        ev["doorways"] += s.shaft != shaft0
        ev["screens up"] += s.top < top0 and s.lives == lives0
        ev["screens down"] += s.top > top0 and s.lives == lives0
        ev["ropes hung"] += s.ropes < ropes0
        ev["coils taken"] += len(s.taken) > coils0
        ev["jumps"] += mode0 != m.JUMP and s.mode == m.JUMP
        ev["jumps into the hole"] += mode0 == m.JUMP and s.mode == m.FALL
        ev["safe falls"] += mode0 == m.FALL and s.mode == m.WALK and s.lives == lives0
        ev["lives lost"] += s.lives < lives0
        ev["games over"] += g0 == m.PLAY and s.gState == m.OVER
        ev["ladders up"] += mode0 == m.ON_LADDER and s.mode == m.WALK and s.g < pair0
        ev["ladders down"] += mode0 == m.ON_LADDER and s.mode == m.WALK and s.g >= pair0 and stick == "D"
        ev["onto a rope"] += mode0 == m.WALK and s.mode == m.ON_ROPE
        ev["off a rope at a hole"] += mode0 == m.ON_ROPE and s.mode == m.WALK and s.scr.ledge[s.lvl + 1] != 0
        ev["frames stopped under the hatch"] += s.mode == m.ON_ROPE and s.top + s.lvl == 0 and s.g == m.HATCH_G and "U" in stick
        if kind not in ("random", "faller") and player.gen is None and player.started and s.lives == m.LIVES and not player.lost:
            ev["routes finished"] += 1
    mm = run.m
    if mm.timer_overruns or len(set(b - a for a, b in zip(mm.vsync_lines, mm.vsync_lines[1:]))) > 1:
        return {"kind": kind, "seed": seed, "fail": f"timing: overruns {mm.timer_overruns[:3]}, or a frame not 262 lines"}
    if 0xFF - mm.sp_low > STACK_RESERVED:
        return {"kind": kind, "seed": seed, "fail": f"the stack went to ${mm.sp_low:02X}"}
    head = {}
    for pc_, h in mm.timer_headroom:
        head[pc_] = min(h, head.get(pc_, h))
    return {"kind": kind, "seed": seed, "fail": None, "events": ev, "frames": frames, "head": head, "stack": 0xFF - mm.sp_low}


def main():
    ap = argparse.ArgumentParser(description="Gate 8: Downclimb's ROM against its model")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--frames", type=int, default=4000)
    ap.add_argument("--seeds", type=int, default=6, help="seeds of each of the random player and the two ramblers")
    ap.add_argument("--mutate", action="append", default=[], help="NAME=VALUE, for checking the gate")
    args = ap.parse_args()
    mutate = [(x.split("=")[0], int(x.split("=")[1], 0)) for x in args.mutate]
    rom, sym = os.path.abspath(args.rom), os.path.abspath(args.sym)
    jobs = [(rom, sym, kind, seed, args.frames, mutate) for kind in ("random", "rambler B", "rambler A")
            for seed in range(1, args.seeds + 1)]
    jobs += [(rom, sym, "pilot B", 1, 5700, mutate), (rom, sym, "pilot A", 1, 7100, mutate),
             (rom, sym, "faller", 1, args.frames, mutate), (rom, sym, "faller", 2, args.frames, mutate)]
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(play, jobs)
    fails = [r for r in results if r["fail"]]
    for r in fails[:4]:
        print(f"  FAIL  {r['kind']} seed {r['seed']}: {r['fail']}")
    ok = [r for r in results if not r["fail"]]
    total = sum(r["frames"] for r in ok)
    print(f"gate 8: {len(results)} runs ({3 * args.seeds + 2} of {args.frames:,} frames and the two routes), "
          f"{len(fails)} failed. Frames compared, every byte of the game's state: {total:,}")
    if ok:
        ev, head = {}, {}
        for r in ok:
            for k, n in r["events"].items():
                ev[k] = ev.get(k, 0) + n
            for k, h in r["head"].items():
                head[k] = min(h, head.get(k, h))
        print(f"  stack: at most {max(r['stack'] for r in ok)} of {STACK_RESERVED} bytes")
        print("  timer headroom, least in any frame: " + ", ".join(f"{h} cycles at ${k:04X}" for k, h in sorted(head.items())))
        print("  " + ", ".join(f"{k} {n:,}" for k, n in ev.items()))
        missing = [k for k, n in ev.items() if not n]
        if not mutate and not fails and missing:
            print(f"  FAIL  no run had these, so they were not compared: {missing}")
            sys.exit(1)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
