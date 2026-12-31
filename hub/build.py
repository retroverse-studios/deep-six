#!/usr/bin/env python3
"""Builds the site's generated parts from the games.

    python3 hub/build.py

The story of how the cartridges fit in 4K, docs/the-4k-way.md, becomes
the page the-4k-way/, with its pictures made from gate 6's approved frames.

For each released game: its manual page, from the game's MANUAL.md; the
manual's pictures; and the cartridge file, from the game's build. An early
release, in EARLY, has no manual yet: its pictures come from gate 6. Run the
game's `make` and `make manual` first. The pages themselves, index.html
in hub/ and in each game's folder, are written by hand.

The browser player in hub/player is built separately: hub/player-src,
`npm install && npm run build`.
"""
import html
import os
import re
import shutil
import sys

import markdown

HUB = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HUB)

GAMES = {                       # site folder: (game folder, cartridge, title)
    "soundings": ("games/01-soundings", "build/soundings.bin", "Soundings"),
    "downclimb": ("games/02-downclimb", "build/downclimb.bin", "Downclimb"),
    "undercut": ("games/03-undercut", "build/undercut.bin", "Undercut"),
    "piton": ("games/04-piton", "build/piton.bin", "Piton"),
    "rail-ghost": ("games/05-rail-ghost", "build/railghost.bin", "Rail Ghost"),
    "cloudbase": ("games/06-cloudbase", "build/cloudbase.bin", "Cloudbase"),
}

# Early releases have no manual yet. Their page's pictures are gate 6's
# approved frames, scaled 5 across and 3 down as the manuals' are.
EARLY = {                       # site folder: {picture name: gate 6 scene}
    "rail-ghost": {"waiting": "m72-title", "lamp": "m72-beam-full", "low-bat": "m72-low-bat-jump",
                   "ghost": "m72-high-bats", "daylight": "m72-daylight"},
    "cloudbase": {"waiting": "m5-wait", "gorge": "m5-gorge", "valley": "m5-valley",
                  "eagle": "m5-eagle", "cloud": "m5-cloud-edge"},
}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} manual · The Deep Six</title>
<meta name="description" content="The instruction booklet for {title}, an Atari 2600 game in The Deep Six.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 16 16%27%3E%3Crect width=%2716%27 height=%2716%27 fill=%27%2308080c%27/%3E%3Ccircle cx=%278%27 cy=%278%27 r=%275%27 fill=%27none%27 stroke=%27%232424c8%27 stroke-width=%272%27/%3E%3Ccircle cx=%2713%27 cy=%278%27 r=%272%27 fill=%27%23fcfc54%27/%3E%3C/svg%3E">
<link rel="stylesheet" href="../assets/site.css">
</head>
<body>
<header class="bar"><div class="wrap">
  <a class="brand" href="../">The Deep Six</a>
  <nav>
    <a href="./#play">Play</a>
    <a href="manual.html" aria-current="page">Manual</a>
    <a href="./#download">Download</a>
  </nav>
