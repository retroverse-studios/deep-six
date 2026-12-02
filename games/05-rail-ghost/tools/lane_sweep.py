#!/usr/bin/env python3
"""Rail Ghost's M1 test: random lanes drawn by Gopher2600 and compared,
pixel by pixel, with what the RAM says the picture should be.

    python3 tools/lane_sweep.py build/sweep.bin build/sweep.sym [--samples 300]

The SWEEP build makes the cart's height and pose, the ghost's lane, the
rock's colour, and each lane's object, its x, kind, copies and light, again
at random each frame while fire is held. One Gopher2600 session holds fire
and, for each sample, reads the bytes the next frame will draw from, steps
one frame, and takes its picture.

For each sample this works out 180 lines, 40 to 219, from those bytes and
the ROM's own tables, as src/kernel.inc says they are drawn, and compares
all 28,800 pixels:

  - rock above the lanes, in lane 0's light;
  - in each lane: rock, the tunnel, the rail, the sleepers and rock again,
    from x 16 to 143, each row's colour ANDed with the lane's mask, the
    reposition pair still in the light of the lane before;
  - each lane's object at its x, with its copies and width, in its colour
    ANDed with the mask, a gap in black over the rail;
  - the cart at its height and pose, in front of everything and unmasked,
    each of its rows on the second line of a pair and the first of the
    next, cut off at the top and the bottom of the lanes;
  - on a ghost frame, the ghost in its lane at the riding height in pale
    blue, unless the cart reaches into that lane;
  - the black bar HMOVE leaves over pixels 0 to 7 of every lane line;
  - the sleepers, 8 pixels on and 8 off at the phase the RAM says, carried
    on across the right half of the line where the playfield reflects;
  - the cart at its x, from its rest place to 31 pixels in front;
  - the rock under the lanes, then two black lines.

Colours are taken from the pictures: each TIA colour's RGB is the commonest
where it is expected, and no colour that shows may look like black.

After each frame it reads `hit`, the byte the ROM makes from the TIA's
collision latches under the lanes, and compares it with what the picture's
own pixels say: the cart's (or the ghost's) against the playfield and
against the lanes' objects.

On every sample without the ghost on the screen it also checks the
model's touch(), which gate 8 uses for the latches, against them.

It also checks that every frame is 262 lines, and that the samples cover
an object that can be seen at every x from 0 to 159, every kind, every copy setting, every mask,
the cart's whole range of height, both poses, and the ghost in all three
lanes and hidden.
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
STATE = [("frameCnt", 1), ("cartG", 1), ("cartX", 1), ("sleep", 1), ("pose", 1), ("ghostLane", 1), ("rockCol", 1),
         ("objX", 3), ("laneK", 3), ("mask", 3)]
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
        cmds += ["STEP FRAME", "TV FRAME", f"SCREENSHOT {tmp}/s{i:03d}.png", f"PEEK ${sym['hit']:02X}"]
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
    if len(values) != (NBYTES + 1) * samples or len(frames) != samples:
        sys.exit(f"Gopher2600 gave {len(values)} values and {len(frames)} frames:\n{out[-1500:]}")
    states = []
    for i in range(samples):
        v, st, k = values[i * (NBYTES + 1):(i + 1) * (NBYTES + 1)], {}, 0
        for name, n in STATE:
            st[name] = v[k:k + n] if n > 1 else v[k]
            k += n
        st["hit"] = v[k]                                # read after the frame: what the ROM's latches said
        states.append(st)
    return states, [tuple(map(int, f)) for f in frames]


class Rom:
    """The tables the kernel reads, from the cartridge."""
    def __init__(self, path, sym):
        self.b = open(path, "rb").read()
        self.sym = sym
        self.row_pf = self.table("RowPF", 27)
        self.row_col = self.table("RowCol", 27)
        self.kind_pic = self.table("KindPic", 9)
        self.kind_col = self.table("KindCol", 9)
        self.obj_page = sym["ObjPics"] & 0xFF00
        self.pose = [(self.table("CartRide", 10), self.table("ColRide", 10)),
                     (self.table("CartDuck", 10), self.table("ColDuck", 10))]
        self.ghost_col = self.table("ColGhost", 10)
        self.cart_x = sym["CART_X"]
        self.ride = sym["RIDE"]

    def at(self, addr, n=1):
        return list(self.b[addr - 0xF000: addr - 0xF000 + n])

    def table(self, name, n):
        return self.at(self.sym[name], n)

    def object_row(self, kind, y):
        return self.at(self.obj_page | self.kind_pic[kind], 27)[y]


def cart_row(st, rom, lane, y):
    """(bits, colour) of player 0 on pair y of a lane, as the kernel's pointers give it."""
    off = st["cartG"] - 28 * lane
    if 0 <= off <= 36:
        r = y + off - 27
        pic, col = rom.pose[st["pose"]]
        return (pic[r], col[r]) if 0 <= r < 10 else (0, 0)
    if st["frameCnt"] & 1 and st["ghostLane"] == lane:
        r = y + rom.ride - 27
        return (rom.pose[0][0][r], rom.ghost_col[r]) if 0 <= r < 10 else (0, 0)
    return (0, 0)


