"""Gate 7 for Cloudbase: every sky can be flown, in every game.

    python3 tools/prove_air.py              the proof, on tune.inc's constants
    python3 tools/prove_air.py --quiet      one line, for find_sky.py

A reference pilot flies the model, tools/air_model.py, with its own
arithmetic, frame by frame. It knows where the columns are, which a player
learns by ear, and flies the way the manual will teach: brake in the lift,
turn back when the lift falls off, cross on the speed bar, and come off the
bar in the eagles' air. The checks are the spec's section 5, "The proof".

1. Every column can be climbed. Dropped at the foot of each band of each
   column, on the column's middle, the pilot climbs out of the top of the
   band before it sinks out of the bottom.
2. Every crossing can be made. From the middle of either of the top two
   bands of a column, the pilot crosses to the next column's middle and
   arrives at least 12 scanlines above that column's first band.
3. The day is long enough. Flying the whole sky from the mine mouth, the
   pilot reaches the top of the cloud in under two thirds of the shortest
   day, in every game.
4. The gorge is open. No spur narrows it below 64 pixels.
   Checks 1 to 3 are made twice: with the left difficulty switch at B, and
   at A, where every column is narrower. The eagles fly in both.
5. The sky is the same both ways. Every band's columns come out the same
   worked out climbing as falling. In the model that holds by construction;
   from M4 the same check reads the cartridge's slot bytes.
"""
import sys

import air_model as m

LIMIT_BAND = 1200       # frames a band may take to climb
CROSS_LIMIT = 900       # frames a crossing may take
HARD = False            # the left difficulty switch at A: narrower columns
ARRIVE_LINES = 12       # how far above a column's first band a crossing must arrive


