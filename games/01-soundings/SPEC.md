# Soundings

Deep Six No. 1. Working title: Undertow. The first cart in the story.

Take a submarine down a trench you cannot see. A ping lights the walls for a moment, row by row, and then they are gone. Oxygen is the only thing you have, and everything costs some.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 0. Revised before building, and M1 as built

The handoff brief gives each later spec one pass before its game starts, to fold in what the games before it taught. This is that pass, made on 2026-11-29 with M1 (decision 37). Where a section below disagrees with this one, this one is right.

**From Piton and Undercut:**

- A game has 4,064 bytes, not 4,096: nothing may sit in the last 26 before the vectors (decision 27).
- The status strip is at the bottom (decision 20). Its 14 bytes of RAM are live right through the picture, so only the logic's temporaries can share them (decision 35). Section 7's "Text48's pointers overlap the kernel scratch" does not hold.
- With no run on, fire starts one, and a run that ends makes a sound that keeps fire from starting the next for half a second (decision 28). Fire is also the ping, so the first press of a run must not ping.
- The end of a run has to be plain to see (decision 30). Here the oxygen running out could put the lights out.
- Nothing may cost the player that they could not see or hear coming (decision 28). The scrape's noise and the mine's tick are what make the dark fair, so M5's play-by-ear test is not optional.
- Sound is one count a channel and no tables where that is enough (decision 27).
- Every kernel gets a sweep: random states drawn by Gopher2600 and compared pixel by pixel with what the RAM says (decision 35).
- The game gets a manual, a page with a player, a painted box and a section saying where it sits among the six (decisions 31, 32 and 34).

**M1 as built** (`src/kernel.inc`), where it differs from sections 3, 4 and 6:

- **The trench is 84 pairs of lines, not 90,** and one more line above them. That is seven bands exactly, so the screen always shows part of band 0, six whole bands and part of band 7: eight band slots and sixteen row slots, with nothing left over. The ten lines above the trench hold the oxygen gauge.
- **A band is exactly two wall rows.** The spec had band boundaries three pairs below row boundaries, to keep a row from starting on a reposition pair. As built, rows start on pairs 0 and 6 of a band and the reposition pair is pair 2. The thing's picture and colour are set on pair 3 and it shows on pairs 4 to 11: eight rows, in the lower two thirds of its band.
- **The trench scrolls by the pair,** two lines at a time: a pair every second frame at the normal rate, which is the spec's line a frame. A one-line scroll would shift a two-line kernel down a line on alternate frames and the submarine would shake.
- **HMOVE is strobed on every line,** so the left edge has an even black bar 8 pixels wide, as in Piton. Strobing it only on reposition pairs would leave a notch in the left wall every 24 lines.
- **A row's byte** is the wall's width in its top five bits and the pillar code in its bottom three. A width of 20 or more is solid rock.
- **The submarine is at a fixed height,** so its picture comes straight from an 85-byte table indexed by the pair. No mask table and no pointer.
- **A thing's x is 16 to 143.** The reposition can reach any of them.
- The row's colour is one value for now, lit, so that the walls can be checked. M3 makes it the ping's light, on the same store.
- **The oxygen gauge** (decision 38) is a bar across the top, in lines 41 to 45: 4 pixels for every 2 units from x = 16, so 128 pixels for a full tank of 64. It is green from half a tank up, yellow from a quarter and red below that. The strip keeps the depth and no longer needs the two-character bar section 2 gave it. It costs no RAM beyond the oxygen byte itself: its five playfield bytes are kernel bytes that the kernel sets after the gauge is drawn. In M1 the stick's up and down fill and empty the tank so that it can be seen; they go back to the dive when M4 gives oxygen its rules.

**The dive as built** (decision 39), where it differs from sections 2, 4, 5 and 6. The model, `tools/soundings_model.py`, owns these rules.

