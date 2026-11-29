# Box art: Soundings

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands
  and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting used on the box. The submarine going down
  between the walls of the trench.
- `boxart-b.png`: a second painting, not used on the box. The trench from
  the bottom, with a shaft of light from the surface. It could suit a back
  cover.

Rebuild the box front:

    python3 shared/tools/compose_box.py games/01-soundings/art/boxart-a.png \
        games/01-soundings/art/box-front.png --no 1 --title SOUNDINGS \
        --tag "Dive a trench you can only see by sound" --focus 0.5

## How the paintings were made

With a generative image model run on the author's own machine: limn, through
SwarmUI, with the SDXL model `juggernautXL_v9`, at 896 by 1152. The model
cannot spell, so the prompts ask for no lettering and all type is set
afterwards.

A first prompt that also asked for jellyfish, a vent and a hatch gave three
paintings of jellyfish with no submarine in them. They were not kept. The
second prompt, below, put the submarine first. Four were made, seeds 11, 23,
47 and 61. Seed 23 is painting A and seed 61 is painting B.

    limn -m juggernautXL_v9 -s 896x1152 --seed 23 \
      --negative "jellyfish, text, letters, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime" \
      -o boxart-a.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: a small yellow deep sea submarine with a round glass porthole and a bright headlamp diving straight down a narrow black ocean trench between towering jagged rock walls, concentric rings of pale blue sonar light spreading across the rock, a rusted spiked naval mine on a chain in the foreground, a long green eel in the shadows, deep blue water fading to black below, heroic angle looking down the trench, rich saturated gouache and airbrush, 1980s pulp adventure illustration, no text"

The painting has no mine, eel or sonar ring in it, though the prompt asked.
It was chosen for the submarine and the trench.

The paintings are under CC BY-NC 4.0 with the manuals: `LICENSE-DOCS`.
