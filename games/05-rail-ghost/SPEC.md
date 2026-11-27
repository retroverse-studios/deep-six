# Rail Ghost

Deep Six No. 5. The working title was kept.

A mine cart that will not stop, three rail lanes stacked one above another, and a lantern that is running down. Jump the gaps, duck the beams, take the junctions. Beside you rolls the ghost of your last run, taking the turns you took, until the place where you died.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 1. Why this one, and what to stay clear of

No mine-cart game, no three-lane runner with junctions, and no game that dims its picture as a light runs down was found on the 2600. Single-lane runners exist in 4K. Keystone Kapers has stacked floors. Haunted House and H.E.R.O. have darkness.

No 2600 game with a replay ghost was found either. Nobody searched for that specifically, so check before saying it in public.

Stay clear of Keystone Kapers in look: no department store, no escalators, no thief.

The claim to earn: lighting by lane, a track you can play by the sound of the rails, and a ghost in 19 bytes of RAM.

## 2. Play

### Goal

Ride out. The line is 400 segments long and ends in daylight at the mine mouth. Distance is the score.

### Controls

| Input | Action |
|---|---|
| Up | Jump |
| Down | Duck |
| Fire | Take the next junction |
| Left, right | Nothing |

The cart never stops and never changes speed by your hand. Three actions, each for one kind of obstacle. It plays like a rhythm game.

### The track

The track is made of segments 32 pixels long. In each lane, each segment is one of these.

| Segment | What to do |
|---|---|
| Plain rail | Nothing |
| Gap | Jump |
| Beam | Duck |
| Junction up or down | Press fire as you reach it to change lane, or ride past |
| Lantern | Ride through it for light |
| Gem | Ride through it for the mark |
| Barricade | The lane ends. You must have left it at the junction before |

A barricade is always preceded by a junction in the same lane, and that junction's far end is always clear for a segment.

### The lantern

Light has five levels, 4 to 0. It drops one level about every eight seconds. A lantern pickup adds two.

Your lane is drawn at the lantern's level. The lane next to it is one level darker. The lane two away is two levels darker. At level 0 your own lane is black except for the cart.

You are never blind in the ear. Every obstacle sounds a warning one segment before it arrives: a high blip for a gap, a low one for a beam, a double for a junction, a buzz for a barricade. The rail joints click once per segment, which gives the beat.

### Daylight

Over the last eight segments every lane's light rises to full, whatever the lantern says. The last four segments are plain rail. You have rationed light for the whole ride, and the finish is the first time you see all three lanes at once.

### The ghost

The cartridge remembers your last run for as long as the console stays on. It stores which lane you were in at every junction, and how far you got.

On the next run a second cart rolls beside you. It is at the same distance as you at every moment, because speed depends on distance alone. So it is level with you, in whichever lane you were in last time. It flickers. When it reaches the place you died, it stops and you leave it behind.

It cannot hurt you. Passing the place it stops is worth a pip. If your last run reached daylight, the ghost rides the whole line, and riding out beside it is worth the same pip.

### Lives and the mark

One life. A run ends at the first gap, beam or barricade you get wrong.

The mark: one pip for 100 segments. One more for reaching daylight. One more for passing your ghost, or for riding out beside it. One more for five gems.

The lantern always starts full. The game number is the number of spare wicks. A wick relights a dead lantern to level 2, once. Left difficulty switch at A removes the warning sound for plain gaps.

### Status strip

Four digits of distance in segments, then the lantern level as pips.

## 3. Screen

| Lines | Use |
|---|---|
| 12 | Status strip |
| 6 | Rock above |
| 168 | Three lanes of 56 lines |
| 6 | Rock below |

Each lane, top to bottom:

| Line pairs | Contents |
|---|---|
| 1 | Reposition pair for this lane's object |
| 5 | Beam height |
| 12 | Cart height |
| 2 | The rail |
| 8 | Sleepers and rock under the rail |

## 4. Kernel plan

The Band kernel with three fixed bands.

