#!/usr/bin/env python3
"""Soundings' rules, in the bytes and the arithmetic the ROM uses.

The model owns the rules (docs/05-handoff-brief.md, rule 3). The ROM is
ported from it, and tools/gate8.py compares the two byte for byte after
every frame, so every field here is a byte of the ROM's RAM under the
same name, and every step is one the 6502 does the same way.

What a frame is. The picture is drawn from the state the last frame left.
The TIA latches what the submarine's pixels touched in it: `touch()` here
works that out from the state, and tools/trench_sweep.py checks it against
Gopher2600's latches. Then `step()` is overscan's logic: it takes that
byte and the stick, and makes the next state.

The trench. A band is 12 pairs of lines and two wall rows; the screen
shows 8 band slots. Every 12 pairs the slots move up and `new_band()`
makes slot 7 from the LFSR: its two rows, each a step of a random walk
from the row above, and its thing. The world is the same in every game:
only the generator steps the LFSR.

Numbers here are starting values. Section 6 of the spec says which are
the author's to tune.
"""
from dataclasses import dataclass, field

# ---- the rules' numbers ------------------------------------------------
O2_FULL = 64
O2_MINE = 21            # a mine or an eel: a third of the tank
O2_VENT = 16            # a vent: a quarter
O2_PING = 2             # a ping
REACH = [8, 8, 8, 4, 4] # rows a ping reaches, by zone. Half that with the left difficulty at A
SUB_MIN, SUB_MAX = 16, 136
VX_STEP, VX_MAX = 2, 24  # sixteenths of a pixel a frame: the drift
SUB_TOP = 28            # the submarine's pairs, counted from the top of the trench: 28 to 35
FLOOR = 0x6000          # BCD fathoms
LOCK = 30               # frames fire is ignored after a run ends, until sound does it (decision 28)

PLAY, WAIT, OVER = 0, 1, 0x80
NONE, MINE, EEL, VENT, JELLY, WRECK = 0, 1, 2, 3, 4, 5

# The wall's width, in columns of 4 pixels from each edge, by zone: least, most.
W_MIN = [2, 2, 2, 2, 6]
W_MAX = [10, 10, 10, 10, 12]
GAP_MIN = 6             # columns between wall and pillar: 24 pixels, three submarines
MINE_ROOM = 10          # wall and pillar together, in columns, beside which a mine may still sit

# What a band holds, by zone and three bits of the LFSR. $80: only one time in four.
RARE = 0x80
THINGS = [
    [NONE, NONE, NONE, JELLY, VENT | RARE, WRECK | RARE, MINE | RARE, NONE],     # Sunlight: it teaches
    [NONE, NONE, MINE, JELLY, VENT | RARE, WRECK | RARE, EEL | RARE, NONE],      # Twilight
    [NONE, MINE, MINE, JELLY | RARE, VENT | RARE, WRECK | RARE, EEL, NONE],      # Midnight
    [MINE, MINE, MINE, EEL, VENT | RARE, WRECK | RARE, EEL, NONE],               # Abyss
    [MINE, MINE, EEL, EEL, VENT | RARE, WRECK | RARE, EEL, NONE],                # Hadal
]
SEED = 0x005D           # randHi, randLo at RESET


@dataclass
class State:
    mark: int = 0
    variation: int = 0
    frameCnt: int = 0
    randLo: int = SEED & 0xFF
    randHi: int = SEED >> 8
    scroll: int = 0
    scrollAcc: int = 0
    subX: int = 76
    subLo: int = 0
    vx: int = 0             # signed
    oxygen: int = O2_FULL
    ping: int = 0           # 0, or the ping's radius in rows, plus 1
    tanks: int = 0
    depthLo: int = 0        # BCD fathoms
    depthHi: int = 0
    wrecks: int = 0
    flags: int = 0          # bit 7: a mine was touched. Bit 6: band slot 7 is to be made
    gState: int = WAIT
    lockT: int = 0
    firePrev: int = 0       # last frame's fire: $80 held
    rowByte: list = field(default_factory=lambda: [0] * 16)
    bandX: list = field(default_factory=lambda: [0] * 8)
    bandKind: list = field(default_factory=lambda: [0] * 8)   # bit 7: an eel going left


# ---- the LFSR, as shared/rand.inc ---------------------------------------
def rand16(s):
    carry = s.randHi & 1
    s.randHi >>= 1
    lo_carry = s.randLo & 1
    s.randLo = (s.randLo >> 1) | (carry << 7)
    if lo_carry:
        s.randHi ^= 0xB4
    return s.randLo


