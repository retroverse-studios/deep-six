#!/usr/bin/env python3
"""Gate 8 for Downclimb: the ROM against the model, byte for byte.

    python3 tools/gate8.py build/downclimb.bin build/downclimb.sym [--frames 4000] [--seeds 6]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/downclimb_model.py, and after every frame compares every byte of the
game's state: where the climber is and what he is doing, his ropes and
lives, the shovel, the clock and the mark, the ropes hung and the coils
taken, and the screen's 21 bytes, which are the cave as the cartridge made
it from its hashes, with its bats where they have flown to, against the
model's screen(). Any difference fails the gate, and the report shows the
frame, the input and both values.

Sound. The six sound registers as the frame left them are compared with
the model's: both volumes always, and a channel's tone and pitch while its
count runs. Every sound the game makes is counted, and the gate fails if
no run made one of them.

The cartridge makes a screen on a black frame, one frame after the model
does. On that one frame the screen's bytes are not compared: the flag that
asks for the black frame is, and the logic never runs between the two.

Three kinds of player:
  random   sticks and fire held for random lengths, now and then RESET or
           SELECT or the left difficulty switch
  pilot    tools/walk_route.py's: it plays the proof's route for the
           shovel, at B and at A, with stick and button
  rambler  the pilot's route with wrong turns, and with no care for drips
           or bats: every so often it does something at random for a
           while and then goes on
  faller   is put at the lip of a drop of two levels or more, under a
           drip, on a rotten floor or on a rope by a bat, in the model and
           the ROM alike, and walks off it or stands there, until its lives
           are gone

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
AUDC0, AUDC1, AUDF0, AUDF1, AUDV0, AUDV1 = 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A
SOUNDS = {(m.SND_JUMP, 6): "a jump", (m.SND_LAND, 5): "a landing", (m.SND_HANG, 15): "a rope hung",
          (m.SND_COIL, 15): "a coil", (m.SND_SHOVEL, 31): "the shovel", (m.SND_KNOCKED, 15): "knocked off a rope",
          (m.SND_LOST, 31): "a life lost", (m.SND_OUT, 31): "out of the hatch"}


def rom_state(run, sym):
    ram = run.m.ram

    def at(name, n=1):
        a = sym[name] & 0x7F
        return ram[a] if n == 1 else list(ram[a:a + n])
    st = {n: at(n) for n in ("frameCnt", "pgCnt", "gState", "lives", "ropes", "firePrev", "top", "shaft", "lvl", "mode", "tmr",
                             "jdir", "safeCell", "safeX", "pose", "climbX", "climbG", "variation", "clockF", "clockS",
                             "clockM", "mark", "snd0", "snd1", "batDir", "prevDist", "hazOff")}
    st["building"] = bool(at("building"))
    st["hard"] = bool(at("flags") & 0x40)
    st["held"] = bool(at("flags") & 0x80)
    tia = run.m.tia
    st["vol0"], st["vol1"] = tia[AUDV0] & 15, tia[AUDV1] & 15
    st["tone0"] = (tia[AUDC0] & 15, tia[AUDF0] & 31) if st["snd0"] else None
    st["tone1"] = (tia[AUDC1] & 15, tia[AUDF1] & 31) if st["snd1"] else None
    st["hung"] = sorted((c >> 4, c & 15) for c in at("hung", m.MAX_HUNG)[:at("nHung")])
    coils = at("coils", 4)
    st["taken"] = sorted(b for b in range(32) if coils[b >> 3] >> (b & 7) & 1)
    if not st["building"]:
        st.update(info=at("info", 5), ledge=at("ledge", 5), kind=at("kind", 5), objX=at("objX", 5), ropeX=at("ropeX"),
                  rot=at("rot"))
        if st["kind"][4] != m.K_LADDER:
            st["objX"][4] = None
    return st


def model_state(s):
    st = dict(frameCnt=s.frameCnt, pgCnt=s.pgCnt, gState=s.gState, lives=s.lives, ropes=s.ropes, firePrev=s.firePrev, top=s.top,
              shaft=s.shaft, lvl=s.lvl, mode=s.mode, tmr=s.t, jdir=s.jdir & 0xFF, safeCell=s.safeCell, safeX=s.safeX,
              pose=s.pose, climbX=s.x, climbG=s.g, variation=s.variation, building=s.building, hard=s.hard,
              hung=sorted(s.hung), taken=sorted(s.taken), clockF=s.clockF, clockS=s.clockS, clockM=s.clockM,
              mark=s.mark, snd0=s.snd0, snd1=s.snd1, batDir=s.batDir, prevDist=s.prevDist, hazOff=s.hazOff,
              held=s.held, vol0=s.vol0, vol1=s.vol1,
              tone0=(s.audc0, s.audf0) if s.snd0 else None, tone1=(s.audc1, s.audf1) if s.snd1 else None)
    if not s.building:
        c = s.scr
        st.update(info=list(c.info), ledge=list(c.ledge), kind=list(c.kind), objX=list(c.objX), ropeX=c.ropeX,
                  rot=s.rot)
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
            if r < 0.02 or s.gState == m.OVER and r < 0.2:
                self.inputs, self.left = {"reset": True}, q.randint(1, 3)
            elif s.gState != m.PLAY:                    # the title, or a game over: fire, let go, fire
                self.inputs, self.left = {"fire": q.random() < 0.5}, q.randint(1, 12)
            elif r < 0.03:
                self.inputs, self.left = {"select": True}, q.randint(1, 3)
            else:
                self.inputs, self.left = {"stick": q.choice(STICKS), "fire": q.random() < 0.15}, q.randint(1, 60)
        self.left -= 1
        return dict(self.inputs, left_a=self.hard)


class Pilot:
    """The proof's route, played. `wander` is how often it goes wrong."""
    def route(self, s):
        way = pc.fewest(self.hard)[1] or []
        if self.q.random() < 0.3:                       # sometimes up the hatch's rope first, with no shovel
            yield from wr.walk_to(s, s.scr.ropeX - 3)
            for _ in range(60):
                yield "U", False
            for _ in range(30):
                yield "D", False
        yield from wr.pilot(s, way, careful=not self.wander)
        for _ in range(self.q.randint(20, 80)):         # the game is over: its sound, and fire held through it
            yield "", self.q.random() < 0.8

    def __init__(self, seed, hard, wander=0.0):
        self.q, self.hard, self.wander = random.Random(seed), hard, wander
        self.seed = seed
        self.gen, self.lost, self.started, self.clock = None, 0, False, None

    def __call__(self, s):
        if not self.started or self.gen is None or (s.gState != m.PLAY and self.gen is False):
            self.started, self.gen = True, False
            return {"reset": True, "left_a": self.hard}
        if self.gen is False:                           # the frame after RESET: the route, from the top.
            self.gen = self.route(s)                    # Its clock is set on, some games, for the marks
            self.clock = [None, 0x07, 0x12][self.seed % 3] if not self.wander else None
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
    """Walks off long drops, stands under drips and on rotten floors. `place` is where gate 8
    is to put it next, (level, shaft, x), or None."""
    def __init__(self, seed):
        self.q, self.place, self.wait, self.stick = random.Random(seed), None, 0, "R"
        self.lips = [(lv, sh, max(m.X_MIN, m.hole_x(sh) - 2), "R") for lv in range(15) for sh in range(16)
                     if m.floor(lv, sh) == m.HOLE and m.floor(lv + 1, sh) == m.HOLE]
        self.drips = [(lv, sh, m.thing(lv, sh)[1], "") for lv in range(16) for sh in range(16)
                      if m.thing(lv, sh)[0] == m.K_DRIP]
        self.rots = [(lv, sh, m.rot_x(sh) + self.q.choice([-10, 0, 10]), "") for lv in range(16) for sh in range(16)
                     if m.thing(lv, sh)[0] == m.K_ROTTEN]        # on its stones, or a boot on its edge
        self.bats = [(lv, sh, m.hole_x(sh) + 4, "rope") for lv in range(16) for sh in range(16)
                     if m.thing(lv, sh)[0] == m.K_BAT]          # hung on a rope, at any height from the
        self.up = 0                                             # floor to above the bat's reach

    def __call__(self, s):
        self.place = None
        if s.gState != m.PLAY:
            self.wait = 0
            return {"reset": self.q.random() < 0.5}
        self.wait -= 1
        if self.wait < 0:                               # a new place, or the same one again after a life
            self.wait = 300
            r = self.q.random()
            *self.place, self.stick = self.q.choice(self.lips if r < 0.3 else self.drips if r < 0.55 else
                                                    self.rots if r < 0.75 else self.bats)
            self.up = self.q.choice([1, 2, 3, 8, 12, 13, 14, 15])   # its own numbers, not the model's, which a check
                                                        # may change: the edges of a bat's reach, and the middle.
                                                        # 15 is as high as he can hang on the top floor of a screen
            return {}
        return {"stick": self.stick if self.stick != "rope" else ""}


