#!/usr/bin/env python3
"""Rail Ghost's kernel test: random screens drawn by Gopher2600 and
compared, pixel by pixel, with what the RAM says the picture should be.

    python3 tools/lane_sweep.py build/sweep.bin build/sweep.sym [--samples 300]

The SWEEP build makes the cart's height, x and pose, the sleepers, the
lamp's lit columns and fuel, the rock's colour, the roof's teeth, the thing
in the air, its x, kind, copies, picture pointer and light, and the pit,
its x and picture, again at random each frame while fire is held. One
Gopher2600 session holds fire and, for each sample, reads the bytes the
next frame will draw from, steps one frame, and takes its picture.

For each sample this works out 180 lines, 40 to 219, from those bytes and
the ROM's own tables, as src/kernel.inc says they are drawn, and compares
all 28,800 pixels:

  - black lines, then the rock over the tunnel in dark grey, solid but for
    a line of cracks every eighth, and the roof's three rows of teeth;
  - under the band the ground, solid but for its cracks, its underside's
    teeth, and the dark of the cavern under it;
  - the band: the tunnel, the rail, the sleepers and rock, from x 16 to
    143, each row's colour ANDed with the mask and the rail and rock with
    the lamp's lit columns, the last five dithered;
  - the beam, on the second line of each tunnel row, as the model's beam()
    says, when the cart is riding or jumping;
  - the thing in the air at its x, with its copies and width, read at its
    pointer (a bat's either flap at any of its heights), in its colour
    ANDed with the mask, its top row down the teeth as well;
  - the pit at its x, four times as wide, in black over the rail;
  - the cart at its height and pose, in front of everything and unmasked,
    each of its rows on the second line of a pair and the first of the
    next, at its x from its rest place to 32 pixels in front;
  - the black bar HMOVE leaves over pixels 0 to 7 of every band line;

Colours are taken from the pictures: each TIA colour's RGB is the commonest
where it is expected, and no colour that shows may look like black.

After each frame it reads `hit` and `hitU`, the bytes the ROM makes from
the TIA's collision latches under the band and on pair 6, and compares them
with what the picture's own pixels say and with the model's touch(), which
gate 8 uses.

It also checks that every frame is 262 lines, and that the samples cover
everything listed above.
"""
import argparse
import collections
import os
import pickle
import pty
import re
import subprocess
import sys
import tempfile
import termios
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
from scenes import gopher, unscale  # noqa: E402
from vcs import symbols  # noqa: E402
import railghost_model as model  # noqa: E402

FIRST, LAST = 40, 219
LINES = LAST - FIRST + 1
STATE = [("frameCnt", 1), ("cartG", 1), ("cartX", 1), ("sleep", 1), ("litLo", 1), ("litHi", 1), ("pose", 1),
         ("rockCol", 1), ("objX", 1), ("laneK", 1), ("objPtr", 1), ("mask", 1), ("fuel", 1),
         ("pitX", 1), ("pitPtr", 1), ("pfA", 16)]
AFTER = 2                               # bytes read after the frame: hit and hitU
NBYTES = sum(n for _, n in STATE)
BLACK = 0
MASKS = (0x00, 0xF1, 0xF3, 0xF7, 0xFF)
COPIES = {0: [0], 1: [0, 16], 2: [0, 32], 3: [0, 16, 32], 4: [0, 64], 5: [0], 6: [0, 32, 64], 7: [0]}
WIDTH = {5: 2, 7: 4}


