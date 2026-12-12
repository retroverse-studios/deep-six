#!/usr/bin/env python3
"""Rail Ghost's rules, as the cartridge plays them: the model.

    python3 tools/railghost_model.py [game]      prints the line's counts

Every field of Game is a byte, or a few, of the cartridge's RAM, and
frame() does what overscan's logic does, in the same order, so gate 8 can
compare the two after every frame. The numbers the author tunes are read
from src/tune.inc, the one place they live.

ONE TRACK (decisions 71 and 72). The cart rides one rail in a tunnel and
jumps the pits, ducks where the roof dips and dodges the bats.

THE LINE. 400 segments of 32 pixels, made a segment at a time from the
series' 16-bit LFSR, shared/rand.inc's Rand16. The seed is fixed per game
number. The low byte's three low bits are the segment's code:

    0 plain   1 gap   2 a dip in the roof   3 and 4 a bat   5 and 6 fuel   7 plain

The rules, in the order Gen.next() runs them:
  - a gap is a double gap when bit 1 of the high byte is set
  - a bat is a high bat, which the cart ducks, when bit 0 is set, and a low
    bat, which it jumps, when it is clear
  - the game keeps a fuel roll when (hi >> 4) & 7 is under its FUEL_KEEP
    eighths, and a bat when (hi >> 2) & 3 is under its BAT_KEEP quarters
  - the cap by distance, the teaching opening: plain rail to segment 7,
    gaps and fuel from 8, dips from 16, bats and double gaps from 24
  - the last four segments are plain
  - the stretch, 0 to 3, from the segment's number: 0 to 63, 64 to 127,
    128 to 255, and 256 on. The line gets harder by the stretch
  - spacing. The kernel draws two things at once: a pit, and one thing in
    the air (a dip, a bat or bats, or a flame). Pits are at least SPACING
    segments apart, and so are things in the air. A pit and a thing in the
    air are at least MIX[stretch] segments apart: SPACING in the first
    stretch, so the two are never on the screen together there, and closer
    in each stretch after it. But what the cart ducks cannot come straight
    after a pit, which it jumps: a dip is at least DIP_AFTER_PIT segments
    after one and a bat BAT_AFTER_PIT
  - bats come in company: bits 3 and 4 of the low byte are how, 0 one bat,
    1 two close, 2 two a segment apart, 3 three close, and a number over
    the stretch's is one bat
A segment is made when it reaches the right of the screen, one a frame at
most, and its object then takes its slot, the pit's or the air's. A new
run starts with one segment made and catches up on plain rail in its first
three frames.

THE CART, a frame at a time, as ride() runs it. Its back on the track is
the scroll, which speed alone moves, and the nudge, which left and right
move from its rest place to NUDGE_RANGE pixels in front:
  - up pressed is remembered for JUMP_EARLY frames
  - the lamp burns down, and a spare wick relights it when it goes out
  - the ghost, a pale cart behind, comes nearer or drops back by a rate
    set by the fuel, GHOST_RATE. Its gap to the cart's back closed, the run
    is over
  - the collision latches of the frame just drawn, read twice: above the
    rail for the thing in the air, and under the band for the pit. A dip
    or a bat touched ends the run. Fuel touched is taken: FUEL_ADD more,
    and a dead lamp lit. Its wheels on a pit, while it rides, for more than
    LATE_GRACE frames running, and it falls
  - up on the rail jumps, unless a pit is near enough ahead that a jump
    now would land in it: then the jump waits for the edge, where the front
    wheel would reach the pit. In the late grace a jump goes at once
  - the cart moves by the speed. A jump's distance runs down by it, so a
    jump is JUMP_PX pixels long at every speed
  - each 4 pixels of the scroll, the roof's teeth move a column, and a new
    column comes in at the right, its length from the roof's own LFSR
  - the nudge: its speed builds toward the stick's by NUDGE_ACC a frame, up
    to NUDGE_TOP 64ths of a pixel a frame, and with the stick let go the
    cart drifts back at NUDGE_DRIFT
  - each new segment adds 2 to the bar's count, and each 25 there fills
    one more of the bar's 32 columns, so it is full at the mouth. Every
    16th segment raises the speed, and the 400th is daylight
  - bats fly toward the cart BAT_SPEED pixels a frame faster than the
    track
  - a pit or a dip one segment ahead of the cart sounds its warning, and a
    bat BAT_WARN pixels ahead
  - bats go once they are well off the left of the screen

THE PICTURE. prepare() makes the kernel's inputs: the cart's height and x,
the sleepers' phase, the lamp's lit columns, the thing in the air, its x,
copies and picture's pointer, the pit, its x and its pointer, the track's
light and the sound. The edge rule: a thing in the air is shown only while
it is wholly between x 16 and 143, so it appears whole at the right of the
rail and goes whole at the left. A pit is black and is shown at every x.
Bats are shown only inside the lamp's light. The roof and its dips are
rock, and always show. The ghost is drawn on odd frames of a run while it
is on the screen, in the cart's place: those frames' latches are the
ghost's, so the cartridge keeps the last cart frame's, and so does
frame(). touch() works out from the picture's pixels what the collision
latches will read, as the kernel draws it, and tools/lane_sweep.py checks
it against Gopher2600's latches.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_tables as mt  # noqa: E402

T = mt.tune()
SPACING = T["SPACING"]
MIX = [SPACING, T["MIX_1"], T["MIX_2"], T["MIX_3"]]     # a pit and a thing in the air, by the stretch
SPEED_START, SPEED_STEP, SPEED_TOP = T["SPEED_START"], T["SPEED_STEP"], T["SPEED_TOP"]
JUMP_PX, JUMP_EARLY, LATE_GRACE, CRASH_FRAMES = T["JUMP_PX"], T["JUMP_EARLY"], T["LATE_GRACE"], T["CRASH_FRAMES"]
NUDGE_RANGE, NUDGE_TOP, NUDGE_ACC, NUDGE_DRIFT = T["NUDGE_RANGE"], T["NUDGE_TOP"], T["NUDGE_ACC"], T["NUDGE_DRIFT"]
FUEL_TICK, FUEL_ADD = T["FUEL_TICK"], T["FUEL_ADD"]
GAMES = 3                               # easy, normal and hard
FUEL_KEEP = [T[f"FUEL_KEEP_{g}"] for g in range(1, GAMES + 1)]   # eighths of the fuel rolls each game keeps
BAT_KEEP = [T[f"BAT_KEEP_{g}"] for g in range(1, GAMES + 1)]     # quarters of the bat rolls
BAT_SPEED = [T[f"BAT_SPEED_{g}"] for g in range(1, GAMES + 1)]   # pixels a frame toward the cart
WICKS = [T[f"WICKS_{g}"] for g in range(1, GAMES + 1)]
WICK_FUEL = T["WICK_FUEL"]
BAT_WARN = T["BAT_WARN"]
HEARTS, GHOST_CRASH, GHOST_BACK = T["HEARTS"], T["GHOST_CRASH"], T["GHOST_BACK"]
NUDGE_REST = T["NUDGE_REST"]
BAT_EARLY = T["BAT_EARLY"]                # segments the bats fly at half speed for
GHOST_RATE = [-T[f"GHOST_C{i}"] for i in range(4)] + [T[f"GHOST_O{i}"] for i in range(4, 8)]
GHOST_START = T["GHOST_START"]
JUMP_ARC = mt.jump_arc(T)

SEG, LINE = 32, 400
RIDE = 21                               # the wheels' pair, 21 below the band's top
SEEDS = [0xF14C, 0xD260, 0x1A04]                # games 1 to 3, from tools/find_seeds.py

PLAIN, GAP, LOW, BATL, BATH, GAP2, GEM, CANOPY = range(8)
NAMES = ["plain", "gap", "dip", "low bat", "high bat", "double gap", "fuel", "canopy"]
CANOPY_X = 104                          # where the canopy hangs when a run rides out
CODE = [PLAIN, GAP, LOW, BATL, BATL, GEM, GEM, PLAIN]   # the LFSR's three bits, before the rules
HOLES = (GAP, GAP2)
BATS = (BATL, BATH)
DEADLY = (LOW, BATL, BATH)              # touched, the run ends
DARK = (BATL, BATH)                     # shown only inside the lamp's light
AIR, PIT = 0, 1                         # the two slots
# What the cart ducks cannot come straight after a pit, which it jumps: a dip at least 2 segments
# after one, and a high bat, which flies to meet the cart, at least 4.
AFTER_PIT = [0, 0, T["DIP_AFTER_PIT"], T["BAT_AFTER_PIT"], T["BAT_AFTER_PIT"], 0, 0, 0]
FROM = {PLAIN: 0, GAP: 8, GEM: 8, LOW: 16, BATL: 24, BATH: 24, GAP2: 24}
LAST_PLAIN = 4
LIGHT_MASK = [0x00, 0xF1, 0xF3, 0xF7, 0xFF]

# Channel 0 warnings. warn byte: (warn_kind << 4) | frames_left. 1 gap (high
# blip), 2 double gap (higher), 3 low hazard (low blip), 4 low bat and 5 high
# bat (a squeak twice, silent on frames 5 to 7 left).
WARN_INIT = {GAP: 0x16, GAP2: 0x26, LOW: 0x36, BATL: 0x4A, BATH: 0x5A}
WARN_C = [0, 4, 4, 12, 4, 4]
WARN_F = [0, 8, 5, 22, 6, 2]
WARN_V = [0, 12, 12, 12, 10, 10]

# Each kind's picture: where it starts in its segment, and its NUSIZ1. A
# player twice or four times as wide is drawn a pixel right of its place.
OFF = [0, 0, 0, 12, 12, 0, 12, 0]
NUS = [0, 7, 7, 0, 0, 7, 0, 5]
WIDTH = {0: 8, 1: 24, 2: 40, 3: 40, 5: 16, 7: 32}             # by NUSIZ1: the copies' span, or four times as wide
ROOF_SEED = 0xA7                        # the roof's own LFSR, at power-on
BAR_STEP, BAR_FULL = 2, 25              # the bar: 2 a segment, a column every 25
HOLE = {GAP: (9, 25), GAP2: (1, 33)}    # a hole's pixels, from its segment's start
WHEEL_BACK, WHEEL_FRONT = 5, 12         # the wheels' pixels, from the cart's back: 5, 6, 11, 12
MID = 8                                 # the cart's middle

WAIT, PLAY, CRASH, OVER = range(4)

# The picture, as the kernel draws it (src/kernel.inc, src/gfx.inc, src/main.asm).
CART_X = 32
CART = [[0b00100100, 0b01111110, 0xFF, 0xFF, 0b01110011, 0b11111011, 0b01110000, 0b11001000, 0b11111000,
         0b01110000],
        [0b00100100, 0b01111110, 0xFF, 0xFF, 0b01110011, 0b11001011, 0b11111000, 0b01110000, 0, 0]]
ROW_PF = [0] + [0xFF] * 3 + [0xAA, 0xFF] + [0] * 21      # by pair: rock, sleepers, rail, tunnel to 26
OBJ_BUF, OBJ_AT = mt.layout(T)                          # the objects' page: pictures by pointer
BAT_PTR = [OBJ_AT["BatA"], OBJ_AT["BatB"]]
BEAM_FROM = 8                           # the beam's lowest row of the band
BAT_HIGH, BAT_BOB = mt.BAT_HIGH, mt.BAT_BOB
PIC_AT = [OBJ_AT[name] for _, name, _ in mt.KINDS]      # KindPic: each kind's pointer
COPIES = {0: [0], 1: [0, 16], 2: [0, 32], 3: [0, 16, 32], 4: [0, 64], 5: [0], 6: [0, 32, 64], 7: [0]}
PF_PIXELS = {}
BEAM_STEPS = mt.beam_steps(T)                   # columns in front of the cart a row starts, by its row 0 to 20
BEAM_COL = [0x42, 0x36, 0x2A, 0x16]             # the beam's colour by fuel / 64 (main.asm's BeamCol)


def rand16(lo, hi):
    """shared/rand.inc's Rand16: a 16-bit Galois LFSR, taps $B400."""
    c1 = hi & 1
    hi >>= 1
    c2 = lo & 1
    lo = (lo >> 1) | (c1 << 7)
    if c2:
        hi ^= 0xB4
    return lo, hi


