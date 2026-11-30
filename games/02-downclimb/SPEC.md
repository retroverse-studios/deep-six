# Downclimb

Deep Six No. 2. Working title: Long Fall.

A cave 16 shafts wide and 16 levels deep. Somebody dug it and gave up, and their shovel is still near the bottom. Getting down is easy, because you can always let go. The game is getting back up with it. You carry a few ropes, and every rope you hang stays where you hung it.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 0. Revised before building, and M1 as built

The handoff brief gives each later spec one pass before its game starts, to fold in what the games before it taught. This is that pass, made on 2026-11-29 with M1 (decision 44). Where a section below disagrees with this one, this one is right.

**From Piton and Soundings:**

- A game has 4,064 bytes, not 4,096: nothing may sit in the last 26 before the vectors (decision 27).
- The status strip is at the bottom, as in both (decision 20). Section 3 had it at the top.
- With no run on, fire starts one, and after a run fire waits for the sound that ended it (decisions 28 and 42). Fire is also the jump, so the press that starts a run must not jump.
- Nothing may cost the player that they could not see or hear coming (decision 28). A long pitch has to look different from a short drop before the climber steps off.
- Rock that stops you and costs only time worked in Soundings (decision 40). The ledges here are the same kind of thing: test the move before making it, and the climber is never drawn inside rock.
- A sound can say which side a thing is on, low for left and high for right (decision 42). The compass ping is a candidate.
- Sound is one count a channel and no tables where that is enough (decision 27).
- Every kernel gets a sweep: random states drawn by Gopher2600 and compared pixel by pixel with what the RAM says (decision 35).
- The game gets a manual, a page with a player, a painted box and a section saying where it sits among the six (decisions 31, 32 and 34). Its first screen is the hatch Soundings ends on (decision 13).
- The climber is the series' figure, the one in Piton, in the same yellow.

**M1 as built** (`src/kernel.inc`), where it differs from sections 3, 4 and 7:

- **The cave is 176 lines: five ledges of 8 lines and four levels of 34.** The fifth ledge is the ceiling, which is the floor of the room above, so the hole or the ladder you came down by is on the screen. Section 3 had four levels of 44 lines and no ceiling. A fall of one level is 42 lines.
- **A ledge shows on 7 of its 8 lines.** The first is spent placing the next level's object and has walls only. It cannot be told from the open space above it.
- **A ledge is 32 columns of 4 pixels in two halves, each with its own pattern from a table of eight.** That is 64 ledges from 40 bytes of table, and the two halves need not match. Section 4 had one pattern a room, mirrored or repeated. The kernel draws ledge lines with the playfield in repeat mode and writes each half as the beam reaches it, six writes a line, as Soundings' gauge does.
- **Each of the five ledges has its own pair of patterns.** Whether a room uses that, or one pattern for all, is M2's to decide with the room model.
- **Walls are 8 pixels, at x 8 to 15 and 144 to 151.** HMOVE is strobed on every line, as in the other two games, and blanks x 0 to 7. Nothing is drawn right of 151, so the picture is the same on both sides. The climber and the objects have x 16 to 136.
- **Either wall can be open on any level,** by a byte a band. A doorway keeps both walls on its bottom line, a sill one line high: the line after it has no time to put a wall back.
- **Each level's object is player 1,** placed on the first line of the ledge above its level: a ladder, a coil, the shovel, a bat or a drip. A ladder reaches up through the ledge over its head. A bat and a drip are the same picture at any height, by moving the pointer, so the drip needs no missile. Section 4 gave the drip missile 0.
- **The rope is the ball,** 2 pixels wide, in the rock's colour, and is on or off a band at a time: from the last lines of the ledge above a level to the first of the ledge below it. A rope down a long pitch is one line through as many bands as it falls.
- **The climber can be at any height,** drawn through a mask as in Piton. His boots rest on the line above a ledge.
- **The strip's 14 bytes are the kernel's scratch while the cave is drawn,** and the game's RAM does not pay for them twice. The climber's and the objects' pictures are in the font's page, so the six pointers Text48 uses keep their high bytes for the whole frame, and only the low bytes are scratch. They are set again on a line of their own after the cave.
- **Collisions are the TIA's latches,** read once a frame under the cave into one byte: the climber against rock, against the rope, and against a level's object.
- **Cost.** The kernel is 400 bytes where section 8 allowed 320, or 415 with its margin. RAM is 65 of 128 for the test, 14 of it Text48's.

