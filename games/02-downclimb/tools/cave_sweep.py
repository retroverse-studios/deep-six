#!/usr/bin/env python3
"""Downclimb's M1 test: random rooms drawn by Gopher2600 and compared,
pixel by pixel, with what the RAM says the picture should be.

    python3 tools/cave_sweep.py build/downclimb.bin build/downclimb.sym [--samples 200]

The M1 ROM makes every ledge, wall, object, the rope and the climber's
place again at random each frame while fire is held. One Gopher2600
session holds fire and, for each sample, reads the 28 bytes the next frame
will draw from, steps one frame, and takes its picture.

For each sample this works out 177 lines, line 40 and the cave, from those
bytes and the ROM's own tables, as src/kernel.inc says they are drawn, and
compares all 28,320 pixels:

  - the black bar HMOVE leaves over pixels 0 to 7 of every line;
  - five ledges of 7 lines, each half in its own pattern, between walls at
    x 8 to 15 and 144 to 151;
  - four levels of 35 lines of open space, with each side's wall or its
    doorway, and both walls on the last line of each;
  - each level's object at its x: a ladder up into the ledge above, a coil
    or the shovel on the ledge, a bat or a drip as high as `hazOff` says,
    and in the floor's ledge the top of a ladder that goes down through it;
  - the rope, 2 pixels wide, in every band whose bit is set, changing
    where the kernel writes ENABL, at cycle 63 of a ledge's third line;
  - the climber at his x and height, in front of everything, each of his
    rows on the second line of a pair and the first of the next, from only
    his boots showing at the top of the cave to only his hands at the bottom.

Colours are taken from the pictures: each TIA colour's RGB is the commonest
where it is expected, and no colour that shows may look like black.

After each frame it reads `hit`, the byte the ROM makes from the TIA's
collision latches below the cave, and compares it with what the picture's
own pixels say: the climber's against rock, the rope and the objects.

It also checks that every frame is 262 lines and that the samples cover
every kind of object, every pattern, both poses, and the whole of the
climber's range.
"""
import argparse
import collections
import os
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

LINES = 1 + 176                     # line 40, then the cave
STATE = [("climbX", 1), ("climbG", 1), ("pose", 1), ("ropeX", 1), ("info", 5), ("ledge", 5), ("kind", 5),
         ("objX", 5), ("hazOff", 1)]
NBYTES = sum(n for _, n in STATE)
BLACK = 0
WALL = 0xC0
ENABL_PX = 63 * 3 - 68 + 1          # the first pixel the ledge's ENABL write changes, measured: a store landing at
                                    # cycle 63 ends at colour clock 189, pixel 121, and shows from the pixel after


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
        self.led = {n: self.table(n, 8) for n in ("LedL1", "LedL2", "LedR0", "LedR1", "LedR2")}
        self.kind_pic = self.table("KindPic", 8)
        self.kind_col = self.table("KindCol", 8)
        self.pose_lo = self.table("PoseLo", 2)
        self.page = sym["Font"] & 0xFF00
        self.col_rock, self.col_fig, self.mover = sym["COL_ROCK"], sym["COL_FIG"], sym["KIND_MOVER"]

    def at(self, addr, n=1):
        return list(self.b[addr - 0xF000: addr - 0xF000 + n])

    def table(self, name, n):
        return self.at(self.sym[name], n)

    def object_row(self, kind, y, haz):
        """A level's object's row on pair y, 19 to 0."""
        lo = (self.kind_pic[kind] - (haz if kind == self.mover else 0)) & 0xFF
        return self.at(self.page | lo, 20)[y]

    def climber_row(self, pose, idx):
        return self.at(self.page | ((self.pose_lo[pose] + 20) & 0xFF), 10)[idx] if 0 <= idx < 10 else 0


def half(pf0, pf1, pf2):
    """A half line's 20 columns from the three registers."""
    return [pf0 >> (4 + c) & 1 for c in range(4)] + [pf1 >> (7 - c) & 1 for c in range(8)] + [pf2 >> c & 1 for c in range(8)]


