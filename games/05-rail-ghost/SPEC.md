# Rail Ghost

Deep Six No. 5. The working title was kept.

A mine cart that will not stop, three rail lanes stacked one above another, and a lantern that is running down. Jump the gaps, duck the beams, take the junctions. Beside you rolls the ghost of your last run, taking the turns you took, until the place where you died.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 0. Revised before building

The handoff brief gives each later spec one pass before its game starts, to fold in what the games before it taught. This is that pass, made on 2026-12-02 (decision 63). Where a section below disagrees with this one, this one is right. The brief had Cloudbase before Rail Ghost. The author chose Rail Ghost next, since it follows Piton in the trip.

**Plan for a full cartridge.**

- A game has 4,064 bytes, not 4,096. Nothing may sit in the last 26 before the vectors (decision 27).
- Every game so far used 1.8 to 2.0 times its spec's estimate, before the 30 percent margin.

| Game | Spec's estimate | Used | Times |
|---|---|---|---|
| Soundings | 1,980 | 3,648 | 1.8 |
| Downclimb | 1,965 | 3,862 | 2.0 |
| Undercut | 2,122 | 3,825 | 1.8 |
| Piton | 2,180 | 4,061 | 1.9 |

- At those rates section 8's 2,050 comes to 3,700 to 4,100 bytes, before the family title card and the canopy ending, which no older spec counted. Take section 10's stretch items 2 to 5 as not fitting.
- The ghost is not a stretch item. It is the title, the claim and the mark's third pip, so nothing from the stretch list goes in before it, and its bytes are kept for it from M1.
- RAM came out 6 to 30 bytes over each map, and the stack used 8 to 12 where the maps had 6. Section 7 leaves 53 free, which covers that.

**The screen.**

- The status strip goes at the bottom, as in all four games (decision 20). Section 3 has it at the top. At the bottom its 14 bytes stay live through the picture, so they are not the kernel's scratch, unless the cart's and the objects' pictures share the font's page, as Downclimb's do (decision 44, point 6).
- HMOVE on every line, as in the other games, for an even bar down the left edge.
- The cart can be at any height, drawn through a mask as in Piton and Downclimb, because it jumps and slides from lane to lane across the rock between them. Player 0's x never changes, so it needs no reposition in any lane.
- Every kernel gets a sweep: random states drawn by Gopher2600 and compared pixel by pixel with what the RAM says (decision 35).

**The ghost is player 0, and nothing else flickers.** Section 4 has the ghost share player 1 and take turns with the lane's object. Then a gap or a beam flickers, and decision 13 asks for no flicker the player has to forgive. The ghost is always level with you, at the cart's x, so it can be player 0 in its own lane on alternate frames, with no reposition. When it is in your lane it is behind your cart and is not drawn. Player 1 then draws only the lane's object, which never flickers. The ghost is pale blue and the lantern does not dim it, so it can be seen in the dark.

**One series, one trip.**

- The rider is the series' figure in its yellow, `$1C`, with the full helmet and dark visor (decision 58).
- The title is the family card, `shared/title.inc` (decisions 60 and 61), with the rider beside the canopy, the relic this game ends on.
- The first screen is Piton's last: the rail end at the hole in the roof of the Hollow, with the lantern hanging from it, lit (decision 62). The cart waits under it. A run starts with the lantern taken, which is why it starts full.
- The last screen is Cloudbase's first: the mine mouth in daylight, with the canopy folded beside the rail (decision 57). A run that reaches daylight ends there, with the mark. A run that crashes ends where it crashed, with the mark.
- Colour follows distance (decision 13). The rock between the lanes starts in the Hollow's colours and warms toward the mouth. Only the rock changes. The rails and hazards keep their `$xE` colours, which the masks need.
- The game gets a manual, a page with the play panel, a painted box and a section saying where it sits among the six (decisions 31, 32, 34 and 59).

**Fair play.**

