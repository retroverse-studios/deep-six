#!/usr/bin/env python3
"""Gate 8 for Undercut: the ROM against the model, byte for byte.

    python3 tools/gate8.py build/undercut.bin build/undercut.sym [--frames 4000] [--seeds 6]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/undercut_model.py, and after every frame compares every byte of the
game's state: the twelve rows' dirt and things, the scroll and the creep,
the digger, the two falling boulders, the grub and the worm, the score,
the stamina, the pick,
the LFSR and the rows made, and the sound: both volumes always, and a
channel's tone and pitch while it plays. Any difference fails the gate, and the report
shows the frame, the input and both values.

The things a mover covers in its row are put back before the logic runs,
so the rows compared are the resting things only. A new game's twelve rows
take longer than overscan has, so the cartridge makes them at the start
of the next frame. On the frame RESET or fire asks for one, nothing is
compared, and the logic does not run between the two.

Players:
  random   sticks and fire held for random lengths, now and then RESET or
           SELECT or the left difficulty switch
  pilot    tools/dig_route.py's careful digger, at B and at A
  rambler  the same, which now and then does something at random for a
           while and then goes on
  dropper  is given a boulder with three open cells under it, in the
           model and the ROM alike, stands beside the bottom one, and then
           steps into what lands there: a diamond, or nothing if the
           boulder shattered on a gem put in that row. Every other time it
           is given a boulder beside it instead, with open cells beyond and
           under them, and pushes it with fire held so that it falls, now
           and then on a grub put under it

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
import undercut_model as m  # noqa: E402
import dig_route as dr  # noqa: E402
from vcs import Run, Stop, symbols  # noqa: E402
from timing import STACK_RESERVED  # noqa: E402

STICKS = ["", "", "L", "R", "U", "D", "D", "D", "DL", "DR"]
AUDC0, AUDC1, AUDF0, AUDF1, AUDV0, AUDV1 = 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A


def rom_state(run, sym):
    ram = run.m.ram

    def at(name, n=1):
        a = sym[name] & 0x7F
        return ram[a] if n == 1 else list(ram[a:a + n])
    st = {n: at(n) for n in ("frameCnt", "pgCnt", "gState", "stam", "firePrev", "scroll", "digRow", "digCol", "creep",
                             "timer", "deepest", "grace", "variation", "mark")}
    st["hard"], st["broke"], st["dug"] = bool(at("flags") & 0x40), bool(at("flags") & 0x80), bool(at("flags") & 1)
    st["pick"] = bool(at("flags") & m.F_PICK)
    st["snd0"], st["snd1"] = at("snd0"), at("snd1")
    tia = run.m.tia
    st["vol0"], st["vol1"] = tia[AUDV0] & 15, tia[AUDV1] & 15
    st["tone0"] = (tia[AUDC0] & 15, tia[AUDF0] & 31) if st["snd0"] else None
    st["tone1"] = (tia[AUDC1] & 15, tia[AUDF1] & 31) if st["snd1"] else None
    st["made"] = at("madeLo") | at("madeHi") << 8
    st["score"] = at("scoreLo") | at("scoreHi") << 8
    st["rand"] = at("randLo") | at("randHi") << 8
    st["rows"] = [[at("dirtA") if False else ram[(sym[k] & 0x7F) + r] for k in ("dirtA", "dirtB", "dirtC", "dirtD")]
                  for r in range(m.ROWS)]
    st["thing"] = at("rowThing", m.ROWS)
    mpos, fdist, gtim = at("mpos", 4), at("fdist", 2), at("gtim")
    st["fallers"] = [(p >> 4, p & 15, d) if p != 0xFF else None for p, d in zip(mpos[:2], fdist)]
    st["grub"] = (mpos[2] >> 4, mpos[2] & 15, gtim & 0x7F, bool(gtim & 0x80)) if mpos[2] != 0xFF else None
    st["worm"] = (mpos[3] >> 4, mpos[3] & 15, bool(at("flags") & m.F_WORM_R)) if mpos[3] != 0xFF else None
    return st


def model_state(s):
    return dict(frameCnt=s.frameCnt, pgCnt=s.pgCnt, gState=s.gState, stam=s.stam, pick=s.pick, firePrev=0x80 if s.firePrev else 0,
                scroll=s.scroll, digRow=s.row, digCol=s.col, creep=s.creep, timer=s.timer, deepest=s.deepest & 0xFF,
                grace=s.grace, variation=s.variation, mark=s.mark, hard=s.hard, broke=s.broke, made=s.made,
                dug=s.dug, snd0=s.snd0, snd1=s.snd1, vol0=s.vol0, vol1=s.vol1,
                tone0=(s.audc0, s.audf0) if s.snd0 else None, tone1=(s.audc1, s.audf1) if s.snd1 else None,
                score=s.score, rand=s.rand, rows=[m.dirt_bytes(c) for c in s.dirt], thing=list(s.thing),
                fallers=[(f.row, f.col, f.dist) if f else None for f in s.fallers],
                grub=(s.grub.row, s.grub.col, s.grub.timer, s.grub.kind == m.GRUB_R) if s.grub else None,
                worm=(s.worm.row, s.worm.col, s.worm.right) if s.worm else None)


class Random:
    def __init__(self, seed):
        self.q, self.left, self.inputs, self.hard = random.Random(seed), 0, {}, False

    def __call__(self, s):
        if self.left == 0:
            q, r = self.q, self.q.random()
            if q.random() < 0.05:
                self.hard = not self.hard
            if r < 0.01 or s.gState == m.OVER and r < 0.2:
                self.inputs, self.left = {"reset": True}, q.randint(1, 3)
            elif s.gState != m.PLAY:
                self.inputs, self.left = {"fire": q.random() < 0.5}, q.randint(1, 12)
            elif r < 0.02:
                self.inputs, self.left = {"select": True}, q.randint(1, 3)
            else:
                self.inputs, self.left = {"stick": q.choice(STICKS), "fire": q.random() < 0.1}, q.randint(1, 60)
        self.left -= 1
        return dict(self.inputs, left_a=self.hard)


class Pilot:
    """The careful digger ignores the grub and the worms, so it plays game 4,
    whose gems give the most stamina: SELECT three times first."""
    def __init__(self, seed, hard, wander=0.0):
        self.q, self.hard, self.wander, self.started, self.lost, self.rand = random.Random(seed), hard, wander, False, 0, {}
        self.opening = [{"select": True}, {}] * 3

    def __call__(self, s):
        if self.opening:
            return dict(self.opening.pop(0), left_a=self.hard)
        if not self.started or s.gState == m.OVER:
            self.started = True
            return {"reset": True, "left_a": self.hard}
        if self.lost:
            self.lost -= 1
            return dict(self.rand, left_a=self.hard)
        if self.q.random() < self.wander:
            self.lost = self.q.randint(10, 120)
            self.rand = {"stick": self.q.choice(STICKS)}
        return {"stick": dr.pilot(s), "left_a": self.hard}


class Dropper:
    """`place` is a scene for gate 8 to put in both: (column, gem column or
    None, push)."""
    def __init__(self, seed):
        self.q, self.place, self.wait, self.started, self.col, self.push = random.Random(seed), None, 0, False, 0, False

    def __call__(self, s):
        self.place = None
        if not self.started or s.gState != m.PLAY:
            self.started, self.wait = True, 10          # the cartridge makes the game on the next frame
            return {"reset": True}
        self.wait -= 1
        if self.wait < 0:
            self.wait, self.push = 160, not self.push
            self.col = self.q.randint(1, 13)
            gem = self.q.choice([None, None, (self.col + self.q.choice([3, 5, 7])) % 16])
            self.place = (self.col, gem if gem not in (self.col + 1, self.col + 2) else None, self.push)
            return {}
        if self.push and 150 <= self.wait < 156:
            return {"stick": "R", "fire": True}         # the boulder beside him, along a cell
        if not self.push and self.wait == 40:
            return {"stick": "L"}                       # into the cell where it landed
        return {}


def put(s, run, sym, col, gem, push):
    """A boulder in row 2 at col, rows 3 to 5 open under it, dirt in row 6,
    and the digger in row 5 beside it. Or to push: the digger in row 2 at
    col, the boulder beside him, and the column beyond it open down to row
    6. In both."""
    s.fallers, s.grub, s.timer, s.grace = [None, None], None, 0, 0
    for r in (2, 3, 4, 5):
        s.thing[r] = 0
    b = col + 2 if push else col                        # the column it falls down
    s.thing[2] = m.BOULDER << 4 | (col + 1 if push else col)
    for r in (2, 3, 4, 5):
        s.dirt[r][b] = 0
    s.dirt[6][b] = 3
    if push:
        s.dirt[2][col] = s.dirt[2][col + 1] = 0
        s.row, s.col = 2, col
    else:
        s.dirt[5][col + 1] = 0
        s.row, s.col = 5, col + 1
    if gem is not None:
        s.thing[5] = m.GEM << 4 | gem
        s.dirt[5][gem] = 0
    ram, at = run.m.ram, lambda name: sym[name] & 0x7F
    for r in range(m.ROWS):
        for k, v in zip(("dirtA", "dirtB", "dirtC", "dirtD"), m.dirt_bytes(s.dirt[r])):
            ram[at(k) + r] = v
        ram[at("rowThing") + r] = s.thing[r]
    s.stam = 100                                        # so what a crushed grub gives back shows
    for name, v in (("digRow", s.row), ("digCol", s.col), ("timer", 0), ("grace", 0), ("stam", s.stam)):
        ram[at(name)] = v
    for k in range(4):
        ram[at("mpos") + k] = 0xFF
    s.worm = None
    if push and gem is None:                            # a grub under it, which climbs into its path
        s.grub = m.Grub(5, b)
        ram[at("mpos") + 2], ram[at("gtim")] = 5 << 4 | b, m.GRUB_STEP


def play(args):
    rom, sym_path, kind, seed, frames, mutate = args
    for name, value in mutate:
        setattr(m, name, value)
    sym = symbols(sym_path)
    run = Run(open(rom, "rb").read(), sym)
    s = m.new_game(state=m.WAIT)
    player = Random(seed) if kind == "random" else Dropper(seed) if kind == "dropper" else \
        Pilot(seed, kind.endswith("A"), 0.01 if kind.startswith("rambler") else 0)
    ev = {k: 0 for k in ("frames", "bites", "steps", "boulders pushed", "rows shifted", "boulders wobbling", "boulders falling",
                         "boulders landed", "diamonds made", "shattered", "gems taken", "diamonds taken",
                         "grubs out", "grub steps", "grubs crushed", "worms out", "worm cells eaten", "worms crushed",
                         "rocks dug", "the pick taken", "hits", "hits from the roof", "hits from a worm", "tired",
                         "games over", "broke through", "resets", "selects", "started by fire")}
    reset_prev = select_prev = False
    for f in range(frames):
        inp = player(s)
        if kind == "dropper" and player.place:
            put(s, run, sym, *player.place)
        stick, fire = inp.get("stick", ""), inp.get("fire", False)
        reset, select, left_a = inp.get("reset", False), inp.get("select", False), inp.get("left_a", False)
        was = model_state(s)
        new_sel, new_res = select and not select_prev, reset and not reset_prev
        select_prev, reset_prev = select, reset
        if new_sel:
            s = m.new_game((s.variation + 1) & 3, left_a, m.WAIT)
            ev["selects"] += 1
        elif new_res:
            s = m.new_game(s.variation, left_a)
            ev["resets"] += 1
        elif m.step(s, stick, fire):
            s = m.new_game(s.variation, left_a)
            ev["started by fire"] += 1
        try:
            run.frame(stick=stick, fire=fire, reset=reset, select=select, left_a=left_a)
        except Stop as e:
            return {"kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        want, got = model_state(s), rom_state(run, sym)
        if run.m.ram[sym["pending"] & 0x7F]:            # a new game, which the cartridge makes in the
            continue                                    # next frame's vertical blank, before its logic
        diff = [k for k in want if want[k] != got.get(k)]
        if diff:
            lines = [f"frame {f}, stick '{stick}' fire {fire} reset {reset} select {select}, was digger "
                     f"({was['digRow']}, {was['digCol']}) state {was['gState']}"]
            lines += [f"  {k}: model {want[k]!r}, ROM {got.get(k)!r}" for k in diff[:6]]
            return {"kind": kind, "seed": seed, "fail": "\n".join(lines)}
        if was["gState"] != m.PLAY or new_res or new_sel:
            continue
        now = want
        ev["frames"] += 1
        ev["bites"] += now["rows"] != was["rows"] and now["made"] == was["made"]
        ev["steps"] += (now["digRow"], now["digCol"]) != (was["digRow"], was["digCol"]) and now["made"] == was["made"]
        ev["boulders pushed"] += now["snd0"] == m.PUSH_N - 1 and now["tone0"] == (m.SND_PUSH & 15, m.SND_PUSH & 31)
        ev["rows shifted"] += now["made"] != was["made"]
        ev["boulders wobbling"] += sum(1 for t in now["thing"] if t >> 4 == m.WOBBLE1) > sum(1 for t in was["thing"] if t >> 4 == m.WOBBLE1)
        nf, wf = sum(1 for x in now["fallers"] if x), sum(1 for x in was["fallers"] if x)
        ev["boulders falling"] += nf > wf
        landed = nf < wf
        ev["boulders landed"] += landed
        ev["shattered"] += landed and now["thing"] == was["thing"]
        ev["diamonds made"] += landed and sum(1 for t in now["thing"] if t >> 4 == m.DIAMOND) > sum(1 for t in was["thing"] if t >> 4 == m.DIAMOND)
        ev["gems taken"] += sum(1 for t in now["thing"] if t >> 4 == m.GEM) < sum(1 for t in was["thing"] if t >> 4 == m.GEM) and now["made"] == was["made"]
        ev["diamonds taken"] += sum(1 for t in now["thing"] if t >> 4 == m.DIAMOND) < sum(1 for t in was["thing"] if t >> 4 == m.DIAMOND) and now["made"] == was["made"]
        ev["grubs out"] += now["grub"] is not None and was["grub"] is None
        ev["grub steps"] += bool(now["grub"] and was["grub"] and now["grub"][:2] != was["grub"][:2])
        ev["grubs crushed"] += now["score"] != was["score"] and was["grub"] is not None and now["grub"] is None and now["grace"] != m.GRACE
        hit = now["grace"] == m.GRACE and was["grace"] != m.GRACE
        ev["hits"] += hit
        ev["hits from the roof"] += hit and now["made"] != was["made"] and now["digRow"] == 0
        ev["hits from a worm"] += hit and was["worm"] is not None and now["worm"] is None
        ev["worms out"] += now["worm"] is not None and was["worm"] is None
        ev["worm cells eaten"] += bool(now["worm"] and was["worm"] and now["worm"][:2] != was["worm"][:2])
        ev["worms crushed"] += was["worm"] is not None and now["worm"] is None and now["score"] != was["score"] and not hit
        ev["rocks dug"] += sum(1 for x in now["thing"] if x >> 4 == m.ROCK) < sum(1 for x in was["thing"] if x >> 4 == m.ROCK) and now["made"] == was["made"]
        ev["the pick taken"] += now["pick"] and not was["pick"]
        ev["tired"] += now["stam"] < m.TIRED <= was["stam"]
        ev["games over"] += now["gState"] == m.OVER
        ev["broke through"] += now["broke"] and not was["broke"]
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
    ap = argparse.ArgumentParser(description="Gate 8: Undercut's ROM against its model")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--frames", type=int, default=4000)
    ap.add_argument("--seeds", type=int, default=6)
    ap.add_argument("--mutate", action="append", default=[])
    args = ap.parse_args()
    mutate = [(x.split("=")[0], int(x.split("=")[1], 0)) for x in args.mutate]
    rom, sym = os.path.abspath(args.rom), os.path.abspath(args.sym)
    jobs = [(rom, sym, kind, seed, args.frames, mutate) for kind in ("random", "rambler B", "rambler A")
            for seed in range(1, args.seeds + 1)]
    jobs += [(rom, sym, "pilot B", 1, 28000, mutate), (rom, sym, "pilot A", 2, 28000, mutate),
             (rom, sym, "dropper", 1, args.frames, mutate), (rom, sym, "dropper", 2, args.frames, mutate)]
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(play, jobs)
    fails = [r for r in results if r["fail"]]
    for r in fails[:4]:
        print(f"  FAIL  {r['kind']} seed {r['seed']}: {r['fail']}")
    ok = [r for r in results if not r["fail"]]
    total = sum(r["frames"] for r in ok)
    print(f"gate 8: {len(results)} runs ({3 * args.seeds + 2} of {args.frames:,} frames and the careful digger twice), "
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
