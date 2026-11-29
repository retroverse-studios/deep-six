#!/usr/bin/env python3
"""Soundings' M1 test: random trenches drawn by Gopher2600 and compared,
pixel by pixel, with what the RAM says the picture should be.

    python3 tools/trench_sweep.py build/soundings.bin build/soundings.sym [--samples 200]

The M1 ROM makes every row and band, the scroll and the submarine's x
again at random each frame while fire is held. One Gopher2600 session
holds fire and, for each sample, reads the 38 bytes the next frame will
draw from, steps one frame, and takes its picture.

For each sample this works out 178 lines, the gauge and the trench, from
those bytes and the ROM's own tables, as src/kernel.inc and kernel2.inc
say they are drawn, and compares all 28,480 pixels:

  - the oxygen gauge, lines 41 to 45: a bar from x = 16, 4 pixels for
    every 2 units, green, yellow or red by how full the tank is, and the
    four black lines under it;
  - the black bar HMOVE leaves over pixels 0 to 7 of every line;
  - each row's walls and pillar, mirrored, in the row's light: daylight,
    the lamp, a ping at its radius, a jellyfish, or black in the dark, as
    the model's light() says. A row begins on the second line of a pair,
    at pairs 0 and 6 of a band;
  - the submarine at its x, at its fixed height, in front of everything;
  - each band's thing at its x on pairs 4 to 11 of the band, in its
    kind's picture, in its colour where its band is lit and in what it
    shows in the dark where it is not, and nothing of it on pairs 0 to 3;
  - the top band cut to its last pairs and the bottom band to its first.

A thing a pixel out, a picture a pair early or late, a row begun on the
wrong line or a stray playfield pixel is a wrong pixel. Colours are taken
from the pictures: each TIA colour's RGB is the commonest where it is
expected, and two different TIA colours must not look alike.

After each frame it reads `hit`, the byte the ROM makes from the TIA's
collision latches at the bottom of the trench, and compares it with what
the picture's own pixels say: the submarine's lit pixels against the
walls', lit or not, and against the band's thing's. So the model of the
picture that gate 8 uses for collisions is checked against a TIA.

It also checks that every frame is 262 lines and that the samples cover
every scroll, every kind of thing, and things across the whole width.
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
sys.path.insert(0, HERE)
import soundings_model as sm  # noqa: E402
from vcs import symbols  # noqa: E402

PAIRS = 84
GAUGE_LINES, GAP_LINES = 5, 4       # lines 41 to 45, then 46 to 49, black
HEAD = GAUGE_LINES + GAP_LINES + 1  # and line 50
LINES = HEAD + 2 * PAIRS
STATE = [("rowByte", 16), ("bandX", 8), ("bandKind", 8), ("scroll", 1), ("subX", 1), ("oxygen", 1),
         ("depthHi", 1), ("ping", 1), ("gState", 1)]
NBYTES = sum(n for _, n in STATE)
BLACK = 0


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
    chunks = []                                         # read while writing: see Undercut's grid_sweep.py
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
        self.wall = [self.table(n, 32) for n in ("WallPF0", "WallPF1", "WallPF2")]
        self.pillar = self.table("PillarPF2", 8)
        self.sub_row = self.table("SubRow", 85)
        self.kind_col = self.table("KindCol", 8)
        self.kind_dark = self.table("KindDark", 8)
        page = sym["ShapePage"] & 0xFF00
        self.shape = [self.at((page | lo) - 8, 8) for lo in self.table("ShapeTop", 8)]   # bottom row first
        self.col_sub = sym["COL_SUB"]
        self.o2_full = sym["O2_FULL"]
        self.o2_cols = sym["COL_O2_OUT"], sym["COL_O2_LOW"], sym["COL_O2_OK"]

    def at(self, addr, n):
        return list(self.b[addr - 0xF000: addr - 0xF000 + n])

    def table(self, name, n):
        return self.at(self.sym[name], n)

    def wall_line(self, byte):
        """160 booleans for a row byte: the reflected playfield."""
        w = byte >> 3
        pf0, pf1, pf2 = self.wall[0][w], self.wall[1][w], self.wall[2][w] | self.pillar[byte & 7]
        cols = [pf0 >> (4 + c) & 1 for c in range(4)] + [pf1 >> (7 - c) & 1 for c in range(8)] \
            + [pf2 >> c & 1 for c in range(8)]
        return [bool(cols[x // 4] if x < 80 else cols[(159 - x) // 4]) for x in range(160)]


def expected(st, rom):
    """178 lines of 160 TIA colour values: the gauge, 4 black, line 50, 84 pairs."""
    s = st["scroll"]
    walls = [rom.wall_line(b) for b in st["rowByte"]]
    # Light is colour: each row's, and each thing's by the light on its band's second row
    glow = sm.light(sm.State(scroll=s, bandKind=list(st["bandKind"]), depthHi=st["depthHi"], ping=st["ping"],
                            gState=st["gState"]))

    touch = [0]                                         # what the submarine's pixels meet: $80 a thing, $40 wall

    def line(row, sprites):
        px = [glow[row] if on and x >= 8 else BLACK for x, on in enumerate(walls[row])]
        lit = [set(x0 + k for k in range(8) if bits >> (7 - k) & 1 and x0 + k >= 8) for x0, bits, _ in sprites]
        for (x0, bits, col), xs in zip(sprites, lit):
            for x in xs:
                px[x] = col
        if lit:                                         # the submarine is the last of them
            sub = lit[-1]
            if any(walls[row][x] for x in sub):
                touch[0] |= 0x40
            if len(lit) > 1 and sub & lit[0]:
                touch[0] |= 0x80
        return px

    o2 = st["oxygen"]                                    # the gauge: 4 pixels for every 2 units, from x 16
    col = rom.o2_cols[(o2 >= rom.o2_full // 4) + (o2 >= rom.o2_full // 2)]
    bar = [col if 16 <= x < 16 + 4 * min(o2 >> 1, 32) else BLACK for x in range(160)]
    out = [bar[:] for _ in range(GAUGE_LINES)] + [[BLACK] * 160 for _ in range(GAP_LINES)]
    out.append(line(s // 6, []))                        # line 50: the top row, no players
    for p in range(PAIRS):
        y, bp, band = PAIRS - p, (p + s) % 12, (p + s) // 12
        sprites = []
        if bp >= 4:                                     # the band's thing, top row first
            kind = st["bandKind"][band]
            tint = rom.kind_col[kind] if glow[2 * band + 1] else rom.kind_dark[kind]
            sprites.append((st["bandX"][band], rom.shape[kind][7 - (bp - 4)], tint))
        sprites.append((st["subX"], rom.sub_row[y], rom.col_sub))   # in front
        row_b = (p + s) // 6                            # a row begins on line B
        row_a = s // 6 if p == 0 else (p - 1 + s) // 6
        out.append(line(row_a, sprites))
        out.append(line(row_b, sprites))
    return out, touch[0]


def main():
    ap = argparse.ArgumentParser(description="the Band kernel's sweep, in Gopher2600")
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
    # A colour that is meant to show must not look like black. Two that both
    # show may look alike: Gopher2600 draws the two brightest steps of a hue the same.
    alike = [(0, b) for b in rgb if b and BLACK >> 1 in rgb and rgb[b] == rgb[BLACK >> 1]]

    bad, shown = 0, 0
    cover = collections.defaultdict(set)
    for i, (img, exp, st, (t, b, total)) in enumerate(zip(imgs, want, states, frames)):
        px = img.load()
        wrong = [(y, x) for y in range(LINES) for x in range(160) if px[x, r0 + y] != rgb[exp[y][x] >> 1]]
        cover["scroll"].add(st["scroll"])
        cover["kind"].update(st["bandKind"])
        cover["thing x"].update(st["bandX"])
        cover["submarine x"].add(st["subX"])
        cover["oxygen"].add(st["oxygen"] >> 1)
        cover["ping"].add(st["ping"])
        cover["zone"].add(st["depthHi"] >> 4)
        cover["over"].add(st["gState"])
        cover["touch"].add(touches[i])
        if st["hit"] != touches[i]:
            wrong_hit = f"; the latches said ${st['hit']:02X} and the picture's pixels say ${touches[i]:02X}"
        else:
            wrong_hit = ""
        if wrong or total != 262 or wrong_hit:
            bad += 1
            if args.keep:
                os.makedirs(args.keep, exist_ok=True)
                img.save(os.path.join(args.keep, f"sample-{i:03d}.png"))
            if shown < 6:
                shown += 1
                y, x = wrong[0] if wrong else (0, 0)
                where = (f"gauge line {y}" if y < GAUGE_LINES else f"line {41 + y}" if y < HEAD
                         else f"pair {(y - HEAD) // 2} line {'AB'[(y - HEAD) % 2]}")
                print(f"  FAIL  sample {i}: scroll {st['scroll']}: {len(wrong)} wrong pixels, the first at {where}, "
                      f"x {x}: wanted colour ${exp[y][x]:02X}, got {px[x, r0 + y]}; {total} lines{wrong_hit}")
    if alike:
        print(f"  FAIL  these TIA colours look the same in the picture, so they cannot be told apart: {alike}")
    xs = cover["thing x"]
    full = (cover["scroll"] == set(range(12)) and cover["kind"] == set(range(8))
            and min(xs) <= 17 and max(xs) >= 142 and len(xs) >= 120
            and cover["oxygen"] == set(range(33)) and cover["touch"] == {0, 0x40, 0x80, 0xC0}
            and cover["ping"] == set(range(18)) and cover["zone"] == set(range(6)) and cover["over"] == {0, 0x80})
    if not full:
        print(f"  FAIL  the samples did not cover every scroll, kind and gauge length and the whole width: scroll "
              f"{sorted(cover['scroll'])}, kinds {sorted(cover['kind'])}, {len(xs)} places from {min(xs)} to {max(xs)}, "
              f"gauge lengths {sorted(cover['oxygen'])}, pings {sorted(cover['ping'])}, zones {sorted(cover['zone'])}, "
              f"states {sorted(cover['over'])}, touches {sorted(cover['touch'])}")
    print(f"trench sweep: {len(states)} random trenches, {LINES * 160:,} pixels each, the trench from picture row {r0}; "
          f"every scroll 0 to 11, every kind of thing, {len(xs)} places from x {min(xs)} to {max(xs)}, "
          f"every length of the gauge, a ping at every radius in every zone; the collision latches agree with the picture's pixels in every one, "
          f"{sum(1 for h in touches if h & 0x40)} touching wall and {sum(1 for h in touches if h & 0x80)} a thing: "
          f"{'all pass' if not (bad or alike or not full) else str(bad) + ' FAILED'}")
    sys.exit(1 if bad or alike or not full else 0)


if __name__ == "__main__":
    main()
