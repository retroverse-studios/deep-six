# Box art: Cloudbase

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands
  and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting used on the box. The pilot under the red wing, rising out of the gorge.
- `boxart-s23.png`, `boxart-s47.png`: two more paintings from the same prompt,
  not used.

Rebuild the box front:

    python3 shared/tools/compose_box.py games/06-cloudbase/art/boxart-a.png \
        games/06-cloudbase/art/box-front.png --no 6 --title "CLOUDBASE" \
        --tag "Find the air you cannot see" --focus 0.4 --trim 0.04

## How the paintings were made

The same way as Piton's (see `games/04-piton/art/README.md`): limn, through
SwarmUI, with the SDXL model `juggernautXL_v9`, at 896 by 1152, on the
author's own machine. Seeds 11, 23 and 47. Seed 11 is painting A. The hero's
face is never shown, so the prompt asks for the helmet's dark visor.

    limn -m juggernautXL_v9 -s 896x1152 --seed 11 \
      --negative "text, letters, words, numbers, typography, logo, watermark, signature, frame, border, photo, 3d render, anime" \
      -o boxart-a.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: a small figure in a yellow suit and a full yellow helmet with a dark visor, face hidden, hanging under a red paraglider canopy, soaring up out of a deep rocky gorge into a vast bright blue sky, a dark mine entrance in the gorge wall far below, black birds circling in rising air beside the wing, a dark eagle diving, towering white cumulus clouds overhead with the sun behind them, the edges of the sky turning red with evening, from high above the clouds a thin line hangs down with a small lead weight on its end, sense of height and freedom, rich saturated gouache and airbrush, 1980s pulp adventure illustration"

The paintings are under CC BY-NC 4.0: `LICENSE-DOCS`.