- **The ping and the dark are in** (decision 41).
- **Sound is in** (decision 42), as section 9 has it, with these differences. The model owns them.
  - A tick, a throb and a knock each come at two pitches, an octave or more apart: low when the mine, the eel or the rock is on the left, high when it is on the right or dead ahead. A knock while resting on rock says which side the rock is on, so the way off is the other.
  - The edges of the trench knock like rock.
  - The sounds on channel 1 take turns by the frame: a tick is two frames long, an eel is heard 16 frames in every 32, and between them the hull drones. The hull is quiet while the submarine rests on rock.
  - A mine ticks when it is within 16 pixels across, in the submarine's band or the three below: 2 frames in every 32, 16, 8 and 4 as it comes up.
  - From 5,900 fathoms a ping is answered from below, a moment after it ends. This was first on section 10's list.
  - Under a quarter of a tank an alarm blips every half second.
  - The play-by-ear test is `tools/by_ear.py`, run by `make ear`. Six listeners dive game 4 on sound alone. All of them get through the first three zones, and none reaches the hatch: eels cannot be avoided by ear. The claim in section 1 is not earned yet. Decisions 42 and 43 have the numbers and what is the author's to change.
- **The floor, the hatch and the title are in** (decision 43).
  - Bands made from 5,960 fathoms on are solid rock. The submarine comes to rest on that floor at 6,000 fathoms. The band above it holds the hatch, in the middle, with no pillar. Touching the hatch ends the dive as reached. The hatch shows in the dark.
  - In the Hadal zone every eel on the screen turns toward a ping on the frame it starts.
  - Power-on and SELECT send the ping over the waiting screen, and the strip takes turns between the name and the depth and tanks, two seconds each.
  - Eels do not move on a frame that makes a band, and where an eel turns is kept in bits 3 to 6 of its band's byte.
  - Each row's light is a byte, made in vertical blank, and the kernel writes it as the row's colour. In the dark it is black, and the wall is drawn all the same, so it is still solid.
  - Daylight in the Sunlight zone. In the Twilight zone the submarine's lamp, on its row and one either side. Below that, the dark.
  - Fire pings, for 2 units of oxygen. The front moves out a row every second frame, to 8 rows, or 4 in the Abyss and Hadal zones, and half that with the left difficulty at A. A row is brightest as the front passes it and fades over the 7 steps after. A new ping waits until the last is over.
  - A jellyfish lights both rows of its band, always.
  - A thing takes its colour from the light on its band's second row. A mine, an eel and a wreck are black in the dark. A vent glows grey. A jellyfish is its own colour.
- **Collisions are the TIA's latches, read once a frame** at the bottom of the trench, into one byte: the wall, and the band's thing. Which thing is settled by which of the submarine's two bands has one within 8 pixels across.
- **A dive begins in open water.** The first eight bands are empty and the trench comes up from below. Making eight bands at once took longer than overscan has. For the same reason a new band is made the frame after the slots move up, while it is still below the screen.
- **Rock is solid, and touching it costs no oxygen** (decision 40). The submarine cannot be steered into a wall or a pillar: it stops at the edge. When rock comes up under it, it rests there and the dive stops until it is steered clear. The cost is the time, which the oxygen is counting. This replaces section 2's scrape, and section 6's 1 unit every 4 frames. The test is the submarine's whole 8-pixel box against the wall and pillar of the two or three rows it is in, worked out before it moves, so no pixel of it is ever drawn in rock.
- **The generator.** A row's wall steps a column in or out, or holds, and its pillar a column wider one time in eight and narrower two. The gap between wall and pillar is never under 24 pixels. Where a zone's least width is more than the wall has, the wall moves in a column a row. No mine sits in a gap under 40 pixels. A thing is placed in the left gap or mirrored into the right, by a bit.
- **What a band holds** is three bits of the LFSR through a table for its zone, and the rare things, vents, wrecks and some others, only one time in four. Over the whole trench that makes 20 vents, 123 mines, 86 eels, 33 jellyfish and 15 wrecks. The longest stretch without a vent is 66 seconds at the normal rate, where a tank lasts 68. These are the author's to tune.
- **The drift.** The submarine's speed across rises by an eighth of a pixel a frame while the stick is held, to a pixel and a half, and falls by a sixteenth when it is not.
- **The game number** is the spare tanks: game 1 has one. A spare tank refills the tank when it runs dry.
- **Fire starts a dive,** from the waiting screen at once, and after a run once the sound that ends it is over, which is half a second. Fire has to be let go first.
- **When a run ends** the walls turn grey and the strip shows the mark where the spare tanks were. A run that reaches the hatch shows 6,000 fathoms.
- **The strip** is the depth in fathoms, four digits, and the spare tanks.

