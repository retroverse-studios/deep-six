#!/usr/bin/env python3
"""Downclimb's world, as the cartridge will make it: the model.

The cave is 16 shafts wide and 16 levels deep: 256 cells. A cell is one
level of one shaft: a floor, the walls on its two sides, and one thing in
it. The screen shows four cells of a shaft, one above another, so the cave
is 64 screens: four tall and sixteen wide.

Nothing is stored. A cell's byte is its level in the high four bits and its
shaft in the low four, and two hashes of that byte say what its floor is,
whether its right wall is open, and what is in it. A cell finds its ceiling
by hashing the cell above and its left wall by hashing the cell to the left,
so two cells always agree about what is between them.

  floor       sealed, a ladder down, or a hole
  right wall  open or closed
  thing       a ladder up, if the floor above has one; else a coil of rope,
              a bat, a drip, a rotten floor, or nothing

Every hole in a shaft is in the same place across, so a rope hung at one
hangs straight down through any holes under it, to the first floor that is
not a hole. One hole over a floor is a short drop. Two or more in line are
a long pitch.

The rules of moving between cells, which tools/prove_cave.py searches:
  - a doorway or a ladder goes both ways
  - stepping into a hole with no rope: a fall of one level is safe, and
    cannot be climbed back. A fall of two or more costs a life
  - a rope hung at a hole joins every cell from its lip to its foot, both
    ways, for the rest of the game. Hanging one costs a rope
  - the hole can be jumped across, both ways

A floor at the bottom of a screen that has a hole never has a hole under
it, so a drop off the bottom of the screen is always a short one: nothing
you cannot see can kill you.
"""
from dataclasses import dataclass, field
from functools import lru_cache

SEALED, LADDER, HOLE = 0, 1, 2
NONE, K_LADDER, K_COIL, K_SHOVEL, K_BAT, K_DRIP, K_ROTTEN = 0, 1, 2, 3, 4, 5, 6
KIND_NAMES = ["nothing", "ladder", "coil", "shovel", "bat", "drip", "rotten floor"]

# The numbers find_world.py chooses, and the tables the hashes index.
K1 = 0xAB               # the hash's constant: a different one is a different cave
K2 = 0x66               # and the second hash's: with it each of the 14 coils has its own bit
START_SHAFT = 10        # the shaft under the hatch
FLOORS = [SEALED, LADDER, HOLE, HOLE]                   # by two bits of the first hash
THINGS = [NONE, NONE, K_COIL, K_BAT, K_DRIP, K_ROTTEN, NONE, NONE]  # by three more. A coil only if the second hash's top bit is set
SHOVEL_LEVEL = {False: 9, True: 15}                     # by the left difficulty switch: B, A
SHOVEL_SHAFT = {False: 12, True: 2}
ROPES = 3               # game 1's ropes


def hash8(cell, k):
    """Eight bits from a cell's byte. Shifts, adds and exclusive-ors only."""
    a = cell ^ k
    a = (a * 5 + 0x35) & 0xFF
    a ^= a >> 4
    a = (a * 5 + cell) & 0xFF
    a ^= a >> 3
    return a


# Where a shaft's holes are: which half of the floor, and which of six
# places in it. A hole is 4 columns of 4 pixels, 16 pixels: one jump.
def hole_half(shaft):
    return shaft & 1


def hole_place(shaft):
    return (shaft * 5 + 1) % 6


def hole_x(shaft):
    """The hole's left edge."""
    return 16 + 64 * hole_half(shaft) + 4 * (1 + 2 * hole_place(shaft))


def in_cave(level, shaft):
    return 0 <= level < 16 and 0 <= shaft < 16


@lru_cache(maxsize=None)
def floor(level, shaft):
    """What the floor of a cell is."""
    if level == -1:                                     # the hatch, over the start shaft alone
        return HOLE if shaft == START_SHAFT else SEALED
    if level < 0 or level >= 15:
        return SEALED                                   # above the cave, and the cave's floor
    f = FLOORS[hash8(level << 4 | shaft, K1) & 3]
    if f == HOLE and level % 4 == 0 and floor(level - 1, shaft) == HOLE:
        f = SEALED                                      # under a hole in the bottom of a screen
    return f


