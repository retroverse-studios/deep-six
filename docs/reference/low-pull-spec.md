# Low Pull

**Retired on 2026-11-27 by decision 12.** The author judged skydiving done before, and the series now ends with a climb. Cloudbase, first called Updraft, was written from this spec and took its canopy flight and its wind. Nothing below is being built. It is kept as a record, with its old numbering and file names.

Deep Six No. 1. Working title: Terminal Velocity.

Jump at 12,500 feet. Tuck to fall faster. Open the canopy as late as you dare, then fly it onto a barge in the middle of the sea.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

A "low pull" is what skydivers call opening late. The label art has to explain that, because nobody else will know.

## 1. Why this one, and what to stay clear of

Skydiving is not new on the 2600. Sky Diver from 1979 has ripcord timing and a landing pad on one screen, in 2K. Parachute from 1983 has a multi-screen descent under canopy with things to dodge, in 4K. Drop & Shoot appeared in November 2026 and is a parachutist in a scrolling shaft.

None of them has a free-fall phase you can speed up, a pull you choose, and canopy flight after it. That three-part jump is this game.

Stay clear of Sky Diver's look: no plane crossing the top of a single screen, no pair of landing pads, no two-player race.

The claim is modest. This is the easiest of the six and the one with the most bytes to spare, so it should be the best presented. It is also the first cart in story order, so it sets the tone.

## 2. Play

### Goal

A game is three jumps. Each jump is graded one to four pips. The mark is the average, rounded down.

### Controls

| Input | In free fall | Under canopy |
|---|---|---|
| Left, right | Track sideways | Steer |
| Down | Tuck: fall faster, steer less | Nothing |
| Up | Spread: fall slower | Flare, in the last moment before landing |
| Fire | Pull the ripcord | Nothing |

### One jump

1. **Exit** at 12,500 feet. The altimeter runs in the status strip.
2. **Free fall.** The world scrolls up. Each band of sky holds one kind of thing. Spread, you fall at about 3 scanlines a frame. Tucked, about 5.
3. **The pull.** Fire opens the canopy. It takes about two seconds to open, and you keep falling through them. A pull from a tuck at 1,000 feet finishes opening near 650.
4. **Canopy flight.** You fall at under 1 scanline a frame. The wind pushes you. Its strength and direction change with altitude, and the clouds drift with it, so you can read the wind before you are in it.
5. **Landing.** The sea rises from the bottom of the screen with the barge on it. Land on the barge.

### What grades a jump

| Pip | For |
|---|---|
| 1 | Landing alive, anywhere, including in the sea |
| 2 | Landing on the barge |
| 3 | Pulling below 1,500 feet and landing on the barge |
| 4 | All of that and passing through three rings |

Hitting the sea or the barge with the canopy not fully open ends the jump with no pips.

### Things in the sky

One kind per band, drawn with player 1.

| Thing | Effect |
|---|---|
| Birds | A flock of two or three crossing. A hit sends you tumbling for a second with no control |
| Open canopy | Another jumper below you, rising fast in your view. A hit ends the jump |
| Aircraft | Crosses fast. A hit ends the jump |
| Balloon | Slow and large. A hit ends the jump |
| Ring | A smoke ring. Pass through it for the fourth pip |
| Cloud | Playfield, not a sprite. Harmless, and drawn in front of everything, so you and anything else inside it vanish |

### Game number and switch

Low Pull is the first cart, so nothing is carried in. The game number picks the programme.

| Game | Programme |
|---|---|
| 1 | Three clear-day jumps |
| 2 | Day, wind, wind |
| 3 | Day, dusk, wind at dusk |
| 4 | Dusk, night, night with wind |

At night the whole picture is dimmed through the colour mask and the barge shows a light. Left difficulty switch at A moves the low-pull line from 1,500 feet down to 1,000.

### Status strip

Three digits of altitude in hundreds of feet, a blank, the jump number, and the pips earned so far.

## 3. Screen

The play area is 90 line pairs. Bands are 12 pairs tall. Seven and a half are visible, so there are 8 band slots. The first pair of a band is its reposition pair.

The diver stays about a third of the way down. Tucking moves the diver a few pairs lower on the screen, as if the camera were lagging, which sells the speed.

## 4. Kernel plan

The scrolling Band kernel.

| Object | Use |
|---|---|
| Player 0 | The diver. Under canopy the sprite is twice as tall |
| Player 1 | The thing in each band, with `NUSIZ` copies for flocks |
| Playfield | Clouds, and the sea and barge at the end |
| Background | The sky |

### The sky

`COLUBK` is written once per band from a table indexed by altitude plus band number. As you fall the bands of colour slide up the screen: near-black at the top of the jump, deep blue, pale blue, then haze above the sea. Dusk and night programmes use the same table through a different mask.

### Clouds

A cloud is a playfield pattern for one band, chosen from four small patterns. `CTRLPF` puts the playfield in front of the players for that band. Alternate cloud bands switch between reflect and repeat mode so that two clouds in view do not look the same.

### Scroll speed

Fall speed is in 8.8 scanlines a frame. The whole part and the carry from the fraction go into the fine scroll. At 5 scanlines a frame a new band is needed about every five frames, so the generator must be one LFSR step and a table lookup.

## 5. World

One 16-bit LFSR step per new band. The altitude picks which of four tables of kinds the step indexes, so the mix changes on the way down: thin and empty at the top, birds lower, canopies and aircraft below 5,000 feet, and nothing but wind in the last 800.

