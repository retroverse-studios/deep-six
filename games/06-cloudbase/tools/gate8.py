#!/usr/bin/env python3
"""Gate 8 for Cloudbase: the ROM against the model, byte for byte.

    python3 tools/gate8.py build/cloudbase.bin build/cloudbase.sym [--quick]
                           [--mutate NAME=VALUE]

Plays the same input on the ROM, in shared/tools/vcs.py, and on
tools/air_model.py, and after every frame compares the game's state: the
state, the game, the frame count, the band, line and 256ths, the wing's
place and 256ths, heading, sideways speed, lift, pose, collapse, the
rock's flash, the best band, the floor, whether it fell or collapsed, the
daylight left, the eagle in the wing's band, and the mark; and once the
slots are made, every slot's sky colour, playfield pattern, thing and
bird's column against the model's sky. Any difference fails the gate, and
the report shows the frame, the input and both values.

The cartridge waits at power-on, as the model does. Each player presses
SELECT to its game, then fire to start.

Kinds of player, each run for every game:
  random   the stick and fire held for random lengths, now and then RESET
           or SELECT
  pilot    the proof's reference pilot, from the mine mouth to the top
  rough    set down in the eagles' layer, in both, at a column's middle, and
           flown on the bar back and forth through the core, so that the
           wing collapses; set down again whenever it sinks out
  hugger   in the gorge, flying at the walls, so that the rock pushes off
  dusk     the pilot with five seconds of daylight, so that the day ends,
           then RESET
  sinker   the pilot to a cloud cap, then big ears down to the floor
  eagles   set down in an eagle's band and held in it, its height put back
           each frame, on the brake, now and then holding big ears, so that
           eagles hit the wing and miss it
  pilot A  the proof's pilot with the left difficulty switch at A

The random player also sets the left difficulty switch at random.

Each player says at the end what it made happen, so a gate that passes
without, say, any collapse can be seen.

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
import air_model as m  # noqa: E402
import prove_air as pa  # noqa: E402
from vcs import Run, Stop, symbols  # noqa: E402


def mutate(spec):
    if not spec:
        return
    name, value = spec.split("=")
    m.T[name] = int(value, 0)
    m.DAY[:] = [m.T[f"DAY_{g}"] for g in range(1, m.GAMES + 1)]
    m.DAYMUL[:] = [(8192 + d - 1) // d for d in m.DAY]
    m.SINK[:] = [m.T["SINK_HANDS"], m.T["SINK_BRAKE"], m.T["SINK_BAR"], m.T["SINK_EARS"]]
    m.VX[:] = [m.T["VX_HANDS"], m.T["VX_BRAKE"], m.T["VX_BAR"], m.T["VX_EARS"]]
    m.CORE[:] = [0, m.T["CORE_1"], m.T["CORE_2"], m.T["CORE_3"]]


def s16(lo, hi):
    v = lo | hi << 8
    return v - 0x10000 if v & 0x8000 else v


def rom_state(run, sym):
    ram = run.m.ram

    def at(name, k=0):
        return ram[(sym[name] & 0x7F) + k]
    return {
        "gState": at("gState"), "variation": at("variation"), "frameCnt": at("frameCnt"),
        "band": at("band"), "line": at("line"), "hf": at("hf"),
        "x": at("pilotX"), "xf": at("xf"),
        "heading": 1 if at("heading") == 1 else -1 if at("heading") == 0xFF else at("heading"),
        "vx": (at("vxLo") | at("vxHi") << 8) - 0x200,
        "lift": s16(at("liftLo"), at("liftHi")), "pose": at("pose"),
        "collapse": at("collapse"), "bump": at("bump"), "best": at("best"), "floor": at("floor"),
        "fell": at("fell"), "dayP": at("dayP") | at("dayP", 1) << 8, "dayF": at("dayF"),
        "eagle": (at("eagX"), at("eagB")) if at("eagX") != 0xFF else None, "mark": at("mark"),
        "vario": vario(run.m.tia[0x1A] & 15, run.m.tia[0x16] & 15, run.m.tia[0x18] & 31),
        "tick": vario(run.m.tia[0x19] & 15, run.m.tia[0x15] & 15, 0),
    }


def vario(v, c, f):
    """Channel 1, the variometer: its tone and pitch matter only while it sounds."""
    return (v, c, f) if v else (0, 0, 0)


def model_state(g):
    return {
        "gState": g.gState, "variation": g.variation, "frameCnt": g.frameCnt,
        "band": g.band, "line": g.line, "hf": g.hf, "x": g.x, "xf": g.xf,
        "heading": g.heading, "vx": g.vx, "lift": g.lift, "pose": g.pose,
        "collapse": g.collapse, "bump": g.bump, "best": g.best, "floor": g.floor,
        "fell": int(g.fell) | int(g.collapsed) << 1, "dayP": g.dayS * m.DAYMUL[g.variation],
        "dayF": g.dayF, "eagle": (g.eagX, g.eagB) if g.eagX != m.NO_EAGLE else None, "mark": g.mark,
        "vario": vario(g.audv1, g.audc1, g.audf1),
        "tick": vario(g.audv0, g.audc0, 0),
    }


PAT_CLEAR, PAT_ROCK, PAT_WALL, PAT_WISP, PAT_HAZE = 0, 1, 2, 4, 8


def slot_faults(run, sym, g):
    """The sky's nine slots against the model's sky, once they are all made:
    each band's sky colour at the day's dusk step, its playfield pattern,
    its thing, and a bird's or eagle's column middle."""
    ram = run.m.ram

    def at(name, k=0):
        return ram[(sym[name] & 0x7F) + k]
    if at("todo") or at("pend") != 0xFF:
        return None
    for i in range(9):
        b = at("lastBand") + 5 - i
        h = m.hash8(b, m.T["HASH_BAND"]) if 0 <= b < 256 else 0
        if b < m.START_BAND:
            pat = PAT_ROCK
        elif b >= m.TOP_BAND:
            pat = PAT_CLEAR
        elif b < m.GORGE_TOP:
            pat = PAT_WALL + (1 if m.spurs(b)[0] else 0)
        elif m.VALLEY_TOP <= b < m.BLUE_TOP and h & 0x80:
            pat = PAT_HAZE + (b & 1)
        elif b < m.EAGLES_TOP:
            pat = PAT_CLEAR
        else:
            pat = PAT_WISP + ((h >> 3) & 1) + 2 * (b & 1)
        kind = 0
        if m.GORGE_TOP <= b < m.EAGLES_TOP:
            if b % 16 == 15:
                kind = 3
            elif m.eagle_band(b):
                kind = 4
            elif m.bird_x(b, 0) is not None:
                kind = 1
        got_kind = at("sKind", i)
        got_kind = {2: 1, 5: 4}.get(got_kind, got_kind)
        sky = m.sky_col(min(b, 255), g.dusk())
        if at("sBg", i) != sky:
            return f"slot {i}, band {b}: sky ${at('sBg', i):02X}, the model's ${sky:02X}"
        if at("sPf", i) != pat or got_kind != kind:
            return f"slot {i}, band {b}: pattern {at('sPf', i)} and thing {at('sKind', i)}, the model's {pat} and {kind}"
        if kind in (1, 4) and at("sMid", i) != m.column(b // 16, b)[0]:
            return f"slot {i}, band {b}: the bird circles {at('sMid', i)}, the model's column {m.column(b // 16, b)[0]}"
    return None


def poke(run, sym, name, value, k=0):
    run.m.ram[(sym[name] & 0x7F) + k] = value & 0xFF


class Pair:
    """The ROM and the model, played together."""

    def __init__(self, rom, sym, variation, hard=False):
        self.run = Run(rom, sym)
        self.sym = sym
        self.g = m.Game(0)
        self.hard = hard
        self.held = (False, False)
        self.frames = 0
        self.seen = {"push-offs": 0, "collapses": 0, "eagle hits": 0, "floors": 0, "tops": 0,
                     "marks of 4": 0, "overs": 0, "starts": 0, "restarts": 0, "wraps": 0,
                     "beeps": 0, "top-rate beeps": 0, "drones": 0, "ticks": 0}
        self.bad = None
        for _ in range(variation):              # SELECT to the game, two frames a press
            self.step(select=True)
            self.step()
        self.step(fire=True)                    # fire starts a run
        self.step()

    def step(self, left=False, right=False, up=False, down=False, fire=False, reset=False, select=False):
        g = self.g
        stick = ("L" if left else "") + ("R" if right else "") + ("U" if up else "") + ("D" if down else "")
        self.run.frame(stick=stick, fire=fire, reset=reset, select=select, left_a=self.hard)
        pressed = (reset and not self.held[0], select and not self.held[1])
        self.held = (reset, select)
        before = (g.bump, g.collapse, g.floor, g.gState, g.x)
        g.frame(left=left, right=right, up=up, down=down, fire=fire,
                reset=pressed[0], select=pressed[1] and not pressed[0], hard=self.hard)
        self.frames += 1
        s = self.seen
        s["restarts"] += pressed[0] or pressed[1]
        s["starts"] += before[3] != m.PLAY and g.gState == m.PLAY and not (pressed[0] or pressed[1])
        s["push-offs"] += g.bump == m.T["BUMP_FRAMES"] and before[0] != g.bump
        hit = g.collapse == m.T["COLLAPSE_FRAMES"] and before[1] != g.collapse
        s["collapses"] += hit
        s["eagle hits"] += hit and g.eagX != m.NO_EAGLE and abs(m.wrap_d(g.eagX, g.x)) <= m.T["EAGLE_HIT"]
        s["marks of 4"] += g.gState == m.TOP and before[3] != m.TOP and g.mark == 4
        s["floors"] += g.floor != before[2] and g.floor != m.START_BAND
        s["tops"] += g.gState == m.TOP and before[3] != m.TOP
        s["overs"] += g.gState == m.OVER and before[3] != m.OVER
        s["wraps"] += g.band >= m.GORGE_TOP and abs(g.x - before[4]) > 80
        s["beeps"] += g.audv1 > 0 and g.audc1 == 4
        s["top-rate beeps"] += g.audv1 > 0 and g.audc1 == 4 and g.audf1 <= 8
        s["drones"] += g.audv1 > 0 and g.audc1 == 12
        s["ticks"] += g.audv0 > 0
        a, b = rom_state(self.run, self.sym), model_state(g)
        inp = dict(stick=stick, fire=fire, reset=reset, select=select)
        if a != b and not self.bad:
            diff = {k: (a[k], b[k]) for k in a if a[k] != b[k]}
            self.bad = f"frame {self.frames}: input {inp}: rom, model {diff}"
        sky = slot_faults(self.run, self.sym, g)
        if sky and not self.bad:
            self.bad = f"frame {self.frames}: the sky: {sky}"
        return not self.bad


def teleport(pr, band, x):
    """Puts the wing at band's bottom line and x, in the ROM and the model."""
    g = pr.g
    g.band, g.line, g.hf, g.x, g.xf = band, 0, 0, x, 0
    g.best = max(g.best, band)
    for name, v in (("band", band), ("line", 0), ("hf", 0), ("pilotX", x), ("xf", 0), ("best", g.best)):
        poke(pr.run, pr.sym, name, v)


