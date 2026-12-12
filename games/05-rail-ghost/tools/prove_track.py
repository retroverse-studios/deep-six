#!/usr/bin/env python3
"""Gate 7: every game's line can be ridden, on the model.

    python3 tools/prove_track.py [--games 1,2,3] [--route build/routes] [--walk]

Speed depends on distance alone, so on any frame every way of playing has
the cart at the same place. The proof plays the model's own Game.frame() a
frame at a time, with the collision latches as touch() says the picture
sets them, and keeps every different state the cart can be in after each
input worth trying (see inputs()). Bats fly, so where a bat is is part of
the state. For each game it shows:

  1. The line can be ridden to daylight. One way through is kept, as a list
     of inputs, for tools/ride_route.py and gate 8.
  2. From every place the cart can be riding as its middle enters a
     segment, not already over a hole, at the speed it has there, with the
     cart nudged to every pixel of its window and the stick let go, some
     way of playing survives the next eight segments, or to daylight: every
     pit can be jumped, every low hazard ducked and every bat jumped or
     ducked in time. Places with a low bat already within TOO_LATE pixels
     of the cart's back are counted apart: its jump was due before.
  3. The kernel can draw it: the object has left the screen before the
     next one takes the track's slot.
  4. Whether a run can ride out with its lamp never out and no wick used,
     and the most flames a run reaching daylight can take.

The ghost is part of every state, so every way kept outruns it. Of two
states the same but for the lamp and the ghost, the search keeps the one
with the ghost further back, then the one with more fuel: more of either
is never worse. It reports how near the ghost comes on the way through.

With --walk it also walks 65,535 segments of the LFSR's period, made with
game 3's shares of fuel and bats, without the teaching opening and at top
speed, as section 5 of the spec asks. A cart is put riding as its middle
enters each segment, unless that place is inside an object, and some way of
playing must survive the next eight segments there too.

Exit status 0 when every game passes.
"""
import argparse
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402

AHEAD = 8
GHOST_NEAR = 2          # pixels from the ghost that count as in it: backed that near, the run is over
TOO_LATE = 40           # a low bat this near the cart's back cannot be jumped: the jump was due before


def inputs(g):
    """The inputs worth trying on this frame. Down is held while a dip or
    high bats are near. Up is tried only while a pit is within a jump ahead
    or under the wheels, a flame is near enough to jump for, or low bats
    are coming. A way through found with these is a way through, so the
    proof is sound, and the states stay few."""
    px = g.px + g.nudP                                    # the cart's back on the track
    k, x = g.slotK[m.AIR], g.slotX[m.AIR]
    pk, pit = g.slotK[m.PIT], g.slotX[m.PIT]
    riding = g.air == 0
    near = -64 < x - px < 96
    downs = [False]
    if riding and (k == m.LOW and x - px < 48 and px < x + 40 or k == m.BATH and near):
        downs = [True, False] if pk in m.HOLES and abs(pit - x) < 3 * m.SEG else [True]
    out = [(False, d, False) for d in downs]
    if riding and not g.inPrev & 0x40 and (pk in m.HOLES and px < pit + m.HOLE[pk][1]
                                           and g.edge() - px <= m.JUMP_PX + 16
                                           or k == m.GEM and -16 <= x + m.OFF[m.GEM] - px <= m.JUMP_PX + 32
                                           or k == m.BATL and near):
        out.append((True, False, False))
    return out


def better(a, b):
    return (a.ghostD, a.ghostF, a.fuel, a.wicks) > (b.ghostD, b.ghostF, b.fuel, b.wicks)


