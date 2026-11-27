#!/usr/bin/env python3
"""Piton's M1 test: draw the rope between many pairs of points and measure
it in Gopher2600's pictures.

    python3 tools/rope_sweep.py build/piton.bin build/piton.sym [--samples 120]

The M1 ROM moves its test points every frame while fire is held. One
Gopher2600 session holds fire and, for each sample, reads the points the
next frame will use from RAM, steps one frame, and takes its picture.

For every sample it checks, on the screen:
  1. the rope is on the true line: on every cave pair from the rope's top
     to its bottom, a rope pixel lies within one pixel of where the line
     from the top point to the bottom point crosses that pair;
  2. the rope is unbroken: the rope's pixels on each pair touch, or come
     within one pixel of, those on the pair below;
  3. the rope meets the hands: on the climber's top pair the rope's pixels
     and the climber's touch, or come within one pixel. The rope is drawn
     in front of the climber, so where they overlap the rope shows. A rope 4
     or 8 pixels wide can hide both hand pixels; then the climber's first
     visible row is the next pair, and the rope must cover the hands.
  4. the climber is where RAM says, to the line.
Pairs in the roof are skipped: there the rope takes the rock's colour.

The colours are Gopher2600 v0.57.2's for $3C (the rope in the cave) and
$1C (the climber).
"""
import argparse
import os
import pty
import re
import subprocess
import sys
import tempfile
import termios

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
from scenes import gopher, unscale  # noqa: E402
from vcs import symbols  # noqa: E402

ROPE, CLIMBER = (255, 185, 86), (255, 255, 48)
CAVE_FIRST_PAIR = 16
ROW_OF_PAIR = 9        # sampled-picture row of pair p is 2p + 9 (measured, and checked below)


def session(rom, sym, samples, tmp):
    names = ["ropeTopX", "ropeTopP", "ropeBotX", "ropeBotP", "climbX", "climbP"]
    addrs = " ".join(f"${sym[n]:02X}" for n in names)
    cmds = ["BREAK FR 60", "RUN", "STICK LEFT FIRE", "STEP FRAME", "STEP FRAME"]
    for i in range(samples):
        cmds += [f"PEEK {addrs}", "STEP FRAME", "TV FRAME", f"SCREENSHOT {tmp}/s{i:03d}.png"]
    cmds.append("QUIT")
    master, slave = pty.openpty()
    attrs = termios.tcgetattr(slave)
    attrs[3] &= ~termios.ECHO
    termios.tcsetattr(slave, termios.TCSANOW, attrs)
    proc = subprocess.Popen([gopher(), "headless", rom], stdin=slave, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    os.close(slave)
    for c in cmds:
        os.write(master, (c + "\n").encode())
    out, _ = proc.communicate(timeout=1800)
    os.close(master)
    values = [int(v, 16) for v in re.findall(r"\(RAM\) = 0x([0-9a-f]{2})", out)]
    frames = re.findall(r"top: (\d+), bottom: (\d+), total: (\d+)", out)
    if len(values) != len(names) * samples or len(frames) != samples:
        sys.exit(f"Gopher2600 gave {len(values)} values and {len(frames)} frames:\n{out[-1500:]}")
    pts = [dict(zip(names, values[i * len(names):(i + 1) * len(names)])) for i in range(samples)]
    return pts, [tuple(map(int, f)) for f in frames]


def xs(img, row, colour):
    px = img.load()
    return [x for x in range(img.size[0]) if px[x, row] == colour]


def gap(a, b):
    """Pixels of gap between two sets of x, 0 if they touch or overlap."""
    if not a or not b:
        return 999
    return max(0, min(b) - max(a) - 1, min(a) - max(b) - 1)


def check(img, p):
    """-> list of faults for one sample."""
    faults = []
    top, bot = p["ropeTopP"], p["ropeBotP"]
    tx, bx = p["ropeTopX"], p["ropeBotX"]
    rows = {}
    for pair in range(max(top, CAVE_FIRST_PAIR), bot + 1):
        r = 2 * pair + ROW_OF_PAIR
        rows[pair] = (xs(img, r, ROPE), xs(img, r + 1, ROPE))
    for pair, (a, b) in rows.items():
        want = tx + round((pair - top) * (bx - tx) / (bot - top))
        got = sorted(set(a) | set(b))
        if not got or gap(got, [want]) > 1:
            faults.append(f"pair {pair}: rope at {got[:1]}..{got[-1:]} not by x {want}")
        if pair + 1 in rows and pair + 1 < bot and gap(a, rows[pair + 1][0]) > 1:
            faults.append(f"pair {pair} to {pair + 1}: the rope breaks")
    r = 2 * bot + ROW_OF_PAIR
    hands, rope = xs(img, r, CLIMBER), xs(img, r, ROPE)
    if not rope or gap(rope, hands) > 1 and not set(rope) & set(range(bx - 1, bx + 3)):
        faults.append(f"hands at {hands}, rope at {rope} on pair {bot}")
    return faults


def main():
    ap = argparse.ArgumentParser(description="M1: the rope sweep, in Gopher2600")
    ap.add_argument("rom")
    ap.add_argument("sym")
    ap.add_argument("--samples", type=int, default=120)
    args = ap.parse_args()
    sym = symbols(args.sym)
    with tempfile.TemporaryDirectory() as tmp:
        pts, frames = session(os.path.abspath(args.rom), sym, args.samples, tmp)
        bad, shown = 0, 0
        for i, (p, (t, b, total)) in enumerate(zip(pts, frames)):
            img = unscale(f"{tmp}/s{i:03d}.png", t, b)
            hands_row = min((y for y in range(img.size[1]) if CLIMBER in
                             [img.getpixel((x, y)) for x in range(160)]), default=None)
            faults = check(img, p)
            want_row = 2 * p["climbP"] + ROW_OF_PAIR
            hands_x = {p["climbX"] + 3, p["climbX"] + 4}
            covered = hands_x <= set(xs(img, want_row, ROPE))
            if not (hands_row == want_row or (hands_row == want_row + 2 and covered)):
                faults.append(f"the climber's top row is {hands_row}, not {want_row}")
            if total != 262:
                faults.append(f"{total} lines")
            if faults:
                bad += 1
                if shown < 6:
                    shown += 1
                    print(f"  FAIL  sample {i}: top ({p['ropeTopX']}, {p['ropeTopP']}) "
                          f"bottom ({p['ropeBotX']}, {p['ropeBotP']}): {'; '.join(faults[:3])}")
        slopes = [abs(p["ropeBotX"] - p["ropeTopX"]) / (p["ropeBotP"] - p["ropeTopP"]) for p in pts]
        print(f"rope sweep: {len(pts)} ropes, slopes {min(slopes):.2f} to {max(slopes):.2f} "
              f"pixels a pair, {sum(p['ropeBotX'] < p['ropeTopX'] for p in pts)} leaning left: "
              f"{'all pass' if not bad else str(bad) + ' FAILED'}")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
