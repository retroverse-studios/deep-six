# Box art: Piton

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands
  and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting used on the box. The climber on the rope.
- `boxart-b.png`: a second painting, not used on the box. The cavern from far
  off, with the pit's glow. It could suit a back cover.

Rebuild the box front:

    python3 shared/tools/compose_box.py games/04-piton/art/boxart-a.png \
        games/04-piton/art/box-front.png --no 4 --title PITON \
        --tag "One rope over the centre of the world" --focus 0.5

## How the paintings were made

With a generative image model run on the author's own machine: limn, through
SwarmUI, with the SDXL model `juggernautXL_v9`, at 896 by 1152. The model
cannot spell, so the prompts ask for no lettering and all type is set
afterwards. Three were made, seeds 11, 23 and 47. Seed 23 is painting A and
seed 11 is painting B.

    limn -m juggernautXL_v9 -s 896x1152 --seed 23 \
      --negative "text, letters, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime" \
      -o boxart-a.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: a lone climber in a yellow expedition suit swinging on a long rope across a vast bottomless cavern, a steel piton hammered into the grey rock ceiling above, crumbling brown rock falling, a giant pale bat swooping, far below a deep red glow from the centre of the earth, blue mist in the cavern, a glowing white crystal relic hanging in the dark, heroic low angle, painted montage, rich saturated gouache and airbrush, 1980s pulp adventure illustration, no text"

The paintings are under CC BY-NC 4.0 with the manuals: `LICENSE-DOCS`.
