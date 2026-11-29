#!/usr/bin/env python3
"""Piton's physics, in the integer arithmetic the ROM will use.

This model owns the physics (SPEC.md, section 6). The ROM is ported from
it, and gate 8 compares the two frame by frame, so every operation here is
one the 6502 can do the same way: 8- and 16-bit integers, shifts that round
down, an 8 by 8 multiply, table lookups. Python's >> on a negative number
rounds down, as the 6502's arithmetic shift does when written as
`cmp #$80 / ror`.

Units
  x        pixels across, 8.8 fixed point
  y        line pairs down the play area, 8.8. Pair 0 is the top
  angle    256 units to the turn, 8.8. 0 is straight down, + is to the right
  w        angle units a frame, 8.8
  L        rope length in pairs, a whole number, 12 to 64
One pixel counts as one pair (SPEC.md, section 3).

Every number fits the ROM's sizes: x, y, vx, vy, angle and w are 16 bits,
signed where they can be negative; L, the anchor and the piton's direction
are bytes. W_MAX keeps w, and so every speed made from it, in range.
Products are exact, and shifts of signed values round down, as above.
Division rounds toward zero: the ROM divides the size and puts the sign
back (div0 below).

Rooms: leaving by a side brings you in at the other side of the next
room, with the speed you left with. Going right steps the room byte
forward, going left steps it back (rand.inc's NextRoom and PrevRoom). On
the rope, the frame the hands pass the side they are off the screen, and
the next frame the rope lets go. Whenever x crosses a side it wraps at
once, and the next frame builds the new room and does nothing else, so
the build has overscan to itself.

The climber's position is the hands: the top row of the sprite. The feet
are 10 pairs lower.
"""
import math
from dataclasses import dataclass, field

# ---------------------------------------------------------------------
# Constants. The starting values from the spec, all 8.8 unless noted.
# ---------------------------------------------------------------------
G = 0x002C              # gravity, pairs a frame a frame
WALK = 0x0100           # pixels a frame
HOOK = 0x0300           # the piton's speed, on each axis
PUMP = 0x0004           # added to w each frame the stick is held
L_MIN, L_MAX = 12, 64   # whole pairs. 64 so a straight-up throw from the floor reaches rock (decision 22)
ANGLE_MAX = 56          # whole angle units either side of straight down
REEL_EVERY = 2          # frames per pair of reeling
W_MAX = 0x0700          # the fastest swing, angle units a frame. A full swing on the
                        # shortest rope peaks near 0x0630; only reeling in goes past it
WIDTH = 160 << 8        # the screen, 8.8
START_X = 12            # where a new climber stands: on the left ledge of any room, clear
                        # of the 8 pixels on the left that HMOVE blanks on every line
RESPAWN = 64            # frames between dying and standing again
LIVES = 3
ECHO_NEAR, ECHO_FAR = 32, 64   # rooms to the echo: left difficulty at B, at A
RELIC_X, RELIC_P = 76, 36      # where a relic hangs: the hands must come within
RAIL_X, RAIL_P = 76, 20        # TOUCH_X pixels and TOUCH_P pairs of it
TOUCH_X, TOUCH_P = 5, 6
BAT_P = 30                     # the bat's top pair; its wings are 2 to 5 pairs lower

# Sound. Channel 0 plays one byte: its low four bits are the tone (AUDC) and
# its low five the pitch (AUDF). A count runs down a frame at a time and its
# low four bits are the volume, so 15 is one fading note and 31 is two.
SND_THROW = 0x08                # hiss
SND_STRIKE = 0x04               # the piton holds: a high clean note
SND_BREAK = 0x18                # rotten rock: a lower hiss
SND_LAND = 0x06                 # a low thump
SND_DIE = 0x07                  # a low buzz, twice
SND_RELIC = 0x14                # a clean note, twice
SND_ECHO = 0x0C                 # the rail end: a higher clean note, twice
CREAK = 0x01                    # the rope's tone: a rasp. Its pitch and volume follow the swing
PING = 0x1C                     # channel 1: tone 12, clean, and a count of 28: a note and its answer
DRIP, BAT = 0x40, 0x80         # bits of State.hazard
WAIT, PLAY, OVER = "wait", "play", "over"