| Object | Use |
|---|---|
| Player 0 | The cart, in one lane. Blank in the other two |
| Player 1 | The object in each lane. Shared with the ghost |
| Playfield | The rails and the rock |
| Missiles and ball | Sparks and the lantern's glow, if bytes allow |

### Gaps are black sprites

The rail is a playfield line that never moves. Scrolling the playfield sideways on this machine moves in 4-pixel jumps and looks rough. So a gap is player 1, four times wide and coloured the same as the background, drawn over the rail. Players sit in front of the playfield, so the rail vanishes behind it. The gap then scrolls one pixel at a time for the cost of moving a sprite.

Beams, junction ramps, lanterns, gems and barricades are also player 1, in their own colours. Each lane holds one object at a time. `NUSIZ` copies make a double gap.

### Light is a mask

Every colour written in a lane is ANDed with that lane's mask first. Five masks give five levels.

| Level | Mask | Result |
|---|---|---|
| 4 | `$FF` | Full |
| 3 | `$F7` | Top brightness bit off |
| 2 | `$F3` | Two bits off |
| 1 | `$F1` | Hue only, darkest |
| 0 | `$00` | Black |

An AND can only darken, so the fade is safe for any colour. It has four distinct steps only for colours with all three brightness bits set, a low nibble of `$E`. The rails and every hazard use those. Background rock can be dimmer and will reach black sooner. The three masks are worked out once a frame and loaded in each lane's reposition pair.

A gap must stay the same colour as the background at every light level. The background is black, so it is.

### The ghost on screen

The ghost uses player 1 in its lane on alternate frames. If that lane has an object, the two take turns. If not, the ghost still shows on alternate frames only, which is what makes it look like a ghost.

## 5. World

One 16-bit LFSR step per segment gives three 3-bit segment codes, one per lane, with fixed rules applied afterwards.

- A lane with an object still on screen gets plain rail.
- A gap or beam is never followed by another within two segments in the same lane at top speed.
- A barricade is only issued two segments after a junction in that lane.
- A junction's destination lane gets plain rail for the segment the cart arrives on.

The seed is fixed per game number, so the track is the same every run. That is what makes the ghost possible, and what makes the track learnable.

Speed is a function of distance: it rises a step every 16 segments, from 1.5 to 3.5 pixels a frame.

The line ends at segment 400. A clean run takes 70 to 80 seconds, depending on how the speed steps are set.

### The proof

`tools/prove_track.py` walks all 65,535 segments. For every lane the cart could be in, at every speed, it checks that at least one sequence of actions survives the next eight segments, with the cart's jump length and duck time taken from the game's own tables.

It also reports the most junctions any run of 400 segments can pass, for each game number. The ghost holds 64. If a line needs more, shorten the line or give the ghost more bytes.

## 6. Game logic

| Value | Start | Notes |
|---|---|---|
| Speed | 1.5 to 3.5 pixels a frame | By distance |
| Jump | 24 frames at the lowest speed | Scaled so a jump always clears one gap and never two |
| Duck | Held while the stick is down | |
| Lane change | 12 frames | The cart slides along the ramp |
| Lantern drain | One level per 480 frames | |

### Keeping the ghost through RESET

RESET must not clear the ghost. The reset routine clears every byte except the 19 that hold it. Random RAM at power-on must not be taken for a ghost, so one of the 19 is a check value made from the other 18. If the check fails, there is no ghost.

| Bytes | Contents |
|---|---|
| 16 | Lane at each of 64 junctions, two bits each |
| 2 | Distance at which the run ended |
| 1 | Check value |

During a run the game writes a fresh record into the same 16 bytes behind the point it has read, two bits at a time, so one buffer is both the old ghost and the new one. The distance and the check value are written when the run ends, and a RESET in mid-run counts as the end of the run.

A run that passes 64 junctions stops recording, and its ghost rides on in its last lane.

Random RAM at power-on passes a one-byte check one time in 256. A second check byte removes that if it matters.

## 7. RAM map