def put(s, run, sym, level, shaft, x, rope=0):
    """Stand the climber on a cell's floor at x, or hang him on a rope at a
    bat's height there, in both."""
    s.top, s.lvl, s.shaft = level & ~3, level & 3, shaft
    s.x, s.g, s.mode, s.t = x, m.FLOOR_G[level & 3], m.WALK, 0
    if rope:
        s.g, s.mode = s.g - rope, m.ON_ROPE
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
    s = m.new_game(state=m.WAIT)
    names = dict(SOUNDS)                                # the model's numbers before any mutation
    played, plain_snd = [], m.snd

    def snd(s, v, count=15):
        played.append((v, count))
        plain_snd(s, v, count)
    m.snd = snd
    player = Random(seed) if kind == "random" else Faller(seed) if kind == "faller" else \
        Pilot(seed, kind.endswith("A"), 0.004 if kind.startswith("rambler") else 0)
    ev = {"frames": 0, **{f"frames {k}": 0 for k in MODES}, "screens made": 0, "doorways": 0, "screens up": 0,
          "screens down": 0, "ropes hung": 0, "coils taken": 0, "jumps": 0, "jumps into the hole": 0, "safe falls": 0,
          "lives lost": 0, "games over": 0, "resets": 0, "selects": 0, "games at A": 0, "ladders up": 0, "ladders down": 0,
          "onto a rope": 0, "off a rope at a hole": 0, "frames stopped under the hatch": 0,
          "shovels taken": 0, "out of the hatch with it": 0, **{f"marks of {k}": 0 for k in (0, 2, 3, 4)},
          "knocked off a rope by a bat": 0, "lives lost to a drip": 0,
          "rotten floors given way": 0, "falls through a rotten floor": 0, "bats turned at a wall": 0,
          "pings of one note": 0, "pings of two": 0, "started by fire from the title": 0,
          "started by fire after a game": 0, "presses that waited for the end's sound": 0, "minutes on the clock": 0,
          **{f"sound: {n}": 0 for n in SOUNDS.values()}}
    reset_prev = select_prev = False
    for f in range(frames):
        inp = player(s)
        if kind == "faller" and player.place:
            put(s, run, sym, *player.place, rope=player.up if player.stick == "rope" else 0)
        if getattr(player, "clock", None) is not None:  # minutes gone by, in both
            s.clockM = run.m.ram[sym["clockM"] & 0x7F] = player.clock
            player.clock = None
        stick, fire = inp.get("stick", ""), inp.get("fire", False)
        reset, select, left_a = inp.get("reset", False), inp.get("select", False), inp.get("left_a", False)
        was = (s.top, s.shaft, s.lvl, s.mode, s.ropes, s.lives, len(s.taken), s.gState, s.g)
        held0, bat0, min0, snd1_0, kind0 = s.held, s.batDir, s.clockM, s.snd1, s.scr.kind[min(s.lvl, 3)]
        gone0 = s.scr.kind.count(m.K_GONE)
        press0 = fire and not s.firePrev
        wait0 = press0 and s.gState == m.OVER and s.snd0 > 1
        del played[:]
        new_sel, new_res = select and not select_prev, reset and not reset_prev
        select_prev, reset_prev = select, reset
        fresh = True
        if new_sel:
            s = m.new_game((s.variation + 1) & 3, left_a, m.WAIT)
            ev["selects"] += 1
        elif new_res:
            s = m.new_game(s.variation, left_a)
            ev["resets"] += 1
            ev["games at A"] += left_a
        elif m.step(s, stick, fire):
            ev["started by fire from the title" if was[7] == m.WAIT else "started by fire after a game"] += 1
            s = m.new_game(s.variation, left_a)
        else:
            fresh = False
        try:
            run.frame(stick=stick, fire=fire, reset=reset, select=select, left_a=left_a)
        except Stop as e:
            return {"kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        want, got = model_state(s), rom_state(run, sym)
        if fresh:                                       # the sound chip is one frame behind a new game,
            for k in ("vol0", "vol1", "hazOff"):        # and the drips' height is made the frame after
                want[k] = got[k]
        diff = [k for k in want if want[k] != got.get(k)]
        if diff:
            lines = [f"frame {f}, stick '{stick}' fire {fire} reset {reset} select {select}, was (top, shaft, lvl, mode, "
                     f"ropes, lives, coils, state, pair) {was}"]
            lines += [f"  {k}: model {want[k]!r}, ROM {got.get(k)!r}" for k in diff[:6]]
            return {"kind": kind, "seed": seed, "fail": "\n".join(lines)}
        if fresh:
            continue
        top0, shaft0, lvl0, mode0, ropes0, lives0, coils0, g0, pair0 = was
        ev["presses that waited for the end's sound"] += wait0
        if g0 != m.PLAY:
            continue
        for vc in played:
            ev[f"sound: {names[vc]}"] += 1
        ev["shovels taken"] += s.held and not held0
        if s.gState == m.OVER:
            ev["out of the hatch with it"] += s.mark > 0
            ev[f"marks of {s.mark}"] += s.mark in (0, 2, 3, 4)
        ev["knocked off a rope by a bat"] += mode0 == m.ON_ROPE and s.mode == m.FALL and (m.SND_KNOCKED, 15) in played
        ev["lives lost to a drip"] += s.lives < lives0 and kind0 == m.K_DRIP and mode0 != m.FALL
        ev["bats turned at a wall"] += s.batDir != bat0
        ev["rotten floors given way"] += not s.building and s.scr.kind.count(m.K_GONE) > gone0
        ev["falls through a rotten floor"] += mode0 == m.WALK and s.mode == m.FALL and kind0 == m.K_GONE
        if s.snd1 > snd1_0:
            ev["pings of two" if s.snd1 == 31 else "pings of one note"] += 1
        ev["minutes on the clock"] += s.clockM != min0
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
        ev["games over"] += s.gState == m.OVER
        ev["ladders up"] += mode0 == m.ON_LADDER and s.mode == m.WALK and s.g < pair0
        ev["ladders down"] += mode0 == m.ON_LADDER and s.mode == m.WALK and s.g >= pair0 and stick == "D"
        ev["onto a rope"] += mode0 == m.WALK and s.mode == m.ON_ROPE
        ev["off a rope at a hole"] += mode0 == m.ON_ROPE and s.mode == m.WALK and m.hole_under(s, s.lvl + 1)
        ev["frames stopped under the hatch"] += s.mode == m.ON_ROPE and s.top + s.lvl == 0 and s.g == m.HATCH_G and "U" in stick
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
    jobs += [(rom, sym, "pilot B", 3, 6000, mutate), (rom, sym, "pilot A", 3, 7300, mutate),
             (rom, sym, "pilot B", 1, 6000, mutate), (rom, sym, "pilot A", 2, 7300, mutate),
             (rom, sym, "faller", 1, args.frames, mutate), (rom, sym, "faller", 2, args.frames, mutate)]
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(play, jobs)
    fails = [r for r in results if r["fail"]]
    for r in fails[:4]:
        print(f"  FAIL  {r['kind']} seed {r['seed']}: {r['fail']}")
    ok = [r for r in results if not r["fail"]]
    total = sum(r["frames"] for r in ok)
    print(f"gate 8: {len(results)} runs ({3 * args.seeds + 2} of {args.frames:,} frames and the two routes twice), "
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
