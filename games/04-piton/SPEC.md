# Piton

Deep Six No. 4. Working title: Tether. The pilot, built first.

A cavern with no ground to jump from and no jump button. Fire a piton into the roof, swing on the rope, and let go at the right moment. 255 chambers come from one byte.

The world runs sideways and nothing scrolls. Each chamber is one screen. Swing off the left or right edge and the next chamber replaces it. You can fall inside a chamber, but the world itself never goes down.

In the story the Hollow is a ring of chambers around the centre of the world. The roof is the outside and the pit is the middle. That is why this world goes round and has no deeper level.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 1. Why this one, and what to stay clear of

No grapple game with real momentum was found on the 2600 at any ROM size. The nearest is Spider-Man from 1982, which fires a web line but does not swing as a pendulum. Pitfall! has a scripted vine and the 255-room trick this game borrows.

Piton must not look or play like either. No jungle, no vines, no building to climb, no logs or crocodiles. It is a cave, a climber and a rope.

The claim to earn: a pendulum the player can pump and reel, drawn at any angle, with momentum that survives a change of room, and every room proved crossable both ways.

## 2. Play

### Goal

Somewhere round the Hollow the echo comes in from the far side of the world. Reach that chamber before the clock runs out.

On entering any chamber you hear the series ping. The higher its pitch, the closer you are. The Hollow is a ring of 255 chambers, so the echo can be reached in either direction, and the ping is how you learn which way is shorter. If you came in heading the shorter way, the ping is answered: a second, louder note follows the first. Heading the longer way you hear one note and no answer. (Decision 27.)

### Controls

| Input | On the ground | Standing, tied on | In the air | On the rope |
|---|---|---|---|---|
| Left, right | Walk | Walk, paying out rope | Aim the throw | Pump the swing |
| Up | Nothing | Climb: lifts you off the floor | Nothing | Climb (reel in) |
| Down | Nothing | Nothing | Nothing | Slide down (pay out) |
| Fire | Throw the piton straight up | Let go of the rope | Throw the piton | Let go |

Fire alone throws the piton straight up, on the floor and in the air. In the air the stick aims it: fire with left or right throws at 45 degrees that way. So the piton goes where the stick points. (Decision 29.) From the floor it is always straight up, because a 45-degree throw from the floor ran out of rope before it reached rock in every room. (Decision 28.)

A throw in the air holds best while you are high. With the hands in the top half of the cave an aimed throw holds in 92 to 100 percent of tries and a straight-up one in 85 to 94. Near the floor they hold in 5 and 21. You keep falling while the piton flies, and the rope is 64 pairs long. Throw again straight after letting go.

With no run on, fire starts one, as RESET does. A run that ends makes a sound, and fire is ignored until that sound has finished, so a press already on its way cannot start the next run. RESET starts a run at any time. SELECT steps the game number and waits. (Decision 28.)

The game calls reeling *climbing*, because that is what up on a rope means to anyone holding a stick.

### Rules

- You can walk. You cannot jump. A gap in the floor can only be crossed on the rope.
- The piton holds in solid rock, which is the upper two rows of the roof. The lower two rows are rotten. A piton that hits rotten rock breaks a piece off, the piece falls, and the piton carries on upward.
- Where the roof has a chimney, there is nothing for the piton to hit. It flies off the top and comes back.
- A piton that holds while you stand leaves you standing, tied on. Walk and the rope pays out, up to its full length, and then it holds you back. Climb and you lift off the floor and hang. Walk off a ledge and you swing.
- On the rope you are a pendulum. Left and right add a little push. Climbing makes you swing faster, the way a skater's spin speeds up. Sliding down slows you. Climb as you pass the bottom and slide down at the ends, as you would pump a playground swing, and the swing grows. That is the skill to master: on its own it builds a swing more slowly than left and right, but with them it is the quickest way.
- Swing down onto floor and you stand, still tied on. Only fire lets go of the rope.
- Let go and you fly with the speed and direction you had. You can throw again in mid-air.
- Leave a chamber by either side. The rope lets go at the edge, and you arrive in the next chamber with the speed you left with.
- Land on floor and you are walking, however far you fell. Miss the floor and you lose a life. Until decision 28 a landing faster than 4.0 pairs a frame cost a life. Nothing on the screen showed that speed coming, so the author dropped the rule.
- Every chamber has a 16-pixel ledge at each side. You always have somewhere to stand when you arrive on foot.

