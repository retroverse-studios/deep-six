#!/usr/bin/env python3
"""Gate 7: every game's line can be ridden, on the model.

    python3 tools/prove_track.py [--games 1,2,3,4] [--route build/routes]

Speed depends on distance alone, so on any frame every way of playing has
the cart at the same place. The proof plays the model's own step() a frame
at a time and keeps every different state the cart can be in, after each
of the inputs worth trying on that frame (see inputs()). For each game it
shows:

  1. The line can be ridden to daylight. One way through is kept, as a list
     of inputs, for tools/ride_route.py and gate 8.
  2. From every lane the cart can be in as its middle enters a segment, at
     the speed it has there, some way of playing survives the next eight
     segments, or to daylight. A lane the cart reaches only by riding past
     the junction before a barricade is doomed, as the spec means it to
     be, and is counted apart.
  3. The most junctions any run can pass is 64 or fewer: the ghost records
     64.
  4. No barricade can be reached without a junction before it. Every
     barricade has a junction in its lane before it, with nothing between,
     and no slide from another lane arrives in the lane after that
     junction's ramp point and before the barricade's far end.
  5. The kernel can draw it: in no lane do two objects need the screen at
     once, under the edge rule in tools/railghost_model.py.

With --walk it also walks the LFSR's whole period, 65,535 segments made
without the teaching opening and at top speed, as section 5 of the spec
asks. A cart is put riding in each lane as its middle enters each segment,
unless that place is inside an object, and some way of playing must
survive the next eight segments there too, outside the stretches between a
junction and its barricade. This shows the rules make a line that can be
ridden from any seed, not only the four chosen.

Exit status 0 when every game passes.
"""
import argparse
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402

AHEAD = 8


