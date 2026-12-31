# Cloudbase

Deep Six No. 6. Working title: Updraft.

You hang under a canopy with no engine. Everywhere the air is sinking, except in a few narrow columns where it rises. You cannot see them. You find them by the sound of a variometer and the tilt of your own wing, and you climb 8,100 feet out of a gorge and through the cloud.

Cloudbase is the height where rising air turns into cloud. A glider pilot's climb usually stops there. In this game it is at 6,800 feet, and you keep going.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

This spec was written from the Low Pull spec, which is kept in `docs/reference/low-pull-spec.md`. Section 12 lists what was kept and what changed.

## 0. Revised before building

The handoff brief gives each later spec one pass before its game starts, to fold in what the games before it taught. This is that pass, made on 2026-12-08 (decision 73). Where a section below disagrees with this one, this one is right. The author accepted all of it the same day.

**Plan for a full cartridge.**

- A game has 4,064 bytes, not 4,096 (decision 27).
- All five games used 1.8 to 2.0 times their spec's estimate, before the 30 percent margin.

| Game | Spec's estimate | Used | Times |
|---|---|---|---|
| Soundings | 1,980 | 3,648 | 1.8 |
| Downclimb | 1,965 | 3,862 | 2.0 |
| Undercut | 2,122 | 3,825 | 1.8 |
| Piton | 2,180 | 4,061 | 1.9 |
| Rail Ghost | 2,050 | 4,056 | 2.0 |

- Section 8's 2,050 comes to 3,700 to 4,100 at those rates, before the family title card with its two figures, about 180 bytes, and the ending with the sounding lead and the answered ping. Take section 10's stretch list as not fitting. Its first item is done another way: the family card opens every cart.
- The claim is protected: the variometer and the fly-by-ear test go in before anything else that is optional, and their bytes are kept for them from M1.
- RAM came out 6 to 30 bytes over each map, and the stack used 8 to 12. Section 7 leaves 39 free, which covers that.

**Play it before it is built.** Every design change in Rail Ghost came from the author playing a build: the beam, the bats' speed, the hearts, the ghost always in view. Plots did not show any of it. So M2 is the model flown in a window on the Mac, from the keyboard, with the variometer sounding, drawn from the same Python the cartridge must match. The question for that review stays the one in section 11: is turning back and forth through a column you cannot see fun, or only fiddly. The model stays the source of truth, and the window only shows it.

**Section 13's questions, answered as proposals.**

1. **The wing always moves**, as section 2 says, and the brake is slow enough to turn tightly inside a core. If the window shows that is fiddly, widen the cores before letting the wing hover.
2. **Daylight is the only meter, with no lives.** A miss already costs only time: you sink back into the column below and climb again. Rail Ghost's hearts answered a different problem, a crash that sent you back to the start, and nothing here does.
3. **Birds are harmless.** Only the eagle collapses the wing. Rough air did too, until it was cut on 2026-12-31 (decision 86).
4. **Above the cloud is the sounding lead** (decision 57): a weight on a line, let down through the cloud. You come out on top beside it, take the line, and pull. The ping sounds, and it is answered. Who is sounding stays open, for the book.
5. **Feet here and fathoms in Soundings.** Each cart measures its own world the way people there would.

**Three games, not four.** Rail Ghost went to three, easy, normal and hard, and saved bytes. Daylight 7:00, 5:30 and 4:00.

**Cloud floors in game 1** (the author, 2026-12-13), swapped for wider air on 2026-12-31 (decision 86): above the gorge, game 1's columns are a third wider, and with the left difficulty at A as well the two cancel. `WIDE_GAMES` in `tune.inc`. What follows is how the floors worked. In the easy game a cloud cap, once reached, is a floor: the wing cannot sink below the base of the next column, 5 bands under the cap, and skims there until it finds lift. A mistake costs time, not the climb. `FLOOR_GAMES` in `tune.inc`.

**The trip.**

- The first screen is Rail Ghost's last: the mine mouth in the gorge wall, in daylight, and the canopy laid out on the ledge in Rail Ghost's red, `$46`. The pilot stands up into it at the start of a run.
- The wing is that red all the way up. The figure under it is the series' yellow, `$1C`.
- The title card is the family's, with the figure and the sounding lead on its top band.
- The last screen is the top of the cloud: the lead hanging through it, the line pulled, the ping and its answer. The lead is Cloudbase's relic, which hands the circle back to Soundings.