| Group | Bytes | Contents |
|---|---|---|
| Series | 2 | `mark`, `variation` |
| Game | 12 | Frame counter, state, LFSR low and high, distance low and high, speed, position within the segment, lantern level, lantern timer, spare wicks, gems |
| Cart | 4 | Lane, height offset, action timer, pose |
| Lanes | 12 | 3 slots of x, packed position, kind and copies, colour mask |
| Ghost | 21 | The 19 above, plus a junction counter and the ghost's current lane |
| Kernel scratch | 10 | Two sprite pointers, two graphics bytes, counters |
| Sound | 5 | Effect index and timer, warning queue, pattern step, click timer |
| Scratch | 3 | Shared temporaries |
| **Total** | **69** | |
| Stack | 6 | |
| **Free** | **53** | |

## 8. ROM budget

| Part | Estimate | With 30 percent |
|---|---|---|
| Frame, switches, the reset that spares the ghost | 130 | 170 |
| Lane kernel | 340 | 440 |
| Text48, font, status | 190 | 250 |
| Track generator and rules | 200 | 260 |
| Cart: jump, duck, lane change | 180 | 235 |
| Lane objects: spawn, scroll, collide | 200 | 260 |
| Lantern and masks | 80 | 105 |
| Ghost: record, replay, draw | 130 | 170 |
| States, score, the finish and its daylight, title, ending, mark | 300 | 390 |
| Sound | 220 | 285 |
| Sprites | 80 | 105 |
| **Total** | **2,050** | **2,670** |
| **Free of 4,096** | **2,046** | **1,426** |

## 9. Sound

| Channel | Use |
|---|---|
| 0 | Warnings, jump, landing, lantern, gem, crash |
| 1 | The rail click once a segment, and a bass pattern locked to it |

The tempo of the click is the speed of the cart. Nothing else in the game needs to tell the player they are going faster.

Test for the claim in section 1. The harness plays a run with the lantern forced to level 0, acting only on the warning sounds. It must survive 100 segments.

## 10. Stretch list, in order

1. The ghost. The game is complete without it, so build it after the runner works, but it is first on this list because the title depends on it.
2. Sparks from the wheels on landing, drawn with a missile.
3. A slow parallax of the rock under each rail.
4. A fourth warning for a lantern, so that light can be found in the dark.
5. Two ghosts: the last run and the best run.

## 11. Milestones

| No. | What exists at the end | Gates |
|---|---|---|
| M1 | Lane kernel with rails, the cart, one object per lane, black-sprite gaps | 1 to 6 |
| M2 | Generator, rules, the track proof | 1 to 7 |
| M3 | Jump, duck, junctions, collisions, speed | 1 to 8 |
| M4 | Lantern, masks, warnings, the play-by-ear test | 1 to 8 |
| M5 | The ghost, the reset that spares it | 1 to 8 |
| M6 | States, the finish, mark, sound, title, ending | 1 to 8 |
| M7 | Release candidate on hardware, manual drafted | 9, 10 |

## 12. Changed from the concept

| Concept said | Spec says | Why |
|---|---|---|
| Two bits per segment | Three bits per lane per segment | Lanterns, gems and barricades need codes |
| Switch lanes at junctions | Fire takes a junction. Up and down are jump and duck | Down cannot mean both duck and go down a lane |
| One AND for global lighting | One AND per lane, with a palette rule | Three masks cost three bytes and give light that falls off with distance |
| Beams and gaps are sprites and missiles | Everything is player 1, and a gap is a black one | One mechanism, and smooth scrolling |
| The title is not explained | The ghost is your last run | The name needed a reason |
| A track with no end | 400 segments, ending in daylight | The series is one trip, and this cart has to come out of the mine |

## 13. Open questions for the author

1. One life, or three?
2. Should the ghost be the last run or the best run, if there is only room for one?
3. Is "fire takes the junction" clear enough without a tutorial, or does the manual carry it?
4. Should running the lantern out end the run, or only blind you?
5. Is 400 segments the right length? A clean run is 70 to 80 seconds.