def expected(st, rom):
    """177 lines of 160 TIA colour values, and what the climber's pixels meet."""
    touch = [0]
    g, x0, pose = st["climbG"], st["climbX"], st["pose"]
    rope = [bool(st["info"][0] & 2)]                    # what ENABL holds, as the lines go by

    def line(cols, obj, fig, rope_from=160, rope_new=None):
        """cols: 40 playfield columns. obj: (x, bits, colour) or None. fig: the climber's bits."""
        rock = [bool(cols[x // 4]) and x >= 8 for x in range(160)]
        px = [rom.col_rock if r else BLACK for r in rock]
        ball = set()
        for x in (st["ropeX"], st["ropeX"] + 1):
            if (rope_new if x >= rope_from else rope[0]) and x >= 8:
                ball.add(x)
                px[x] = rom.col_rock
        if rope_new is not None:
            rope[0] = rope_new
        thing = set()
        if obj:
            ox, bits, col = obj
            thing = {ox + k for k in range(8) if bits >> (7 - k) & 1}
            for x in thing:
                px[x] = col
        me = {x0 + k for k in range(8) if fig >> (7 - k) & 1}
        for x in me:
            px[x] = rom.col_fig
        if any(rock[x] for x in me):
            touch[0] |= 0x80
        if me & ball:
            touch[0] |= 0x40
        if me & thing:
            touch[0] |= 0x20
        return px

    walls = half(WALL, 0, 0)
    out = [line(walls + walls[::-1], None, 0)]          # line 40
    fig = 0                                             # the climber's row the last line B began
    for band in range(5):
        info, led = st["info"][band], st["ledge"][band]
        ledge = half(WALL, rom.led["LedL1"][led & 7], rom.led["LedL2"][led & 7]) \
            + half(rom.led["LedR0"][led >> 3], rom.led["LedR1"][led >> 3], rom.led["LedR2"][led >> 3])
        space = half(info, 0, 0) + half(info << 2 & 0xF0, 0, 0)[::-1]
        sill = half(info, 0, 0) + walls[::-1]
        for y in range(20, 16 if band == 4 else -1, -1):
            obj = None
            if y < 20:                                  # in the floor's ledge, a ladder's top three rows
                k = st["kind"][band]
                obj = (st["objX"][band], rom.object_row(k, y, st["hazOff"]), rom.kind_col[k])
            a = walls + walls[::-1] if y == 20 else ledge if y > 16 else space
            b = ledge if y > 16 else sill if y == 0 else space
            out.append(line(a, obj, fig))
            fig = rom.climber_row(pose, y - 21 * band + g - 20)
            if y == 19:                                 # the rope changes part of the way along this line
                out.append(line(b, obj, fig, ENABL_PX, bool(info & 2)))
            else:
                out.append(line(b, obj, fig))
    return out, touch[0]


def main():
    ap = argparse.ArgumentParser(description="the cave kernel's sweep, in Gopher2600")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--samples", type=int, default=200)
    ap.add_argument("--keep", help="a folder for the pictures of failed samples")
    args = ap.parse_args()
    sym = symbols(args.sym)
    rom = Rom(args.rom, sym)
    with tempfile.TemporaryDirectory() as tmp:
        states, frames = session(os.path.abspath(args.rom), sym, args.samples, tmp)
        imgs = [unscale(f"{tmp}/s{i:03d}.png", t, b) for i, (t, b, _) in enumerate(frames)]
    both = [expected(st, rom) for st in states]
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
    alike = [(0, b) for b in rgb if b and BLACK >> 1 in rgb and rgb[b] == rgb[BLACK >> 1]]

    bad, shown = 0, 0
    cover = collections.defaultdict(set)
    for i, (img, exp, st, (t, b, total)) in enumerate(zip(imgs, want, states, frames)):
        px = img.load()
        wrong = [(y, x) for y in range(LINES) for x in range(160) if px[x, r0 + y] != rgb[exp[y][x] >> 1]]
        cover["kind"].update(st["kind"][:4])
        cover["floor ladder"].add(st["kind"][4])
        cover["pattern"].update(st["ledge"])
        cover["walls"].update(v & 0xF2 for v in st["info"][:4])
        cover["object x"].update(st["objX"])
        cover["climber x"].add(st["climbX"])
        cover["climber pair"].add(st["climbG"])
        cover["pose"].add(st["pose"])
        cover["height"].add(st["hazOff"])
        cover["touch"].add(touches[i])
        wrong_hit = "" if st["hit"] == touches[i] else \
            f"; the latches said ${st['hit']:02X} and the picture's pixels say ${touches[i]:02X}"
        if wrong or total != 262 or wrong_hit:
            bad += 1
            if args.keep:
                os.makedirs(args.keep, exist_ok=True)
                img.save(os.path.join(args.keep, f"sample-{i:03d}.png"))
            if shown < 6:
                shown += 1
                y, x = wrong[0] if wrong else (0, 0)
                if y == 0:
                    where = "line 40"
                else:
                    band, rest = divmod(y - 1, 42)
                    where = f"band {band} pair {20 - rest // 2} line {'AB'[rest % 2]}"
                print(f"  FAIL  sample {i}: {len(wrong)} wrong pixels, the first at {where}, x {x}: wanted colour "
                      f"${exp[y][x]:02X}, got {px[x, r0 + y]}; {total} lines{wrong_hit}; state {st}")
    if alike:
        print(f"  FAIL  these TIA colours look like black in the picture: {alike}")
    xs, gs = cover["object x"], cover["climber pair"]
    bits = [any(h & m for h in cover["touch"]) and any(not h & m for h in cover["touch"]) for m in (0x80, 0x40, 0x20)]
    full = (cover["kind"] == set(range(8)) and len(cover["pattern"]) == 64 and len(cover["walls"]) == 8
            and min(xs) <= 17 and max(xs) >= 135 and len(xs) >= 110 and min(gs) <= 1 and max(gs) >= 95 and len(gs) >= 80
            and cover["floor ladder"] == {0, 1}
            and cover["pose"] == {0, 1} and cover["height"] == set(range(16)) and all(bits))
    if not full:
        print(f"  FAIL  the samples did not cover everything: kinds {sorted(cover['kind'])}, {len(cover['pattern'])} of 64 "
              f"ledges, {len(cover['walls'])} of 8 wall and rope settings, {len(xs)} object places from {min(xs)} to {max(xs)}, "
              f"{len(gs)} climber heights from {min(gs)} to {max(gs)}, poses {sorted(cover['pose'])}, "
              f"heights {sorted(cover['height'])}, touches {sorted(cover['touch'])}")
    n = [sum(1 for h in touches if h & m) for m in (0x80, 0x40, 0x20)]
    print(f"cave sweep: {len(states)} random rooms, {LINES * 160:,} pixels each, the cave from picture row {r0}; every kind of "
          f"object, all 64 ledges, {len(xs)} object places from x {min(xs)} to {max(xs)}, {len(gs)} climber heights; the "
          f"collision latches agree with the picture's pixels in every one, {n[0]} touching rock, {n[1]} the rope and "
          f"{n[2]} an object: {'all pass' if not (bad or alike or not full) else str(bad) + ' FAILED'}")
    sys.exit(1 if bad or alike or not full else 0)


if __name__ == "__main__":
    main()