Cloud layers sit at fixed altitudes per programme.

### The proof

`tools/prove_sky.py` walks all 65,535 bands for each programme and each fall speed and checks that a gap can always be reached.

- For each band it works out the stretch of the screen the thing sweeps while the diver is inside the band.
- The diver's reachable positions spread from one band to the next by the tracking speed times the time between them.
- The reachable set must never be empty.

Rings are checked the other way: at least four per jump must be reachable.

## 6. Game logic

| Value | Start | Notes |
|---|---|---|
| Spread speed | 3.0 scanlines a frame | Speed moves toward its target by 1/16 a frame |
| Tuck speed | 5.0 | |
| Tracking | 2.0 pixels a frame spread, 1.0 tucked | With drift |
| Opening time | 120 frames | Speed falls from current to 0.8 across it. About 350 feet are lost from a tuck |
| Canopy steering | 1.5 pixels a frame | |
| Wind | -0.5 to +0.5 pixels a frame | Set per 1,000 feet from a table |
| Feet per scanline | 1 | 12,500 feet is 12,500 scanlines, about 42 seconds tucked or 69 spread |

Altitude is kept as two BCD bytes of hundreds of feet plus a count of scanlines within the hundred, so the status strip needs no conversion.

The audible altimeter is part of the game. One beep at each 1,000 feet, two at 3,000, three at 2,000, and a steady tone below the low-pull line. A skydiver's real audible altimeter works in a similar way.

## 7. RAM map

| Group | Bytes | Contents |
|---|---|---|
| Series | 2 | `mark`, `variation` |
| Game | 8 | Frame counter, state, LFSR low and high, jump number, pips this game, rings this jump, opened-low flag |
| Altitude and speed | 5 | Altitude in hundreds as two BCD bytes, scanlines within the hundred, fall speed in 8.8 |
| Diver | 6 | x in 8.8, sideways speed, pose, canopy timer, tumble timer |
| Wind and scroll | 3 | Wind, fine scroll, scroll fraction |
| Bands | 32 | 8 slots of x, packed position, kind and direction, cloud pattern |
| Kernel scratch | 10 | Two sprite pointers, two graphics bytes, colour, three counters |
| Sound | 4 | Effect index and timer, altimeter state, wind pitch |
| Scratch | 3 | Shared temporaries |
| **Total** | **73** | |
| Stack | 6 | |
| **Free** | **49** | |

Text48's pointers overlap the kernel scratch and two temporaries.

## 8. ROM budget

| Part | Estimate | With 30 percent |
|---|---|---|
| Frame, reset, switches | 110 | 145 |
| Band kernel with sky and clouds | 360 | 470 |
| Text48, font, status | 190 | 250 |
| Generator and kind tables | 170 | 220 |
| Free-fall physics | 150 | 195 |
| Opening, canopy flight, wind | 150 | 195 |
| Collisions and outcomes | 130 | 170 |
| Landing, grading, jump loop, states, title, ending, mark | 320 | 415 |
| Sound | 200 | 260 |
| Sprites and logo | 150 | 195 |
| **Total** | **1,930** | **2,515** |
| **Free of 4,096** | **2,166** | **1,581** |

## 9. Sound

| Channel | Use |
|---|---|
| 0 | Altimeter beeps, ripcord, canopy crack, bird hit, ring, landing, splash |
| 1 | Wind noise. Pitch and volume follow fall speed. It drops to almost nothing when the canopy opens |

The moment the canopy opens and the wind noise stops is the best effect in the game and costs nothing.

## 10. Stretch list, in order

1. A 48-pixel title logo with the series ping.
2. A flare bonus: pull up in the last ten frames for a soft landing and a tidier pose.
3. Formation points for falling level with another jumper for a second.
4. A storm programme with lightning, done by flashing the background.
5. A swell that moves the barge a few pixels each way.

## 11. Milestones

| No. | What exists at the end | Gates |
|---|---|---|
| M1 | Scrolling Band kernel with sky, clouds, the diver, one thing per band | 1 to 6 |
| M2 | Generator, the sky proof, free-fall physics | 1 to 8 |
| M3 | Pull, opening, canopy flight, wind | 1 to 8 |
| M4 | Landing, grading, three-jump game, programmes, mark | 1 to 8 |
| M5 | Sound, title, ending, stretch items | 1 to 8 |
| M6 | Release candidate on hardware, manual drafted | 9, 10 |

## 12. Changed from the concept

| Concept said | Spec says | Why |
|---|---|---|
| Sky gradient on selected scanlines | One colour per band, from altitude | The band kernel already has a colour write per band |
| Clouds are playfield scrolled by the altitude counter | Clouds are playfield per band, drawn in front of sprites | The same scroll as everything else, and they hide things |
| Three birds cost one sprite | Kept | |
| Land on a ground target | Land on a barge at sea | The story needs you on the barge for game 2 |
| Ripcord too early and you drift off target | Kept, with wind you can read from the clouds | |
| Not mentioned | An audible altimeter and a three-jump game | The pull needs a clock you can hear |

## 13. Open questions for the author

1. Three jumps, or one long jump with lives?
2. Should a low pull be worth more the lower it is, or is one line at 2,000 feet enough?
3. Is the bird's tumble too gentle? It could end the jump like everything else.
4. Feet in this cart and fathoms in the next, or one unit?