**What the author liked, kept for this one.**

- Progress as a bar that fills, in place of a number counting. The strip shows the daylight as a bar emptying. A height bar above it was cut on 2026-12-31 to make room for the title card: the sky's colour and the cloud show the height (decision 85). The three digits of feet stay in the manual and on the ending screen.
- Pressure you can see. The sky reddened as the day went, from the first minute. Dusk was cut on 2026-12-31 (decision 86): the daylight bar and the tick in the last quarter say the day is ending, and each layer keeps one sky colour.
- A gentle start. The gorge teaches, and its lift is wide and strong enough that the first climb cannot be missed.

**The screen.**

- The status strip at the bottom, as in all five games.
- HMOVE on every line, for an even bar down the left edge.
- A sweep for the kernel from M1: random states drawn by Gopher2600 and checked pixel by pixel against the RAM (decision 35).
- Gate 8 from M4, with players that make the costly frames meet: a collapse on a band change, a full slot refill while turning.

**Decision 13's rules.** The gorge teaches each rule alone. A press a few frames early still counts for the turn. The sky's colour follows height. Nothing flickers: birds are copies of one player, and the eagle replaces them in its band.

## 1. Why this one, and what to stay clear of

Low Pull, the skydiving game this one replaces, had two older games ahead of it. Sky Diver did ripcord timing in 1979 and Parachute did a canopy descent in 1983. The author's own reaction was that it felt done.

A search on 2026-11-27 found no 2600 game, at any ROM size, in which an unpowered flyer gains height only from rising air. The nearest things found:

| Title | Year | Size | How close |
|---|---|---|---|
| Ewok Adventure | 1983, unreleased | 8K | A hang glider. Patches of forest boost your height, and its designer called them thermals. The stick still climbs and dives whenever you like |
| Sky Patrol | Unreleased | Not found | A balloon. The burner sets height and the wind steers |
| Blinky Goes Up | 2013 | 4K | A platform game whose screen only scrolls up |
| Sheep It Up! | Homebrew | 4K | Climb by grabbing straps |
| Spider-Man | 1982 | 4K, from a search extract | Climb a scrolling building |
| Amoeba Jump | 2018 | 4K | Endless upward jumping |

So climbing in 4K is not new, and neither is a glider. Lift you have to find is.

The search could not open AtariAge's forums, its store catalogue or MobyGames. Read "not found" as "not found in what we could read".

Stay clear of Ewok Adventure in look: no forest, no creatures on the ground, nothing to drop or shoot. Stay clear of Sky Diver and Parachute: no aircraft, no landing pad.

The claim to earn: a climb you can fly by ear, through 176 bands of air that are the same every time and scroll both ways, in 4,096 bytes.

## 2. Play

### Goal

Climb from the mine mouth to the top of the cloud before the sun goes down.

### Controls

| Input | Action |
|---|---|
| Left, right | Turn to fly that way. The wing never stops |
| Up | Brake. Fly slower and sink less |
| Down | Speed bar. Fly faster and sink more |
| Fire, held | Big ears. Fold the wingtips, sink fast, and the wing cannot collapse |

Paraglider pilots use all four of these, under the same names.

### Rules

- You are always sinking through the air around you. In still air that takes you down.
- A column of rising air is a thermal. Inside one, the air rises faster than you sink, so you climb. The lift is strongest in the core and fades toward the edge.
- Just outside the edge the air sinks harder than anywhere else.
- The wing always flies forward. To stay in a column you turn back through it, again and again. A turn costs a little extra sink.
- Wind pushes you sideways and leans every column downwind. The wind changes with height. A column never leans across the screen's edge: before it reaches the edge it bends back (decision 79).
- No column goes all the way up. Each one weakens near its top, and the next one starts lower down and somewhere else. You leave one column and glide across sinking air to the next. Leave too low, or dawdle, and you arrive under its base and sink.
- If you miss, nothing kills you. The column you left is still below you. Sink back into it and climb again. You have lost daylight.
- Above the gorge the screen wraps. Fly off one side and you come in on the other.

### How you find lift

You never see the air. You get three kinds of evidence.

- **The variometer.** It beeps while you climb, faster as the climb gets stronger. It is silent in still air. It drones while you sink.
- **The wing.** When one wingtip is in stronger lift than the other, that tip rises. The high tip points at the core.
- **Birds.** They circle in the cores. Where there are birds, you can read a column from several bands below it.

