#!/usr/bin/env python3
"""The manual's pictures, drawn from the cartridge.

    python3 tools/manual_pictures.py manual/pictures

Each picture is one of gate 6's approved pictures in tools/scenes: a frame
the ROM drew in Gopher2600, one value per TIA pixel and line. They are
scaled 5 across and 3 down, which is near the shape a television gives a
2600 pixel. A picture in the manual is therefore a frame the cartridge
really drew, and gate 6 fails if the cartridge stops drawing it.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

SCREENS = {                     # manual name: gate 6 scene
    "title": "m5-title",
    "waiting": "m5-wait",
    "gorge": "m5-gorge",
    "rock": "m5-rock",
    "valley": "m5-valley",
    "eagle": "m5-eagle",
    "cloud": "m5-cloud-edge",
    "late": "m5-late",
    "end": "m5-end",
}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "manual", "pictures")
    os.makedirs(out, exist_ok=True)
    for name, scene in SCREENS.items():
        im = Image.open(os.path.join(HERE, "scenes", scene + ".png")).convert("RGB")
        w, h = im.size
        im.resize((w * 5, h * 3), Image.NEAREST).save(os.path.join(out, name + ".png"))
        print(f"{name}.png from {scene}.png")


if __name__ == "__main__":
    main()