### Hazards and objects

| Thing | Drawn with | Effect |
|---|---|---|
| Bat | Player 1 | Flies back and forth at one height, a pixel a frame. Knocks you off the rope if it touches you there. It does not trouble a climber who is walking or falling. Not lethal by itself. It is tested at the start of each frame on the rope, so it never knocks on the frame a piton holds (decision 28) |
| Drip | Missile 1 | A drop of grit from the top of the screen, at one place in the room, every two seconds. Costs a life |
| Falling rock | Missile 1 | The piece your piton broke off rotten rock, falling from where it broke. Costs a life |
| Relic | Player 1 | 32 in the Hollow. Touch to collect |
| The rail end | Player 1 | In the echo's chamber, hanging from a hole in the roof over a void. Touch it to finish |

A chamber has a bat or a relic, never both, because they share a sprite. A relic's chamber and the echo's are quiet: no bat and no drip. The drip and the falling rock are one thing, a block falling a pair a frame, and one is in flight at a time. It costs a life within 3 pixels of the hands across, from hands to feet. (Decision 26.)

### Lives, clock and the mark

Three lives. Losing one puts you back on the ledge you entered by.

| Game | Clock |
|---|---|
| 1 | 6:00 |
| 2 | 7:00 |
| 3 | 8:00 |
| 4 | 9:00 |

The game number sets the clock. The left difficulty switch sets how far away the echo is: 32 chambers at B, 64 at A.

The mark: one pip for reaching the echo. One more for two minutes or more left on the clock. One more for six or more relics. One more for losing no lives.

### Status strip

Six characters: two digits of relics, a blank, then minutes and two digits of seconds. Between lives, the lives show as pips in place of the relics. Waiting for fire or RESET, the strip is the same with the clock to come, which is how SELECT shows the game: 6:00 to 9:00. After a run it shows the mark as pips. (Decision 26.)

**The end of a run.** When a run ends, by the rail end, the clock or the last life, the picture stops where it is and the cave's blue turns grey. The strip shows the mark. Fire or RESET starts the next run and the blue comes back. There is no separate ending screen and no title screen: the first chamber, waiting, is the title. (Decision 30.) Since decision 60 it takes turns, every 128 frames, with the series' title card: the name between rainbow stripes, and the climber with the piton Undercut hands on. Since decision 87, after a run that reached the echo, the grey cave takes turns every 64 frames with the card again, showing the lantern and the words THE RAILS, the way into Rail Ghost.

## 3. Screen

Positions are in pixels across, 0 to 159, and in line pairs down the play area, 0 to 88. One line pair is two scanlines.

Since M1 the play area is 89 pairs, not 90, and the status strip is at the bottom of the screen. Line 40 is a black set-up line and line 219 a black clean-up line. Decision 20.

| Zone | Line pairs | Contents |
|---|---|---|
| Roof | 0 to 15 | Four rows of rock, four pairs each. Rows 0 and 1 solid grey, rows 2 and 3 rotten brown |
| Cave | 16 to 75 | Open air, with the background colour darkening in bands |
| Floor | 76 to 83 | One row of floor with gaps |
| Pit | 84 to 88 | A band of lava or water, colour cycling |

The climber is 8 pixels wide and 10 pairs tall. Standing, the top of the sprite is at pair 66.

One pixel is treated as one line pair. A line pair is really a fifth wider than a pixel is tall, so swings are a little flatter on screen than a true circle. That is accepted.

## 4. Kernel plan

The Cave kernel from the engine spec. Two-line, with `HMOVE` on every line A.

| Object | Use |
|---|---|
| Player 0 | Climber |
| Player 1 | Bat, relic or echo |
| Ball | Rope |
| Missile 0 | Piton in flight |
| Missile 1 | Drip or falling rock |
| Playfield | Roof and floor, mirrored or repeated |

As built in M1, in `src/kernel.inc` and `src/kernel2.inc`, which have the cycle plan line by line:

