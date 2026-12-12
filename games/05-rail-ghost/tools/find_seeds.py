#!/usr/bin/env python3
"""Chooses a seed for each of Rail Ghost's three games, easy, normal and hard.

    python3 tools/find_seeds.py [--tries 4096]

A different seed is a different line, and each game keeps its own shares
of fuel and bats (src/tune.inc), which changes its line as well, so each
game slot is searched on its own. For each seed and slot this makes the
400-segment line and asks:

  - flames in the game's range, FLAMES below: about 10 a run, more in game
    1 and fewer in game 3 (decision 71)
  - at least 4 of each hazard: gaps, double gaps, dips, low bats and
    high bats, so every verb comes up in every game

It scores the lines that pass on how evenly the hazards come: ten for each
50-segment stretch from 56 on with at least five of them, less the longest
stretch without one. Decision 70 wants the games to run gentle to hard, so
game 1 takes its seed from the lines a fifth to three tenths of the way up
by number of hazards, game 2 from five to six tenths and game 3 from 85 to
95 hundredths: the best score in each band whose line
passes the static check of tools/prove_track.py and can be ridden to
daylight. The full proof then runs in `make`. The winners' seeds go into
tools/railghost_model.py and src/main.asm by hand.
"""
import argparse
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railghost_model as m  # noqa: E402
import prove_track as pt  # noqa: E402

HAZARDS = (m.GAP, m.GAP2, m.LOW, m.BATL, m.BATH)
BANDS = [(0.2, 0.3), (0.5, 0.6), (0.85, 0.95)]
FLAMES = [(13, 16), (10, 13), (7, 10)]


def score(args):
    seed, game = args
    line = m.make_line(seed, keep=m.FUEL_KEEP[game - 1], bats=m.BAT_KEEP[game - 1])
    n = m.counts(line)
    lo, hi = FLAMES[game - 1]
    if not lo <= n[m.GEM] <= hi or min(n[k] for k in HAZARDS) < 4:
        return None
    hz = [s for s, k in enumerate(line) if k in HAZARDS]
    stretches = sum(1 for a in range(56, 396, 50) if sum(1 for s in hz if a <= s < a + 50) >= 5)
    widest = max(b - a for a, b in zip(hz, hz[1:])) if len(hz) > 1 else 400
    return sum(n[k] for k in HAZARDS), stretches * 10 - widest, seed, n[m.GEM], n[m.BATL] + n[m.BATH]


def rideable(args):
    seed, game = args
    saved = m.SEEDS[game - 1]
    m.SEEDS[game - 1] = seed
    try:
        line = m.line2_of(game)
        if pt.on_screen(line):
            return seed, False
        states, _, _ = pt.search(pt.start_run(game), (len(line) + 1) * m.SEG)
        return seed, any(g.gState == m.OVER for g, _ in states.values())
    finally:
        m.SEEDS[game - 1] = saved


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tries", type=int, default=4096)
    args = ap.parse_args()
    seeds = [(0x9E37 * k + 0x7F4A) & 0xFFFF or 1 for k in range(args.tries)]
    chosen = []
    with mp.Pool() as pool:
        for game in range(1, m.GAMES + 1):
            scored = sorted(r for r in pool.map(score, [(s, game) for s in seeds]) if r)
            lo, hi = BANDS[game - 1]
            band = scored[int(lo * len(scored)):max(int(hi * len(scored)), int(lo * len(scored)) + 1)]
            band.sort(key=lambda r: -r[1])
            ok = dict(pool.map(rideable, [(r[2], game) for r in band[:16]]))
            pick = next((r for r in band[:16] if ok[r[2]]), None)
            print(f"game {game}: {len(scored)} of {args.tries} lines pass the counts; hazards in its band "
                  f"{band[-1][0] if band else '-'} to {band[0][0] if band else '-'}: "
                  + (f"${pick[2]:04X}, {pick[0]} hazards ({pick[4]} bats), score {pick[1]}, {pick[3]} flames"
                     if pick else "none rides"))
            chosen.append(pick)
    print("SEEDS = [" + ", ".join(f"0x{p[2]:04X}" for p in chosen if p) + "]")


if __name__ == "__main__":
    main()
