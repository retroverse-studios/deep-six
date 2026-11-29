#!/usr/bin/env python3
"""Gate 6: render named scenes with Gopher2600 and compare them with
approved pictures.

    python3 shared/tools/scenes.py --rom build/piton.bin --scenes tools/scenes.txt \\
        --out build/scenes [--approve NAME|all]

A scenes file holds scenes, each a name in brackets and the Gopher2600
debugger commands that bring the console to that moment:

    [title]
    BREAK FR 120
    RUN

The tool adds `TV FRAME` and `SCREENSHOT`, runs Gopher2600 headless, and
reads back both. Gopher2600's screenshot is the visible part of the
frame scaled by a fraction in each direction. The tool samples it back
to one value per TIA pixel and scanline: 160 wide, one row per line.
That picture is saved as build/scenes/NAME.png, with NAME-x4.png beside
it for looking at, and compared exactly with tools/scenes/NAME.png.

A scene with no approved picture fails as NEW. Look at it, and if it is
right, run again with --approve NAME. That copies it into tools/scenes,
where it belongs in the repository.

It also prints each scene's line count as Gopher2600 measured it, and
fails any scene whose frame is not 262 lines.

A command may name a RAM address by its label in braces, as in
`POKE {roomSeed} $7F`, or a byte after it, as in `POKE {rowThing+11} $10`. It is looked up in the ROM's symbol file, the .sym
beside the .bin, so a scene can set the game's state directly.

Gopher2600 is looked for in $GOPHER2600, then in .tools/gopher2600 at the
top of the repository. shared/tools/get-gopher2600.sh builds it.
"""
import argparse
import os
import pty
import re
import shutil
import subprocess
import sys
import tempfile
import termios

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


def gopher():
    path = os.environ.get("GOPHER2600") or os.path.join(REPO, ".tools", "gopher2600")
    if not os.path.exists(path):
        sys.exit(f"Gopher2600 not found at {path}. Run shared/tools/get-gopher2600.sh")
    return path


def read_scenes(path):
    scenes, name = {}, None
    for raw in open(path):
        line = raw.split("#")[0].rstrip()
        if not line.strip():
            continue
        m = re.match(r"^\[(.+)\]$", line.strip())
        if m:
            name = m.group(1)
            scenes[name] = []
        elif name is None:
            sys.exit(f"{path}: commands before the first [scene]")
        else:
            scenes[name].append(line.strip())
    return scenes


def render(rom, commands, shot):
    """Gopher2600's headless terminal takes whatever one read of 255 bytes
    returns as its input, so a command that straddles two reads is cut in
    half. A pseudo-terminal in line mode returns one line per read, so the
    commands go in through one, with echo off."""
    lines = commands + ["TV FRAME", f"SCREENSHOT {shot}", "QUIT"]
    master, slave = pty.openpty()
    attrs = termios.tcgetattr(slave)
    attrs[3] &= ~termios.ECHO
    termios.tcsetattr(slave, termios.TCSANOW, attrs)
    proc = subprocess.Popen([gopher(), "headless", rom], stdin=slave, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    os.close(slave)
    for line in lines:
        os.write(master, (line + "\n").encode())
    try:
        out, _ = proc.communicate(timeout=300)
    finally:
        os.close(master)
    m = re.search(r"top: (\d+), bottom: (\d+), total: (\d+)", out)
    if not m or not os.path.exists(shot):
        raise RuntimeError(f"Gopher2600 gave no frame or no picture:\n{out[-800:]}")
    return int(m.group(1)), int(m.group(2)), int(m.group(3)), out


def unscale(path, top, bottom):
    """Gopher2600's picture -> 160 x lines, one pixel per TIA pixel."""
    big = Image.open(path).convert("RGB")
    w, h = big.size
    rows = bottom - top + 1
    small = Image.new("RGB", (160, rows))
    px, spx = big.load(), small.load()
    for y in range(rows):
        sy = min(h - 1, int((y + 0.5) * h / rows))
        for x in range(160):
            spx[x, y] = px[min(w - 1, int((x + 0.5) * w / 160)), sy]
    return small


def lit_box(img, background):
    """Bounding box of everything not the background colour, or None."""
    px = img.load()
    xs, ys = [], []
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            if px[x, y] != background:
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def main():
    ap = argparse.ArgumentParser(description="gate 6: pictures")
    ap.add_argument("--rom", required=True)
    ap.add_argument("--scenes", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--approve", help="scene name, or all")
    args = ap.parse_args()
    approved_dir = os.path.join(os.path.dirname(os.path.abspath(args.scenes)), "scenes")
    os.makedirs(args.out, exist_ok=True)
    fails = 0
    print(f"gate 6: {args.rom}")
    sym_path = os.path.splitext(args.rom)[0] + ".sym"
    sym = {}
    if os.path.exists(sym_path):
        from vcs import symbols
        sym = symbols(sym_path)
    for name, cmds in read_scenes(args.scenes).items():
        cmds = [re.sub(r"\{(\w+)(?:\+(\d+))?\}",
                       lambda m: f"${sym[m.group(1)] + int(m.group(2) or 0):04X}", c) for c in cmds]
        with tempfile.TemporaryDirectory() as tmp:
            shot = os.path.join(tmp, "shot.png")
            top, bottom, total, _ = render(os.path.abspath(args.rom), cmds, shot)
            small = unscale(shot, top, bottom)
        dest = os.path.join(args.out, f"{name}.png")
        small.save(dest)
        small.resize((small.size[0] * 4, small.size[1] * 4), Image.NEAREST).save(
            os.path.join(args.out, f"{name}-x4.png"))
        bg = small.getpixel((0, 0))
        box = lit_box(small, bg)
        where = (f"drawn x {box[0]} to {box[2]}, line {box[1] + top} to {box[3] + top}"
                 if box else "nothing drawn")
        ok_lines = total == 262
        ref = os.path.join(approved_dir, f"{name}.png")
        if args.approve in (name, "all"):
            os.makedirs(approved_dir, exist_ok=True)
            shutil.copy(dest, ref)
            verdict = "approved now"
            ok = ok_lines
        elif not os.path.exists(ref):
            verdict, ok = "NEW: look at it, then --approve " + name, False
        else:
            same = list(Image.open(ref).convert("RGB").getdata()) == list(small.getdata()) \
                and Image.open(ref).size == small.size
            verdict, ok = ("same as approved" if same else "DIFFERS from approved"), same and ok_lines
        print(f"  {'ok  ' if ok else 'FAIL'}  {name}: {total} lines, {where}; {verdict}")
        fails += not ok
    print(f"gate 6: {'all pass' if not fails else str(fails) + ' FAILED'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
