#!/usr/bin/env python3
"""Compose a Deep Six box front from a painting: bands, title, number.

    python3 shared/tools/compose_box.py ART.png OUT.png --no 4 --title PITON \\
        --tag "One rope. No ground. The centre of the world." [--focus 0.45] [--trim 0.06]

The paintings come from an image model that cannot spell, so they are made
without lettering and all the type is set here. The layout follows the one
Stella's Evolution used: a brand band, the title, three rules, the painting
in a window, a foot band. The three rules are the Hollow's colours.

--focus is how far down the painting the window is centred, 0 to 1.
--trim cuts that fraction off the painting's bottom first, where the model
tends to leave a scribble like a signature.
Uses macOS's HelveticaNeue.ttc through Pillow.
"""
import argparse

from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 2000
INK, PAPER, DIM = (14, 14, 20), (242, 238, 228), (150, 146, 138)
BLUE, AMBER, RED = (56, 56, 220), (240, 160, 64), (200, 44, 36)
TTC = "/System/Library/Fonts/HelveticaNeue.ttc"


def face(*want):
    for i in range(24):
        try:
            f = ImageFont.truetype(TTC, 40, index=i)
        except OSError:
            break
        if all(w.lower() in f.getname()[1].lower() for w in want):
            return i
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("art")
    ap.add_argument("out")
    ap.add_argument("--no", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--tag", default="")
    ap.add_argument("--focus", type=float, default=0.45)
    ap.add_argument("--trim", type=float, default=0.06)
    a = ap.parse_args()

    cbold, med = face("Condensed", "Bold"), face("Medium")

    def font(size, index):
        return ImageFont.truetype(TTC, size, index=index)

    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    pad, y = 70, 60

    # the brand band and the number
    d.text((pad, y), "RETROVERSE STUDIOS", font=font(34, med), fill=PAPER)
    d.text((pad, y + 46), f"THE DEEP SIX  ·  GAME {a.no} OF 6", font=font(34, med), fill=DIM)
    bs = 96
    d.rectangle([W - pad - bs, y - 6, W - pad, y - 6 + bs], outline=PAPER, width=5)
    nf = font(64, cbold)
    nb = d.textbbox((0, 0), a.no, font=nf)
    d.text((W - pad - bs / 2 - (nb[2] - nb[0]) / 2, y - 6 + bs / 2 - (nb[3] - nb[1]) / 2 - nb[1]),
           a.no, font=nf, fill=PAPER)

    # the title, as wide as it will go
    size = 300
    while d.textbbox((0, 0), a.title, font=font(size, cbold))[2] > W - 2 * pad:
        size -= 6
    tf = font(size, cbold)
    tb = d.textbbox((0, 0), a.title, font=tf)
    ty = 190
    d.text((pad, ty - tb[1]), a.title, font=tf, fill=PAPER)
    ry = ty + (tb[3] - tb[1]) + 40
    if a.tag:
        d.text((pad, ry), a.tag.upper(), font=font(38, med), fill=AMBER)
        ry += 78
    for i, c in enumerate((BLUE, AMBER, RED)):
        d.rectangle([pad, ry + i * 26, W - pad, ry + i * 26 + 14], fill=c)

    # the painting, in a window
    top, bottom = ry + 110, H - 190
    art = Image.open(a.art).convert("RGB")
    art = art.crop((0, 0, art.width, round(art.height * (1 - a.trim))))
    ww, wh = W - 2 * pad, bottom - top
    s = max(ww / art.width, wh / art.height)
    art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
    cx = art.width // 2
    cy = min(art.height - wh // 2, max(wh // 2, int(art.height * a.focus)))
    img.paste(art.crop((cx - ww // 2, cy - wh // 2, cx - ww // 2 + ww, cy - wh // 2 + wh)), (pad, top))
    d.rectangle([pad, top, W - pad, bottom], outline=PAPER, width=4)

    # the foot band
    ff = font(33, med)
    for k, (line, col) in enumerate((("VIDEO GAME CARTRIDGE  ·  4K", PAPER),
                                     ("FOR USE WITH THE ATARI® 2600™ VIDEO COMPUTER SYSTEM™", DIM))):
        b = d.textbbox((0, 0), line, font=ff)
        d.text(((W - b[2]) / 2, H - 150 + 50 * k), line, font=ff, fill=col)

    img.save(a.out)
    print("wrote", a.out, img.size)


if __name__ == "__main__":
    main()