def pilot_inputs(g, pilot, cross_x=None):
    """What the proof's pilot would press this frame, without flying it."""
    got = {}
    real = g.frame
    g.frame = lambda **kw: got.update(kw)
    try:
        if cross_x is None:
            pilot.climb_frame()
        else:
            pilot.cross_frame(cross_x)
    finally:
        g.frame = real
    got.pop("hard", None)                       # the Pair sets the switch
    return got


class Flight:
    """The proof's full_flight(), one frame at a time: climb, then cross."""

    def __init__(self, g):
        self.g = g
        self.p = pa.Pilot(g)
        self.crossing, self.peak, self.since = False, 0, 0

    def inputs(self):
        g = self.g
        h = g.band * m.BAND_LINES + g.line
        own = g.band // 16 if g.band < m.GORGE_TOP else pa.nearest(g.band, g.x)[1]
        nxt = m.column(own + 1, g.band)
        if self.crossing:
            if not nxt or abs(pa.wrap_d(g.x, nxt[0])) <= 2:
                self.crossing, self.peak, self.since = False, h, 0
        elif nxt and own >= 2:
            if h > self.peak:
                self.peak, self.since = h, 0
            else:
                self.since += 1
            if g.band % 16 >= 14 or self.since > 180:
                self.crossing = True
        return pilot_inputs(g, self.p, nxt[0] if self.crossing else None)


