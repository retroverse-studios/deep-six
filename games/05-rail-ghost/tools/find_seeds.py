#!/usr/bin/env python3
"""Tries seeds for Rail Ghost's four lines and scores each line.

    python3 tools/find_seeds.py [--tries 4096] [--top 8]

A different seed is a different line. For each seed tried this makes the
400-segment line and asks:

  - at least 4 barricades, so that the lane that ends is part of every game
  - junctions up and down within a third of each other, so that the cart
    is not pushed to one side
  - lanterns from 10 to 20, a first guess at enough light for 78 seconds
  - at least 8 double gaps

and scores the lines that pass on how evenly the hazards (gaps, double
gaps, beams and barricades) come along the line: the number of 50-segment
stretches from 56 on with at least 6 of them, less the largest gap in
segments between two hazards in any lane. The best lines are then proved
with tools/prove_track.py, and the four that pass with the best scores
become games 1 to 4, ordered by their number of hazards, fewest first.
The winners' seeds go into tools/railghost_model.py by hand.
"""
import argparse
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402
import prove_track as pt  # noqa: E402

HAZARDS = (m.GAP, m.GAP2, m.BEAM, m.BARRICADE)


def score(seed):
    line = m.make_line(seed)
    n = m.counts(line)
    up, down = n[m.JUP], n[m.JDOWN]
    if n[m.BARRICADE] < 4 or n[m.GAP2] < 8 or not 10 <= n[m.LANTERN] <= 20 or abs(up - down) * 3 > max(up, down):
        return None
    hz = [s for s, seg in enumerate(line) if any(k in HAZARDS for k in seg)]
    stretches = sum(1 for a in range(56, 396, 50) if sum(1 for s in hz if a <= s < a + 50) >= 6)
    widest = max(b - a for a, b in zip(hz, hz[1:])) if len(hz) > 1 else 400
    return stretches * 10 - widest, sum(n[k] for k in HAZARDS), seed, n


def proved(seed):
    saved = m.SEEDS[0]
    m.SEEDS[0] = seed
    try:
        _, out, ok = pt.prove(1)
    finally:
        m.SEEDS[0] = saved
    return seed, ok, out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tries", type=int, default=4096)
    ap.add_argument("--top", type=int, default=8)
    args = ap.parse_args()
    seeds = [(0x9E37 * k + 0x7F4A) & 0xFFFF or 1 for k in range(args.tries)]
    with mp.Pool() as pool:
        scored = [r for r in pool.map(score, seeds) if r]
        scored.sort(reverse=True)
        print(f"{len(scored)} of {args.tries} seeds pass the counts")
        best = scored[:args.top * 3]
        checks = dict((s, (ok, out)) for s, ok, out in pool.map(proved, [r[2] for r in best]))
    chosen = []
    for sc, hz, seed, n in best:
        ok, out = checks[seed]
        mark = "proved" if ok else "fails the proof"
        print(f"  ${seed:04X}: score {sc}, hazards {hz}, barricades {n[m.BARRICADE]}, double gaps {n[m.GAP2]}, "
              f"lanterns {n[m.LANTERN]}, junctions up {n[m.JUP]} down {n[m.JDOWN]}: {mark}")
        if ok and len(chosen) < 4:
            chosen.append((hz, seed))
    chosen.sort()
    print("games 1 to 4, fewest hazards first: " + ", ".join(f"${s:04X} ({h} hazards)" for h, s in chosen))


if __name__ == "__main__":
    main()