def stretch(s):
    """The stretch a segment is in, 0 to 3: the line gets harder by it."""
    return 3 if s >= 256 else (0, 1, 2, 2)[s >> 6]


class Gen:
    """The generator's bytes: the LFSR, the next segment, segments since the
    last thing in the air and since the last pit, and the game's shares of
    fuel and bats."""
    __slots__ = ("lo", "hi", "seg", "since", "keep", "bats")

    def __init__(self, seed=0, keep=4, bats=4):
        self.lo, self.hi, self.seg, self.keep, self.bats = seed & 0xFF, seed >> 8, 0, keep, bats
        self.since = [255, 255]

    def copy(self):
        g = Gen.__new__(Gen)
        g.lo, g.hi, g.seg, g.keep, g.bats = self.lo, self.hi, self.seg, self.keep, self.bats
        g.since = list(self.since)
        return g

    def next(self, cap=True, n=LINE):
        """-> (the segment's kind, a bat's company 0 to 3)."""
        s = self.seg
        self.lo, self.hi = lo, hi = rand16(self.lo, self.hi)
        k = CODE[lo & 7]
        if k == GAP and hi & 2:
            k = GAP2
        if k == BATL and hi & 1:
            k = BATH
        if k == GEM and (hi >> 4) & 7 >= self.keep:
            k = PLAIN
        if k in BATS and (hi >> 2) & 3 >= self.bats:
            k = PLAIN
        if cap and (s < FROM[k] or s >= n - LAST_PLAIN):
            k = PLAIN
        q = stretch(s)
        if k != PLAIN:
            mine, other = (PIT, AIR) if k in HOLES else (AIR, PIT)
            if self.since[mine] < SPACING or self.since[other] < max(MIX[q], AFTER_PIT[k]):
                k = PLAIN
        c = 0
        if k in BATS:
            c = (lo >> 3) & 3
            if c > q:
                c = 0
            if k == BATL:                               # low bats, which the cart jumps, come one at a
                c = 0                                   # time: a jump over two has two frames to start in
        if k != PLAIN:
            self.since[PIT if k in HOLES else AIR] = 0
        self.since = [min(255, v + 1) for v in self.since]
        self.seg += 1
        return k, c


