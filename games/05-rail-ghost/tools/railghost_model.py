#!/usr/bin/env python3
"""Rail Ghost's rules, as the cartridge plays them: the model.

    python3 tools/railghost_model.py [game]      prints the line's counts

Every field of Game is a byte, or a few, of the cartridge's RAM, and
frame() does what overscan's logic does, in the same order, so gate 8 can
compare the two after every frame. The numbers the author tunes are read
from src/tune.inc, the one place they live.

THE LINE. 400 segments of 32 pixels in three lanes, made a segment at a
time from the series' 16-bit LFSR, shared/rand.inc's Rand16, which gives
three 3-bit codes, one a lane. The seed is fixed per game number. A code:

    0 plain rail   1 gap         2 beam        3 junction up   4 junction down
    5 lantern      6 gem         7 barricade   8 double gap, made from a gap

The rules, in the order Gen.next() runs them for each segment:
  - the quiet window around the first junction (36 to 44, with the first
    junction placed at 40 in the middle lane) and the last four plain
    segments skip normal rolls and keep any waiting break on hold
  - nothing hangs in a tunnel unless a pit is above it: a raw beam roll
    becomes plain rail
  - a gap is a double gap when bit 1 of the LFSR's high byte is set; a
    lantern is kept only when bit 2 is set, so they come half as often
  - the cap by distance, section 0's teaching opening: plain rail to
    segment 7, gaps (in lanes 1 and 2), lanterns and gems from 8, gaps in
    lane 0 (whose slipped rail hangs in lane 1) and double gaps from 24,
    junctions from 48, barricades from 56
  - no junction up out of the top lane, nor down out of the bottom one
  - spacing: a lane's objects are at least SPACING segments apart, and a
    junction's far end is plain rail for FAR_END segments
  - a barricade only up to BARRICADE_AFTER segments after a junction in its
    lane, with nothing between, and only if no junction from another lane
    has led into the lane since
  - a pit in lane 0 or 1 queues a waiting break in the upper bits of
    jok[ln] (if not already waiting). While a break waits, both lanes of
    its pair are kept clear of other objects. After junctions clear their
    far ends, each waiting pair (lane 1-2, then 0-1) fires its pit and
    slipped rail together as soon as both lanes are clear and neither was
    entered by a junction; otherwise it stays waiting
A segment is made when it reaches the right of the screen, one a frame at
most, and a lane's object then takes that lane's slot: the kernel draws one
object a lane. A new run starts with one segment made and catches up on
plain rail in its first three frames.

THE CART, a frame at a time, as ride() runs it. Its back on the track is
the scroll, which speed alone moves, and the nudge, which left and right
move from its rest place to NUDGE_RANGE pixels in front:
  - fire pressed is remembered for FIRE_EARLY frames and up for JUMP_EARLY
  - the collision latches of the frame just drawn, read under the lanes:
    the cart's own lane's object is what it touched. Its wheels on a hole,
    while it rides, for more than LATE_GRACE frames running, and it falls.
    A beam or a barricade touched crashes it. A lantern or a gem touched is
    taken. Nothing touches a cart that is sliding between lanes
  - up on the rail jumps, unless a hole is near enough ahead that a jump
    now would land in it: then the jump waits for the edge, where the front
    wheel would reach the hole. In the late grace a jump goes at once
  - the cart moves by the speed. A jump's distance runs down by it, so a
    jump is JUMP_PX pixels long at every speed
  - a slide from lane to lane takes LANE_CHANGE frames
  - the nudge: its speed builds toward the stick's by NUDGE_ACC a frame, up
    to NUDGE_TOP 64ths of a pixel a frame, and with the stick let go the
    cart drifts back at NUDGE_DRIFT
  - where the cart's middle crosses a junction's ramp point, on the rail
    with fire remembered, the cart slides to the other lane
  - each new segment counts on the strip, every 16th raises the speed, and
    the 400th is daylight

THE PICTURE. prepare() makes the kernel's inputs: the cart's height and x,
the sleepers' phase, which is the scroll over 4, each
lane's object and its x, the masks and the strip. The edge rule: a
coloured object is shown only while it is wholly between x 16 and 143, so
it appears whole at the right end of the rails and goes whole at the left.
A gap is black and is shown at every x. touch() works out from the
picture's pixels what the collision latches will read, as the kernel draws
it. tools/lane_sweep.py checks touch() against Gopher2600's latches.

The lantern, the ghost, sound and the mark wait for M4 to M6.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_tables as mt  # noqa: E402

T = mt.tune()
SPACING, BARRICADE_AFTER, FAR_END = T["SPACING"], T["BARRICADE_AFTER"], T["FAR_END"]
SPEED_START, SPEED_STEP, SPEED_TOP = T["SPEED_START"], T["SPEED_STEP"], T["SPEED_TOP"]
JUMP_PX, JUMP_EARLY, LATE_GRACE = T["JUMP_PX"], T["JUMP_EARLY"], T["LATE_GRACE"]
FIRE_EARLY, LANE_CHANGE, CRASH_FRAMES = T["FIRE_EARLY"], T["LANE_CHANGE"], T["CRASH_FRAMES"]
NUDGE_RANGE, NUDGE_TOP, NUDGE_ACC, NUDGE_DRIFT = T["NUDGE_RANGE"], T["NUDGE_TOP"], T["NUDGE_ACC"], T["NUDGE_DRIFT"]
JUMP_ARC, SLIDE_G = mt.jump_arc(T), mt.slide_steps(T)

SEG, LANES, LINE = 32, 3, 400
START_LANE, RIDE = 1, 21               # the middle lane; the wheels' pair, 21 below the lane's top
SEEDS = [0xB2BE, 0x8F74, 0xAAE5, 0xDF20]                # games 1 to 4, from tools/find_seeds.py

PLAIN, GAP, BEAM, JUP, JDOWN, LANTERN, GEM, BARRICADE, GAP2 = range(9)
NAMES = ["plain", "gap", "beam", "junction up", "junction down", "lantern", "gem", "barricade", "double gap"]
HOLES = (GAP, GAP2)
FROM = {PLAIN: 0, GAP: 8, LANTERN: 8, GEM: 8, BEAM: 24, GAP2: 24, JUP: 48, JDOWN: 48, BARRICADE: 56}
FIRST_JUNCTION, QUIET, LAST_PLAIN = 40, (36, 44), 4
SLIPPED_WAIT = 1                                        # 1: an upper-lane pit waits for the lane under it (for --mutate)

# Each kind's picture: where it starts in its segment, and its NUSIZ1. A
# player twice or four times as wide is drawn a pixel right of its place.
OFF = [0, 0, 8, 8, 8, 12, 12, 8, 0]
NUS = [0, 7, 5, 5, 5, 0, 0, 5, 7]
WIDTH = {0: 8, 5: 16, 7: 32}
HOLE = {GAP: (9, 25), GAP2: (1, 33)}    # a hole's pixels, from its segment's start
WHEEL_BACK, WHEEL_FRONT = 5, 12         # the wheels' pixels, from the cart's back: 5, 6, 11, 12
MID, RAMP = 8, 8                        # the cart's middle; a junction's ramp point in its segment

WAIT, PLAY, CRASH, OVER = range(4)

# The picture, as the kernel draws it (src/kernel.inc, src/gfx.inc, src/main.asm).
CART_X = 32
CART = [[0b00100100, 0b01111110, 0xFF, 0xFF, 0b00111000, 0b01111100, 0b00111000, 0b01100100, 0b01111100,
         0b00111000],
        [0b00100100, 0b01111110, 0xFF, 0xFF, 0b00111000, 0b01100100, 0b01111100, 0b00111000, 0, 0]]
ROW_PF = [0xFF] * 4 + [0xAA, 0xFF] + [0] * 17 + [0xFF] * 4
PICS = {k: p for k, _, p in mt.KINDS}
COPIES = {0: [0], 1: [0, 16], 2: [0, 32], 3: [0, 16, 32], 4: [0, 64], 5: [0], 6: [0, 32, 64], 7: [0]}
PF_PIXELS = {}


def rand16(lo, hi):
    """shared/rand.inc's Rand16: a 16-bit Galois LFSR, taps $B400."""
    c1 = hi & 1
    hi >>= 1
    c2 = lo & 1
    lo = (lo >> 1) | (c1 << 7)
    if c2:
        hi ^= 0xB4
    return lo, hi