- **Every line** strobes `HMOVE` at cycle 3, so the black bar down the left edge is even. Strobing it on line A only, as first planned, would have left a comb.
- **Line A** writes the playfield in horizontal blank, where the zone has one, and steps the rope: `HMBL` gets the whole or the whole-plus-one value by the accumulator's carry. In the cave it also works out whether the ball is on, and looks up the creature.
- **Line B** stores GRP1, then sets both missiles with `cpy` and `php`, with the stack pointer parked at ENAM1, then the background colour, all by cycle 25. `HMCLR` stops the next `HMOVE` moving the ball again. Then it looks up the climber for the next pair.
- **Vertical delay** on player 0 and the ball means their stores show from the next GRP1 store. So every object changes at the start of line B, and the stores in between can come at any cycle.
- **The rope** is stepped on every pair from the top of the screen and only switched on between its two points. The ball starts where the rope's line crosses pair 0, which may be off screen, because positions wrap. `src/rope.inc` has the arithmetic.
- **Each zone has its own loop**, and the two halves of the kernel each start a page, so that no loop's branch crosses one.
- **The climber and creature** are drawn with a mask: `lda (gfx),y` then `and (mask),y`, from one shared mask table of 188 bytes.

The creature is drawn in the cave zone only.

### The rope

Each frame, vertical blank works out a line from a top point to a bottom point. On the rope, top is the anchor and bottom is the climber's hands. While the piton flies, top is the piton.

1. `dy` is bottom minus top, in pairs. `dx` is the horizontal distance and a direction.
2. Slope is `dx * 256 / dy`, a 16-bit by 8-bit division. The high byte is whole pixels per pair, 0 to 7. The low byte is the fraction.
3. Two HM values are stored: one for the whole part, one for the whole part plus one.
4. The ball is positioned at the top point. The kernel leaves `HMBL` at zero until the top pair, steps it each pair until the bottom pair, then turns the ball off.
5. Ball width is 1 pixel for slopes under 1, 2 pixels under 2, 4 under 4, and 8 above, so the rope never breaks into dots.

Swing angle is limited to 56 angle units either side of straight down, about 79 degrees, which keeps the slope under 8 pixels per pair for the rope lengths allowed.

### Rooms without a table

The roof and floor live in 15 bytes of RAM, built when a room is entered. The roof is a random walk: a second LFSR (taps $E1), seeded from the room byte XOR $5A, gives each of 20 columns a height one more, one less or the same as its neighbour, clamped to 0 to 4. Height 0 is a chimney, and the column after a chimney is always 1, so chimneys are one column wide. Twenty columns fill half the screen, and the other half is its mirror. (Decision 24: the copied half the concept allowed needs a CTRLPF write the kernel has no time for, and wide chimneys made 13 crossings impossible.)

A room is built in a frame of its own, about 1,500 cycles of overscan. Crossing a side wraps x at once and marks the change, and the next frame builds the room and does nothing else.

Because the roof is in RAM, breaking rotten rock is one bit cleared.

## 5. World

`roomSeed` is the 8-bit LFSR from the shared library. Step it forward to go right and backward to go left. `roomIndex` counts 0 to 254 beside it so the game knows the distance to the echo.

| Bits of `roomSeed` | Meaning |
|---|---|
| 0 | Free (it was mirror or copy: decision 24) |
| 1 to 2 | Floor between the 16-pixel ledges: solid, a pit 48 pixels wide, a pit 96 wide, or nothing (128) |
| 3 to 4 | Bit 3: a drip, at x = (room byte AND $7C) + 16. Bit 4: a bat. Neither in a relic's chamber or the echo's |
| 5 to 7 | A relic chamber when these are `101`. The other five bits then number the relic |

The roof walk is seeded from the whole byte. A new game starts in room $BA: a narrow pit, bare rock over the ledge's edge, rotten humps to break (decision 24).

Neighbouring LFSR values share seven bits, shifted by one. Runs of similar rooms will appear, as they do in Pitfall!. The proof decides whether any run is unfair.

### The proof

`tools/prove_rooms.py` proves, for each of the 255 rooms and for both directions, that a climber standing on the entry ledge can reach the far edge alive. It searches input sequences over the Python physics model with a breadth-first search over coarsely bucketed states.

If a room fails, change the generator, not the room. For example, force a solid row 0 above any no-floor room. Then run all 255 again.

The tool writes the winning input script for every room. The harness replays a sample of them on the ROM as part of gate 8.

Built in M4 as a best-first search over the moves a player makes (walk, throw, climb, walk off a ledge, pump, pump and climb, let go past an angle, throw again in the air, straight up or with the stick held ahead), with states remembered coarsely. All 510 crossings are found in under half a minute.

## 6. Physics

The Python model in `tools/piton_model.py` owns the physics. Write it first, tune it there, then port it. The ROM must match it frame for frame. The numbers below are starting values.

