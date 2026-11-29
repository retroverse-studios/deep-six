#!/usr/bin/env python3
"""Tries hash constants for Downclimb's cave and scores each cave.

    python3 tools/find_world.py [--top 12]

A different constant is a different cave. For each of the 255, and each
shaft the hatch could be over, this asks what the spec's section 5 asks:

  - at least three quarters of the cells can be reached
  - the shovel on level 9 comes out with 2 ropes and not with 1, from some
    shaft, and the shovel on level 15 with 3 and not with 2
  - the way out and back steps off at least one drop that cannot be
    climbed, so that saving a rope is a real choice

and prefers caves where the ways are long. The makers of River Raid and
Pitfall! did the same by hand when they picked a seed. The winner's numbers
go into tools/downclimb_model.py, and from there into the cartridge.
"""
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import downclimb_model as m  # noqa: E402
import prove_cave as pc  # noqa: E402

WANT = {False: 2, True: 3}      # ropes: left difficulty B, A


def best_shovel(hard, seen):
    """-> (score, shaft, moves, drops) for the best shaft at this difficulty's level, or None."""
    level, best = m.SHOVEL_LEVEL[hard], None
    for shaft in range(16):
        if (level, shaft) not in seen or m.floor(level - 1, shaft) == m.LADDER:
            continue                                    # a ladder comes down where the shovel would stand
        m.SHOVEL_SHAFT[hard] = shaft
        try:
            if pc.solve(hard, WANT[hard] - 1, cap=400_000) is not None:
                continue                                # too easy
            way = pc.solve(hard, WANT[hard], cap=400_000)
        except RuntimeError:
            continue
        if way is None:
            continue
        drops = sum(1 for how, _, _ in way if how == "drop")
        score = len(way) + 10 * min(drops, 3)
        if best is None or score > best[0]:
            best = (score, shaft, len(way), drops)
    return best


def try_cave(args):
    k1, start = args
    m.new_cave(K1=k1, START_SHAFT=start)
    pc.OUT = (-1, start)
    if m.floor(0, start) == m.HOLE and m.pitch_foot(-1, start) > 2:
        return None                                     # the hatch's own rope would be a long way down
    seen = pc.reach()
    if len(seen) < 192:
        return None
    b = best_shovel(False, seen)
    if not b:
        return None
    a = best_shovel(True, seen)
    if not a:
        return None
    return (a[0] + b[0] + len(seen) // 8, k1, start, len(seen), b, a)


def main():
    top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 12
    jobs = [(k1, start) for k1 in range(1, 256) for start in (5, 6, 7, 8, 9, 10)]
    with mp.Pool(os.cpu_count() or 1) as pool:
        found = [r for r in pool.imap_unordered(try_cave, jobs, chunksize=4) if r]
    found.sort(reverse=True)
    print(f"find_world: {len(found)} of {len(jobs)} caves fit")
    for score, k1, start, seen, b, a in found[:top]:
        print(f"  K1 ${k1:02X}, the hatch over shaft {start}: {seen} cells; B: shaft {b[1]}, {b[2]} moves, {b[3]} drops; "
              f"A: shaft {a[1]}, {a[2]} moves, {a[3]} drops; score {score}")


if __name__ == "__main__":
    main()