def make_line(seed, n=LINE, cap=True, keep=4, bats=4):
    """-> n segments' kinds. With cap False the opening and the plain end are
    left out, for the long walk."""
    return [k for k, _ in make_line2(seed, n, cap, keep, bats)]


def make_line2(seed, n=LINE, cap=True, keep=4, bats=4):
    """-> n segments, each (kind, a bat's company)."""
    g = Gen(seed, keep, bats)
    return [g.next(cap, n) for _ in range(n)]


def line_of(game):
    """Game 1 to 4's line, with its seed and its shares of fuel and bats."""
    return make_line(SEEDS[game - 1], keep=FUEL_KEEP[game - 1], bats=BAT_KEEP[game - 1])


def line2_of(game):
    return make_line2(SEEDS[game - 1], keep=FUEL_KEEP[game - 1], bats=BAT_KEEP[game - 1])


def speed_at(px):
    """The speed at a distance, as the cartridge's speed byte has it by then."""
    return min(SPEED_TOP, SPEED_START + SPEED_STEP * ((px >> 5) // 16))


def counts(line):
    n = [0] * 9
    for k in line:
        n[k] += 1
    return n


def bcd_sub1(v):
    """A 16-bit BCD count, less one."""
    out, borrow, shift = 0, 1, 0
    while shift < 16:
        d = (v >> shift & 15) - borrow
        borrow = d < 0
        out |= (d + 10 if borrow else d) << shift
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
    w = 4 if nus == 7 else 2 if nus == 5 else 1
    late = 1 if nus in (5, 7) else 0
    m = 0
    for c in COPIES[nus]:
        for i in range(8):
            if bits >> (7 - i) & 1:
                for d in range(w):
                    m |= 1 << ((x + late + c + i * w + d) % 160)
    return m & ~0xFF                                    # HMOVE blanks pixels 0 to 7


def lit_mask_pixels(litLo, litHi):
    """The 160-bit playfield mask for lit blocks [litLo .. litHi] (0..31, 4 px each from x 16)."""
    key = ("lit", litLo, litHi)
    if key not in PF_PIXELS:
        m = 0
        for b in range(litLo, litHi + 1):
            if b < litHi - 4 or b % 2 == 0:             # the last five columns dithered: the light fades
                m |= 0xF << (16 + 4 * b)
        PF_PIXELS[key] = m
    return PF_PIXELS[key]


def object_row(ptr, y):
    """Player 1's row on pair y, read at its pointer in the objects' page."""
    return OBJ_BUF[ptr + y] if 0 <= ptr + y < len(OBJ_BUF) else 0


def bat_pointer(k, slot_x, frame_cnt):
    """A bat's picture pointer: its flap by the frame count, eight frames
    each, read lower for a higher bat, and a row lower again every other 16
    pixels it flies, so it bobs."""
    rows = (BAT_HIGH if k == BATH else 0) + ((slot_x >> 4) & 1)
    return BAT_PTR[(frame_cnt >> 3) & 1] - rows


def beam(cartG, cartX, litLo, litHi, fuel):
    """The lamp's beam as the kernel draws it (decision 72), on the second
    line of each pair only. -> ({pair y: the lit columns}, its colour). On
    tunnel rows 26 to 8: a cart row r = y + cartG - 27 from 1 to 20 is lit
    from BEAM_STEPS[r] columns in front of the cart's front, the first
    column clear of it, to the end of the lamp's light with its dithered
    tip: a cone opening out from the lamp."""
    col = BEAM_COL[fuel >> 6] if fuel else 0
    front = (cartX + 4) >> 2
    rows = {}
    for y in range(BEAM_FROM, 27):
        r = y + cartG - 27
        if 0 <= r < len(BEAM_STEPS) and BEAM_STEPS[r] is not None:
            start = front + BEAM_STEPS[r]
            if start <= 32:                             # the kernel draws the row, though it may be empty
                rows[y] = {c for c in range(max(start, 8), 32)
                           if litLo <= c <= litHi and (c < litHi - 4 or c % 2 == 0)}
    return rows, col


def touch_kernel(cartG, pose, objX, laneK, objPtr, pitX, pitPtr, cartX=CART_X, sleep=0, litLo=0, litHi=31):
    """What the ROM reads from the latches: $80 player 0 touched the
    playfield on or under the rail, $40 it touched the pit, $20 the thing
    in the air. The latches are read and cleared on the second reposition
    pair, 6, so what is above it is the air's and what is under it the
    pit's. The beam never reaches the cart."""
    hit = 0
    pic = CART[pose]
    lm = lit_mask_pixels(litLo, litHi)
    nus = laneK & 7
    for y in range(27, -1, -1):
        r = y + cartG - 27
        if not 0 <= r < 10 or not pic[r]:
            continue
        p0 = p0_pixels(pic[r], cartX)
        for yy in (y, y - 1):                           # line B of pair y, line A of the pair under it
            if yy < 0 or yy == 27 or yy == 6:           # the seam and the reposition pairs: nothing to touch
                continue
            if yy > 6:
                row = object_row(objPtr, yy)            # its row 26 is on the roof's teeth too, where the
                if row and laneK and p0 & p1_pixels(objX, nus, row):   # cart's row is the same
                    hit |= 0x20
            else:
                pf = (sleeper_pixels(sleep) if yy == 4 else pf_pixels(ROW_PF[yy])) & lm
                hit |= 0x80 if p0 & pf else 0
                row = object_row(pitPtr, yy)
                if row and p0 & p1_pixels(pitX, 7, row):
                    hit |= 0x40
    return hit


class Game:
    FIELDS = ("variation", "gState", "timer", "frameCnt", "swPrev", "inPrev", "slotK", "slotX", "slotN", "posF",
              "px", "speed", "air", "wait", "upMem", "grace", "fuel", "fuelTick", "wicks", "warn",
              "nudF", "nudP", "nvel", "ghostD", "ghostF", "hit", "cartG", "cartX", "sleep", "pose", "litLo",
              "litHi", "objX", "laneK", "objPtr", "pitX", "pitPtr", "mask", "ghostOn", "ghostX", "audc0",
              "audf0", "audv0", "pf", "roofR", "barAcc", "hearts")
    __slots__ = FIELDS + ("gen", "decided")

    def __init__(self, variation=0):
        self.variation, self.gState, self.timer, self.frameCnt, self.swPrev, self.inPrev = variation, WAIT, 0, 0, 0, 0
        self.hit = 0
        self.pf, self.roofR = [0] * 16, ROOF_SEED       # at power-on the roof's teeth fill the screen
        for _ in range(32):
            self.roof_step()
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
        return (self.posF, self.px, self.air, self.wait, self.upMem, self.grace, self.inPrev, self.pose,
                self.slotK[0], self.slotK[1], self.slotX[0], self.slotX[1], self.slotN, self.gState,
                self.nudF, self.nudP, self.nvel)

    # ---- a run ----
    def new_run(self, state):
        v = self.variation
        self.gen = Gen(SEEDS[v], FUEL_KEEP[v], BAT_KEEP[v])
        self.slotK, self.slotX, self.slotN = [PLAIN, PLAIN], [0, 0], 0
        self.posF = self.px = 0
        self.speed = SPEED_START
        self.air = self.wait = self.upMem = self.grace = 0
        self.fuelTick = self.warn = 0
        self.barAcc = 0                                 # the bar fills toward the mouth
        self.pf[3] = self.pf[7] = self.pf[11] = self.pf[15] = 0
        self.fuel = 255
        self.wicks = WICKS[v]
        self.hearts = HEARTS
        self.nudF, self.nudP, self.nvel = 0, NUDGE_REST, 0
        self.ghostD, self.ghostF = GHOST_START, 0
        self.pose, self.timer, self.gState = 0, 0, state
        self.frameCnt = 0                               # a bat's flaps and the ghost's frames count from here,
        self.generate()                                 # so a run is the same whenever it starts
        self.prepare()

    def take(self, s, k, c):
        """A new segment's object takes its slot."""
        if k in HOLES:
            self.slotK[PIT], self.slotX[PIT] = k, s * SEG
        elif k != PLAIN:
            self.slotK[AIR], self.slotX[AIR], self.slotN = k, s * SEG, c

    def generate(self):
        """One segment a frame at most, as the cartridge has time for."""
        if self.gen.seg * SEG <= self.px + 111:
            s = self.gen.seg
            k, c = self.gen.next()
            self.take(s, k, c)

    def ghost_gap(self):
        """How far behind the cart's rest place the ghost shows: an eighth of its gap."""
        return self.ghostD >> 3

    def caught(self):
        """The ghost touches the cart: its gap closed, or the cart nudged back to it."""
        return self.ghost_gap() + self.nudP <= NUDGE_REST

    def crash(self):
        """A heart is lost, to the track or to the ghost, and the track flashes."""
        self.hearts -= 1
        self.gState, self.timer, self.warn = CRASH, CRASH_FRAMES, 0

    def ride_on(self):
        """After the flash, with a heart left: the cart rides on from where it
        fell. The track is clear, and the generator's counts start again, so
        nothing comes for SPACING segments. The ghost is nearer."""
        self.slotK = [PLAIN, PLAIN]
        self.gen.since = [0, 0]
        self.air = self.wait = self.upMem = self.grace = 0
        g = self.ghostD
        if self.caught():                               # lost to the ghost: the cart at rest, the ghost back
            self.nudP, self.nudF, self.nvel = NUDGE_REST, 0, 0
            self.ghostD = GHOST_BACK
        else:
            self.ghostD = g - GHOST_CRASH if g >= GHOST_CRASH + 16 else min(g, 16)
        self.gState = PLAY

    def roof_step(self):
        """The roof's teeth move a column to the left, and a new column comes
        in at the right, 0 to 3 rows long, from the roof's own 8-bit LFSR.
        pf holds the playfield's four bytes, as the kernel writes them, PF1
        left, PF2 left, PF2 right and PF1 right, at 0, 4, 8 and 12 plus the
        row: 0 the lowest of the teeth's three rows, and 3 the bar."""
        r = self.roofR
        for _ in range(2):
            c, r = r & 1, r >> 1
            if c:
                r ^= 0xB8
        self.roofR = r
        h, t = r & 3, self.pf
        for row in (0, 1, 2):                           # a column of 3 reaches the lowest row
            c = int(h >= 3 - row)
            t[12 + row], c = t[12 + row] >> 1 | c << 7, t[12 + row] & 1
            t[8 + row], c = (t[8 + row] << 1 | c) & 0xFF, t[8 + row] >> 7
            t[4 + row], c = t[4 + row] >> 1 | c << 7, t[4 + row] & 1
            t[row] = (t[row] << 1 | c) & 0xFF

    def bar_step(self):
        """One more of the bar's 32 columns, from the left."""
        t, c = self.pf, 1
        t[3], c = t[3] >> 1 | c << 7, t[3] & 1
        t[7], c = (t[7] << 1 | c) & 0xFF, t[7] >> 7
        t[11], c = t[11] >> 1 | c << 7, t[11] & 1
        t[15] = (t[15] << 1 | c) & 0xFF

    # ---- a frame of overscan ----
    def frame(self, hit, up=False, down=False, fire=False, reset=False, select=False, left=False, right=False,
              left_a=False):
        card = self.gState == WAIT and self.frameCnt < 0x80     # the title card was drawn: no latches read
        if not self.ghostOn and not card:               # the latches of a ghost frame are the ghost's:
            self.hit = hit                              # the cartridge keeps the last cart frame's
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
            self.variation = (self.variation + 1) % GAMES
            self.new_run(WAIT)
            self.frameCnt = 0x80                        # the waiting screen first, then the title card
            return
        if self.gState in (WAIT, OVER):
            if fire_now:
                self.new_run(PLAY)
                return
        elif self.gState == CRASH:
            self.timer -= 1
            if self.timer == 0:
                if self.hearts:
                    self.ride_on()
                else:
                    self.gState = OVER
        else:
            self.decided = False
            self.ride(self.hit, up_now, down, left, right, left_a)
            if not self.decided:                        # a frame that decides a jump makes no segment:
                self.generate()                         # overscan has too little time for both
        self.prepare()

    def edge(self):
        """Where the cart's back must be when its front wheel reaches the pit."""
        return self.slotX[PIT] + HOLE[self.slotK[PIT]][0] - WHEEL_FRONT

    def ride(self, hit, up_now, down, left=False, right=False, left_a=False):
        sp, v = self.px, self.speed                     # the scroll
        d = sp + self.nudP                              # the cart's back on the track: the scroll and the nudge
        if up_now:
            self.upMem = JUMP_EARLY
        elif self.upMem:
            self.upMem -= 1
        self.fuelTick += 1                              # lamp burns down 1 every FUEL_TICK frames
        if self.fuelTick >= FUEL_TICK:
            self.fuelTick = 0
            if self.fuel:
                self.fuel -= 1
                if self.fuel == 0 and self.wicks:      # a spare wick relights it, once each
                    self.wicks -= 1
                    self.fuel = WICK_FUEL
        gap = (self.ghostD << 8 | self.ghostF) + GHOST_RATE[self.fuel >> 5]    # the ghost: nearer as the
        gap = max(0, min(0xFFFF, gap))                  # fuel runs low, further as it is high
        self.ghostD, self.ghostF = gap >> 8, gap & 0xFF
        if self.caught():                               # it has reached the cart
            self.crash()
            return
        riding = self.air == 0
        k, pk = self.slotK
        if hit & 0x20:                                  # the thing in the air
            if k in DEADLY:
                self.crash()
                return
            if k == GEM:                                # fuel flame: adds light and relights a dead lamp
                self.slotK[AIR] = PLAIN
                self.fuel = min(255, self.fuel + FUEL_ADD)
        if hit & 0x40 and pk in HOLES and riding:       # the wheels over the pit
            self.grace += 1
            if self.grace > LATE_GRACE:
                self.crash()
                return
        else:
            self.grace = 0
        if riding and self.upMem and not self.wait:
            self.upMem, self.decided = 0, True
            if pk in HOLES:
                e = self.edge()
                ahead = (e << 8) - (d << 8 | self.posF)  # to the edge, with the fraction
                if 0 < ahead <= JUMP_EARLY * v and d + JUMP_PX + WHEEL_BACK < self.slotX[PIT] + HOLE[pk][1]:
                    self.wait = 1                       # too early: jump at the edge
            if not self.wait:
                self.air = JUMP_PX * 256
        if self.wait and riding and ((d << 8 | self.posF) + v) >> 8 >= self.edge():
            self.air, self.wait = JUMP_PX * 256, 0
        pos = (sp << 8 | self.posF) + v                 # the move
        self.px, self.posF = pos >> 8, pos & 0xFF
        if self.air:
            self.air = max(0, self.air - v)
        if self.px >> 2 != sp >> 2:                     # the roof's teeth, a column every 4 pixels
            self.roof_step()
        self.nudge(left, right)
        if self.px >> 5 != sp >> 5:                     # a new segment under the scroll
            self.barAcc += BAR_STEP                     # the bar: 32 columns over the 400 segments
            if self.barAcc >= BAR_FULL:
                self.barAcc -= BAR_FULL
                self.bar_step()
            s = self.px >> 5
            if s & 15 == 0:
                self.speed = min(SPEED_TOP, self.speed + SPEED_STEP)
            if s >= LINE:
                self.gState, self.warn = OVER, 0        # daylight
        if self.warn & 0x0F:                            # tick active warning sound
            self.warn -= 1
            if not (self.warn & 0x0F):
                self.warn = 0
        k = self.slotK[AIR]
        d_new = self.px + self.nudP
        bs = BAT_SPEED[self.variation] if k in BATS else 0
        if self.px >> 5 < BAT_EARLY:                    # half speed early on: a pixel every other frame
            bs = (bs + (self.frameCnt & 1)) >> 1
        self.slotX[AIR] -= bs                           # bats fly at the cart
        for i in (PIT, AIR):                            # the warnings: a pit or a dip a segment ahead of
            ki, b = self.slotK[i], bs if i == AIR else 0   # the cart, a bat BAT_WARN pixels ahead
            if self.gState == PLAY and ki in WARN_INIT:
                trig = self.slotX[i] - (BAT_WARN if ki in BATS else SEG)
                if d - b < trig <= d_new and not (ki == GAP and left_a):
                    self.warn = WARN_INIT[ki]
        if k in BATS and self.slotX[AIR] + 64 < self.px:   # well off the left: gone
            self.slotK[AIR] = PLAIN
        self.pose = 1 if down and self.air == 0 else 0

    def nudge(self, left, right):
        """Left and right move the cart along the track, with weight: its speed
        builds toward the stick's, and when the stick is let go it drifts
        back to its rest place."""
        def side(n):                                    # 0 at rest, 1 in front of it, 2 behind
            return 0 if n == NUDGE_REST << 8 else 1 if n > NUDGE_REST << 8 else 2
        before = 0 if left or right else side(self.nudP << 8 | self.nudF)
        if right:
            target = NUDGE_TOP
        elif left:
            target = -NUDGE_TOP
        else:
            target = (0, -NUDGE_DRIFT, NUDGE_DRIFT)[before]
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
        if before and side(n) != before:                # let go, it stops at its rest place
            n, self.nvel = NUDGE_REST << 8, 0
        self.nudP, self.nudF = n >> 8, n & 0xFF

    # ---- the kernel's inputs ----
    def prepare(self):
        self.cartG = RIDE - JUMP_ARC[self.air >> 10]
        self.cartX = CART_X + self.nudP
        self.sleep = (self.px >> 2) & 3
        s = self.px >> 5
        day = min(4, (s - 392) // 2 + 1) if s >= 392 else 0
        if self.gState == CRASH or s >= 396:
            self.litLo, self.litHi = 0, 31
        else:
            cb = (self.cartX - 16) >> 2                 # cart's leftmost playfield block (4..12)
            boost = (s - 391) * 4 if s >= 392 else 0
            reach = 1 + (self.fuel >> 4) + (self.fuel >> 5) + boost
            self.litHi = min(31, cb + 3 + reach)
            self.litLo = 0                              # the rail shows back to the left of the rock
        light_x = 16 + (self.litHi + 1) * 4             # right edge of the lit playfield (52..144)
        self.objX, self.laneK, self.objPtr = 0, 0, PIC_AT[PLAIN]
        k = self.slotK[AIR]
        if k != PLAIN:                                  # the thing in the air: whole, or not at all
            x = self.slotX[AIR] + OFF[k] - self.px + 32
            nus = self.slotN if k in BATS else NUS[k]
            late = 1 if nus == 7 else 0
            if x + late >= 16 and x + late + WIDTH[nus] <= 144 and (k not in DARK or x < light_x):
                self.objX, self.laneK = x, k << 3 | nus
                self.objPtr = bat_pointer(k, self.slotX[AIR], self.frameCnt) if k in BATS else PIC_AT[k]
        if self.gState == OVER and self.hearts:                 # ridden out: the canopy at the mine's mouth
            self.objX, self.laneK, self.objPtr = CANOPY_X, CANOPY << 3 | NUS[CANOPY], PIC_AT[CANOPY]
        self.pitX, self.pitPtr = 0, PIC_AT[PLAIN]
        pk = self.slotK[PIT]
        if pk != PLAIN:                                 # the pit: black, at every x
            x = self.slotX[PIT] - self.px + 32
            if -16 < x < 144:
                self.pitX, self.pitPtr = x % 160, PIC_AT[pk]
        self.ghostX = CART_X + NUDGE_REST - 15 - self.ghost_gap()   # the ghost: always on the screen, on
        self.ghostOn = self.gState == PLAY and self.frameCnt & (3 if self.ghostD >= 128 else 1) == 1  # odd
        #                                                 frames, or far behind on a frame in 4
        base = 4 if self.fuel >= 32 else (3 if self.fuel else 1)
        self.mask = LIGHT_MASK[min(4, base + day)]
        if self.gState == CRASH:
            self.mask = 0 if self.timer & 8 else 0xFF
        if self.gState == PLAY and self.warn:
            wk, wt = self.warn >> 4, self.warn & 0x0F
            self.audc0, self.audf0 = WARN_C[wk], WARN_F[wk]
            self.audv0 = 0 if (wk in (4, 5) and 5 <= wt <= 7) else WARN_V[wk]
        else:
            self.audc0 = self.audf0 = self.audv0 = 0

    def touch(self):
        return touch_kernel(self.cartG, self.pose, self.objX, self.laneK, self.objPtr, self.pitX, self.pitPtr,
                            self.cartX, self.sleep, self.litLo, self.litHi)


def main():
    game = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    line = line2_of(game)
    n = counts([k for k, _ in line])
    co = [sum(1 for k, c in line if k in BATS and c == i) for i in range(4)]
    both = sum(1 for s in range(len(line) - 4) if any(k in HOLES for k, _ in line[s:s + 5])
               and any(k not in HOLES and k != PLAIN for k, _ in line[s:s + 5]))
    print(f"game {game}, seed ${SEEDS[game - 1]:04X}: " +
          ", ".join(f"{NAMES[k]} {n[k]}" for k in (GAP, GAP2, LOW, BATL, BATH, GEM)) +
          f"; bats alone {co[0]}, two close {co[1]}, two apart {co[2]}, three {co[3]}; "
          f"{both} five-segment windows with a pit and a thing in the air")


if __name__ == "__main__":
    main()
