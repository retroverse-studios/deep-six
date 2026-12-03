#!/usr/bin/env python3
"""Gate 7: every game's line can be ridden, on the model.

    python3 tools/prove_track.py [--games 1,2,3,4] [--route build/routes] [--walk]

Speed depends on distance alone, so on any frame every way of playing has
the cart at the same place. The proof plays the model's own Game.frame() a
frame at a time, with the collision latches as touch() says the picture
sets them, and keeps every different state the cart can be in after each
input worth trying (see inputs()). For each game it shows:

  1. The line can be ridden to daylight. One way through is kept, as a list
     of inputs, for tools/ride_route.py and gate 8.
  2. From every lane the cart can be riding in as its middle enters a
     segment, not already over a hole, at the speed it has there, and with
     the cart nudged to every pixel of its window and the stick let
     go, some way of playing survives the next eight
     segments, or to daylight. A lane the cart reaches only by riding past
     the junction before a barricade is doomed, as the spec means it to
     be, and is counted apart.
  3. The most junctions any run can pass is 64 or fewer: the ghost records
     64. This counts every lane path the junctions allow, timing aside, so
     it is an upper bound whatever the nudge does.
  4. No barricade can be reached without a junction before it. Every
     barricade has a junction in its lane before it, with nothing between,
     and no slide from another lane arrives in the lane after that
     junction's ramp point and before the barricade's far end.
  5. The kernel can draw it: a lane's object has left the screen before the
     next one in that lane takes its slot.

With --walk it also walks 65,535 segments of the LFSR's period, made
without the teaching opening and at top speed, as section 5 of the spec
asks. A cart is put riding in each lane as its middle enters each segment,
unless that place is inside an object, and some way of playing must
survive the next eight segments there too, outside the stretches between a
junction and its barricade.

Exit status 0 when every game passes.
"""
import argparse
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402

AHEAD = 8


def inputs(g):
    """The inputs worth trying on this frame. Down is held while a beam in
    the cart's lane is near. Up is tried only while a hole in the lane is
    within a jump ahead or under the wheels, and fire only on the frame the
    cart's middle crosses a junction's ramp point. A way through found with
    these is a way through, so the proof is sound, and the states stay few."""
    px, k, x = g.px + g.nudP, g.slotK[g.lane], g.slotX[g.lane]     # the cart's back on the track
    riding = g.slide == 0 and g.air == 0
    down = riding and k == m.BEAM and x - px < 48 and px < x + 26
    out = [(False, down, False)]
    if riding and not g.inPrev & 0x40 and k in m.HOLES and px < x + m.HOLE[k][1] \
            and g.edge() - px <= m.JUMP_PX + 16:
        out.append((True, down, False))
    if riding and not g.inPrev & 0x80 and k in (m.JUP, m.JDOWN):
        new_mid = (((px << 8 | g.posF) + 2 * g.speed) >> 8) + m.MID + 1     # the next two frames, the drift aside
        if px + m.MID < x + m.RAMP <= new_mid:
            out.append((False, down, True))
    return out


def search(start, until_px, keep_path=False):
    """Every state reachable from start until the cart's back reaches
    until_px. -> (states alive at the end, the most junctions, a path or
    None, the alive states on each frame a segment starts under the middle)."""
    states = {start.key(): (start, None)}
    most = start.junctions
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
                key = n.key()
                old = nxt.get(key)
                if old is None or n.junctions > old[0].junctions:
                    nxt[key] = (n, (k, inp) if keep_path else None)
                most = max(most, n.junctions)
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
    return states, most, path, at_segment


NUDGES = range(0, m.NUDGE_RANGE + 1)


def most_junctions(line):
    """An upper bound on the junctions a run can pass: every lane path the
    junctions allow, timing aside. -> the most."""
    best, most = {m.START_LANE: 0}, 0
    for seg in line:
        nxt = {}
        for ln, c in best.items():
            k = seg[ln]
            if k in (m.JUP, m.JDOWN):
                c += 1
                to = ln - 1 if k == m.JUP else ln + 1
                nxt[to] = max(nxt.get(to, -1), c)
            if k != m.BARRICADE:
                nxt[ln] = max(nxt.get(ln, -1), c)
            most = max(most, c)
        best = nxt
    return most