def expected(st, rom, p1x):
    """180 lines of 160 TIA colour values, and what player 0's pixels meet."""
    touch = [0]

    def line(pf, pfcol, obj, fig, hmove):
        """pf: the PF1 and PF2 byte. obj: (x, nusiz, bits, colour) or None. fig: (bits, colour)."""
        # PF1 is pixels 16 to 47, its bit 7 first; PF2 is 48 to 79, its bit 0 first; reflected after 80
        lit = []
        for x in range(160):
            h = x if x < 80 else 159 - x
            if h < 16:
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
        if any(lit[x] for x in me):
            touch[0] |= 0x80
        if me & thing:
            touch[0] |= 0x40
        return px

    out = []
    pfcol = st["rockCol"] & st["mask"][0]
    pf = 0xFF
    for _ in range(6):                                  # lines 40 to 45
        out.append(line(pf, pfcol, None, (0, 0), False))
    fig = (0, 0)                                        # the cart's row the last line B began
    for lane in range(3):
        m = st["mask"][lane]
        nus = st["laneK"][lane] & 7
        kind = st["laneK"][lane] >> 3
        ocol = rom.kind_col[kind] & m
        x = p1x(st["objX"][lane], nus)
        out.append(line(pf, pfcol, None, fig, True))    # pair 27, line A
        fig = cart_row(st, rom, lane, 27)
        out.append(line(pf, pfcol, None, fig, True))    # line B
        for y in range(26, -1, -1):
            pf = "sleepers" if y == 4 else rom.row_pf[y]
            pfcol = (rom.row_col[y] or st["rockCol"]) & m
            obj = (x, nus, rom.object_row(kind, y), ocol)
            out.append(line(pf, pfcol, obj, fig, True))
            fig = cart_row(st, rom, lane, y)
            out.append(line(pf, pfcol, obj, fig, True))
    for _ in range(4):                                  # lines 214 to 217: rock
        out.append(line(pf, pfcol, None, (0, 0), False))
    for _ in range(2):                                  # 218 and 219: black
        out.append(line(0, 0, None, (0, 0), False))
    assert len(out) == LINES
    return out, touch[0]


def p1x_plain(x, nus):
    """Where player 1 is drawn for an objX, as the packing means it. A wide
    player is drawn a pixel later, as the cart is."""
    return x + (1 if nus in (5, 7) else 0)


