#!/usr/bin/env python3
"""Gate 8 for Rail Ghost: the ROM against the model, byte for byte.

    python3 tools/gate8.py build/railghost.bin build/railghost.sym [--frames 3000] [--seeds 6]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/railghost_model.py, and after every frame compares every byte of the
game's state: the state and its timer, the switches and the buttons as last
seen, the generator's LFSR, next segment and nine counters, the three lane
slots, the cart's place, speed, lane, slide, jump, waiting jump, memories
and grace, the distance in BCD, the gems, lanterns and junctions, and the
kernel's inputs: the cart's height and pose, each lane's object and x, the
masks and the strip's six characters. Any difference fails the gate, and
the report shows the frame, the input and both values.

Collisions. vcs.py draws nothing, so it has no collision latches. Before
each frame the model works out from the picture's pixels what the
latches will read, touch(), and they are set to that. After the frame the
ROM's own `hit` byte must be that value too. tools/lane_sweep.py checks
touch() against Gopher2600's latches. The ghost is off, so every frame is
one whose latches count.

Kinds of player, each run for every game number:
  random   up, down and fire held for random lengths, now and then RESET
           or SELECT
  rider    starts with fire and rides the proof's way through to daylight
  early    the same, with every press as early as section 0 lets it be
  late     the same, with every jump as late as the grace lets it be
  crasher  the rider until a point chosen at random, then one kind of
           mistake for a while: its jumps, its ducks or its junctions left
           out, so that every kind of crash happens, then fire after the
           flash
  restart  presses RESET on frames where a segment is made and on frames
           where the cart crashes, so that the costliest frames meet
  nudger   the rider, holding left or right now and then for a while, so
           that the cart rides, jumps, slides and crashes at every place
           in its window

    --mutate NAME=VALUE   changes one of the model's numbers first. The
                          gate must then fail: a check of the checker.
"""
import argparse
import collections
import multiprocessing as mp
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import railghost_model as m  # noqa: E402
import ride_route as rr  # noqa: E402
from vcs import Run, Stop, symbols  # noqa: E402

ROUTES = os.path.join(HERE, "..", "build", "routes")


def rom_state(run, sym):
    ram = run.m.ram

    def at(name, n=1):
        a = sym[name] & 0x7F
        return ram[a] if n == 1 else list(ram[a:a + n])
    st = {k: at(k) for k in ("variation", "gState", "timer", "frameCnt", "swPrev", "inPrev", "crashLane", "posF",
                             "lane", "dest", "slide", "wait", "upMem", "fireMem", "grace", "gems", "lanterns",
                             "junctions", "cartG", "pose", "nudF", "nudP", "nvel", "cartX", "sleep")}
    st["nvel"] = st["nvel"] - 256 if st["nvel"] > 127 else st["nvel"]
    st["px"] = at("posL") | at("posH") << 8
    st["speed"] = at("spdF") | at("spdI") << 8
    st["air"] = at("airLo") | at("airHi") << 8
    st["seg"] = at("segLo") | at("segHi") << 8
    st["slotK"] = at("slotK", 3)
    st["slotX"] = [a | b << 8 for a, b in zip(at("slotLo", 3), at("slotHi", 3))]
    st["gen"] = (at("randLo"), at("randHi"), at("genLo") | at("genHi") << 8, at("since", 3), at("jok", 3), at("far", 3))
    for k in ("objX", "laneK", "mask"):
        st[k] = at(k, 3)
    st["digs"] = at("digs", 6)
    return st


def model_state(g):
    st = {k: getattr(g, k) for k in ("variation", "gState", "timer", "frameCnt", "swPrev", "inPrev", "crashLane", "posF",
                                     "lane", "dest", "slide", "wait", "upMem", "fireMem", "grace", "gems", "lanterns",
                                     "junctions", "cartG", "pose", "px", "speed", "air", "seg", "nudF", "nudP",
                                     "nvel", "cartX", "sleep")}
    st["slotK"], st["slotX"] = list(g.slotK), list(g.slotX)
    st["gen"] = (g.gen.lo, g.gen.hi, g.gen.seg, list(g.gen.since), list(g.gen.jok), list(g.gen.far))
    for k in ("objX", "laneK", "mask", "digs"):
        st[k] = list(getattr(g, k))
    return st


def inp(up=False, down=False, fire=False, reset=False, select=False, left=False, right=False):
    return dict(up=up, down=down, fire=fire, reset=reset, select=select, left=left, right=right)


