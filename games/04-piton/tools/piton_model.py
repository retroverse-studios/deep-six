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
  L        rope length in pairs, a whole number, 12 to 56
One pixel counts as one pair (SPEC.md, section 3).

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
SPLAT = 0x0300          # landing faster than this, pairs a frame, costs a life
PUMP = 0x0004           # added to w each frame the stick is held
L_MIN, L_MAX = 12, 56   # whole pairs
ANGLE_MAX = 56          # whole angle units either side of straight down
REEL_EVERY = 2          # frames per pair of reeling

HEIGHT = 10             # the climber, pairs
FLOOR_TOP = 76          # the pair the floor row starts on
PIT_TOP = 84
ROOF_ROWS = 4           # rows of 4 pairs; 0 and 1 solid, 2 and 3 rotten

# Quarter-wave sine, 33 entries: SIN[i] = 127 sin(2 * i units). Every second
# unit, as the spec has it. Index with |angle unit| >> 1.
SIN = [round(127 * math.sin(2 * math.pi * 2 * i / 256)) for i in range(33)]
# KTab, every fourth length: 1794 / L, for L = 12, 16, ... 56, index L >> 2.
KTAB = {L >> 2: 1794 // L for L in range(12, 81, 4)}   # up to 80, so L_MAX can be tried longer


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
GROUND, AIR, ROPE, DEAD = "ground", "air", "rope", "dead"


@dataclass
class State:
    mode: str = GROUND
    x: int = 20 << 8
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

    def hands(self):
        return self.x >> 8, self.y >> 8


def place_on_rope(s):
    s.x = (s.ax << 8) + 2 * s.L * sin_u(s.angle)      # L * 127 sin / 128, in 8.8
    s.y = (s.ay << 8) + 2 * s.L * cos_u(s.angle)


def release(s):
    """Let go: the speed along the arc, split across and down."""
    lw = s.L * s.w
    v = asr(lw, 5) - asr(lw, 7)                       # L w / 42.7, the arc speed in 8.8
    s.vx = asr(v * cos_u(s.angle), 7)
    s.vy = -asr(v * sin_u(s.angle), 7)
    s.mode = AIR


def attach(s, px, py, dx):
    """The piton holds at (px, py), whole pixels and pairs."""
    s.ax, s.ay = px, py
    d = max((s.y >> 8) - py, 0)
    L = d if dx == 0 else d + (d >> 2) + (d >> 3)    # times 1.375 for a throw at 45 degrees
    s.L = max(L_MIN, min(L_MAX, L))
    s.angle = (-dx * 32) << 8                         # hanging on the side away from the throw
    s.w = (s.vx * 41) // s.L                          # the sideways speed, as an angular speed
    s.mode = ROPE
    place_on_rope(s)


def step(s, room, stick="", fire=False):
    """One frame. stick is a string of U D L R."""
    if s.mode == DEAD:
        return
    s.frame += 1
    press = fire and not s.last_fire
    s.last_fire = fire

    # the piton in flight. It gives up when the rope it would need is longer
    # than L_MAX, so the climber never jumps to a shorter rope.
    if s.piton:
        px, py, dx = s.piton
        px += dx * HOOK
        py -= HOOK
        d = max((s.y >> 8) - (py >> 8), 0)
        need = d if dx == 0 else d + (d >> 2) + (d >> 3)
        hit = room.rock(px >> 8, py >> 8) if need <= L_MAX else "too far"
        if hit == "rotten":
            room.break_rotten(px >> 8, py >> 8)
            s.piton = (px, py, dx)
        elif hit == "solid":
            s.piton = None
            if s.mode != ROPE:
                attach(s, px >> 8, ((py >> 8) | 3) + 1, dx)   # holds at the rock's underside
        elif hit == "too far" or py < 0 or not 0 <= px >> 8 < 160:
            s.piton = None                                     # out of rope, up a chimney, or off the side
        else:
            s.piton = (px, py, dx)

    if s.mode == ROPE:
        if press:
            release(s)
            press = False               # the press is used up by letting go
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
            s.w -= asr(KTAB[s.L >> 2] * sin_u(s.angle), 7)
            s.angle += s.w
            if abs(s.angle) > ANGLE_MAX << 8:                 # the roof: back, at half speed
                s.angle = (ANGLE_MAX << 8) * (1 if s.angle > 0 else -1)
                s.w = -asr(s.w, 1)
            place_on_rope(s)
            if (s.y >> 8) + HEIGHT >= FLOOR_TOP and room.floor_at((s.x >> 8)):
                s.mode, s.vx, s.vy = GROUND, 0, 0              # feet on the floor: stand
                s.y = (FLOOR_TOP - HEIGHT) << 8
            return

    if s.mode == GROUND:
        if "L" in stick:
            s.x -= WALK
            s.facing = -1
        elif "R" in stick:
            s.x += WALK
            s.facing = 1
        if press and not s.piton:
            s.piton = (s.x, s.y, 0 if "U" in stick else s.facing)
        if not room.floor_at(s.x >> 8):
            s.mode, s.vx, s.vy = AIR, 0, 0
        return

    if s.mode == AIR:
        if press and not s.piton:
            s.piton = (s.x, s.y, 0 if "U" in stick else (1 if s.vx >= 0 else -1))
        s.vy += G
        s.x += s.vx
        s.y += s.vy
        hx, hy = s.x >> 8, s.y >> 8
        if s.vy < 0 and hy < room.roof_under(hx):              # head on the roof
            s.y, s.vy = room.roof_under(hx) << 8, 0
        feet = hy + HEIGHT
        if s.vy > 0 and feet >= FLOOR_TOP and feet - (s.vy >> 8) - 1 < FLOOR_TOP and room.floor_at(hx):
            if s.vy > SPLAT:
                s.mode, s.died = DEAD, f"landed at {s.vy / 256:.2f} pairs a frame"
            else:
                s.mode, s.vx, s.vy = GROUND, 0, 0
                s.y = (FLOOR_TOP - HEIGHT) << 8
        elif feet >= PIT_TOP + 5:
            s.mode, s.died = DEAD, "fell into the pit"


# ---------------------------------------------------------------------
# Energy, in floating point, for the report only.
# ---------------------------------------------------------------------
def energy(s):
    """Swing energy above the lowest point, pairs squared a frame squared."""
    g = G / 256
    th = (s.angle / 256) * 2 * math.pi / 256
    om = (s.w / 256) * 2 * math.pi / 256
    return 0.5 * (s.L * om) ** 2 + g * s.L * (1 - math.cos(th))