- Nothing may cost the player that they could not see or hear coming (decision 28). In the dark the warnings are what keep that true, so the play-by-ear test in section 9 is part of gate 8, as Soundings' `by_ear.py` is (decision 42).
- A warning has to say where (decision 42). A listener in Soundings who heard that something was near, and not which side, did not get far. So a junction's warning is high for a junction up and low for one down.
- A press a few frames early still counts (decision 13). Fire is remembered for a few frames before a junction, and up pressed just before a gap jumps at its edge. The model sets how many frames.
- The first part of the line teaches (decision 13). Segments 0 to 7 are plain rail. Gaps come alone from 8, beams join at 24, junctions at 40 and barricades at 56. Lanterns and gems come from the start. The generator caps each segment's code by distance, and the proof uses the same cap.
- With no run on, fire starts one, once the sound that ended the last run is over (decisions 28 and 42). Fire also takes junctions, so the press that starts a run has to be let go before it takes one.
- A crash has to be seen. The lane flashes and the buzz sounds. Undercut's first play showed what happens without it: the author could not tell what had cost him a life (decision 54).
- The card and the manual say what the game is for (decision 49): ride out to daylight.

**Time.** In Piton and in Soundings two things in one frame ran past overscan, and only gate 8 found it (decisions 28 and 40). Here a new segment, the ghost's record and a crash can land in one frame. Spread the work, and give gate 8 runs that make them meet.

**Section 13's questions, answered.** The author accepted all five proposals on 2026-12-02, and the pale blue ghost that the lantern does not dim.

1. **One life.** A run is 70 to 80 seconds, and the ghost is there to show the last try. The game number already gives spare wicks.
2. **The last run.** Decision 11 settled it. Two ghosts stay on the stretch list.
3. **The junction is taught.** The first junction comes alone, at segment 40, with its own warning, and the manual says that fire takes it.
4. **A dead lantern blinds you and does not end the run.** The warnings keep it fair and a wick relights it.
5. **400 segments,** tuned on the model, as Undercut's length was.

**M1 as built** (`src/kernel.inc`, decision 64), where it differs from sections 3, 4 and 7:

- **The screen.** Six lines of rock, then the three lanes of 56 lines from line 46 to 213, then four lines of rock and two black ones, then the strip from line 220.
- **A lane is 28 pairs:** the reposition pair, 4 of rock, 17 of tunnel, 1 of rail, 1 of sleepers and 4 of rock. Section 3 had the reposition pair at the top of the tunnel, a rail of 2 pairs and 8 pairs under it. As built the rock between two lanes is 18 lines with the reposition pair in its middle, so the place where one lane's light meets the next is inside the rock. The rock is 16 lines above the lanes and 14 under them.
- **The cart's wheels ride on pair 6,** the row over the rail. A standing rider's helmet is on pairs 14 and 15, where a beam hangs. Ducking, his crown is on 13.
- **Rock, rail and sleepers are playfield, from x 16 to 143.** Both edges are black and so is the background everywhere. A black gap can then be anywhere and hide only rail and rock, so it scrolls a pixel at a time across the whole width and in and out at both edges.
- **A coloured object shows in the black edges.** Past x 143 it is drawn in the right edge, and past 159 it wraps into the left one. The game keeps beams, lanterns and the rest between x 16 and 143, or decides how they come and go at the edges.
- **Player 1 reaches every x from 0 to 159.** RESP1 lands at cycle 13 plus 5 a count. Counts 3 to 12 reach x 14 to 164, and 160 to 164 wrap to 0 to 4. For x 5 to 13 the strobe lands at cycle 23, inside the blank HMOVE leaves, and the player is drawn 5 pixels later than the sum says. Gopher2600 and 6502.ts agree on all 160 places. No real console has tried them.
- **A double gap cannot be NUSIZ copies.** A player four times wide has no copies. Copies work for objects of single width, such as lanterns or gems in twos and threes. A wider gap needs a picture of its own.
- **Every colour written in a lane is ANDed with its mask:** the playfield's on every pair and the object's once. The mask is loaded on the last line of the lane above, and the reposition pair keeps that lane's light. The cart and the ghost are not masked.
- **The rock's colour is a byte of RAM,** so it can warm toward the mouth. The rail's and the sleepers' come from a table by pair.
- **The cart is drawn through two pointers a lane, set in vertical blank:** its picture and its colours, with 27 blank rows on each side of the picture. A lane the cart does not reach gets a blank picture, or on a ghost frame in the ghost's lane the riding picture at the riding height in pale blue, `$9E`. So the ghost is hidden in any lane the cart reaches into, and while the cart slides from one lane to another that is both.
- **Player 0 is twice as wide, 16 pixels, at x 32.** A wide player is drawn a pixel right of its place, so the cart covers x 33 to 48. Its rows are wheels `$04`, cart `$08` and rider `$1C`. The helmet's dark visor is the gap at its front.
- **Colours.** Rails `$8E`, a steel blue. Gopher2600 draws `$EE` and `$FE` in the rider's yellow. Sleepers `$F4`, rock `$06`. Beam `$3E`, junctions as the rails, lantern `$1E`, gem `$CE`, barricade `$4E`, gap `$00`. The author looked at the M1 pictures on 2026-12-02 and kept these: steel blue suits the rails, and green would hide the gem.
- **Collisions are the TIA's latches,** read once a frame under the lanes into `hit`: bit 7 player 0 against the playfield, bit 6 player 0 against an object. A riding cart touches the rail. On a ghost frame player 0 is the ghost as well, so the game reads the cart's touches on the frames between.
- **RAM.** The lanes take 18 bytes, section 7's 12 and the cart's two pointers for each lane. The kernel's scratch is six of Text48's bytes, so section 7's 10 are not needed.
- **Cost.** The kernel is 143 bytes and the footer under it 95, 238 in all, where section 8 allowed 340, or 440 with its margin. Its set-up in vertical blank is 187 bytes and its tables 70. The cart's pictures and colours are 132 bytes and the objects' 178, where section 8 allowed 80 for every sprite. The blank rows are most of it.

