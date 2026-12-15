"""Cloudbase's model: the air, the wing and the run, in whole numbers.

The cartridge will be written from this, and must match it frame for frame
(gate 8). Until then it is what tools/fly.py flies, so the author can play
the air before any of it is built (decision 73). The numbers he tunes are
read from src/tune.inc, the one place they live.

    python3 tools/air_model.py          a few facts about the sky

THE SKY. 176 bands of 24 scanlines, two feet a scanline. Bands 0 to 2 are
the gorge's rock floor, the run starts in band 3 at the mine mouth, and it
ends on reaching band 171, the top of the cloud, 8,064 feet up.

  bands   0 to  47   the gorge: rock walls, wide lift close to them
         48 to  79   the valley air: birds circle in every core
         80 to 111   the blue: a bird in one band of four
        112 to 143   the eagles: birds again, narrow strong cores, rough edges
        144 to 170   the cloud: wisps in front of the wing

THE COLUMNS. The sky is 11 stages of 16 bands, and each stage owns one
column of rising air, from 6 bands below its stage to its stage's top, so
the bottom 6 bands of each overlap the top 6 of the one below. Its top 4
bands are a strength weaker. Everything about a column comes from a hash
of its stage, and its wobble from a hash of the band, so a band is the same
whether it is reached from below or above.

THE GORGE. Its walls are rock: touching them turns the wing away and drops
it ROCK_DROP lines. Its floor is not: sink to it and the wing skims along it
until it finds lift. In the games up to FLOOR_GAMES a cloud cap, once
reached, is a floor the same way, 5 bands under the cap.

THE EAGLES. In the eagles' layer, a column whose stage's hash has bit 7 has
an eagle, in its stage's band EAGLE_ROW, where the column starts to weaken.
While the wing is in that band the eagle flies at it, from the far side of the screen, EAGLE_STEP pixels a
frame, and within EAGLE_HIT pixels it collapses the wing, unless big ears
are held. The eagle starts again from the far side whenever the wing comes
into its band, so a wing that climbs through is safe, and one that stays
is not. While the wing is elsewhere the eagle circles the far side of its
column.

THE DAY. The strip shows the daylight as 32 columns. From the first eighth
of the day gone, the sky's blues turn, a step for every four columns lost,
toward red. When the day is out, the run is over.

THE LIFT. Each wingtip's distance to a column's middle, allowing for the
wrap, indexes a profile of 16 steps of 4 pixels, in eighths of the core's
lift. Where two columns overlap the stronger lift wins. The wing's lift is
the mean of its tips', and their difference tilts it.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def tune(path=os.path.join(HERE, "..", "src", "tune.inc")):
    """NAME = value lines of tune.inc, decimal or $hex."""
    out = {}
    for line in open(path):
        m = re.match(r"\s*([A-Z][A-Z0-9_]*)\s*=\s*(\$[0-9A-Fa-f]+|-?\d+)", line)
        if m:
            v = m.group(2)
            out[m.group(1)] = int(v[1:], 16) if v.startswith("$") else int(v)
    return out


T = tune()
GAMES = 3
DAY = [T[f"DAY_{g}"] for g in range(1, GAMES + 1)]
DAYMUL = [(8192 + d - 1) // d for d in DAY]   # the strip's columns a second, in 256ths
SINK = [T["SINK_HANDS"], T["SINK_BRAKE"], T["SINK_BAR"], T["SINK_EARS"]]
VX = [T["VX_HANDS"], T["VX_BRAKE"], T["VX_BAR"], T["VX_EARS"]]
HANDS, BRAKE, BAR, EARS = range(4)
CORE = [0, T["CORE_1"], T["CORE_2"], T["CORE_3"]]

BAND_LINES = 24
START_BAND, TOP_BAND = 3, 171
STAGES = TOP_BAND // 16 + 1                     # the stages with a column under the top
GORGE_TOP, VALLEY_TOP, BLUE_TOP, EAGLES_TOP = 48, 80, 112, 144
GORGE, VALLEY, BLUE, EAGLES, CLOUD = range(5)
LAYER_NAMES = ["the gorge", "the valley air", "the blue", "the eagles", "the cloud"]
WALL = 16                       # PF0: the gorge's walls, x 0 to 15 and 144 to 159
SPUR_L = [0, 4, 0, 4]           # PF1 spurs, by two bits of the band's hash, 4 pixels. The
SPUR_R = SPUR_L                 # playfield is reflected, so both walls have the same
WING_L, WING_R = 7, 8           # the wing's pixels either side of its middle

WIDE, MEDIUM, NARROW = range(3)
PROFILE = [
    [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 7, 5, 3, 1],       # the gorge: rock covers the core
    [8, 8, 8, 7, 6, 4, 2, 0, -3, -4, -4, -3, -1, 0, 0, 0],
    [8, 8, 8, 7, 5, 2, -2, -5, -5, -3, -1, 0, 0, 0, 0, 0],
]
WOBBLE = [-4, 0, 4, 0]
SKY = [0xF6, 0xF6, 0xF8, 0xF8, 0xFA, 0xFA,                 # by band / 8: the gorge's haze,
       0x9C, 0x9C, 0x9A, 0x98,                             # the valley,
       0x98, 0x96, 0x96, 0x96,                             # the blue,
       0x98, 0x98, 0x9A, 0x9A,                             # the eagles,
       0x0A, 0x0C, 0x0C, 0x0C, 0x0C]                       # the cloud, and above it to band 176
DUSK_SUB = [0, 0x10, 0x20, 0x30, 0x42, 0x72, 0x72, 0x72, 0x72]  # taken from a blue, by dusk step
DUSK_DIM = [0, 0, 0, 2, 2, 4, 4, 6, 6]                       # taken from the cloud's grey
WIND = [-2, -1, 1, 2]

# Variometer, channel 1: beeps while climbing, faster and higher as the climb
# gets stronger; silence near level; a low drone while sinking, louder as
# the sink gets worse. The beeps keep time with the frame counter.

WAIT, PLAY, CRASH, TOP, OVER = range(5)        # CRASH is not used since rock pushes off
NO_EAGLE = 0xFF


def hash8(n, k):
    """Downclimb's hash: eight bits from a byte. Shifts, adds and exclusive-ors."""
    a = n ^ k
    a = (a * 5 + 0x35) & 0xFF
    a ^= a >> 4
    a = (a * 5 + n) & 0xFF
    a ^= a >> 3
    return a