def session(rom, sym, samples, tmp):
    addrs = [f"${sym[name] + k:02X}" for name, n in STATE for k in range(n)]
    cmds = ["BREAK FR 60", "RUN", "STICK LEFT FIRE", "STEP FRAME", "STEP FRAME"]
    for i in range(samples):
        for k in range(0, len(addrs), 16):              # a command line must stay under 255 bytes
            cmds.append("PEEK " + " ".join(addrs[k:k + 16]))
        cmds += ["STEP FRAME", "TV FRAME", f"SCREENSHOT {tmp}/s{i:03d}.png",
                 f"PEEK ${sym['hit']:02X} ${sym['hitU']:02X}"]
    cmds.append("QUIT")
    master, slave = pty.openpty()
    attrs = termios.tcgetattr(slave)
    attrs[3] &= ~termios.ECHO
    termios.tcsetattr(slave, termios.TCSANOW, attrs)
    proc = subprocess.Popen([gopher(), "headless", rom], stdin=slave, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    os.close(slave)
    chunks = []                                         # read while writing: a full pipe stops Gopher2600
    reader = threading.Thread(target=lambda: chunks.append(proc.stdout.read()), daemon=True)
    reader.start()
    for c in cmds:
        os.write(master, (c + "\n").encode())
    proc.wait(timeout=3600)
    reader.join(timeout=60)
    os.close(master)
    out = "".join(chunks)
    values = [int(v, 16) for v in re.findall(r"\(RAM\) = 0x([0-9a-f]{2})", out)]
    frames = re.findall(r"top: (\d+), bottom: (\d+), total: (\d+)", out)
    if len(values) != (NBYTES + AFTER) * samples or len(frames) != samples:
        sys.exit(f"Gopher2600 gave {len(values)} values and {len(frames)} frames:\n{out[-1500:]}")
    states = []
    for i in range(samples):
        v, st, k = values[i * (NBYTES + AFTER):(i + 1) * (NBYTES + AFTER)], {}, 0
        for name, n in STATE:
            st[name] = v[k:k + n] if n > 1 else v[k]
            k += n
        st["hit"] = v[k] & 0xC0 | (v[k + 1] & 0x80) >> 2   # read after the frame: what the ROM's latches said
        states.append(st)
    return states, [tuple(map(int, f)) for f in frames]


class Rom:
    """The tables the kernel reads, from the cartridge."""
    def __init__(self, path, sym):
        self.b = open(path, "rb").read()
        self.sym = sym
        self.row_pf = self.table("RowPF", 27)
        self.row_col = self.table("RowCol", 27)
        self.kind_col = self.table("KindCol", 9)
        self.kind_glow = self.table("KindGlow", 9)
        self.obj_page = sym["ObjPics"] & 0xFF00
        self.pose = [(self.table("CartRide", 10), self.table("ColRide", 10)),
                     (self.table("CartDuck", 10), self.table("ColDuck", 10))]
        self.cart_x = sym["CART_X"]
        self.ride = sym["RIDE"]

    def at(self, addr, n=1):
        return list(self.b[addr - 0xF000: addr - 0xF000 + n])

    def table(self, name, n):
        return self.at(self.sym[name], n)

    def object_row(self, ptr, y):
        return self.at(self.obj_page + ptr + y)[0]


def cart_row(st, rom, y):
    """(bits, colour) of player 0 on pair y of the band, as the kernel's pointers give it."""
    r = y + st["cartG"] - 27
    pic, col = rom.pose[st["pose"]]
    return (pic[r], col[r]) if 0 <= r < 10 else (0, 0)


def expected(st, rom, p1x):
    """180 lines of 160 TIA colour values, and what player 0's pixels meet."""
    touch = [0]

    def line(pf, pfcol, obj, fig, hmove, cols=None, bit=0, obj_from=0):
        """pf: the PF1 and PF2 byte, or a line's four bytes. obj: (x, nusiz, bits, colour) or None.
        fig: (bits, colour). cols: on a beam line, the playfield's lit columns instead. bit: what
        the cart touching player 1 here sets. obj_from: player 1 shows from this pixel."""
        # PF1 is pixels 16 to 47, its bit 7 first; PF2 is 48 to 79, its bit 0 first; reflected after 80.
        # Solid/sleeper rows are masked by the lamp's lit blocks [litLo .. litHi].
        lit = []
        for x in range(160):
            h = x if x < 80 else 159 - x
            blk = (x - 16) // 4
            if cols is not None:
                on = 16 <= x < 144 and blk in cols
            elif pf == "rock":
                on = 16 <= x < 144
            elif isinstance(pf, tuple):                 # PFBody's line: the right half has its own bytes
                a, b, c, d = pf
                on = 16 <= x < 144 and bool((a >> (7 - blk) if blk < 8 else b >> (blk - 8) if blk < 16
                                             else c >> (23 - blk) if blk < 24 else d >> (blk - 24)) & 1)
            elif h < 16 or not (st["litLo"] <= blk <= st["litHi"]) or (blk >= st["litHi"] - 4 and blk % 2):
                on = False
            elif pf == "sleepers":                      # the left half's pattern carried on across the right
                on = x < 144 and ((x - 16) // 4 + st["sleep"]) % 4 < 2
            elif h < 48:
                on = bool(pf >> (7 - (h - 16) // 4) & 1)
            else:
                on = bool(pf >> ((h - 48) // 4) & 1)
            lit.append(on)
        px = [pfcol if on else BLACK for on in lit]
        thing = set()
        if obj:
            ox, nus, bits, col = obj
            w = WIDTH.get(nus & 7, 1)
            for c in COPIES[nus & 7]:
                for k in range(8):
                    if bits >> (7 - k) & 1:
                        for d in range(w):
                            thing.add((ox + c + k * w + d) % 160)
            thing = {x for x in thing if x >= obj_from}
            for x in thing:
                px[x] = col
        me = set()
        bits, col = fig
        for k in range(8):
            if bits >> (7 - k) & 1:
                me |= {st["cartX"] + 1 + 2 * k + d for d in range(2)}   # a wide player is a pixel late
        for x in me:
            px[x] = col
        if hmove:
            for x in range(8):
                px[x] = BLACK
            thing -= set(range(8))
        if bit != 0x20 and any(lit[x] for x in me):     # on pair 6 the latches are read and cleared: what
            touch[0] |= 0x80                            # is above it is the air's
        if me & thing:
            touch[0] |= bit
        return px

    none = (0, 0)
    t = st["pfA"]
    teeth = [(t[r], t[4 + r], t[8 + r], t[12 + r]) for r in range(4)]
    rock = st["rockCol"]
    m = st["mask"]
    nus = st["laneK"] & 7
    kind = st["laneK"] >> 3
    ocol = rom.kind_col[kind] & (m | rom.kind_glow[kind])
    x = p1x(st["objX"], nus)
    top = (x, nus, rom.object_row(st["objPtr"], 26), ocol)
    out = []
    for _ in range(9):                                  # lines 40 to 48: black
        out.append(line(0, 0, None, none, False))
    out.append(line("rock", rock, None, none, False))   # line 49
    for blk in range(rom.sym["ROCK_BLOCKS"], 0, -1):    # lines 50 to 89: a line of cracks, 7 solid
        out.append(line(teeth[(blk & 1) + 1], rock, None, none, False))
        for _ in range(7):
            out.append(line("rock", rock, None, none, False))
    out.append(line("rock", rock, None, none, True))    # line 90: the first reposition pair
    fig = cart_row(st, rom, 27)
    out.append(line("rock", rock, top, fig, True, bit=0x20, obj_from=P1_FROM))
    for r in (2, 1, 0):                                 # lines 92 to 103: the teeth
        for _ in range(4):
            out.append(line(teeth[r], rock, top, fig, False, bit=0x20))
    brows, bcol = model.beam(st["cartG"], st["cartX"], st["litLo"], st["litHi"], st["fuel"])
    if not rom.sym["BEAM_TOP"] <= st["cartG"] <= 21:    # the test's other heights have no beam
        brows = {}
    px2 = p1x(st["pitX"], 7)
    for y in range(26, -1, -1):
        pf = "sleepers" if y == 4 else rom.row_pf[y]
        pfcol = (rom.row_col[y] or st["rockCol"]) & m
        if y > 6:
            obj, bit = (x, nus, rom.object_row(st["objPtr"], y), ocol), 0x20
        elif y == 6:
            obj, bit = None, 0x20
        else:
            obj, bit = (px2, 7, rom.object_row(st["pitPtr"], y), BLACK), 0x40
        out.append(line(pf, pfcol, obj, fig, True, bit=bit))
        fig = cart_row(st, rom, y)
        if y in brows:                                  # the beam: the second line of the pair
            out.append(line(pf, bcol, obj, fig, True, brows[y], bit=bit))
        else:
            out.append(line(pf, pfcol, obj, fig, True, bit=0x40 if y == 6 else bit))
    for _ in range(4):                                  # lines 158 to 161: the ground under the track
        out.append(line("rock", rock, None, none, False))
    for blk in range(rom.sym["LOW_BLOCKS"], 0, -1):     # 162 to 185
        out.append(line(teeth[(blk & 1) + 1], rock, None, none, False))
        for _ in range(7):
            out.append(line("rock", rock, None, none, False))
    for r in (2, 1, 0):                                 # 186 to 197: its underside's teeth
        for _ in range(4):
            out.append(line(teeth[r], rock, None, none, False))
    for _ in range(22):                                 # 198 to 219: the cavern, dark
        out.append(line(0, 0, None, none, False))
    assert len(out) == LINES
    return out, touch[0]


P1_FROM = 146                           # line 147 writes player 1's top row at cycle 71: it shows from here


def p1x_plain(x, nus):
    """Where player 1 is drawn for an objX, as the packing means it. A wide
    player is drawn a pixel later, as the cart is."""
    return x + (1 if nus in (5, 7) else 0)


def main():
    ap = argparse.ArgumentParser(description="the band kernel's sweep, in Gopher2600")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--samples", type=int, default=300)
    ap.add_argument("--keep", help="a folder for the pictures of failed samples")
    ap.add_argument("--cache", help="a file to keep Gopher2600's samples in, and to read them from if it exists")
    args = ap.parse_args()
    sym = symbols(args.sym)
    rom = Rom(args.rom, sym)
    if args.cache and os.path.exists(args.cache):
        states, frames, imgs = pickle.load(open(args.cache, "rb"))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            states, frames = session(os.path.abspath(args.rom), sym, args.samples, tmp)
            imgs = [unscale(f"{tmp}/s{i:03d}.png", t, b) for i, (t, b, _) in enumerate(frames)]
        if args.cache:
            pickle.dump((states, frames, imgs), open(args.cache, "wb"))
    p1x = p1x_plain
    both = [expected(st, rom, p1x) for st in states]
    want, touches = [w for w, _ in both], [h for _, h in both]

    def black_score(img, exp, r0):                      # Gopher2600's black is (6, 6, 6)
        px = img.load()
        return sum((sum(px[x, r0 + y]) < 40) == (exp[y][x] == BLACK)
                   for y in range(0, LINES, 3) for x in range(0, 160, 2))
    first = imgs[0]
    r0 = max(range(0, first.size[1] - LINES + 1), key=lambda r: black_score(first, want[0], r))

    seen = collections.defaultdict(collections.Counter)
    for img, exp in zip(imgs, want):
        px = img.load()
        for y in range(LINES):
            for x in range(160):
                seen[exp[y][x] >> 1].update([px[x, r0 + y]])
    rgb = {v: c.most_common(1)[0][0] for v, c in seen.items()}
    alike = [b << 1 for b in rgb if b and BLACK >> 1 in rgb and rgb[b] == rgb[BLACK >> 1]]


    bad, shown = 0, 0
    cover = collections.defaultdict(set)
    for i, (img, exp, st, (t, b, total)) in enumerate(zip(imgs, want, states, frames)):
        px = img.load()
        wrong = [(y, x) for y in range(LINES) for x in range(160) if px[x, r0 + y] != rgb[exp[y][x] >> 1]]
        k, msk = st["laneK"], st["mask"]
        if k >= 8 and (msk or rom.kind_glow[k >> 3]):   # an object x counts only if the object could be seen
            cover["object x"].add(st["objX"])
        if st["pitPtr"] != rom.sym["ObjBlank"] & 0xFF:
            cover["pit x"].add(st["pitX"])
        cover["kind"].add(k >> 3)
        cover["copies"].add(k & 7)
        cover["mask"].add(msk)
        cover["cart"].add(st["cartG"])
        cover["pose"].add(st["pose"])
        cover["cart x"].add(st["cartX"])
        cover["sleepers"].add(st["sleep"])
        cover["pointer"].add(st["objPtr"])
        br, bc = model.beam(st["cartG"], st["cartX"], st["litLo"], st["litHi"], st["fuel"])
        if rom.sym["BEAM_TOP"] <= st["cartG"] <= 21 and any(br.values()):
            cover["beam"].add(bc)
        cover["touch"].add(touches[i])
        wrong_hit = "" if st["hit"] == touches[i] else \
            f"; the latches said ${st['hit']:02X} and the picture's pixels say ${touches[i]:02X}"
        mt = model.touch_kernel(st["cartG"], st["pose"], st["objX"], st["laneK"], st["objPtr"], st["pitX"],
                                st["pitPtr"], st["cartX"], st["sleep"], st["litLo"], st["litHi"])
        if mt != st["hit"]:
            wrong_hit += f"; the model's touch() says ${mt:02X}"
        if wrong or total != 262 or wrong_hit:
            bad += 1
            if args.keep:
                os.makedirs(args.keep, exist_ok=True)
                img.save(os.path.join(args.keep, f"sample-{i:03d}.png"))
            if shown < 6:
                shown += 1
                y, x = wrong[0] if wrong else (0, 0)
                print(f"  FAIL  sample {i}: {len(wrong)} wrong pixels, the first on line {FIRST + y}, x {x}: wanted "
                      f"colour ${exp[y][x]:02X}, got {px[x, r0 + y]}; {total} lines{wrong_hit}; state {st}")
    if alike:
        print(f"  FAIL  these TIA colours look like black in the picture: {alike}")
    xs, gs = cover["object x"], cover["cart"]           # an object x counts only if the object could be seen
    bits = [any(h & m for h in cover["touch"]) and any(not h & m for h in cover["touch"]) for m in (0x80, 0x40, 0x20)]
    bat_ptrs = {model.BAT_PTR[f] - r for f in (0, 1) for r in range(model.BAT_HIGH + model.BAT_BOB + 1)}
    full = (xs == set(range(160)) and cover["pit x"] == set(range(160)) and cover["kind"] == set(range(8)) and cover["copies"] == set(range(8))
            and cover["mask"] == set(MASKS) and gs == set(range(37)) and cover["pose"] == {0, 1}
            and all(bits) and cover["sleepers"] == {0, 1, 2, 3} and cover["cart x"] == set(range(32, 97))
            and cover["pointer"] >= bat_ptrs and cover["beam"] >= set(model.BEAM_COL))
    if not full:
        print(f"  FAIL  the samples did not cover everything: {160 - len(xs)} places of a visible object missing "
              f"{sorted(set(range(160)) - xs)[:8]}, kinds "
              f"{sorted(cover['kind'])}, copies {sorted(cover['copies'])}, masks {sorted(cover['mask'])}, "
              f"{len(gs)} of 37 cart heights, poses {sorted(cover['pose'])}, bat pictures missing "
              f"{sorted(bat_ptrs - cover['pointer'])}, touches {sorted(cover['touch'])}, beams {sorted(cover['beam'])}, "
              f"cart x missing {sorted(set(range(32, 97)) - cover['cart x'])}, sleepers {sorted(cover['sleepers'])}")
    n = [sum(1 for h in touches if h & m) for m in (0x80, 0x40, 0x20)]
    print(f"lane sweep: {len(states)} random screens, {LINES * 160:,} pixels each, line {FIRST} from picture row {r0}; "
          f"the rock, the roof's teeth, and the band: a thing in the air that can be seen and a pit at every x "
          f"from 0 to 159, every kind and copy setting, a bat's two flaps at all its heights, all five masks, the cart at all 37 heights, the beam "
          f"in each of its colours; the collision latches agree with the picture's pixels and the model's touch() in "
          f"every one, {n[0]} touching the playfield, {n[1]} a pit and {n[2]} a thing in the air: "
          f"{'all pass' if not (bad or alike or not full) else str(bad) + ' FAILED'}")
    sys.exit(1 if bad or alike or not full else 0)


if __name__ == "__main__":
    main()