### The five layers

| Layer | Height above the mine | What changes |
|---|---|---|
| The gorge | 0 to 2,200 feet | Rock on both sides. The wind hits the walls and rises, so lift is strongest close to the rock. Touch the rock and you crash |
| The valley air | 2,200 to 3,700 | Open sky. Birds mark every column. Light wind |
| The blue | 3,700 to 5,200 | A bird in one band of four, so that a player who loses the column can find it again. Wisps behind the wing show the climb. Mostly the variometer and the wing. More wind |
| The eagles | 5,200 to 6,800 | Birds again. Some columns have an eagle, and it does not share. Cores are narrow and strong, with rough edges |
| The cloud | 6,800 to 8,100 | Cloudbase is at 6,800 feet. Above it you are inside the cloud. Wisps pass in front of the wing and hide the tilt. The variometer is all you have. At 8,100 feet you come out on top |

The gorge is the lesson. Its lift is wide, it does not move, and the rock shows you where it is.

### Things that go wrong

| Thing | Where | Effect |
|---|---|---|
| Rock | The gorge | The rock pushes the wing off: it turns away and drops 8 lines. Changed 2026-12-13 after the author found the gorge hard to learn |
| Eagle | The eagles | An eagle column has one eagle, in its stage's band 12, where the column starts to weaken. It circles the far side of its column, 80 pixels from the middle, where the lift is not. In its band, touching it collapses the wing, unless you hold big ears, so a wing that keeps to the core is safe and one that wanders out is not. Changed 2026-12-14 (decision 78), and again 2026-12-31 to make room for the title card: it no longer flies at you (decision 85) |

A collapsed wing falls for about a second with no control and loses about four bands of height. It always reopens.

Birds are harmless.

### Daylight and the mark

Daylight is the only meter. There are no lives.

| Game | Daylight | Columns above the gorge |
|---|---|---|
| 1, easy | 7:00 | A third wider |
| 2, normal | 5:30 | As they are |
| 3, hard | 4:00 | As they are |

The sky keeps its colours all day: dusk was cut on 2026-12-31 (decision 86). In the last quarter channel 0 ticks once a second, louder and harsher to the end. When the sun is down the run ends.

Left difficulty switch at A makes every column above the gorge about a quarter narrower. In game 1 the switch and the wider air cancel, and the columns are as they are. The gorge stays as it is, because it is the lesson (decision 78).

The mark: one pip for coming out above the cloud. One more for a quarter of the daylight or more left. One more for never collapsing the wing. One more for never falling more than eight bands below your best height.

### Status strip

Three digits of height in hundreds of feet, a blank, then the daylight as a bar two characters wide. Soundings shows depth and oxygen in the same places.

## 3. Screen

The play area is 90 line pairs. Bands are 12 pairs tall. Seven and a half are visible, so there are 8 band slots. The first pair of a band is its reposition pair.

The pilot stays about two thirds of the way down, so that most of the screen shows where you are going. In a strong climb the pilot rides a few pairs higher, as if the camera were lagging.

The sky is 176 bands from bottom to top (decision 80).

| Bands | What is there |
|---|---|
| 0 to 2 | Solid rock, the floor of the gorge |
| 3 | The mine mouth. The run starts here |
| 3 to 170 | The climb. 168 bands, 4,032 scanlines, 8,064 feet at 2 feet a scanline |
| 171 to 175 | Clear sky above the cloud. Seen from below as you finish, never entered |

Keeping rock below the start and clear sky above the finish means the scroll never has to stop at an end of the world.

## 4. Kernel plan

The scrolling Band kernel, with one addition: it scrolls both ways.

| Object | Use |
|---|---|
| Player 0 | The wing and the pilot. 16 lines: 8 of wing, 8 of lines and figure |
| Player 1 | The thing in each band. Birds are single copies. The eagle is one copy at double width |
| Playfield | Rock in the gorge, a cap of cloud on some column tops, wisps in the blue behind the wing and in the cloud layer in front |
| Background | The sky, one colour per band |

### Scrolling both ways

Soundings only ever scrolls one way, because the submarine only goes down. Cloudbase climbs and sinks.

- Climbing, the bands move down the screen. When `fineScroll` wraps, every slot moves down one and the generator fills the top slot.
- Sinking, they move up, and the generator fills the bottom slot.