def doomed_at(line, ln, back):
    """Is a cart in lane ln with its back here past the ramp of a junction
    whose lane ends at a barricade ahead, so that nothing can save it?"""
    for b in range(max(0, back // m.SEG), min(len(line), back // m.SEG + 9)):
        if line[b][ln] == m.BARRICADE:
            j = next(s for s in range(b - 1, -1, -1) if line[s][ln] in (m.JUP, m.JDOWN))
            if back >= j * m.SEG:
                return True
    return False


def doomed_lanes(line):
    """(segment, lane) pairs between a junction's ramp point and its barricade."""
    out = set()
    for b, seg in enumerate(line):
        for ln, k in enumerate(seg):
            if k == m.BARRICADE:
                j = next(s for s in range(b - 1, -1, -1) if line[s][ln] in (m.JUP, m.JDOWN))
                out |= {(s, ln) for s in range(j + 1, b + 1)}
    return out


def barricade_check(line):
    """-> list of faults: a barricade reachable without its junction."""
    faults = []
    for b, seg in enumerate(line):
        for ln, k in enumerate(seg):
            if k != m.BARRICADE:
                continue
            j = next((s for s in range(b - 1, -1, -1) if line[s][ln] != m.PLAIN), None)
            if j is None or line[j][ln] not in (m.JUP, m.JDOWN):
                faults.append(f"the barricade at segment {b}, lane {ln}, has no junction before it")
                continue
            for t in range(max(0, j - 3), b + 1):       # a slide from further back arrives before the junction
                for other in range(m.LANES):
                    kt = line[t][other]
                    if kt not in (m.JUP, m.JDOWN) or other == ln or (other - 1 if kt == m.JUP else other + 1) != ln:
                        continue
                    pos = (t * m.SEG + m.RAMP - m.MID) * 256    # the slide starts where the middle crosses the ramp
                    for _ in range(m.LANE_CHANGE):
                        pos += m.speed_at(pos >> 8)
                    arrive = (pos >> 8) + m.MID
                    if j * m.SEG + m.RAMP - 8 < arrive < b * m.SEG + m.OFF[m.BARRICADE] + 17 + m.MID:
                        faults.append(f"a slide from lane {other} at segment {t} arrives in lane {ln} at pixel "
                                      f"{arrive}, after the junction at {j} and before the barricade at {b}")
    return faults


def shown_until(s, k):
    """The last position of the cart's back at which the object at segment s is drawn."""
    x0 = s * m.SEG + m.OFF[k]
    return x0 + 47 if k in m.HOLES else x0 + (1 if m.NUS[k] else 0) + 16


def on_screen(line):
    """-> faults: an object still drawn when the next one in its lane takes the slot."""
    faults = []
    for ln in range(m.LANES):
        objs = [(s, seg[ln]) for s, seg in enumerate(line) if seg[ln] != m.PLAIN]
        for (s0, k0), (s1, _) in zip(objs, objs[1:]):
            if shown_until(s0, k0) >= s1 * m.SEG - 111:
                faults.append(f"lane {ln}: segments {s0} and {s1}")
    return faults


def slipped_check(line):
    """-> faults: a slipped rail without a pit above it, or an upper-lane pit without its piece."""
    faults = []
    for s, seg in enumerate(line):
        for ln, k in enumerate(seg):
            if k == m.BEAM and (ln == 0 or seg[ln - 1] not in m.HOLES):
                faults.append(f"segment {s}, lane {ln}: slipped rail without pit above")
            if k in m.HOLES and ln < m.LANES - 1 and seg[ln + 1] != m.BEAM:
                faults.append(f"segment {s}, lane {ln}: pit without slipped rail below")
    return faults


def start_run(game):
    g = m.Game(game - 1)
    g.new_run(m.PLAY)
    return g


def prove(game, route_dir=None):
    line = m.make_line(m.SEEDS[game - 1])
    end_px = len(line) * m.SEG
    out = []
    states, most, path, at_segment = search(start_run(game), end_px + m.SEG, keep_path=True)
    rode = any(g.gState == m.OVER for g, _ in states.values())
    out.append((rode, "the line can be ridden to daylight" + (f", in {len(path)} frames, {len(path) / 60:.1f} seconds"
                                                              if path else "")))
    most = most_junctions(line)
    out.append((most <= 64, f"the most junctions a run can pass is {most} at the most, of the 64 the ghost records"))
    if route_dir and path:
        os.makedirs(route_dir, exist_ok=True)
        with open(os.path.join(route_dir, f"game{game}.txt"), "w") as f:
            f.write("".join("U" if u else "D" if d else "F" if fi else "." for u, d, fi in path) + "\n")
    checked = fails = by_design = inside = 0
    first_fail = ""
    for s in range(len(line)):
        lanes = {}
        for g in at_segment.get(s, []):
            if g.slide == 0 and g.air == 0 and g.grace == 0:    # riding, and not already over a hole
                best = lanes.get(g.lane)
                if best is None or (g.wait, g.grace, g.fireMem, g.upMem, g.pose) < \
                        (best.wait, best.grace, best.fireMem, best.upMem, best.pose):
                    lanes[g.lane] = g
        for ln, g0 in sorted(lanes.items()):
            for k in NUDGES:                            # every place in the nudge's window, the stick let go
                g = g0.copy()
                g.nudP, g.nudF, g.nvel = k, 0, 0
                g.prepare()
                if doomed_at(line, ln, g.px + k):
                    by_design += 1
                    continue
                if k and g.touch() & 0x40 and g.slotK[ln] in (m.GAP, m.GAP2, m.BEAM, m.BARRICADE):
                    inside += 1                         # inside an object: not a place the cart can be riding
                    continue
                checked += 1
                alive, _, _, _ = search(g, (s + AHEAD) * m.SEG)
                if not alive:
                    fails += 1
                    if not first_fail:
                        first_fail = f"; the first is lane {ln} at segment {s}, nudged {k}"
    out.append((fails == 0, f"from every lane the cart can be in as it enters a segment, at every pixel of "
                            f"the nudge's {m.NUDGE_RANGE}, {checked:,} places in all, something survives the next "
                            f"{AHEAD} segments: {fails} do not{first_fail}. {by_design:,} more lie between a junction "
                            f"and its barricade, and {inside:,} inside an object"))
    faults = barricade_check(line)
    nb = sum(seg.count(m.BARRICADE) for seg in line)
    out.append((not faults, f"none of the {nb} barricades can be reached without the junction before it"
                + (": " + "; ".join(faults[:3]) if faults else "")))
    crowd = on_screen(line)
    out.append((not crowd, "every lane's object is off the screen before the next takes its slot"
                + (": " + "; ".join(crowd[:3]) if crowd else "")))
    slipped = slipped_check(line)
    np = sum(seg.count(m.BEAM) for seg in line)
    out.append((not slipped, f"all {np} slipped rails sit under a pit, and every upper-lane pit drops one"
                + (": " + "; ".join(slipped[:3]) if slipped else "")))
    return game, out, all(r for r, _ in out)


# ---- the long walk ----
WALK = 65535
W = {}


def walk_init(seed):
    gen = m.Gen(seed)
    line, snaps = [], []
    for _ in range(WALK):
        snaps.append(gen.copy())
        line.append(gen.next(cap=False, n=WALK))
    W.update(line=line, snaps=snaps, doomed=doomed_lanes(line))


def walk_start(s, ln):
    """A cart riding in lane ln with its middle just into segment s, at top
    speed, with the generator and the slots as they would be."""
    line = W["line"]
    g = m.Game(0)
    g.px, g.posF, g.speed, g.lane, g.dest, g.gState = s * m.SEG - m.MID + 1, 0, m.SPEED_TOP, ln, ln, m.PLAY
    upto = (g.px + 111) // m.SEG + 1
    g.gen = W["snaps"][upto].copy()
    g.gen.seg = upto
    for lane in range(m.LANES):
        last = next((t for t in range(upto - 1, -1, -1) if line[t][lane] != m.PLAIN), None)
        g.slotK[lane], g.slotX[lane] = (line[last][lane], last * m.SEG) if last is not None else (m.PLAIN, 0)
    g.prepare()
    return g


class WalkGame(m.Game):
    __slots__ = ()

    def generate(self):
        if self.gen.seg * m.SEG <= self.px + 111:
            s = self.gen.seg
            kinds = W["line"][s]
            self.gen.seg += 1
            for ln in range(m.LANES):
                if kinds[ln] != m.PLAIN:
                    self.slotK[ln], self.slotX[ln] = kinds[ln], s * m.SEG


def walk_chunk(args):
    a, b = args
    line, doomed = W["line"], W["doomed"]
    checked = fails = skipped = 0
    first = None
    for s in range(a, b):
        for ln in range(m.LANES):
            if (s, ln) in doomed:
                skipped += 1
                continue
            g = walk_start(s, ln)
            g.__class__ = WalkGame
            if g.touch() & 0x40 and g.slotK[ln] not in (m.PLAIN, m.LANTERN, m.GEM, m.JUP, m.JDOWN):
                skipped += 1                            # inside an object
                continue
            alive, _, _, _ = search(g, (s + AHEAD) * m.SEG)
            checked += 1
            if not alive:
                fails += 1
                first = first or (s, ln)
    return checked, fails, skipped, first


def walk(seed):
    chunks = [(a, min(WALK - AHEAD - 8, a + 1024)) for a in range(8, WALK - AHEAD - 8, 1024)]
    with mp.Pool(initializer=walk_init, initargs=(seed,)) as pool:
        res = pool.map(walk_chunk, chunks)
    checked, fails, skipped = (sum(r[i] for r in res) for i in range(3))
    first = next((r[3] for r in res if r[3]), None)
    line = m.make_line(seed, WALK, cap=False)
    return checked, fails, skipped, first, m.counts(line), barricade_check(line) + on_screen(line) + slipped_check(line)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--games", default="1,2,3,4")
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
        print(f"{WALK:,} segments from seed ${m.SEEDS[0]:04X} with no teaching opening, at top speed:")
        print(f"  {'ok  ' if ok else 'FAIL'}  from every lane at every segment, {checked:,} places, something survives "
              f"the next {AHEAD} segments: {fails} do not" + (f", the first lane {first[1]} at segment {first[0]}"
                                                               if first else "")
              + f". {skipped:,} places are inside an object or between a junction and its barricade. "
              f"{n[m.BARRICADE]:,} barricades, none reachable without its junction, and every object off the "
              f"screen before the next in its lane" + (f": {faults[:2]}" if faults else ""))
        bad += not ok
    print(f"gate 7: {'all pass' if not bad else str(bad) + ' FAILED'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