</div></header>
<main class="manual">
{body}
</main>
</body>
</html>
"""


def manual_page(md_path, title):
    text = open(md_path, encoding="utf-8").read()
    text = re.sub(r"<!--.*?-->\n*", "", text, flags=re.S)        # notes for the author
    text = text.replace("manual/pictures/", "pictures/").replace("art/box-front.png", "pictures/box-front.jpg")
    body = markdown.markdown(text, extensions=["tables"], output_format="html")
    return PAGE.format(title=html.escape(title), body=body)


# The 4K way: its pictures, each a row of gate 6's approved frames.
WAY_PICTURES = {                # name: (game folder, its scenes, or (game folder, scene) pairs)
    "piton-cards": ("games/04-piton", ["m5-wait", "m5-end"]),
    "the-circle": (None, [("games/06-cloudbase", "m5-end"), ("games/01-soundings", "g-title")]),
}


def way_page():
    """docs/the-4k-way.md as hub/the-4k-way/index.html, and its pictures in
    docs/the-4k-way/, where GitHub shows them, and beside the page."""
    from PIL import Image
    docs = os.path.join(REPO, "docs", "the-4k-way")
    out = os.path.join(HUB, "the-4k-way")
    os.makedirs(docs, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    for name, (folder, scenes) in WAY_PICTURES.items():
        pairs = [(folder, sc) if isinstance(sc, str) else sc for sc in scenes]
        ims = [Image.open(os.path.join(REPO, f, "tools", "scenes", sc + ".png")).convert("RGB") for f, sc in pairs]
        ims = [im.resize((im.width * 3, im.height * 2), Image.NEAREST) for im in ims]
        gap = 12
        row = Image.new("RGB", (sum(im.width for im in ims) + gap * (len(ims) - 1), ims[0].height), (40, 40, 48))
        x = 0
        for im in ims:
            row.paste(im, (x, 0))
            x += im.width + gap
        row.save(os.path.join(docs, name + ".png"))
        shutil.copyfile(os.path.join(docs, name + ".png"), os.path.join(out, name + ".png"))
    text = open(os.path.join(REPO, "docs", "the-4k-way.md"), encoding="utf-8").read()
    text = text.replace("](the-4k-way/", "](")
    text = re.sub(r"(?<![(\[])(https://[^\s)]+?)([.,]?)(?=\s|$)", r"[\1](\1)\2", text)
    body = markdown.markdown(text, extensions=["tables"], output_format="html")
    page = PAGE.replace("{title} manual · The Deep Six", "The 4K way · The Deep Six")
    page = page.replace("The instruction booklet for {title}, an Atari 2600 game in The Deep Six.",
                        "How six Atari 2600 games each fit a title card and an ending that hands on to the next game in 4K.")
    page = re.sub(r"<nav>.*?</nav>", '<nav>\n    <a href="../#the-six">The six games</a>\n    <a href="./" aria-current="page">The 4K way</a>\n  </nav>', page, flags=re.S)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page.replace("{body}", body))
    print(f"the-4k-way: index.html, {len(WAY_PICTURES)} pictures")


def art(src, dst, width, trim=0.0):
    """A painting, at the size the pages show it, as a JPEG."""
    from PIL import Image
    im = Image.open(src).convert("RGB")
    im = im.crop((0, 0, im.width, round(im.height * (1 - trim))))
    im.thumbnail((width, width * 4), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, quality=86)


def main():
    way_page()
    art(os.path.join(REPO, "art", "series-key.png"), os.path.join(HUB, "assets", "art", "series-key.jpg"), 1600, trim=0.07)
    for site, (folder, rom, title) in GAMES.items():
        src = os.path.join(REPO, folder)
        out = os.path.join(HUB, site)
        os.makedirs(os.path.join(out, "pictures"), exist_ok=True)
        art(os.path.join(src, "art", "box-front.png"), os.path.join(out, "pictures", "box-front.jpg"), 900)
        n = 0
        if site in EARLY:
            from PIL import Image
            for name, scene in EARLY[site].items():
                im = Image.open(os.path.join(src, "tools", "scenes", scene + ".png")).convert("RGB")
                im.resize((im.width * 5, im.height * 3), Image.NEAREST).save(os.path.join(out, "pictures", name + ".png"))
                n += 1
        else:
            with open(os.path.join(out, "manual.html"), "w", encoding="utf-8") as f:
                f.write(manual_page(os.path.join(src, "MANUAL.md"), title))
            pics = os.path.join(src, "manual", "pictures")
            for name in sorted(os.listdir(pics)):
                if name.endswith(".png") and not name.startswith("._"):
                    shutil.copyfile(os.path.join(pics, name), os.path.join(out, "pictures", name))
                    n += 1
        rom_path = os.path.join(src, rom)
        if not os.path.exists(rom_path) or os.path.getsize(rom_path) != 4096:
            sys.exit(f"{rom_path}: build the game first, and it must be 4,096 bytes")
        shutil.copyfile(rom_path, os.path.join(out, os.path.basename(rom)))
        print(f"{site}: {'' if site in EARLY else 'manual.html, '}{n} pictures, {os.path.basename(rom)}")


if __name__ == "__main__":
    main()
