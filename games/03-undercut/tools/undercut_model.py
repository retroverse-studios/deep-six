#!/usr/bin/env python3
"""Undercut's rules, as the cartridge will play them: the model.

The shaft is 16 cells wide between two rock walls, and the screen holds 12
rows of it. Nothing below the screen exists yet: each new bottom row is
made from one step of the series' 16-bit LFSR when the view scrolls, so
the shaft is the same in every game. Row 1,003 is the last: below it the
dirt ends, and digging into the next row breaks through into the Hollow.

A cell is dirt, half dug or open. Each row holds at most one thing: a
boulder, a gem, a diamond, a rock or the pick. Every 64 rows from row 124
three rows are a cavern: open, but for pillars of dirt under whatever is
above, so that every boulder still starts on dirt.

He has stamina, not lives: 255 at the start. Every cell he digs out costs
1. A gem gives some back and a diamond more. A falling boulder, the grub, a
worm and the roof each take a share. Under 64 he is tired and digs more
slowly, and at 0 the game is over. A rock cannot be dug until he has the
pick, which lies in the cavern at row 317 and also makes him dig faster. Boulders that lose what is under them wobble
and fall. A grub crawls down the tunnels the digger leaves. The view
creeps upward all the time, and if it reaches the digger the roof has him.

The rules, in the order step() runs them each frame. The creep comes first
because the cartridge scrolls in vertical blank, before the logic:
  - the creep: a fraction of a line a frame, faster with depth, two lines a
    frame while the digger is below row 6. Every 14 lines the rows move up
    a slot and a new row is made at the bottom
  - the digger: while the stick is held, every 6 frames he moves a cell, or
    every 10 frames takes a bite of dirt. Two bites open a cell. With fire
    held, a step left or right into a boulder pushes it a cell, if the cell
    beyond is open, and he steps where it was
  - the boulders, every 8 frames: a boulder with nothing under it wobbles
    for three stages of 16 frames, then falls a cell every 8 frames until
    dirt or a thing stops it. If its row already holds a thing it shatters.
    If it fell three rows or more it becomes a diamond
  - the grub, every 24 frames: one cell toward the digger, through open
    cells only
  - the worm: one comes out of a wall two rows below him every 256 frames
    if there is none, and every 16 frames eats a cell along its row, until
    a thing stops it or it reaches the other wall

Sound: channel 0 plays one byte at a time, its low four bits to AUDC0 and
its low five to AUDF0, with a count whose low four bits are the volume, as
in the series' other games. Channel 1 is the rumble: a knock each time the
rows move up, so its tempo is the creep's.

Every number here is a first guess, the author's to tune.
"""
from dataclasses import dataclass, field

COLS, ROWS = 16, 12
SCROLL_LINES = 14           # body lines in a row: the scroll's steps before the rows move up
START_OPEN = 3              # rows at the top that start open: the ledge he comes from
END_ROW = 1003              # the first row past the dirt: digging into it breaks through
SEED = 0x2BA7               # the LFSR's seed: a different one is a different shaft

NONE, BOULDER, WOBBLE1, WOBBLE2, WOBBLE3, GEM, DIAMOND, FALLING, GRUB_L, GRUB_R, ROCK, PICK, WORM, PITON = range(14)
KIND_NAMES = ["nothing", "boulder", "wobble 1", "wobble 2", "wobble 3", "gem", "diamond", "falling", "grub", "grub",
              "rock", "pick", "worm"]

# The generator's shares, out of 256, by depth in 128-row bands.
POCKET_SHARE = 64           # a pocket of two to four open cells in a row
BOULDER_SHARE = [80, 88, 96, 104, 112, 120, 128, 136]
GEM_SHARE = [36] * 8          # gems keep coming all the way down: they are his food
ROCK_SHARE = [0, 12, 20, 28, 36, 44, 52, 60]
CAVE_FROM = 60              # rows 60 to 62 of every 64 are a cavern, from the second 64
PICK_ROW = 317              # the pick: a cavern row in the third band