def search(start, until_px, keep_path=False):
    """Every state reachable from start until the cart's back reaches
    until_px. -> (states alive at the end, a path or None, the alive states
    on each frame a segment starts under the middle)."""
    states = {start.key(): (start, None)}
    history = []
    at_segment = {}
    while states:
        any_g = next(iter(states.values()))[0]
        if any_g.px >= until_px or any_g.gState == m.OVER:
            break
        mid_seg = (any_g.px + m.MID) // m.SEG
        nxt = {}
        for k, (g, _) in states.items():
            hit = g.touch()
            for inp in inputs(g):
                n = g.copy()
                n.frame(hit, *inp)
                if n.gState == m.CRASH:
                    continue
                key = n.key()                           # of two the same but for the lamp and the
                old = nxt.get(key)                      # ghost, keep the one with the ghost further
                if old is None or better(n, old[0]):    # back, and then the more fuel
                    nxt[key] = (n, (k, inp) if keep_path else None)
        if keep_path:
            history.append({k: v[1] for k, v in nxt.items()})
        states = nxt
        if states:
            g0 = next(iter(states.values()))[0]
            s_new = (g0.px + m.MID) // m.SEG
            if s_new != mid_seg:
                at_segment[s_new] = [g for g, _ in states.values()]
    path = None
    if keep_path and states:
        k = next(iter(states))
        path = []
        for frame in reversed(history):
            back = frame[k]
            if back is None:
                break
            k, inp = back
            path.append(inp)
        path.reverse()
    return states, path, at_segment


NUDGES = range(0, m.NUDGE_RANGE + 1)


def shown_until(s, k, c):
    """The last position of the cart's back at which the object at segment s
    is drawn, if it did not fly: bats fly toward the cart, so go sooner."""
    x0 = s * m.SEG + m.OFF[k]
    if k in m.HOLES:
        return x0 + 47
    return x0 + (1 if m.NUS[k] == 7 else 0) + 16


def on_screen(line):
    """line: (kind, company) a segment. -> faults: an object still drawn
    when the next one takes its slot, the pit's or the air's."""
    out = []
    for holes in (True, False):
        objs = [(s, k, c) for s, (k, c) in enumerate(line) if k != m.PLAIN and (k in m.HOLES) == holes]
        out += [f"segments {s0} and {s1}" for (s0, k0, c0), (s1, _, _) in zip(objs, objs[1:])
                if shown_until(s0, k0, c0) >= s1 * m.SEG - 111]
    return out


def start_run(game):
    g = m.Game(game - 1)
    g.new_run(m.PLAY)
    return g


def too_late(g):
    """A low bat less than TOO_LATE pixels in front of the cart's back: the
    cart is on its front, and only a jump made before this could clear it."""
    return g.slotK[m.AIR] == m.BATL and g.slotX[m.AIR] + m.OFF[m.BATL] - (g.px + g.nudP) < TOO_LATE


def inside_object(g):
    """The cart is on a pit or in a dip or a bat: not a place it can be riding."""
    t = g.touch()
    return bool(t & 0x40 and g.slotK[m.PIT] in m.HOLES or t & 0x20 and g.slotK[m.AIR] in m.DEADLY)


def survives_from(line, at_segment, s_range, end):
    """Part 2 for the segments in s_range. -> (checked, fails, inside, late, first fail)."""
    checked = fails = inside = late = 0
    first = ""
    for s in s_range:
        best = None
        for g in at_segment.get(s, []):
            if g.air == 0 and g.grace == 0:             # riding, and not already over a hole
                if best is None or (g.wait, g.upMem, g.pose) < (best.wait, best.upMem, best.pose):
                    best = g
        if best is None:
            continue
        for k in NUDGES:                                # every place in the nudge's window, the stick let go
            g = best.copy()
            g.nudP, g.nudF, g.nvel = k, 0, 0
            g.prepare()
            if g.ghost_gap() + k <= m.NUDGE_REST + GHOST_NEAR:  # in the ghost, or so near it that the next
                inside += 1                             # frame is: not a place the cart can be riding
                continue
            if inside_object(g):
                inside += 1                             # inside an object: not a place the cart can be riding
                continue
            if too_late(g):
                late += 1
                continue
            checked += 1
            alive, _, _ = search(g, min(end, (s + AHEAD) * m.SEG))
            if not alive:
                fails += 1
                first = first or f"; the first at segment {s}, nudged {k}"
    return checked, fails, inside, late, first