def play(args):
    rom_path, sym_path, kind, variation, seed, quick, mut = args
    mutate(mut)
    rom = open(rom_path, "rb").read()
    sym = symbols(sym_path)
    q = random.Random(seed)
    hard = kind == "pilot A" or (kind == "random" and q.random() < 0.5)
    pr = Pair(rom, sym, variation, hard)
    g = pr.g
    limit = 1500 if quick else 9000
    try:
        if kind == "random":
            n = 600 if quick else 4000
            while pr.frames < n and not pr.bad:
                held = {k: q.random() < 0.4 for k in ("left", "right", "up", "down", "fire")}
                for _ in range(q.randrange(1, 60)):
                    if not pr.step(**held):
                        break
                r = q.random()
                if r < 0.04:
                    pr.step(reset=True)
                elif r < 0.07:
                    pr.step(select=True)
        elif kind == "rough":
            n = 600 if quick else 4000
            while pr.frames < n and not pr.bad and g.gState == m.PLAY:
                band = q.randrange(m.BLUE_TOP + 4, m.EAGLES_TOP - 2)
                teleport(pr, band, m.column(band // 16, band)[0])
                west = q.random() < 0.5
                while g.band >= m.BLUE_TOP + 2 and g.gState == m.PLAY and not pr.bad:
                    if q.random() < 0.04:
                        west = not west
                    pr.step(down=True, left=west, right=not west)
        elif kind == "eagles":
            n = 600 if quick else 4000
            bands = [b for b in range(256) if m.eagle_band(b)]
            while pr.frames < n and not pr.bad and g.gState == m.PLAY:
                band = q.choice(bands)
                teleport(pr, band, m.column(band // 16, band)[0])
                west = q.random() < 0.5
                ears = q.random() < 0.3
                for i in range(q.randrange(40, 160)):
                    if g.gState != m.PLAY or pr.bad:
                        break
                    if q.random() < 0.05:
                        west = not west
                    pr.step(up=True, left=west, right=not west, fire=ears and i % 50 < 25)
                    if g.band == band and not g.collapse:
                        g.line, g.hf = 12, 0            # held in the band
                        poke(pr.run, sym, "line", 12)
                        poke(pr.run, sym, "hf", 0)
        elif kind in ("pilot", "pilot A", "dusk", "sinker"):
            f = Flight(g)
            if kind == "dusk":
                g.dayS, g.dayF = 5, 0
                poke(pr.run, sym, "dayP", 5 * m.DAYMUL[variation])
                poke(pr.run, sym, "dayP", 5 * m.DAYMUL[variation] >> 8, 1)
                poke(pr.run, sym, "lastBand", g.band)   # the sky made again at dusk's colours
                poke(pr.run, sym, "todo", 9)
                poke(pr.run, sym, "dayF", 0)
            sank = 0
            while pr.frames < limit and not pr.bad and g.gState == m.PLAY:
                inp = f.inputs()
                if kind == "sinker" and g.floor > m.START_BAND:
                    inp = {"fire": True}
                    sank += 1
                    if sank > 600:
                        break
                pr.step(**inp)
            for _ in range(90):
                pr.step()
            pr.step(reset=True)
            for _ in range(30):
                pr.step()
        elif kind == "hugger":
            n = 600 if quick else 3000
            while pr.frames < n and not pr.bad:
                d = q.choice(("left", "right"))
                hold = {d: True, "up": q.random() < 0.7, "fire": q.random() < 0.1}
                for _ in range(q.randrange(20, 120)):
                    if not pr.step(**hold):
                        break
    except Stop as e:
        pr.bad = f"the ROM stopped: {e}"
    over = pr.run.m.timer_overruns
    if over and not pr.bad:
        pc, line = over[0]
        pr.bad = f"the frame's logic outlasted its timer at ${pc:04X}, {len(over)} times"
    room = {}
    for pc, left in pr.run.m.timer_headroom:
        room[pc] = min(room.get(pc, left), left)
    return kind, variation, seed, pr.frames, pr.bad, pr.seen, room


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--mutate")
    a = ap.parse_args()
    jobs = []
    for v in range(m.GAMES):
        for kind in ("pilot", "pilot A", "rough", "eagles", "dusk", "sinker"):
            jobs.append((a.rom, a.sym, kind, v, 0, a.quick, a.mutate))
        for s in range(2 if a.quick else 4):
            jobs.append((a.rom, a.sym, "random", v, 100 * v + s, a.quick, a.mutate))
            jobs.append((a.rom, a.sym, "hugger", v, 200 + 100 * v + s, a.quick, a.mutate))
    with mp.Pool(os.cpu_count() or 1) as pool:
        results = pool.map(play, jobs)
    total = {}
    frames = 0
    fails = 0
    room = {}
    sym = symbols(a.sym)
    for kind, v, seed, n, bad, seen, r in results:
        for pc, left in r.items():
            room[pc] = min(room.get(pc, left), left)
        frames += n
        for k, c in seen.items():
            total[k] = total.get(k, 0) + c
        if bad:
            fails += 1
            print(f"  FAIL  gate 8: {kind}, game {v + 1}, seed {seed}: {bad}")
    print(f"  {'ok  ' if not fails else 'FAIL'}  gate 8: the ROM and the model agree on every byte, "
          f"{frames:,} frames in {len(results)} runs")
    print("        made happen: " + ", ".join(f"{k} {c}" for k, c in total.items()))
    names = {sym_pc: n for n, sym_pc in symbols(a.sym).items()}
    near = lambda pc: max((p for p in names if p <= pc), default=pc)
    print("        the tightest frame left: " + ", ".join(
        f"{left / 76:.1f} lines before {names.get(near(pc), '?')}" for pc, left in sorted(room.items())))
    missing = [k for k, c in total.items() if c == 0 and not (a.quick and k in ("tops", "marks of 4"))]
    if missing:
        print("  FAIL  gate 8: never happened: " + ", ".join(missing))
    sys.exit(1 if fails or missing else 0)


if __name__ == "__main__":
    main()
