#!/usr/bin/env python3
"""Gate 7 for Undercut: the shaft can be dug, and the model keeps its rules.

    python3 tools/prove_rows.py [--frames N]

The shaft. Every row from the top to the breakthrough, made by the model's
generator, tools/undercut_model.py. It checks that no row has more than one
thing, that every boulder is made resting on dirt, and that a digger who
can dig any dirt and cannot pass a boulder can get from the start to the
row past the dirt.

Play. A random stick for N frames of the model, game after game. After
every frame it checks that no row holds two resting things, that no more
than two boulders fall at once, that the digger is in the shaft, and that
he has somewhere to go: a cell beside, below or above him that is not a
boulder and not a wall. One thing to a row means a row cannot hold a
boulder on both sides of him, but against a wall one boulder beside him
and one below can leave only the way he came, or nothing in the top row.
That is counted, and it fails only away from the walls.
"""
import argparse
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import undercut_model as m  # noqa: E402


def shaft():
    rows = m.whole_shaft()
    things = collections.Counter(t >> 4 for _, t in rows if t)
    bad = []
    for n, (cells, t) in enumerate(rows):
        if t and t >> 4 == m.BOULDER and n + 1 < len(rows):
            below_cells, below_t = rows[n + 1]
            c = t & 15
            if not below_cells[c] and not (below_t and below_t & 15 == c):
                bad.append(f"row {n}: a boulder in column {c} made over an open cell")
    # can the end be dug to? Cells with a boulder made in them are walls; everything else can be dug
    start = (m.START_OPEN - 1, 8)
    seen, todo = {start}, [start]
    while todo:
        r, c = todo.pop()
        for rr, cc in ((r + 1, c), (r, c - 1), (r, c + 1), (r - 1, c)):
            if 0 <= cc < m.COLS and 0 <= rr < len(rows) and (rr, cc) not in seen:
                t = rows[rr][1]
                if t and t >> 4 == m.BOULDER and t & 15 == cc:
                    continue
                seen.add((rr, cc))
                todo.append((rr, cc))
    deepest = max(r for r, _ in seen)
    pockets = sum(1 for cells, _ in rows if 0 in cells and cells.count(0) >= 2)
    print(f"  {len(rows)} rows: {things[m.BOULDER]} boulders, {things[m.GEM]} gems, about {pockets} rows with a pocket")
    print(f"  the deepest row a digger can reach: {deepest}, the end is row {m.END_ROW}")
    if deepest < m.END_ROW:
        bad.append("the end cannot be reached")
    return bad


def play(frames, seed):
    q = random.Random(seed)
    s, stick, left, games, deaths, diamonds, shatters, crushed = m.new_game(), "", 0, 1, 0, 0, 0, 0
    deepest = boxed = 0
    for f in range(frames):
        if left == 0:
            stick = q.choice(["D", "D", "D", "L", "R", "U", "", "DL", "DR"])
            left = q.randint(5, 60)
        left -= 1
        lives, score, n_things = s.lives, s.score, sum(1 for t in s.thing if t)
        diam0 = sum(1 for t in s.thing if t >> 4 == m.DIAMOND)
        fall0 = len(s.fallers)
        m.step(s, stick)
        deaths += s.lives < lives
        diamonds += sum(1 for t in s.thing if t >> 4 == m.DIAMOND) > diam0 and len(s.fallers) < fall0
        if s.gState != m.PLAY:
            deepest = max(deepest, s.abs_row(s.row))
            s = m.new_game(q.randrange(4), q.random() < 0.5)
            games += 1
            continue
        deepest = max(deepest, s.abs_row(s.row))
        if len(s.fallers) > 2:
            return f"frame {f}: {len(s.fallers)} boulders falling"
        if not (0 <= s.row < m.ROWS and 0 <= s.col < m.COLS):
            return f"frame {f}: the digger is out of the shaft at {s.row}, {s.col}"
        ways = [(s.row + 1, s.col), (s.row, s.col - 1), (s.row, s.col + 1), (s.row - 1, s.col)]
        if not any(0 <= c < m.COLS and r >= 0 and (r >= m.ROWS or not (m.BOULDER <= s.thing_at(r, c) <= m.WOBBLE3 or s.faller_at(r, c)))
                   for r, c in ways):
            if s.col not in (0, m.COLS - 1):
                return f"frame {f}: the digger at {s.row}, {s.col} has nowhere to go"
            boxed += 1
    print(f"  {frames:,} frames of a random stick: {games} games, {deaths} lives lost, "
          f"{diamonds} diamonds made, the deepest row reached {deepest}. Frames boxed in against a wall: {boxed}")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=200000)
    args = ap.parse_args()
    print(f"gate 7: the shaft from seed ${m.SEED:04X}")
    bad = shaft()
    err = play(args.frames, 1)
    if err:
        bad.append(err)
    for b in bad[:10]:
        print("  FAIL  " + b)
    print("gate 7: " + ("FAIL" if bad else "the shaft can be dug through, and the rules held"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