**The line, on the model** (decision 65, `tools/railghost_model.py`), proposed and waiting on the author. Where it differs from sections 2, 5 and 6:

- **A lane's objects are at least 5 segments apart.** The kernel draws one object a lane, and an object needs the screen for 5 segments. Section 5's two segments for gaps and beams is then always met.
- **A barricade comes 5 to 7 segments after its lane's junction,** with nothing between. Section 5 had two.
- **A junction's far end is plain rail for three segments,** its own and the next two, so a cart that slides in lands at least 46 pixels before anything. Section 5 had one.
- **A gap is a hole 16 pixels long in the middle of its segment. A double gap is its own picture, the whole 32.** About half the gaps are double, from segment 24.
- **The opening:** plain rail to segment 7, gaps, lanterns and gems from 8, beams and double gaps from 24, the first junction placed at 40 in the middle lane with nothing else from 36 to 44, junctions from 48 and barricades from 56. The last four segments are plain.
- **Lanterns come half as often as the other codes.**
- **Speed starts at 1.5 pixels a frame and rises 40/256 every 16 segments,** to 3.5 at segment 208, and holds there. A run takes 4,663 frames, 77.7 seconds. A rise to 3.5 that lasted the whole line would take 91 seconds.
- **A jump is 48 pixels long at every speed,** 32 frames at the slowest and 14 at the fastest. The cart falls when its middle is over a hole and it is on the rail.
- **Up is remembered for 8 frames and fire for 12.** A press of up that would land in the next hole, made within 8 frames of its edge, jumps at the edge.
- **Coloured objects are 16 pixels wide or less:** beams, ramps and barricades twice as wide as a player, lanterns and gems single. Each appears whole at the right end of the rails and goes whole at the left. A gap is black and shows at every x.

**M3 as built** (`src/game.inc`, decision 66), where it differs from sections 2, 3, 6 and 7, and from the model block above:

