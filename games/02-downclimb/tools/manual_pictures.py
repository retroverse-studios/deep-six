#!/usr/bin/env python3
"""The manual's pictures, drawn from the cartridge.

    python3 tools/manual_pictures.py manual/pictures

Screens. Each is one of gate 6's approved pictures in tools/scenes: a frame
the ROM drew in Gopher2600, one value per TIA pixel and line. They are
scaled 5 across and 3 down, which is near the shape a television gives a
2600 pixel. A picture in the manual is therefore a frame the cartridge
really drew, and gate 6 fails if the cartridge stops drawing it.

The map. cave/map.png, made by tools/cave_pictures.py on the model the way
gate 7 searches it. Gate 8 compares the model's screens with the ROM's on
every frame, so the map is the cartridge's cave.
"""
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

SCREENS = {                     # manual name: gate 6 scene
    "title": "g-start",
    "things": "g-things",
    "rope": "g-rope",
    "rotten": "g-rotten",
    "shovel": "g-shovel",
    "over": "g-over",
}


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, scene in SCREENS.items():
        im = Image.open(os.path.join(HERE, "scenes", scene + ".png")).convert("RGB")
        w, h = im.size
        im.resize((w * 5, h * 3), Image.NEAREST).save(os.path.join(out, name + ".png"))
    shutil.copyfile(os.path.join(HERE, "..", "cave", "map.png"), os.path.join(out, "map.png"))
    print(f"manual pictures: {len(SCREENS)} screens and the map in {out}")


if __name__ == "__main__":
    main()