**The cave, on the model** (decision 45, `tools/downclimb_model.py`), accepted by the author on 2026-11-29. Where it differs from sections 2, 3 and 5:

- **A room is one level, and the screen shows four.** Section 2 has a room as one screen with four levels of ledge inside it. Getting up through four levels inside every room needs three ladders, and a level holds one object, so a room would have no room for a bat, a coil or the shovel. As proposed a cell of the cave is one level of one shaft: a floor, two walls and one thing. The screen shows four cells of a shaft, one above another, with the floor of the cell above them as the ceiling. The cave is still 16 shafts by 16 levels, 256 cells. It is 64 screens, four tall and sixteen wide, where section 2 had 256.
- **You can see what is under you.** A hole with a floor under it is a short drop. Two or more holes in line are a long pitch. Both are on the screen before you step off, which is what decision 28 asks. A hole in the bottom of a screen never has a hole under it, so the one drop you cannot see the end of is always a short one.
- **A cell's floor is sealed, has a ladder through it, or has a hole.** Section 5 had four kinds, with the long pitch as its own. Here a long pitch is what holes in line make.
- **Every hole in a shaft is in the same place across,** one of six in the left half of the floor or six in the right, by the shaft. So one rope, which is all the kernel has, serves a whole screen: a rope hung at a hole hangs straight down through any holes under it to the first floor that is not one, and the climber can step off it at any floor on the way.
- **A hole is 16 pixels wide, one jump.** Jumping it is how you cross a floor. Missing it is how you go down without meaning to.
- **A ladder goes up through the floor above.** It is the cell's one thing, so a cell with a ladder up has no coil or hazard, and the shovel is put where no ladder comes down.
- **Two hashes of the cell's byte,** with different constants: the first for the floor, the wall and the thing, the second for where across the thing is. Section 5 had one.
- **The hatch is over shaft 10 and the diggers' rope hangs from it** to the first floor. That rope costs the player none of theirs.
- **The proof** (`tools/prove_cave.py`, gate 7) searches where the climber is, which holes have ropes and whether the shovel is held. In the chosen cave the shovel on level 9 comes out with 2 ropes and not with 1, and the shovel on level 15 with 3 and not with 2. Game 1 starts with 3. The coils lying in the cave are not counted on.
- **`tools/find_world.py`** tried 255 constants with the hatch over six shafts and scored the 166 caves that fit. The numbers of the best are in the model.
- **`cave/`** has the map, the two routes the proof found, and three screens drawn by the M1 kernel from the model's bytes.

**The cave and the climber as built** (decision 46), where they differ from sections 2, 6 and 7. The model owns these numbers.

- **A screen is made on a black frame,** the frame after a doorway, a new screen, a rope hung, a coil taken or a life lost.
- **Hung ropes are a list of 12 cells,** not 32 bytes of bits. Coils taken are 4 bytes, a bit each from the second hash.
- **Walking** is a pixel a frame. **A jump** is 19 pixels across and 10 lines high in 19 frames, the way the stick points or straight up. Section 6 had 16 pixels in 20 frames.
- **A hole is 16 pixels wide** and he falls when both boots are over it, 11 places of x.
- **Falling** is 2 lines a frame, with no speeding up. One level is safe and two cost a life. Section 6 had a speed in 8.8.
- **A ladder** is taken from within 4 pixels and **a rope** from within 8, and both are climbed 2 lines every second frame. Section 6 had a line a frame.
- **Down at the lip of a hole** takes the rope there, or hangs one. Level with any floor on a rope, left or right steps off.
- **A lost life** puts him back where he last stood on a floor.
- **A ladder down through the bottom floor of a screen shows in that floor** as three rows of rungs.
- **The climber is drawn cut off** at the top and the bottom of the cave while he climbs from one screen to the next.
- **The strip** is the level, 0 to 15, the ropes and the lives.