def layer(band):
    if band < GORGE_TOP:
        return GORGE
    if band < VALLEY_TOP:
        return VALLEY
    if band < BLUE_TOP:
        return BLUE
    if band < EAGLES_TOP:
        return EAGLES
    return CLOUD


def stage_wind(stage):
    if stage < 3:
        return 0
    return WIND[(hash8(stage, T["HASH_STAGE"]) >> 4) & 3]


def column(stage, band):
    """Stage's column in band: (middle x, profile, strength), or None where it
    has none."""
    first = 16 * stage - 6
    if not (0 <= stage < 16 and first <= band <= 16 * stage + 15):
        return None
    weak = band >= 16 * stage + 12
    if stage < 3:                                       # the gorge: on the seam, wide, upright
        return 0, WIDE, T["GORGE_STRENGTH"] - weak
    h = hash8(stage, T["HASH_STAGE"])
    base = (h & 15) * 10
    lay = layer(16 * stage)                             # the valley teaches with medium cores, the blue
    narrow = lay == EAGLES or (lay == BLUE and (h >> 6) & 1)   # mixes, the eagles' are narrow
    strength = (3 if narrow else 2) - weak
    wob = WOBBLE[hash8(band, T["HASH_BAND"]) & 3]
    t = (base + WIND[(h >> 4) & 3] * T["LEAN"] * (band - first) + wob) % (2 * T["COL_SPAN"])
    if t > T["COL_SPAN"]:                               # folded, so that the lean bends back
        t = 2 * T["COL_SPAN"] - t                       # before the screen's edge
    return T["COL_EDGE"] + t, NARROW if narrow else MEDIUM, strength


def columns(band):
    """The one or two columns in a band."""
    s = band // 16
    return [c for c in (column(s, band), column(s + 1, band)) if c]


def lift_at(band, x, hard=False):
    """The air's lift at x in band, 256ths of a scanline a frame. hard: the
    left difficulty switch at A, the columns above the gorge narrower."""
    best = None
    for mid, prof, strength in columns(band):
        d = abs(x - mid)
        d = min(d, 160 - d)
        if hard and band >= GORGE_TOP:
            d = d + (d >> 2) + (d >> 4)
        i = d >> 2
        v = 0 if i >= 16 else (CORE[strength] * PROFILE[prof][i]) >> 3
        best = v if best is None else max(best, v)
    return best or 0


def spurs(band):
    """The rock that sticks out of each wall in band. None in the first 16
    bands, where the gorge teaches."""
    if band < 16:
        return 0, 0
    p = (hash8(band, T["HASH_BAND"]) >> 3) & 3
    return SPUR_L[p], SPUR_R[p]


def in_rock(band, x):
    """The wing touches the gorge's walls or their spurs."""
    if band >= GORGE_TOP:
        return False
    sl, sr = spurs(band)
    return x - WING_L < WALL + sl or x + WING_R > 159 - WALL - sr