@lru_cache(maxsize=None)
def door(level, shaft):
    """Is the cell's right wall open?"""
    if not in_cave(level, shaft) or shaft == 15:
        return False
    return bool(hash8(level << 4 | shaft, K1) & 4)


def thing(level, shaft, hard=False):
    """-> (kind, x). A ladder up through the ceiling if the floor above has one."""
    cell = level << 4 | shaft
    h1, h2 = hash8(cell, K1), hash8(cell, K2)
    other = 16 + 64 * (1 - hole_half(shaft))            # the half without the hole
    x = other + 6 + 6 * (h2 & 7)                        # 6 to 48 into it
    if floor(level - 1, shaft) == LADDER:
        return K_LADDER, x
    if (level, shaft) == (SHOVEL_LEVEL[hard], SHOVEL_SHAFT[hard]):
        return K_SHOVEL, x
    kind = THINGS[h1 >> 3 & 7]
    if kind == K_COIL and not h2 & 0x80:
        kind = NONE
    return kind, x


def coil_bit(level, shaft):
    """Which of 32 bits says a cell's coil has been taken: five bits of the
    second hash. find_world.py picks a constant that gives every coil its own."""
    return hash8(level << 4 | shaft, K2) >> 2 & 31


@lru_cache(maxsize=None)
def pitch_foot(level, shaft):
    """The level a rope hung at this cell's hole reaches: the first below
    whose floor is not a hole."""
    foot = level + 1
    while floor(foot, shaft) == HOLE:
        foot += 1
    return foot


def new_cave(**numbers):
    """Change the numbers a cave is made from, for find_world.py."""
    globals().update(numbers)
    for f in (floor, door, pitch_foot):
        f.cache_clear()


# ---- what the kernel draws: one screen -----------------------------------
def ledge_byte(level, shaft):
    """The floor of a cell as the kernel's ledge byte: the right half's
    pattern << 3 | the left's. Pattern 0 is whole, 2 to 7 a hole in one of
    six places."""
    if floor(level, shaft) != HOLE:
        return 0
    p = 2 + hole_place(shaft)
    return p << 3 if hole_half(shaft) else p


@dataclass
class Screen:
    info: list = field(default_factory=lambda: [0] * 5)
    ledge: list = field(default_factory=lambda: [0] * 5)
    kind: list = field(default_factory=lambda: [0] * 5)
    objX: list = field(default_factory=lambda: [16] * 5)
    ropeX: int = 16


def screen(top, shaft, hung=(), hard=False, taken=()):
    """The four cells from level `top` down, as the kernel's bytes. `hung`
    is the cells whose holes have ropes; the hatch's is always there.
    `taken` is the coil bits already picked up."""
    s = Screen(ropeX=hole_x(shaft) + 7)
    lips = set(lv for lv, sh in hung if sh == shaft) | ({-1} if shaft == START_SHAFT else set())
    roped = False                                       # a rope from the screen above, through the holes
    lv = top - 1                                        # that end at this one's ceiling
    while floor(lv, shaft) == HOLE:
        roped = roped or lv in lips
        lv -= 1
    for k in range(5):
        lv = top + k - 1                                # the floor that is ledge k
        s.ledge[k] = ledge_byte(lv, shaft)
        if floor(lv, shaft) != HOLE:
            roped = False
        elif lv in lips:
            roped = True
        s.info[k] = 2 if roped else 0
    for k in range(4):
        level = top + k
        s.info[k] |= (0 if door(level, shaft - 1) else 0xC0) | (0 if door(level, shaft) else 0x30)
        kind, x = thing(level, shaft, hard)
        if kind == K_ROTTEN or (kind == K_COIL and coil_bit(level, shaft) in taken):
            kind = NONE
        s.kind[k], s.objX[k] = kind, x
    if floor(top + 3, shaft) == LADDER:                 # a ladder down through the bottom floor shows in it
        s.kind[4], s.objX[4] = K_LADDER, thing(top + 4, shaft, hard)[1]
    return s


