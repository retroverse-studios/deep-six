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
K2 = 0xA6               # and the second hash's
START_SHAFT = 10        # the shaft under the hatch
FLOORS = [SEALED, LADDER, HOLE, HOLE]                   # by two bits of the first hash
THINGS = [NONE, NONE, K_COIL, K_BAT, K_DRIP, K_ROTTEN, NONE, NONE]  # by three more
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
    if level == 15:
        return SEALED                                   # the cave's floor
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
    return THINGS[h1 >> 3 & 7], x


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
    kind: list = field(default_factory=lambda: [0] * 4)
    objX: list = field(default_factory=lambda: [16] * 4)
    ropeX: int = 16


def screen(top, shaft, hung=(), hard=False):
    """The four cells from level `top` down, as the kernel's bytes. `hung`
    is the cells whose holes have ropes; the hatch's is always there."""
    s = Screen(ropeX=hole_x(shaft) + 7)
    roped = set()                                       # the levels a rope hangs through
    for lip in [lv for lv, sh in hung if sh == shaft] + ([-1] if shaft == START_SHAFT else []):
        roped.update(range(lip + 1, pitch_foot(lip, shaft) + 1))
    for k in range(5):
        s.ledge[k] = ledge_byte(top + k - 1, shaft)
    for k in range(4):
        level = top + k
        left = 0 if door(level, shaft - 1) else 0xC0
        right = 0 if door(level, shaft) else 0x30
        s.info[k] = left | right | (2 if level in roped else 0)
        kind, x = thing(level, shaft, hard)
        s.kind[k], s.objX[k] = (kind if kind != K_ROTTEN else NONE), x
    s.info[4] = 2 if top + 4 in roped else 0
    return s