**The shovel, the hazards, the clock and sound as built** (decision 47):

- **The shovel** is taken by walking onto it. The strip shows a pip while he has it. Up the diggers' rope to the hatch with it ends the game.
- **A bat** flies at one height, 11 pairs above its floor, and knocks him off a rope he climbs past it. It does nothing on a ladder: a cell has a ladder or a bat, not both.
- **A drip** falls every two seconds, 17 frames from ceiling to floor. All the drips on a screen fall together.
- **A rotten floor** is a patch one hole wide, in the half of the floor without the shaft's hole, at the same place across. Light stones lie on it. Standing on it for half a second, 30 frames, makes it give way, and he drops one level. It is whole again when the screen is next made. Walking straight across is safe. A cell in the bottom level, or with a ladder down through its floor, has none, which leaves 16 (decision 48).
- **The title** is the first screen, waiting, with the ping, and the shovel standing beside the climber. Fire or RESET starts, and the shovel is then where the ping leads (decision 49).
- **The ping** sounds on each new screen, and with the shovel on every level climbed. Its pitch is cells to the goal, across and down; two notes mean nearer than last time.
- **The clock and the mark** show when the game is over, in place of the level, ropes and lives.

## 1. Why this one, and what to stay clear of

Vertical caves exist on the 2600. H.E.R.O. has mine shafts in 8K. Pitfall II has caverns with a coprocessor. Dwarf and CAVERN descend in 4K. None was found with a generated world you can cross in both directions where what you place stays placed.

Stay clear of Pitfall! and Pitfall II in look and content: no jungle, no scorpions, no balloons, no checkpoints with crosses. Stay clear of H.E.R.O.: no helicopter pack, no dynamite, no trapped miners.

The claim to earn: 256 rooms from a 12-byte hash, the player's own ropes remembered in 32 bytes, and a proof that the shovel can always be brought out.

### Why this cart turns round

The series goes through the world and out the far side. This is the one cart that goes down and comes back, and the story has to give it a reason.

The cave is a dead end. Its bottom level is sealed. What you follow down is a ping, and deep in the cave you find it is a beacon, left beside a shovel where the diggers stopped. Pick up the shovel and the beacon goes quiet. Now you can hear the real echo, and it is back near the top, off to one side of their shaft. You carry the shovel up to it, and Undercut starts there.

The rules in section 2 already work this way. The ping leads to the shovel, and once you hold it the ping leads out. Only the names changed. The author accepted this on 2026-11-27, decision 14. The wording of the story is still his.

## 2. Play

### Goal

Find the shovel and carry it back up to the hatch. A clock counts up, and the time decides the mark.

On entering a room you hear the series ping. Higher means nearer the shovel. Once you hold the shovel, the ping tracks the way out.

### Controls

| Input | Action |
|---|---|
| Left, right | Walk |
| Up, down | Climb a ladder or a rope |
| Fire | Jump a short gap |
| Down, at the lip of a drop | Hang a rope and start down it |

### Rooms and edges

A room is one screen. It connects to the room below through its floor and to the room beside it through its right wall. What kind of connection it is comes from the room's own hash.

| Floor edge | Going down | Going up |
|---|---|---|
| Sealed | No | No |
| Ladder | Yes | Yes |
| Short drop | Yes, you land safely | Only if you hung a rope here |
| Long pitch | Only on a rope. A fall costs a life | Only if you hung a rope here |

The wall edge is open or closed.

A rope costs one from your coil count and stays in that room for the rest of the game. You start with a few. More coils lie in some rooms.

So every short drop is a choice. Step off and save a rope, and you cannot come back this way. Hang a rope and you can, but you have one fewer for the long pitch you have not met yet.

### Inside a room

Four levels of ledge. Gaps to jump. One hazard at most.

| Hazard | Effect |
|---|---|
| Bat | Patrols one level. Knocks you off a ladder or rope |
| Drip | Falls from the roof on a timer. Costs a life |
| Rotten ledge | Gives way if you stand on it for a moment, and is whole again when you leave the screen |

Falling further than one level inside a room costs a life.

### Lives, clock and the mark

Three lives. Losing one puts you back where you entered the room.