# ---- the climber: one frame at a time ------------------------------------
WALK, FALL, JUMP, ON_LADDER, ON_ROPE = 0, 1, 2, 3, 4
PLAY, WAIT, OVER = 0, 1, 0x80
FLOOR_G = [20, 41, 62, 83, 104]     # the pair the climber's boots are on, standing on each floor of a screen
X_MIN, X_MAX = 16, 136
REACH_LADDER = 4        # pixels either side of a ladder from which it can be taken
REACH_ROPE = 8          # and of a rope: it hangs in the middle of a hole 16 wide
FALL_DEAD = 42          # pairs fallen that cost a life: two levels
HATCH_G = 10            # as high as the hatch's rope goes
JUMP_ARC = [0, -1, -2, -3, -3, -4, -4, -4, -5, -5, -5, -5, -4, -4, -4, -3, -3, -2, -1, 0]   # pairs, by frame
JUMP_T = len(JUMP_ARC) - 1
LIVES = 3
MAX_HUNG = 12           # ropes the cartridge can remember: a list of cells


@dataclass
class Game:
    top: int = 0            # the level at the top of the screen: 0, 4, 8 or 12
    shaft: int = START_SHAFT
    lvl: int = 0            # the cell the climber is in, counted from the top of the screen: 0 to 4
    x: int = 0
    g: int = 20
    mode: int = WALK
    t: int = 0              # frames into a jump, or pairs fallen
    jdir: int = 0           # the way a jump is going: -1, 0, 1
    pose: int = 0
    ropes: int = ROPES
    lives: int = LIVES
    frameCnt: int = 0
    firePrev: int = 0
    safeCell: int = 0       # where he last stood: level << 4 | shaft
    safeX: int = 0
    gState: int = PLAY
    hard: bool = False
    hung: set = field(default_factory=set)      # (level, shaft)
    taken: set = field(default_factory=set)     # coil bits
    scr: Screen = None
    building: bool = False  # the screen was made again this frame: the cartridge shows a black frame for it
    variation: int = 0

    def build(s):
        s.scr = screen(s.top, s.shaft, s.hung, s.hard, s.taken)
        s.building = True

    @property
    def level(s):
        return s.top + s.lvl


def new_game(variation=0, hard=False):
    s = Game(ropes=ROPES + variation, hard=hard, firePrev=0x80)    # fire has to be let go before it counts
    s.variation = variation
    s.x = hole_x(START_SHAFT) + 4                       # under the hatch, at the foot of its rope
    s.safeCell, s.safeX = START_SHAFT, s.x
    s.build()
    return s


def supported(s):
    """Is there floor under either boot? The boots are pixels 1 and 6 of the eight."""
    if s.scr.ledge[s.lvl + 1] == 0:
        return True
    hx = s.scr.ropeX - 7
    return not hx - 1 <= s.x <= hx + 9


def die(s):
    s.lives -= 1
    if s.lives == 0:
        s.gState = OVER
        return
    s.top, s.lvl, s.shaft = (s.safeCell >> 4) & ~3, (s.safeCell >> 4) & 3, s.safeCell & 15
    s.x, s.g, s.mode = s.safeX, FLOOR_G[s.lvl], WALK
    s.build()