def prove(game, route_dir=None):
    line = m.line2_of(game)
    end_px = len(line) * m.SEG
    out = []
    states, path, at_segment = search(start_run(game), end_px + m.SEG, keep_path=True)
    rode = any(g.gState == m.OVER for g, _ in states.values())
    out.append((rode, "the line can be ridden to daylight" + (f", in {len(path)} frames, {len(path) / 60:.1f} seconds"
                                                              if path else "")))
    if path:                                            # the ghost along the way through
        g, least, took = start_run(game), m.GHOST_START, 0
        for inp in path:
            f0, w0 = g.fuel, g.wicks
            g.frame(g.touch(), *inp)
            least, took = min(least, g.ghostD), took + (g.fuel > f0 + 1 and g.wicks == w0)
        out.append((True, f"the way through takes {took} flames and keeps the ghost {least} pixels back at the "
                          f"nearest"))
    if route_dir and path:
        os.makedirs(route_dir, exist_ok=True)
        with open(os.path.join(route_dir, f"game{game}.txt"), "w") as f:
            f.write("".join("U" if u else "D" if d else "." for u, d, _ in path) + "\n")
    checked, fails, inside, late, first = survives_from(line, at_segment, range(len(line)), end_px + m.SEG)
    out.append((fails == 0, f"from every place the cart can be riding as it enters a segment, at every pixel "
                            f"of the nudge's {m.NUDGE_RANGE}, {checked:,} places in all, something survives the "
                            f"next {AHEAD} segments: {fails} do not{first}. {inside:,} more lie on a pit or in a "
                            f"dip or a bat, "
                            f"and {late:,} with a low bat less than {TOO_LATE} pixels ahead, too late to jump"))
    crowd = on_screen(line)
    out.append((not crowd, "each object is off the screen before the next takes its slot"
                + (": " + "; ".join(crowd[:3]) if crowd else "")))
    lit, flames = lit_all_the_way(game)
    n = m.counts([k for k, _ in line])
    out.append((True, f"a run can ride out with its lamp never out and no wick used: "
                      f"{'yes' if lit else 'no'}; the line has {n[m.GEM]} flames and a surviving run can take "
                      f"{flames} of them"))
    return game, out, all(r for r, _ in out)


def lit_all_the_way(game):
    """Can a run reach daylight with its lamp never out and no spare wick
    used? Every state the cart can be in is kept with the most fuel it can
    have there, apart from whether the lamp has gone out on the way: more
    fuel is never worse. -> (yes or no, the most flames a run reaching
    daylight can take)."""
    start = start_run(game)
    w0 = start.wicks
    states = {(start.key(), True): (start, 0)}
    while states:
        g0 = next(iter(states.values()))[0]
        if g0.gState == m.OVER:
            break
        nxt = {}
        for (k, lit), (g, took) in states.items():
            hit = g.touch()
            for inp in inputs(g):
                n = g.copy()
                n.frame(hit, *inp)
                if n.gState == m.CRASH:
                    continue
                t = took + (n.fuel > g.fuel + 1 and n.wicks == g.wicks)   # a flame, not a wick
                l2 = lit and n.fuel > 0 and n.wicks == w0
                key = (n.key(), l2)
                old = nxt.get(key)
                if old is None or (n.fuel, t) > (old[0].fuel, old[1]):
                    nxt[key] = (n, t)
        states = nxt
    done = [(lit, t) for (k, lit), (g, t) in states.items() if g.gState == m.OVER]
    return any(lit for lit, _ in done), max((t for _, t in done), default=0)


# ---- the long walk ----
WALK = 65535
WALK_GAME = 2                           # game 3's shares and bat speed
W = {}


def walk_init(seed):
    gen = m.Gen(seed, m.FUEL_KEEP[WALK_GAME], m.BAT_KEEP[WALK_GAME])
    line, snaps = [], []
    for _ in range(WALK):
        snaps.append(gen.copy())
        line.append(gen.next(cap=False, n=WALK))
    W.update(line=line, snaps=snaps)


class WalkGame(m.Game):
    __slots__ = ()

    def generate(self):
        if self.gen.seg * m.SEG <= self.px + 111:
            s = self.gen.seg
            k, c = W["line"][s]
            self.gen.seg += 1
            self.take(s, k, c)


