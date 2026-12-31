# Rail Ghost

Deep Six No. 5.

A mine cart that will not stop, one rail through a cave, and a lantern that is running down. Jump the pits, duck where the roof dips, dodge the bats. Behind you comes the ghost, a pale cart that closes in as your light fails.

This spec says what the game is as built, on 2026-12-12. It was rewritten then, because the game had changed a long way from the first spec. Section 11 says how it got here and why. The first spec, with three lanes and a ghost of your last run, is in the git history at commit `f998c4c`. Where this spec and the code disagree, read decisions 71, 72 and 74 in `docs/decisions.md`, then fix whichever is wrong.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 1. Why this one, and what to stay clear of

No mine-cart game, and no game that dims its picture as a light runs down, was found on the 2600. Single-lane runners exist in 4K. Haunted House and H.E.R.O. have darkness.

Stay clear of Keystone Kapers in look: no department store, no escalators, no thief.

The claims to earn: a light you can watch run out, a track you can play by ear, and a chaser you can see coming.

## 2. Play

### Goal

Ride out. The line is 400 segments long and ends in daylight at the mine's mouth. A run that gets there with a heart left ends with the canopy, folded beside the rail: the relic that starts Cloudbase.

### Controls

| Input | Action |
|---|---|
| Up | Jump |
| Down | Duck |
| Left, right | Nudge the cart back and forward |
| Fire | Start a run |
| SELECT | Pick the game, 1 to 3 |
| RESET | Start again |

The cart never stops, and the track runs under it at a speed set by distance alone: 1.5 pixels a frame at the start, rising every 16 segments to 3.5 at segment 208.

The nudge moves the cart in a window of 64 pixels. Let go and it drifts back to its rest place, 32 pixels in, the middle of the window. Forward shows less of what is coming. Back is nearer the ghost.

### What is on the track

The track is made of segments 32 pixels long.

| Thing | What to do |
|---|---|
| Pit, or double pit | Jump |
| Dip, the roof hanging to head height | Duck |
| Low bat, violet | Jump |
| High bat, green, alone or two or three together | Duck |
| Flame, at jump height | Jump into it for fuel |

A pit can be on the screen with a dip, a bat or a flame. In the first 64 segments things come 5 apart. After that a pit and a thing in the air may come 3, then 2, then 1 segment apart, and high bats come in company. A dip is at least 2 segments after a pit and a bat at least 4, so the cart can land first.

Bats fly at the cart. They fly at half speed for the first 128 segments, so the first ones can be learned.

### The lantern

The lamp on the cart's front starts full and burns out in about 21 seconds. Its beam is a cone with its point at the lamp, opening out toward the end of the light. As the fuel falls the beam gets shorter and goes from yellow through orange to red. A flame adds a third of a full lamp.

Bats and pits show only inside the light, so with the lamp low they are seen late. Dips are rock and always show. Flames shine and always show.

A spare wick relights a dead lamp at once, to a fifth of full. Games 1 to 3 have 3, 1 and 0 wicks.

Every hazard sounds a warning on channel 0: a pit or a dip one segment ahead, a bat two segments ahead with a squeak twice, lower for a low bat and higher for a high one. A player can ride by ear with the lamp out. The left difficulty switch at A silences the warning for a plain pit.

### The ghost

A pale blue cart follows behind. It is always on the screen: faint, one frame in four, while it is far back, and on every other frame when it is near. While the lamp is under half full it closes in, faster the lower the lamp. Above half it drops back.

If it reaches the cart it costs a heart. The run goes on with the cart at its rest place and the ghost 128 pixels behind. Nudging back into it counts too.

### Hearts

A run has three, shown as three small squares on the strip. A pit, a dip, a bat or the ghost costs one. The track flashes, then the run goes on from where the cart fell, with the next 5 segments clear. A crash on the track also lets the ghost 64 pixels nearer, though never nearer than 16 behind. The last heart lost ends the run.

### Daylight

Over the last eight segments the light rises to full whatever the lamp says. At the mouth the rock turns the Hollow's grey.

### The three games

| Game | Fuel kept | Bats kept | Bat speed | Wicks | Seed |
|---|---|---|---|---|---|
| 1, easy | 4 eighths | 1 quarter | 1 | 3 | `$F14C` |
| 2, normal | 3 eighths | 3 quarters | 1 | 1 | `$D260` |
| 3, hard | 2 eighths | 4 quarters | 2 | 0 | `$1A04` |

Each game is one fixed line, made from its seed as the cart rides it, so a player can learn it.

### The title

The family card, `shared/title.inc` (decisions 60 and 61): RAIL GHOST, the rider on the cart and the lantern Piton hands on, with the rolling rainbow. It shows while a game waits, for the first 128 of every 256 frames. The rest of the time the waiting screen shows the cave and the game's number. After a run that rides out with a heart left, the card shows in the same turns with the canopy and the words TO THE SKY, the way into Cloudbase (decision 87).

### The strip

While a game waits, its number. From the start of a run, a bar in the lamp's yellow that fills from the left and is full at the mouth, with the hearts under it.

## 3. Screen

| Lines | What |
|---|---|
| 40 to 48 | Black |
| 49 to 91 | Rock, dark grey, with a line of cracks every eighth line |
| 92 to 103 | The roof's teeth, three rows of four lines, moving with the track |
| 104 to 157 | The tunnel and the track, 27 pairs of lines |
| 158 to 185 | The ground under the rail, solid rock |
| 186 to 197 | Its underside's teeth, pointing down |
| 198 to 219 | The cavern, dark |
| 220 to 231 | The strip |

