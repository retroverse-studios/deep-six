#!/usr/bin/env python3
"""Rail Ghost's rules, as the cartridge will play them: the model.

    python3 tools/railghost_model.py [game]      prints the line's counts

The line is 400 segments of 32 pixels in three lanes. Each segment is made
from one step of the series' 16-bit LFSR, shared/rand.inc's Rand16, which
gives three 3-bit codes, one a lane, and the rules below are applied after.
The seed is fixed per game number, so a game's line is the same every run.

A segment's code in a lane, and what the cart must do:

    0 plain rail        nothing
    1 gap               jump. A double gap, its own picture, is twice as long
    2 beam              duck
    3 junction up       fire as the cart reaches it takes it, or ride past
    4 junction down     the same, the other way
    5 lantern           ride through it for light
    6 gem               ride through it for the mark
    7 barricade         the lane ends: leave it at the junction before

The rules, in the order make_line() runs them for each segment:
  - the cap by distance, section 0's teaching opening: plain rail to
    segment 7, gaps, lanterns and gems from 8, beams and double gaps from
    24, junctions from 48, barricades from 56, plain rail again for the
    last four. The first junction is placed at segment 40, in the middle
    lane where the cart starts, with nothing else in any lane from 36 to 44
  - no junction up out of the top lane, nor down out of the bottom one
  - a gap is a double gap when bit 1 of the LFSR's high byte is set;
    a lantern is kept only when bit 2 is set, so they come half as often
  - spacing: a lane's objects are at least 5 segments apart. The kernel
    draws one object a lane, and an object is on the screen for 5 segments
  - a barricade only 5 to 7 segments after a junction in its lane, with
    nothing between, and only if no junction from another lane has led
    into the lane since
  - a junction's destination lane is plain rail for its segment and the
    two after it, so a cart that slides into it lands at least 46 pixels
    before anything

The cart, a frame at a time, as step() runs it:
  - fire pressed is remembered for FIRE_EARLY frames, and up for
    JUMP_EARLY frames, so a press in a slide or a jump counts when the
    cart is on the rail again
  - up on the rail jumps, unless a hole is near enough ahead that a jump
    now would land in it: then the jump waits for the hole's edge. That is
    "up pressed just before a gap jumps at its edge", JUMP_EARLY frames
  - the cart moves by the speed, which is a table by distance
  - in the air the jump's distance runs down by the speed: a jump is
    JUMP_PX pixels long at every speed, so it always clears one gap
  - a slide from lane to lane takes LANE_CHANGE frames, and nothing can
    touch the cart while it slides
  - where its middle crosses a junction's ramp point, on the rail, with
    fire remembered, the cart slides to the other lane
  - on the rail with its middle over a hole, it falls. A beam it overlaps
    without ducking, or in the air, and a barricade it overlaps, crash it
  - a lantern or a gem is taken where the cart's front reaches it

Positions are in pixels along the line, with a fraction byte, as the
cartridge keeps them. The cart is 16 pixels long and its middle is 8 in.

The edge rule. The kernel shows coloured objects in the black edges, so
every coloured object is 16 pixels wide or less and is shown only while
it is wholly between x 16 and 143: it appears whole at the right end of
the rails and goes whole at the left. The cart is at x 32, so an object
16 wide is past it before it goes. A gap is black and is shown at every x.
shown() gives what the kernel draws in each lane.

The lantern, the ghost, sound and the mark are stubs, for M4 to M6.

Every number here is a first guess, the author's to tune.
"""
import sys
from dataclasses import dataclass, field, replace

SEG = 32                    # pixels a segment
LANES = 3
LINE = 400                  # segments: the line ends in daylight after 399
START_LANE = 1              # the cart starts in the middle lane

PLAIN, GAP, BEAM, JUP, JDOWN, LANTERN, GEM, BARRICADE, GAP2 = range(9)
NAMES = ["plain", "gap", "beam", "junction up", "junction down", "lantern", "gem", "barricade", "double gap"]