def zone(s):
    """0 to 4, from the thousands of fathoms: 0, 1, 2 to 3, 4, 5."""
    return [0, 1, 2, 2, 3, 4, 4][s.depthHi >> 4]


# ---- the generator -----------------------------------------------------
def next_row(s, byte, z):
    """One row's byte from the one above it. -> (byte, the LFSR's low byte)."""
    old = w = byte >> 3
    p = byte & 7
    r = rand16(s)
    d = r & 3
    if d == 0:
        w -= 1
    elif d == 3:
        w += 1
    if w < W_MIN[z]:                                    # a column a row toward the zone's least: where
        w = old + 1                                     # the Hadal zone begins the least goes from 2 to 6
    w = min(W_MAX[z], w)
    d = (r >> 2) & 7
    if d == 0:
        p += 1
    elif d < 3 and p:
        p -= 1
    p = min(p, 4, 20 - GAP_MIN - w)
    return w << 3 | p, r


def new_band(s, k):
    """Band slot k and its rows 2k and 2k + 1, from row 2k - 1."""
    z = zone(s)
    a, r = next_row(s, s.rowByte[2 * k - 1], z)
    hi = s.randHi
    b, _ = next_row(s, a, z)
    s.rowByte[2 * k], s.rowByte[2 * k + 1] = a, b
    kind = THINGS[z][r >> 5]
    if kind & RARE:
        kind = kind & 7 if hi & 3 == 0 else NONE
    # Its place: in the left half's gap between wall and pillar, or mirrored.
    w, p = max(a >> 3, b >> 3), max(a & 7, b & 7)
    if kind == MINE and p and w + p > MINE_ROOM:        # no mine in a gap under 40 pixels: 8 for
        kind = NONE                                     # it, and room to pass it at the double rate
    x = 4 * w + 8 + (hi >> 2 & 0x3F)                    # 16 at the least: the kernel can place it
    while x > 72 - 4 * p:
        x -= 8
    if hi & 0x80:
        x = 152 - x
    s.bandX[k], s.bandKind[k] = x, kind


def new_game(s, variation):
    """RESET, or fire with no run on: the top of the trench, a full tank."""
    n = State(variation=variation, gState=PLAY, tanks=variation + 1, firePrev=0x80)
    n.rowByte = [W_MIN[0] << 3] * 16                    # the first screen is open water with nothing in
    n.bandX = [72] * 8                                  # it: the trench comes up from below. Making
    s.__dict__.update(n.__dict__)                       # eight bands at once took longer than overscan


def power_on(s, variation=0):
    """Power-on, or SELECT: the same trench, waiting."""
    new_game(s, variation)
    s.gState = WAIT