The generator can do this because a band's contents depend only on its number. Section 5 has the rule. The fastest the world moves is just under 4 scanlines a frame, with big ears held in the sinking ring of a strong column. So a new band is needed every 6 frames at most.

Whether the slots are shifted or indexed as a ring is for the build to decide. Shifting moves 32 bytes in vertical blank.

### The sky

`COLUBK` is written once per band from a table indexed by band number. Brown haze in the gorge, pale blue above it, deeper blue in the blue, pale blue again in the eagles' layer, grey-white in the cloud, and a dark clear blue on top. Where birds fly the sky is a middle brightness and the birds and the eagle are near black, so they stand out by brightness and not by colour, for colour-blind players (decision 78). The sky no longer moves toward red as the day runs out (decision 86).

### Rock and cloud

Each band slot holds one playfield pattern number.

- In the gorge the playfield is rock, behind the sprites, in reflect mode. PF0 is the wall on both sides. Some patterns add a spur in PF1.
- A cap is a small cloud at the top of a column. `CTRLPF` puts the playfield in front of the players for that band, so you vanish as you pass through it. It tells you the column is ending.
- In the cloud layer every band has a wisp pattern in front. Alternate bands switch between reflect and repeat mode so that the wisps do not line up.
- In the blue, about half the bands have a wide, flat wisp behind the wing, so the climb shows. The band's parity picks its shape, so neighbours do not stack (decision 81).

### The wing's tilt

Three poses: level, left tip high, right tip high. The tilted pose is one picture, reflected with `REFP0`. The pose is chosen from the difference in lift between the two wingtips, which the lift routine has already worked out.

## 5. World

### Stages and columns

The sky is 11 stages of 16 bands. A band's stage is its number divided by 16.

Each stage owns one column of rising air. The column of stage `s` covers 22 bands: from 6 bands below the start of its stage to the top of it. So the bottom 6 bands of every column overlap the top 6 of the column below. That overlap is where you cross.

A column's top 4 bands are one strength weaker than the rest.

`Hash(n)` is the routine Downclimb uses, a few shifts and exclusive-ors that return eight bits. Cloudbase calls it with a stage number and with a band number. The two uses are kept apart by adding a constant to one of them.

| Bits of `Hash(stage)` | Meaning |
|---|---|
| 0 to 3 | Base position: 16 places, 8 pixels apart |
| 4 to 5 | Wind: -2, -1, +1 or +2 |
| 6 | Shape: medium and moderate, or narrow and strong |
| 7 | In the eagles' layer, whether this column has an eagle |

Stages 0 to 2 ignore the hash. Their column sits on the seam at the edge of the screen, is wide, and does not lean. With rock over its core, the lift a pilot can reach gets stronger toward either wall. The gorge's lift costs no code of its own.

The centre of a column in a given band is worked out directly:

    centre = base + lean * (band - first band of the column) + wobble

`lean` is the wind times 2 pixels. `wobble` is -4, 0 or +4 from `Hash(band)`. Nothing is carried from one band to the next, so a band comes out the same whether you reach it from below or from above.

| Bits of `Hash(band)` | Meaning |
|---|---|
| 0 to 1 | Wobble |
| 2 | Whether a bird marks this band, in the layers that have birds |
| 3 to 4 | Rock or cloud pattern |

### Lift

Each frame the game finds the pilot's band, and from it the one or two columns that exist there. For each wingtip it takes the distance to the column's centre, allowing for the wrap, and looks it up in a profile table.

A profile is 8 entries, one per 4 pixels of distance. The first entries are the core. Then it falls, goes negative for the ring of sinking air, and returns to zero. There are three profiles: wide, medium and narrow. The lookup is multiplied by the column's strength, 1 to 3.

Where two columns overlap, the stronger result wins. The mean of the two wingtips is the lift. Their difference picks the wing's pose.

### Finding a good sky

The hash has a constant in it, and different constants give different skies. `tools/find_sky.py` tries constants and scores each sky.

- Every crossing must pass the proof below, on the hard switch setting.
- The crossings should differ. Some short, some most of the screen.
- The wind should change direction several times on the way up.
- Two eagle columns should not be next to each other.

The best constant goes into the ROM. Downclimb finds its cave the same way.

### The proof

