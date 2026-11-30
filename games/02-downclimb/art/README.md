# Box art: Downclimb

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands
  and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting used on the box. The climber in yellow on a
  rope against the rock of the shaft, his lamp behind him.
- `boxart-b.png`: a second painting, not used on the box. The climber
  standing in the shaft with a coil of rope and a lamp hanging beside him.
  It could suit a back cover.

Rebuild the box front:

    python3 shared/tools/compose_box.py games/02-downclimb/art/boxart-a.png \
        games/02-downclimb/art/box-front.png --no 2 --title DOWNCLIMB \
        --tag "Go down for the shovel, then climb back out" --focus 0.45

## How the paintings were made

With a generative image model run on the author's own machine: limn, through
SwarmUI, with the SDXL model `juggernautXL_v9`, at 896 by 1152. The model
cannot spell, so the prompts ask for no lettering and all type is set
afterwards.

The first prompt asked for a climber going down a rope into a shaft, with
ledges, a ladder, bats and a light at the bottom beside a shovel. All four,
seeds 11, 23, 47 and 61, showed a man standing on the ground in a cave.
Seed 11 is painting B:

    limn -m juggernautXL_v9 -s 896x1152 --seed 11 \
      --negative "text, letters, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, jungle, vines, helicopter" \
      -o boxart-b.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: a lone explorer in a yellow jacket with a headlamp climbing down a rope into a deep narrow vertical rock shaft, rough ledges cut into the brown rock walls, an old wooden ladder against one wall, a few bats in the dark, far below at the bottom a small glowing beacon light beside an old shovel stuck in the ground, looking down the shaft from above, warm lamplight and deep shadow, rich saturated gouache and airbrush, 1980s pulp adventure illustration, no text"

The second prompt put him on the rope halfway down. Its words "a small
figure" gave three paintings of a child. Seeds 5, 19, 33 and 71 were made,
and seed 19 is painting A:

    limn -m juggernautXL_v9 -s 896x1152 --seed 19 \
      --negative "text, letters, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, jungle, vines, helicopter, standing on ground, lantern" \
      -o boxart-a.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: a small figure in a yellow jacket and helmet with a headlamp hanging from a single rope halfway down a sheer vertical rock shaft, seen from high above looking straight down, the narrow shaft drops away into darkness, narrow ledges cut into the walls on either side, an old wooden ladder on one ledge, two bats flying past, far below at the very bottom a tiny glowing light, warm headlamp light on brown rock, deep black depth, vertigo, rich saturated gouache and airbrush, 1980s pulp adventure illustration, no text"

Neither painting has the ledges, the ladder, the bats or the shovel, though
both prompts asked. A was chosen for the climber on the rope against the
rock, in the figure's yellow.

The paintings are under CC BY-NC 4.0 with the manuals: `LICENSE-DOCS`.