def inputs(line, c):
    """The inputs worth trying on this frame. Down is held while a beam is
    within a segment ahead in the cart's lane. Up is tried only while a
    hole is within a jump ahead, and fire only on the frame the cart's
    middle crosses a junction's ramp point. A way through found with these
    is a way through, so the proof is sound, and the states stay few."""
    px = c.pos >> 8
    mid = px + m.MID
    v = m.speed(px)
    riding = c.slide == 0 and c.air == 0
    down = riding and m.overlaps(line, c.lane, m.BEAM, px, px + m.CART + m.SEG)
    out = [(False, down, False)]
    if riding and not c.wait and not c.up_was:
        h = m.next_hole(line, c.lane, mid)
        if h and h[0] - mid <= m.JUMP_PX + 2 * (v >> 8) + 2:
            out.append((True, down, False))
    if riding and not c.fire_was:
        new_mid = ((c.pos + v) >> 8) + m.MID
        for seg in range(mid // m.SEG, new_mid // m.SEG + 1):
            if seg < len(line) and line[seg][c.lane] in (m.JUP, m.JDOWN) and mid < seg * m.SEG + m.RAMP <= new_mid:
                out.append((False, down, True))
    return out


def search(line, start, until_px, keep_path=False):
    """Every state reachable from start until the cart's back reaches until_px.
    -> (states alive at the end, the most junctions, a path or None, the
    frames, and the alive states on each frame a segment starts)."""
    states = {start.key(): (start, None)}
    most = start.junctions
    history = []
    at_segment = {}
    while states:
        any_cart = next(iter(states.values()))[0]
        px = any_cart.pos >> 8
        if px >= until_px or any_cart.over == "daylight":
            break
        nxt = {}
        for k, (c, back) in states.items():
            for inp in inputs(line, c):
                n = m.step(line, c, *inp)
                if n.over and n.over != "daylight":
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
            c0 = next(iter(states.values()))[0]
            s_old, s_new = (px + m.MID) // m.SEG, ((c0.pos >> 8) + m.MID) // m.SEG
            if s_new != s_old:
                at_segment[s_new] = [c for c, _ in states.values()]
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
            for t in range(max(0, j - 3), b + 1):         # a slide from further back arrives before the junction
                for other in range(m.LANES):
                    kt = line[t][other]
                    if kt not in (m.JUP, m.JDOWN) or other == ln:
                        continue
                    if (other - 1 if kt == m.JUP else other + 1) != ln:
                        continue
                    ramp = t * m.SEG + m.RAMP           # the slide starts where the middle crosses it
                    pos = (ramp - m.MID) * 256
                    for _ in range(m.LANE_CHANGE):
                        pos += m.speed(pos >> 8)
                    arrive = (pos >> 8) + m.MID
                    if j * m.SEG + m.RAMP - 8 < arrive < b * m.SEG + m.SPAN[m.BARRICADE][1] + m.MID:
                        faults.append(f"a slide from lane {other} at segment {t} arrives in lane {ln} at pixel "
                                      f"{arrive}, after the junction at {j} and before the barricade at {b}")
    return faults


def on_screen(line):
    """-> faults: two objects in a lane that the kernel would have to draw at
    once. An object needs the screen while the cart's back is in a range:
    a gap's picture from x 143 down to -15, a coloured object only while it
    is wholly between x 16 and 143."""
    faults = []
    for ln in range(m.LANES):
        spans = []
        for s, seg in enumerate(line):
            k = seg[ln]
            if k == m.PLAIN:
                continue
            if k in m.HOLES:
                a, b = s * m.SEG - 111, s * m.SEG + 47
            else:
                x0, x1 = m.SPAN[k]
                a, b = s * m.SEG + x1 + 32 - 144, s * m.SEG + x0 + 16
            spans.append((a, b, s))
        for (a0, b0, s0), (a1, b1, s1) in zip(spans, spans[1:]):
            if a1 <= b0:
                faults.append(f"lane {ln}: segments {s0} and {s1}")
    return faults


def prove(game, route_dir=None):
    line = m.make_line(m.SEEDS[game - 1])
    end_px = len(line) * m.SEG
    out = []
    ok = True
    # 1 and 3: the whole line, from the start
    states, most, path, at_segment = search(line, m.Cart(), end_px + m.SEG, keep_path=True)
    rode = any(c.over == "daylight" for c, _ in states.values())
    out.append((rode, f"the line can be ridden to daylight" + (f", in {len(path)} frames, {len(path) / 60:.1f} seconds"
                                                               if path else "")))
    out.append((most <= 64, f"the most junctions a run can pass is {most}, of the 64 the ghost records"))
    if route_dir and path:
        os.makedirs(route_dir, exist_ok=True)
        with open(os.path.join(route_dir, f"game{game}.txt"), "w") as f:
            f.write("".join("U" if u else "D" if d else "F" if fi else "." for u, d, fi in path) + "\n")
    # 2: from every lane the cart can be in, eight segments
    doomed = doomed_lanes(line)
    checked = fails = by_design = 0
    first_fail = ""
    for s in range(len(line)):
        lanes = {}
        for c in at_segment.get(s, []):
            if c.slide == 0 and c.air == 0:
                best = lanes.get(c.lane)
                if best is None or (c.wait, c.fire_mem, c.duck) < (best.wait, best.fire_mem, best.duck):
                    lanes[c.lane] = c
        for ln, c in sorted(lanes.items()):
            if (s, ln) in doomed:
                by_design += 1
                continue
            checked += 1
            alive, _, _, _ = search(line, c, (s + AHEAD) * m.SEG)
            if not alive:
                fails += 1
                if not first_fail:
                    first_fail = f"; the first is lane {ln} at segment {s}"
    out.append((fails == 0, f"from every lane the cart can be in as it enters a segment, {checked} in all, "
                            f"something survives the next {AHEAD} segments: {fails} do not{first_fail}. "
                            f"{by_design} more lie between a junction and its barricade"))
    # 4
    faults = barricade_check(line)
    nb = sum(seg.count(m.BARRICADE) for seg in line)
    out.append((not faults, f"none of the {nb} barricades can be reached without the junction before it"
                + (": " + "; ".join(faults[:3]) if faults else "")))
    # 5
    crowd = on_screen(line)
    out.append((not crowd, "in no lane are two objects on the screen at once" + (": " + "; ".join(crowd[:3]) if crowd else "")))
    return game, out, all(r for r, _ in out) and ok


WALK = 65535


def walk_chunk(args):
    seed, a, b = args
    line = WALK_LINE[0]
    doomed = WALK_DOOMED[0]
    checked = fails = skipped = 0
    first = None
    for s in range(a, b):
        for ln in range(m.LANES):
            if (s, ln) in doomed:
                skipped += 1
                continue
            px = s * m.SEG - m.MID + 1
            if m.hole_at(line, ln, px + m.MID) or any(m.overlaps(line, ln, k, px, px + m.CART)
                                                      for k in (m.BEAM, m.BARRICADE)):
                skipped += 1
                continue
            c = m.Cart(pos=px << 8, lane=ln, to=ln)
            alive, _, _, _ = search(line, c, (s + AHEAD) * m.SEG)
            checked += 1
            if not alive:
                fails += 1
                first = first or (s, ln)
    return checked, fails, skipped, first


WALK_LINE, WALK_DOOMED = [None], [None]


def walk_init(seed):
    WALK_LINE[0] = m.make_line(seed, WALK, cap=False)
    WALK_DOOMED[0] = doomed_lanes(WALK_LINE[0])


def walk(seed):
    chunks = [(seed, a, min(WALK - AHEAD, a + 2048)) for a in range(0, WALK - AHEAD, 2048)]
    with mp.Pool(initializer=walk_init, initargs=(seed,)) as pool:
        res = pool.map(walk_chunk, chunks)
    checked, fails, skipped = (sum(r[i] for r in res) for i in range(3))
    first = next((r[3] for r in res if r[3]), None)
    line = m.make_line(seed, WALK, cap=False)
    n = m.counts(line)
    faults = barricade_check(line) + on_screen(line)
    return checked, fails, skipped, first, n, faults


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--games", default="1,2,3,4")
    ap.add_argument("--route", help="a folder for each game's way through, as inputs")
    ap.add_argument("--walk", action="store_true", help="also walk the LFSR's whole period")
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
        print(f"the whole period, {WALK:,} segments from seed ${m.SEEDS[0]:04X} with no teaching opening, at top speed:")
        print(f"  {'ok  ' if ok else 'FAIL'}  from every lane at every segment, {checked:,} places, something survives "
              f"the next {AHEAD} segments: {fails} do not" + (f", the first lane {first[1]} at segment {first[0]}"
                                                               if first else "")
              + f". {skipped:,} places are inside an object or between a junction and its barricade. "
              f"{n[m.BARRICADE]:,} barricades, none reachable without its junction, and never two objects in a lane "
              f"on the screen at once" + (f": {faults[:2]}" if faults else ""))
        bad += not ok
    print(f"gate 7: {'all pass' if not bad else str(bad) + ' FAILED'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