`tools/prove_air.py` flies a reference pilot through the whole sky, for all three games. The reference pilot uses the model's own arithmetic, climbs with the brake held, and turns back toward the column's middle when the lift falls below half of the best it found on that pass. The proof runs at both settings of the left difficulty switch, with the eagles flying (decision 78).

- **Every crossing can be made.** Leaving from either of the top two bands of a column, on the speed bar, the pilot reaches the next column at least 12 scanlines above its base.
- **Every column can be climbed.** A pilot who turns back each time the lift falls off gains height in every band of every column.
- **The day is long enough.** The reference pilot reaches the top in less than two thirds of the shortest day.
- **The gorge is open.** No spur pattern narrows it below 64 pixels.
- **The sky is the same both ways.** The tool fills every band coming from below and again coming from above, and compares the slot bytes.

## 6. Game logic

The Python model in `tools/air_model.py` owns these numbers. Write it first, tune it there with the author, then port it. The ROM must match it frame for frame. All values are starting values.

Vertical speeds are in scanlines a frame, and up is positive.

| Value | Start | Notes |
|---|---|---|
| Sink, hands off | -0.75 | Sideways 1.25 pixels a frame |
| Sink, braked | -0.5 | Sideways 0.75 |
| Sink, speed bar | -1.25 | Sideways 2.0 |
| Sink, big ears | -2.5 | Sideways 1.0 |
| Turn | Sideways speed moves toward its target by 1/8 pixel a frame | Reversing from hands-off speed takes 20 frames. Extra sink of 0.25 while the speed is changing |
| Core lift | 1.25, 1.75 or 2.5 | For strength 1, 2 or 3. Hands off in a core, that is a climb of 0.5, 1.0 or 1.75 |
| Ring sink | Half the core lift, downward | |
| Wind push | 0.125 pixels a frame per unit of wind | |
| Lean | 2 pixels a band per unit of wind | |
| Collapse | -2.0 for 45 frames | 90 scanlines, a little under four bands |
| Rock | 8 lines of height, and the turn away | `ROCK_DROP` |

Speeds are 8.8 fixed point.

The worst crossing is 80 pixels, because the screen wraps. On the speed bar into the strongest wind that takes about 46 frames and costs about 57 scanlines, which is 2.4 bands of a 6-band overlap.

Height is kept three ways, because three things read it: the band number and the scanline within the band for the generator, and two BCD bytes of hundreds of feet with a count of scanlines within the hundred for the status strip. A hundred feet is 50 scanlines.

### The variometer

It is an instrument, so its pitch may move. The rule from the engine spec about never shifting pitch applies to tunes.

| Vertical speed | Sound |
|---|---|
| Climbing | Beeps, two frames long. Eight pitches, rising with the climb, and four rates, one every 32, 16, 8 or 4 frames |
| Within 0.125 of level | Silence |
| Sinking | A low steady tone. Louder as the sink gets worse |

The beeps keep time with the frame counter, so the variometer needs no byte of RAM of its own (decision 79).

## 7. RAM map

| Group | Bytes | Contents |
|---|---|---|
| Series | 2 | `mark`, `variation` |
| Game | 8 | Frame counter, state, daylight in seconds as two bytes, frames within the second, best band reached, flags for collapsed and fell back, penalty timer |
| Height and speed | 7 | Band, scanline in band, height in hundreds as two BCD bytes, scanlines within the hundred, vertical speed in 8.8 |
| Pilot | 7 | x in 8.8, sideways speed in 8.8, heading, pose, collapse timer |
| Air | 8 | For each of two columns: base, lean, shape and strength, first band |
| Scroll | 2 | Fine scroll, scroll fraction |
| Bands | 32 | 8 slots of x, packed position, kind and direction, playfield pattern |
| Kernel scratch | 10 | Two sprite pointers, two graphics bytes, colour, three counters |
| Sound | 4 | Effect index and timer, variometer rate, variometer timer |
| Scratch | 3 | Shared temporaries |
| **Total** | **83** | |
| Stack | 6 | |
| **Free** | **39** | |

Text48's pointers overlap the kernel scratch and two temporaries.

## 8. ROM budget

