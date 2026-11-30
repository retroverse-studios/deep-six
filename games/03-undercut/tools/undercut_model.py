#!/usr/bin/env python3
"""Undercut's rules, as the cartridge will play them: the model.

The shaft is 16 cells wide between two rock walls, and the screen holds 12
rows of it. Nothing below the screen exists yet: each new bottom row is
made from one step of the series' 16-bit LFSR when the view scrolls, so
the shaft is the same in every game. Row 1,003 is the last: below it the
dirt ends, and digging into the next row breaks through into the Hollow.

A cell is dirt, half dug or open. Each row holds at most one thing: a
boulder, a gem or a diamond. Boulders that lose what is under them wobble
and fall. A grub crawls down the tunnels the digger leaves. The view
creeps upward all the time, and if it reaches the digger the roof has him.

The rules, in the order step() runs them each frame. The creep comes first
because the cartridge scrolls in vertical blank, before the logic:
  - the creep: a fraction of a line a frame, faster with depth, two lines a
    frame while the digger is below row 6. Every 14 lines the rows move up
    a slot and a new row is made at the bottom
  - the digger: while the stick is held, every 6 frames he moves a cell, or
    every 10 frames takes a bite of dirt. Two bites open a cell
  - the boulders, every 8 frames: a boulder with nothing under it wobbles
    for three stages of 16 frames, then falls a cell every 8 frames until
    dirt or a thing stops it. If its row already holds a thing it shatters.
    If it fell three rows or more it becomes a diamond
  - the grub, every 10 frames: one cell toward the digger, through open
    cells only

Every number here is a first guess, the author's to tune.
"""
from dataclasses import dataclass, field

COLS, ROWS = 16, 12
SCROLL_LINES = 14           # body lines in a row: the scroll's steps before the rows move up
START_OPEN = 3              # rows at the top that start open: the ledge he comes from
END_ROW = 1003              # the first row past the dirt: digging into it breaks through
SEED = 0x2BA7               # the LFSR's seed: a different one is a different shaft

NONE, BOULDER, WOBBLE1, WOBBLE2, WOBBLE3, GEM, DIAMOND, FALLING, GRUB_L, GRUB_R = range(10)
KIND_NAMES = ["nothing", "boulder", "wobble 1", "wobble 2", "wobble 3", "gem", "diamond", "falling", "grub", "grub"]

# The generator's shares, out of 256, by depth in 128-row bands.
POCKET_SHARE = 64           # a pocket of two to four open cells in a row
BOULDER_SHARE = [80, 88, 96, 104, 112, 120, 128, 136]
GEM_SHARE = [36, 32, 28, 24, 20, 18, 16, 14]

STEP_MOVE = 6               # frames between steps while the stick is held
STEP_DIG = 10               # and between bites
BOULDER_EVERY = 7           # boulders act on frames where frameCnt & 7 == 0,
WOBBLE_EVERY = 15           # and wobble a stage on frames where frameCnt & 15 == 0
DIAMOND_FALL = 3            # rows a boulder must fall to become a diamond
GRUB_STEP = 32              # frames between the grub's steps: slower than digging down, which is 26 a row
GRUB_FRAME = 4              # a grub comes, if there is none, when frameCnt is this: not a boulders' frame
CATCH_UP = 6                # below this row the view scrolls two lines a frame
CREEP = [20, 24, 28, 32, 36, 40, 46, 52]   # 256ths of a line a frame, by depth band
CREEP_A = 12                # more with the left difficulty at A
GRACE = 120                 # frames the creep stops after a life is lost
SCORE_GEM, SCORE_DIAMOND, SCORE_GRUB = 5, 0x20, 0x10   # BCD
MARKS = [0x100, 0x250, 0x500]                          # BCD scores for the mark's first three pips
LIVES = 3                   # in game 1, and one more for each game after
PLAY, WAIT, OVER = 0, 1, 0x80