All positions and speeds are 8.8 fixed point. Angles are in units of 256 to the full turn, zero is straight down, positive is to the right.

| Constant | Start value | Meaning |
|---|---|---|
| `G` | `$002C` | Gravity in pairs per frame squared, used for falling and swinging alike |
| `WALK` | 1.0 | Pixels per frame |
| `HOOK` | 3.0 | Piton speed, per axis |
| `PUMP` | `$0004` | Added to angular speed per frame while the stick is held |
| `L` range | 12 to 64 | Rope length in pairs. 64 so a straight-up throw from the floor reaches the solid rock (decision 22) |

**On the rope.** State is the anchor, the length `L`, the angle and the angular speed.

- Angular speed moves toward straight down by `KTab[L] * |sin(angle)| >> 7` each frame, where `KTab[L]` is `1794 / L`, stored for every fourth length. With these numbers a 40-pair rope swings once in about 105 frames. This and the two rules below work on sizes and put the sign back, so left and right are exact mirrors and every product is 8 bits by 8 (decision 26).
- Angle gains angular speed.
- Position is the anchor plus `L * sin` across and `L * cos` down.
- Reeling changes `L` by one pair every second frame and scales angular speed by one sixteenth the other way.
- Standing tied on, `L` is the distance to the anchor: the larger of the two offsets plus three eighths of the smaller, which is within 7 percent. Lifting off, walking off a ledge or being swung there sets the angle from a 33-byte arctangent table, indexed by `32 * |dx| / dy`, and turns walking speed into angular speed as a throw does.
- Hitting the roof reverses and halves the angular speed.

That is three multiplies a frame. The sine comes from a 33-byte quarter-wave table.

**Letting go.** Speed along the arc is `3 L w / 128`, which is within 5 percent of `L w / 40.74`. It is kept in sixteenths of a pair a frame: `m = 3 L (|w| >> 3) >> 8`. Across is `m cos >> 3`, down is `m |sin| >> 3`, with the signs of `w` and the angle put back. You turn to face the way you fly. (Decisions 23 and 26.)

**Throwing.** Fire throws straight up. In the air, left or right held with fire throws at 45 degrees that way, and both held at once is straight up. A throw needs a new press, and after RESET or power-on fire counts as already held, so it has to be let go first. (Decision 27.) The piton moves 3 pixels and 3 pairs a frame. The model reads the room's playfield bytes, as the kernel draws them, rather than the collision latch, so the ROM and the model see the same rock. It gives up off a side, out of the top, or when the rope it would need is longer than 64 pairs. On solid rock the anchor is the rock's underside. The rope is as long as the distance from the hands to the anchor: the larger offset plus three eighths of the smaller. Standing, you stay standing, tied on. In the air, you are put on the rope at the angle you hang, from the arctangent table, with your sideways speed as angular speed: `m = min(|vx| >> 2, 255) * KTab[L]`, `w = (m >> 4) + (m >> 5)`, with the sign of `vx`. The swing starts the frame after the piton holds. (Decision 23.)

**Speed limit.** Angular speed is held to 7 units a frame at the start of each frame on the rope, so every product stays in range. Only climbing hard on a fast swing reaches it.

**The roof.** Going up in the air, hands that enter rock, or leave the top of the screen, stop under that row of rock.

**Sides, in M3.** M3's test room leads back into itself: out of one side, in at the other, with the speed you had. On the rope, the frame the hands pass the side they are off the screen, and the rope lets go the next frame; M4 builds the next chamber in that frame. A death stands you up again on the left ledge 64 frames later, until M5 brings lives.

**In the air.** Gravity adds to downward speed. Sideways speed does not change.

**Energy.** The model must report total energy over a long free swing. It should neither grow nor drain by more than a few percent a minute. A swing that slowly winds itself up is the classic fixed-point bug.

## 7. RAM map

| Group | Bytes | Contents |
|---|---|---|
| Series | 2 | `mark`, `variation` |
| Game | 12 | Frame counter, state, `roomSeed`, `roomIndex`, lives, relic count, 4 bytes of relic bits, lost-a-life flag, echo distance |
| Clock | 3 | Minutes, seconds, frames |
| Climber | 10 | Mode, facing, x and y, speed across and down, all 8.8 |
| Rope physics | 7 | Anchor x and y, `L`, angle, angular speed |
| Piton | 3 | x, y, direction |
| Rope drawing | 6 | Top pair, bottom pair, accumulator, slope fraction, two HM values |
| Creature and drip | 5 | x, y and type for player 1. x and y for missile 1 |
| Roof and floor | 15 | 12 bytes of roof, 3 of floor |
| Kernel scratch | 7 | Two sprite pointers, two graphics bytes, a row counter |
| Sound | 3 | Effect index, effect timer, pattern step. As built: 2, a count for each channel |
| Scratch | 4 | Shared temporaries |
| **Total** | **77** | |
| Stack | 6 | |
| **Free** | **45** | |