STEP_MOVE = 6               # frames between steps while the stick is held
STEP_DIG = 10               # and between bites
STEP_PICK = 6               # between bites with the pick
TIRED_EXTRA = 6             # and more frames a bite while he is tired
BOULDER_EVERY = 7           # boulders act on frames where frameCnt & 7 == 0,
WOBBLE_EVERY = 15           # and wobble a stage on frames where frameCnt & 15 == 0
DIAMOND_FALL = 3            # rows a boulder must fall to become a diamond
GRUB_STEP = 24              # frames between the grub's steps: a little faster than digging down, 26 a row
GRUB_FRAME = 4              # a grub comes, if there is none, when frameCnt is this: not a boulders' frame
CATCH_UP = 6                # below this row the view scrolls two lines a frame
CREEP = [44, 50, 56, 62, 68, 74, 80, 88]   # 256ths of a line a frame, by depth band: a row in 81 frames to 41
CREEP_A = 16                # more with the left difficulty at A
GRACE = 120                 # frames the creep stops after a life is lost
SCORE_GEM, SCORE_DIAMOND, SCORE_GRUB = 5, 0x20, 0x10   # BCD
MARKS = [0x100, 0x250, 0x500]                          # BCD scores for the mark's first three pips
STAM_START = 255            # stamina: 1 a cell dug out
TIRED = 64                  # under this he digs more slowly
GEM_STAM = 24               # a gem gives this, and 8 more for each game number after the first
DIAMOND_STAM = 64
CRUSH_STAM = 16             # a grub or a worm crushed by a boulder
HURT_ROOF, HURT_BOULDER, HURT_GRUB, HURT_WORM = 48, 64, 24, 16
WORM_FRAME = 140            # a worm comes, if there is none, when frameCnt is this,
WORM_PHASE = 9              # and eats a cell on frames where frameCnt & 15 is this
PLAY, WAIT, OVER = 0, 1, 0x80
F_DUG = 1                   # flags: his last act was a bite, so he holds the shovel down
F_WORM_R = 2                # the worm goes right
F_PICK = 4                  # he has the pick

SND_BITE = 0x18             # a bite of dirt: a low hiss, short
SND_PUSH = 0x16             # a boulder pushed: a scrape
SND_WOBBLE = 0x0F           # each stage of a wobble: a rattle. The warning
SND_LAND = 0x06             # a boulder lands: a knock
SND_SHATTER = 0x08          # a boulder shatters: a hiss
SND_DIAMOND = 0x14          # a fall makes a diamond: a clean note, twice
SND_GEM = 0x04              # a gem taken: a high note. A diamond: twice
SND_GRUB = 0x13             # a grub crushed
SND_LOST = 0x07             # a life lost: a buzz, twice
SND_OUT = 0x0C              # through into the Hollow, or the pick found: a note, twice
RUMBLE = 0x1F               # channel 1, each time the rows move up
RUMBLE_N = 6                # its count
BITE_N, PUSH_N, WOBBLE_N, LONG = 5, 8, 10, 31   # counts: under 16 is one fading note, 31 is two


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
class Worm:
    row: int
    col: int
    right: bool


@dataclass
class Game:
    dirt: list = field(default_factory=lambda: [[3] * COLS for _ in range(ROWS)])
    thing: list = field(default_factory=lambda: [0] * ROWS)     # kind << 4 | column
    fallers: list = field(default_factory=lambda: [None, None])  # two places for a falling boulder
    grub: Grub = None
    worm: Worm = None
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
    stam: int = STAM_START
    pick: bool = False
    variation: int = 0
    hard: bool = False
    frameCnt: int = 0
    pgCnt: int = 0          # frameCnt's wraps: the page the wait shows
    grace: int = 0
    gState: int = PLAY
    firePrev: bool = True       # fire has to be let go before it counts
    broke: bool = False         # he broke through
    mark: int = 0
    dug: bool = False           # his last act was a bite
    snd0: int = 0               # channel 0's count
    snd1: int = 0               # and channel 1's
    vol0: int = 0               # what the sound chip was last sent: not RAM
    vol1: int = 0
    audc0: int = 0
    audf0: int = 0
    audc1: int = 0
    audf1: int = 0

    def kind(s, r):
        return s.thing[r] >> 4

    def thing_at(s, r, c):
        """The kind of the thing resting in a cell, or NONE."""
        return s.kind(r) if s.thing[r] and s.thing[r] & 15 == c else NONE

    def worm_at(s, r, c):
        return s.worm is not None and (s.worm.row, s.worm.col) == (r, c)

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
    if is_cave(n):                                      # a cavern: open, but for a pillar under the thing above
        cells = [0] * COLS
        if under >= 0:
            cells[under] = 3
    elif a < POCKET_SHARE:                              # a pocket of 2 to 4
        w = 2 + (a >> 1 & 1) + (a >> 2 & 1)
        c0 = min(s.rand >> 8 & 15, COLS - w)
        if not c0 <= under < c0 + w:
            for c in range(c0, c0 + w):
                cells[c] = 0
    b = rand16(s)
    share = BOULDER_SHARE[band] + GEM_SHARE[band]
    kind = BOULDER if b < BOULDER_SHARE[band] else GEM if b < share else ROCK if b < share + ROCK_SHARE[band] else NONE
    if n == PICK_ROW:
        kind = PICK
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