The rock is dark grey, `$02`, underground and lighter at the mouth. The cart is player 0 at x 32 plus the nudge. The ghost is player 0 on the frames it is drawn.

## 4. Kernel

- **The band.** The old lane kernel, run once for the tunnel and the track. `PFBody` draws a line of teeth, cracks or bar from four bytes of RAM.
- **Player 1 twice.** Above the rail it is the thing in the air: a dip, a bat or a flame. On the pair just above the rail it is moved to the pit's place, its collision latches are saved in `hitU` and cleared, and from there down it is the pit. Every picture in the air is blank on that pair.
- **Pits are black sprites** over the rail, so they scroll smoothly.
- **Light is a mask.** The lamp's lit blocks are playfield masks in `litM`. What is outside them is ANDed to black. Dips and flames are not masked.
- **The beam** is drawn with the playfield on the second line of each tunnel row, from tables in `src/beam.inc` that `tools/make_tables.py` writes.

## 5. World

The line is made as the cart rides it, from a 16-bit LFSR and each game's seed. Three bits a segment pick plain, pit, dip, bat or flame, before the rules thin them: each game keeps a share of the flame and bat rolls, a bit of the high byte makes a pit double and another makes a bat high. Plain rail runs to segment 7. Pits and flames come from 8, dips from 16, bats and double pits from 24. The screen holds two slots, one for the air and one for the pit, and the generator fills them under the spacing rules of section 2.

There is no table of rooms. The whole line costs no ROM beyond the generator.

### The proof

Gate 7, `tools/prove_track.py`, on the Python model. For each game it finds a way through to daylight ahead of the ghost, and proves that from every place the cart can be, at every pixel of the nudge, something survives the next eight segments. With `--walk` it checks the LFSR's whole period, 65,535 segments at top speed. `tools/ride_route.py` rides each way through again with every pit jump early and late. `tools/by_ear.py` rides with the lamp forced out, acting only on the warnings, and must reach daylight in every game.

## 6. Game logic

States: WAIT before a run, PLAY, CRASH while the track flashes, OVER after. A crash with a heart left goes back to PLAY. All of the rules are in `src/game.inc`, ported from `tools/railghost_model.py`, and gate 8 runs the two side by side every frame.

The numbers the author tunes are all in `src/tune.inc`, with what each does. Change them there and run `make`, which proves the lines again.

## 7. RAM and ROM

RAM 109 of 128, with 8 for the stack. ROM 5 bytes free of 4,064 on 2026-12-12. `LEDGER.md` has the figures after every build and where the bytes go. The map is at the top of `src/main.asm`.

## 8. Sound

| Channel | Use |
|---|---|
| 0 | The warnings |
| 1 | Not used yet |

Still to come if room allows: the rail's click once a segment, whose tempo would be the speed, and sounds for a jump, a landing, a flame, a crash and daylight.

## 9. Still to do

1. Find at least 27 bytes, for the 32 a release keeps free.
2. The mark. Its byte is kept and never set.
3. Channel 1's sounds, if room allows.
4. M7: the manual, the hub page and the box. The manual and the page carry the AI paragraph and link `AI-USE.md`.
5. Gate 9 on a real console, and gate 10, signed by the author.

## 10. Milestones

| No. | What it built | Decision |
|---|---|---|
| M1 | The lane kernel | 64 |
| M2 | The track's model and its proof | 65 |
| M3 | A run can be played; the nudge | 66, 67 |
| M3b | The slipped track | 68 |
| M4 | One lamp whose fuel is its reach; the warnings | 69 |
| | The ring of three rails, fuel to jump for | 70 |
| | One track, bats, the beam, the chasing ghost | 71 |
| | The roof, the cone, the bar, two things at once | 72 |
| M6, most of it | The ground, hearts, the ghost that comes back, the card, the canopy | 74 |
| M7 | Release candidate, manual, page, box | to come |

## 11. How it got here

The first spec had three rail lanes stacked one above another, junctions taken with fire, and a ghost of your own last run riding beside you to race. It was built that way up to decision 70, and the author played it at each step.

| First spec | Now | Why | Decision |
|---|---|---|---|
| Three lanes, junctions, a ring | One rail | The route was hard to read in play, the ROM was short, and one tall tunnel gives the beam room | 71 |
| The ghost of your last run, which cannot hurt you | A ghost that chases, closing in as the lamp fails | The replay ghost was one more thing to follow on a busy screen. A chaser ties the ghost to the lamp, and gives the name its threat | 71 |
| Gems and lanterns to collect | Flames at jump height, taken only by a jump | Fuel became a choice with a risk | 69, 70 |
| A beam to duck, as a slab | The roof dips to head height | The cave narrows; nothing stands on the track | 72 |
| Lanes drawn at the lamp's level | A beam that opens out from the lamp and shrinks as fuel falls | So the player sees the light going | 71, 72 |
| A count of segments | A bar that fills | Distance read at a glance | 72 |
| One life | Three hearts, going on from the fall | One life ended runs too soon to learn the line | 74 |
| The cart at the left | The cart mid-screen | Room to see the ghost behind | 74 |
| Four games | Three: easy, normal and hard | Made while finding room for the card | 74 |

### The replay ghost, kept for later

The author liked the replay ghost as a way to learn a line: you race the run you just made and see where it went wrong. On one rail with a chaser behind, a second cart was too much to read. If there is ever a version of the series with more to learn in each game, a replay ghost is the first idea to bring back, perhaps as a practice mode with no chaser. His view, 2026-12-12: a ghost ahead of you would show what each choice led to, with time to choose differently, though players tend to remember on their own ("duck there next time"). Keep the idea; the chaser stays for now.