## 1. Why this one, and what to stay clear of

The ping is not new. Ping (A Batty Adventure), a 2013 homebrew in 4K, already reveals an invisible cave with a ping. Maze Craze flashed an invisible maze in 1980. The manual should credit Ping by name.

What was not found is the rest: a submarine, an endless generated trench, one resource, five ocean zones that change how much you see, and enough sound to steer with your eyes shut.

Stay clear of Seaquest and River Raid in look. No divers to rescue, no surfacing, no fuel depots, no shooting.

The claim to earn: a descent that can be played by ear.

## 2. Play

### Goal

Reach the trench floor at 6,000 fathoms. Game over when the oxygen runs out.

### Controls

| Input | Action |
|---|---|
| Left, right | Steer, with a little drift |
| Up | Slow the descent to half |
| Down | Double the descent |
| Fire | Ping |

### Rules

- The trench walls are always there and always solid. You see them only when something lights them.
- A ping spreads up and down from the submarine, one row every two frames. Each row it passes glows and fades over about eight frames.
- **Oxygen is the only meter.** It drains with time. A ping costs a little. Scraping a wall drains it fast for as long as you touch. A mine takes a third of the tank. There are no lives.
- Diving faster covers more depth per breath and leaves less time to react.
- Air vents on the walls refill the tank. They glow faintly without a ping.

Touching a wall does not kill. In a game where you cannot see the walls, instant death would be unfair, so a scrape costs oxygen and makes a noise.

### The five zones

| Zone | Fathoms | What you can see |
|---|---|---|
| Sunlight | 0 to 1,000 | The walls are faintly visible all the time. This zone teaches the game |
| Twilight | 1,000 to 2,000 | The submarine's lamp shows the row it is in and one either side |
| Midnight | 2,000 to 4,000 | Pings only |
| Abyss | 4,000 to 5,000 | Pings reach half as far. More mines |
| Hadal | 5,000 to 6,000 | The trench narrows. Eels turn toward any ping |

One generated row is 5 fathoms. The whole dive is 1,200 rows: about four minutes at the normal rate, two at full dive, eight if you creep.

### Things in the trench

One per band, drawn with player 1.

| Thing | Seen | Effect |
|---|---|---|
| Mine | Only when lit | Takes a third of the tank and is gone |
| Eel | Only when lit | Swims from wall to wall. Takes a third of the tank. In the Hadal zone it speeds up toward your column after a ping |
| Air vent | Always, faintly | Refills a quarter of the tank |
| Jellyfish | Always | Harmless. Lights the walls of its own band |
| Wreck | Only when lit | Bonus for the mark |

### The mark

One pip for reaching the floor. One more for half a tank or more left. One more for three wrecks. One more for never touching a mine.

The game number is the number of spare tanks. A spare tank refills you once when you run dry. Left difficulty switch at A halves the range of every ping.

### Status strip

Four digits of depth in fathoms, then the oxygen as a bar two characters wide.

## 3. Screen

The play area is 90 line pairs.

- **Wall rows** are 6 pairs tall. Fifteen are visible, plus a part row, so there are 16 row slots.
- **Bands** are 12 pairs tall, two wall rows each. Eight band slots. The first pair of a band is its reposition pair.
- Band boundaries sit three pairs below a wall-row boundary, so a reposition pair never falls on a pair that also changes the playfield.

The submarine stays about a third of the way down the screen and the world scrolls up past it.

## 4. Kernel plan

The scrolling Band kernel.

| Object | Use |
|---|---|
| Player 0 | Submarine |
| Player 1 | The thing in each band |
| Playfield | Trench walls and pillars, mirrored |
| Ball or missile | Bubbles from a vent, if bytes allow |

### Walls from one byte per row

Each row slot is one byte: five bits of wall width, 0 to 20 columns from each edge, and three bits of pillar code for rock in the middle. The kernel turns that into PF0, PF1 and PF2 on the pair before the row starts, using the wall tables from the original scaffold, and stores the three values on the first pair of the row. This replaces the scaffold's 51-byte buffer with 16 bytes.