def is_cave(n):
    return n >= 64 and CAVE_FROM <= n & 63 < CAVE_FROM + 3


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
    s = Game(variation=variation, hard=hard, gState=state, rand=SEED)
    above = 0
    for r in range(ROWS):
        s.dirt[r], s.thing[r] = make_row(s, above)
        above = s.thing[r]
    return s


def snd(s, v, count=15):
    """Channel 0 plays the byte v: one fading note, or two with a count of 31."""
    s.audc0, s.audf0, s.snd0 = v & 15, v & 31, count


def shift(s):
    """The rows move up a slot and a new one is made at the bottom."""
    s.audc1, s.audf1, s.snd1 = RUMBLE & 15, RUMBLE & 31, RUMBLE_N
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
    if s.worm:
        s.worm.row -= 1
        if s.worm.row < 0:
            s.worm = None
    if s.row < 0:                                       # the roof has him
        s.row = 0
        s.dirt[0][s.col] = 0
        if s.thing_at(0, s.col):
            s.thing[0] = 0
        hurt(s, HURT_ROOF)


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
def hurt(s, n):
    """He is hit: stamina lost, the creep waits, and the grub goes."""
    snd(s, SND_LOST, LONG)
    s.grace = GRACE
    s.grub = None
    tire(s, n)


def tire(s, n):
    s.stam = max(0, s.stam - n)
    if s.stam == 0:
        end(s)


def rest(s, n):
    s.stam = min(255, s.stam + n)


END_WAIT = 60               # frames after the end before fire starts another game


def end(s):
    s.gState = OVER
    s.grace = END_WAIT
    snd(s, SND_OUT if s.broke else SND_LOST, LONG)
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
    if BOULDER <= k <= WOBBLE3:                         # a boulder: with fire, pushed along its row
        b = c + dc
        if dc and s.firePrev and 0 <= b < COLS and open_cell(s, r, b) and \
                not (s.grub and (s.grub.row, s.grub.col) == (r, b)):
            s.thing[r] = BOULDER << 4 | b
            s.col, s.timer, s.dug = c, STEP_MOVE - 1, False
            snd(s, SND_PUSH, PUSH_N)
        return
    if s.faller_at(r, c):
        return
    if k == ROCK:                                       # with the pick, a rock in one bite
        if s.pick:
            s.thing[r] = 0
            bite(s, 2)
        return
    if s.dirt[r][c]:                                    # a bite: the half nearer him, or the left going up or down
        half = 1 if dc < 0 else 2
        s.dirt[r][c] &= ~half if s.dirt[r][c] & half else ~(3 - half)
        bite(s, 0 if s.dirt[r][c] else 1)
        return
    s.row, s.col, s.timer, s.dug = r, c, STEP_MOVE - 1, False
    if k in (GEM, DIAMOND):
        s.score = bcd_add(s.score, SCORE_GEM if k == GEM else SCORE_DIAMOND)
        s.thing[r] = 0
        snd(s, SND_GEM, 15 if k == GEM else LONG)
        rest(s, GEM_STAM + 8 * s.variation if k == GEM else DIAMOND_STAM)
    elif k == PICK:
        s.thing[r], s.pick = 0, True
        snd(s, SND_OUT, LONG)
    if r > s.deepest:
        s.deepest = r
        s.score = bcd_add(s.score, 1)
    if s.grub and (s.grub.row, s.grub.col) == (r, c):
        hurt(s, HURT_GRUB)
        return
    if s.worm_at(r, c):
        s.worm = None
        hurt(s, HURT_WORM)
        return
    if s.abs_row(r) >= END_ROW:                         # through the last of the dirt: into the Hollow
        s.broke = True
        s.thing[r - 1] = PITON << 4 | c                 # the piton he catches, in the side of the
        end(s)                                          # hole he came down: r is never 0


