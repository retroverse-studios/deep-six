# Box art: Downclimb

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands
  and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting used on the box. The climber in a yellow suit
  and a full helmet with a dark visor, a rope in his hand, at the bottom of
  the shaft with a green glow behind him.
- `boxart-b.png`: a second painting, not used on the box. The climber seen
  from behind on the rope, in a yellow hood with an air tank. It could suit a
  back cover, though a hood is not the hero's look.

Rebuild the box front:

    python3 shared/tools/compose_box.py games/02-downclimb/art/boxart-a.png \
        games/02-downclimb/art/box-front.png --no 2 --title DOWNCLIMB \
        --tag "Go down for the shovel, then climb back out" --focus 0.7

## How the paintings were made

With a generative image model run on the author's own machine: limn, through
SwarmUI, with the SDXL model `juggernautXL_v9`, at 896 by 1152. The model
cannot spell, so the prompts ask for no lettering and all type is set
afterwards.

The first box, made on 2026-11-30, showed the climber's face through his
visor, and the series never shows it. The author noticed, and on 2026-12-01
the box was painted again (decision 58). Sixteen paintings were made from
four prompts, and any that showed any of the face were set aside: a profile,
a nose or an ear was enough. Asking for "face" in the negative prompt was not
enough on its own.

1. The climber from behind and above on the rope, seeds 3, 17, 29 and 43: a
   profile showed in all four.
2. A helmet with a mirrored visor, the same seeds: the model drew open
   helmets with the face in them.
3. Looking straight down the shaft at the top of his helmet, seeds 7, 21, 37
   and 59. Seed 37 is painting A. The others showed the face or were too
   small to read.
4. A full enclosed helmet with a gold mirrored visor, the same seeds. Seed 59
   is painting B.

Painting A:

    limn -m juggernautXL_v9 -s 896x1152 --seed 37 \
      --negative "text, letters, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, child, face, profile, nose, ear, eyes, mouth, beard, skin, portrait, open face helmet, hard hat, climbing up" \
      -o boxart-a.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: seen from directly above, looking straight down a deep narrow vertical rock shaft, a lone climber in a bright yellow suit descending a single rope far below us, we see only the top of his round yellow helmet, his shoulders and his back, his headlamp beam pointing down into the black depth, narrow ledges cut into brown rock walls, a tiny glowing beacon light at the very bottom, vertigo, rich saturated gouache and airbrush, 1980s pulp adventure illustration, no text"

Painting B is seed 59 with the same negative prompt and this prompt:

    "1981 vintage video game box art, dramatic airbrushed adventure painting: a climber in a bright yellow expedition suit wearing a full enclosed space helmet with an opaque gold mirrored visor, rappelling down a single rope on a sheer brown rock wall in a deep vertical shaft, the mirrored visor reflects the lamp light and nothing behind it can be seen, gloved hands on the rope, darkness below with a tiny glowing beacon far down, heroic angle, rich saturated gouache and airbrush, 1980s pulp adventure illustration, no text"

Painting A did not come out as asked: he stands at the bottom of the shaft
seen from in front, not from above. It was chosen because the helmet and the
dark visor hide the face completely, and they are the look the hero keeps
from now on.

The paintings are under CC BY-NC 4.0 with the manuals: `LICENSE-DOCS`.