def strongest(band):
    """The column the pilot climbs in band: the strongest, then the newest."""
    cs = [(m.column(s, band), s) for s in (band // 16 + 1, band // 16)]
    cs = [(c, s) for c, s in cs if c]
    return max(cs, key=lambda cs_: cs_[0][2])


def nearest(band, x):
    """The column the wing is in: the one whose middle is nearest x. (column, stage)"""
    cs = [(m.column(s, band), s) for s in (band // 16, band // 16 + 1)]
    cs = [(c, s) for c, s in cs if c]
    return min(cs, key=lambda cs_: abs(wrap_d(x, cs_[0][0])))


def wrap_d(a, b):
    """Signed shortest distance from a to b on the wrapped screen."""
    d = (b - a) % 160
    return d - 160 if d > 80 else d


class Pilot:
    """Climbs with the brake held. It remembers the strongest lift of this
    pass through the column, and turns back toward the middle when the lift
    falls below half of it, as a pilot does who listens to the beeps slow.
    In the gorge, where the screen does not wrap, it keeps to the left wall's
    lift and turns before the rock."""

    def __init__(self, g):
        self.g = g
        self.peak = 0
        self.armed = True

    def climb_frame(self):
        g = self.g
        h = g.heading
        if g.band < m.GORGE_TOP:
            if g.x < 32 + m.spurs(g.band)[0]:
                h = 1
            elif g.x > 64:
                h = -1
        else:
            mid = nearest(g.band, g.x)[0][0]
            off = wrap_d(mid, g.x)
            toward = -1 if off > 0 else 1
            self.peak = max(self.peak, g.lift)
            if self.armed and h != toward and g.lift < self.peak // 2:
                h = toward                              # the beeps slow: turn back
                self.armed, self.peak = False, 0
            elif h == toward:
                self.armed = True
        g.frame(left=h < 0, right=h > 0, up=True, hard=HARD)

    def cross_frame(self, target_x):
        g = self.g
        d = wrap_d(g.x, target_x)
        high = m.layer(g.band) >= m.EAGLES      # off the bar up there, as it was
        g.frame(left=d < 0, right=d > 0, down=not high, hard=HARD)  # when rough air collapsed it


def fresh(variation, band, line, x):
    g = m.Game(variation)
    g.new_run(m.PLAY)
    g.dayS = 9999
    g.band, g.line, g.hf, g.best = band, line, 0, band
    g.x, g.xf = x, 0
    g.vx, g.vy = 0, 0
    return g


def check_climb(fails):
    """1: from the foot of each band, on its column's middle."""
    worst = 0
    for band in range(m.START_BAND, m.TOP_BAND):
        if band < m.GORGE_TOP:
            x = 40 + m.spurs(band)[0]
        else:
            x = strongest(band)[0][0]
        g = fresh(0, band, 2, x)
        p = Pilot(g)
        for f in range(LIMIT_BAND):
            p.climb_frame()
            if g.band > band or g.gState == m.TOP:
                worst = max(worst, f)
                break
            if g.band < band:
                fails.append(f"band {band}: sank out of the bottom after {f} frames")
                break
        else:
            fails.append(f"band {band}: no way up in {LIMIT_BAND} frames")
    return worst


def check_crossings(fails):
    """2: from the top two bands of each column to the next one's middle."""
    worst = 99999
    for s in range(3, m.STAGES - 1):
        base = 16 * (s + 1) - 6
        for band in (16 * s + 14, 16 * s + 15):
            for line in (0, m.BAND_LINES - 1):
                mid = m.column(s, band)[0]
                g = fresh(0, band, line, mid)
                p = Pilot(g)
                for f in range(CROSS_LIMIT):
                    nxt = m.column(s + 1, g.band)
                    if nxt and abs(wrap_d(g.x, nxt[0])) <= 2:
                        above = (g.band - base) * m.BAND_LINES + g.line
                        worst = min(worst, above)
                        if above < ARRIVE_LINES:
                            fails.append(f"stage {s} to {s + 1}, band {band} line {line}: "
                                         f"arrives {above} lines above the base")
                        break
                    target = nxt[0] if nxt else m.column(s + 1, base)[0]
                    p.cross_frame(target)
                    if g.collapsed:
                        fails.append(f"stage {s} to {s + 1}: the wing collapsed")
                        break
                else:
                    fails.append(f"stage {s} to {s + 1}, band {band}: never got there")
    return worst


def full_flight(variation, trace=False):
    """3: the whole sky, from the mine mouth. Frames to the top, or None.
    The pilot climbs until it is in the top two bands of its column, or in
    the next column's bands and no longer gaining, then crosses to the next
    column's middle and climbs again."""
    g = m.Game(variation)
    g.new_run(m.PLAY)
    p = Pilot(g)
    crossing, peak, since = False, 0, 0
    for f in range(m.DAY[variation] * 60):
        if g.gState == m.TOP:
            return f
        if g.gState != m.PLAY:
            return None
        h = g.band * m.BAND_LINES + g.line
        own = g.band // 16 if g.band < m.GORGE_TOP else nearest(g.band, g.x)[1]
        nxt = m.column(own + 1, g.band)
        if crossing:
            if not nxt or abs(wrap_d(g.x, nxt[0])) <= 2:
                crossing, peak, since = False, h, 0
        elif nxt and own >= 2:
            if h > peak:
                peak, since = h, 0
            else:
                since += 1
            if g.band % 16 >= 14 or since > 180:
                crossing = True
        if trace and f % 300 == 0:
            print(f // 60, "s band", g.band, "x", g.x, "crossing" if crossing else "climbing")
        if crossing:
            p.cross_frame(nxt[0])
        else:
            p.climb_frame()
    return None


def check_gorge(fails):
    """4: no spur narrows the gorge below 64 pixels."""
    narrowest = 999
    for band in range(m.START_BAND, m.GORGE_TOP):
        sl, sr = m.spurs(band)
        w = 160 - 2 * m.WALL - sl - sr
        narrowest = min(narrowest, w)
        if w < 64:
            fails.append(f"band {band}: the gorge is {w} pixels wide")
    return narrowest


def check_both_ways(fails):
    """5: every band the same reached from below and from above."""
    up = {b: m.columns(b) for b in range(256)}
    for b in range(255, -1, -1):
        if m.columns(b) != up[b]:
            fails.append(f"band {b}: different from above")


def main():
    global HARD
    quiet = "--quiet" in sys.argv
    fails = []
    out = []
    shortest = min(m.DAY) * 60
    for HARD in (False, True):
        sw = "at A" if HARD else "at B"
        n = len(fails)
        worst = check_climb(fails)
        out.append(f"{sw}: every band climbs: the slowest takes {worst} frames")
        arrive = check_crossings(fails)
        out.append(f"{sw}: every crossing arrives at least {arrive} lines above the next column's base")
        for v in range(m.GAMES):
            f = full_flight(v)
            if f is None:
                fails.append(f"{sw}, game {v + 1}: the reference pilot does not reach the top")
            else:
                out.append(f"{sw}: game {v + 1}: the top in {f / 60:.0f} s, {f * 100 // shortest}% of the shortest day")
                if f * 3 > shortest * 2:
                    fails.append(f"{sw}, game {v + 1}: {f / 60:.0f} s is over two thirds of the shortest day")
        fails[n:] = [f"{sw}: {x}" if not x.startswith(sw) else x for x in fails[n:]]
    HARD = False
    out.append(f"the gorge is at least {check_gorge(fails)} pixels wide")
    check_both_ways(fails)
    out.append("every band is the same from below and above")
    if quiet:
        print("pass" if not fails else f"FAIL {len(fails)}: {fails[0]}")
    else:
        for line in out:
            print("  ok   ", line)
        for line in fails[:40]:
            print("  FAIL ", line)
        print("gate 7: all pass" if not fails else f"gate 7: {len(fails)} FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
