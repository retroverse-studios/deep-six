# Cloudbase

Deep Six No. 6. Working title: Updraft.

You hang under a canopy with no engine. Everywhere the air is sinking, except in a few narrow columns where it rises. You cannot see them. You find them by the sound of a variometer and the tilt of your own wing, and you climb 11,900 feet out of a gorge and through the cloud.

Cloudbase is the height where rising air turns into cloud. A glider pilot's climb usually stops there. In this game it is at 10,600 feet, and you keep going.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

This spec was written from the Low Pull spec, which is kept in `docs/reference/low-pull-spec.md`. Section 12 lists what was kept and what changed.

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

The claim to earn: a climb you can fly by ear, through 256 bands of air that are the same every time and scroll both ways, in 4,096 bytes.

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
- Wind pushes you sideways and leans every column downwind. The wind changes with height.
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
| The valley air | 2,200 to 5,200 | Open sky. Birds mark every column. Light wind |
| The blue | 5,200 to 8,300 | No birds. Only the variometer and the wing. More wind |
| The eagles | 8,300 to 10,600 | Birds again. Some columns have an eagle, and it does not share. Cores are narrow and strong, with rough edges |
| The cloud | 10,600 to 11,900 | Cloudbase is at 10,600 feet. Above it you are inside the cloud. Wisps pass in front of the wing and hide the tilt. The variometer is all you have. At 11,900 feet you come out on top |

The gorge is the lesson. Its lift is wide, it does not move, and the rock shows you where it is.

### Things that go wrong

| Thing | Where | Effect |
|---|---|---|
| Rock | The gorge | A crash. You lose 15 seconds of daylight and start again from the base of that part of the gorge |
| Eagle | The eagles | It flies at you while you are in its band. A hit collapses the wing |
| Rough air | The eagles and the cloud | Crossing the edge of a strong column on the speed bar collapses the wing. Come off the bar first, or hold big ears |

A collapsed wing falls for about a second with no control and loses about four bands of height. It always reopens.

Birds are harmless.

### Daylight and the mark

Daylight is the only meter. There are no lives.

| Game | Daylight |
|---|---|
| 1 | 4:00 |
| 2 | 5:00 |
| 3 | 6:00 |
| 4 | 7:00 |

When a quarter of the day is left the sky starts to redden. When the sun is down the air stops rising, you sink, and the run ends.

Left difficulty switch at A makes every column a quarter narrower.

The mark: one pip for coming out above the cloud. One more for a quarter of the daylight or more left. One more for never collapsing the wing. One more for never falling more than eight bands below your best height.

### Status strip

Three digits of height in hundreds of feet, a blank, then the daylight as a bar two characters wide. Soundings shows depth and oxygen in the same places.

## 3. Screen

The play area is 90 line pairs. Bands are 12 pairs tall. Seven and a half are visible, so there are 8 band slots. The first pair of a band is its reposition pair.

The pilot stays about two thirds of the way down, so that most of the screen shows where you are going. In a strong climb the pilot rides a few pairs higher, as if the camera were lagging.

The sky is 256 bands from bottom to top.

| Bands | What is there |
|---|---|
| 0 to 2 | Solid rock, the floor of the gorge |
| 3 | The mine mouth. The run starts here |
| 3 to 250 | The climb. 247 bands, 5,928 scanlines, 11,856 feet at 2 feet a scanline |
| 251 to 255 | Clear sky above the cloud. Seen from below as you finish, never entered |

Keeping rock below the start and clear sky above the finish means the scroll never has to stop at an end of the world.

## 4. Kernel plan

The scrolling Band kernel, with one addition: it scrolls both ways.

| Object | Use |
|---|---|
| Player 0 | The wing and the pilot. 16 lines: 8 of wing, 8 of lines and figure |
| Player 1 | The thing in each band. Birds use `NUSIZ` copies. The eagle is a single |
| Playfield | Rock in the gorge, a cap of cloud on some column tops, wisps in the cloud layer |
| Background | The sky, one colour per band |

### Scrolling both ways

Soundings only ever scrolls one way, because the submarine only goes down. Cloudbase climbs and sinks.

- Climbing, the bands move down the screen. When `fineScroll` wraps, every slot moves down one and the generator fills the top slot.
- Sinking, they move up, and the generator fills the bottom slot.

The generator can do this because a band's contents depend only on its number. Section 5 has the rule. The fastest the world moves is just under 4 scanlines a frame, with big ears held in the sinking ring of a strong column. So a new band is needed every 6 frames at most.

Whether the slots are shifted or indexed as a ring is for the build to decide. Shifting moves 32 bytes in vertical blank.

### The sky

`COLUBK` is written once per band from a table indexed by band number. Brown haze in the gorge, pale blue above it, deeper blue higher, grey-white in the cloud, and a dark clear blue on top. A second value is added to the index as the day runs out, which moves the whole sky toward red.

### Rock and cloud

Each band slot holds one playfield pattern number.

- In the gorge the playfield is rock, behind the sprites, in reflect mode. PF0 is the wall on both sides. Some patterns add a spur in PF1.
- A cap is a small cloud at the top of a column. `CTRLPF` puts the playfield in front of the players for that band, so you vanish as you pass through it. It tells you the column is ending.
- In the cloud layer every band has a wisp pattern in front. Alternate bands switch between reflect and repeat mode so that the wisps do not line up.

### The wing's tilt

Three poses: level, left tip high, right tip high. The tilted pose is one picture, reflected with `REFP0`. The pose is chosen from the difference in lift between the two wingtips, which the lift routine has already worked out.

## 5. World

### Stages and columns

The sky is 16 stages of 16 bands. A band's stage is its number divided by 16.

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

`tools/prove_air.py` flies a reference pilot through the whole sky, for all four games and both switch settings. The reference pilot uses the model's own arithmetic.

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
| Rock | 15 seconds of daylight | |

Speeds are 8.8 fixed point.

The worst crossing is 80 pixels, because the screen wraps. On the speed bar into the strongest wind that takes about 46 frames and costs about 57 scanlines, which is 2.4 bands of a 6-band overlap.

Height is kept three ways, because three things read it: the band number and the scanline within the band for the generator, and two BCD bytes of hundreds of feet with a count of scanlines within the hundred for the status strip. A hundred feet is 50 scanlines.

### The variometer

It is an instrument, so its pitch may move. The rule from the engine spec about never shifting pitch applies to tunes.

| Vertical speed | Sound |
|---|---|
| Climbing | Beeps. Eight rates, from one every 32 frames to one every 4 |
| Within 0.125 of level | Silence |
| Sinking | A low steady tone. Louder as the sink gets worse |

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

Cloudbase is the last cart. Its ending screen plays the series ping, and then the ping is answered. That is the end of the story and costs about 20 bytes.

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
| Fall 12,500 feet | Climb 11,900 | The series now comes out on the far side and ends going up |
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