HEIGHT = 10             # the climber, pairs
FLOOR_TOP = 76          # the pair the floor row starts on
PIT_TOP = 84
ROOF_ROWS = 4           # rows of 4 pairs; 0 and 1 solid, 2 and 3 rotten

# Quarter-wave sine, 33 entries: SIN[i] = 127 sin(2 * i units). Every second
# unit, as the spec has it. Index with |angle unit| >> 1.
SIN = [round(127 * math.sin(2 * math.pi * 2 * i / 256)) for i in range(33)]
# KTab, every fourth length: 1794 / L, for L = 12, 16, ... 56, index L >> 2.
KTAB = {L >> 2: 1794 // L for L in range(12, 81, 4)}   # up to 80, so L_MAX can be tried longer
# Arctangent, 33 entries: ATAN[r] = atan(r / 32) in angle units, for the
# angle of a rope from the climber's offset to the anchor. Index with
# 32 |dx| / dy, from Div16, limited to 32 (45 degrees). Standing under a
# roof no lower than pair 4, with a 64-pair rope, the angle is under 40
# degrees, so the limit is never reached from the floor.
ATAN = [round(math.atan(r / 32) * 128 / math.pi) for r in range(33)]


def div0(a, b):
    """a / b rounded toward zero, b > 0."""
    q = abs(a) // b
    return -q if a < 0 else q


def wrap(s):
    """Across the side of the screen: in at the other side, and the next
    room is built next frame."""
    if s.x < 0:
        s.x += WIDTH
        s.exits += 1
        s.change = -1
    elif s.x >= WIDTH:
        s.x -= WIDTH
        s.exits += 1
        s.change = 1


def sin_u(angle):
    """127 sin(angle), angle 8.8 units, |unit| <= 64."""
    u = angle >> 8
    s = SIN[min(abs(u), 64) >> 1]
    return -s if u < 0 else s


def cos_u(angle):
    u = abs(angle >> 8)
    return SIN[(64 - min(u, 64)) >> 1]


def asr(v, n):
    """Arithmetic shift right: rounds down, like the 6502 sequence."""
    return v >> n


# ---------------------------------------------------------------------
# The room: a roof of four playfield rows and a floor row, as the kernel
# draws them, read back as solid or not at a pixel.
# ---------------------------------------------------------------------
START_ROOM = 0xBA       # the first chamber: a narrow pit, bare rock over the ledge's edge,
                        # rotten humps to break (decision 24)
ROOM_TAPS = 0xB8        # the room byte's LFSR, rand.inc
ROOF_TAPS = 0xE1        # the roof walk's: a different sequence, so neighbours differ
ROOF_XOR = 0x5A
FLOORS = [              # PF0, PF1, PF2 by room bits 1-2. Every one has 16-pixel ledges
    (0xF0, 0xFF, 0xFF),     # solid
    (0xF0, 0xFF, 0x03),     # a pit 48 pixels wide
    (0xF0, 0xF0, 0x00),     # a pit 96 wide
    (0xF0, 0x00, 0x00),     # nothing between the ledges: 128
]


def next_room(seed):
    c = seed & 1
    seed >>= 1
    return seed ^ ROOM_TAPS if c else seed


def prev_room(seed):
    if seed & 0x80:
        seed ^= ROOM_TAPS
        return (seed << 1 | 1) & 0xFF
    return seed << 1


def roof_heights(seed):
    """The roof's random walk: 20 columns of 4 pixels, each 0 to 4 rows of
    rock deep, one more, one less or the same as the last. Two bits of a
    second LFSR a column: 00 one less, 11 one more. A chimney (0) is one
    column wide: the column after it is always 1. Without that rule, 13 of
    the 510 crossings could not be made: wide open sky over a pit."""
    r = (seed ^ ROOF_XOR) or 1
    h, out = 2, []
    for _ in range(20):
        bits = 0
        for _ in range(2):
            b = r & 1
            r >>= 1
            if b:
                r ^= ROOF_TAPS
            bits = bits << 1 | b
        if h == 0:
            h = 1
        else:
            h = max(0, min(4, h + (-1 if bits == 0 else 1 if bits == 3 else 0)))
        out.append(h)
    return out


def room_bytes(seed):
    """The 15 playfield bytes the ROM builds: roofPF0[4], roofPF1[4],
    roofPF2[4], floor PF0-2."""
    hs = roof_heights(seed)
    pf = [[0, 0, 0] for _ in range(4)]
    for c, h in enumerate(hs):
        for r in range(4):
            if h > r:
                if c < 4:
                    pf[r][0] |= 0x10 << c
                elif c < 12:
                    pf[r][1] |= 0x80 >> (c - 4)
                else:
                    pf[r][2] |= 1 << (c - 12)
    return ([pf[r][0] for r in range(4)] + [pf[r][1] for r in range(4)] + [pf[r][2] for r in range(4)]
            + list(FLOORS[seed >> 1 & 3]))


def new_game(variation=0, far=False):
    """(State, Room) as RESET leaves them: one room back from the first with
    a change pending, so the first frame builds it like any other. The game
    number sets the clock, 6 to 9 minutes, and the side the echo is on:
    right in games 1 and 3, left in 2 and 4. The left difficulty switch at
    A puts it 64 rooms away, at B 32. Fire counts as held, so it has to be
    let go before it throws: the ROM's cleared byte reads that way."""
    d = ECHO_FAR if far else ECHO_NEAR
    s = State(seed=prev_room(START_ROOM), change=1, index=254, variation=variation, last_fire=True,
              secs=(6 + variation) * 60, echo=d if variation % 2 == 0 else 255 - d)
    return s, Room.empty()


def power_on(variation=0, far=False):
    """(State, Room) at power-on, or after SELECT: a new game, waiting. Its
    first room is built on the next frame."""
    s, room = new_game(variation, far)
    s.state = WAIT
    return s, room


def sound_tick(s):
    """The driver, once a frame before anything moves: each channel's count
    runs down and its low four bits are the volume."""
    s.heard = ()
    if s.snd0:
        s.snd0 -= 1
    if s.snd1:
        s.snd1 -= 1
    s.vol0, s.vol1 = s.snd0 & 15, s.snd1 & 15


def snd(s, v, name, count=15):
    """Channel 0 plays the byte v, once, or twice with a count of 31."""
    s.audc0, s.audf0, s.snd0 = v & 15, v & 31, count
    s.heard += (name,)


def creak(s):
    """On the rope, while nothing else sounds: louder and higher the faster
    the swing, from w / 128, and silent when that is 0."""
    if s.snd0:
        return
    q = s.w >> 7
    v = q if q >= 0 else ~q
    if v:
        s.snd0, s.audf0, s.audc0 = v + 2, v ^ 15, CREAK & 15
        s.heard += ("creak",)


def ping(s):
    """On entering a room: the higher, the nearer the echo by the shorter
    way round. Answered, a second note, if you came in heading that way."""
    off = (s.echo - s.index) & 0xFF                    # the ROM's byte: the sign is the side
    t = off ^ (s.entry & 0xFF)                         # turned over if you came in going left
    toward = t < 128
    near = t if toward else t ^ 0xFF                   # the distance, give or take one
    s.audc1, s.audf1 = PING & 15, near >> 2
    s.snd1 = PING if toward else PING >> 1
    s.heard += ("ping, answered" if toward else "ping",)


def apply_change(s, room):
    """A side was crossed last frame: the next room, built."""
    s.seed = next_room(s.seed) if s.change > 0 else prev_room(s.seed)
    s.index = (s.index + s.change) % 255
    s.entry = s.change
    ping(s)
    room.load(s.seed, echo=s.index == s.echo)
    s.change, s.piton, s.rock = 0, None, None
    # Hazards, from room bits 3 and 4. The echo's room and a relic's room are quiet.
    quiet = s.index == s.echo or s.seed >> 5 == 0b101
    s.hazard = 0 if quiet else (s.seed << 3) & 0xFF


def end(s, reached):
    """The run is over: its mark, one pip each for reaching the echo, two
    minutes or more left, six relics or more, and no life lost. At least 1."""
    s.state = OVER
    s.mark = max(1, reached + (s.secs >= 120) + (s.relics >= 6) + (s.lives == LIVES))


def fail(s):
    """The run is over and the echo not reached: out of lives, or out of
    time. The life-lost buzz, twice, which also keeps fire from starting
    the next run for half a second."""
    snd(s, SND_DIE, "the run lost", 31)
    end(s, 0)


def die(s, why):
    if s.mode == DEAD:
        return
    s.mode, s.died = DEAD, why
    s.lives -= 1
    snd(s, SND_DIE, "life lost", 31)


def rock_step(s):
    """The falling rock, a pair a frame. With none in flight, a room with a
    drip starts one from the top each time the clock's second turns, which
    comes to one every two seconds. It costs a life if it meets the climber:
    within 3 pixels of the hands across, and from the hands to the feet."""
    if s.rock is None:
        if s.hazard & DRIP and s.cf == 0:
            s.rock = ((s.seed & 0x7C) + 16, 0)
        return
    x, p = s.rock
    p += 1
    if p > 88:
        s.rock = None
        return
    s.rock = (x, p)
    hx, hy = s.hands()
    if 0 <= p - hy < HEIGHT and abs(x - hx) <= 3:
        die(s, "hit by a falling rock")


def bat_x(s):
    """The bat's left edge: back and forth, a pixel a frame, 16 to 143."""
    t = s.frame & 255
    return (255 - t if t >= 128 else t) + 16


def relic_here(s):
    """The relic number of this room, if it has one not yet collected."""
    if s.index != s.echo and s.seed >> 5 == 0b101 and not s.relic_bits >> (s.seed & 31) & 1:
        return s.seed & 31
    return None


def pf_bits(pf0, pf1, pf2, mirror=True):
    """160 booleans for one playfield row, as the TIA draws it."""
    half = [bool(pf0 >> (4 + i) & 1) for i in range(4)]          # PF0 bits 4-7, 4 pixels each
    half += [bool(pf1 >> (7 - i) & 1) for i in range(8)]          # PF1 bits 7-0
    half += [bool(pf2 >> i & 1) for i in range(8)]                # PF2 bits 0-7
    cols = half + (half[::-1] if mirror else half)
    return [cols[x // 4] for x in range(160)]


@dataclass
class Room:
    roof: list = field(default_factory=list)      # 4 rows of 160 booleans
    floor: list = field(default_factory=list)     # 160 booleans

    @classmethod
    def empty(cls):
        return cls(roof=[[False] * 160 for _ in range(4)], floor=[False] * 160)

    @classmethod
    def from_seed(cls, seed):
        room = cls()
        room.load(seed)
        return room

    def load(self, seed, echo=False):
        """The echo's room has nothing between its ledges: a void."""
        b = room_bytes(seed)
        self.roof = [pf_bits(b[r], b[4 + r], b[8 + r]) for r in range(4)]
        self.floor = pf_bits(*(FLOORS[3] if echo else b[12:15]))

    @classmethod
    def m1(cls):
        """The fixed room in the M1 ROM's SceneInit."""
        pf0 = [0xF0, 0xF0, 0xF0, 0xF0]
        pf1 = [0xFF, 0xFF, 0xF0, 0x80]
        pf2 = [0xFF, 0x3F, 0x01, 0x00]
        return cls(roof=[pf_bits(pf0[r], pf1[r], pf2[r]) for r in range(4)],
                   floor=pf_bits(0xF0, 0xFF, 0x03))

    def rock(self, x, pair):
        """'solid', 'rotten' or None at pixel x, pair."""
        if not 0 <= x < 160 or not 0 <= pair < 4 * ROOF_ROWS:
            return None
        r = pair >> 2
        if not self.roof[r][x]:
            return None
        return "solid" if r < 2 else "rotten"

    def roof_under(self, x):
        """The first pair below the roof at x."""
        for r in range(ROOF_ROWS - 1, -1, -1):
            if 0 <= x < 160 and self.roof[r][x]:
                return 4 * r + 4
        return 0

    def floor_at(self, x):
        return 0 <= x < 160 and self.floor[x]

    def break_rotten(self, x, pair):
        """A piton breaks a rotten block: the 4-pixel column of that row,
        and its mirror, which is the same bit."""
        r = pair >> 2
        col = x // 4
        for c in (col, 39 - col):
            for k in range(4):
                self.roof[r][4 * c + k] = False


# ---------------------------------------------------------------------
# The climber.
# ---------------------------------------------------------------------
# TIED: standing on the floor with the rope held. Walking pays it out,
# up reels it in and lifts you off, walking off a ledge swings you.
GROUND, AIR, ROPE, TIED, DEAD = "ground", "air", "rope", "tied", "dead"


@dataclass
class State:
    mode: str = GROUND
    x: int = START_X << 8
    y: int = (FLOOR_TOP - HEIGHT) << 8
    vx: int = 0
    vy: int = 0
    facing: int = 1
    ax: int = 0                 # anchor, whole pixels and pairs
    ay: int = 0
    L: int = 40
    angle: int = 0
    w: int = 0
    piton: tuple = None         # (px, py, dx), 8.8, while it flies
    frame: int = 0
    died: str = ""
    last_fire: bool = False
    dead_time: int = 0
    seed: int = 1               # the room byte. Room $01 is the first
    change: int = 0             # +1 or -1: a side was crossed, build the next room
    exits: int = 0              # for the reports only: times out of a side
    state: str = PLAY           # WAIT before a run, PLAY, OVER once it has a mark
    variation: int = 0          # the game number less one
    lives: int = LIVES
    secs: int = 360             # the clock: whole seconds left
    cf: int = 0                 # and frames into this second
    index: int = 0              # rooms from the first, 0 to 254, going right
    echo: int = ECHO_NEAR       # the echo's room index
    entry: int = 1              # +1 if this room was entered going right
    relics: int = 0
    relic_bits: int = 0         # bit n: relic n is collected
    mark: int = 0
    hazard: int = 0             # the room byte shifted left 3: bit 7 a bat, bit 6 a drip; 0 if quiet
    rock: tuple = None          # (x, pair): a falling rock, or a drip, which is the same thing
    knocks: int = 0             # for the reports only: times knocked off by a bat
    snd0: int = 0               # sound: each channel's count,
    snd1: int = 0
    vol0: int = 0               # the volume the driver last wrote,
    vol1: int = 0
    audc0: int = 0              # and the tone and pitch last written
    audf0: int = 0
    audc1: int = 0
    audf1: int = 0
    heard: tuple = ()           # for the reports only: the sounds started this frame

    def hands(self):
        return self.x >> 8, self.y >> 8


def rope_len(dx, dy):
    """Rope from the hands to the anchor: the larger offset plus 3/8 of the
    smaller, two shifts and two adds. Within 7% of the true length."""
    a, b = max(abs(dx), abs(dy)), min(abs(dx), abs(dy))
    return a + (b >> 2) + (b >> 3)


def rope_angle(dx, dy):
    """The angle of a rope hanging from the anchor to an offset dx, dy."""
    r = min(32, (32 * abs(dx)) // max(dy, 1))
    return (ATAN[r] if dx >= 0 else -ATAN[r]) << 8


def to_rope(s):
    """Onto the rope from standing tied on or from the air: the angle from
    where the climber is, the rope as long as it is, the speed across as
    angular speed."""
    hx, hy = s.hands()
    s.angle = rope_angle(hx - s.ax, hy - s.ay)
    # Sideways speed to angular speed is 41 / L: KTAB's 1794 / L times 3/128.
    # KTAB steps every 4 pairs, as gravity does. On sizes: a quarter of the
    # speed, held to a byte, times KTAB, times 3/32.
    m = min(abs(s.vx) >> 2, 255) * KTAB[s.L >> 2]
    w = (m >> 4) + (m >> 5)
    s.w = w if s.vx >= 0 else -w
    s.mode = ROPE
    place_on_rope(s)


def place_on_rope(s):
    s.x = (s.ax << 8) + 2 * s.L * sin_u(s.angle)      # L * 127 sin / 128, in 8.8
    s.y = (s.ay << 8) + 2 * s.L * cos_u(s.angle)


def release(s):
    """Let go: the speed along the arc, split across and down. You face the
    way you fly. The arc speed is L w / 42.7 in 8.8, which is 3 L w / 128.
    It is worked on sizes, with the signs put back, so that left and right
    are exact mirrors and every product is 8 bits by 8: m is the speed in
    sixteenths of a pair a frame."""
    m = (3 * s.L * (abs(s.w) >> 3)) >> 8
    ax = (m * cos_u(s.angle)) >> 3
    ay = (m * abs(sin_u(s.angle))) >> 3
    sw = 1 if s.w >= 0 else -1
    su = -1 if s.angle >> 8 < 0 else 1
    s.vx = sw * ax
    s.vy = -sw * su * ay
    s.facing = 1 if s.vx >= 0 else -1
    s.mode = AIR


def rope_to(s, px, py):
    """The rope from the hands to a point, whole pixels and pairs."""
    hx, hy = s.hands()
    return rope_len(hx - px, hy - py)


def attach(s, px, py):
    """The piton holds at (px, py), whole pixels and pairs. The rope is as
    long as the distance. Standing, you stay standing, tied on; in the air,
    you swing from where you are, at the speed you were moving across."""
    s.ax, s.ay = px, py
    s.L = max(L_MIN, min(L_MAX, rope_to(s, px, py)))
    if s.mode == GROUND:
        s.mode = TIED
    else:
        to_rope(s)


def walk(s, stick):
    """Left or right, one pixel; vx says which."""
    s.vx = 0
    if "L" in stick:
        s.x -= WALK
        s.facing, s.vx = -1, -WALK
    elif "R" in stick:
        s.x += WALK
        s.facing, s.vx = 1, WALK


def stand(s):
    s.vx, s.vy = 0, 0
    s.y = (FLOOR_TOP - HEIGHT) << 8


def step(s, room, stick="", fire=False):
    """One frame of the game, as overscan runs it: the clock, the climber,
    then what the climber touches. Nothing moves unless a run is on.

    Returns True when fire starts a run: with none on, and channel 0 silent,
    fire held does what RESET does. The caller then makes the new game, as
    it does for RESET. The silence is the guard: a run that ends starts a
    sound, so a press already on its way cannot start the next one."""
    sound_tick(s)
    if s.state != PLAY:
        if fire and not s.snd0:
            return True
        if s.change:                                   # waiting or over: a room still to build
            apply_change(s, room)
        return False
    s.cf += 1
    if s.cf == 60:
        s.cf = 0
        s.secs -= 1
        if s.secs == 0:
            fail(s)
            return False
    move(s, room, stick, fire)
    if s.state != PLAY:
        return
    rock_step(s)
    if s.mode == DEAD or s.change or not 0 <= s.x >> 8 < 160:
        return
    hx, hy = s.hands()
    if s.index == s.echo:
        if abs(hx - RAIL_X) <= TOUCH_X and abs(hy - RAIL_P) <= TOUCH_P:
            snd(s, SND_ECHO, "the echo reached", 31)
            end(s, 1)                                  # the rail end: the far side
    else:
        n = relic_here(s)
        if n is not None:
            if abs(hx - RELIC_X) <= TOUCH_X and abs(hy - RELIC_P) <= TOUCH_P:
                s.relic_bits |= 1 << n
                s.relics += 1
                snd(s, SND_RELIC, "relic", 31)


def move(s, room, stick="", fire=False):
    """One frame of the climber. stick is a string of U D L R."""
    s.frame += 1
    press = fire and not s.last_fire
    s.last_fire = fire
    if s.change:                                       # a side was crossed: the new room
        apply_change(s, room)
        return
    if s.mode == DEAD:
        s.dead_time += 1
        if s.dead_time >= RESPAWN:
            if s.lives == 0:
                fail(s)
                return
            s.mode, s.dead_time, s.piton, s.facing = GROUND, 0, None, s.entry
            s.x = (START_X if s.entry > 0 else 159 - START_X) << 8    # the ledge you came in by
            stand(s)
        return

    # The piton in flight. It gives up off the side, out of the top, or when
    # the rope it would need is longer than L_MAX.
    if s.piton:
        px, py, dx = s.piton
        px += dx * HOOK
        py -= HOOK
        x8, y8 = px >> 8, py >> 8
        s.piton = (px, py, dx)
        if y8 < 0 or not 0 <= x8 < 160 or rope_to(s, x8, y8) > L_MAX:
            s.piton = None
        else:
            hit = room.rock(x8, y8)
            if hit == "rotten":
                room.break_rotten(x8, y8)
                s.rock = (x8, y8)                              # and the piece falls
                snd(s, SND_BREAK, "rock broken")
            elif hit == "solid":
                s.piton = None
                if s.mode != ROPE:
                    snd(s, SND_STRIKE, "piton holds")
                    attach(s, x8, (y8 | 3) + 1)                # holds at the rock's underside
                    return                                     # and the swing starts next frame

    # Throwing. Fire alone throws straight up. In the air the stick aims it:
    # left or right with fire throws at 45 degrees that way, and both at once
    # is neither (decision 29). From the floor it is always straight up: at
    # 45 degrees it ran out of rope before it reached any rock (decision 28).
    if press and s.mode in (GROUND, AIR) and not s.piton:
        aim = ("R" in stick) - ("L" in stick) if s.mode == AIR else 0
        s.piton = (s.x, s.y, aim)
        snd(s, SND_THROW, "throw")
        press = False

    if s.mode == ROPE:
        s.w = max(-W_MAX, min(W_MAX, s.w))             # keeps every product in range
        creak(s)
        if not 0 <= s.x >> 8 < 160:
            release(s)                  # out of a side last frame: the rope lets go,
            wrap(s)                     # and you come in at the other side
            return
        knocked = False                 # a bat that touches the hands knocks you off.
        if not press and s.hazard & BAT:    # Tested before the climber moves, so it
            hx, hy = s.hands()              # never falls on the frame a piton holds
            knocked = abs(hx - (bat_x(s) + 4)) <= TOUCH_X and abs(hy - (BAT_P - 1)) <= TOUCH_P
            s.knocks += knocked
        if press or knocked:
            release(s)                  # and fall through to the air, this frame
        else:
            if "L" in stick:
                s.w -= PUMP
            if "R" in stick:
                s.w += PUMP
            if s.frame % REEL_EVERY == 0:
                if "U" in stick and s.L > L_MIN:
                    s.L -= 1
                    s.w += asr(s.w, 4)
                elif "D" in stick and s.L < L_MAX:
                    s.L += 1
                    s.w -= asr(s.w, 4)
            g = (KTAB[s.L >> 2] * abs(sin_u(s.angle))) >> 7    # gravity, on sizes too
            s.w += g if s.angle >> 8 < 0 else -g
            s.angle += s.w
            if abs(s.angle) > ANGLE_MAX << 8:                 # the roof: back, at half speed
                s.angle = (ANGLE_MAX << 8) * (1 if s.angle > 0 else -1)
                s.w = -asr(s.w, 1)
            place_on_rope(s)
            if (s.y >> 8) + HEIGHT >= FLOOR_TOP and room.floor_at((s.x >> 8)):
                s.mode = TIED                                  # feet on the floor: stand, rope still held
                stand(s)
            return

    if s.mode == TIED:
        if press:
            s.mode = GROUND             # fire lets go of the rope
            return
        old = s.x
        walk(s, stick)
        hx = s.x >> 8
        need = rope_to(s, s.ax, s.ay) if 0 <= hx < 160 else 255
        if need > L_MAX:
            s.x, s.vx = old, 0          # the rope is out, or the side: it holds you back
        else:
            s.L = max(L_MIN, need)      # walking pays the rope out, or takes it in
        if not room.floor_at(s.x >> 8):
            to_rope(s)                  # walked off the ledge: swing
        elif "U" in stick and s.frame % REEL_EVERY == 0 and s.L > L_MIN:
            s.L -= 1                    # climbing lifts you off the floor
            to_rope(s)
        return

    if s.mode == GROUND:
        walk(s, stick)
        wrap(s)
        if not room.floor_at(s.x >> 8):
            s.mode, s.vx, s.vy = AIR, 0, 0
        return

    if s.mode == AIR:
        s.vy += G
        s.x += s.vx
        wrap(s)
        s.y += s.vy
        hx, hy = s.x >> 8, s.y >> 8
        if s.vy < 0 and (hy < 0 or room.rock(hx, hy)):         # the hands in rock, or out of the
            s.y, s.vy = (((hy | 3) + 1) if hy >= 0 else 0) << 8, 0   # top: stopped under that row
            return
        feet = hy + HEIGHT
        if s.vy > 0 and feet >= FLOOR_TOP and feet - (s.vy >> 8) - 1 < FLOOR_TOP and room.floor_at(hx):
            snd(s, SND_LAND, "landing")                # any landing on floor is safe (decision 28)
            s.mode = GROUND
            stand(s)
        elif feet >= PIT_TOP + 5:
            die(s, "fell into the pit")


# ---------------------------------------------------------------------
# Energy, in floating point, for the report only.
# ---------------------------------------------------------------------
def energy(s):
    """Swing energy above the lowest point, pairs squared a frame squared."""
    g = G / 256
    th = (s.angle / 256) * 2 * math.pi / 256
    om = (s.w / 256) * 2 * math.pi / 256
    return 0.5 * (s.L * om) ** 2 + g * s.L * (1 - math.cos(th))