def bite(s, cost):
    """A bite taken, and the cell's cost if it is now open: the time it took
    depends on the pick and on how tired he is."""
    n = (STEP_PICK if s.pick else STEP_DIG) + (TIRED_EXTRA if s.stam < TIRED else 0)
    s.timer, s.dug = n - 1, True
    snd(s, SND_BITE, BITE_N)
    tire(s, cost)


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
            if s.thing[f.row]:                          # in a row with a thing already it shatters
                snd(s, SND_SHATTER)
            elif f.dist >= DIAMOND_FALL:
                s.thing[f.row] = DIAMOND << 4 | c
                snd(s, SND_DIAMOND, LONG)
            else:
                s.thing[f.row] = BOULDER << 4 | c
                snd(s, SND_LAND)
            continue
        f.row, f.dist = r, f.dist + 1
        if (s.row, s.col) == (r, c):
            s.fallers[i] = None
            hurt(s, HURT_BOULDER)
            if s.gState != PLAY:
                return
        elif s.grub and (s.grub.row, s.grub.col) == (r, c):
            s.grub = None
            crushed(s)
        elif s.worm_at(r, c):
            s.worm = None
            crushed(s)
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
                snd(s, SND_WOBBLE, WOBBLE_N)
            elif None in s.fallers:
                s.thing[r] = 0
                s.fallers[s.fallers.index(None)] = Faller(r, c)


def crushed(s):
    s.score = bcd_add(s.score, SCORE_GRUB)
    rest(s, CRUSH_STAM)
    snd(s, SND_GRUB)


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
                hurt(s, HURT_GRUB)
            return


# ---- the worm -------------------------------------------------------------------
def worm(s):
    w = s.worm
    if w is None:
        if s.frameCnt == WORM_FRAME and s.row + 2 < ROWS:   # out of a wall two rows below him
            r, right = s.row + 2, s.made & 1 == 0
            c = 0 if right else COLS - 1
            if not s.thing_at(r, c) and not s.faller_at(r, c):
                s.worm = Worm(r, c, right)
                s.dirt[r][c] = 0
        return
    if s.frameCnt & 15 != WORM_PHASE:
        return
    c = w.col + (1 if w.right else -1)
    if not 0 <= c < COLS or s.thing_at(w.row, c) or s.faller_at(w.row, c):
        s.worm = None                                   # into the wall, or a thing in the way: back into the dirt
        return
    s.dirt[w.row][c] = 0
    w.col = c
    if (w.row, c) == (s.row, s.col):
        s.worm = None
        hurt(s, HURT_WORM)


# ---- a frame --------------------------------------------------------------------
def step(s, stick="", fire=False):
    """One frame of overscan. Returns True when fire starts a game: the
    caller makes it with new_game(), as it does for RESET."""
    if s.gState == PLAY:                                # the cartridge does this in vertical blank,
        creep(s)                                        # before the frame's input is read
    for ch in (0, 1):                                   # the driver: each count runs down, and its
        n = getattr(s, f"snd{ch}")                      # low four bits are the volume
        if n:
            n -= 1
            setattr(s, f"snd{ch}", n)
        setattr(s, f"vol{ch}", n & 15)
    s.frameCnt = (s.frameCnt + 1) & 0xFF
    if s.frameCnt == 0:
        s.pgCnt = (s.pgCnt + 1) & 0xFF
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
    if s.gState != PLAY:
        return
    worm(s)