def eagle_band(band):
    """The eagle's band: band EAGLE_ROW of a stage in the eagles' layer whose
    hash has bit 7."""
    return (layer(band) == EAGLES and band % 16 == T["EAGLE_ROW"]
            and hash8(band // 16, T["HASH_STAGE"]) >> 7)


def sky_col(band, dusk):
    """The sky's colour in band at dusk step dusk, 0 to 8."""
    c = SKY[band >> 3]
    if dusk and c >> 4 in (8, 9):
        c -= DUSK_SUB[dusk]         # toward red, past the wing's, and darker
    elif dusk and c < 0x80:
        c -= DUSK_DIM[dusk]         # the cloud's grey darkens; the haze stays
    return c


def wrap_d(a, b):
    """Signed shortest way from a to b round the wrapped screen."""
    d = (b - a) % 160
    return d - 160 if d > 80 else d


def bird_x(band, frame):
    """A bird circling in the core of the column that owns band, in the layers
    with birds (fewer in the blue), or None. An eagle's band has no bird."""
    if eagle_band(band):
        return None
    h = hash8(band, T["HASH_BAND"])
    if layer(band) == BLUE:
        if h & 12 != 12:                        # the blue: one band in four, for a player who lost the column
            return None
    elif layer(band) not in (VALLEY, EAGLES) or not (h >> 2) & 1:
        return None
    c = column(band // 16, band)
    if not c:
        return None
    phase = ((frame >> 2) + band * 5) & 15
    swing = [0, 3, 6, 8, 9, 8, 6, 3, 0, -3, -6, -8, -9, -8, -6, -3][phase]
    return (c[0] + swing) % 160


class Game:
    def __init__(self, variation=0):
        self.variation = variation
        self.frameCnt = 0
        self.fire_held = False
        self.mark = 0
        self.new_run(WAIT)

    def new_run(self, state):
        self.gState = state
        self.dayS, self.dayF = DAY[self.variation], 0
        self.band, self.line, self.hf = START_BAND, 4, 0
        self.x, self.xf = 28, 0
        self.heading, self.vx, self.vy = 1, VX[HANDS], 0
        self.mode, self.pose, self.lift = HANDS, 0, 0
        self.collapse, self.bump = 0, 0
        self.best = START_BAND
        self.floor = START_BAND                         # the lowest band the wing can sink to
        self.collapsed = self.fell = False
        self.eagX, self.eagB = NO_EAGLE, 0
        self.mark = 0
        self.audc1 = self.audf1 = self.audv1 = 0
        self.audc0 = self.audv0 = 0

    # ---- a frame ----
    def frame(self, left=False, right=False, up=False, down=False, fire=False,
              reset=False, select=False, hard=False):
        """One frame. reset and select are the switches pressed this frame,
        not held; fire is the button held."""
        self.frameCnt = (self.frameCnt + 1) & 0xFF
        self.audv0 = 0                          # the tick lasts one frame
        pressed = fire and not self.fire_held
        self.fire_held = fire
        if reset:
            self.new_run(PLAY)
            return
        if select:
            self.variation = (self.variation + 1) % GAMES
            self.new_run(WAIT)
            return
        if self.gState in (WAIT, TOP, OVER):
            self.vario(0, False)
            if pressed:
                self.new_run(PLAY)
            return
        self.tick_day()
        if self.bump:
            self.bump -= 1
        if self.gState != PLAY:
            self.vario(0, False)                # the day is over
            return
        if left:
            self.heading = -1
        elif right:
            self.heading = 1
        self.mode = EARS if fire else BAR if down else BRAKE if up else HANDS
        if self.collapse:
            self.collapse -= 1
            vy = -T["COLLAPSE_SINK"]
            self.lift, self.pose = 0, 0
        else:
            target = self.heading * VX[self.mode]
            turning = self.vx != target
            if self.vx < target:
                self.vx = min(target, self.vx + T["TURN_ACC"])
            elif self.vx > target:
                self.vx = max(target, self.vx - T["TURN_ACC"])
            sink = SINK[self.mode] + (T["SINK_TURN"] if turning else 0)
            ll = lift_at(self.band, (self.x - T["TIP"]) % 160, hard)
            lr = lift_at(self.band, (self.x + T["TIP"]) % 160, hard)
            lift = (ll + lr) >> 1
            if layer(self.band) >= EAGLES and self.mode == BAR and (lift > 0) != (self.lift > 0) \
                    and max(ll, lr) >= CORE[3] >> 1:
                self.collapse_wing()                    # rough air: the edge of a strong core on the bar
                lift = 0
            self.lift = lift
            diff = lr - ll
            self.pose = 2 if diff >= T["TILT"] else 1 if diff <= -T["TILT"] else 0
            vy = lift - sink
        self.vy = vy
        self.move()
        if self.gState == PLAY:
            self.eagle()
            self.vario(vy, True)
        else:
            self.vario(0, False)

    def eagle(self):
        """The eagle in the wing's band flies at it, and may collapse it."""
        if not eagle_band(self.band):
            self.eagX = NO_EAGLE
            return
        if self.eagX == NO_EAGLE or self.eagB != self.band:
            self.eagX = (self.x + 80) % 160             # a band's eagle starts from the far side
            self.eagB = self.band
        d = wrap_d(self.eagX, self.x)
        step = min(abs(d), T["EAGLE_STEP"])
        self.eagX = (self.eagX + (step if d > 0 else -step)) % 160
        if abs(wrap_d(self.eagX, self.x)) <= T["EAGLE_HIT"] and not self.collapse and self.mode != EARS:
            self.collapse_wing()

    def collapse_wing(self):
        self.collapse = T["COLLAPSE_FRAMES"]
        self.collapsed = True

    def move(self):
        wind = stage_wind(self.band // 16)
        xs = (self.x << 8 | self.xf) + self.vx + wind * T["WIND_PUSH"]
        if self.band >= GORGE_TOP:
            xs %= 160 << 8                              # above the gorge the screen wraps
        self.x, self.xf = xs >> 8, xs & 0xFF
        h = ((self.band * BAND_LINES + self.line) << 8 | self.hf) + self.vy
        h = max(h, self.floor * BAND_LINES << 8)        # the gorge's floor, or a cloud's: the wing skims it
        self.band, rest = divmod(h >> 8, BAND_LINES)
        self.line, self.hf = rest, h & 0xFF
        if self.band > self.best:
            self.best = self.band
            if self.variation < T["FLOOR_GAMES"] and self.band % 16 == 15 and self.band >= 3 * 16:
                self.floor = self.band - 5              # a cap reached: the next column's base
        if self.best - self.band > 8:
            self.fell = True
        if self.band >= TOP_BAND:
            self.gState = TOP
            self.mark = 1 + (self.day_cols() >= T["MARK_DAY"]) + (not self.collapsed) + (not self.fell)
            return
        if in_rock(self.band, self.x):
            self.push_off()

    def push_off(self):
        """Rock: the wing is pushed out of it, turned away from the wall, and
        drops ROCK_DROP lines, though never through the gorge's floor."""
        away = 1 if self.x < 80 else -1
        while in_rock(self.band, self.x):
            self.x += away
        self.xf = 0
        self.heading, self.vx = away, 0
        h = (self.band * BAND_LINES + self.line - T["ROCK_DROP"]) << 8
        h = max(h, self.floor * BAND_LINES << 8)
        self.band, rest = divmod(h >> 8, BAND_LINES)
        self.line, self.hf = rest, 0
        self.bump = T["BUMP_FRAMES"]

    def tick_day(self):
        if self.dayF == 0:
            if self.dayS == 0:
                self.gState = OVER
                return
            self.dayS -= 1
            self.dayF = 60
            d = self.dusk()
            if d >= 6:                          # the last quarter: a tick each second,
                self.audc0 = self.audv0 = d     # louder and harsher to the end
        self.dayF -= 1

    def vario(self, vy, on):
        """Channel 1's registers for this frame."""
        QUIET = T["VARIO_QUIET"]
        if not on or -QUIET <= vy < QUIET:
            self.audv1 = 0
        elif vy > 0:
            r = min(7, (vy - QUIET) >> 6)           # eight pitches,
            every = 32 >> (r >> 1)                  # and four rates: every 32 to 4 frames
            self.audc1, self.audf1 = 4, 14 - r
            self.audv1 = 8 if self.frameCnt & (every - 1) < T["BEEP_FRAMES"] else 0
        else:
            self.audc1, self.audf1 = 12, 31
            self.audv1 = min(5, 2 + ((-vy - QUIET - 1) >> 8))

    # ---- what the strip and the sky show ----
    def feet(self):
        return max(0, ((self.band - START_BAND) * BAND_LINES + self.line) * 2)

    def day_left(self):
        """The daylight left, in 256ths of the day's length, for tools/fly.py."""
        total = DAY[self.variation] * 60
        return ((self.dayS * 60 + self.dayF) * 256) // total

    def day_cols(self):
        """The daylight bar's columns, 0 to 32."""
        return min(32, self.dayS * DAYMUL[self.variation] >> 8)

    def dusk(self):
        """The sky's dusk step: 0 for the first eighth of the day, then one
        more for every four columns of daylight lost, to 8."""
        return (32 - self.day_cols()) >> 2


if __name__ == "__main__":
    for s in range(TOP_BAND // 16 + 1):
        band = max(16 * s - 6, 0)
        cs = [column(s, b) for b in (band, 16 * s + 15)]
        print(f"stage {s:2}: {LAYER_NAMES[layer(16 * s)]:15} wind {stage_wind(s):+d}  "
              f"from x {cs[0][0]:3} to {cs[1][0]:3}  {['wide', 'medium', 'narrow'][cs[0][1]]}, strength {cs[0][2]}")