class Random:
    def __init__(self, seed):
        self.q, self.left, self.cur = random.Random(seed), 0, inp()

    def __call__(self, g):
        if self.left == 0:
            q, r = self.q, self.q.random()
            if r < 0.01:
                self.cur, self.left = inp(reset=True), q.randint(1, 3)
            elif r < 0.02:
                self.cur, self.left = inp(select=True), q.randint(1, 3)
            else:
                self.cur = inp(up=q.random() < 0.15, down=q.random() < 0.2, fire=q.random() < 0.3,
                               left=q.random() < 0.2, right=q.random() < 0.25)
                self.left = q.randint(1, 20)
        self.left -= 1
        return self.cur


class Route:
    """Starts with fire, then plays a route; after it ends, or a crash, waits
    out the flash and starts again. `mistake` blanks the route's inputs
    from a frame on for a while: a jump, a duck or a junction left out."""
    def __init__(self, game, how, seed):
        route = rr.read_route(os.path.join(ROUTES, f"game{game}.txt"))
        if how in ("early", "late"):
            route = rr.moved(game, route, how == "late")
        self.route, self.q, self.how = route, random.Random(seed), how
        self.i, self.started, self.cut = -1, False, None
        self.events = collections.Counter()

    def plan(self):
        if self.how == "crasher":                       # from a frame at random, one kind of input left out
            a = self.q.randrange(len(self.route))
            self.cut = (a, a + self.q.randint(100, 600), self.q.choice("UDF"))
        else:
            self.cut = None

    def __call__(self, g):
        if g.gState in (m.WAIT, m.OVER):
            if self.started:
                self.events["runs ended " + ("in daylight" if g.px >> 5 >= m.LINE else "in a crash")] += 1
            self.started = False
            if g.frameCnt % 2:                          # fire pressed on one frame, let go on the next
                return inp()
            self.i, self.started = -1, True
            self.plan()
            return inp(fire=True)
        if g.gState == m.CRASH:
            return inp()
        self.i += 1
        if self.i >= len(self.route):
            return inp()
        u, d, f = self.route[self.i]
        if self.cut and self.cut[0] <= self.i < self.cut[1]:
            left_out = self.cut[2]
            u, d, f = u and left_out != "U", d and left_out != "D", f and left_out != "F"
        lr = {}
        if self.how == "nudger":                        # forward and back at random, held for a while
            if self.q.random() < 0.03:
                self.lean = self.q.choice(["", "", "left", "right", "right"])
            if getattr(self, "lean", ""):
                lr = {self.lean: True}
        return inp(up=u, down=d, fire=f, **lr)