# Section 0's teaching opening: the first segment each code may appear on.
FROM = {PLAIN: 0, GAP: 8, LANTERN: 8, GEM: 8, BEAM: 24, GAP2: 24, JUP: 48, JDOWN: 48, BARRICADE: 56}
FIRST_JUNCTION = 40         # placed, in START_LANE, with nothing else from 36 to 44
QUIET = (36, 44)
LAST_PLAIN = 4              # the last four segments are plain rail
SPACING = 5                 # a lane's objects are at least this many segments apart
BARRICADE_AFTER = 7         # a barricade comes 5 to this many segments after its lane's junction
FAR_END = 3                 # a junction's far end is plain rail for its segment and the next two

# Where each object is in its segment, pixels from the segment's start, and
# its width on the screen. A gap's hole is its span; the picture is four
# times wide and black.
SPAN = {GAP: (8, 24), GAP2: (0, 32), BEAM: (8, 24), JUP: (8, 24), JDOWN: (8, 24),
        LANTERN: (12, 20), GEM: (12, 20), BARRICADE: (8, 24)}
HOLES = (GAP, GAP2)
RAMP = 8                    # a junction's ramp point: where the cart's middle must be
CART = 16                   # the cart's length
MID = 8

# Speed: 256ths of a pixel a frame, a step every 16 segments, 1.5 to 3.5.
SPEED_STEP = 40
SPEED = [min(896, 384 + SPEED_STEP * i) for i in range(LINE // 16 + 1)]

JUMP_PX = 48                # a jump's length, at every speed
JUMP_EARLY = 8              # frames early that up still jumps at a hole's edge
FIRE_EARLY = 12             # frames fire is remembered before a junction
LANE_CHANGE = 12            # frames a slide takes
JUMP_HIGH = 6               # pairs of lines at the top of a jump, for the picture
LIGHT_FULL, LIGHT_DRAIN, LIGHT_LANTERN = 4, 480, 2      # stubs for M4

SEEDS = [0xB2BE, 0x8F74, 0xAAE5, 0xDF20]                # games 1 to 4, from tools/find_seeds.py


def rand16(lo, hi):
    """shared/rand.inc's Rand16: a 16-bit Galois LFSR, taps $B400."""
    c1 = hi & 1
    hi >>= 1
    c2 = lo & 1
    lo = (lo >> 1) | (c1 << 7)
    if c2:
        hi ^= 0xB4
    return lo, hi


def make_line(seed, n=LINE, cap=True):
    """-> list of n segments, each a list of three kinds. With cap False the
    teaching opening and the plain end are left out, for the long walk."""
    lo, hi = seed & 0xFF, seed >> 8
    last = [-99] * LANES        # each lane's last object
    last_j = [-99] * LANES      # and its last junction
    into = [-99] * LANES        # the last junction from another lane into it
    plain_to = [-1] * LANES     # plain rail up to here: a junction's far end
    out = []
    for s in range(n):
        lo, hi = rand16(lo, hi)
        kinds = [lo & 7, (lo >> 3) & 7, ((lo >> 6) | (hi << 2)) & 7]
        for ln in range(LANES):
            k = kinds[ln]
            if k == GAP and hi & 2:
                k = GAP2
            if k == LANTERN and not hi & 4:
                k = PLAIN
            if cap and (s < FROM[k] or s >= n - LAST_PLAIN or QUIET[0] <= s <= QUIET[1]):
                k = PLAIN
            if (k == JUP and ln == 0) or (k == JDOWN and ln == LANES - 1):
                k = PLAIN
            if s - last[ln] < SPACING or s <= plain_to[ln]:
                k = PLAIN
            if k == BARRICADE and not (last[ln] == last_j[ln] and s - last_j[ln] <= BARRICADE_AFTER
                                       and into[ln] < last_j[ln]):
                k = PLAIN
            kinds[ln] = k
        if cap and s == FIRST_JUNCTION:
            kinds = [PLAIN] * LANES
            kinds[START_LANE] = JUP if hi & 8 else JDOWN
        for ln in range(LANES):                         # a junction's far end is plain rail
            if kinds[ln] in (JUP, JDOWN):
                to = ln - 1 if kinds[ln] == JUP else ln + 1
                kinds[to] = PLAIN
                into[to] = s
                plain_to[to] = s + FAR_END - 1
        for ln in range(LANES):
            if kinds[ln] != PLAIN:
                last[ln] = s
                if kinds[ln] in (JUP, JDOWN):
                    last_j[ln] = s
        out.append(kinds)
    return out


def speed(px):
    """256ths of a pixel a frame at a distance in pixels."""
    return SPEED[min(px // SEG, LINE - 1) // 16]


def hole_at(line, ln, x):
    """Is pixel x of lane ln over a hole?"""
    s = x // SEG
    if not 0 <= s < len(line):
        return False
    k = line[s][ln]
    return k in HOLES and SPAN[k][0] <= x - s * SEG < SPAN[k][1]


def overlaps(line, ln, kind, a, b):
    """Does [a, b) of lane ln overlap an object of this kind?"""
    for s in range(max(0, a // SEG - 1), min(len(line), b // SEG + 1)):
        if line[s][ln] == kind:
            x0, x1 = s * SEG + SPAN[kind][0], s * SEG + SPAN[kind][1]
            if a < x1 and x0 < b:
                return True
    return False


def next_hole(line, ln, x):
    """-> (start, end) of the first hole in lane ln that starts at x or later, within two segments."""
    for s in range(x // SEG, min(len(line), x // SEG + 3)):
        k = line[s][ln]
        if k in HOLES and s * SEG + SPAN[k][0] >= x:
            return s * SEG + SPAN[k][0], s * SEG + SPAN[k][1]
    return None


# The cart's state. Only these fields move the cart: the counters after them
# are for the proof, the ghost and the strip.
CORE = ("pos", "lane", "to", "slide", "air", "wait", "up_mem", "fire_mem", "up_was", "fire_was", "duck")


@dataclass
class Cart:
    pos: int = 0                # pixels << 8 | fraction: the cart's back, along the line
    lane: int = START_LANE
    to: int = START_LANE        # the lane a slide goes to
    slide: int = 0              # frames left of a slide
    air: int = 0                # 256ths of a pixel left of a jump
    wait: int = 0               # a jump waiting for a hole's edge: the hole's start, or 0
    up_mem: int = 0             # frames up is still remembered
    fire_mem: int = 0
    up_was: bool = False
    fire_was: bool = False
    duck: bool = False
    over: str = ""              # what ended the run: "", "gap", "beam", "barricade" or "daylight"
    frames: int = 0
    junctions: int = 0          # junctions passed
    record: list = field(default_factory=list)          # the lane after each junction: the ghost's record
    gems: int = 0
    lanterns: int = 0
    light: int = LIGHT_FULL
    light_timer: int = 0

    def key(self):
        return tuple(getattr(self, f) for f in CORE)


def step(line, c, up=False, down=False, fire=False):
    """One frame. -> the next Cart. c is not changed."""
    if c.over:
        return c
    c = replace(c, record=list(c.record))
    px = c.pos >> 8
    mid = px + MID
    v = speed(px)
    up_now, fire_now = up and not c.up_was, fire and not c.fire_was
    c.up_was, c.fire_was = up, fire
    c.frames += 1
    if fire_now:
        c.fire_mem = FIRE_EARLY
    elif c.fire_mem:
        c.fire_mem -= 1
    if up_now:
        c.up_mem = JUMP_EARLY
    elif c.up_mem:
        c.up_mem -= 1
    riding = c.slide == 0 and c.air == 0
    if riding and c.up_mem and not c.wait:
        c.up_mem = 0
        h = next_hole(line, c.lane, mid)
        if h and mid + JUMP_PX < h[1] and (h[0] - mid) * 256 <= JUMP_EARLY * v:
            c.wait = h[0]                               # too early: jump at the edge
        else:
            c.air = JUMP_PX * 256
    if c.wait and riding and (mid * 256 + (c.pos & 0xFF) + v) >> 8 >= c.wait:
        c.air, c.wait = JUMP_PX * 256, 0                # the edge: jump now
    c.pos += v
    old_mid, px = mid, c.pos >> 8
    mid = px + MID
    if c.air:
        c.air = max(0, c.air - v)
    if c.slide:
        c.slide -= 1
        if c.slide == 0:
            c.lane = c.to
    riding = c.slide == 0 and c.air == 0
    c.duck = down and riding
    if c.slide == 0:
        ln = c.lane
        for s in range(old_mid // SEG, mid // SEG + 1):  # a junction's ramp point crossed
            if s < len(line) and line[s][ln] in (JUP, JDOWN) and old_mid < s * SEG + RAMP <= mid:
                c.junctions += 1
                if c.air == 0 and c.fire_mem:
                    c.to = ln - 1 if line[s][ln] == JUP else ln + 1
                    c.slide, c.fire_mem, c.wait = LANE_CHANGE, 0, 0
                if len(c.record) < 64:
                    c.record.append(c.to if c.slide else ln)
        if c.slide == 0:
            if c.air == 0 and hole_at(line, ln, mid):
                c.over = "gap"
            elif overlaps(line, ln, BEAM, px, px + CART) and (c.air or not c.duck):
                c.over = "beam"
            elif overlaps(line, ln, BARRICADE, px, px + CART):
                c.over = "barricade"
            for kind in (LANTERN, GEM):                 # taken where the front reaches it
                for s in range((old_mid - MID + CART) // SEG, (px + CART) // SEG + 1):
                    if s < len(line) and line[s][ln] == kind and \
                            old_mid - MID + CART <= s * SEG + SPAN[kind][0] < px + CART:
                        if kind == GEM:
                            c.gems += 1
                        else:
                            c.lanterns += 1
                            c.light = min(LIGHT_FULL, c.light + LIGHT_LANTERN)
    if c.wait and (c.slide or mid >= c.wait + SEG):
        c.wait = 0
    c.light_timer += 1                                  # the lantern: a stub for M4
    if c.light_timer >= LIGHT_DRAIN:
        c.light_timer, c.light = 0, max(0, c.light - 1)
    if not c.over and px // SEG >= len(line):
        c.over = "daylight"
    return c


def play(line, inputs, cart=None):
    """inputs: (up, down, fire) a frame. -> the Cart after each frame."""
    c = cart or Cart()
    out = []
    for up, down, fire in inputs:
        c = step(line, c, up, down, fire)
        out.append(c)
    return out


def shown(line, c):
    """What the kernel draws in each lane for the cart's position:
    -> [(kind, x)] a lane, x the object's left edge on the screen, the
    picture's for a gap; (PLAIN, 0) where nothing shows. The edge rule."""
    back = c.pos >> 8
    out = []
    for ln in range(LANES):
        best = (PLAIN, 0)
        for s in range(max(0, (back - 48) // SEG), min(len(line), (back + 112) // SEG + 2)):
            k = line[s][ln]
            if k == PLAIN:
                continue
            if k in HOLES:
                x = s * SEG - back + 32                 # the picture is the whole segment
                if -16 < x < 144:
                    best = (k, x % 160)
            else:
                x = s * SEG + SPAN[k][0] - back + 32
                if 16 <= x and x + SPAN[k][1] - SPAN[k][0] <= 144:
                    best = (k, x)
        out.append(best)
    return out


def counts(line):
    n = [0] * 9
    for seg in line:
        for k in seg:
            n[k] += 1
    return n


def main():
    game = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    line = make_line(SEEDS[game - 1])
    n = counts(line)
    print(f"game {game}, seed ${SEEDS[game - 1]:04X}: " + ", ".join(f"{NAMES[k]} {n[k]}" for k in range(1, 9)))


if __name__ == "__main__":
    main()