def main():
    ap = argparse.ArgumentParser(description="the lane kernel's sweep, in Gopher2600")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--samples", type=int, default=300)
    ap.add_argument("--keep", help="a folder for the pictures of failed samples")
    ap.add_argument("--measure", action="store_true", help="print where each object was found, by x and NUSIZ")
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

    if args.measure:
        measure(states, imgs, r0, rom, rgb)

    bad, shown = 0, 0
    cover = collections.defaultdict(set)
    for i, (img, exp, st, (t, b, total)) in enumerate(zip(imgs, want, states, frames)):
        px = img.load()
        wrong = [(y, x) for y in range(LINES) for x in range(160) if px[x, r0 + y] != rgb[exp[y][x] >> 1]]
        cover["object x"].update(x for x, k, m in zip(st["objX"], st["laneK"], st["mask"]) if k >= 8 and m)
        cover["kind"].update(k >> 3 for k in st["laneK"])
        cover["copies"].update(k & 7 for k in st["laneK"])
        cover["mask"].update(st["mask"])
        cover["cart"].add(st["cartG"])
        cover["pose"].add(st["pose"])
        cover["cart x"].add(st["cartX"])
        cover["sleepers"].add(st["sleep"])
        cover["ghost"].add(st["ghostLane"] if st["frameCnt"] & 1 else 3)
        cover["touch"].add(touches[i])
        wrong_hit = "" if st["hit"] == touches[i] else \
            f"; the latches said ${st['hit']:02X} and the picture's pixels say ${touches[i]:02X}"
        if not (st["frameCnt"] & 1 and st["ghostLane"] < 3):    # the model's touch(), on a frame with no ghost
            cover["model touch"].add(True)
            mt = model.touch_kernel(st["cartG"], st["pose"], st["objX"], st["laneK"], st["cartX"], st["sleep"])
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
    bits = [any(h & m for h in cover["touch"]) and any(not h & m for h in cover["touch"]) for m in (0x80, 0x40)]
    full = (xs == set(range(160)) and cover["kind"] == set(range(9)) and cover["copies"] == set(range(8))
            and cover["mask"] == set(MASKS) and gs == set(range(93)) and cover["pose"] == {0, 1}
            and cover["ghost"] == {0, 1, 2, 3} and all(bits) and cover["sleepers"] == {0, 1, 2, 3}
            and cover["cart x"] == set(range(32, 64)))
    if not full:
        print(f"  FAIL  the samples did not cover everything: {160 - len(xs)} places of a visible object missing, kinds "
              f"{sorted(cover['kind'])}, copies {sorted(cover['copies'])}, masks {sorted(cover['mask'])}, "
              f"{len(gs)} of 93 cart heights, poses {sorted(cover['pose'])}, ghost {sorted(cover['ghost'])}, "
              f"touches {sorted(cover['touch'])}")
    n = [sum(1 for h in touches if h & m) for m in (0x80, 0x40)]
    print(f"lane sweep: {len(states)} random screens, {LINES * 160:,} pixels each, line {FIRST} from picture row {r0}; "
          f"an object that can be seen at every x from 0 to 159, every kind and copy setting, all five masks, the cart at all 93 heights, "
          f"the ghost in each lane; the collision latches agree with the picture's pixels in every one, {n[0]} "
          f"touching the playfield and {n[1]} an object: {'all pass' if not (bad or alike or not full) else str(bad) + ' FAILED'}")
    sys.exit(1 if bad or alike or not full else 0)


def measure(states, imgs, r0, rom, rgb):
    """For each lane whose object shows, the shift that best explains its
    pixels, by objX and NUSIZ."""
    found = collections.defaultdict(collections.Counter)
    for st, img in zip(states, imgs):
        px = img.load()
        for lane in range(3):
            kind, nus = st["laneK"][lane] >> 3, st["laneK"][lane] & 7
            col = rom.kind_col[kind] & st["mask"][lane]
            if not col or kind == 0:
                continue
            want = rgb.get(col >> 1)
            top = 6 + lane * 56 + 2
            rows = [(y, rom.object_row(kind, y)) for y in range(27) if rom.object_row(kind, y)]
            best = None
            for s in range(-20, 21):
                score = 0
                for y, bits in rows:
                    line = top + (26 - y) * 2
                    w = WIDTH.get(nus, 1)
                    xs = {(st["objX"][lane] + s + c + k * w + d) % 160 for c in COPIES[nus] for k in range(8)
                          if bits >> (7 - k) & 1 for d in range(w)}
                    score += sum(1 for x in xs if x >= 8 and px[x, r0 + line] == want)
                    score -= sum(1 for x in range(8, 160) if x not in xs and px[x, r0 + line] == want)
                if best is None or score > best[0]:
                    best = (score, s)
            found[(st["objX"][lane], nus in (5, 7))].update([best[1]])
    for key in sorted(found):
        print(f"  objX {key[0]:3d} {'wide' if key[1] else 'one '}: shift {dict(found[key])}")


if __name__ == "__main__":
    main()