def rand16(s):
    """The series' 16-bit Galois LFSR, taps $B400, as rand.inc steps it."""
    v = s.rand
    v = (v >> 1) ^ (0xB400 if v & 1 else 0)
    s.rand = v
    return v & 0xFF


@dataclass
class Faller:
    row: int
    col: int
    dist: int = 0


@dataclass
class Grub:
    row: int
    col: int
    kind: int = GRUB_L
    timer: int = GRUB_STEP


@dataclass
class Game:
    dirt: list = field(default_factory=lambda: [[3] * COLS for _ in range(ROWS)])
    thing: list = field(default_factory=lambda: [0] * ROWS)     # kind << 4 | column
    fallers: list = field(default_factory=lambda: [None, None])  # two places for a falling boulder
    grub: Grub = None
    rand: int = SEED
    made: int = 0               # rows made so far, counting the open ones at the top
    scroll: int = 0             # lines of row 0 scrolled away, 0 to 13
    creep: int = 0              # the creep's fraction of a line
    row: int = START_OPEN - 1   # the digger
    col: int = 8
    facing: int = 1
    timer: int = 0
    deepest: int = START_OPEN - 1   # the deepest row he has stood in, on this screen
    score: int = 0              # BCD
    lives: int = LIVES
    variation: int = 0
    hard: bool = False
    frameCnt: int = 0
    grace: int = 0
    gState: int = PLAY
    firePrev: bool = True       # fire has to be let go before it counts
    broke: bool = False         # he broke through
    mark: int = 0

    def kind(s, r):
        return s.thing[r] >> 4

    def thing_at(s, r, c):
        """The kind of the thing resting in a cell, or NONE."""
        return s.kind(r) if s.thing[r] and s.thing[r] & 15 == c else NONE

    def faller_at(s, r, c):
        return any(f and f.row == r and f.col == c for f in s.fallers)

    def abs_row(s, r):
        return s.made - ROWS + r


def bcd_add(a, b):
    """BCD addition, four digits, stopping at 9999."""
    out, carry = 0, 0
    for shift in (0, 4, 8, 12):
        d = (a >> shift & 15) + (b >> shift & 15) + carry
        carry = d > 9
        out |= (d - 10 if carry else d) << shift
    return 0x9999 if carry else out


def dirt_bytes(cells):
    """A row's cells as the cartridge keeps them: dirtA to dirtD. A cell's
    value has bit 1 for its left half and bit 0 for its right."""
    out = [0, 0, 0, 0]
    for c, v in enumerate(cells):
        k, j = c >> 2, c & 3
        left, right = (7 - 2 * j, 6 - 2 * j) if k in (0, 2) else (2 * j, 2 * j + 1)
        out[k] |= (v >> 1 & 1) << left | (v & 1) << right
    return out


# ---- the shaft --------------------------------------------------------------
def make_row(s, above):
    """The next row at the bottom: from the LFSR, or open and empty past the
    end. `above` is the thing byte of the row over it. Returns (cells, thing)."""
    n = s.made
    s.made += 1
    if n < START_OPEN or n >= END_ROW:
        return [0] * COLS, 0
    band = n >> 7                                       # rows are never made past 1,023
    cells = [3] * COLS
    under = above & 15 if above else -1                 # nothing may be made under the thing above
    a = rand16(s)
    if a < POCKET_SHARE:                                # a pocket of 2 to 4
        w = 2 + (a >> 1 & 1) + (a >> 2 & 1)
        c0 = min(s.rand >> 8 & 15, COLS - w)
        if not c0 <= under < c0 + w:
            for c in range(c0, c0 + w):
                cells[c] = 0
    b = rand16(s)
    kind = BOULDER if b < BOULDER_SHARE[band] else GEM if b < BOULDER_SHARE[band] + GEM_SHARE[band] else NONE
    if n == END_ROW - 1:
        kind = NONE                                     # nothing in the last row, over the Hollow
    thing = 0
    if kind:
        c = s.rand >> 8 & 15
        if c == under:
            c ^= 8
        cells[c] = 0                                    # a thing sits in an open cell
        thing = kind << 4 | c
    return cells, thing