- **The numbers the author tunes are in `src/tune.inc`,** one place each: how sparse the hazards are (`SPACING`), the speed and where it levels off (`SPEED_STEP`, `SPEED_TOP`), and the jump's window (`JUMP_PX`, `JUMP_EARLY`, `LATE_GRACE`). The model reads the same file, so the proof and gate 8 follow a change.
- **What the cart touched comes from the collision latches,** read under the lanes, and it is the object in the cart's own lane. A gap's picture is a hole through the rail, the sleepers and two rows of rock, so the cart touches it only with its wheels, only while it rides. The model above had the cart's middle over the hole.
- **A late jump counts.** The wheels may be over a hole for 4 frames, `LATE_GRACE`, before the cart falls, and up pressed in those frames jumps. A jump that waits for the edge waits for the frame its front wheel would reach the hole.
- **The double gap is a ninth kind,** with its own picture, so a lane's kind takes four bits.
- **One segment is made a frame at most.** A new run starts with segment 0 made and makes 1 to 3 in its first frames. They are plain rail.
- **A run's states:** waiting, riding, crashed and over. A crash freezes the cart and flashes its lane, 8 frames black and 8 lit, for 48 frames. Then the run is over, and the picture stays where it ended. Fire starts a run from waiting or over. RESET starts one at any time. SELECT picks the next game and waits. The press that starts a run is still held, so a junction needs a press of its own.
- **The strip** is four digits of distance in segments, a blank and the game number. The lantern's pips wait for M4.
- **Not yet:** the ghost, the lantern's drain and the masks, sound, the title card and the ending. Every lane is at full light.
- **A junction is a white signal post with an arrow over it,** up or down, where M1 had a short ramp in the rail's blue. The author could not tell the ramp from the rail and dropped a lane without knowing why. White is apart from every other object's colour. Under the lantern's darkest mask it is black, where a colour would keep its hue (decision 66).
- **The sleepers run with the track,** so the rail is seen to move under the wheels. They are 8 pixels on and 8 off, fixed to the line, in four phases by the distance. The playfield is reflected, so the kernel writes each sleeper line's right half again, at cycles 48 and 54, to carry the pattern across (decision 67).
- **Left and right nudge the cart,** as section 2 now says. First guesses, in `tune.inc`: a window of 32 pixels in front of the rest place, a top speed of 0.75 pixels a frame, built by 1/16 a frame each frame, and a drift back of 0.25 a frame with the stick let go. The cart's back on the track is the scroll and the nudge, and the jump, the junctions and the collisions all use it.
- **A frame that decides a jump makes no segment.** The two together left overscan under a line. The segment comes the frame after.
- **RAM** is 107 bytes of 128, with a stack of 8. Section 7 had 69 and 6. The ghost's 21 do not fit yet: M5 has to find about 10.

**M3b as built: the slipped track** (`src/game.inc`, `tools/make_tables.py`, decision 68, 2026-12-03). Where sections 2, 4 and 5 disagree with this, this is right:

