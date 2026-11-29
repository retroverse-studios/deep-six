#!/usr/bin/env python3
"""Undercut's spike test: random grids drawn by Gopher2600 and compared,
pixel by pixel, with what the RAM says the picture should be.

    python3 tools/grid_sweep.py build/undercut.bin build/undercut.sym [--samples 200]

The spike ROM makes every row, the digger's cell and the scroll again at
random each frame while fire is held. One Gopher2600 session holds fire
and, for each sample, reads the 63 bytes the next frame will draw from,
steps one frame, and takes its picture.

For each sample this works out the 176 lines of the grid from those bytes
and the ROM's own tables, as SPEC.md and src/kernel.inc say they should
be drawn, and compares all 28,160 pixels:

  - the walls, and each of the 32 playfield bits of each row, in the
    row's shade for that line, or black;
  - the two black seam lines above every row but the top one;
  - the digger at x = 16 + 8 * column in his row, in front of everything;
  - each row's thing at x = 16 + 8 * column, in its kind's shape and colour;
  - the top row cut to its last lines and the bottom row to its first.

A stray playfield pixel, a torn or misplaced sprite, a sprite a line early
or late, or a row cut in the wrong place is a wrong pixel. Colours are
compared as Gopher2600 draws them: each TIA colour's RGB is taken from the
pictures themselves, and two different TIA colours must not look alike.

It also checks that every frame is 262 lines, and reports which scroll
offsets and columns the samples covered.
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

ROWS, GRID_LINES = 12, 176
STATE = [("dirtA", 12), ("dirtB", 12), ("dirtC", 12), ("dirtD", 12), ("rowThing", 12),
         ("scroll", 1), ("digRow", 1), ("digCol", 1)]
NBYTES = sum(n for _, n in STATE)
BLACK = 0


def session(rom, sym, samples, tmp):
    addrs = [f"${sym[name] + k:02X}" for name, n in STATE for k in range(n)]
    cmds = ["BREAK FR 60", "RUN", "STICK LEFT FIRE", "STEP FRAME", "STEP FRAME"]
    for i in range(samples):
        for k in range(0, len(addrs), 16):              # a command line must stay under 255 bytes
            cmds.append("PEEK " + " ".join(addrs[k:k + 16]))
        cmds += ["STEP FRAME", "TV FRAME", f"SCREENSHOT {tmp}/s{i:03d}.png"]
    cmds.append("QUIT")
    master, slave = pty.openpty()
    attrs = termios.tcgetattr(slave)
    attrs[3] &= ~termios.ECHO
    termios.tcsetattr(slave, termios.TCSANOW, attrs)
    proc = subprocess.Popen([gopher(), "headless", rom], stdin=slave, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    os.close(slave)
    # Read what it prints while writing its commands. 200 samples print more
    # than a pipe holds, and a full pipe stops Gopher2600 reading: the first
    # 200-sample run hung that way.
    chunks = []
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
    if len(values) != NBYTES * samples or len(frames) != samples:
        sys.exit(f"Gopher2600 gave {len(values)} values and {len(frames)} frames:\n{out[-1500:]}")
    states = []
    for i in range(samples):
        v, st, k = values[i * NBYTES:(i + 1) * NBYTES], {}, 0
        for name, n in STATE:
            st[name] = v[k:k + n] if n > 1 else v[k]
            k += n
        states.append(st)
    return states, [tuple(map(int, f)) for f in frames]


class Rom:
    """The tables the kernel reads, from the cartridge."""
    def __init__(self, path, sym):
        self.b = open(path, "rb").read()
        self.sym = sym
        self.shade = self.table("Shade", 15)
        self.thing_col = self.table("ThingCol", 16)
        page = sym["GfxPage"] & 0xFF00
        self.shape = [self.at((page | lo) + 1, 15) for lo in self.table("ShapeLo", 16)]   # gfx1 is a byte early
        self.digger = self.table("Digger", 15)
        self.col_digger = sym["COL_DIGGER"]

    def at(self, addr, n):
        return list(self.b[addr - 0xF000: addr - 0xF000 + n])

    def table(self, name, n):
        return self.at(self.sym[name], n)


def expected(st, rom):
    """176 lines of 160 TIA colour values."""
    top_y = 14 - st["scroll"]
    out = []
    for line in range(GRID_LINES):
        if line < top_y:
            row, y = 0, top_y - line
        else:
            row, within = 1 + (line - top_y) // 16, (line - top_y) % 16
            y = 0 if within < 2 else 16 - within         # a seam, or body lines 14 down to 1
        if y == 0:
            out.append([BLACK] * 160)
            continue
        shade = rom.shade[y]
        a, b, c, d = (st[n][row] for n in ("dirtA", "dirtB", "dirtC", "dirtD"))
        px = []
        for x in range(160):
            if x < 16 or x >= 144:
                on = True
            elif x < 48:
                on = a >> (7 - (x - 16) // 4) & 1
            elif x < 80:
                on = b >> ((x - 48) // 4) & 1
            elif x < 112:
                on = c >> (7 - (x - 80) // 4) & 1
            else:
                on = d >> ((x - 112) // 4) & 1
            px.append(shade if on else BLACK)
        thing = st["rowThing"][row]
        kind, x1 = thing >> 4, 16 + 8 * (thing & 15)
        for k in range(8):
            if rom.shape[kind][y] >> (7 - k) & 1:
                px[x1 + k] = rom.thing_col[kind]
        if row == st["digRow"]:
            x0 = 16 + 8 * st["digCol"]
            for k in range(8):
                if rom.digger[y] >> (7 - k) & 1:
                    px[x0 + k] = rom.col_digger
        out.append(px)
    return out


def main():
    ap = argparse.ArgumentParser(description="the Grid kernel's sweep, in Gopher2600")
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
    want = [expected(st, rom) for st in states]

    # Where the grid starts in the picture: the same row in every sample. Found
    # from the first sample as the offset whose black pixels agree best.
    def black_score(img, exp, r0):
        px = img.load()
        return sum((sum(px[x, r0 + y]) < 40) == (exp[y][x] == BLACK)     # Gopher2600's black is (6, 6, 6)
                   for y in range(0, GRID_LINES, 3) for x in range(0, 160, 2))
    first = imgs[0]
    r0 = max(range(0, first.size[1] - GRID_LINES + 1), key=lambda r: black_score(first, want[0], r))

    # Each TIA colour's RGB, from the pictures: the commonest where it is expected.
    seen = collections.defaultdict(collections.Counter)
    for img, exp in zip(imgs, want):
        px = img.load()
        for y in range(GRID_LINES):
            for x in range(160):
                seen[exp[y][x] >> 1].update([px[x, r0 + y]])
    rgb = {v: c.most_common(1)[0][0] for v, c in seen.items()}
    alike = [(a, b) for a in rgb for b in rgb if a < b and rgb[a] == rgb[b]]

    bad, shown = 0, 0
    cover = collections.defaultdict(set)
    for i, (img, exp, st, (t, b, total)) in enumerate(zip(imgs, want, states, frames)):
        px = img.load()
        wrong = [(y, x) for y in range(GRID_LINES) for x in range(160) if px[x, r0 + y] != rgb[exp[y][x] >> 1]]
        cover["scroll"].add(st["scroll"])
        cover["digger column"].add(st["digCol"])
        cover["digger row"].add(st["digRow"])
        for r, thing in enumerate(st["rowThing"]):
            cover["thing column"].add(thing & 15)
            cover["thing kind"].add(thing >> 4)
        if wrong or total != 262:
            bad += 1
            if args.keep:
                os.makedirs(args.keep, exist_ok=True)
                img.save(os.path.join(args.keep, f"sample-{i:03d}.png"))
            if shown < 6:
                shown += 1
                y, x = wrong[0] if wrong else (0, 0)
                print(f"  FAIL  sample {i}: scroll {st['scroll']}, digger row {st['digRow']} column {st['digCol']}: "
                      f"{len(wrong)} wrong pixels, the first at grid line {y}, x {x}: "
                      f"wanted colour ${exp[y][x]:02X}, got {px[x, r0 + y]}; {total} lines")
    if alike:
        print(f"  FAIL  these TIA colours look the same in the picture, so they cannot be told apart: {alike}")
    full = (cover["scroll"] == set(range(14)) and cover["digger column"] == set(range(16))
            and cover["thing column"] == set(range(16)) and cover["digger row"] == set(range(12))
            and cover["thing kind"] == set(range(16)))
    if not full:
        print("  FAIL  the samples did not cover every scroll, column, row and kind: "
              + ", ".join(f"{k} {sorted(v)}" for k, v in cover.items()))
    print(f"grid sweep: {len(states)} random grids, {GRID_LINES * 160:,} pixels each, the grid from picture row {r0}; "
          f"every scroll 0 to 13, the digger and a thing in every column, all 16 kinds: "
          f"{'all pass' if not (bad or alike or not full) else str(bad) + ' FAILED'}")
    sys.exit(1 if bad or alike or not full else 0)


if __name__ == "__main__":
    main()
