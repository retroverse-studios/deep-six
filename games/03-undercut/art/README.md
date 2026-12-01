# Box art: Undercut

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands
  and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting used on the box. The digger in yellow, seen
  from behind, with his shovel in a red-lit cave and a shaft of light ahead.
- `boxart-b.png`: a second painting, not used on the box. The digger with a
  dark visor driving his shovel into the ground. It could suit a back cover.

Rebuild the box front:

    python3 shared/tools/compose_box.py games/03-undercut/art/boxart-a.png \
        games/03-undercut/art/box-front.png --no 3 --title UNDERCUT \
        --tag "Dig a thousand rows down, under the weight of the world" --focus 0.5

## How the paintings were made

With a generative image model run on the author's own machine: limn, through
SwarmUI, with the SDXL model `juggernautXL_v9`, at 896 by 1152. The model
cannot spell, so the prompts ask for no lettering and all type is set
afterwards. Twelve were made from three prompts.

The first prompt asked for a cutaway of the earth with the digger, boulders
over his head, gems, a worm and a red glow below. Seeds 7, 19, 31 and 53
all gave a figure in a red canyon of rock, with no cutaway. Seed 7 is
painting A and seed 53 is painting B. Seed 31 showed his face, which the
series does not.

    limn -m juggernautXL_v9 -s 896x1152 --seed 7 \
      --negative "text, letters, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, child, cartoon mole, minecraft, blocks" \
      -o boxart-a.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: cutaway side view of the earth underground, a lone digger in a yellow jacket and helmet with a headlamp driving a shovel down into packed brown soil, a narrow tunnel twisting down behind him, huge round grey boulders balanced in the earth above his head, one boulder crashing down a tunnel, red rubies and a white diamond glinting in the soil, a pale pink worm boring through the dirt, layers of earth and dark slate rock, far below a faint red glow from a vast cavern, deep shadow, sense of the weight of the world overhead, rich saturated gouache and airbrush, 1980s pulp adventure illustration, no text"

The second asked for the earth in cross-section, like an ant farm. The word
"digger" gave yellow digging machines in concrete tunnels, seeds 5, 23, 41
and 67. The third asked for "an explorer" with a hand spade, seeds 7, 13, 29
and 53, and all four showed his face. None of those eight was kept.

Like Downclimb's, none of the paintings has the boulders, the gems or the
worm the prompts asked for. A was chosen for the figure in the series'
yellow, his back to us, and the glow ahead that could be the Hollow.

The paintings are under CC BY-NC 4.0 with the manuals: `LICENSE-DOCS`.