def whole_shaft():
    """Every row of the shaft, from the top, as made with no scrolling game in
    the way: [(cells, thing)]. The generator reads only the row above's thing,
    and nothing in play changes the LFSR, so these are the rows a game meets."""
    s = Game()
    rows, above = [], 0
    while s.made < END_ROW + 2:
        cells, thing = make_row(s, above)
        rows.append((cells, thing))
        above = thing
    return rows


def new_game(variation=0, hard=False, state=PLAY):
    s = Game(variation=variation, hard=hard, lives=LIVES + variation, gState=state, rand=SEED)
    above = 0
    for r in range(ROWS):
        s.dirt[r], s.thing[r] = make_row(s, above)
        above = s.thing[r]
    return s


def shift(s):
    """The rows move up a slot and a new one is made at the bottom."""
    s.dirt = s.dirt[1:] + [None]
    s.thing = s.thing[1:] + [0]
    s.dirt[ROWS - 1], s.thing[ROWS - 1] = make_row(s, s.thing[ROWS - 2])
    s.row -= 1
    s.deepest -= 1
    for i, f in enumerate(s.fallers):
        if f:
            f.row -= 1
            if f.row < 0:
                s.fallers[i] = None
    if s.grub:
        s.grub.row -= 1
        if s.grub.row < 0:
            s.grub = None
    if s.row < 0:                                       # the roof has him
        s.row = 0
        s.dirt[0][s.col] = 0
        if s.thing_at(0, s.col):
            s.thing[0] = 0
        die(s)


def creep(s):
    if s.grace:
        s.grace -= 1
        return
    if s.row > CATCH_UP:
        lines = 2
    else:
        s.creep += CREEP[s.made >> 7] + (CREEP_A if s.hard else 0)
        lines, s.creep = s.creep >> 8, s.creep & 0xFF
    for _ in range(lines):
        s.scroll += 1
        if s.scroll == SCROLL_LINES:
            s.scroll = 0
            shift(s)
            if s.gState != PLAY:
                return


# ---- the digger -------------------------------------------------------------
def die(s):
    s.lives -= 1
    s.grace = GRACE
    s.grub = None
    if s.lives == 0:
        end(s)


END_WAIT = 60               # frames after the end before fire starts another game


def end(s):
    s.gState = OVER
    s.grace = END_WAIT
    s.mark = sum(s.score >= m for m in MARKS) + s.broke


def dig(s, stick):
    if not stick:
        s.timer = 0
        return
    if s.timer:
        s.timer -= 1
        return
    dr = 1 if "D" in stick else -1 if "U" in stick else 0
    dc = 0 if dr else 1 if "R" in stick else -1 if "L" in stick else 0
    if dc:
        s.facing = dc
    r, c = s.row + dr, s.col + dc
    if not (0 <= c < COLS and 0 <= r < ROWS):
        return
    k = s.thing_at(r, c)
    if BOULDER <= k <= WOBBLE3 or s.faller_at(r, c):
        return                                          # a boulder: in version 1 it cannot be pushed
    if s.dirt[r][c]:                                    # a bite: the half nearer him, or the left going up or down
        half = 1 if dc < 0 else 2
        s.dirt[r][c] &= ~half if s.dirt[r][c] & half else ~(3 - half)
        s.timer = STEP_DIG - 1
        return
    s.row, s.col, s.timer = r, c, STEP_MOVE - 1
    if k in (GEM, DIAMOND):
        s.score = bcd_add(s.score, SCORE_GEM if k == GEM else SCORE_DIAMOND)
        s.thing[r] = 0
    if r > s.deepest:
        s.deepest = r
        s.score = bcd_add(s.score, 1)
    if s.grub and (s.grub.row, s.grub.col) == (r, c):
        die(s)
        return
    if s.abs_row(r) >= END_ROW:                         # through the last of the dirt: into the Hollow
        s.broke = True
        end(s)


