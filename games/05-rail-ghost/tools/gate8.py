#!/usr/bin/env python3
"""Gate 8 for Rail Ghost: the ROM against the model, byte for byte.

    python3 tools/gate8.py build/railghost.bin build/railghost.sym [--frames 3000] [--seeds 6]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/railghost_model.py, and after every frame compares every byte of the
game's state: the state and its timer, the switches and the buttons as last
seen, the generator's LFSR, next segment and counters, the two slots (bats'
place changes as they fly), the roof's teeth and the bar, the cart's place, speed, jump, waiting jump,
memory and grace, the fuel, its tick and the wicks,
the warning, and the kernel's inputs: the cart's height, x and pose, the
lamp's lit columns, the thing in the air and the pit, their x and their
pictures' pointers, the light and the sound. Any difference fails the gate, and
the report shows the frame, the input and both values.

Collisions. vcs.py draws nothing, so it has no collision latches. Before
each frame the model works out from the picture's pixels what the
latches will read, touch(), and they are set to that. After the frame the
ROM's own `hit` byte must be the model's: that value, or on a frame that
drew the ghost the last cart frame's. tools/lane_sweep.py checks
touch() against Gopher2600's latches.

Kinds of player, each run for every game number:
  random   up, down and fire held for random lengths, now and then RESET
           or SELECT
  rider    starts with fire and rides the proof's way through to daylight
  early    the same, with every press as early as section 0 lets it be
  late     the same, with every jump as late as the grace lets it be
  crasher  the rider until a point chosen at random, then one kind of
           mistake for a while: its jumps or its ducks left out, so that
           every kind of crash happens, then fire after the flash
  restart  presses RESET on frames where a segment is made and on frames
           where the cart crashes, so that the costliest frames meet
  nudger   the rider, holding left or right now and then for a while, so
           that the cart rides, jumps and crashes at every place in its
           window
  starver  the rider, but it never jumps for fuel, so the lamp goes out,
           the wicks burn and the ghost comes up behind and catches it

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
    st = {k: at(k) for k in ("variation", "gState", "timer", "frameCnt", "swPrev", "inPrev", "posF",
                             "wait", "upMem", "grace", "fuel", "fuelTick", "wicks", "warn",
                             "cartG", "pose", "nudF", "nudP", "nvel", "cartX", "sleep", "litLo", "litHi",
                             "slotN", "objX", "laneK", "objPtr", "pitX", "pitPtr", "mask", "ghostD", "ghostF",
                             "ghostOn", "ghostX", "roofR", "barAcc", "hearts")}
    st["slotK"] = at("slotK", 2)
    st["pf"] = at("pfA", 16)
    st["nvel"] = st["nvel"] - 256 if st["nvel"] > 127 else st["nvel"]
    st["px"] = at("posL") | at("posH") << 8
    st["speed"] = at("spdF") | at("spdI") << 8
    st["air"] = at("airLo") | at("airHi") << 8
    st["slotX"] = [lo | hi << 8 for lo, hi in zip(at("slotLo", 2), at("slotHi", 2))]
    st["gen"] = (at("randLo"), at("randHi"), at("genLo") | at("genHi") << 8, at("since", 2))
    v0 = run.m.tia[0x19] & 15
    st["sound"] = (v0, run.m.tia[0x15] & 15 if v0 else 0, run.m.tia[0x17] & 31 if v0 else 0)
    return st


def model_pic(g):
    """The kernel inputs Prepare computes in vertical blank from the state at the start of the frame."""
    st = {k: getattr(g, k) for k in ("cartG", "cartX", "sleep", "litLo", "litHi", "objX", "laneK", "objPtr",
                                     "pitX", "pitPtr", "mask")}
    st["ghostOn"], st["ghostX"] = int(g.ghostOn), g.ghostX & 0xFF
    st["sound"] = (g.audv0, g.audc0 if g.audv0 else 0, g.audf0 if g.audv0 else 0)
    return st


def model_state(g, pic=None):
    st = {k: getattr(g, k) for k in ("variation", "gState", "timer", "frameCnt", "swPrev", "inPrev", "posF",
                                     "wait", "upMem", "grace", "fuel", "fuelTick", "wicks", "warn", "pose", "px",
                                     "speed", "air", "nudF", "nudP", "nvel", "slotN", "ghostD", "ghostF",
                                     "roofR", "barAcc", "hearts")}
    st["slotK"] = list(g.slotK)
    st["pf"] = list(g.pf)
    st["slotX"] = [x & 0xFFFF for x in g.slotX]
    st["gen"] = (g.gen.lo, g.gen.hi, g.gen.seg, list(g.gen.since))
    st.update(model_pic(g) if pic is None else pic)
    return st


class Latches(bytearray):
    """The collision latches as the kernel reads them: CXPPMM, byte 7, is
    read twice a frame, on pair 6 for the thing in the air and under the
    band for the pit, and cleared between."""
    air = pit = reads = 0

    def __getitem__(self, i):
        if i == 7:
            self.reads += 1
            return self.air if self.reads == 1 else self.pit
        return bytearray.__getitem__(self, i)


def set_latches(run, hit):
    """The model's touch() into the machine's latches, for the frame to come."""
    if not isinstance(run.m.cx, Latches):
        run.m.cx = Latches(8)
    cx = run.m.cx
    cx[2] = 0x80 if hit & 0x80 else 0
    cx.air, cx.pit, cx.reads = (0x80 if hit & 0x20 else 0), (0x80 if hit & 0x40 else 0), 0


def rom_hit(run, sym):
    """The ROM's two bytes as the model's one: $80 playfield, $40 the pit, $20 the air."""
    ram = run.m.ram
    return ram[sym["hit"] & 0x7F] & 0xC0 | (ram[sym["hitU"] & 0x7F] & 0x80) >> 2


def inp(up=False, down=False, fire=False, reset=False, select=False, left=False, right=False, left_a=False):
    return dict(up=up, down=down, fire=fire, reset=reset, select=select, left=left, right=right, left_a=left_a)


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
                               left=q.random() < 0.2, right=q.random() < 0.25, left_a=q.random() < 0.2)
                self.left = q.randint(1, 20)
        self.left -= 1
        return self.cur


class Route:
    """Starts with fire, then plays a route; after it ends, or a crash, waits
    out the flash and starts again. `mistake` blanks the route's inputs
    from a frame on for a while: a jump or a duck left out."""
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
            self.cut = (a, a + self.q.randint(100, 600), self.q.choice("UD"))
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
        if self.how == "starver" and g.slotK[m.AIR] == m.GEM and g.slotK[m.PIT] == m.PLAIN:   # never jumps for fuel
            u = False                                   # out, the wicks burn, the ghost comes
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
        prev_pic = model_pic(g)                         # Prepare ran in vertical blank before Logic
        set_latches(run, hit)
        before = g.gState
        fuel_before, wicks0, kind0 = g.fuel, g.wicks, g.slotK[m.AIR]
        pit0 = g.slotK[m.PIT]
        made, waited, up_now = g.gen.seg, g.wait, i["up"]
        stick = ("U" if i["up"] else "") + ("D" if i["down"] else "") + ("L" if i["left"] else "") \
            + ("R" if i["right"] else "")
        try:
            run.frame(stick=stick, fire=i["fire"], reset=i["reset"], select=i["select"], left_a=i["left_a"])
        except Stop as e:
            return {"game": game, "kind": kind, "seed": seed, "fail": f"frame {f}: the ROM stopped: {e}"}
        g.frame(hit, i["up"], i["down"], i["fire"], i["reset"], i["select"], i["left"], i["right"], i["left_a"])
        if before == m.CRASH and g.gState == m.PLAY:
            events["hearts lost and ridden on"] += 1
        if before == m.PLAY and g.gState == m.CRASH:
            events["caught by the ghost" if g.caught() else
                   "crashes at a " + ("gap" if g.grace > m.LATE_GRACE else m.NAMES[kind0])] += 1
        if g.gState == m.PLAY and g.laneK and g.pitPtr != m.PIC_AT[m.PLAIN]:
            events["frames with a pit and a thing in the air"] += 1
        if g.gState == m.PLAY and g.laneK & 7 in (1, 2, 3):
            events["frames with bats in company"] += 1
        if g.ghostOn:
            events["frames drawing the ghost"] += 1
        if before == m.PLAY and kind0 in m.BATS and g.slotK[m.AIR] == m.PLAIN and g.gState == m.PLAY:
            events["bats flown past"] += 1
        if g.gState == m.PLAY and g.slotK[m.AIR] in m.BATS and g.laneK >> 3 in m.BATS:
            events["frames with a bat in the light"] += 1
        if before == m.PLAY and g.gState == m.OVER:
            events["runs to daylight"] += 1
        if before == m.PLAY and g.gState == m.PLAY and g.wicks < wicks0:
            events["wicks burnt"] += 1
        elif before == m.PLAY and g.gState == m.PLAY and g.fuel > fuel_before:
            events["fuel flames taken by a jump"] += 1
        if g.gState == m.PLAY and g.fuel == 0:
            events["frames with lamp out"] += 1
        if g.gState == m.PLAY and g.audv0:
            events["frames sounding a warning"] += 1
        if g.grace:
            events["frames in the late grace"] += 1
        if g.wait:
            events["frames waiting for an edge"] += 1
        if g.gState == m.PLAY and g.nudP == m.NUDGE_RANGE:
            events["frames nudged right forward"] += 1
        if before == m.PLAY and g.gState == m.CRASH and g.nudP:
            events["crashes while nudged"] += 1
        want, got = model_state(g, prev_pic), rom_state(run, sym)
        diff = [k for k in want if want[k] != got[k]]
        if rom_hit(run, sym) != g.hit:                  # the latches, or on a ghost frame the last cart frame's
            diff.append("hit")
            want["hit"], got["hit"] = g.hit, rom_hit(run, sym)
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
    for game in range(1, m.GAMES + 1):
        for kind in ("rider", "early", "late", "starver"):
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
    need = ["crashes at a gap", "crashes at a dip", "crashes at a low bat", "crashes at a high bat",
            "frames with a pit and a thing in the air", "frames with bats in company", "hearts lost and ridden on",
            "runs to daylight", "frames in the late grace", "frames waiting for an edge",
            "frames nudged right forward", "crashes while nudged", "bats flown past", "frames with a bat in the light",
            "fuel flames taken by a jump", "frames with lamp out", "frames sounding a warning", "wicks burnt",
            "caught by the ghost", "frames drawing the ghost"]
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