def walk_start(s):
    """A cart riding with its middle just into segment s, at top speed, with
    the generator and the slots as they would be. Bats are put where they
    would have flown to, at top speed, from the right of the screen."""
    line = W["line"]
    g = m.Game(WALK_GAME)
    g.px, g.posF, g.speed, g.gState = s * m.SEG - m.MID + 1, 0, m.SPEED_TOP, m.PLAY
    upto = (g.px + 111) // m.SEG + 1
    g.gen = W["snaps"][upto].copy()
    g.gen.seg = upto
    for holes in (True, False):
        last = next((t for t in range(upto - 1, -1, -1)
                     if line[t][0] != m.PLAIN and (line[t][0] in m.HOLES) == holes), None)
        if last is not None:
            g.take(last, *line[last])
    if g.slotK[m.AIR] in m.BATS:                        # it took the slot when its segment reached the right
        frames = 0
        px = g.slotX[m.AIR] - 111
        while px < g.px:
            px += m.SPEED_TOP >> 8
            frames += 1
        g.slotX[m.AIR] -= frames * m.BAT_SPEED[WALK_GAME]
        if g.slotX[m.AIR] + 64 < g.px:
            g.slotK[m.AIR] = m.PLAIN
    g.__class__ = WalkGame
    g.prepare()
    return g


def walk_chunk(args):
    a, b = args
    checked = fails = skipped = 0
    first = None
    for s in range(a, b):
        g = walk_start(s)
        if inside_object(g) or too_late(g):
            skipped += 1                                # inside an object, or too late for a low bat
            continue
        alive, _, _ = search(g, (s + AHEAD) * m.SEG)
        checked += 1
        if not alive:
            fails += 1
            first = first if first is not None else s
    return checked, fails, skipped, first


def walk(seed):
    chunks = [(a, min(WALK - AHEAD - 8, a + 1024)) for a in range(8, WALK - AHEAD - 8, 1024)]
    with mp.Pool(initializer=walk_init, initargs=(seed,)) as pool:
        res = pool.map(walk_chunk, chunks)
    checked, fails, skipped = (sum(r[i] for r in res) for i in range(3))
    first = next((r[3] for r in res if r[3] is not None), None)
    line = m.make_line2(seed, WALK, cap=False, keep=m.FUEL_KEEP[WALK_GAME], bats=m.BAT_KEEP[WALK_GAME])
    return checked, fails, skipped, first, m.counts([k for k, _ in line]), on_screen(line)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--games", default="1,2,3")
    ap.add_argument("--route", help="a folder for each game's way through, as inputs")
    ap.add_argument("--walk", action="store_true", help="also walk the LFSR's period")
    args = ap.parse_args()
    games = [int(g) for g in args.games.split(",")]
    with mp.Pool(len(games)) as pool:
        results = pool.starmap(prove, [(g, args.route) for g in games])
    bad = 0
    for game, out, ok in sorted(results):
        print(f"game {game}, seed ${m.SEEDS[game - 1]:04X}:")
        for r, text in out:
            print(f"  {'ok  ' if r else 'FAIL'}  {text}")
        bad += not ok
    if args.walk:
        checked, fails, skipped, first, n, faults = walk(m.SEEDS[0])
        ok = not fails and not faults
        print(f"{WALK:,} segments from seed ${m.SEEDS[0]:04X}, game 3's shares, no teaching opening, top speed:")
        print(f"  {'ok  ' if ok else 'FAIL'}  at every segment, {checked:,} places, something survives the next "
              f"{AHEAD} segments: {fails} do not" + (f", the first at segment {first}" if first is not None else "")
              + f"; {skipped:,} inside an object; " + ", ".join(f"{m.NAMES[k]} {n[k]}" for k in
                                                               (m.GAP, m.GAP2, m.LOW, m.BATL, m.BATH, m.GEM))
              + ("; " + "; ".join(faults[:3]) if faults else ""))
        bad += not ok
    print("gate 7: " + ("all pass" if not bad else f"{bad} FAILED"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
