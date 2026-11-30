#!/usr/bin/env python3
"""A careful digger, on the model: can the shaft be dug through?

    python3 tools/dig_route.py

It holds the stick down. It steps aside from a boulder above it that is
wobbling or falling, or that nothing but open cells holds up, and it goes
round a boulder below it. It does nothing about the grub except outdig it.
It passes if it breaks through in game 1 at B and at A without losing a
life. Gate 8 will play it on the cartridge too.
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


def pilot(s):
    r, c = s.row, s.col
    if danger(s, r, c):
        for dc in (1, -1, 2, -2):
            cc = c + dc
            step = c + (1 if dc > 0 else -1)
            if 0 <= cc < m.COLS and not danger(s, r, cc) and not m.BOULDER <= s.thing_at(r, step) <= m.WOBBLE3:
                return "R" if dc > 0 else "L"
    if r + 1 < m.ROWS:
        below = s.thing_at(r + 1, c)
        if m.BOULDER <= below <= m.WOBBLE3 or s.faller_at(r + 1, c):
            return "R" if c < 8 else "L"
        if danger(s, r + 1, c):
            return ""
    return "D"


def run(hard, frames=60 * 60 * 20, watch=None):
    s = m.new_game(0, hard)
    for f in range(frames):
        if s.gState != m.PLAY:
            break
        m.step(s, pilot(s))
        if watch:
            watch(s, f)
    return s, f


def main():
    ok = True
    for hard in (False, True):
        s, f = run(hard)
        good = s.broke and s.lives == m.LIVES
        ok &= good
        print(f"  left difficulty {'A' if hard else 'B'}: {'broke through' if s.broke else 'stopped at row %d' % s.abs_row(s.row)} "
              f"in {f // 3600} min {f // 60 % 60} s, a score of {s.score:04X}, {m.LIVES - s.lives} lives lost, a mark of {s.mark}")
    print("dig: " + ("a careful digger breaks through at B and at A" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
