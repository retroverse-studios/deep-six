#!/usr/bin/env python3
"""Gate 6's scenes for the game, found by playing the model.

    python3 tools/manual_scenes.py > tools/scenes.txt

The careful digger of tools/dig_route.py plays game 1 on the model, and
the first frame that shows each thing the manual has to show is kept: a
bite, a falling boulder, the grub, a worm, the cavern with the pick, a hit,
the pick in hand, and the breakthrough. The same digger going aside for no
gem gives a tired digger and the end of a game that wore him out.

Each scene powers the cartridge on, then pokes that frame's game into its
RAM, and Gopher2600 draws the frames after. Gate 8 has the model and the
cartridge agree on every byte of that RAM, so the picture is a frame the
cartridge reaches in play. A scene is written out in full, so it does not
change unless this tool is run again.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import undercut_model as m  # noqa: E402
import dig_route as dr  # noqa: E402


def on_screen(s, kind, rows=range(1, m.ROWS - 1)):
    return [r for r in rows if s.kind(r) == kind]


def alone(s, r):
    """Nothing else in row r, so a mover there shows on every frame."""
    others = [x.row for x in s.fallers + [s.grub, s.worm] if x]
    return not s.thing[r] and others.count(r) == 1


def near(a, b, n):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) <= n


# name: (what the picture shows, the test on a frame of the careful digger)
WANT = {
    "g-dig": ("A bite of dirt, with boulders and a gem in view",
              lambda s: s.made > 40 and s.dug and s.timer >= m.STEP_MOVE and 3 <= s.row <= 6
              and on_screen(s, m.GEM) and len(on_screen(s, m.BOULDER)) >= 2 and not s.grub and not s.worm),
    "g-fall": ("A boulder falling down his tunnel",
               lambda s: any(f and f.dist >= 1 and 3 <= f.row <= 9 and alone(s, f.row) for f in s.fallers)),
    "g-grub": ("The grub coming down his tunnel after him",
               lambda s: s.grub and 1 <= s.grub.row and s.row - s.grub.row <= 4 and abs(s.grub.col - s.col) <= 2),
    "g-worm": ("A worm eating across a row below him",
               lambda s: s.worm and 4 <= s.worm.col <= 11 and s.worm.row < m.ROWS - 1),
    "g-hit": ("The moment he is hit: the shaft flashes red",
              lambda s: s.grace == m.GRACE - 1 and s.row >= 2),
    "g-cavern": ("The cavern with the pick in it",
                 lambda s: not s.pick and on_screen(s, m.PICK, range(4, m.ROWS - 2)) and s.row >= 2),
    "g-rock": ("The pick in hand, beside the score, and rock in view",
               lambda s: s.pick and len(on_screen(s, m.ROCK)) >= 2 and 3 <= s.row <= 6 and s.made > 340),
}


def play(found, want, greed=None):
    """One game of the careful digger. The first frame that passes each test
    still wanted goes into found, with the frame's number and who played it."""
    def watch(s, f):
        for name, (_, test) in want.items():
            if name not in found and test(s):
                found[name] = (f, copy.deepcopy(s), "the careful digger" if greed is None else "the digger who takes no gems")
    s, f, _, _ = dr.run(False, watch=watch, greed=greed)
    return s, f


TIRED = {"g-tired": ("Tired: the bar red and short",
                     lambda s: s.stam < m.TIRED and s.dug and 3 <= s.row <= 6 and not s.grub)}