def step(s, stick="", fire=False):
    """One frame of overscan."""
    s.frameCnt = (s.frameCnt + 1) & 0xFF
    pressed = fire and not s.firePrev
    s.firePrev = 0x80 if fire else 0
    s.building = False
    if s.gState != PLAY:
        return
    scr, rope_x = s.scr, s.scr.ropeX - 3                # where he hangs on the rope
    even = s.frameCnt & 1 == 0
    if s.mode == WALK:
        if pressed:
            s.mode, s.t, s.jdir = JUMP, 0, 1 if "R" in stick else -1 if "L" in stick else 0
            return
        if "R" in stick:
            s.x += 1
            s.pose = s.frameCnt >> 3 & 1
            if s.x > X_MAX:
                if scr.info[s.lvl] & 0x30:
                    s.x = X_MAX
                else:                                   # a doorway: the next shaft
                    s.shaft, s.x = s.shaft + 1, X_MIN
                    s.build()
                    return
        elif "L" in stick:
            s.x -= 1
            s.pose = s.frameCnt >> 3 & 1
            if s.x < X_MIN:
                if scr.info[s.lvl] & 0xC0:
                    s.x = X_MIN
                else:
                    s.shaft, s.x = s.shaft - 1, X_MAX
                    s.build()
                    return
        if "U" in stick:
            if scr.kind[s.lvl] == K_LADDER and abs(s.x - scr.objX[s.lvl]) <= REACH_LADDER:
                s.x, s.mode = scr.objX[s.lvl], ON_LADDER
                return
            if scr.info[s.lvl] & 2 and abs(s.x - rope_x) <= REACH_ROPE:
                s.x, s.mode = rope_x, ON_ROPE
                return
        if "D" in stick:
            if scr.kind[s.lvl + 1] == K_LADDER and abs(s.x - scr.objX[s.lvl + 1]) <= REACH_LADDER:
                s.x, s.lvl, s.mode = scr.objX[s.lvl + 1], s.lvl + 1, ON_LADDER
                return
            if scr.ledge[s.lvl + 1] and abs(s.x - rope_x) <= REACH_ROPE:    # at the lip of a hole
                if scr.info[s.lvl + 1] & 2:
                    s.x, s.mode = rope_x, ON_ROPE
                    return
                if s.ropes and len(s.hung) < MAX_HUNG:  # hang one: it is there for good
                    s.ropes -= 1
                    s.hung.add((s.level, s.shaft))
                    s.build()
                    return
        if not supported(s):
            s.lvl, s.mode, s.t = s.lvl + 1, FALL, 0
            return
        s.safeCell, s.safeX = s.level << 4 | s.shaft, s.x
        if scr.kind[s.lvl] == K_COIL and abs(s.x - scr.objX[s.lvl]) < 8:
            s.ropes = min(9, s.ropes + 1)
            s.taken.add(coil_bit(s.level, s.shaft))
            s.build()
    elif s.mode == JUMP:
        s.t += 1
        s.x = max(X_MIN, min(X_MAX, s.x + s.jdir))
        s.g = FLOOR_G[s.lvl] + JUMP_ARC[s.t]
        if s.t == JUMP_T:
            if supported(s):
                s.mode = WALK
            else:
                s.lvl, s.mode, s.t = s.lvl + 1, FALL, 0
    elif s.mode == FALL:
        s.g += 1
        s.t += 1
        if s.g == FLOOR_G[s.lvl]:
            if supported(s):
                s.mode = WALK
                if s.t >= FALL_DEAD:
                    die(s)
                    return
            else:
                s.lvl += 1
    elif s.mode == ON_LADDER:
        if even and "U" in stick:
            s.g -= 1
            if s.g == FLOOR_G[s.lvl] - 21:              # the floor above
                s.lvl, s.mode = s.lvl - 1, WALK
        elif even and "D" in stick:
            if s.g == FLOOR_G[s.lvl]:
                s.mode = WALK
            else:
                s.g += 1
                if s.g == FLOOR_G[s.lvl]:
                    s.mode = WALK
    elif s.mode == ON_ROPE:
        at_floor = s.g == FLOOR_G[s.lvl]
        hole_here = at_floor and s.lvl < 4 and scr.ledge[s.lvl + 1] != 0
        if at_floor and ("L" in stick or "R" in stick):     # step off at a floor
            hx = scr.ropeX - 7
            s.x = min(X_MAX, hx + 16) if "R" in stick else max(X_MIN, hx - 8)
            s.mode = WALK
        elif even and "U" in stick:
            if at_floor and not scr.info[s.lvl] & 2:
                pass                                    # the top of the rope
            elif s.top == 0 and s.lvl == 0 and s.g <= HATCH_G:
                pass                                    # the hatch. M5: with the shovel, out
            else:
                s.g -= 1
                if s.g == FLOOR_G[s.lvl] - 21:
                    s.lvl -= 1
        elif even and "D" in stick:
            if at_floor and not hole_here:
                s.mode = WALK                           # the foot
            else:
                if at_floor:
                    s.lvl += 1
                s.g += 1
                if s.g == FLOOR_G[s.lvl] and s.lvl < 4 and scr.ledge[s.lvl + 1] == 0:
                    s.mode = WALK
    if s.g < 5 and s.top > 0:                           # through the top of the screen
        s.top, s.g, s.lvl = s.top - 4, s.g + 84, s.lvl + 4
        s.build()
    elif s.g > 92:                                      # or the bottom
        s.top, s.g, s.lvl = s.top + 4, s.g - 84, s.lvl - 4
        s.build()