Text48's 12 pointer bytes overlap the kernel scratch, the rope drawing bytes and one temporary, none of which are live during the status strip.

## 8. ROM budget

Estimates. The right-hand column adds 30 percent, because first estimates of 6502 code run low.

| Part | Estimate | With margin |
|---|---|---|
| Frame, reset, switches | 110 | 145 |
| Cave kernel | 300 | 390 |
| Text48, font, status | 190 | 250 |
| Room build, roof walk, floor | 160 | 210 |
| Walking, falling, landing, standing tied on | 210 | 275 |
| Swing, reel, release | 220 | 285 |
| Multiply, divide, sine, arctangent, `KTab` | 145 | 190 |
| Piton throw and attach | 110 | 145 |
| Bat, drip, falling rock | 150 | 195 |
| States, clock, lives, relics, title, ending | 250 | 325 |
| Compass ping and mark | 55 | 70 |
| Sound driver and data | 180 | 235 |
| Sprites and logo | 100 | 130 |
| **Total** | **2,180** | **2,845** |
| **Free of 4,096** | **1,916** | **1,251** |

Piton has room. That is another reason it goes first. Spend the room on the stretch list in order, and stop when 32 bytes are left.

**Measured after decision 30.** 26 bytes are free. Aiming the throw with the stick gave back 4 and the grey cave 10: the cave's blue is now worked out from the line number, and its 12-byte table is gone.

**Measured after decision 28.** 12 bytes were free. Dropping the hard landing gave back 12 and moving the bat's test into the rope step 9. The floor throw took 2, starting on fire 8 and the sound for a lost run 7.

**Measured at M6 (decision 27).** 8 bytes were free. The room ends at $FFE0 and not at the vectors: gate 1 lets nothing read the 26 bytes from $FFE0 to $FFF9, where bankswitched cartridges keep their switches. So a 4K game has 4,064 bytes to use, and every free figure before M6 was 26 too high.

**Measured at M3 (decision 23).** The physics, with its four tables, takes about 1,700 bytes, against the 895 estimated above for walking, swinging, throwing and the arithmetic. The rope's set-up is 304. 577 bytes are free for M4 to M6. The estimates above for those come to 900, or 1,165 with margin. ROM is now the game's tightest resource: see decision 23 for the plan.

## 9. Sound

As built in M6 (decision 27). It takes 107 bytes and 2 bytes of RAM, against the 235 bytes and 3 of RAM this spec first allowed.

**The driver.** Each channel has a count that runs down by one a frame. The count's low four bits are the volume. So a count of 15 is one note that fades in a quarter of a second, and a count of 31 is the same note twice. There are no tables.

**Channel 0** plays one byte at a time. The byte's low four bits go to the tone register and its low five to the pitch register, which is why each sound is a single number. A new sound cuts off the old one.

| Sound | When | Byte | What it is |
|---|---|---|---|
| Throw | The piton leaves your hands | $08 | A short hiss |
| Piton holds | It bites solid rock | $04 | A high clean note, 3,144 Hz |
| Rock broken | It breaks rotten rock | $18 | A lower hiss |
| Landing | You land on floor and live | $06 | A thump, 145 Hz |
| Life lost | Any death | $07 | A low buzz, twice |
| Relic | You touch a relic | $14 | A clean note, 748 Hz, twice |
| The echo reached | You touch the rail end | $0C | A clean note, 403 Hz, twice |
| The run lost | The last life has gone, or the clock has run out | $07 | The life-lost buzz again, twice. After the last life it follows the death's own buzz by a second |

The last two also guard the fire button. Fire starts a run only while channel 0 is silent, so each keeps fire off for half a second after the run ends. (Decision 28.)