| Part | Estimate | With 30 percent |
|---|---|---|
| Frame, reset, switches | 110 | 145 |
| Band kernel, two-way scroll, sky, rock and cloud | 400 | 520 |
| Text48, font, status | 190 | 250 |
| Hash, column setup, band fill both ways | 200 | 260 |
| Flight: heading, the four speeds, wind, wrap | 170 | 220 |
| Lift: distance, profiles, overlap, wing tilt | 160 | 210 |
| Collisions, collapse, rock | 120 | 155 |
| Daylight, grading, states, title, ending, mark | 300 | 390 |
| Sound and the variometer | 220 | 285 |
| Sprites, profiles, patterns and logo | 180 | 235 |
| **Total** | **2,050** | **2,670** |
| **Free of 4,096** | **2,046** | **1,426** |

## 9. Sound

| Channel | Use |
|---|---|
| 0 | Wing collapse and reopening, eagle, rock, the cap of a column, coming out on top |
| 1 | The variometer |

### The fly-by-ear test

Test for the claim in section 1. The harness flies a whole climb with the picture ignored. It steers only from the audio registers: turn back when the beeps slow, leave when they stay slow. If a scripted pilot can reach the top that way inside the longest day, a person can learn to. Soundings has the same test for its dive.

### The last sound

Cloudbase is the last cart. The plan was for its ending screen to play the series ping, and then the ping answered, for about 20 bytes. It was not built: the room went to the title card and the ending card (decisions 85 to 87), and 5 bytes are left. The cartridge's sounds are the variometer and the day's tick in the last quarter.

### The cards

As in every cart (decision 87), the series' title card opens the game, with the pilot and the canopy Rail Ghost hands on. After a run that comes out on top of the cloud, the ending is the card again, taking turns with the top of the cloud: the pilot, the sounding lead that Soundings takes up, and the words TO THE DEEP, back to the first game (decision 86).

## 10. Stretch list, in order

1. A 48-pixel title logo with the series ping.
2. Specks of seed rising in the cores, drawn with a missile, on game 4 only. Visible lift for a first-time player.
3. A guide bird that leaves each column at the right moment, for the player to follow across.
4. A storm cell in the cloud layer. Its lift is too strong, and it pulls you in from the side.
5. A second eagle that waits above the cap.

## 11. Milestones

Each ends with the report described in the verification spec.

| No. | What exists at the end | Gates |
|---|---|---|
| M1 | Band kernel scrolling both ways, with sky, rock, cloud, the pilot, one thing per band | 1 to 6 |
| M2 | The Python model of the air and the wing. A map of the whole sky and plots of a climb, for the author | none, author review |
| M3 | Hash, columns, `find_sky.py`, `prove_air.py`, a chosen constant | 7 |
| M4 | The model's flight and lift in the ROM | 1 to 8 |
| M5 | Birds, eagles, collapse, rock, daylight, states, mark | 1 to 8 |
| M6 | Sound, the fly-by-ear test, title, ending, stretch items | 1 to 8 |
| M7 | Release candidate on hardware, manual drafted | 9, 10 |

M2 goes to the author before any flight code is written in assembly. The question for that review is whether turning back and forth through a column you cannot see is fun, or only fiddly. If it is fiddly, widen the cores and let the pilot hover on the brakes.

## 12. Changed from Low Pull

| Low Pull | Cloudbase | Why |
|---|---|---|
| Fall 12,500 feet | Climb 8,100 | The series now comes out on the far side and ends going up |
| Free fall, tuck, ripcord | Gone | Two older skydiving games already had them |
| Canopy flight with wind that changes by height | Kept. It is now the whole game | It was the part no older game had |
| An audible altimeter | A variometer | The same idea, a clock you can hear, measuring rate where the altimeter measured height |
| One 16-bit LFSR step per band | A hash of the band number | A climb can turn into a fall, so every band has to come out the same from both directions |
| Scrolls one way | Scrolls both ways | The same reason |
| Things to dodge in every band | Almost nothing to dodge | The air is the obstacle |
| Three jumps and a landing | One climb and a clock | One meter, as in Soundings |
| Clouds drawn in front of the sprites | Kept, as column caps and the cloud layer | |
| Sky colour by height | Kept, with the time of day added | |

## 13. Open questions for the author

1. Should the wing always move, or may the pilot hover on the brakes? Always moving is truer and harder.
2. Daylight as the only meter, or lives as well?
3. Are birds harmless? Low Pull's birds knocked you about.
4. What is above the cloud? The story says only that something is taking a sounding.
5. Feet in this cart and fathoms in Soundings, or one unit?
