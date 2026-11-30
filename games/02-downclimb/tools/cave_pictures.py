#!/usr/bin/env python3
"""Pictures of Downclimb's cave, from the model.

    python3 tools/cave_pictures.py build/downclimb.bin build/downclimb.sym build/cave

map.png      the whole cave: 16 shafts across, 16 levels down, a cell a box.
             Heavy lines mark the screens, four cells tall. A red piece of
             floor is a hole; an orange ladder goes up through the floor
             above; a gap in a side is a doorway. A ring is a coil of rope,
             a W a bat, a blue dot a drip, a dotted patch of floor a rotten one. B
             and A are the shovel's two places and H is the hatch.
route-b.png  the same, with the proof's shortest way out and back for the
route-a.png  shovel at B and at A: where it goes, and the ropes it hangs.
screen-*.png screens as the cartridge draws them. Each is the M1 test ROM
             with the model's bytes for that screen put in its RAM, drawn
             by Gopher2600: the real kernel, not a drawing of it.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
import downclimb_model as m  # noqa: E402
import prove_cave as pc  # noqa: E402

PAPER, INK, ROCK, DARK = (247, 243, 234), (60, 56, 50), (122, 86, 26), (14, 14, 18)
LADDER, COIL, BAT, DRIP, FIG, ROPE = (232, 150, 60), (240, 220, 150), (200, 90, 200), (110, 150, 240), (252, 252, 84), (236, 236, 236)
HOLE = (190, 40, 40)
CW, CH, LEFT, TOP = 40, 28, 26, 22          # a cell: 32 columns of floor and a wall each side


def cave_map(way=None, hard=False, title=""):
    im = Image.new("RGB", (LEFT + 16 * CW + 8, TOP + 16 * CH + 10), PAPER)
    d = ImageDraw.Draw(im)
    seen = pc.reach()
    hung = [(lv, sh) for how, lv, sh in (way or []) if how == "hang a rope"]
    for sh in range(16):
        d.text((LEFT + sh * CW + 14, 2), str(sh), fill=INK)
    for lv in range(16):
        d.text((4, TOP + lv * CH + 9), str(lv), fill=INK)
    for lv in range(16):
        for sh in range(16):
            x0, y0 = LEFT + sh * CW, TOP + lv * CH
            d.rectangle([x0, y0, x0 + CW - 1, y0 + CH - 1], fill=DARK if (lv, sh) in seen else (70, 70, 76))
            for side, open_ in ((0, m.door(lv, sh - 1)), (1, m.door(lv, sh))):          # the walls
                xs = x0 if side == 0 else x0 + CW - 4
                d.rectangle([xs, y0, xs + 3, y0 + (5 if open_ else CH - 1)], fill=ROCK)
                d.rectangle([xs, y0 + CH - 4, xs + 3, y0 + CH - 1], fill=ROCK)
            f = m.floor(lv, sh)                                                         # the floor
            kind, tx = m.thing(lv, sh, hard)
            for col in range(32):
                hole = f == m.HOLE and m.hole_x(sh) <= 16 + 4 * col < m.hole_x(sh) + 16
                rotten = kind == m.K_ROTTEN and col % 2 and m.rot_x(sh) - 4 <= 16 + 4 * col < m.rot_x(sh) + 12
                if hole:                                # a hole: red, so that it can be found on the map
                    d.rectangle([x0 + 4 + col, y0 + CH - 4, x0 + 4 + col, y0 + CH - 1], fill=HOLE)
                elif not rotten:
                    d.rectangle([x0 + 4 + col, y0 + CH - 4, x0 + 4 + col, y0 + CH - 1], fill=ROCK)
            px = x0 + 4 + (tx - 16) // 4                                                # its thing
            if kind == m.K_LADDER:
                d.rectangle([px, y0 - 4, px + 1, y0 + CH - 5], fill=LADDER)
            elif kind == m.K_COIL:
                d.ellipse([px - 2, y0 + CH - 11, px + 3, y0 + CH - 6], outline=COIL)
            elif kind == m.K_BAT:
                d.line([(px - 3, y0 + 9), (px - 1, y0 + 12), (px + 1, y0 + 10), (px + 3, y0 + 12), (px + 5, y0 + 9)], fill=BAT)
            elif kind == m.K_DRIP:
                d.rectangle([px, y0 + 10, px + 1, y0 + 12], fill=DRIP)
            for flag, where in (("B", False), ("A", True)):
                if (lv, sh) == (m.SHOVEL_LEVEL[where], m.SHOVEL_SHAFT[where]) and (way is None or where == hard):
                    d.text((x0 + 16, y0 + 8), flag, fill=ROPE)
    hx = LEFT + m.START_SHAFT * CW + 4 + (m.hole_x(m.START_SHAFT) - 16) // 4
    d.text((hx - 1, TOP - 11), "H", fill=INK)
    for lip in hung + [(-1, m.START_SHAFT)]:                                           # ropes
        lv, sh = lip
        x = LEFT + sh * CW + 4 + (m.hole_x(sh) - 16) // 4 + 1
        d.rectangle([x, TOP + (lv + 1) * CH - 4, x + 1, TOP + (m.pitch_foot(lv, sh) + 1) * CH - 5], fill=ROPE)
    if way:                                                                             # the way, cell to cell
        at, pts, held = (0, m.START_SHAFT), [], False
        for how, lv, sh in way:
            if how == "take the shovel":
                held = True
            if (lv, sh) != at:
                d.line([(LEFT + at[1] * CW + (17 if held else 23), TOP + at[0] * CH + (12 if held else 16)),
                        (LEFT + sh * CW + (17 if held else 23), TOP + lv * CH + (12 if held else 16))],
                       fill=(120, 230, 120) if held else FIG, width=1)
                at = (lv, sh)
    for k in range(5):                                                                  # the screens
        y = TOP + 4 * k * CH
        d.line([(LEFT, y), (LEFT + 16 * CW, y)], fill=INK, width=2)
    for sh in range(17):
        d.line([(LEFT + sh * CW, TOP), (LEFT + sh * CW, TOP + 16 * CH)], fill=INK, width=1)
    if title:
        d.text((LEFT, TOP + 16 * CH - 1), title, fill=INK)
    return im.resize((im.width * 3, im.height * 3), Image.NEAREST)


def screens(rom, sym, out, shots):
    """shots: [(name, top level, shaft, hung, climber x, climber pair)]."""
    lines = []
    for name, top, shaft, hung, cx, cg in shots:
        s = m.screen(top, shaft, hung)
        lines += [f"[{name}]", "BREAK FR 20", "RUN", "PANEL HOLD SELECT", "STEP FRAME"]
        pokes = [("climbX", cx), ("climbG", cg), ("pose", 0), ("ropeX", s.ropeX), ("hazOff", 8)]
        pokes += [(f"info+{k}", v) for k, v in enumerate(s.info)] + [(f"ledge+{k}", v) for k, v in enumerate(s.ledge)]
        pokes += [(f"kind+{k}", v) for k, v in enumerate(s.kind)] + [(f"objX+{k}", v) for k, v in enumerate(s.objX)]
        lines += [f"POKE {{{n}}} ${v:02X}" for n, v in pokes] + ["STEP FRAME", "STEP FRAME", ""]
    work = os.path.join(HERE, "..", "build", "cave-work")           # the scenes file and Gopher2600's pictures
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, "screens.txt")
    open(path, "w").write("\n".join(lines))
    subprocess.run([sys.executable, os.path.join(HERE, "..", "..", "..", "shared", "tools", "scenes.py"), "--rom", rom,
                    "--scenes", path, "--out", work, "--approve", "all"], check=True, stdout=subprocess.DEVNULL)
    for name, *_ in shots:
        im = Image.open(os.path.join(work, name + ".png")).convert("RGB")
        im.resize((im.width * 5, im.height * 3), Image.NEAREST).save(os.path.join(out, name + ".png"))


def main():
    rom, sym, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    cave_map().save(os.path.join(out, "map.png"))
    ways = {}
    for hard in (False, True):
        ropes, way = pc.fewest(hard)
        ways[hard] = way
        if way:
            cave_map(way, hard, f"The shovel at {'A' if hard else 'B'}: {ropes} ropes. Yellow going in, green coming out with it.") \
                .save(os.path.join(out, f"route-{'a' if hard else 'b'}.png"))
    top = [(lv, sh) for how, lv, sh in ways[False] or [] if how == "hang a rope"]
    s = m.START_SHAFT
    shots = [("screen-start", 0, s, [], m.hole_x(s) + 28 if m.hole_x(s) < 100 else m.hole_x(s) - 20, 20),
             ("screen-start-roped", 0, s, top, 60, 41)]
    lvB, shB = m.SHOVEL_LEVEL[False], m.SHOVEL_SHAFT[False]
    shots.append(("screen-shovel-b", lvB & ~3, shB, top, 100 if m.hole_half(shB) == 0 else 40, 21 * (lvB & 3) + 20))
    screens(rom, sym, out, shots)
    print(f"cave pictures: the map, {sum(1 for w in ways.values() if w)} routes and {len(shots)} screens in {out}")


if __name__ == "__main__":
    main()
