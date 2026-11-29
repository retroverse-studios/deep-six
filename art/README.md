# Series art: The Deep Six

- `series-key.png`: the painting at the top of the series page. A yellow
  submersible in the dark under a shaft of light: the first game's descent.

Made the same way as the box paintings (see `games/04-piton/art/README.md`),
at 1344 by 768, seed 333. The model leaves a scribble like a signature in
the bottom corner, and `hub/build.py` trims it off.

    limn -m juggernautXL_v9 -s 1344x768 --seed 333 \
      --negative "text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, ship, boat, surface, sky" \
      -o series-key.png \
      "1981 vintage video game box art, epic airbrushed underwater painting: a tiny yellow deep sea submersible with a single searchlight descending into an immense black ocean trench between towering rock walls, glowing concentric rings of sonar light spreading downward through dark blue water, far below at the bottom of the abyss a mysterious golden red glow shines up from beneath the sea floor, immense scale, deep shadows, rich saturated gouache and airbrush, 1980s pulp science fiction adventure illustration"

Under CC BY-NC 4.0: `LICENSE-DOCS`.