- **Nothing hangs in a tunnel unless a pit is above it.** Raw beam rolls become plain rail. Where a rail in lane 0 or lane 1 breaks, the broken length hangs in the tunnel directly under it, at the same segment and moving with the pit. In the rail above you jump the pit; in the rail below you duck under the slipped rail. The top rail has pits only, and a double pit drops one piece.
- **The piece is a bent, rusty length of rail** (`$3E`, same as M3's beam) emerging from the rock ceiling under the pit's left edge, bending down into a solid 16-pixel bar at head height (pairs 15 and 14) with four sleeper notches along pair 16, and nothing at 13 or under. Same 203-byte `ObjPics` block as M3.
- **The waiting rule.** A pit rolled in lane 0 or lane 1 (when that lane is clear) queues a waiting break in the upper bits of `jok[ln]` (no new RAM), and keeps both lanes of its pair clear of other objects until both lanes are clear and neither was entered by a junction from the third lane; a junction from the third lane defers the break without dropping it. Waiting pairs fire lane 1–2 first, then 0–1. Quiet segments (36 to 44 and the last four) hold any waiting break until they pass. Lane 0 pits start at segment 24 (so no slipped rail hangs in the cart's starting middle lane before 24); lane 1 pits start at 8, dropping their pieces visibly into lane 2.
- **Per-game counts** (400 segments, unchanged seeds):

| Game | Seed | Pits (L0 / L1 / L2, total) | Pieces (L0 / L1 / L2, total) | Longest quiet stretch (L0 / L1 / L2) | Most junctions |
|---|---|---|---|---|---|
| 1 | `$B2BE` | 24 / 11 / 19 (54) | 0 / 24 / 11 (35) | 47 / 47 / 42 | 27 |
| 2 | `$8F74` | 27 / 14 / 21 (62) | 0 / 27 / 14 (41) | 50 / 22 / 28 | 24 |
| 3 | `$AAE5` | 25 / 14 / 22 (61) | 0 / 25 / 14 (39) | 41 / 31 / 36 | 21 |
| 4 | `$DF20` | 19 / 16 / 14 (49) | 0 / 19 / 16 (35) | 53 / 35 / 45 | 22 |

- **Cost.** 88 bytes of ROM (1,105 free of 4,064), 0 bytes of RAM (107 of 128, stack 8 of 8).

**One lamp, and its fuel is its reach** (decision 69, 2026-12-03). It replaces section 2's "The lantern", "Lives and the mark" and "Status strip", part of section 4's "Light is a mask", section 5's lantern, section 6's lantern drain, section 7's lantern and gem bytes, section 8's "Lantern and masks", section 9's lantern and gem, and stretch item 4:

- **The lantern from Piton rides on the cart,** drawn small at its front, and a run starts with it full. It is the first thing to go if bytes run short.
- **Its fuel is its reach.** Full lights the screen to the right edge. As it burns down the lit stretch ahead of the cart shortens in steps, to a few pixels of the cart's own rail, very dim, at empty. The reach is measured from the cart, so the nudge does not carry it out of its own light.
- **Inside the light,** the rail the cart is on is bright and the other two are dim, by the masks section 4 has. At empty the cart's rail takes the dimmest step as well.
- **Beyond the light is black,** but the signal posts and the fuel show there. Pits, slipped rails and barricades do not. The ghost, in M5, is not dimmed.
- **Fuel replaces the gem,** drawn as a small flame in the lamp's colour where the cart rides through it. It adds a few seconds of light, and any of it relights a lamp that has gone out. The lantern's kind is gone and its rolls make plain rail. There are no hanging lamps and no gems.
- **First guesses, in `tune.inc`:** a full lamp burns about 25 seconds and a flame gives about 5. The model sets them, so that a rider who ignores fuel goes dark about a third of the way in.
- **The pool is the meter.** The strip keeps its four digits and the game number. The pips are dropped.
- **The mark's fourth pip** is "ride out without the lamp going out".
- **Wicks stay** as section 2 has them. They wait for M6.
- **Daylight stays.** Over the last eight segments the light rises to full.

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
| Left, right | Nudge the cart forward and back along its lane |

The cart never stops, and the line runs under it at a speed set by distance alone. Three actions, each for one kind of obstacle. It plays like a rhythm game.

Left and right were to do nothing. The author played M3 and felt he was sitting on a shelf, not riding a track, with nothing to do between obstacles. So right creeps the cart forward along its lane and left lets it back, within 32 pixels in front of its rest place, and with the stick let go it drifts back to rest. Further forward there is less to see ahead. The scroll, and so the distance, the speed and the ghost's place, do not change: the ghost is drawn at the cart's x, so it stays level with you (decision 67).

### The track

The track is made of segments 32 pixels long. In each lane, each segment is one of these.

| Segment | What to do |
|---|---|
| Plain rail | Nothing |
| Gap | Jump |
| Beam | Duck |
| Junction up or down | Press fire as you reach it to change lane, or ride past |
| Lamp fuel | Ride through it for light |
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
| M3b | The slipped track: a piece only under a pit | 1 to 8 |
| M4 | The lamp's reach, fuel, the masks, the warnings, the play-by-ear test | 1 to 8 |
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

Section 0 has the author's answers, given on 2026-12-02.


1. One life, or three?
2. Should the ghost be the last run or the best run, if there is only room for one?
3. Is "fire takes the junction" clear enough without a tutorial, or does the manual carry it?
4. Should running the lantern out end the run, or only blind you?
5. Is 400 segments the right length? A clean run is 70 to 80 seconds.