The trench is mirrored, like River Raid's river. That matters less here than it would in a game where you can see. The player rarely has both walls lit at once.

### Light is colour

The kernel writes the true wall into the playfield on every row and changes only `COLUPF`. A wall drawn in the background colour is invisible and still sets the collision latch. The same goes for a mine drawn in the background colour.

For each row, on the pair before it starts:

1. `d` is the row's distance from the submarine's row.
2. `b` is the ping radius minus `d`. If `b` is 0 to 7, the row's brightness is `SonarLum[b]`, an 8-byte table that rises fast and fades slowly.
3. The zone's ambient light is a floor under that. In Twilight it applies when `d` is 0 or 1.
4. A jellyfish in the band forces full brightness.
5. The result is stored as that row's `COLUPF` and that band's `COLUP1`.

### Collisions

The hardware latches do the work. Player 0 against playfield is a scrape. Player 0 against player 1 is a mine, an eel, a vent or a wreck, depending on the kind of thing in the submarine's band.

## 5. World

One 16-bit LFSR step per new row.

| Bits | Use |
|---|---|
| 0 to 1 | Wall: narrow by one column, hold, hold, or widen by one |
| 2 to 4 | Pillar code, used only where the trench is wide enough |
| 5 to 7 | The thing for the band, on rows that start a band |
| 8 to 15 | Where the thing sits across the channel |

Wall width is clamped by zone. The Hadal zone has a higher minimum, so the trench is narrower.

### The proof

`tools/prove_trench.py` walks all 65,535 rows in each zone's settings and checks:

- the open channel is always at least 24 pixels wide, three times the submarine,
- the channel never moves sideways faster than the submarine can steer at double speed,
- a pillar never closes both sides,
- a mine never sits in a channel too narrow to pass it.

## 6. Game logic

| Value | Start | Notes |
|---|---|---|
| Oxygen | 64 units | Drains 1 unit every 64 frames. A full tank lasts about 68 seconds with no other cost |
| Ping cost | 2 units | |
| Scrape | 1 unit every 4 frames | |
| Mine or eel | 21 units | |
| Vent | 16 units | |
| Scroll | 1 scanline a frame | Half with the stick up, double with it down |
| Ping reach | 8 rows | 4 in the Abyss and Hadal zones, and halved again on the hard setting |

The numbers are tuned so that a vent arrives roughly every 40 seconds of steady diving. The proof tool should also report the longest gap between vents.

## 7. RAM map

| Group | Bytes | Contents |
|---|---|---|
| Series | 2 | `mark`, `variation` |
| Game | 11 | Frame counter, state, LFSR low and high, depth low and high, oxygen, spare tanks, zone, wrecks, hit-a-mine flag |
| Submarine | 4 | x in 8.8, sideways speed, row |
| Scroll | 2 | Fine scroll, speed |
| Ping | 2 | Radius, timer |
| Wall rows | 16 | One byte each |
| Bands | 24 | 8 slots of x, packed position, kind and flags |
| Kernel scratch | 12 | Two sprite pointers, two graphics bytes, three playfield values, a colour, two counters |
| Sound | 4 | Effect index and timer, tick timer, drone pitch |
| Scratch | 3 | Shared temporaries |
| **Total** | **80** | |
| Stack | 6 | |
| **Free** | **42** | |

Text48's pointers overlap the kernel scratch.

**Corrected (section 0).** They cannot, with the strip at the bottom. Text48 is 14 bytes and only the 3 shared temporaries can live inside it, so the total is 91 and 31 bytes are free. M1 uses 79 with no game in it: 16 rows, 24 for the bands, 16 of kernel scratch where 12 were planned, and Text48's 14.

## 8. ROM budget

| Part | Estimate | With 30 percent |
|---|---|---|
| Frame, reset, switches | 110 | 145 |
| Band kernel with wall rows and row colour | 380 | 495 |
| Text48, font, status with oxygen bar | 200 | 260 |
| Generator and wall tables | 230 | 300 |
| Submarine control and collisions | 160 | 210 |
| Band things: mine, eel, vent, jellyfish, wreck | 220 | 285 |
| Ping and brightness | 90 | 120 |
| Oxygen, zones, depth, states, title, ending, mark | 300 | 390 |
| Sound | 200 | 260 |
| Sprites | 90 | 115 |
| **Total** | **1,980** | **2,580** |
| **Free of 4,064** | **2,084** | **1,484** |