def ram(s):
    """The model's game as the cartridge keeps it in RAM: gate8.rom_state the other way round."""
    v = {"frameCnt": s.frameCnt, "scroll": s.scroll, "digRow": s.row, "digCol": s.col, "gState": s.gState,
         "stam": s.stam, "firePrev": 0x80 if s.firePrev else 0, "madeLo": s.made & 0xFF, "madeHi": s.made >> 8,
         "creep": s.creep, "timer": s.timer, "deepest": s.deepest & 0xFF, "scoreLo": s.score & 0xFF,
         "scoreHi": s.score >> 8, "grace": s.grace, "snd0": 0, "snd1": 0, "pending": 0,
         "randLo": s.rand & 0xFF, "randHi": s.rand >> 8, "variation": s.variation, "mark": s.mark,
         "flags": s.dug | (s.worm is not None and s.worm.right) << 1 | s.pick << 2 | s.hard << 6 | s.broke << 7}
    movers = [(f.row, f.col) if f else None for f in s.fallers]
    movers += [(s.grub.row, s.grub.col) if s.grub else None, (s.worm.row, s.worm.col) if s.worm else None]
    for i, p in enumerate(movers):
        v[f"mpos+{i}"] = p[0] << 4 | p[1] if p else 0xFF
        v[f"saved+{i}"] = s.thing[p[0]] if p else 0
    for i, f in enumerate(s.fallers):
        v[f"fdist+{i}"] = f.dist if f else 0
    v["gtim"] = (s.grub.timer | (0x80 if s.grub.kind == m.GRUB_R else 0)) if s.grub else 0
    for r in range(m.ROWS):
        for k, b in zip(("dirtA", "dirtB", "dirtC", "dirtD"), m.dirt_bytes(s.dirt[r])):
            v[f"{k}+{r}"] = b
        v[f"rowThing+{r}"] = s.thing[r]
    return v


def scene(name, what, f, s, who, frames=2, top=None):
    """top: 0 or $80, to set the frame count's top bit, which picks between
    the shaft and a page once a game is over."""
    out = [f"# {what}. Frame {f} of {who}, row {s.abs_row(s.row)} of the shaft,"
           f" stamina {s.stam}, score {s.score:04X}",
           f"[{name}]", "BREAK FR 20", "RUN"]
    v = ram(s)
    if top is not None:
        v["frameCnt"] = v["frameCnt"] & 0x7F | top
    for k, b in v.items():
        out.append(f"POKE {{{k.split('+')[0]}{'+' + k.split('+')[1] if '+' in k and k.split('+')[1] != '0' else ''}}} ${b:02X}")
    out += ["STEP FRAME"] * frames
    return "\n".join(out) + "\n"


def main():
    print("# Gate 6 scenes for Undercut, the game. Made by tools/manual_scenes.py: run it")
    print("# again, rather than edit this file. Each scene pokes a frame of the model's")
    print("# game into the cartridge's RAM and lets it draw the frames after.\n")
    print("# Power-on: the title. The top of the shaft, the digger on the ledge he came")
    print("# down to, the stamina bar full and the score at 0000\n[g-start]\nBREAK FR 20\nRUN\n")
    print("# The first screen, waiting: the title card and it take turns every 128\n# frames, so this is after the first card\n[g-wait]\nBREAK FR 150\nRUN\n")
    found = {}
    s, f = play(found, WANT)
    if not s.broke:
        sys.exit("the careful digger did not break through")
    through = scene("g-through", "Through into the Hollow: the end of a game, with the mark in the strip", f, s,
                    "the careful digger", top=0)
    ending = scene("g-end", "The ending, which takes turns with the last picture after a game that broke"
                   " through: the way into Piton", f, s, "the careful digger", top=0x80)
    s, f = play(found, dict(WANT, **TIRED), greed=0)       # what the first game never showed
    if s.broke or s.gState != m.OVER:
        sys.exit("the digger who takes no gems did not wear out")
    worn = scene("g-worn", "Worn out: the end of a game that took no gems", f, s, "the digger who takes no gems")
    missing = [n for n in list(WANT) + list(TIRED) if n not in found]
    if missing:
        sys.exit(f"no game showed: {', '.join(missing)}")
    for name, (what, _) in list(WANT.items()) + list(TIRED.items()):
        print(scene(name, what, *found[name]))
    print(through)
    print(worn)
    print("# The pages the wait shows in turn, after the title and the shaft: how to")
    print("# play, then the manual's QR code. frameCnt's top bit and pgCnt pick the turn")
    print("[g-how]\nBREAK FR 20\nRUN\nPOKE {pgCnt} $01\nPOKE {frameCnt} $00\nSTEP FRAME\nSTEP FRAME\n")
    print("[g-code]\nBREAK FR 20\nRUN\nPOKE {pgCnt} $02\nPOKE {frameCnt} $00\nSTEP FRAME\nSTEP FRAME\n")
    print(ending, end="")

if __name__ == "__main__":
    main()