class Restart(Route):
    """The rider, pressing RESET on frames that make a segment and right
    after a crash, so that a crash, a new run and its first segments, or a
    segment made with a jump decided, land together."""
    def __init__(self, game, seed):
        super().__init__(game, "crasher", seed)
        self.reset_next = False

    def __call__(self, g):
        if self.reset_next:
            self.reset_next = False
            self.i, self.started = -1, True
            self.plan()
            return inp(reset=True)
        out = super().__call__(g)
        if g.gState == m.PLAY and (g.px + 111 + g.speed // 256 + 1) >> 5 >= g.gen.seg and self.q.random() < 0.05:
            self.reset_next = True
        return out


def play(args):
    rom_path, sym_path, game, kind, seed, frames, mutate = args
    if mutate:
        name, value = mutate.split("=")
        setattr(m, name, int(value, 0))
    sym = symbols(sym_path)
    rom = open(rom_path, "rb").read()
    run = Run(rom, sym)
    g = m.Game(0)
    events = collections.Counter()
    sel_frames = 0
    if kind == "random":
        player = Random(seed)
    elif kind == "restart":
        player = Restart(game, seed)
    else:
        player = Route(game, kind, seed)
    headroom, worst = None, ""
    boot = len(run.m.timer_overruns)                    # power-on runs before any timer is set
    for f in range(frames):
        if g.variation != game - 1 and kind != "random":
            i = inp(select=sel_frames % 2 == 0)         # SELECT to the game, pressed and let go
            sel_frames += 1
        else:
            i = player(g)
        hit = g.touch()
        run.m.cx[2], run.m.cx[7] = (0x80 if hit & 0x80 else 0), (0x80 if hit & 0x40 else 0)
        before = g.gState
        made, waited, up_now = g.gen.seg, g.wait, i["up"]
        stick = ("U" if i["up"] else "") + ("D" if i["down"] else "") + ("L" if i["left"] else "") \
            + ("R" if i["right"] else "")
        try:
            run.frame(stick=stick, fire=i["fire"], reset=i["reset"], select=i["select"])
        except Stop as e:
            return {"game": game, "kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        g.frame(hit, i["up"], i["down"], i["fire"], i["reset"], i["select"], i["left"], i["right"])
        if before == m.PLAY and g.gState == m.CRASH:
            k = g.slotK[g.lane]
            events["crashes at a " + ("gap" if k in m.HOLES else m.NAMES[k])] += 1
        if before == m.PLAY and g.slide == m.LANE_CHANGE:
            events["junctions taken " + ("up" if g.dest < g.lane else "down")] += 1
        if before == m.PLAY and g.gState == m.OVER:
            events["runs to daylight"] += 1
        if g.grace:
            events["frames in the late grace"] += 1
        if g.wait:
            events["frames waiting for an edge"] += 1
        if g.gState == m.PLAY and g.nudP == m.NUDGE_RANGE:
            events["frames nudged right forward"] += 1
        if before == m.PLAY and g.gState == m.CRASH and g.nudP:
            events["crashes while nudged"] += 1
        if g.gState == m.PLAY and (g.gen.jok[0] & 0x80 or g.gen.jok[1] & 0x80):
            events["frames with a break waiting"] += 1
        want, got = model_state(g), rom_state(run, sym)
        diff = [k for k in want if want[k] != got[k]]
        rom_hit = run.m.ram[sym["hit"] & 0x7F]
        if rom_hit != hit:
            diff.append("hit")
            want["hit"], got["hit"] = hit, rom_hit
        if diff:
            return {"game": game, "kind": kind, "seed": seed, "fail": f"frame {f}, input {i}: " +
                    "; ".join(f"{k} model {want[k]} ROM {got[k]}" for k in diff[:4])}
        for pc, h in run.m.timer_headroom[-2:]:
            if headroom is None or h < headroom:
                what = [w for w, on in (("a segment made", g.gen.seg != made), ("RESET", i["reset"]),
                                        ("SELECT", i["select"]), ("a crash", before == m.PLAY and g.gState == m.CRASH),
                                        ("a jump decided", up_now and before == m.PLAY), ("a run started",
                                        before != m.PLAY and g.gState == m.PLAY), ("waiting for an edge", waited))
                        if on]
                worst = f"game {game}, {kind} {seed}, frame {f}: " + (", ".join(what) or "a plain frame")
            headroom = h if headroom is None else min(headroom, h)
    if run.m.timer_overruns[boot:]:
        return {"game": game, "kind": kind, "seed": seed,
                "fail": f"logic outlasted its timer: {run.m.timer_overruns[boot:boot + 2]}"}
    if isinstance(player, Route):
        events.update(player.events)
    return {"game": game, "kind": kind, "seed": seed, "fail": None, "events": events, "frames": frames,
            "headroom": headroom, "worst": worst}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--frames", type=int, default=6000)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--mutate")
    args = ap.parse_args()
    jobs = []
    for game in range(1, 5):
        for kind in ("rider", "early", "late"):
            jobs.append((args.rom, args.sym, game, kind, game, 5000 + 40 * game, args.mutate))
        for s in range(args.seeds):
            for kind in ("random", "crasher", "restart", "nudger"):
                jobs.append((args.rom, args.sym, game, kind, 100 * game + s, args.frames, args.mutate))
    with mp.Pool() as pool:
        results = pool.map(play, jobs)
    fails = [r for r in results if r["fail"]]
    events = collections.Counter()
    frames = 0
    headroom, worst = None, ""
    for r in results:
        if not r["fail"]:
            events.update(r["events"])
            frames += r["frames"]
            if r["headroom"] is not None and (headroom is None or r["headroom"] < headroom):
                headroom, worst = r["headroom"], r["worst"]
    for r in fails[:6]:
        print(f"  FAIL  game {r['game']}, {r['kind']} {r['seed']}: {r['fail']}")
    need = ["crashes at a gap", "crashes at a beam", "crashes at a barricade", "junctions taken up",
            "junctions taken down", "runs to daylight", "frames in the late grace", "frames waiting for an edge",
            "frames nudged right forward", "crashes while nudged", "frames with a break waiting"]
    missing = [k for k in need if not events[k]]
    if missing and not fails:
        print(f"  FAIL  no run had: {', '.join(missing)}")
    print(f"gate 8: {len(results)} runs, {frames:,} frames, the ROM and the model the same every frame"
          if not fails else f"gate 8: {len(fails)} of {len(results)} runs differ")
    for k in sorted(events):
        print(f"        {k}: {events[k]:,}")
    if headroom is not None:
        print(f"        the least time left on a timer: {headroom} cycles, {headroom / 76:.1f} lines, in {worst}")
    sys.exit(1 if fails or missing else 0)


if __name__ == "__main__":
    main()