The mark: one pip for bringing the shovel out. One more for doing it in under ten minutes. One more for under six. One more for losing no lives.

The game number sets your starting ropes to two plus the game number. Left difficulty switch picks the shovel's place: level 9 at B, level 15 at A.

### Status strip

Two digits of level, a blank, the rope count, a blank, and a mark that shows whether you hold the shovel. The clock is shown on the ending screen.

## 3. Screen

| Lines | Use |
|---|---|
| 12 | Status strip |
| 176 | Four levels of 44 lines |
| 4 | The floor edge |

Each level is 18 line pairs of open space and 4 pairs of ledge. The reposition pair for the level's object hides in the first pair of the ledge above it.

PF0 is the shaft wall on both sides. An open wall edge clears PF0 for one level on the right, and the room to the right clears it on the left.

## 4. Kernel plan

The Band kernel with four fixed bands.

| Object | Use |
|---|---|
| Player 0 | The climber |
| Player 1 | The object on each level: a ladder section, a bat, a coil or the shovel |
| Ball | The rope, a vertical line on one level |
| Missile 0 | The drip |
| Playfield | Walls and ledges, mirrored or repeated |

A ladder is a short rung pattern that the kernel repeats down the level by masking the line counter, so a ladder of any height costs four bytes of graphics.

A ladder or rope through a floor edge shows in the bottom level of the upper room and in the top level of the room below.

The ledge patterns come from a table of eight, two bytes each for PF1 and PF2. One hash bit picks reflect or repeat mode, which gives sixteen layouts from sixteen bytes.

## 5. World

A room's identity is one byte: the level in the high four bits and the shaft in the low four. There is no map and no LFSR to step. Moving down adds 16. Moving right adds 1.

`Hash(room)` is a few shifts and exclusive-ors, about 12 bytes of code, and returns eight bits.

| Bits | Meaning |
|---|---|
| 0 to 1 | Floor edge: sealed, ladder, short drop, long pitch |
| 2 | Wall edge on the right: open or closed |
| 3 to 5 | Ledge pattern |
| 6 to 7 | Hazard: none, bat, drip, rotten ledge |

A room finds its top edge by hashing the room above, and its left edge by hashing the room to the left. Both rooms therefore always agree about the edge between them.

Level 0 has no top edge except in the start shaft, which opens to the hatch. Level 15 has a sealed floor everywhere. Shafts 0 and 15 have closed outer walls.

A coil lies in any room whose hash has a set pattern in bits 3 to 7, which gives about 32 coil rooms. The coil's place among the 32 indexes a collected bit.

### Finding a good world

The hash has a constant in it. Different constants give different caves. `tools/find_world.py` tries constants and scores each cave.

- The shovel must be reachable and returnable with three ropes, at both shovel positions.
- There must be at least two different routes.
- At least one route must tempt the player to step off a short drop that cannot be reversed.
- No more than a quarter of the rooms may be unreachable.

The best constant goes into the ROM. This is the same thing the makers of River Raid and Pitfall! did by hand when they picked a seed.

### The proof

`tools/prove_cave.py` does a search over the state of room, ropes held, ropes hung and shovel held. It proves for both shovel positions that a player who starts with three ropes can bring the shovel out, and it prints the shortest route and the fewest ropes.

It also proves each room's inside is passable: every ledge that leads to an edge can be reached from every other edge, with the jump length taken from the game's own table.

## 6. Game logic

| Value | Start | Notes |
|---|---|---|
| Walk | 1 pixel a frame | |
| Climb | 1 scanline a frame | |
| Jump | 16 pixels across, 20 frames | Clears one ledge gap |
| Safe fall | One level, 44 lines | |
| Bat | 1 pixel a frame | |

The climber's position inside a room is in pixels and scanlines. Only falling uses a speed, in 8.8.

Hung ropes are one bit per room in 32 bytes. One bit is enough because a room has one floor edge and so one place a rope can go.

## 7. RAM map

