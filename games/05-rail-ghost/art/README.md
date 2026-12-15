# Box art: Rail Ghost

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands
  and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting used on the box. The rider in the cart, seen from behind, with the daylight far ahead.
- `boxart-s23.png`, `boxart-s47.png`: two more paintings from the same prompt,
  not used.

Rebuild the box front:

    python3 shared/tools/compose_box.py games/05-rail-ghost/art/boxart-a.png \
        games/05-rail-ghost/art/box-front.png --no 5 --title "RAIL GHOST" \
        --tag "One rail out of the dark" --focus 0.55 --trim 0.04

## How the paintings were made

The same way as Piton's (see `games/04-piton/art/README.md`): limn, through
SwarmUI, with the SDXL model `juggernautXL_v9`, at 896 by 1152, on the
author's own machine. Seeds 11, 23 and 47. Seed 11 is painting A. The hero's
face is never shown, so the prompt asks for the helmet's dark visor.

    limn -m juggernautXL_v9 -s 896x1152 --seed 11 \
      --negative "text, letters, words, numbers, typography, logo, watermark, signature, frame, border, photo, 3d render, anime" \
      -o boxart-a.png \
      "1981 vintage video game box art, dramatic airbrushed adventure painting: a lone rider in a yellow suit and a full yellow helmet with a dark visor, face hidden, crouched in a small iron mine cart racing along a narrow rail through a vast dark cave, a brass lantern throwing a cone of warm yellow light ahead onto the track, close behind in the dark a pale glowing blue ghostly mine cart with no rider, bats flitting at the edge of the light, jagged rock teeth along the cave roof, a black chasm under the rail, far ahead a tiny square of white daylight at the end of the tunnel, heroic low angle, rich saturated gouache and airbrush, 1980s pulp adventure illustration"

The paintings are under CC BY-NC 4.0: `LICENSE-DOCS`.