class Gen:
    """The generator's bytes: the LFSR, the next segment, and three a lane."""
    __slots__ = ("lo", "hi", "seg", "since", "jok", "far")

    def __init__(self, seed=0):
        self.lo, self.hi, self.seg = seed & 0xFF, seed >> 8, 0
        self.since, self.jok, self.far = [255] * LANES, [0] * LANES, [0] * LANES

    def copy(self):
        g = Gen.__new__(Gen)
        g.lo, g.hi, g.seg = self.lo, self.hi, self.seg
        g.since, g.jok, g.far = list(self.since), list(self.jok), list(self.far)
        return g

    def next(self, cap=True, n=LINE):
        s = self.seg
        self.lo, self.hi = lo, hi = rand16(self.lo, self.hi)
        in_quiet = cap and (s >= n - LAST_PLAIN or QUIET[0] <= s <= QUIET[1])
        if in_quiet:
            kinds = [PLAIN] * LANES
            if s == FIRST_JUNCTION:
                kinds[START_LANE] = JUP if hi & 8 else JDOWN
        else:
            kinds = [lo & 7, (lo >> 3) & 7, ((lo >> 6) | (hi << 2)) & 7]
            for ln in range(LANES):
                k = kinds[ln]
                if k == BEAM:                           # nothing hangs unless a pit is above it
                    k = PLAIN
                if k == GAP and hi & 2:
                    k = GAP2
                if k == LANTERN and not hi & 4:
                    k = PLAIN
                if cap and (s < FROM[k] or (ln == 0 and k == GAP and s < FROM[BEAM])):
                    k = PLAIN
                if (k == JUP and ln == 0) or (k == JDOWN and ln == LANES - 1):
                    k = PLAIN
                if self.since[ln] < SPACING or self.far[ln]:
                    k = PLAIN
                if k == BARRICADE and not ((self.jok[ln] & 1) and self.since[ln] <= BARRICADE_AFTER):
                    k = PLAIN
                if k in HOLES and ln < LANES - 1:       # upper-lane pit waits for the lane under it
                    if SLIPPED_WAIT and not (self.jok[ln] & 0x80):
                        self.jok[ln] |= 0x80 | (k << 1)
                    k = PLAIN
                kinds[ln] = k
            for ln in (1, 0):                           # keep a waiting pair's two lanes clear
                if self.jok[ln] & 0x80:
                    kinds[ln] = PLAIN
                    kinds[ln + 1] = PLAIN
        entered = [False] * LANES
        for ln in range(LANES):                         # a junction's far end is plain rail
            if kinds[ln] in (JUP, JDOWN):
                to = ln - 1 if kinds[ln] == JUP else ln + 1
                kinds[to] = PLAIN
                entered[to] = True
        if not in_quiet:                                # fire a waiting pair when both lanes are clear
            s4 = sum(1 << ln for ln in range(LANES) if entered[ln])
            for ln in (1, 0):
                if (self.jok[ln] & 0x80) and self.since[ln] >= SPACING and self.since[ln + 1] >= SPACING \
                        and not (self.far[ln] | self.far[ln + 1] | kinds[ln + 1] | s4):
                    kinds[ln] = (self.jok[ln] & 0x7E) >> 1
                    kinds[ln + 1] = BEAM
                    self.jok[ln] = 0
        for ln in range(LANES):
            if self.far[ln]:
                self.far[ln] -= 1
            if entered[ln]:
                self.far[ln] = FAR_END - 1
            k = kinds[ln]
            if k != PLAIN:
                self.since[ln] = 0
                self.jok[ln] = (self.jok[ln] & 0xFE) | (1 if k in (JUP, JDOWN) else 0)
            if entered[ln]:
                self.jok[ln] &= 0xFE
            self.since[ln] = min(255, self.since[ln] + 1)
        self.seg += 1
        return kinds