## 9. Sound

Sound carries half the game.

| Channel | Use |
|---|---|
| 0 | The ping, a two-note falling tone. Scrape. Mine. Vent. Low-oxygen alarm |
| 1 | A tick whose rate rises as a mine in the bands below gets nearer. A low throb when an eel is within two bands. Otherwise a quiet hull drone whose pitch follows dive speed |

The ping is the series sound and is reused on every cart's title screen.

Test for the claim in section 1. The harness plays a full dive with the picture ignored, steering only from the audio registers and the collision latch. If a scripted player can reach the floor that way, a person can learn to.

## 10. Stretch list, in order

1. The second echo. At 5,900 fathoms a ping gets a reply a moment later, from below. It costs about 20 bytes. Soundings now opens the series and this is the whole story's hook, so it moved from last on this list to first.
2. Bubbles rising from vents, drawn with the ball.
3. An endless game on the hard setting that loops the zones with narrower walls.
4. A wall-proximity tone, so that walls can be heard as well as mines.
5. A second eel pattern that follows the wall.

## 11. Milestones

| No. | What exists at the end | Gates |
|---|---|---|
| M1 | Scrolling Band kernel with packed wall rows, the submarine, one thing per band. Done 2026-11-29: section 0 | 1 to 6, and the sweep |
| M2 | Generator, the trench proof, collisions. Done 2026-11-29: section 0 | 1 to 8 |
| M3 | Ping, brightness, zones. Done 2026-11-29: section 0 | 1 to 8 |
| M4 | Oxygen, things, depth, states, mark. Done ahead of M3, 2026-11-29: section 0. The floor and the Hadal eel's turn came with M5 | 1 to 8 |
| M5 | Sound, the play-by-ear test, title, ending. Done 2026-11-29: section 0. The play-by-ear claim is not earned | 1 to 8 |
| M6 | Release candidate on hardware, manual drafted. The manual is drafted, 2026-11-29. Gates 9 and 10 are the author's | 9, 10 |

## 12. Changed from the concept

| Concept said | Spec says | Why |
|---|---|---|
| Write the real playfield value or zero | Always write the real value and change the colour | A zeroed wall cannot be collided with |
| Mines and eels, vertical shooter | No shooting | Fire is the ping. One button, one idea |
| Oxygen instead of fuel | Oxygen instead of fuel, lives and score | One meter is easier to read in the dark |
| A 51-byte row buffer | 16 bytes, one per row | RAM for bands and things |
| Walls flash in and fade out ring by ring | Row by row, above and below | The playfield has one colour per line, so the ring is a pair of horizontal fronts |
| Not mentioned | Five zones and a floor at 6,000 fathoms | The dive needs a shape and the series needs a hatch to find |

## 13. Open questions for the author

1. Lives or no lives? The spec has none.
2. Is a mirrored trench acceptable, given that it is mostly dark?
3. Should a ping cost oxygen at all? Without a cost the player will hold the button.
4. How loud should the story be? Inside the cartridges it is three sounds: the second echo here, the beacon in Downclimb, and the answered ping at the end of Cloudbase.
5. From M1: the trench scrolls two lines at a time. Is that smooth enough, in a game that is mostly dark?
6. Settled by decision 38: the ten lines above the trench are the oxygen gauge.
7. From M1: the trench is 84 pairs tall where the spec had 90, and a thing sits in the lower two thirds of its band. Both come from making a band exactly two rows.
8. Settled by decision 40: rock is solid, and touching it costs no oxygen.
9. From the dive: the bar HMOVE leaves hides the left wall's outer 8 pixels, so at its narrowest the left wall cannot be seen and the right one can. Piton has the same bar. It will matter less in the dark.
10. From the dive: the numbers. Twenty vents in the whole trench, none in the Twilight zone as the LFSR falls, and 66 seconds at the longest between two.