| Group | Bytes | Contents |
|---|---|---|
| Series | 2 | `mark`, `variation` |
| Game | 9 | Frame counter, state, lives, ropes, room, holds-shovel flag, lost-a-life flag, ping pitch, shovel room |
| Clock | 3 | Minutes, seconds, frames |
| Hung ropes | 32 | One bit per room |
| Coils taken | 4 | One bit per coil room |
| Climber | 7 | x, y, fall speed in 8.8, mode, facing, fall distance |
| Room | 6 | The four edges, ledge pattern, hazard |
| Levels | 12 | 4 slots of x, packed position, kind |
| Drip | 2 | x, y |
| Kernel scratch | 10 | Two sprite pointers, two graphics bytes, counters |
| Sound | 4 | Effect index and timer, pattern step, ping timer |
| Scratch | 3 | Shared temporaries |
| **Total** | **94** | |
| Stack | 6 | |
| **Free** | **28** | |

Text48's pointers overlap the kernel scratch and two temporaries.

## 8. ROM budget

| Part | Estimate | With 30 percent |
|---|---|---|
| Frame, reset, switches | 110 | 145 |
| Band kernel with ledges, ladder and rope | 320 | 415 |
| Text48, font, status | 190 | 250 |
| Hash, room build, neighbour edges | 180 | 235 |
| Climber: walk, climb, jump, fall, land | 300 | 390 |
| Ropes: hang, climb, bits | 120 | 155 |
| Hazards | 150 | 195 |
| Compass ping | 30 | 40 |
| Shovel, exit, clock, states, title, ending, mark | 300 | 390 |
| Sound | 170 | 220 |
| Sprites and ledge patterns | 95 | 125 |
| **Total** | **1,965** | **2,560** |
| **Free of 4,096** | **2,131** | **1,536** |

## 9. Sound

| Channel | Use |
|---|---|
| 0 | Footsteps, jump, landing, rope hung, coil, shovel, life lost |
| 1 | The compass ping on entering a room, and a slow drip between |

The compass routine is the same one Piton uses.

## 10. Stretch list, in order

1. Climbing frames for the ladder and the rope.
2. A second shovel position per switch setting, picked by the right difficulty switch.
3. Water in the lowest level's rooms that rises slowly once you hold the shovel.
4. A bat that follows you one room.
5. Coils shown on the ending screen as a count of ropes left.

## 11. Milestones

| No. | What exists at the end | Gates |
|---|---|---|
| M1 | Fixed Band kernel with ledges, the climber, one object per level, a rope. Done 2026-11-29: section 0 | 1 to 6, and the sweep |
| M2 | Hash, room build, room changes in four directions. Done 2026-11-29: section 0 | 1 to 6, 8 |
| M3 | `find_world.py` and `prove_cave.py`, a chosen constant. Done 2026-11-29: section 0 | 7 |
| M4 | Walk, climb, jump, fall, ropes, coils. Done 2026-11-29: section 0 | 1 to 8 |
| M5 | Hazards, shovel, compass, clock, states, mark. Done 2026-11-29 but the rotten floor: section 0 | 1 to 8 |
| M6 | Sound, title, ending, stretch items. Sound, title and ending done 2026-11-29: section 0 | 1 to 8 |
| M7 | Release candidate on hardware, manual drafted | 9, 10 |

## 12. Changed from the concept

| Concept said | Spec says | Why |
|---|---|---|
| One shaft, a reversible LFSR for up and down | A 16 by 16 grid from a hash | A single shaft has no routes to choose between, and the hash is smaller than the two LFSR steps |
| You can climb back up and the world stays consistent | You must climb back up, and your ropes are part of the world | Going back needed a reason |
| A hidden treasure at a depth the game hints at | A shovel, and the ping tells you how near it is | A hint the player can hear costs 30 bytes. The shovel is what Undercut digs with |
| Ropes, ladders, acid drips and bats | Kept | |
| Pitfall turned 90 degrees | A rope-economy game | It should be its own game, not another one rotated |

The concept's single shaft is the fallback. If the grid costs more than expected, drop the wall edges and the game becomes one shaft of 16 rooms with the same rope rules.

## 13. Open questions for the author

1. Is a thinking game right as the second cart, between two action games?
2. Should the clock count up, or should there be a lamp that runs down?
3. Three starting ropes at the least. Too kind?
4. Does the player need a map in the manual, or is drawing one part of the game?