**The rope's creak** fills channel 0 whenever nothing else is sounding and you are on the rope. Its speed number is the swing's angular speed divided by 128, from 0 to 14. At 0 it is silent. Above that, it gets louder and higher as the swing gets faster, so it swells at the bottom of each swing and dies away at the turn. That tells the player when to let go. The tone is 1, a rasp, from 140 Hz at the slowest to 1,048 Hz at the speed limit. A normal swing peaks between 160 and 190 Hz.

**Channel 1 is the ping.** It sounds when a room is built, which covers power-on, SELECT, RESET and every room you enter. The tone is 12, a clean note. The pitch register gets the distance to the echo divided by 4, by the shorter way round. A game at B starts at 582 Hz and one at A at 308 Hz. The last four rooms ping at 5,240 Hz. The pitch steps once every four rooms, so the answer is what tells you the side: two notes if you came in heading the shorter way, one if not.

Not built, for want of room: a sound for letting go, and the slow drip pattern between pings.

## 10. Stretch list, in order

1. Two walking frames and separate poses for swinging and falling. The walking frames are in, since M3 (43 bytes); the poses are not.
2. A 48-pixel title logo and the series ping on the title screen. The ping is in: it sounds at power-on, when the first room is built. The logo did not fit with 26 bytes free after decision 30. Decision 60 freed room and added the series' title card instead: the name between rainbow stripes.
3. A second creature that drops from the roof when you swing under it.
4. Rising-air chambers, where falling is slower and one long glide can cross the room.
5. Tinted chambers every 32 rooms, so the player can tell how far round the ring they are.

## 11. Milestones

Each ends with the report described in the verification spec.

| No. | What exists at the end | Gates |
|---|---|---|
| M0 | `shared/` skeleton, ported harness, a 262-line frame with a status strip showing six digits | 1 to 5 |
| M1 | Cave kernel showing a fixed roof and floor, the climber, and a rope between any two test points | 1 to 6 |
| M2 | The Python model: walk, fall, throw, swing, reel, let go. Energy report. Trajectory plots for the author | none, author review |
| M3 | The model's physics in the ROM, in one test room | 1 to 6, 8 |
| M4 | Room generation, room changes with momentum carried, the room proof | 1 to 8 |
| M5 | Hazards, relics, clock, lives, compass, states, mark | 1 to 8 |
| M6 | Sound, title, ending, stretch items | 1 to 8 |
| M7 | Release candidate on hardware, manual drafted | 9, 10 |

M1 has its own test. Sweep the rope's top point across the roof and its bottom point across the cave. In every position the ball's last pair must touch the climber's hands to within one pixel.

M2 goes to the author before any swing code is written in assembly. If the swing is not fun in the model, it will not be fun in the cartridge.

## 12. Changed from the concept

| Concept said | Spec says | Why |
|---|---|---|
| A 16 to 32 byte sine table drives the swing | A 33-byte table, a multiply and a divide | The rope needs a slope from any point to any point, and that takes a division |
| Room bits pick the ceiling type from a table | The roof is a random walk in RAM | 255 different roofs for about 40 bytes of code, and rock can break |
| Crumbly rock will not hold the hook | Rotten rock is the lower two roof rows, by colour | The playfield has one colour per line, so "which row" is the only free way to mark it |
| Side-scrolling | Flip-screen | The concept's own table said flip-screen. Momentum carries across the flip |
| Not mentioned | A ping compass and a clock | The 255 rooms need a reason to be crossed |

## 13. Open questions for the author

1. Is the clock right, or should the Hollow be untimed with the mark based on relics and lives?
2. Should a bat cost a life?
3. Does the echo's chamber need its own look, or is a void with a rail end hanging over it enough?
4. Settled by decision 22: keep both. Climbing at the right moments is the skill, left and right the easy way in.
5. Sound, after listening in Stella. Each of these is one number in the model:
   - Is the creak loud enough to swing by, and is a rasp the right tone for a rope?
   - Does the answered ping tell you the side clearly, or does it give too much away?
   - Is the last four rooms' ping, at 5,240 Hz, too shrill?
   - Do the hiss, the note, the thump and the buzz read as a throw, a hold, a landing and a death?
6. After decision 28:
   - Is half a second long enough to keep a stray press of fire from starting the next run, above all at the rail end? A longer hold costs 2 or 3 bytes.
   - A rock your own piton breaks falls on you in just under a second if you stand still. The author kept it deadly. Does the first room teach that fairly?
   - The clock allows 11 seconds a room in game 1. The proof's own crossings of a room with no floor take 9. Is that too tight for a new player?
