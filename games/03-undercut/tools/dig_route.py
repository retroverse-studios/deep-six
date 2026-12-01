#!/usr/bin/env python3
"""A careful digger, on the model: can the shaft be dug through?

    python3 tools/dig_route.py

It holds the stick down. It steps aside from a boulder above it that is
wobbling or falling, or that nothing but open cells holds up, and it goes
round a boulder or a rock below it. It goes up to three columns aside for a
gem, a diamond or the pick in its row or the next. It does nothing about the grub or
the worms. It passes if it breaks through at B and at A on its stamina,
and if the same digger going aside for no gem wears out on the way: gems
are what keep him going. Gate 8 plays it on the cartridge too.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import undercut_model as m  # noqa: E402


def danger(s, r, c):
    """Will something come down this column onto row r?"""
    for rr in range(max(0, r - 4), r + 1):
        k = s.thing_at(rr, c)
        if m.WOBBLE1 <= k <= m.WOBBLE3 or s.faller_at(rr, c):
            return True
        if k == m.BOULDER and rr < r and all(not s.dirt[x][c] for x in range(rr + 1, r + 1)):
            return True
    return False


def blocked(s, r, c):
    """A thing he cannot dig or walk into: a boulder, a falling one, or a rock without the pick."""
    k = s.thing_at(r, c)
    return m.BOULDER <= k <= m.WOBBLE3 or s.faller_at(r, c) or (k == m.ROCK and not s.pick)


def goal(s):
    """A gem, a diamond or the pick in his row or the next, within reach: its column."""
    for r in (s.row, s.row + 1):
        k = s.thing[r] >> 4 if r < m.ROWS else 0
        if k in (m.GEM, m.DIAMOND, m.PICK) and abs((s.thing[r] & 15) - s.col) <= (15 if k == m.PICK else GREED):
            c = s.thing[r] & 15
            step = 1 if c > s.col else -1
            if all(not blocked(s, s.row, x) for x in range(s.col + step, c + step, step) if x != s.col) or c == s.col:
                return c
    return None


GREED = 3                       # columns he will go aside for a gem


def pilot(s):
    r, c = s.row, s.col
    if danger(s, r, c):
        for dc in (1, -1, 2, -2):
            cc = c + dc
            step = c + (1 if dc > 0 else -1)
            if 0 <= cc < m.COLS and not danger(s, r, cc) and not blocked(s, r, step):
                return "R" if dc > 0 else "L"
    g = goal(s)
    if g is not None and g != c:
        return "R" if g > c else "L"
    if r + 1 < m.ROWS:
        if blocked(s, r + 1, c):
            return "R" if c < 8 else "L"
        if danger(s, r + 1, c):
            return ""
    return "D"


def run(hard, frames=60 * 60 * 20, watch=None, greed=None):
    """Returns the game, the frames it took, the lowest stamina and the hits taken."""
    global GREED
    keep = GREED
    if greed is not None:
        GREED = greed
    s = m.new_game(0, hard)
    low = hits = 0
    low = s.stam
    for f in range(frames):
        if s.gState != m.PLAY:
            break
        grace = s.grace
        m.step(s, pilot(s))
        hits += s.grace == m.GRACE and grace != m.GRACE
        low = min(low, s.stam)
        if watch:
            watch(s, f)
    GREED = keep
    return s, f, low, hits


def main():
    ok = True
    for hard in (False, True):
        s, f, low, hits = run(hard)
        ok &= s.broke
        print(f"  left difficulty {'A' if hard else 'B'}: {'broke through' if s.broke else 'stopped at row %d' % s.abs_row(s.row)} "
              f"in {f // 60 // 60} min {f // 60 % 60} s, a score of {s.score:04X}, stamina at least {low}, {hits} hits taken"
              f"{', the pick found' if s.pick else ''}")
    s, f, low, hits = run(False, greed=0)
    ok &= not s.broke
    print(f"  and one that never goes aside for a gem: {'broke through' if s.broke else 'worn out at row %d' % s.abs_row(s.row)}")
    print("dig: " + ("a careful digger who takes gems breaks through at B and at A, and one who takes none does not"
                     if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