# ---- boulders -----------------------------------------------------------------
def supported(s, r, c):
    """Dirt or a thing under a cell. The bottom row's floor is out of sight and taken as there."""
    return r == ROWS - 1 or s.dirt[r + 1][c] != 0 or s.thing_at(r + 1, c) != NONE or s.faller_at(r + 1, c)


def boulders(s):
    if s.frameCnt & BOULDER_EVERY:
        return
    for i, f in enumerate(s.fallers):                   # the falling ones first
        if not f:
            continue
        r, c = f.row + 1, f.col
        if r >= ROWS or s.dirt[r][c] or s.thing_at(r, c) or s.faller_at(r, c):
            s.fallers[i] = None                         # it lands
            if not s.thing[f.row]:                      # in a row with a thing already it shatters
                s.thing[f.row] = (DIAMOND if f.dist >= DIAMOND_FALL else BOULDER) << 4 | c
            continue
        f.row, f.dist = r, f.dist + 1
        if (s.row, s.col) == (r, c):
            s.fallers[i] = None
            die(s)
            if s.gState != PLAY:
                return
        elif s.grub and (s.grub.row, s.grub.col) == (r, c):
            s.grub = None
            s.score = bcd_add(s.score, SCORE_GRUB)
    wobble = not s.frameCnt & WOBBLE_EVERY
    for r in range(ROWS - 1, -1, -1):                   # then the resting ones, from the bottom up
        k, c = s.kind(r), s.thing[r] & 15
        if not BOULDER <= k <= WOBBLE3:
            continue
        if supported(s, r, c):
            s.thing[r] = BOULDER << 4 | c
        elif wobble:
            if k < WOBBLE3:
                s.thing[r] += 0x10
            elif None in s.fallers:
                s.thing[r] = 0
                s.fallers[s.fallers.index(None)] = Faller(r, c)


# ---- the grub -------------------------------------------------------------------
def open_cell(s, r, c):
    return 0 <= r < ROWS and 0 <= c < COLS and not s.dirt[r][c] and not s.thing_at(r, c) and not s.faller_at(r, c)


def grub(s):
    g = s.grub
    if g is None:
        if s.frameCnt == GRUB_FRAME:                    # one comes out of the tunnel at the top
            for c in range(COLS):
                if open_cell(s, 0, c) and (s.row, s.col) != (0, c):
                    s.grub = Grub(0, c)
                    break
        return
    g.timer -= 1
    if g.timer:
        return
    g.timer = GRUB_STEP
    dr = (s.row > g.row) - (s.row < g.row)
    dc = (s.col > g.col) - (s.col < g.col)
    for r, c in ((g.row + dr, g.col), (g.row, g.col + dc)):
        if (r, c) != (g.row, g.col) and (open_cell(s, r, c) or (r, c) == (s.row, s.col)):
            if c != g.col:
                g.kind = GRUB_R if c > g.col else GRUB_L
            g.row, g.col = r, c
            if (r, c) == (s.row, s.col):
                die(s)
            return


# ---- a frame --------------------------------------------------------------------
def step(s, stick="", fire=False):
    """One frame of overscan. Returns True when fire starts a game: the
    caller makes it with new_game(), as it does for RESET."""
    if s.gState == PLAY:                                # the cartridge does this in vertical blank,
        creep(s)                                        # before the frame's input is read
    s.frameCnt = (s.frameCnt + 1) & 0xFF
    pressed = fire and not s.firePrev
    s.firePrev = fire
    if s.gState != PLAY:
        if s.grace:
            s.grace -= 1
        return pressed and (s.gState == WAIT or s.grace == 0)
    dig(s, stick)
    if s.gState != PLAY:
        return
    boulders(s)
    if s.gState != PLAY:
        return
    grub(s)