def make_line(seed, n=LINE, cap=True):
    """-> n segments, each three kinds. With cap False the opening and the
    plain end are left out, for the long walk."""
    g = Gen(seed)
    return [g.next(cap, n) for _ in range(n)]


def speed_at(px):
    """The speed at a distance, as the cartridge's speed byte has it by then."""
    return min(SPEED_TOP, SPEED_START + SPEED_STEP * ((px >> 5) // 16))


def counts(line):
    n = [0] * 9
    for seg in line:
        for k in seg:
            n[k] += 1
    return n


def bcd_add1(v):
    """A 16-bit BCD count, plus one."""
    out, carry, shift = 0, 1, 0
    while shift < 16:
        d = (v >> shift & 15) + carry
        carry = d > 9
        out |= (d - 10 if carry else d) << shift
        shift += 4
    return out


def sleeper_pixels(phase):
    """The sleepers' row: 8 pixels on and 8 off from x 16 to 143, at a phase."""
    key = ("sleepers", phase)
    if key not in PF_PIXELS:
        PF_PIXELS[key] = sum(1 << x for x in range(16, 144) if ((x - 16) // 4 + phase) % 4 < 2)
    return PF_PIXELS[key]


def pf_pixels(byte):
    """The playfield's pixels for a PF1 and PF2 byte, reflected, PF0 clear: a 160-bit mask."""
    if byte not in PF_PIXELS:
        m = 0
        for x in range(160):
            h = x if x < 80 else 159 - x
            if 16 <= h < 48 and byte >> (7 - (h - 16) // 4) & 1 or 48 <= h < 80 and byte >> ((h - 48) // 4) & 1:
                m |= 1 << x
        PF_PIXELS[byte] = m
    return PF_PIXELS[byte]


def p0_pixels(bits, x=CART_X):
    m = 0
    for i in range(8):
        if bits >> (7 - i) & 1:
            m |= 3 << (x + 1 + 2 * i)
    return m


def p1_pixels(x, nus, bits):
    w = WIDTH.get(nus, 8) // 8
    late = 1 if nus in (5, 7) else 0
    m = 0
    for c in COPIES[nus]:
        for i in range(8):
            if bits >> (7 - i) & 1:
                for d in range(w):
                    m |= 1 << ((x + late + c + i * w + d) % 160)
    return m & ~0xFF                                    # HMOVE blanks pixels 0 to 7


def touch_kernel(cartG, pose, objX, laneK, cartX=CART_X, sleep=0):
    """The byte the ROM makes from the latches, for a picture with no ghost:
    $80 player 0 touched the playfield, $40 it touched a lane's object."""
    hit = 0
    pic = CART[pose]
    for lane in range(LANES):
        off = cartG - 28 * lane
        if not 0 <= off <= 36:
            continue
        kind, nus, x = laneK[lane] >> 3, laneK[lane] & 7, objX[lane]
        obj = PICS[kind]
        for y in range(27, -1, -1):
            r = y + off - 27
            if not 0 <= r < 10 or not pic[r]:
                continue
            p0 = p0_pixels(pic[r], cartX)
            for yy in (y, y - 1):                       # line B of pair y, line A of the pair under it
                if yy < 0:
                    if lane < LANES - 1:                # the next lane's reposition pair: rock, no object
                        hit |= 0x80 if p0 & pf_pixels(0xFF) else 0
                    continue
                if yy == 27:                            # the reposition pair: rock, no object
                    hit |= 0x80 if p0 & pf_pixels(0xFF) else 0
                    continue
                hit |= 0x80 if p0 & (sleeper_pixels(sleep) if yy == 4 else pf_pixels(ROW_PF[yy])) else 0
                if obj[yy] and p0 & p1_pixels(x, nus, obj[yy]):
                    hit |= 0x40
    return hit


class Game:
    FIELDS = ("variation", "gState", "timer", "frameCnt", "swPrev", "inPrev", "slotK", "slotX", "posF", "px",
              "speed", "lane", "dest", "slide", "air", "wait", "upMem", "fireMem", "grace", "crashLane", "seg",
              "gems", "lanterns", "junctions", "nudF", "nudP", "nvel", "cartG", "cartX", "sleep", "pose", "objX",
              "laneK", "mask", "digs")
    __slots__ = FIELDS + ("gen", "decided")

    def __init__(self, variation=0):
        self.variation, self.gState, self.timer, self.frameCnt, self.swPrev, self.inPrev = variation, WAIT, 0, 0, 0, 0
        self.crashLane = 0
        self.new_run(WAIT)

    def copy(self):
        g = Game.__new__(Game)
        for f in Game.FIELDS:
            v = getattr(self, f)
            setattr(g, f, list(v) if isinstance(v, list) else v)
        g.gen = self.gen.copy()
        g.decided = False
        return g

    def key(self):
        return (self.posF, self.px, self.lane, self.dest, self.slide, self.air, self.wait, self.upMem, self.fireMem,
                self.grace, self.inPrev, self.pose, tuple(self.slotK), self.gState, self.nudF, self.nudP, self.nvel)

    # ---- a run ----
    def new_run(self, state):
        self.gen = Gen(SEEDS[self.variation])
        self.slotK, self.slotX = [PLAIN] * LANES, [0] * LANES
        self.posF = self.px = 0
        self.speed = SPEED_START
        self.lane = self.dest = START_LANE
        self.slide = self.air = self.wait = self.upMem = self.fireMem = self.grace = 0
        self.seg = self.gems = self.lanterns = self.junctions = 0
        self.nudF = self.nudP = self.nvel = 0
        self.pose, self.timer, self.gState = 0, 0, state
        self.generate()
        self.prepare()

    def generate(self):
        """One segment a frame at most, as the cartridge has time for."""
        if self.gen.seg * SEG <= self.px + 111:
            s = self.gen.seg
            kinds = self.gen.next()
            for ln in range(LANES):
                if kinds[ln] != PLAIN:
                    self.slotK[ln], self.slotX[ln] = kinds[ln], s * SEG

    def crash(self):
        self.gState, self.timer, self.crashLane = CRASH, CRASH_FRAMES, self.lane

    # ---- a frame of overscan ----
    def frame(self, hit, up=False, down=False, fire=False, reset=False, select=False, left=False, right=False):
        self.frameCnt = (self.frameCnt + 1) & 0xFF
        held = int(reset) | int(select) << 1           # switches.inc
        pressed = (held ^ self.swPrev) & held
        self.swPrev = held
        fire_now = fire and not self.inPrev & 0x80
        up_now = up and not self.inPrev & 0x40
        self.inPrev = int(fire) << 7 | int(up) << 6
        if pressed & 1:
            self.new_run(PLAY)
            return
        if pressed & 2:
            self.variation = (self.variation + 1) & 3
            self.new_run(WAIT)
            return
        if self.gState in (WAIT, OVER):
            if fire_now:
                self.new_run(PLAY)
                return
        elif self.gState == CRASH:
            self.timer -= 1
            if self.timer == 0:
                self.gState = OVER
        else:
            self.decided = False
            self.ride(hit, up_now, down, fire_now, left, right)
            if not self.decided:                        # a frame that decides a jump makes no segment:
                self.generate()                         # overscan has too little time for both
        self.prepare()

    def edge(self):
        """Where the cart's back must be when its front wheel reaches the hole in its lane."""
        return self.slotX[self.lane] + HOLE[self.slotK[self.lane]][0] - WHEEL_FRONT

    def ride(self, hit, up_now, down, fire_now, left=False, right=False):
        sp, v = self.px, self.speed                     # the scroll
        d = sp + self.nudP                              # the cart's back on the track: the scroll and the nudge
        if fire_now:
            self.fireMem = FIRE_EARLY
        elif self.fireMem:
            self.fireMem -= 1
        if up_now:
            self.upMem = JUMP_EARLY
        elif self.upMem:
            self.upMem -= 1
        riding = self.slide == 0 and self.air == 0
        k = self.slotK[self.lane]
        over_hole = False
        if self.slide == 0 and hit & 0x40:
            if k in HOLES:
                over_hole = riding
            elif k in (BEAM, BARRICADE):
                self.crash()
                return
            elif k in (LANTERN, GEM):
                self.slotK[self.lane] = PLAIN
                if k == GEM:
                    self.gems += 1
                else:
                    self.lanterns += 1
        if over_hole:
            self.grace += 1
            if self.grace > LATE_GRACE:
                self.crash()
                return
        else:
            self.grace = 0
        if riding and self.upMem and not self.wait:
            self.upMem, self.decided = 0, True
            if k in HOLES:
                e = self.edge()
                ahead = (e << 8) - (d << 8 | self.posF)  # to the edge, with the fraction
                if 0 < ahead <= JUMP_EARLY * v and d + JUMP_PX + WHEEL_BACK < self.slotX[self.lane] + HOLE[k][1]:
                    self.wait = 1                       # too early: jump at the edge
            if not self.wait:
                self.air = JUMP_PX * 256
        if self.wait and riding and ((d << 8 | self.posF) + v) >> 8 >= self.edge():
            self.air, self.wait = JUMP_PX * 256, 0
        pos = (sp << 8 | self.posF) + v                 # the move
        self.px, self.posF = pos >> 8, pos & 0xFF
        if self.air:
            self.air = max(0, self.air - v)
        if self.slide:
            self.slide -= 1
            if self.slide == 0:
                self.lane = self.dest
        self.nudge(left, right)
        if self.px >> 5 != sp >> 5:                     # a new segment under the scroll
            self.seg = bcd_add1(self.seg)
            s = self.px >> 5
            if s & 15 == 0:
                self.speed = min(SPEED_TOP, self.speed + SPEED_STEP)
            if s >= LINE:
                self.gState = OVER                      # daylight
        k = self.slotK[self.lane]
        if self.slide == 0 and k in (JUP, JDOWN):
            ramp = self.slotX[self.lane] + RAMP
            if d + MID < ramp <= self.px + self.nudP + MID:
                self.junctions += 1
                if self.air == 0 and self.fireMem:
                    self.dest = self.lane - 1 if k == JUP else self.lane + 1
                    self.slide, self.fireMem, self.wait = LANE_CHANGE, 0, 0
        self.pose = 1 if down and self.slide == 0 and self.air == 0 else 0

    def nudge(self, left, right):
        """Left and right move the cart along its lane, with weight: its speed
        builds toward the stick's, and when the stick is let go it drifts
        back to its rest place."""
        if right:
            target = NUDGE_TOP
        elif left:
            target = -NUDGE_TOP
        else:
            target = -NUDGE_DRIFT if self.nudP or self.nudF else 0
        diff = target - self.nvel
        if diff > 0:
            self.nvel = target if diff < NUDGE_ACC else self.nvel + NUDGE_ACC
        elif diff < 0:
            self.nvel = target if diff >= -NUDGE_ACC else self.nvel - NUDGE_ACC
        n = (self.nudP << 8 | self.nudF) + self.nvel * 4
        if n < 0:
            n, self.nvel = 0, 0
        elif n > NUDGE_RANGE << 8:
            n, self.nvel = NUDGE_RANGE << 8, 0
        self.nudP, self.nudF = n >> 8, n & 0xFF

    # ---- the kernel's inputs ----
    def prepare(self):
        g0 = 28 * self.lane + RIDE
        if self.slide:
            step = SLIDE_G[LANE_CHANGE - self.slide]
            self.cartG = g0 + step if self.dest > self.lane else g0 - step
        else:
            self.cartG = g0 - JUMP_ARC[self.air >> 10]
        self.cartX = CART_X + self.nudP
        self.sleep = (self.px >> 2) & 3
        self.objX, self.laneK = [0] * LANES, [0] * LANES
        for ln in range(LANES):
            k = self.slotK[ln]
            if k == PLAIN:
                continue
            x = self.slotX[ln] + OFF[k] - self.px + 32
            if k in HOLES:
                if -16 < x < 144:
                    self.objX[ln], self.laneK[ln] = x % 160, k << 3 | NUS[k]
            else:
                late = 1 if NUS[k] else 0
                if x + late >= 16 and x + late + WIDTH[NUS[k]] <= 144:
                    self.objX[ln], self.laneK[ln] = x, k << 3 | NUS[k]
        self.mask = [0xFF] * LANES
        if self.gState == CRASH and self.timer & 8:
            self.mask[self.crashLane] = 0
        self.digs = [self.seg >> 12 & 15, self.seg >> 8 & 15, self.seg >> 4 & 15, self.seg & 15, 10,
                     self.variation + 1]

    def touch(self):
        return touch_kernel(self.cartG, self.pose, self.objX, self.laneK, self.cartX, self.sleep)


def main():
    game = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    line = make_line(SEEDS[game - 1])
    n = counts(line)
    print(f"game {game}, seed ${SEEDS[game - 1]:04X}: " + ", ".join(f"{NAMES[k]} {n[k]}" for k in range(1, 9)))


if __name__ == "__main__":
    main()