# ---- what the picture's pixels say --------------------------------------
class Tables:
    """The ROM's tables the picture is drawn from, read from the cartridge."""
    def __init__(self, rom_bytes, sym):
        def at(addr, n):
            return list(rom_bytes[addr - 0xF000: addr - 0xF000 + n])
        self.wall = [at(sym[n], 32) for n in ("WallPF0", "WallPF1", "WallPF2")]
        self.pillar = at(sym["PillarPF2"], 8)
        self.sub_row = at(sym["SubRow"], 85)
        page = sym["ShapePage"] & 0xFF00
        self.shape = [at((page | lo) - 8, 8) for lo in at(sym["ShapeTop"], 8)]      # bottom row first
        self.kind_col = at(sym["KindCol"], 8)
        self.kind_dark = at(sym["KindDark"], 8)
        self._walls = {}

    def wall_line(self, byte):
        """160 booleans for a row byte: the reflected playfield."""
        if byte not in self._walls:
            w = byte >> 3
            pf0, pf1, pf2 = self.wall[0][w], self.wall[1][w], self.wall[2][w] | self.pillar[byte & 7]
            cols = [pf0 >> (4 + c) & 1 for c in range(4)] + [pf1 >> (7 - c) & 1 for c in range(8)] \
                + [pf2 >> c & 1 for c in range(8)]
            self._walls[byte] = [bool(cols[x // 4] if x < 80 else cols[(159 - x) // 4]) for x in range(160)]
        return self._walls[byte]


def touch(s, tab):
    """The byte the ROM makes from the collision latches: $80 the submarine's
    pixels met a thing's, $40 they met wall, lit or not."""
    out, sc = 0, s.scroll
    for p in range(SUB_TOP, SUB_TOP + 8):
        bits = tab.sub_row[84 - p]
        sub = [s.subX + k for k in range(8) if bits >> (7 - k) & 1]
        if not sub:
            continue
        for row in ((p - 1 + sc) // 6, (p + sc) // 6):      # line A, then line B, where a row begins
            wall = tab.wall_line(s.rowByte[row])
            if any(wall[x] for x in sub):
                out |= 0x40
        bp, band = (p + sc) % 12, (p + sc) // 12
        if bp >= 4:
            tb = tab.shape[s.bandKind[band] & 7][7 - (bp - 4)]
            x1 = s.bandX[band]
            if any(0 <= x - x1 < 8 and tb >> (7 - (x - x1)) & 1 for x in sub):
                out |= 0x80
    return out


# ---- light -----------------------------------------------------------------
COL_AMB, COL_PING, COL_FULL, COL_OVER = 0x94, 0x90, 0x9E, 0x04
SONAR = [0xE, 0xC, 0xA, 0x8, 0x6, 0x6, 0x4, 0x4]      # brightness by steps since the ping's front passed
SUB_ROW = [(SUB_TOP + 3 + sc) // 6 for sc in range(12)]


def reach(s, left_a=False):
    return REACH[zone(s)] >> (1 if left_a else 0)


def light(s, left_a=False):
    """Each row's COLUPF, black where it is dark: the ROM's Light. Where
    two lights fall on a row the brighter wins."""
    if s.gState == OVER:
        return [COL_OVER] * 16
    z = zone(s)
    col = [COL_AMB if z == 0 else 0] * 16
    sub = SUB_ROW[s.scroll]
    if z == 1:                                          # the lamp
        col[sub - 1] = col[sub] = col[sub + 1] = COL_AMB
    if s.ping:
        radius, far = s.ping - 1, reach(s, left_a)
        for steps in range(8):
            d = radius - steps
            if d < 0:
                break
            if d > far:
                continue
            for r in (sub - d, sub + d):
                if 0 <= r < 16:
                    col[r] = max(col[r], COL_PING | SONAR[steps])
    for k in range(8):
        if s.bandKind[k] & 7 == JELLY:
            col[2 * k] = col[2 * k + 1] = COL_FULL
    return col


# ---- solid rock ------------------------------------------------------------
# The submarine's picture is on pairs 28 to 34, and a row begins on the
# second line of a pair. So with `scroll` pairs scrolled, the rows whose
# rock can be on its lines run from (27 + scroll) / 6 to (34 + scroll) / 6:
# two rows, or three.
ROW_FIRST = [(SUB_TOP - 1 + sc) // 6 for sc in range(13)]
ROW_LAST = [(SUB_TOP + 6 + sc) // 6 for sc in range(13)]


def solid(s, x, scroll):
    """Would the submarine's 8-pixel box at x, with that much scrolled, be in rock?"""
    for r in range(ROW_FIRST[scroll], ROW_LAST[scroll] + 1):
        w4, p4 = 4 * (s.rowByte[r] >> 3), 4 * (s.rowByte[r] & 7)
        if x < w4 or x > 152 - w4:
            return True
        if p4 and 72 - p4 < x < 80 + p4:
            return True
    return False


# ---- overscan's logic ----------------------------------------------------
def bcd_add(v, n):
    """Two BCD digits plus n, 0 to 9. Past 99 the tens digit is 10: the caller carries."""
    d = (v & 15) + n
    return ((v >> 4) + d // 10) << 4 | d % 10


def end(s, reached):
    """The run is over: its mark, 1 to 4."""
    s.mark = max(1, reached + (s.oxygen >= O2_FULL // 2) + (s.wrecks >= 3) + (s.flags & 0x80 == 0))
    s.gState = OVER
    s.lockT = LOCK


def lose_oxygen(s, n):
    s.oxygen = max(0, s.oxygen - n)


def step(s, hit, stick="", fire=False, left_a=False):
    """One frame of overscan. `hit` is touch() of the picture just drawn.
    Returns True when fire has started a run: the caller makes it, with
    new_game(), as it does for RESET."""
    s.frameCnt = (s.frameCnt + 1) & 0xFF
    pressed = fire and not s.firePrev & 0x80
    s.firePrev = 0x80 if fire else 0
    if s.gState != PLAY:
        if s.lockT:
            s.lockT -= 1
            return False
        return pressed

    # The band the slots made room for last frame. Moving them and making it in
    # one frame, with the rock tests, outlasted overscan. Slot 7 is still below
    # the screen: none of it shows until the scroll is past 0.
    if s.flags & 0x40:
        s.flags &= ~0x40
        new_band(s, 7)

    # what the submarine touched. Rock is solid (decision 40): it is never in it
    if hit & 0x80:
        first = (SUB_TOP + s.scroll) // 12
        for band in (first, (SUB_TOP + 7 + s.scroll) // 12):
            kind = s.bandKind[band] & 7
            if kind and abs(s.bandX[band] - s.subX) < 8:
                if kind in (MINE, EEL):
                    lose_oxygen(s, O2_MINE)
                    if kind == MINE:
                        s.flags |= 0x80
                elif kind == VENT:
                    s.oxygen = min(O2_FULL, s.oxygen + O2_VENT)
                elif kind == WRECK:
                    s.wrecks += 1
                if kind != JELLY:
                    s.bandKind[band] = NONE
                break
    if s.frameCnt & 63 == 0:
        lose_oxygen(s, 1)                               # breathing
    if s.oxygen == 0:
        if s.tanks == 0:
            end(s, 0)
            return False
        s.tanks -= 1
        s.oxygen = O2_FULL

    # the ping: fire, with none going. Its front moves out a row every second
    # frame, and it is over 8 steps after the front is at its reach
    if s.ping == 0:
        if pressed:
            s.ping = 1
            lose_oxygen(s, O2_PING)
    elif s.frameCnt & 1 == 0:
        s.ping += 1
        if s.ping >= reach(s, left_a) + 9:
            s.ping = 0

    # steering, with a little drift
    if "R" in stick:
        s.vx = min(VX_MAX, s.vx + VX_STEP)
    elif "L" in stick:
        s.vx = max(-VX_MAX, s.vx - VX_STEP)
    elif s.vx > 0:
        s.vx -= 1
    elif s.vx < 0:
        s.vx += 1
    old = s.subX, s.subLo
    x = (s.subX << 8 | s.subLo) + s.vx * 16
    s.subX, s.subLo = x >> 8 & 0xFF, x & 0xFF
    if s.subX < SUB_MIN:
        s.subX, s.subLo, s.vx = SUB_MIN, 0, 0
    elif s.subX >= SUB_MAX:
        s.subX, s.subLo = SUB_MAX, 0
        if s.vx > 0:
            s.vx = 0
    if solid(s, s.subX, s.scroll):                      # rock: it stays where it was, and stops
        (s.subX, s.subLo), s.vx = old, 0

    # eels, a pixel a frame between the walls of their band
    for k in range(8):
        if s.bandKind[k] & 7 == EEL:
            w = max(s.rowByte[2 * k] >> 3, s.rowByte[2 * k + 1] >> 3)
            lo = 4 * w
            if s.bandKind[k] & 0x80:
                s.bandX[k] -= 1
                if s.bandX[k] <= lo:
                    s.bandKind[k] &= 0x7F
            else:
                s.bandX[k] += 1
                if s.bandX[k] >= 152 - lo:
                    s.bandKind[k] |= 0x80

    # the dive: a pair every second frame, half that with the stick up, double with it down
    s.scrollAcc += 1 if "U" in stick else 4 if "D" in stick else 2
    if s.scrollAcc < 4:
        return False
    if solid(s, s.subX, s.scroll + 1):                  # rock below: it rests there, and the dive
        s.scrollAcc = 3                                 # waits until it is steered clear
        return False
    s.scrollAcc -= 4
    s.scroll += 1
    if s.scroll in (6, 12):                             # a row has gone by: 5 fathoms
        s.depthLo = bcd_add(s.depthLo, 5)
        if s.depthLo > 0x99:
            s.depthLo -= 0xA0
            s.depthHi = bcd_add(s.depthHi, 1)
    if s.scroll == 12:
        s.scroll = 0
        for k in range(7):
            s.bandX[k], s.bandKind[k] = s.bandX[k + 1], s.bandKind[k + 1]
        for k in range(14):
            s.rowByte[k] = s.rowByte[k + 2]
        if s.depthHi < FLOOR >> 8:
            s.flags |= 0x40                             # slot 7 is made next frame
    if s.depthHi >= FLOOR >> 8:                         # the floor. After the slots have moved: ending
        end(s, 1)                                       # the run with scroll at 12 left a state the
    return False                                        # kernel cannot draw, and gate 8's dive found it
