# Decision log

The live record of what is settled and what is not. Add to it. Do not rewrite history in it.

"Accepted" means the author chose it. "Proposed" means the specs assume it and the author has not yet said yes.

## 1. The series is The Deep Six, and the six titles

**Status:** Accepted, 2026-11-27.

| No. | Title | Working title |
|---|---|---|
| 1 | Low Pull | Terminal Velocity |
| 2 | Soundings | Undertow |
| 3 | Downclimb | Long Fall |
| 4 | Rail Ghost | Rail Ghost |
| 5 | Undercut | Undermine |
| 6 | Piton | Tether |

Four working titles collided with existing games, three of them in the same theme. The evidence is in `01-feasibility-review.md`, section 6. No trademark search has been done.

**Changed by decision 12, 2026-11-27.** Low Pull is retired and the order is new. The table above is the record of the first choice. The current one:

| No. | Title | Working title |
|---|---|---|
| 1 | Soundings | Undertow |
| 2 | Downclimb | Long Fall |
| 3 | Undercut | Undermine |
| 4 | Piton | Tether |
| 5 | Rail Ghost | Rail Ghost |
| 6 | Updraft, not final | Updraft |

**Changed by decision 16.** Game 6 is Cloudbase. Updraft is its working title.

## 2. One repository for the series

**Status:** Accepted, 2026-11-27.

`retroverse/deep-six/`, laid out like `stellas-evolution`: shared documents in `docs/`, one folder per game in `games/`, shared code and tools in `shared/`, the web site in `hub/`. The games share an engine library, the test tools, a manual pattern and a hub, so six separate folders would mean six copies of each.

## 3. The six games are one linked descent

**Status:** Accepted in outline, 2026-11-27. Details proposed.

The author chose a continuous story across the manuals, a web hub with a map and browser play, and a result in each cart that sets the start of the next.

Proposed details, in `02-series-bible.md`: the mark of one to four pips, the game number as the carry, `$80` and `$81` as fixed addresses, and the story beats. The story is the author's to rewrite.

**Questioned by the author later on 2026-11-27:** is linking all six trying too hard? Under review. Until it is settled, do not build the carry between carts or the hub's RAM link. Two strains showed up while the specs were written. Low Pull is in the set mainly to give the story a top, and Piton runs sideways, so it needed an invented reason to sit at the bottom of a descent.

**Also questioned:** Low Pull's skydiving mechanic feels done before. It has been, in 2K and in 4K. Whether to cut, swap or keep it is open.

**Settled in part by decisions 12 and 13.** The story is now the trip through the world. Low Pull is cut. The carry between carts and the hub's reading of RAM are still on hold, and the specs no longer mention the carry. Each cart's game numbers stand on their own.

## 4. Piton is the pilot

**Status:** Accepted, 2026-11-27.

No grapple game with momentum was found on the 2600 at any size, and Piton's kernel is the least risky of the three. The cost of the choice is that Piton does not exercise the Band kernel, which four of the other five games use.

After decision 12 Piton is game 4, the centre of the trip. It is still the pilot.

## 5. What "plain 4K" means

**Status:** Proposed.

4,096 bytes, no bankswitching, the console's 128 bytes of RAM, NTSC at 262 lines, one joystick, no SaveKey. Listed in `03-engine-spec.md`, section 1. It follows Stella's Evolution decision 42.

## 6. Three kernels replace the original scaffold

**Status:** Proposed.

Band, Cave and Grid. The original scaffold did not assemble, tore sprite 1, and could show two sprites. Measured in `01-feasibility-review.md`, section 7.

## 7. Documented opcodes only in version 1

**Status:** Proposed.

The cycle counter knows only the documented 151, and the Flashback 2 lacks some of the others. `LAX`, `SAX` and `DCP` can be allowed later by a new decision if a game is short of bytes.

## 8. Every generated world is proved, and the proof is a build gate

**Status:** Proposed.

Each game has a tool that walks the whole generator and fails the build if any part of the world cannot be passed. It follows Stella's Evolution decisions 14 and 32.

## 9. One game at a time, and say how it was made

**Status:** Proposed.

Announce the series when the first cart is finished and has run on a console. Space the releases. Use the disclosure wording from Stella's Evolution decision 43 everywhere. The reasons are in `01-feasibility-review.md`, section 5.

**Author's note, 2026-11-27:** awards are not a goal of this project. Building one game at a time still stands, for build reasons. The timing gates stand because they are what makes a cart hold a picture on a real console.

## 10. The hub talks to its emulator through three functions

**Status:** Proposed, untested.

Load a ROM, read a RAM byte, set a switch. Stellerator-embedded first, Javatari.js as the fallback. Nothing here has been run.

Reading a RAM byte belongs to the carry, which is on hold under decision 3. Until that changes the hub needs two functions.

## 11. Design changes from the concept document

**Status:** Proposed. Each is explained in its game's spec under "Changed from the concept".

- Soundings hides walls by colour and never blanks them, so that they can still be hit.
- Soundings has no shooting and no lives. Oxygen is the only meter.
- Undercut has different left and right playfield halves, moves by whole cells, and allows one thing per row.
- Undercut turns long falls into diamonds.
- Downclimb is a 16 by 16 grid from a hash, not one shaft from an LFSR, and the player must come back out.
- Rail Ghost's ghost is the player's last run.
- Piton's roof is a random walk in RAM, and rotten rock is the lower two rows.
- Low Pull ends on a barge and is played as three jumps. Low Pull was retired by decision 12. Its spec is kept in `docs/reference/low-pull-spec.md`.

## 12. Go through the world and come out the far side

**Status:** Accepted by the author, 2026-11-27, as option A below with Updraft as the sixth game. It changes the order in decision 1 and replaces the story in decision 3. The notes under "Done on acceptance" say what changed in the files.

The author's idea: dig all the way through the world and come out the other side, so the second half of the trip rises.

What it fixes:

- Piton runs sideways. At the centre of a world there is no down, so a ring of chambers is the right shape for the middle game. It no longer needs an invented reason.
- The series ends in daylight on the far side, not at the bottom of a hole.
- The sky can come last, as a rise. That answers the doubt about a skydiving game.

Two ways to fill the six places:

| Place | A: cut Low Pull, add a rise | B: keep all six |
|---|---|---|
| 1 | Soundings, the sea, down | Low Pull, the sky, down |
| 2 | Downclimb, the shaft, down | Soundings, the sea, down |
| 3 | Undercut, the rock, down | Undercut, the rock, down |
| 4 | Piton, the centre, around | Piton, the centre, around |
| 5 | Rail Ghost, a mine dug from the far side, out | Rail Ghost, a mine dug from the far side, out |
| 6 | A new game, up into the far-side sky | Downclimb turned over, a shaft climbed up |

What it bends: Downclimb is built around climbing back out on the ropes you hung. A through trip never goes back. In A it needs a new reason to return, or it becomes one way and loses its best idea. In B it has to be redesigned as a climb up.

Place 6 in A has no design. Two ideas, each checked by one web search that found nothing like it: soaring on rising air with no engine, and rising through the far-side sea in a bubble that grows as the pressure drops. The balloon idea is dead. Sky Patrol, an unreleased Imagic game, is a balloon you cannot steer.

The hub map becomes a world cut in half, with the path going in one side and out the other.

**Added later on 2026-11-27.** The author asked whether it is six games or five, and whether there is a natural story.

Proposed sixth game for option A, working title Updraft: Low Pull turned over. Keep the canopy and the wind bands from the Low Pull spec, drop the free fall and the ripcord, and go up. The figure launches from the far-side mine mouth and gains height only in rising air. Two more searches found no 2600 game about rising air. The nearest thing found is the hang glider in Ewok Adventure, an unreleased 1983 prototype, where the stick sets dive and climb. No spec exists and the name has not been checked.

Proposed story, in three acts of two carts:

1. Something answered. A survey ship's ping comes back twice. Soundings follows it down the trench to a hatch. Downclimb goes down the dry shaft under it, where someone has cut ledges and left a rope that is not old.
2. The turn. Undercut digs past the end of the shaft. Piton breaks into the Hollow at the centre, where nothing falls. Halfway round the ring the echo is behind you. It was never coming from the centre. It was coming through it.
3. Out. Rail Ghost rides a mine that somebody dug toward you from the far side. Updraft climbs out of it into daylight. Up there a ship is taking a sounding, and you answer it. On their chart you are the second echo.

This would be a fourth ending beside the three in `02-series-bible.md`, section 3. The story is the author's to rewrite.

**Done on acceptance, 2026-11-27.**

- The game folders were renumbered to the new order. Low Pull's spec moved to `docs/reference/low-pull-spec.md`.
- `02-series-bible.md` and `README.md` were rewritten. The engine, verification and handoff documents were updated where they named Low Pull or the old order.
- `games/06-updraft/SPEC.md` was written.
- Every sentence that tied a cart's game number to the mark from the cart before was removed from the specs.

One correction to the story above. "Where nothing falls" was wrong, because Piton has gravity and a pit. The Hollow is a ring around the centre. Its roof is the outside and its pit is the middle, so down still exists and there is nowhere deeper to go. You enter and leave through the roof, and leaving is the start of the way up. The series bible has this version.

A deeper search for Updraft's prior art ran before the spec was written. It found no 2600 game that climbs on rising air. It also found that Ewok Adventure is 8K and has patches that boost your height, which its designer called thermals. The search could not open AtariAge's forums or store catalogue.

## 13. One world, and the feel of a modern game

**Status:** The goal is the author's, stated 2026-11-27. The rules under it are proposed. No game spec has been checked against them yet.

The author wants a player to feel that each cart is part of a bigger world, and wants the games polished to feel modern.

This decides what the link between carts is for. It is one person, one world and one trip. It is not saved data. The carry in decision 3 stays on hold.

Proposed rules:

- One figure. The same small figure appears in every cart, in the same colour, and is never named on screen. In Soundings and Rail Ghost the figure rides in a vehicle.
- The same world every time. Each cart's world comes from a fixed seed, so places can be learned, named in the manual and found on the hub map.
- Every cart ends. The world is finite and has a last screen. No cart loops back to the start with faster enemies.
- The last screen of one cart is the first screen of the next, with the same colours, shapes and sound.
- Playing again takes one press and under a second.
- Movement has weight. Where the player moves freely, speed builds and decays through a fraction byte. A game that moves by cells is exempt.
- A press that is a few frames early or late still counts, wherever a press has to land on a moment.
- No flicker the player has to forgive. The generator does not place two things where the kernel can draw one, and the world proof checks that.
- The picture changes as you go. Colour follows depth, so a screenshot shows how far in you are.
- The first part of every world teaches. Each rule appears once, alone, before it is combined with another.

Each rule costs tens of bytes, not hundreds. None has been costed game by game.

## 14. Downclimb keeps its return trip

**Status:** Accepted, 2026-11-27. The author kept the return trip, with the shovel as its reason.

A trip through the world never goes back, and Downclimb is built around going back. Making it one way would remove the ropes that stay where you hang them, which is the best idea in the game.

So the return stays and the story gives it a reason. The shaft is a dead end that somebody dug and abandoned. The ping you follow down is their beacon, lying beside their shovel. Pick up the shovel and you can hear the real echo, back near the top and off to one side. You carry the shovel up, and Undercut digs from there.

The rules did not change. The ping already led to the thing you fetch and then led out. The relic was renamed the shovel.

The other choice is a one-way descent. It is simpler and it fits the trip better, and it costs the game its rope memory.

## 15. Updraft's design

**Status:** Proposed, 2026-11-27. The spec is `games/06-updraft/SPEC.md`. Decision 16 renamed the game Cloudbase, and the spec is now `games/06-cloudbase/SPEC.md`.

- Lift is never drawn. The player finds it with a variometer that beeps faster in stronger lift, with the tilt of the wing, and in two of the five layers with birds.
- The sky is 256 bands in 16 stages. Each stage has one column of rising air, and columns overlap by 6 bands so that the player has to cross from one to the next.
- A band's contents come from a hash of its number, so the world scrolls both ways. Low Pull and Soundings only scroll one way.
- Daylight is the only meter. A missed crossing costs time, and nothing kills the pilot.
- The title is not settled. A browser paragliding game is already called Updraft.

It claims a climb that can be flown by ear, and has a harness test for that claim, as Soundings does for its dive.

## 16. The sixth game is called Cloudbase

**Status:** Accepted, 2026-11-27.

A browser paragliding game is already called Updraft, and about a dozen small games share the name. No game was found with the bare title Cloudbase. Cloudbase Prime is a 2017 PC shooter, and a skydiving logbook app is called Cloudbase.

Cloudbase is the height where rising air turns into cloud. In the game it is at 10,600 feet, where the last layer starts.

Cloud Street, Ridge Lift and Top Out were the other candidates. The check is in `01-feasibility-review.md`, section 6. No trademark search has been done.

## 17. Undercut and Rail Ghost each have a finish

**Status:** Accepted, 2026-11-27. The two lengths are proposed.

Both specs had a world with no end. The trip needs Undercut to arrive at the Hollow and Rail Ghost to come out of the mine.

- Undercut's dirt ends at row 1,000. The rows below are open and black. Dig through the last row and the digger falls into the Hollow. The fourth pip is for breaking through. Digging straight down takes about seven minutes.
- Rail Ghost's line is 400 segments. Over the last eight, every lane's light rises to full. The second pip is for reaching daylight and replaces the one for 250 segments. A clean run takes 70 to 80 seconds.

Each cost about 20 to 30 bytes in the ROM budgets. Both lengths should be tuned in the game's model with the author.

Rail Ghost's ghost holds 64 junctions. Its proof tool now reports whether a 400-segment run can pass more than that.

## 18. The ending

**Status:** Accepted, 2026-11-27. The wording in the manuals is still the author's to write.

The far side was sounding too. Each side heard the other's ping and started digging. Cloudbase ends above the cloud, where something is taking a sounding, and you answer it.

The three endings it was chosen over:

- It is your own first ping, still on its way.
- It is the last expedition, which is also you.
- Nothing is stated, and the last cart ends on the sound.

What is taking the sounding above the cloud is still open.

## 19. What M0 settled

**Status:** Proposed by the implementer, 2026-11-27. Each is small and each changed a document.

- RESET keeps `variation`. The engine spec said reset clears all RAM, which would undo SELECT every time a game starts.
- VSYNC is raised straight after a WSYNC, and gate 4 now fails a frame whose VSYNC on or off lands after cycle 10. M0 found that the original scaffold raised it later in a line. Then the harness counted 261 lines, Gopher2600 counted 260, and the review's figure of 262 was wrong. Fixed in the review, the engine spec and the verification spec.
- Gopher2600 is built from source. The release download is rejected by Gatekeeper and hangs. `shared/tools/get-gopher2600.sh` pins v0.57.2.
- The status strip returns part of the way into the first line of the game's 180. Every kernel needs a setup line first anyway.
- `make gates` runs the walk and 20 seeds of 5,000 frames, which is the 100,000 the verification spec asks for, in about a minute on 8 cores. `make quick` runs 20 seeds of 1,000.

The harness in `shared/tools` is a port of Stella Was Alone's `headless.py`. The port put in one fault the original did not have: it charged accumulator shifts two extra cycles. The gates found it on the first run, because the status strip's stores came out late. `shared/tools/selftest.py` now checks that each gate fails when it should.

## 20. Piton's M1: the Cave kernel as built

**Status:** Proposed by the implementer, 2026-11-27. Each point changed a spec, and each was measured.

- The status strip is at the bottom of the screen. The strip moves both players, and the kernel needs five objects placed before it starts. With the strip at the top, two lines of the play area would go to placing the players.
- The play area is 89 pairs, not 90. Line 40 is a black set-up line and line 219 a black clean-up line, so the pit is 5 pairs.
- `HMOVE` is strobed on every line, not every line A. On line A only, the left edge would be a comb.
- Player 0 and the ball use vertical delay, and the missiles use the stack trick, so every object changes at the start of line B. Piton's spec, section 4, has the rest.
- The kernel is two blocks, each starting a page. The other two page-bound blocks, Text48 with the font and the kernel's tables and sprites, come straight after, and the rest of the code follows with no gaps. 2,246 bytes are free.
- The picture is prepared after the strip: the rope's arithmetic in overscan, the placing of the five objects in vertical blank. Overscan's timer is 34, because the strip ends overscan's first line late. `frame.inc` lets a game set its own.
- The stack reserve is 8 bytes. Overscan nests three calls deep.
- The ball and the missiles are placed one pixel to the right of a player's x. The rope sweep measured it: one-pixel ropes land exactly on the true line 2,369 times in 2,504.

M1's test, `make sweep`: Gopher2600 draws 200 ropes, from vertical to 7 pixels a pair and 98 of them leaning left, and every one is on the true line to within a pixel, unbroken, and meets the climber's hands.

**The harness had three more cycle faults, all from the original tool.** It charged PHA, PHP, PLA and PLP 2 cycles, and JMP absolute 4. They are 3, 3, 4, 4 and 3. Gate 5 found the first. The self-test now runs all 151 opcodes against the data sheet's table, including branches taken and pages crossed, so a fault of this kind cannot come back unnoticed. `stellas-evolution/games/01-stella-was-alone/tools/headless.py` has the same table and has not been fixed.

## 21. Piton's M2: what the physics model found

**Status:** Answered by the author, decision 22. The model is `games/04-piton/tools/piton_model.py`, in the ROM's integer arithmetic. `make model` draws the pictures and writes `build/model/report.txt`.

What works with the spec's numbers:
- A free swing keeps its size to within 4.1% a minute at every rope length and every size of swing. The 33-entry sine table is good enough. A finer table and rounding to nearest gets 3.3%, for 32 more bytes, and is not needed.
- A full swing takes 0.9 s on a 12-pair rope and 2.1 s on a 56-pair one.
- Pumping with the swing builds a full swing from a dead hang in 5 to 7 seconds.
- From a hanging start, a player who pumps and lets go on the forward swing can cross the M1 room. The quickest found takes 2.8 s.

What does not, and needs the author:
1. **No swing can start from the floor.** Standing hands are at pair 66 and the solid rock's underside at pair 8, 58 pairs up. The longest rope is 56, and a 45-degree throw needs 1.375 times the height. With a longer rope a straight-up throw holds, but the climber is already standing, and the spec has no rule for being tied on while standing. The implementer's recommendation: let a throw hold while you stand, so that holding up reels in and lifts you off, and walking off a ledge swings you. That needs the longest rope to be about 64 pairs and a small arctangent table, about 40 bytes. The other way is to raise the side ledges to about pair 46, so that a 45-degree throw from a ledge reaches rock.
2. **Landing too hard is too easy.** At the spec's 3.0 pairs a frame, 16 of 28 releases from one 40-pair swing are fatal, and 58 of 195 in the crossing search. At 4.0 it is about one in ten.
3. **Reeling in is a very strong pump.** From a 56-pair rope swinging 30 units, holding up reaches the swing limit within one swing. That may be the skill the game is about, or it may be too much. Scaling by 1/32 a pair instead of 1/16 would halve it.

The model also found and fixed one fault of its own: the press that lets go of the rope also threw a new piton in the same frame.

## 22. Piton: starting from the floor, landing, and climbing the rope

**Status:** Settled by the author, 2026-11-28, on decision 21's three points.

1. **A throw holds while you stand.** The author took the recommendation. Standing tied on is a new state: walking pays the rope out, up climbs and lifts you off, walking off a ledge swings you, and fire lets go. The longest rope is 64 pairs, so a straight-up throw from the floor reaches the solid rock. The implementer added one rule of their own: swinging down onto floor leaves you standing tied on, so the rope is never lost by accident and fire is the only way to let go.
2. **Landing limit raised to 4.0 pairs a frame.** In the M2 pictures no release from the 40-pair swing is fatal now, against 16 of 28 at 3.0. In the crossing search, 76 of 1,920 attempts are. That may now be too forgiving. Play in M3 will tell, and 3.5 is the step back if so.
3. **Reeling stays at full strength, as the skill.** The author asked whether a player would find it. The model shows reeling only helps with the right timing: climb within 8 units of the bottom and slide down at the turning points. Done that way, on a 56-pair rope it builds a 40-unit swing in 5.2 s, against 2.9 s for left and right and 2.4 s for both. Done at the wrong moments it does nothing. How a player finds it:
   - Up on a rope means climb. Everyone tries it in the first minute, and a shorter rope visibly swings faster. The controls call it climbing, not reeling.
   - It is how a child pumps a playground swing: stand at the bottom, sit back at the ends. Many players already know the rhythm.
   - The rope's creak rises in pitch with the swing's speed (SPEC.md, section 9), so a player hears a good rhythm working.
   - Left and right always work, so nobody is stuck before finding it. The room proof in M4 should prove the first rooms crossable with left and right alone, and leave reeling for the wider gaps later.
   - The manual says it in one line: climb as you pass the bottom, slide down at the ends.

With the new numbers, the quickest crossing of the M1 room from the floor, found by search, takes 2.8 s: throw straight up at the ledge's edge, walk off, swing back, pump once, let go on the forward swing.

Cost in the ROM, estimated: the arctangent table (33 bytes), two more `KTab` entries, and about 60 bytes for the new state. RAM: none.

## 23. Piton's M3: the physics in the cartridge

**Status:** Done by the implementer, 2026-11-28. Gate 8 holds the ROM to the model, frame for frame. Points 1 and 6 are for the author to know about; none changes what the author decided.

1. **The model changed in small ways, so that the ROM can follow it.** The model owns the physics, so each change was made there first and the pictures in `make model` were run again. The crossing from the floor still takes 2.8 s.
   - A piton that holds makes the rope as long as the distance from the hands, at the angle it really lies, whether you stand or fly. This replaces the fixed 45-degree rule.
   - You throw the way you face, on the ground or in the air, or straight up while up is held. Letting go of the rope turns you to face the way you fly.
   - The frame a piton holds, it only ties you on. The swing starts the next frame.
   - Swing speed is limited to 7 angle units a frame, so every number fits 16 bits. Only climbing hard on a fast swing reaches it.
   - The speed you let go with is worked in sixteenths of a pair a frame. Sideways speed turns into swing speed through a 53-byte table of 2624 / L. Both are the old formulas to within a rounding.
   - Division rounds toward zero.
2. **M3's room leads back into itself.** Leaving by a side brings you in at the other side, with your speed. On the rope, the frame your hands pass the side you are off the screen, and the next frame the rope lets go. M4 will build the next chamber in that frame. A death stands you up again on the left ledge 64 frames later. M5 replaces that with lives.
3. **Frame order.** Vertical blank makes the picture: the rope, the pointers and the five objects. Overscan reads RESET and moves the climber. SELECT and the clock moved to vertical blank. The frame RESET is pressed builds everything afresh, and the climber does not move.
4. **Cost.** The costliest frame is a piton holding in mid-air: 1,661 cycles, 22 lines. A plain rope frame is about 1,085. To get there, the physics reuses the sine from the last placing for gravity, and each rope frame does three 8 by 8 multiplies. `Mul8` is now unrolled, at about 115 cycles. Overscan keeps at least 6.5 lines spare, vertical blank 3.1.
5. **Gate 8 exists**, as `games/04-piton/tools/gate8.py`, in `make`. Two players, one random and one that plays the game, run 24 runs of 3,000 frames. After every frame, the climber's whole state and the roof's rock must match the model. The gate also fails on a timer overrun, a frame that is not 262 lines, or the stack past its 8 bytes. `--mutate` checks the checker: changing the pump strength, the landing limit or the speed limit in the model alone makes it fail.
6. **ROM is the risk.** The physics takes about 1,700 bytes with its tables. The spec budgeted about 900. 577 bytes are free, after small helpers were moved into the gaps the kernel's pages leave. The spec's estimate for M4 to M6 is 900 bytes, or 1,165 with margin. The plan:
   - Make the rope's set-up and the physics smaller as M4 goes, with gate 8 as the safety net.
   - Measure again at M4's end.
   - If it is still short, the author chooses what to trim from M5 and M6. The stretch list was always optional.
   - An 8K cartridge would break the series rule, so it is not on the list.
7. **M1's tests still run.** `make sweep` and the two M1 pictures use a test ROM built with `ROPETEST`, which keeps M1's frame order and its test pattern. Both pass unchanged, so the kernel is as it was.

## 24. Piton's M4: the rooms

**Status:** Done by the implementer, 2026-11-28. Points 1, 3 and 4 change the spec.

1. **Rooms are always mirrored.** The spec let a seed bit choose a copied right half. The kernel reflects the whole playfield, floor and all. A copied roof over a mirrored floor needs a write to CTRLPF between the roof and the floor in every frame, and the cave loop has no cycles for it. Bit 0 of the room byte is free again.
2. **The roof** is a random walk over 20 columns of 4 pixels, from a second LFSR (taps $E1, a different sequence from the room byte's $B8, so neighbouring rooms do not share shifted roofs), seeded with the room byte XOR $5A. Each column is 0 to 4 rows deep.
3. **A chimney is one column wide**: the column after one is always 1 deep. The first full proof found 13 of 510 crossings impossible, all in rooms with long stretches of open sky over a pit. The spec says to fix the generator, not the room, and this is the fix. With it, all 510 crossings are found.
4. **The floor** has 16-pixel ledges always, and by bits 1 and 2: solid, a pit 48 pixels wide, a pit 96 wide, or nothing between the ledges, 128.
5. **A room change takes a frame of its own.** Crossing a side wraps x at once and marks the change. The next frame builds the new room, about 1,500 cycles, and does nothing else, and a piton in flight is lost. On the rope, the hands spend one frame past the side, the rope lets go the next, and the room is built the one after. The climber is hidden from crossing to arrival, two or three frames.
6. **A new game starts in room $BA**, not $01, which has a solid floor. $BA has a narrow pit, bare solid rock right over the ledge's edge, where a first throw straight up holds, and rotten humps to break. RESET starts one room back with the change pending, so the first frame builds room $BA like any room. That also keeps RESET's frame inside overscan.
7. **A new climber stands at x 12**, not 8 or 20. The kernel's HMOVE on every line blanks the leftmost 8 pixels, so at 8 half the climber was hidden. Nothing can be seen in that strip, which matters for room design.
8. **Gate 7 exists**, as `tools/prove_rooms.py`, in `make`. It runs a best-first search over the moves a player makes, from standing on the entry ledge, in the model.
   - It finds all 510 crossings in about 3 seconds, the longest in 1,032 frames.
   - Each winning input is replayed from the start on a fresh model before it counts.
   - The inputs are kept in `build/proof.json` with the model's hash.
9. **Gate 8 grew.** It now also replays 48 of gate 7's crossings on the ROM: the 24 longest and a spread of the rest. It also runs four hard swings from the rope, which reach the speed limit. In all, 102,324 frames are identical to the model.
10. **Cost.** ROM 314 bytes free, RAM 106 of 128. Overscan keeps at least 5.5 lines spare, vertical blank 2.1.
11. **Left for M5:** the hazard bits (3 and 4), the relic bits (5 to 7), the room index and the echo's distance.

## 25. Piton's M5, first half: the run

**Status:** Done by the implementer, 2026-11-28. Points 2 to 4 settle questions the spec left open; the author may want to change any of them.

1. **What is in.** Three lives; the clock counting down from 6:00 to 9:00 by game number; 32 relics, one in each room whose top three bits are 101, hanging in the middle of the room; the echo's room, a void with the rail end hanging from the roof; and the mark at the end.
2. **States.** Power-on and SELECT wait for RESET. Waiting, the room shows, and the strip shows the game number, a pip for the left difficulty at A, and the clock to come. During a run the strip shows the relics, a blank and the clock, or the lives as pips between lives. Once the run is over, everything stops and the strip shows the game number and the mark as pips. The mark byte, $80, is 0 until a run ends, as the series bible has it.
3. **The echo's side.** It lies to the right in games 1 and 3 and to the left in 2 and 4, 32 rooms away at B and 64 at A. Until the compass ping exists in M6 there is no other way for a player to learn the side, so it is fixed by the game number for now.
4. **The mark** counts one pip each for reaching the echo, two minutes or more left, six relics or more, and no life lost, with at least one for any finished run. The spec lists the four pips but not what a run that never reaches the echo gets.
5. **Losing a life** puts you on the ledge you entered the room by, facing in.
6. **The first room, $BA, holds a relic.** That was not chosen, but it suits a first room.
7. **Gate 7 grew.** It also proves that all 32 relics can be collected and that the rail end can be reached in each of the four rooms the echo can be in, entering from either side.
8. **Gate 8 grew.** It replays 16 relic and 8 rail-end proofs on the ROM, and the random player now presses SELECT and moves the left difficulty switch.
9. **Making room.**
   - The rope set-up shares Text48's bytes, as the physics already did, so the strip is now made last in vertical blank.
   - The mask table lost 10 bytes that are never read, and the sprites share their blank rows with it and with each other.
   - Swing speed from sideways speed now uses `KTab` instead of a 53-byte table.
   - That last change is less exact on short ropes: `KTab` steps every 4 pairs, so the error is up to 25% at 13 to 15 pairs. But it matches gravity's own rounding at that length.
10. **Cost.** ROM 48 bytes free, RAM 104 of 128. Overscan's tightest frame keeps 2.8 lines spare, vertical blank's 1.9.

## 26. Piton: room for the bat, the drip and the falling rock

**Status:** Done by the implementer, 2026-11-28, at the author's request for one last pass. All three hazards are in. 133 bytes are left for sound.

1. **The shrinking pass took the ROM from 48 bytes free to 270.**
   - **The arithmetic works on sizes and puts the sign back.** Letting go, starting a swing and gravity each multiply 8 bits by 8, so the 71-byte signed multiply is gone. Left and right are now exact mirrors. Free swings drift at most 3.0% a minute, against 4.1% before.
   - **The rope set-up uses the anchor's pair.** An anchor is always at pair 4 or 8, so two multiplies became shifts and the ball's position fits a byte. The 200-rope test still passes to the pixel.
   - **The roof walk** keeps its generator in the accumulator through both bits: smaller and faster.
   - **The head bump** tests the rock at the hands. It used to scan the roof.
   - **SELECT makes a new game that waits**, so the waiting strip is the playing one, and the strip no longer shows the game number. The clock to come, 6:00 to 9:00, shows which game it is.
   - **Gate 8 compares each value only in the modes that use it**, which lets the ROM use dead bytes as scratch.
2. **The falling rock and the drip are one mechanism**, 76 bytes: missile 1, a pair a frame, from where your piton broke rotten rock or, in a room with a drip, from the top of the screen each time the clock's second turns with none in flight. That comes to one every two seconds. The author asked what feels natural: there is no water elsewhere in the game and the pit reads as lava, so the drip is a trickle of grit.
3. **The bat**, 48 bytes: player 1, back and forth a pixel a frame at one height, its place worked out from the frame count, so it needs no RAM. It knocks a climber off the rope and troubles nobody else. The spec's push while walking is dropped: the bat flies well above a walker's head.
4. **Quiet rooms.** A relic's room and the echo's have no bat and no drip. The first room is a relic's, so a new game starts quiet. Of the other 223 rooms, 56 have a drip, 56 a bat, 56 both and 55 neither.
5. **Dying is once.** A second hit while already dead takes no second life.
6. **Gate 7 with hazards.** All 510 crossings, 64 relic runs and 8 rail-end runs are found. The search waits for hazards to pass and remembers where they are. One room, $1F, needed 14,077 states, so the limit is now 60,000.
   - **Why one starting moment is enough.** Each proof starts at one moment of the clock. The entry ledge is safe to stand on, and the hazards repeat every 32 seconds, so from any moment a player can wait there for the proof's.
7. **Gate 8 with hazards.** Twelve new runs walk into each hazard: standing under a drip, breaking rock overhead and standing still, hanging at the bat's height. Without them the ordinary runs lost no life to a rock and met no bat, so those paths were not compared at all. Now 118,222 frames are identical, with 10 lives lost to rocks and 9 knocks by bats. Changing the bat's height, the climber's height, the speed limit or the landing limit in the model alone fails the gate.
8. **Cost now.** ROM 133 bytes free, RAM 105 of 128. Vertical blank keeps 5.8 lines spare, overscan 2.9.
9. **Held in reserve** if sound needs more:
   - A looped multiply, about 50 bytes, at about 45 cycles a multiply.
   - Landing on a ledge from its side, about 12 bytes.

## 27. Piton's M6: sound

**Status:** Done by the implementer, 2026-11-28, after the author played the silent build and asked whether there should be sound. Points 2 to 4 are things a player will hear, and nobody has listened to them yet: the tools check what is sent to the sound chip, and only the author's ears in Stella can say whether it is pleasant. Each sound is one number in the model.

1. **What is in**, in 107 bytes and 2 bytes of RAM: the ping, the rope's creak, and seven sounds for a throw, the piton holding, rock breaking, a landing, a lost life, a relic and the rail end. The spec's table has each one.
2. **The driver has no tables.** Each channel has a count that runs down a frame at a time, and the count's low four bits are the volume. A count of 15 is one fading note and 31 is the same note twice. Channel 0 plays one byte, written to the tone register and the pitch register both, because the chip reads four bits of one and five of the other. That limits which pitches go with which tone, and it is why a sound costs 4 or 5 bytes where it starts.
3. **The ping is answered.** This adds to the spec. The spec has pitch alone tell the distance. The pitch register has 32 steps for 128 rooms, so it changes once every four rooms, and at ten seconds a room a player would lose 40 seconds finding out they had set off the wrong way. So the ping has a second, louder note when you came in heading the shorter way, and one note when you did not. The series bible calls the ping two notes. Here they are the ping and its answer.
   - The echo's side stays fixed by the game number, as in decision 25. The first ping of a game now tells the player which side that is.
   - The ping also sounds at power-on, when the waiting room is built. That is the title screen's ping from the stretch list.
4. **The creak follows the swing.** It is silent when the speed number, angular speed over 128, is 0. Above that both its volume and its pitch rise with speed. I measured gate 7's 510 crossings first: the climber is under speed 2 for 57% of its time on the rope and a crossing's fastest moment is most often 3 to 5, so a creak driven by the speed's high byte alone would have been silent in normal play.
5. **Sound is in the model, and gate 8 compares it.** Every frame it checks both counts, the tone and pitch last sent to each channel, and both volumes. All 118,222 frames are identical, with 5,932 creaks, 239 pings of which 153 were answered, 1,350 throws, 284 holds, 167 rocks broken, 42 landings, 148 lives lost, 21 relics and 8 rail ends.
   - Changing any of the nine sound numbers in the model alone fails the gate.
   - The gate now fails if any of the ten sounds was never made in its runs, so a sound cannot go unchecked the way the hazards once did.
   - A second emulator, the Atari skill's checker, lists the same writes to the sound chip: the ping at power-on and after RESET, the hiss on a throw, the double buzz on a fall into the pit.
6. **Not built, for want of room:** a sound for letting go, the slow drip pattern between pings, and the 48-pixel title logo. The first two are a few bytes each and the logo is far more than is left.
7. **Asked, and settled by decision 28:** whether the fire button should start a game as well as RESET. The author could not start the game in Stella until told that RESET is F2. It would cost about 10 bytes. `make run` now prints the keys.
8. **The room was 26 bytes smaller than the ledger said.** Gate 1 lets nothing read $FFE0 to $FFFB, where bankswitched cartridges keep their switches. The build counted free bytes up to the vectors at $FFFA, so the 133 bytes decision 26 left for sound were really 107. The first sound build ran 6 bytes into that area and the full gate run caught it: the short runs I use while working do not include that check.
   - The build now counts to $FFE0 and stops with an error past it. The verification spec says so for the other five games: each has 4,064 bytes to use.
   - Three changes found 14 bytes. The ping works out its answer and its pitch from one byte. A throw clears the press with the sound's own number. And `firePrev` keeps last frame's fire as the port gives it, which is 8 bytes shorter.
   - That last one changes one thing a player could notice. After RESET or power-on, fire counts as already held, so holding fire through RESET no longer throws on the first frame. The model's new game starts the same way.
   - A question for the author. The rule covers every bankswitching scheme's switches. Would a narrower rule do? Covering only the scheme a six-game cartridge would use, $FFF4 to $FFFB, would give each game 20 bytes back.
9. **Cost now.** ROM 8 bytes free of 4,064, RAM 107 of 128. Vertical blank keeps 4.8 lines spare, overscan 2.7. The two reserves in decision 26, about 62 bytes, are untouched.

## 28. Piton: any landing is safe, the floor throw goes up, fire starts a run

**Status:** Decided by the author, 2026-11-29, after playing the M6 build. Built the same day. Points 5 and 6 hold two things the implementer added, and the author has not yet heard or judged them.

The author lost a life and could not tell why. They asked whether a hard landing should be shown or dropped, and whether the piton can only be thrown up. Checking the model for the answers found two faults in the controls and rules, and the gates found a third in the cartridge.

1. **Two deaths gave no visible cause.** Measured on the model.
   - A rock from your own throw. 1,178 of 3,570 straight-up throws from the entry ledge go through rotten rock. The piece lands 56 frames later, and standing still cost a life every time. Six pixels to the side is clear.
   - A hard landing, over 4.0 pairs a frame. Decision 21 put it at about one let-go in ten that reaches floor. Nothing on the screen shows the speed.
2. **Any landing on floor is safe.** The author: it is too hard to see coming. `SPLAT` is gone from the model, the cartridge and the spec. It gave back 12 bytes. Showing a splat picture was the other choice. It needs no RAM, and the implementer put it at 15 to 20 bytes of ROM when 8 were free. It was not built.
3. **From the floor the piton goes straight up.** A 45-degree throw from the floor held in 0 of 3,570 tries. It needs 79 pairs of rope and has 64, and it gives up before it reaches even the rotten rock. Decision 21 noted that geometry at M2. The control stayed in through four milestones, which was the implementer's miss. It cost 2 bytes to take out.
   - In the air both throws stay, because there they hold. The author wrote "fire always throws up", and the implementer read that as the floor, where the throw failed.
   - The other reading was measured. With every throw straight up, all 510 crossings, 64 relics and 8 rail ends can still be done. The 96-pixel pits then take 9.7 seconds against 7.1, and rooms with no floor 11.4 against 9.2. Game 1's clock allows 11.25 seconds a room. Cutting the forward throw in the air too would save about 30 bytes. It is the author's to choose.
4. **The falling rock stays deadly.** The author's decision. Its warning is the lower hiss and the falling block. The manual has to say so, and say that grey rock is safe to throw into and brown rock drops a piece.
5. **Fire starts a run.** With no run on, fire held does what RESET does. 8 bytes.
   - It is guarded. Fire starts a run only while channel 0 is silent. A run can end in the middle of a press: the clock runs out as you let go of the rope, or you touch the rail end. Without a guard that press would start the next run at once, and the player would see a reset with no reason, which is what the author had just complained of.
   - So a lost run now makes a sound, the life-lost buzz again, when the last life goes and when the clock runs out. 7 bytes. A clock running out was silent before. This is the implementer's addition and a sound, so it is the author's to judge.
   - The guard is half a second: the buzz for a lost run, the two notes for the rail end.
   - SELECT pressed in the same frame as RESET now waits. It used to start the run. That saved 2 bytes, and no hand can press both inside one sixtieth of a second on purpose.
   - Fire still has to be let go before it throws (decision 27, point 8), so the press that starts a run does not throw.
6. **A bat and a piton in the same frame outlasted overscan.** Gate 8 found it replaying the room proof's new crossing of room $7E. A piton held in mid-air, which works out the rope's angle and place, and in the same frame the bat touched the climber, which works out the speeds of letting go. Together they ran past the timer, so that frame was longer than 262 lines. The fault had been there since M5. No test had met it until the new rules gave the proof new crossings.
   - The bat is now tested at the start of each frame on the rope, with the fire button, and no longer after the climber moves. A frame in which a piton holds never reaches that test. The knock comes one frame later.
   - It is 9 bytes smaller, because the test no longer checks the mode or the relic.
   - Gate 8 has four new cases that fall past the bat while a piton holds overhead. On the build before the fix they leave 1 to 18 cycles of overscan. On this build they leave over 300.
7. **The size check moved to the Makefile.** The assembler's `ERR` fired on an early pass, when sizes run up to 6 bytes too large. It had passed at M6 only because 8 bytes were free. The Makefile now reads the end of the code from the symbol file. The verification spec says so for the other five games.
8. **Gate 8 compares all of it.** All 118,192 frames are identical between the model and the cartridge, with 58 runs started by fire, fire held off by a sound 513 times, 68 lost runs, 11 landings faster than 4.0, 646 throws and 10 knocks by a bat. Gates 1 to 5 pass at full length, 104,456 frames. Gate 6's pictures all pass, the rope sweep passes 200 ropes, and the selftest passes. Gate 7 finds all 510 crossings, 64 relics and 8 rail ends under the new rules. A second emulator, the Atari skill's checker, starts a run on fire alone with no RESET, and its next press of fire with the stick at rest throws a piton that holds overhead 21 frames later.
   - The gate fails if no run was started by fire, if fire was never held off by a sound, if no landing was faster than 4.0, or if the lost-run sound was never made.
   - Five cartridges broken on purpose each fail it: the hard landing put back, the floor throw going forward, fire starting while a sound plays, no buzz for a lost run, and SELECT with RESET starting the run.
9. **Cost now.** ROM 12 bytes free of 4,064, RAM 107 of 128, stack 8 of 8. Vertical blank keeps 4.8 lines spare and overscan 3.0. The two reserves in decision 26 are untouched.
10. **The author's answers, later on 2026-11-29.**
    - The half-second guard is accepted for now. It may change after more play.
    - The narrower hotspot rule in decision 27, point 8, is approved on one condition: only if the bytes are used. It is not applied yet. Apply it when a change needs more room than is free, and say so then.
    - The forward throw in the air stays. The author likes it, was torn about cutting it, and asked how to make it consistent and whether it fails when the climber is low.
    - It does, and so does the straight-up throw. Measured over 85 rooms, three places, three speeds across and four speeds down: with the hands in the top half of the cave, above pair 36, a forward throw holds in 92 to 100 percent of tries and a straight-up one in 85 to 94. Lower down both fall away: 58 and 70 percent at pair 44, 34 and 44 at pair 52, 5 and 21 just above the floor. The climber keeps falling while the piton flies, and the rope is 64 pairs. So the rule for the player is to throw again straight after letting go, while still high.
    - The implementer's proposal: aim with the stick. The author took it: decision 29.
11. **Asked and not answered.**
    - The clock. Game 1 allows 11.25 seconds a room and the proof's own crossings of a room with no floor take 9.2.
    - The feel questions from M3 and the hazard questions from M5.

## 29. Piton: the throw is aimed with the stick

**Status:** Decided by the author, 2026-11-29. Built and verified the same day. Nobody has played it yet.

The author liked the forward throw in the air and asked how to make it consistent. As built in decision 28, fire did one thing on the floor and another in the air, and straight up in the air needed the stick held up.

1. **The rule.** Fire alone throws straight up, on the floor and in the air. In the air, fire with left or right throws at 45 degrees that way. Both at once is straight up. From the floor it is always straight up, for decision 28's reason. So the piton goes where the stick points, and fire by itself always does the same thing.
2. **Why it should suit play.** A player pumping a swing is holding the stick the way they swing. They let go with fire, and the next press throws ahead with the stick where it already is. Letting the stick go throws straight up.
3. **What it adds and what it costs the player.** A throw can now go backward, against the way you are flying, which the old rule did not allow. Holding the stick the wrong way throws the wrong way. Up no longer does anything in the air.
4. **Cost.** 4 bytes smaller: the stick's two bits are tested where they lie, and the climber's facing is not used. ROM 16 bytes free of 4,064, RAM 107 of 128, stack 8 of 8. Vertical blank keeps 4.8 lines spare and overscan 3.0.
5. **Checked.** Gate 7 finds all 510 crossings, 64 relics and 8 rail ends, in the same times as before. Gate 8's 118,443 frames are identical, with 252 throws in the air: 131 straight up, 48 left and 73 right. The gate now fails if any of the three was never thrown. Two cartridges broken on purpose fail it: left not aiming, and the floor throw taking the aim. Gates 1 to 5 pass at full length, 104,456 frames, with gate 6's pictures, the rope sweep and the selftest.
6. **The ring stays fixed.** The Hollow's 255 chambers are the same in every run, so there is a map. The implementer offered a different starting chamber each run. The author's answer, 2026-11-29: happy with the fixed ring, no random start. A random mode could be an advanced option one day, for a player who has finished every chamber, and only if it costs the game nothing in size. Not planned.
7. **The author can hear the rope's creak** in Stella. They have not yet judged the ping's pitch.

## 30. Piton: the cave turns grey when a run is over

**Status:** Asked for by the author, 2026-11-29: "shall we dull the screen so a little more obvious". Built the same day. The author has seen the picture in the report and has not yet seen it in play.

1. **What the player sees.** When a run ends, the cave's blue background turns grey, lighter near the roof and black at the bottom as before. The roof, the floor, the pit, the climber and the strip keep their colours. It is the same for a run that reached the echo and one that did not. Starting the next run brings the blue back.
2. **How.** The game-state byte is 0 in a run, 1 waiting and now $80 when the run is over. The kernel exclusive-ors it into the cave's background colour. $80 takes the hue away. 1 changes only bit 0, which the TIA does not read, so the waiting screen is as it was.
3. **It saved 10 bytes.** The cave's blue used to come from a 12-byte table. It is now `$7F + Y / 8`, worked out in the kernel, which gives the same colours. 26 bytes are free of 4,064. RAM is unchanged at 107.
4. **It cost one cycle of the kernel's margin.** The cave's second line ends a cycle later. The line that leaves the cave for the floor now reaches its WSYNC by cycle 75 of 76, where it had been 74.
5. **Checked.** Gates 1 to 5 pass at full length: all 104,456 frames are 262 lines and all 158,459,752 kernel writes land inside their windows. Gate 6 compares every other picture with its approved copy and finds them the same, the waiting screen among them, so the worked-out blue matches the table's. The end-of-run picture was the one that changed. The implementer looked at it and approved it, and showed it to the author. Gate 8's 118,443 frames are identical, the rope sweep passes 200 ropes and the selftest passes. Vertical blank keeps 4.8 lines spare and overscan 3.0.
6. **For the record, said to the author the same day.**
   - The six cartridges stay independent. A 2600 runs one cartridge at a time, so nothing on the console can pass from one game to the next. What joins them is the story in the manuals, the figure, the ping, and the web hub in the series bible: a map page where choosing a place loads that game in a browser emulator. The hub is not built. The carry between carts stays on hold under decision 3.
   - The first chamber, waiting, is the title screen. A logo does not fit.

## 31. Licences, Piton's manual, and the site

**Status:** Decided by the author, 2026-11-29. The manual and the site are built. Nothing is published: the repository is not on GitHub yet.

1. **Licences.** Code, tools and cartridge files are MIT. Manuals, story, other written text and the manuals' pictures are CC BY-NC 4.0, the author's choice. Stella's Evolution used CC BY-NC-SA, which also makes anyone who changes the text share their version under the same terms. `LICENSE` and `LICENSE-DOCS` are at the top of the repository. Open item 1 is settled.
2. **The order of play.** The games are numbered in story order, and each stands alone. The series page says both: play in order for the whole trip, or start anywhere. The author asked for exactly that.
3. **Piton's manual** is `games/04-piton/MANUAL.md`. Its story page is drafted from the series bible and marked in the source as the author's to rewrite. The section that follows it, "past this point", has the map.
   - Its screens are gate 6's approved pictures, which Gopher2600 drew from the ROM, scaled 5 across and 3 down. Gate 6 fails if the cartridge stops drawing them.
   - Its two maps, 64 chambers each way, are drawn from the physics model's rooms. Gate 8 compares the model's roof and floor with the ROM's on every frame. `tools/manual_pictures.py`, `make manual`.
4. **One site, in `hub/`, inside this repository,** as decision 2 planned, not a separate repository. The author asked about a separate one. Keeping it here means the site builds from the same manuals and ROMs and no copy can fall out of step. It has the series page with the six in order and a map of the trip, and Piton's page, which links back.
5. **Piton's page plays the game in the browser.** The player is 6502.ts's Stellerator (MIT), as Cartwright uses, built into two static scripts in `hub/player`. RESET, SELECT and the left difficulty switch are buttons. Each switch is held for at least a tenth of a second, because the game reads switches once a frame and a quick click was missed in the first test. Checked in headless Chrome: Space starts a run, a throw holds, SELECT moves to game 2 at 7:00. The page has no sideways scroll at phone width. The page also offers the cartridge file, the manual, and a link to the source.
6. **Not done, for the author.**
   - The source links point at `github.com/retroverse-studios/deep-six`, which does not exist yet.
   - The site is not deployed. The Retroverse pattern would put it on GitHub Pages under a subdomain.
   - The story page of the manual is still the draft.
   - The cartridge file on the page is a test build, and the page says so.

## 32. The story is played up, the boxes are painted, and the repository is on GitHub

**Status:** Asked for by the author, 2026-11-29: classic Atari 2600 artwork, over the top, with story lines that set the imagination going while the game is played, to lift the simple play. Built the same day. The story text is still a draft for him to rewrite, and he has not yet seen the paintings.

1. **The repository** is `github.com/retroverse-studios/deep-six`, created private. The implementer chose private because nothing had been said about going public, and public cannot be fully undone. The site is not deployed. The source links on the pages will work for the public once it is made public.
2. **The story is told bigger.** The first games of this kind had blocks on the screen and a painting on the box, and the booklet did the rest. The manual and the site now do the same.
   - Piton's manual opens with the box, then "The story so far" and "The Hollow", in the second person, on the series bible's facts. It replaces the three short paragraphs of decision 31.
   - New to the story, and the author's to keep or cut: the clock is the climber's lamp, and the cave going grey at the end of a run (decision 30) is the lamp going out. The relics are cut stones that nobody from the climber's side of the world made. The pit's glow is the middle of the Earth.
   - The series page opens on "The trench answered twice" and tells the six games as six chapters. It stops before the ending, which decision 18 keeps for the last manual.
   - The rules sections of the manual are unchanged in substance.
3. **The paintings** are made with a generative image model on the author's machine (limn, SwarmUI, SDXL `juggernautXL_v9`), asked for in the manner of 1981 box paintings, with no lettering. The prompts and seeds are in `games/04-piton/art/README.md` and `art/README.md`.
   - Piton has a box front: the climber on the rope over a blue cavern. `shared/tools/compose_box.py` sets the title, the bands and the number, on the layout Stella's Evolution used, for all six games.
   - The series page has a painting of the first game's submersible. Three tries at a cutaway of the whole trip came out as a ship in a cave with stray lettering, and were dropped.
   - The figure's face is hidden by a helmet, which keeps to the bible's rule that the figure is never shown in detail.
   - The manual and both pages say the paintings were made this way. The paintings are under CC BY-NC 4.0 with the text.
4. **Checked.** The three pages load in headless Chrome with no errors and no sideways scroll at phone width.

## 33. Public, and the site is live

**Status:** Decided by the author, 2026-11-29, after seeing the site on his own machine: "Can we go live with that? Make the repo public".

1. The repository is public.
2. The site is at `https://retroverse-studios.github.io/deep-six/`, served by GitHub Pages from `hub/` through `.github/workflows/pages.yml`. A push that touches `hub/` publishes it. Nothing is built there: the manual pages, pictures, ROM and player are built on the author's machine and committed.
3. The series page now shows the six games as boxes: Piton's painted box, which leads to its page, and five boxes marked as coming soon, each with its chapter of the story. The author asked for that.
4. Checked on the live site in headless Chrome: the series page and its six boxes load, Piton's box leads to its page, the game starts in the browser on fire, and the manual, the 4,096-byte cartridge file and both source links answer.
5. Not done: a `retroverse.studio` address, which needs a DNS record the implementer cannot make, and a card for the series on the studio's own site.

## 34. Piton says where it sits in the series

**Status:** Asked for by the author, 2026-11-29, before the next game is started. Built and published the same day.

1. The manual has a section, "Where this cartridge fits", straight after the story: Piton is the fourth of six, it needs none of the others, the six in order with this one marked, what comes before it (Undercut's floor giving way) and what comes after (the rail end belongs to Rail Ghost's mine).
2. Piton's page has the same: the six in a row with Piton marked "you are here", the before and after, and a link to the series page. Its menu has a link to it.
3. Every later game's manual and page should carry the same section. It is part of the pattern now.
4. Piton's page now says so if the player's script fails to load. One load in a local test had failed silently.

## 35. Undercut's kernel spike: go

**Status:** Built by the implementer, 2026-11-29, as the next step in the handoff brief's order of work. The author said to start it. Nothing here is a thing the player decides, except the scroll's hitch in point 6.

The spike is a test cartridge with no game in it: `games/03-undercut`. It had to show that the Grid kernel can be built at all, before any of Undercut is. It can.

1. **The spec's playfield mode was wrong.** It said repeat mode with PF0 as the wall on each side. In repeat mode PF0 is drawn again at the start of the right half, so the wall would have stood in the middle of the shaft. The kernel uses reflect mode, which puts PF0 at both edges and needs the right half's PF2 store to end on cycle 48 exactly. B3/S23, a sibling project, had found that this works. The engine spec said reflect mode could not do it and is corrected.
2. **The line, as built.** Left PF1 at cycle 7, the shade at 14, the digger at 22, left PF2 at 29, the row's thing for the next line at 37, right PF2 at 48, right PF1 at 55, and the line ends at 65 of 76. Eleven cycles are spare and four more are padding.
3. **The seam, as built.** A row's last body line has its own code and looks up where the next row's thing goes. The answer stays in the A register across the line's end, so it needs no RAM. Seam line 1 places player 1. Seam line 2 moves it and loads the row's shapes and colour.
4. **The bottom row has its own copy of the body line.** It stops part of the way down the row. One loop for both needed a byte of RAM and nine cycles the seam did not have, and the first design ran a cycle over. The copy is 40 bytes of ROM, which this game has to spare.
5. **The shaft is 176 lines and always shows twelve rows:** part of the top one, ten whole, part of the bottom one. A black line above it sets up and three below it clear down for the strip, which is at the bottom as in Piton.
6. **The scroll has a hitch.** The spec has it skip the two seam positions, so one step in every 14 moves the picture 3 lines. It shows in the spike. Two more ways into the kernel would remove it. It is a question for the author when the creep can be played.
7. **RAM: 13 bytes free, where the spec's map said 20.** The kernel needs 5 bytes, one fewer than planned. Text48 needs 14, and with the strip at the bottom only the logic's 3 temporaries can share them. The map had counted 3. A strip at the top would let the kernel's 5 share them as well, for 18 free. The spec's own fallback, packing the dirt to two bytes a row, is still there and returns 24.
8. **Checked.** Gates 1 to 5 pass at full length: all 102,371 frames are 262 lines, and all 144,752,594 kernel writes land in their windows. Gate 6 has three approved pictures: power-on, the four edges with no scroll, and the picture scrolled 13 lines. `tools/grid_sweep.py` has Gopher2600 draw random grids, with a thing of any kind in any column, the digger in any cell and any scroll, and compares all 28,160 pixels of each with what the RAM and the ROM's own tables say: every pixel right in 200 grids, which cover every scroll, every column, every row and all 16 kinds. Four kernels broken on purpose each fail the sweep: the right PF2 a cycle early, player 1 a line late, one column a pixel out, the bottom row a line long. A second emulator, 6502.ts, draws the same frame as Gopher2600 with none of 28,160 pixels different in lit or dark. Piton's pictures and the shared selftest pass again, run for the two shared files changed.
   - The first 200-grid run hung for an hour and was stopped. The sweep wrote all its commands before reading any of Gopher2600's output, and 200 grids print more than a pipe holds. It now reads while it writes, and 200 grids take 15 seconds. Piton's rope sweep is written the same way and prints far less; it should get the same fix before it is given more samples.
9. **Shared code.** `rand.inc` now leaves out the room-byte routines for a game that has no room byte. Piton's ROM is the same, byte for byte. `scenes.py` can poke a byte after a label, as in `{rowThing+11}`. The spike holds its picture still while SELECT is held: Gopher2600 stops for a new frame part of the way through vertical blank, so a scene that sets RAM needs a frame in which nothing moves.
10. **Not settled by the spike.** A real console. The store on cycle 48 has been checked in two emulators and not on hardware. Gate 9 for Undercut should come early, on the spike itself, before the game is built on it.
11. **Next, by the handoff brief:** Soundings, the first Band game. Undercut in full comes last, when the tools are most mature.

## 36. The site's addresses

**Status:** Set up on 2026-11-29, after the author added the names in Cloudflare.

1. The site is at `https://deep-six.retroverse.studio/`. It is the custom domain of this repository's Pages site, set in the repository's settings, with no CNAME file, as the other Retroverse apps do it. The old `retroverse-studios.github.io/deep-six` address forwards to it.
2. Piton's page is `deep-six.retroverse.studio/piton/`. The author also wanted `piton.retroverse.studio`. One Pages site can have one custom domain and Piton has no repository of its own, so a small public repository, `retroverse-studios/piton`, holds one page that forwards that name to Piton's page. Each later game can have the same.
3. Waiting on the author: the DNS record was made as `pitcon`, not `piton`. Until it is renamed, `piton.retroverse.studio` does not resolve. The `pitcon` record points at GitHub with no site behind it, and should be removed so that nobody else can claim it.
4. HTTPS on a new custom domain waits for GitHub to issue a certificate. "Enforce HTTPS" is to be switched on once it has.

## 37. Soundings' M1: the scrolling Band kernel

**Status:** Built by the implementer, 2026-11-29, as the next step in the handoff brief's order. The author said to start. Points 2 and 3 change what the player sees from what the spec said, and section 13 of the spec asks the author about them.

1. **The spec had its pass first.** Soundings' spec now opens with what Piton and Undercut taught and with M1 as built: section 0.
2. **The trench is 84 pairs, and a band is exactly two wall rows.** The spec had 90 pairs and band boundaries offset from row boundaries. With 84, the screen always shows seven bands' worth: part of band 0, six whole, part of band 7. Eight band slots and sixteen row slots hold it with nothing left over, and they all move up together. Ten lines above the trench are spare.
3. **It scrolls by the pair,** two lines at a time. A one-line scroll would shake the submarine.
4. **One loop draws every pair,** and what is special about a pair is an event. Line A stores both players' pictures and then jumps through a 12-entry table by the pair's place in its band: write the thing's fine shift, set its picture and colour, read the next row's byte, look up that row's playfield. Line B stores the row's colour and playfield on every pair and looks up the next pair's pictures. Only the reposition pair has lines of its own. So the trench can start on any pair of a band without twelve ways in.
5. **HMOVE on every line,** as in Piton, for an even bar down the left edge. A thing's fine shift is written a pair early and cleared 24 cycles after the HMOVE that uses it.
6. **Found by looking, not by the sweep.** The first pictures had specks above the strip's digits. Player 1's delayed copy still held the last row of the bottom thing, and Text48 shows the delayed copy. The footer now clears it. The sweep compares the trench and not the strip; gate 6's approved pictures hold the strip.
7. **Checked.** Gates 1 to 5 pass at full length: all 102,491 frames are 262 lines, and all 98,698,833 kernel writes land in their windows. Gate 6 has three approved pictures. `tools/trench_sweep.py` has Gopher2600 draw 200 random trenches, with a thing of any kind at any x and any scroll, and every one of 27,040 pixels in each is right. Four kernels broken on purpose each fail it: a thing's picture a pair late, the fine shift never cleared, a row begun a pair early, the reposition count one too many. A second emulator, 6502.ts, draws the same frame with no pixel different in lit or dark.
8. **Cost.** ROM 2,464 bytes free of 4,064, with no game. The kernel's timed page is 229 bytes; its tables are 189, of which the submarine's 85 is the largest. RAM 78 of 128. Vertical blank keeps 10.6 lines spare with all eight bands' places worked out every frame, and overscan 13.9.
9. **Next:** M2, the generator, the trench proof and collisions, with the Python model first.

## 38. Soundings: the oxygen gauge

**Status:** Decided by the author, 2026-11-29: "Yes oxygen gauge would be cool". Built the same day, in the M1 ROM.

1. **Where.** M1 left ten lines spare above the trench. The gauge is in lines 41 to 45, with black above and below.
2. **What it shows.** A bar from x = 16, 4 pixels for every 2 units of oxygen, so 128 pixels across for a full tank of 64 and 32 steps on the way down. Green from half a tank up, yellow from a quarter, red below that. The spec's gauge was two characters of the status strip.
3. **How.** Those five lines use the playfield in repeat mode with different halves, as the engine spec's windows allow: left PF1 and PF2, then right PF0, PF1 and PF2 as the beam reaches each, then PF0 cleared. The five playfield bytes are worked out in vertical blank.
4. **It costs no RAM** beyond the oxygen byte, which the game needs anyway. The five bytes and the colour are bytes the kernel uses for the trench, and the kernel now sets those after the gauge is drawn, in the four black lines under it. It costs 13 bytes more ROM than M1 had.
5. **Checked.** The sweep now draws the gauge too: 300 random screens, 28,480 pixels each, every length of the gauge from 0 to 32 columns, all right. Gate 5's windows cover the gauge's lines, and the first build broke one: starting the trench on a reposition pair wrote the fine shift 20 cycles after an HMOVE where 24 are needed. Gates 1 to 5 pass at full length, 102,491 frames and 103,833,621 kernel writes. The three approved pictures show a full green gauge, a yellow one and a red one.
6. **For now** the stick's up and down fill and empty the tank, so that the author can see the gauge move in Stella. M4 gives oxygen its rules and takes those back for the dive.
7. **Cost now.** ROM 2,449 free of 4,064, RAM 79 of 128. Vertical blank keeps 8.4 lines spare and overscan 13.4.

## 39. Soundings: a dive that can be played

**Status:** Built by the implementer, 2026-11-29, after the author said "Lets see if we can get a gem", read as "a game". It is M2 and most of M4, ahead of M3: the generator, the proof, collisions, oxygen, the things, the depth and the mark, with the lights on. The rules are the spec's where the spec has them. Section 0 of the spec lists where they differ, and three of those are the author's to decide: point 7.

1. **The model first.** `tools/soundings_model.py` holds the rules in the bytes and arithmetic the ROM uses. `src/game.inc` is ported from it. `src/sweep.inc` keeps M1's kernel test as a second build of the same source.
2. **Collisions are the TIA's latches,** as the spec says, read once a frame into one byte. The fast harness has no picture and so no latches. It now lets a test set what the latches read, and gate 8 sets them from the model's own working-out of which pixels touch. That working-out is checked against a TIA: the sweep reads the ROM's byte after each of its 300 random trenches in Gopher2600 and compares, and they agree in every one, 271 touching wall and 17 a thing.
3. **Gate 8 compares every byte of the game's state,** every frame: 78,800 frames, none different. Its players are a random one, a diver that steers by the model's rows, and two dives to the floor with the tank kept full, which reach all five zones. 109 mines, 62 eels, 22 vents and 16 wrecks touched, 3,496 scrapes, 41 spare tanks used, 31 runs lost, the floor reached twice, 50 dives started by fire.
   - It also sets the trench's bottom row and the depth at random, in both, 989 times, so that the generator is compared from states the real trench never reaches. Changing the pillar's gap rule in the model had gone uncaught until it did.
   - Eight of the model's numbers changed one at a time each fail it.
4. **What the gates found, all fixed.**
   - A new game made eight bands at once and overran overscan: a frame of 292 lines. A dive now begins in open water and the trench comes up from below.
   - Reaching the floor ended the run in the middle of a scroll step, with the scroll at 12, and the kernel ran off its table. Gate 8's dive to the floor stopped there. The run now ends after the slots have moved.
   - The thing's kind byte gained a bit for an eel's direction, and masking it in the kernel put one line 3 cycles over. Counting the cycles caught it before a gate did. The things' pictures now sit high in their page so that the kernel's pointer needs no carry, which more than paid for it.
5. **What the proof found, both fixed.** `tools/prove_trench.py` makes the whole trench, 1,214 rows, and proves a way down at the double rate with the submarine's whole box.
   - Where the Hadal zone begins the least wall width goes from 2 columns to 6, and the wall jumped 16 pixels in a row. It now moves in a column a row.
   - At 5,910 fathoms a mine sat in a 24-pixel gap beside a pillar, with no way past at the double rate. No mine is made in a gap under 40 pixels.
6. **Checked.** Gates 1 to 5 at full length: 105,346 frames of 262 lines and 106,828,007 kernel writes in their windows. Gate 6: three pictures of the game and the three of the kernel test. Gate 7 as above. Gate 8 as above. Piton and Undercut pass their gates with the harness's change.
7. **For the author.**
   - Rock is not solid. The submarine passes through it at a unit of oxygen every 4 frames. The spec says the walls are always solid. Solid would mean the submarine rests on a ledge and the dive stops until it is steered clear.
   - HMOVE's bar hides the left wall's outer 8 pixels, so the trench looks 8 pixels off centre where the walls are lit.
   - The numbers: how often a vent comes, how much a mine costs, the drift, the three rates.
8. **Cost.** ROM 1,588 bytes free of 4,064, RAM 92 of 128, stack 6. Vertical blank keeps 11.7 lines spare and overscan 3.8 at the least, on a frame that makes a band.
9. **Next:** M3, the ping and the dark, then M5, sound, which the spec says carries half the game.

## 40. Soundings: rock is solid, and costs only time

**Status:** Decided by the author, 2026-11-29: "I think rock should be solid, no oxygen as have time penalty to steer around". Built the same day.

1. **The rule.** The submarine cannot be steered into a wall or a pillar: it stops at the edge. When rock comes up under it, it rests on it and the dive stops until it is steered clear. Touching rock costs no oxygen. The oxygen goes on draining with time, and that is the cost. The scrape, a unit every 4 frames, is gone.
2. **How.** The TIA's latch says the submarine is in rock only after it is. So before each move the logic tests the submarine's whole 8-pixel box against the wall and pillar of the rows it would be in: across before it steers, and one pair further down before the trench scrolls. Its picture is on pairs 28 to 34, which is two rows or three. A move into rock is not made.
3. **So it is never drawn in rock.** Gate 8 fails if the model's picture ever has a pixel of the submarine on a pixel of rock, and the latch's wall bit is no longer read. The latch still does the things: mines, eels, vents, wrecks.
4. **No trap.** The generator keeps every gap at 24 pixels or more and moves an edge 4 pixels a row at most, and the proof finds a way down for the whole box. A submarine resting on rock is in rows that are open, so it can always be steered off.
5. **It cost a frame's time, and a band is now made a frame late.** With the two tests, the frame that moves every slot up and makes a new band ran past overscan's timer: gate 8 found a frame with 1 cycle left and one over. The slots now move in one frame and the new band is made in the next. It is slot 7, below the screen until the scroll is past 0, so nothing shows.
6. **Two of my own tests put the submarine inside rock** by setting RAM, and it stayed there: inside rock it cannot move at all. The game never puts it there. If a later rule could, such as a pillar that grows, it needs a way out.
7. **Checked.** Gates 1 to 5 at full length: 105,346 frames of 262 lines, 106,827,068 kernel writes in their windows, and the walk now rests the submarine on a pillar, steers it off and stops it at a wall's edge. Gate 7 still finds a way down the whole trench. Gate 8: 78,800 frames, every byte the same, with 9,292 frames resting on rock and 4,427 stopped by a wall, the submarine never drawn in rock, and the floor reached twice. It now also runs the tank nearly dry at random, in both, because with solid rock a tank outlasts its runs: 61 spare tanks used and 45 runs lost. Gate 6's pictures and the 300-trench sweep pass. Overscan keeps 408 cycles at the least and vertical blank 890.
8. **Cost.** ROM 1,446 bytes free of 4,064, RAM 92 of 128, stack 8.

## 41. Soundings' M3: the ping and the dark

**Status:** Built by the implementer, 2026-11-29, as the next milestone. The rules are the spec's. The brightnesses and the things' colours in the dark are the author's to tune.

1. **Light is a byte a row.** Vertical blank works out each of the 16 rows' light and the kernel writes it as that row's colour, on the store it already made. Black is the dark. The wall is written whatever its colour, so it is as solid in the dark as in the light, and a mine in black still sets the collision latch.
2. **The lights,** in the order they are laid down, each as bright as the last or brighter: grey once a run is over; daylight in the Sunlight zone; the submarine's lamp in the Twilight zone, on its row and one either side; the ping; a jellyfish, on both rows of its band.
3. **The ping.** Fire, for 2 units of oxygen. Its front moves out a row every second frame to its reach: 8 rows, 4 in the Abyss and Hadal zones, half that with the left difficulty switch at A. A row is brightest as the front passes and fades over the 7 steps after. One ping at a time. The press that starts a dive does not ping.
4. **A thing's colour follows the light on its band.** The kernel had no cycles left on the pair that sets a thing's colour, so the colour is worked out a band early, on a pair that had nothing to do. In the dark a mine, an eel and a wreck are black, a vent is a faint grey and a jellyfish is itself.
5. **It cost 18 bytes of RAM:** 16 for the rows' light, one for the ping and one for the next thing's colour. RAM is 110 of 128 with a stack of 8, so 10 are free. Sound needs two or three.
6. **Vertical blank ran out, and was made faster.** The first lighting pass, with a ping going, pushed one frame in ten to 263 lines in the sweep. Two changes:
   - Each band's place for the kernel was worked out by taking 15 off in a loop. It now comes from two 10-byte tables and one compare, which is about 400 cycles less for eight bands at the worst.
   - The ping's light is stored without comparing it to what is there: its dimmest step is as bright as daylight, and the lights that can beat it are laid down after it.
   Vertical blank now keeps 206 cycles at the least.
7. **The first kernel page was full.** The reposition pair moved to the second page, with the way in, and is reached by a jump.
8. **Checked.** Gates 1 to 5 at full length: 105,346 frames of 262 lines and 106,827,068 kernel writes in their windows. Vertical blank keeps 134 cycles at the least there, which is thin, and overscan 644. The sweep now makes the light at random too: 300 screens, every pixel right, with a ping at every radius in every zone and a run that is over. Gate 8 compares the ping with the rest of the state and the 16 bytes of light each frame was drawn in with the model's: 78,800 frames, none different, with 851 pings across the five zones, 43 at half reach, and 19,973 frames lit by one. Gate 7 is unchanged. Gate 6 has two new pictures, the dark and a ping in it, and three re-approved where a jellyfish now lights its band.
9. **Next:** M5, sound, which the spec says carries half the game: the ping's two notes, the mine's tick, the eel's throb, the hull's drone, and the test that the dive can be made by ear.

## 42. Soundings' M5: sound, and the dive by ear

**Status:** Built by the implementer, 2026-11-29. The sounds are the spec's section 9. Three things here are mine, and a player will hear them, so they are the author's to keep or drop: the side of a thing in the pitch of its sound, the knock at the trench's edges, and the sounds on channel 1 taking turns. Item 9 has a question for the author.

1. **Channel 0 plays one sound at a time,** from one byte and a count, as in Piton (decision 27). They are the ping's two notes, a hiss for a mine or an eel, a note for a vent and a higher one for a wreck, a knock for rock, a blip every half second under a quarter of a tank, a buzz when the run is lost, and the ping's note twice at the floor. A knock and the alarm wait for any other sound to finish.
2. **Channel 1 is what the hull hears,** worked out every frame from the trench. A mine within 16 pixels across, in the submarine's band or the three below, ticks, and faster as it comes up. An eel within two bands throbs. Otherwise the hull drones, lower at the slow rate and higher at the double, and it goes quiet while the submarine rests on rock.
3. **The second echo is in.** It was first on the spec's stretch list. From 5,900 fathoms a ping is answered from below, a moment after it ends.
4. **Fire waits for the sound.** The half-second lock after a run (decision 28) was a counter. It is now the sound that ends the run: fire starts the next dive when that sound is over. One byte does both jobs, so sound cost no RAM.
5. **Low is left and high is right.** The spec's sounds said that something was near and did not say where. The first play-by-ear test showed what that costs: a listener that had to guess which way to steer got to about 4,100 of 6,000 fathoms. So a tick, a throb and a knock each come at two pitches, an octave or more apart. The low one means the mine, the eel or the rock is on the left, and the high one means it is on the right or dead ahead. A knock while resting says which side the rock is on, so the way off is the other.
6. **The edges of the trench knock.** The submarine stops at x 16 and 136 whatever the walls are. It was silent there, and a player steering away from something could not tell that the stick was doing nothing.
7. **The sounds take turns.** A tick is two frames long, and between ticks channel 1 goes back to the eel or the hull. Before this a mine's tick hid the hull, and the hull going quiet is how a player knows the submarine is resting on rock.
8. **The play-by-ear test** is `tools/by_ear.py`, run by `make ear` and by `make`. A scripted player is given only the two channels' volume, tone and pitch, and a channel at no volume is hidden from it. It dives at the double rate, steers away from what it hears and never pings. It reaches the floor in game 4, which has four spare tanks, in 137 seconds, after touching 11 mines and eels and using every tank.
9. **The claim is earned by the letter and no more.** The same listener with a gentler hand on the stick stops at 4,650 or 5,370 fathoms, and one that ignores eels stops between 3,755 and 5,505. Mines and rock can now be steered by ear. Eels cannot: an eel crosses its whole band at a pixel a frame, and a player who cannot see it is touched about one time in three. The Hadal zone has an eel in three bands of every eight, and that is where the dives end. I tried three more sounds: a throb only for an eel that is coming, a throb that is louder and quicker when the eel is close, and a beep for a vent ahead so that a blind player could refill. None of them moved the result, and none is in the cartridge. What would move it is the author's to choose: what an eel costs, how many the last zone has, or a claim that stops at the first four zones.
10. **Checked.** Gates 1 to 5 at full length: 105,346 frames of 262 lines and 106,827,068 kernel writes in their windows. Gate 8 now compares the sound chip's six registers with the model's on every frame, wherever they can be heard: 78,800 frames, none different. It counts every sound and fails if a run of it had none of one kind. It heard 857 pings, 9 answers from below, 152 hisses, 979 knocks of which 561 were high, 206 alarms, 1,677 ticks of which 698 were low, 6,655 frames of throb, and 88 presses of fire that waited for a sound to end. Twelve changes to the model's sound numbers, made one at a time, each made it fail. Gate 7, gate 6's eight pictures and the 300-trench sweep pass unchanged. Vertical blank keeps 134 cycles at the least and overscan 206.
11. **Cost.** ROM 803 bytes free of 4,064: sound took 315. RAM 110 of 128, unchanged, and the stack 8.

## 43. Soundings: the title, the floor and its hatch, and the release pages

**Status:** Built by the implementer, 2026-11-29, when the author asked for the polish. Items 1 to 3 are the spec's. Items 4 and 5 are mine, and item 6 corrects decision 42.

1. **The floor and the hatch.** The dive used to end the moment the depth read 6,000. Now the last 40 fathoms of the trench are a floor of solid rock from side to side, and the band above it holds the hatch, in the middle, with no pillar over it. The submarine comes to rest on the floor at 6,000 fathoms exactly and the dive ends when it touches the hatch. The hatch shows in the dark. On the floor the knock points toward the middle, which is where the hatch is, so it can be found without seeing it.
2. **In the Hadal zone an eel turns toward a ping,** on the frame the ping starts. This was the last rule of section 5 not built.
3. **The title.** At power-on and on SELECT the cartridge sends the series' ping, its sound and its light, over the waiting screen. The strip shows the name SOUNDINGS for two seconds and the depth and spare tanks for two, in turn. After SELECT it shows the tanks first. The name is six more glyphs after the font, 30 bytes. Fire starts a dive from the title at once. After a run it still waits for the end sound.
4. **Eight eels could outlast overscan, and had been able to since the dive was built.** Each eel on the screen cost about 66 cycles a frame, most of it working out where its walls were. A frame that also made a band had 354 cycles to spare with no eels, so seven or eight eels on such a frame would have run over. The gates had never met one: the worst they saw was six. Two changes:
   - Where an eel turns is now kept in four spare bits of its band's byte, put there when the band is made. An eel costs about 35 cycles.
   - Eels do not move on a frame that makes a band. That is one frame in 12 at the double rate and one in 24 at the plain rate, and it cannot be seen.
   Overscan now keeps 419 cycles at the least with six eels and no band, and 518 on a frame that makes one.
5. **The manual, the chart, the box and the page.** `MANUAL.md` with eight pictures the cartridge drew and a chart of the whole trench made from the model. A box front from a painting made on the author's machine, as Piton's was. A page on the site with the game in the browser. The story in the manual is a draft for the author to rewrite, as Piton's is.
6. **The dive cannot yet be made by ear, and decision 42 said it could.** That one listener reached the floor was luck. Moving the eels' timing by a frame, in item 4, was enough to stop it: now none of the six listeners reaches the hatch in game 4, and they end between 4,650 and 5,665 fathoms. The test in `tools/by_ear.py` now says so. It passes if all six get through the first three zones to 4,000 fathoms, which they do with room, and it prints how many reached the hatch. The spec's claim stands as not earned. What would earn it is still the author's to choose: decision 42, item 9.
7. **Checked.** Gates 1 to 5 at full length: 105,346 frames of 262 lines and 106,827,068 kernel writes in their windows, and the walk now hears the title's ping. Gate 7 proves a way down that ends on the hatch, with one band of floor under it and the hatch nowhere else. Gate 8: 78,800 frames, none different, with the hatch reached twice, 10 title pings run to their end, and 251 Hadal eels that heard a ping, 88 of them turned round by it. Three changes to the floor's numbers each made it fail. Gate 6 has four new pictures: the title, the hatch in the dark, the end of a dive, and every thing in the light. The three kernel-test pictures were approved again, since the test cartridge now draws a hatch where kind 6 was blank. The 300-trench sweep passes. Vertical blank keeps 125 cycles at the least and overscan 430.
8. **Cost.** ROM 645 bytes free of 4,064: this took 158. RAM 110 of 128, unchanged, and the stack 8.

## 44. Downclimb's M1: the cave kernel, and the spec's revision pass

**Status:** Built by the implementer, 2026-11-29. The brief has Cloudbase next. The implementer recommended Downclimb instead, and the author said to go on with the next game: Downclimb starts under the hatch Soundings ends on, its bands do not scroll, and it plays differently from the game before it. Section 0 of its spec has the revision pass and the kernel as built.

1. **The room is five ledges and four levels.** The spec had four levels of 44 lines and nothing above the first. As built a level is 34 lines of open space and a ledge is 8, and the ledge at the top is the ceiling: the floor of the room above. A ladder, a hole or a rope you came down by is then on the screen you arrive in. It is 176 lines, the spec's number.
2. **A ledge's two halves are free of each other.** Each takes one of eight patterns of 16 columns, so there are 64 ledges from 40 bytes. The spec had one pattern a room, mirrored or repeated, which makes every room the same on both sides or the same twice. Ledge lines are drawn with the playfield in repeat mode and six writes a line, each as the beam reaches its half. Soundings' gauge showed that those windows hold.
3. **Open space is drawn reflected,** with one write for each wall, so either wall can be a doorway on any level. The mode changes at each ledge.
4. **One line of every ledge is spent placing the next level's object.** It is the ledge's first line, it has walls only, and it looks like the open space above it. So a ledge shows on 7 lines. The climber's rows are written a line later than the objects', so his boots are on that line and touch the rock.
5. **The drip needs no missile.** A level's object is a picture read through a pointer, and a bat or a drip is the same picture read from further along, which puts it higher. The rope is the ball. Both missiles are free.
6. **The strip's RAM is used twice.** The spec counted on Text48's 14 bytes being the kernel's scratch, and Soundings found that a strip at the bottom keeps them live through the picture. Here the font, the climber and the objects share a page. The six pointers then keep their high bytes all frame, and their low bytes and two more are the cave's scratch. The low bytes are set again on a line under the cave. The cost is that the strip's characters have to be ready in six other bytes, which the game will replace with the values it shows.
7. **Three faults the gates and the sweep found.**
   - The strip's pointers were set in a loop that took two and a half lines. The frame was 264 lines. It is now straight code, 60 cycles.
   - The climber's mask pointer is stepped by its low byte alone. With the climber at the top of the screen it went below its page by the last band, and he was drawn again on the floor. Eight more blank bytes at the front of the mask keep it in.
   - The rope's bit is written part of the way along a line, and my figure for where was a pixel out. The sweep measured it: a write landing at cycle 63 shows from x 122.
8. **A doorway has a sill one line high.** The line under a level's open space places the next object and has no time to put a wall back, so the level's last line has both walls. It is the author's to say if it shows.
9. **Checked.** Gates 1 to 5 at full length: 101,602 frames of 262 lines and 118,366,330 kernel writes in their windows. Gate 6 has three pictures. The sweep draws 300 random rooms in Gopher2600 and compares all 28,320 pixels of each with what the RAM says: every kind of object, all 64 ledges, the climber at 74 heights, and the collision latches agreeing with the picture's pixels in every one.
10. **Cost.** ROM 2,214 bytes free of 4,064, of which the test's own logic is about 360 and will go. The kernel is 400 bytes and its footer 92. RAM 65 of 128 with the test, and a stack of 8.
11. **Next: M2, on the model first.** The spec says what kind a floor's edge is and what a room's one ledge pattern is. It does not say where across the floor the hole is, which level a doorway is on, or how the four levels inside a room connect. Those are the game, and the author should see rooms drawn from the model before any of it is in the cartridge.

## 45. Downclimb: a room is one level, and the screen shows four

**Status:** Proposed by the implementer on the model, 2026-11-29, and accepted by the author the same day on the pictures in `games/02-downclimb/cave/`: "Yes, this is looking good." He added that none of the six games is unlike everything else, that the story running through them is what makes them, and that he likes the one figure being reused.

1. **The spec's room does not fit its own kernel.** The spec has a room as one screen, with four levels of ledge inside it, and one object a level. To come back up through a room the climber needs a way up from each level to the next, which is three ladders. A ladder is an object. So three of a room's four object places would be ladders in every room, and there would be nowhere for a bat, a drip, a coil or the shovel.
2. **So the cell of the cave is one level.** A cell has a floor, a wall on each side and one thing. Its floor is sealed, has a ladder through it, or has a hole. Its right wall is open or closed. The cave is the spec's 16 shafts by 16 levels and the same rules join the cells: a doorway and a ladder go both ways, a drop goes down only, a rope hung at a hole goes both ways for good.
3. **The screen shows four cells of a shaft.** The kernel already draws four levels with a ledge under each, a wall or a doorway on each side of each, and one object in each. Nothing in it has to change. The cave is 64 screens where the spec had 256.
4. **What it buys.**
   - The player sees the drop before taking it. A hole with a floor under it is safe and cannot be climbed back. A hole with another hole under it is a fall that costs a life. Both are on the screen. Decision 28 says nothing may cost the player that they could not see coming.
   - A hole in the bottom of a screen is the one drop whose end is out of sight, so the generator never puts a hole under one.
   - A long pitch is no longer a kind of edge. It is two or more holes in line, and the player can read it.
   - Saving a rope is a choice made with the facts in view, which is the game the spec describes.
5. **What it costs.**
   - Every hole in a shaft is in the same place across, because the kernel has one rope and a screen can have several hung. A shaft's holes line up from top to bottom. There are twelve places and sixteen shafts.
   - 64 screens is a smaller cave to look at than 256, though it is the same 256 places to be.
   - A cell with a ladder coming down into it has nothing else in it.
6. **The cave was chosen by search and proved.** 255 hash constants were tried with the hatch over each of six shafts. 166 caves had three quarters of their cells in reach and a place for each shovel that needs exactly the ropes wanted. The best has the hatch over shaft 10. Its shovel on level 9 comes out with 2 ropes and not with 1, in 59 moves from cell to cell with 3 drops that cannot be climbed back. Its shovel on level 15 comes out with 3 and not with 2, in 78 moves with 5 such drops. 244 of its 256 cells can be reached. It has 105 holes, 61 ladders and 122 doorways, and 26 of its drops are two levels or more.
7. **The other way** is to keep a room as a whole screen and find a second way to draw ladders, which the kernel does not have. A missile could be one ladder a room at one place across, in the climber's own yellow. I did not build it: it makes every room a single ladder shaft with ledges round it.

## 46. Downclimb: the cave in the cartridge, and a climber who can move through it

**Status:** Built by the implementer, 2026-11-29, after the author accepted decision 45. The numbers of moving are the model's first guesses and nobody has played them: how the climber feels is the author's to judge and change.

1. **The cartridge makes the cave the model makes.** Two hashes of a cell's byte, each a few shifts, adds and exclusive-ors, give its floor, its right wall and its thing. `BuildScreen` makes the four cells on the screen from them, into the same 21 bytes the kernel draws from. The logic then reads those bytes as its map and never hashes again, except for a coil's bit.
2. **A screen is made on a black frame.** Making one takes up to twenty hashes, about 30 lines' time, and vertical blank and overscan do not have that between them. So the frame after a doorway, a new screen, a rope hung, a coil taken or a life lost has no picture: everything is off after a cave, and the frame is black. The logic still runs on it, so the model and the cartridge stay in step.
3. **The hung ropes are a list of 12 cells,** where the spec had a bit for each of 256 rooms in 32 bytes. That is 19 bytes of RAM back. A player cannot hang a thirteenth rope. Game 4 starts with 6 and there are 14 coils in the cave.
4. **How the climber moves,** each of these the model's number:
   - He walks a pixel a frame.
   - Fire jumps the way the stick points, or straight up: 19 pixels across and 10 lines high, in 19 frames.
   - A hole is 16 pixels wide. He falls when both boots are over it, which is 11 places of x, so a jump clears it with 8 pixels to spare.
   - He falls 2 lines a frame, a level in a third of a second. A fall of one level is safe. A fall of two costs a life.
   - A ladder is taken with up or down from within 4 pixels of it, and climbed 2 lines every second frame.
   - Down at the edge of a hole takes the rope that is there, or hangs one if he has one, and a second down starts him on it. Up at a rope's foot takes it. Level with any floor on the way, left or right steps off.
   - A coil is picked up by walking onto it.
   - A lost life puts him back where he last stood on a floor. The spec had where he came into the room, but with four cells on a screen that can be a fall he is still in.
5. **A ladder down through the bottom floor shows in it,** as three rows of rungs. The kernel already placed an object for the floor's ledge and drew nothing with it. Without this a ladder out of the bottom of a screen could not be seen from above.
6. **The climber can be part of the way off the screen.** A ladder or a rope through the ceiling or the floor is climbed across the join: the screens change when his boots are above the cave's fifth line pair or below its ninety-second, and he is drawn cut off on both. The mask table is 201 bytes for that, where it was 183.
7. **The proof's routes are walked.** `tools/walk_route.py` plays the two routes gate 7 finds with a stick and a button on the model's movement: every jump, ladder, rope and drop. Both go through with no life lost, in 1 minute 29 seconds for the shovel on level 9 and 1 minute 51 for the one on level 15. Section 2's marks, under ten minutes and under six, are generous beside that.
8. **Gate 8** runs the cartridge beside the model and compares every byte of the game's state after every frame, with the screen's 21 bytes against the model's cave. 92,800 frames, none different. Its players are a random one, the route's pilot, the pilot with wrong turns, and one that is put at the lip of a long drop and walks off. They made 668 screens, went through 333 doorways, hung 66 ropes, jumped 198 times, lost 154 lives and ended 50 games. Seven changes to the model's numbers each made it fail, two of them only after I gave the pilot a climb to the hatch and made it survive a cave with no route.
9. **Checked.** Gates 1 to 5 at full length: 102,117 frames of 262 lines, the black frames among them, and 118,269,635 kernel writes in their windows. Gate 6 has three pictures of the game and three of the kernel test. The sweep passes with the climber cut off at the top and bottom and a ladder in the floor: 300 rooms.
10. **Cost.** ROM 825 bytes free of 4,064. That has to hold the shovel, three hazards, the clock, the title and ending, the compass ping and sound, which the spec puts at about 650 with its margin: it is tight, and 77 bytes of gaps before page boundaries can be filled. RAM 90 of 128 and a stack of 8, so 30 free.
11. **Not built:** the shovel can be seen and not taken, there is no way out of the hatch, and bats, drips and rotten floors do nothing yet.

## 47. Downclimb's M5 and most of M6: the shovel, the way out, the hazards, the clock and sound

**Status:** Built by the implementer, 2026-11-29. The rules are the spec's, with the changes below. Every sound and the hazards' numbers are first guesses nobody has heard or played: they are the author's to judge.

1. **The shovel and the way out.** Walking onto the shovel takes it. The strip then shows a pip between the level and the ropes, and the ping leads to the hatch instead. Climbing the diggers' rope to the top with the shovel ends the game. Without it the rope stops there, as before.
2. **The clock** counts up from the first frame of a game, in minutes and seconds, and stops at 99 minutes. It is shown only when the game is over, with the mark, as section 2 says.
3. **The mark** is the spec's: one for bringing the shovel out, one for under ten minutes, one for under six, one for no life lost. A game that ends with every life lost has no mark. The proof's routes, walked, take 1 minute 34 and 1 minute 55, so the two clock pips are there for a player who knows the way.
4. **The hazards.**
   - **A bat** flies a pixel a frame from wall to wall at one height, 11 pairs above its floor, over a walking climber's head. It knocks him off a rope he is climbing past it: he falls, and the fall counts from there. On a floor it cannot touch him. Section 2 had the bat on a ladder too. It is not: the ladder is drawn by the same player as the bat, so a cell has one or the other.
   - **A drip** hangs from the ceiling and falls every two seconds, a pair a frame, 17 frames from the ceiling to the floor. It costs a life if it falls on him. All the drips on a screen fall together.
   - **A rotten floor** is not built. The model takes it as whole, and the 24 cells that have one have nothing in them. It needs about 40 bytes and there are 620.
5. **The title.** Power-on and SELECT show the first screen with the game waiting and the ping sounding. Fire or RESET starts the game. The series bible has a title on every cart. This is Piton's way, which costs nothing: the first screen is the title.
6. **The compass ping** sounds on every new screen, on channel 1. Its pitch is the number of cells to the shovel, or with the shovel to the hatch: highest in the cell itself and a step lower for each cell further. Two notes mean nearer than the last ping, one note further or the same, as in Piton. The distance is in cells across and down, not along the way, so it can point at the shovel through rock.
7. **Sound on channel 0,** one byte and a count as in the other two games: a jump, a landing, a rope hung, a coil, the shovel, knocked off a rope, a life lost, and out of the hatch.
8. **Room for it.** The new rules took about 700 bytes and only 825 were free, so the layout was packed. The cave's own numbers moved out of the kernel's table page into a file of their own, `src/cave.inc`. The four blocks that must each sit inside one page are now placed one after another after the kernel with one ALIGN between them, where there were four. Text48's two helpers, which this game does not use, are left out by a switch in `shared/text48.inc`. That gave back 488 bytes.
9. **Two faults gate 8 found.**
   - The random player climbed up a ladder he was already at the top of, and the cartridge took him a pair above the floor and then through the top of the screen. The model stopped him. Both now stop.
   - The strip's characters were set on one line under the cave. With the shovel held on level 10 or below they took 4 cycles too many, and the frame was 263 lines. They are now set over two lines.
10. **Checked.** Gates 1 to 5 at full length: 102,129 frames of 262 lines and 118,075,080 kernel writes in their windows. The walk now starts on the title. Gate 7 and the walk of both routes pass, the walk now taking the shovel and climbing out with it while bats fly and drips fall. Gate 8: 106,600 frames, every byte of the game's state the same in both, with the sound chip's registers. Its players took the shovel out 4 times, with marks of 2, 3 and 4. A player hung on ropes at the edges of a bat's reach was knocked off 14 times, and one stood under drips and lost 36 lives to them. Five more of the model's numbers changed one at a time each made it fail, twelve in all. Gate 6 has four pictures of the game, the end screen new. The sweep of 300 rooms passes.
11. **Cost.** ROM 620 bytes free of 4,064. RAM 97 of 128 and a stack of 8, so 23 free.
12. **Not built:** the rotten floor; the manual, the box and the page; and the spec's stretch list. The rotten floor is decision 48.

## 48. Downclimb: the rotten floor

**Status:** Built by the implementer, 2026-11-30. The half second is a first guess for the author to judge in play.

1. **What it is.** A patch of floor one hole wide, 16 pixels, in the half of the floor that has no hole, at the same place across as the shaft's hole is in its own half. So the patches in a shaft line up, as the holes do. Light brown stones lie on it, drawn by the level's object, so the player can see it before stepping on it.
2. **What it does.** A boot on the patch for 30 frames in a row, half a second, and it gives way: the stones go and a hole opens where they were. He falls one level, which is safe, because the floor below is never a hole in that half. Stepping off it before then starts the count again. It is whole again when the screen is next made: through a doorway, off the top or the bottom, after a lost life, or when a rope is hung or a coil taken on that screen.
3. **Why a patch and not the whole half.** The spec's table of ledge patterns had a whole half given way. That gap is 64 pixels, too wide to jump, and walking across it takes over a second, so a player crossing the floor to a doorway could not get back across on the same visit. A patch one hole wide can be jumped once it has given way, and walking across it takes about 21 frames, under the 30. The proof can therefore still take a rotten floor as floor.
4. **Where there is none.** In the cave's bottom level, where a hole would drop him out of the cave, and in a cell with a ladder down through its floor, where the ladder could stand in the patch. That leaves 16 of the 24 cells the hash gives.
5. **The logic tells the two holes apart.** A floor's byte with the bits of the shaft's own hole has that hole, where a rope can be hung. The other half's bits are the patch. Before this, any floor byte that was not 0 meant the shaft's hole.
6. **Checked.** Gates 1 to 5, gate 7 and the walk of both routes pass, unchanged: neither route stands on a patch. Gate 8 over 106,600 frames: patches gave way 5 times and he fell through 3, the faller now also being put on patches and at their edges. Changing the 30 to 31, or the reach of a boot from 11 to 10, each made gate 8 fail. Gate 6 has a new picture, g-rotten, of a patch given way with the climber falling through it, and g-rope changed because its screen has stones on level 1. The sweep of 300 rooms now draws all eight kinds.
7. **Cost.** 113 bytes, where decision 47 guessed 40: the two kinds of hole have to be told apart in four places. ROM 507 bytes free of 4,064. RAM 99 of 128 and a stack of 8.

## 49. Downclimb: the game says what it is for

**Status:** Asked for by the author, 2026-11-30, and built the same day. He worried that a player could climb down and never find the shovel, or find it and not know it has to come back up.

1. **The title shows the shovel.** On the first screen, while the game waits, the shovel stands on the first floor a little right of the climber. When the game starts it is gone, and the ping leads to where it really is.
2. **With the shovel, the ping sounds on every level climbed,** on a ladder or a rope, and not only on a new screen. Each level up is nearer the hatch, so it is two notes: the sound that already means nearer. Going up then sounds right at once.
3. **The manuals say it too.** Downclimb's says the shovel has to be carried out. Undercut's will say the digger found it in Downclimb, so a player who starts with Undercut can go back and play that.
4. **Checked.** All the gates pass. Gate 8 over 106,600 frames now hears 324 two-note pings where it heard 270. Moving the title's shovel a pixel in the model alone fails gate 8 on the first frame. The pictures g-start, g-shovel and g-rope changed and were approved again: the scenes now start a game before they move the climber, so the title's shovel stays on the title.
5. **Cost.** 25 bytes. ROM 482 free of 4,064.

## 50. The Deep Six collection: one page first, one cartridge later

**Status:** Settled by the author, 2026-11-30. The website comes first. The 32K cartridge is a definite plan for later, with passwords between the games.

The author asked for more than one way to play: each game on its own, and the six together with a menu where a game is greyed out until the one before it is finished. Each game still has to push plain 4K on its own. A collection holds the games and does not change what they are.

1. **The single games stay as they are.** Each is 4,096 bytes with no bank switching and no extra chip, played on its own page or on a cartridge of its own. Nothing in a game is locked.
2. **First, a collection page on the site.** One page with the six in the trip's order: Soundings, Downclimb, Undercut, Piton, Rail Ghost, Cloudbase. The first is open. Each of the others opens when the one before it has been finished.
   - **Finished** means the game ended with a mark of 1 or more: the trip's goal reached, such as the shovel brought out of Downclimb.
   - The page reads the mark at `$80` when a game ends. Every game keeps it there already (series bible, section 5). No game changes for this.
   - Progress is kept in the browser, with a way to clear it. A game already opened stays open.
   - This lifts the hold in decision 3 for one thing only: the page reads a result to open the next game. Nothing a player carries in one game changes how the next one starts.
   - The emulator must be able to read a RAM byte. Stellerator was the first choice for the hub because it can press console switches. Whether it can read RAM has to be checked before this is built, and Javatari.js is the fallback.
   - Build it once three or four games are finished, so that the locks have something to open.
3. **Later, a 32K cartridge.** All six games and a menu, with bank switching. Each game sits in a 4K bank of its own, byte for byte its own except for a few bytes that hand back to the menu when a game ends. Every game leaves $FFE0 to $FFF9 empty (gate 1), and the switching goes there.
   - The menu greys out a game until the one before it is finished, as the page does.
   - **Passwords between the games.** A cartridge keeps nothing once the console is off, so when a game is finished the menu shows a short password, and entering it later opens the next game. The passwords live in the menu's bank, not in the games.
   - The single 4K cartridges and their ROMs stay as they are. The collection's copies are the only ones with the hand-back bytes.
   - Its own spec is to be written once all six games are finished.
4. **The manuals link the games.** Undercut's manual says the digger found the shovel in Downclimb, and a player who starts there can go back and play it. The other manuals do the same where the story hands over.

## 51. Downclimb's manual and box

**Status:** Made by the implementer, 2026-11-30, as Soundings' were in decisions 41 and 42. The story is a draft for the author to rewrite, and the box painting is his to accept or replace.

1. **The manual,** `games/02-downclimb/MANUAL.md`, follows Soundings' booklet: the story, where the cartridge fits, the controls, the screen and strip, ropes, the ping, what is in the shaft, the shovel and the way out, lives, the clock and mark, the switches, tips, how it was made, and the map past a warning.
2. **Where it fits** says Undercut begins at the top of the shaft with the shovel, as decision 49 asked.
3. **Its pictures** are gate 6's frames, scaled by `tools/manual_pictures.py`, and the map is `cave/map.png` from the model. One new scene, g-things, shows a bat, a rotten floor, a coil and the shovel's **+** in the strip.
4. **The box** is painting A, seed 19 of the second prompt: the climber on a rope against the rock. `art/README.md` has both prompts and why the first was not used. The tag line is "Go down for the shovel, then climb back out".
5. **The page,** `hub/downclimb/`, follows Soundings' page, with the browser player, four of the manual's frames, the download and where it fits. The series page now shows Downclimb as out and lights it on the trip's map, and Soundings' and Piton's pages link to it.

## 52. Undercut's M1: the model

**Status:** Built by the implementer, 2026-11-30, after the author said to go on to the next game. M1 is for the author to review before the rules go into the cartridge. Every number is a first guess.

1. **The model,** `games/03-undercut/tools/undercut_model.py`, plays the spec's rules a frame at a time: the shaft made a row at a time from the series' LFSR, digging in two bites, boulders that wobble and fall, diamonds from long falls, shattering, the grub, the creeping roof, lives, score and mark. Sound, the title and the ping are M5's.
2. **Where the spec left a rule open, the model chose:**
   - **The bite** takes the half of the cell nearer the digger, or the left half going up or down.
   - **A boulder** is held up by dirt, by a thing or by a falling boulder under it. The digger and the grub do not hold one up. It wobbles three stages of 16 frames, about 0.8 seconds, then falls a cell every 8 frames. Two can fall at once and a third waits, wobbling.
   - **A thing sits in an open cell.** The generator clears the cell it puts a thing in.
   - **The grub** comes out of an open cell in the top row every 4 seconds or so while there is none, and steps toward the digger every 32 frames through open cells. The spec had 10. At 10 it caught a digger going straight down every few seconds, because digging a row takes 26 frames. At 32 it follows and catches only a digger who stops.
   - **A lost life** removes what took it: the grub, or the boulder, which shatters. The creep stops for 2 seconds. When the roof takes a life the digger is put back in the top row with his cell opened.
   - **Lives** are 3 in game 1 and one more for each game after, as in the spec. **The score** is one for each new row reached, 5 for a gem, 20 for a diamond and 10 for a grub crushed.
   - **The creep** starts at a row every 3 seconds and speeds up with depth to a row every 1.1 seconds, faster at A. Digging straight down takes 0.43 seconds a row. While the digger is below row 6 the view scrolls two lines a frame.
   - **The last row** of dirt, row 1,002, has no thing in it, so no boulder falls into the Hollow.
3. **The shaft,** seed $2BA7: 1,005 rows with 417 boulders, 80 gems and about 192 pockets. `shaft/chart.png` shows all of it.
4. **Checked.** `tools/prove_rows.py`, gate 7: every boulder is made resting on dirt, the end can be dug to, and a million frames of a random stick keep the rules: no row with two resting things, never more than two falling, and the digger always has a way to go away from the walls. Against a wall, one boulder beside him and one below can leave only the way he came, and this happened in 179 of the million frames. `tools/dig_route.py`: a careful digger breaks through in 7 minutes 5 seconds at B and at A with no life lost, a score of 1026 and a mark of 4.
5. **What the author should judge,** with `shaft/dig.gif`: whether the creep is too slow, since the careful digger was never close to the roof; whether the mark's thresholds of 100, 250 and 500 are too easy for a score that counts rows; and the spec's open questions in section 14.

## 53. Undercut's M2 to M4: the game in the cartridge

**Status:** Built by the implementer, 2026-11-30, after the author looked at the model's pictures and said it felt okay and he would test it in Stella. The numbers are still decision 52's first guesses, for him to judge in play.

1. **What is in:** the title as the first screen, fire or RESET to start, the generated shaft, digging in two bites, boulders that wobble, fall, land, shatter and turn into diamonds, gems, the grub, the creep and the roof, lives, the score, the breakthrough and the mark. Not yet: sound, the ping and a title logo, which are M5.
2. **The digger is the series' figure,** the same ten rows as in Piton and Downclimb, in place of the spike's own.
3. **Movers in the picture.** The two falling boulders and the grub are not stored in the rows. Before each picture they are put in their rows' thing bytes and taken out again after it, so the logic and gate 8 see only the resting things. A mover in a row with a resting thing shows on odd frames, the flicker the spec allows.
4. **Time.** A new game's twelve rows take longer than overscan has, so a new game is made on a black frame, as Downclimb makes a screen. The creep, with the row shift and the new row it brings, runs in vertical blank, which had time to spare. The model's step runs the creep first to match. The grub comes out on frame 4 of every 256 rather than frame 0, which is also a boulders' frame, and a boulder's support looks at the dirt under it before anything slower. Overscan now keeps 575 cycles at the least, and vertical blank 916.
5. **A fault gate 8 found.** The routine that says what is in a cell skipped an instruction with a `bit` opcode, which set the Z flag from memory. The grub then took a boulder's cell for an open one. One more instruction fixed it.
6. **A falling boulder stays grey.** The spike's colour table drew it orange.
7. **Checked.** Gates 1 to 5 at full length: 102,371 frames of 262 lines, every kernel write in its window, a stack of 12 of the 12 reserved. Gate 7 and the careful digger pass. Gate 8: 132,000 frames with every byte of the game's state the same in both, among them two digs to the breakthrough, 55 boulders falling, 31 diamonds made, 19 boulders shattered and 12 lives lost to the roof. A new player in gate 8 sets up a boulder over three open cells and takes the diamond. Changing the grub's step, the fall a diamond needs, the creep at A or the shaft's seed in the model alone each make gate 8 fail. The kernel's sweep of 200 grids and its three pictures pass with the new figure.
8. **Cost.** ROM 1,538 bytes free of 4,064. RAM 110 of 128 and a stack of 12, so 6 free.

## 54. Undercut after the author's first play: pressure, push, sound

**Status:** Asked for by the author, 2026-11-30, after his first play in Stella. He said he did not know how to play, nothing seemed like an obstacle, a roof hit showed no penalty he could see, and digging did not look like digging. He approved seven changes.

1. **A faster roof.** The creep's table is now 44 to 88 256ths of a line a frame by depth band, a row in about 81 frames at the top and 41 at the deepest. It was 20 to 52, a row every 3.4 seconds, which a digger outran eight times over. At A it adds 16, not 12.
2. **A grub you have to deal with.** It steps every 24 frames, not 32. Digging down takes 26 frames a row, so it now gains on a digger who stops or goes round. As fast as walking, which was offered, was tried on the model and rejected: it caught a digger who never stopped about every 20 seconds. The careful digger, which ignores the grub, loses 3 lives to it on the way through, so the dig check now gives it lives enough and passes when it breaks through with nothing but the grub ever catching it. Gate 8 plays it in game 4.
3. **Fire pushes a boulder.** With fire held, left or right into a resting boulder moves it a cell along its row if the cell beyond has no dirt, no falling boulder and no grub. He steps where it was. A pushed boulder with nothing under it wobbles and falls as any other, which is how the player aims one at the grub. It was the spec's first stretch item.
4. **Sound,** brought forward from M5, on the series' driver: channel 0 for the bite, push, wobble, landing, shatter, diamond made, gem, diamond taken, life lost and breakthrough; channel 1 a short low knock each time the rows move up, so the rumble keeps the creep's time. The title logo and the series' ping are still M5.
5. **He swings the shovel,** the one from Downclimb. For the first four frames after a bite he holds it raised and then with its blade in the dirt until he moves. Bit 0 of `flags` says his last act was a bite. The kernel now reads his shape from a RAM byte, a cycle more in his row's seam only.
6. **A life lost you can see.** While the creep waits after a hit he blinks, and for its first 16 frames the shaft behind him flashes red. The footer clears the colour before the strip.
7. **The diamond looks like a prize.** It has its own shape, flat on top, and is pale cyan. The gem is now ruby red, so the two cannot be mistaken. White was tried for the diamond, but the emulator draws it the same as the last wobble's grey.
8. **Checked.** Gates 1 to 5 at full length, gate 7, the careful digger, the sweep and the three kernel pictures, approved again for the diamond. Gate 8: 136,000 frames with every byte the same in both, now with the sound and the shovel flag compared, among them 22 pushes, 15 grubs crushed under a pushed boulder, 33 diamonds made and 2 breakthroughs. Changing the grub's step, the creep at A, the wobble's sound, the push sound's length or the rumble's length in the model alone each make gate 8 fail.
9. **Cost.** ROM 1,261 bytes free of 4,064. RAM 113 of 128 and a stack of 12, so 3 free.

## 55. Undercut: stamina, rock, the pick, worms and caverns

**Status:** Asked for by the author, 2026-11-30, after a second play. He found the game repetitive, with no strategy beyond digging down and taking the odd gem, and gems and diamonds with no purpose but points. He proposed a stamina bar in place of lives, a pick that digs rock, and worms from the sides with the grub from the top, and approved the whole plan.

1. **Stamina, not lives.** One byte, the one the lives used, 0 to 255. Every cell dug out costs 1, a rock dug with the pick 2. A gem gives back 24, and 8 more for each game number after the first, so the game number now sets this. A diamond gives 64 and a crushed grub or worm 16. A falling boulder takes 64, the roof 48, the grub 24 and a worm 16, and each hit still pauses the creep and blinks him. Under 64 he is tired: every bite takes 6 frames longer and the bar turns red. At 0 the game is over.
2. **The bar** is two lines of reflected playfield above the strip, growing out from the middle, so it needs no store in the middle of a line. Green, red when tired. The footer works out its length from `stam` each frame.
3. **Gems keep coming.** Their share is now 36 in 256 at every depth, not falling from 36 to 14. Deep down they had become too few to live on: 24 in the last 500 rows. The shaft now has 124.
4. **Rock** is a new thing, slate blue, which no shovel digs and nothing pushes. Its share rises from 0 at the top to 60 in 256 at the bottom: 137 in the shaft. It is one cell, because a row has one thing, so it bends a route rather than blocks one.
5. **The pick** lies in the cavern at row 317. Walking into it takes it, with the breakthrough's two notes, and it shows beside the score. With it a rock goes in one bite and every bite takes 6 frames, not 10. Bit 2 of `flags`.
6. **Worms.** One comes out of a wall two rows below him every 256 frames when there is none, from the left when the rows made are even. Every 16 frames it eats the next cell along its row, until a thing is in its way or it reaches the other wall. Its tunnels undermine boulders and open ways for the grub. It is the fourth mover: one byte in `mpos` and one in `saved`, and bit 1 of `flags` for its way. The LFSR is not used, so the shaft stays the same in every game.
7. **Caverns.** Rows 60 to 62 of every 64, from row 124: 14 of them. They are open, but a cavern row keeps dirt under whatever is above it, so every boulder still starts on dirt and gate 7's rule holds. The pillars are what a player digs to drop a boulder far enough to make a diamond.
8. **The dig check** now has the careful digger go up to three columns aside for a gem and anywhere in its row for the pick. It passes if it breaks through at B and at A on its own stamina, and if the same digger taking no gems wears out: it does, at row 219. It broke through in 6 minutes with its stamina never under 79.
9. **Checked.** Gates 1 to 5 at full length, gate 7, the dig check, the sweep and the kernel's three pictures, approved again because the random scenes now draw the new kinds. Gate 8: 136,000 frames with every byte the same in both, among them 505 worms, 16 worms crushed, 24 rocks dug with the pick, the pick taken twice and 13 times tired. Changing what a gem gives, what a worm takes, the worm's frame, the caverns' rows, the pick's row, the tired delay or what a crushed creature gives, in the model alone, each make gate 8 fail.
10. **The dirt stays as it is.** Three block looks were mocked up: a dashed line through each row, a thicker one, or notches along each row's top. None gives separate blocks, because a gap between them would halve every cell, and the author chose to keep today's rows. The author's decision.
11. **Cost.** ROM 510 bytes free of 4,064. RAM 115 of 128 and a stack of 12, so 1 free.

## 56. Undercut's manual, box and page

**Status:** Asked for by the author, 2026-12-01: "Lets update the manual, and if needed the landing page." Undercut had no manual, so this is its first, on the pattern of Downclimb's (decision 51). Built the same day. Nothing is published: a push that touches `hub/` would publish it, and he has not asked for one.

1. **The manual** is `games/03-undercut/MANUAL.md`. It has the story, where the cartridge fits, the rules as built after decision 55, the switches, tips, how it was made, and the map at the back. The story is a draft for the author to rewrite, as the others are. New to the story, and his to keep or cut: someone was down here before him and left the pick in a cavern. Who it was is left open. It says the shovel is the diggers' from Downclimb.
2. **Eleven screens the cartridge drew.** `tools/manual_scenes.py` plays the careful digger of the dig check on the model, and the digger who takes no gems, and keeps the first frame that shows each thing the manual needs: a bite, a falling boulder, the grub, a worm, a hit, the cavern with the pick, the pick in hand among rocks, a tired digger, the breakthrough and a game worn out. It writes them as gate 6 scenes in `tools/scenes.txt`, each the model's RAM poked into the cartridge, which then draws two frames. Gate 8 has the model and the cartridge agree on that RAM, so each is a frame the cartridge reaches in play. With the title, they are gate 6's game pictures, and `make pictures` now checks them with the kernel's three. `make scenes` writes the file again after a rule changes.
3. **The map** is the whole shaft from the model, four columns of 251 rows, with the pick and the Hollow marked: `tools/manual_pictures.py`, `make manual`.
4. **The box.** Twelve paintings from three prompts, on the author's machine as before. The prompts and what each gave are in `games/03-undercut/art/README.md`. The one used is the digger from behind with his shovel in a red-lit cave and a shaft of light ahead. Two of the three prompts went wrong: "digger" painted digging machines, and "explorer" showed his face, which the series does not. None of the twelve has the boulders, gems or worm asked for.
5. **The site.** `hub/undercut/` has the game page, with the game in the browser, four screens, the cartridge file marked as a test build, the manual, and where it fits. The series page now shows Undercut's box as out, lights it on the map of the trip, and adds it to the buttons at the top. The other three games' pages link to it in their lists of the six. `hub/build.py` builds it with the others.
6. **Checked.** Gate 6 passes with the eleven game pictures and the kernel's three. The site builds, and every local link on the five pages resolves. The pages have not been opened in a browser, and the game has not been played there. Its player is the same as the other three pages' with the file name changed.

## 57. The relics: each game ends on the thing the next one needs

**Status:** The author's, 2026-12-01. He wants it in the manuals and on each game's ending screen. The table in `02-series-bible.md`, section 3, is the plan. He chose the lantern for Piton and the sounding lead for Cloudbase the same day.

The author asked whether the end of each game could hand the player the thing the next game needs, with Cloudbase handing back to Soundings so the six make a circle. Each game still stands alone and can be played in any order.

1. **Nothing carries in the cartridge.** A relic is on the last screen of one game and in its manual, and the next game starts with it the same way every time. Decision 3's carry stays on hold. This is decision 13's rule, that the last screen of one cart is the first screen of the next, made concrete with an object.
2. **The chain.** Hatch, shovel, rope and piton, lantern, canopy, sounding lead. Two links were already built: Soundings ends on the hatch and Downclimb on the shovel. Section 3 of the series bible has the table.
3. **Someone was here first, and the story does not say who.** The pick in Undercut's cavern, the piton and rope at its floor, and the cut stones in Piton belong together: somebody came this way before you. The manuals leave it at that, the way the story leaves open what is above the cloud. It asks the player to accept one thing it does not explain, and it gives the series a question that runs under the main one.
4. **Bytes.** Soundings has 645 free and Downclimb 482, and both already show their relic. Undercut has 510. Piton has 26, which may not hold a lantern; if it does not, Piton's relic is in the manual only until Piton is reworked. Rail Ghost and Cloudbase are not built, so their specs take the relic from the start.
5. **Printed relics.** The author plans to offer each relic as a 3D-print file to download from the game's page, and to print them for anyone at cost and postage. The pick is a seventh, outside the chain. Nothing is modelled yet. Open: the licence for the files. CC BY-NC 4.0, the licence for the text, would fit.
6. **The book.** Added later the same day: the author plans a book on the series, and lore, backstories and myths go there. The manuals hint and the book can tell. The series bible says so under the relics.
7. **Done now.** The series bible has the chain. Undercut's story ends on the piton and rope and leaves the pick a mystery.
8. **Undercut's relic, built the same day.** When he breaks through, a piton appears in the side of the hole he came down, with its rope running to him, and he hangs from it: a new pose with his arms up and a rope above his hands. The piton is a thing of kind 13 in the row above him, so the model sets it too and gate 8 compares it. That row is always open and holds nothing, because it is the last row of dirt and he came down through it. All the gates pass, and gate 8's careful digger breaks through twice with the piton in place. Gate 6's g-through was approved again after a look, and the manual's picture and text match it. 36 bytes: ROM 474 free of 4,064. The pick's glyph for the strip moved to the font's page to make room in the kernel's.

## 58. The hero's look, and Downclimb's box painted again

**Status:** The author's, 2026-12-01. He noticed that Downclimb's box showed the climber's face, and chose painting A of the new ones because "the helmet fits better".

1. **The rule held everywhere else.** Soundings' box has no figure, Undercut's shows him from behind, and Piton's hides the face in the shadow of the visor. Downclimb's showed it clearly through the visor, and its spare painting showed it too. Decision 51 checked for a helmet and missed the face.
2. **The new box.** Sixteen paintings from four prompts, and only the two that show none of the face were kept: `games/02-downclimb/art/README.md` has the prompts. Painting A, the one used, is the climber in a full yellow helmet with a dark visor at the bottom of the shaft. The old paintings were taken out of the repository.
3. **The hero's look, from now on:** a yellow suit and a full yellow helmet with a dark visor, as on Downclimb's new box. The 3D figure, the comics and the boxes still to come keep to it, so a hero who appears in several places looks like one person. A hood, an open helmet or a hard hat is not his look.
4. **Piton's helmet reads as white or silver,** where the hero's is yellow. The glare can explain it, and the face is hidden, so it stays for now. If Piton's box is ever painted again, it gets the yellow helmet.
5. **Checking a painting:** look for any part of the face, a profile, a nose or an ear, as well as for a helmet. Asking the model for no face is not enough on its own.

## 59. The play panel: controls beside the screen

**Status:** Asked for by the author, 2026-12-01: the play window should be like Wake Diver's, with the controls clearly explained to the side. Built the same day.

1. **The layout.** On each game page the screen is on the left and a panel on the right holds a table of controls, the console's switches and what each switch does. Below 860 pixels the panel goes under the screen. Before the game is switched on, its title screen shows faintly behind the Switch on button.
2. **Each game's words.** Each play section now opens with where it is in the series, a heading in its own verb (dive, climb, dig, swing) and one sentence on what a run is for. The controls are the manual's, as keys: the arrows and Space. What SELECT and the left difficulty switch do is said for that game.
3. **Not changed.** The player script and the buttons' ids are the same, so the emulator, RESET, SELECT and the difficulty switch work as before. There is no sound button: the Deep Six player has no mute, and adding one means rebuilding it.
4. **Checked.** Two of the panels were drawn at desktop and phone widths. The pages have not been played in a browser since the change.

## 60. One title for the family, and room in Piton for it

**Status:** The author's, 2026-12-01. He wants all six title screens in one style "so it feels like a family", and asked for a pass to free memory in Piton first.

1. **The style: rainbow stripes.** Of four mock-ups on Soundings' title (white lines, rainbow stripes, a black name on a rainbow band, rainbow letters), he chose rainbow stripes above and below the game's name, where the score strip sits. The colours come from the line number, so no table is needed: about 25 bytes, and about 30 more for the name in narrow letters, as Soundings already has. The other two rainbow styles need their own copy of the text routine, about 100 bytes, because it has no time on a line to change colour. The stripes are a nod to Activision's rainbow, the kind of homage the series allows.
2. **Why it matters.** It is one more thing that ties the six together, beside the figure, the ping and the relics. The goal stays: six plain 4K games, each built on falling or going down, paying homage to the likes of River Raid, Pitfall! and H.E.R.O. without copying them.
3. **Piton's room.** Piton had 26 bytes free. A pass that changes nothing a player can see, hear or do freed 151: it now has 177. Gate 8 passes, gate 6's pictures are unchanged without approving them again, and the new ROM was also run beside the old one frame by frame on gate 8's players, with every RAM byte and every TIA write compared: identical but for scratch bytes that are rewritten before use and one value on a line that is never shown. Overscan's least headroom went from 3.0 lines to 2.9. `games/04-piton/LEDGER.md` lists the savings.
4. **The card, built the same day in all four games.** A rainbow stripe below the name could not be seen where the strip sits: the picture is blanked from line 231, a rule all six share. The author chose to move the title to the middle of the screen, so it is a card of its own: `shared/title.inc`, 75 bytes, black with the name in Text48's narrow letters and five lines of rainbow above and five below, the hue moving on a step a line. While a game waits on its title, the card and the game's first screen take turns every 128 frames, the card first. SELECT shows the first screen first, so the game number can be read. Bytes free after: Soundings 531, Downclimb 307, Undercut 354, Piton 40.
   - Each game keeps gate 8: a card frame does whatever the game's own picture does to RAM. In Soundings and Downclimb that is the collision read, now a subroutine both paths call. Where gate 8 compares the frame count, SELECT's order is kept in a spare bit or byte: Downclimb a bit of `flags`, Undercut the first byte of `saved` (unused while it waits), Piton a new byte, `cardCnt`.
   - On card frames overscan starts within a few cycles of where it does after the strip. The first try started it earlier and the frame came out 261 lines.
   - Gate 6: each title scene now shows the card, and a new scene 150 frames in shows the first screen, which the manuals use. All the other pictures are unchanged.
   - Soundings' ping at power-on now plays under the card, so its light along the wall is not seen. The sound is the same.
5. **Next:** Piton's lantern, in the 40 bytes left. Rail Ghost and Cloudbase take the card from their specs.

## 61. The title card, livelier: figure, relic and a rolling rainbow

**Status:** The author's, 2026-12-01. He found the first card "consistent, strong but a little bland", and asked for all four ideas offered: a rolling rainbow, thicker stripes, the name in yellow, and the figure, with each game's relic beside him instead of the figure alone.

1. **The card now.** Each band is five colours two lines deep, and the colours roll a step every 8 frames from a counter the game names. Grey is left out. The name is in the figure's yellow, $1C. A game that names a figure and a relic has them stand on the top band at double width, three lines a row: the hero and the thing that game is about. Soundings shows the hatch, Downclimb the shovel and Undercut a piton through a coil of rope, the relic it hands to Piton. Piton's lantern waits for its own room.
2. **Cost.** The card's code is 180 bytes where it was 75, most of it placing and drawing the two figures. Bytes free: Soundings 416, Downclimb 202, Undercut 239, Piton 7. Piton has the rainbow and the yellow name but no figures: it needs another shrinking pass first, then the lantern, for its ending and its card.
3. **Checked.** All gates pass in all four games. Each title picture was looked at and approved again.

## 62. Piton: a second shrinking pass, and the lantern

**Status:** Done 2026-12-01 and 2026-12-02, after the author said go. The squeeze changes nothing a player can see, hear or do. The lantern is decisions 57 and 61.

1. **The squeeze.** 80 more bytes with play, sound and picture unchanged: the multiply as a loop, shared 16-bit shift and sign helpers, and smaller tidyings. The new ROM was run beside the old one frame by frame, as in decision 60. Rope frames got slower, and the room-build frame stayed the costliest.
2. **The lantern.** The title card shows the climber and the lantern, as the other three show their relics. A won run ends with the lantern hanging from the rail end, lit, so the last screen hands it to Rail Ghost. A win is a run over with lives and time left, so nothing new is stored and the model did not change. To pay for it: zero writes to registers that were already zero, the rope's sine and cosine from the shared tables, and small helpers.
3. **Cost and headroom.** 3 bytes free. Overscan's least headroom went from 2.9 lines to 2.4: the tightest frame is now a piton holding in mid-air. All gates pass; m5-wait was approved again and m5-won, the new ending, was approved.
4. **Kept.** On the won ending the climber hangs just beside the rail end and covers part of the lantern. The author looked on 2026-12-02 and kept it: it reads as the hero holding the lantern, which suits the hand-over to Rail Ghost better than a lantern on its own. A rock frozen mid-fall at the moment of winning would show in the lantern's orange, which should be rare.

## 63. Rail Ghost's spec revision pass

**Status:** Made on 2026-12-02, after the author said to go on to Rail Ghost. The spec's new section 0 has it. The author accepted every proposal the same day: one life, a dead lantern that blinds and does not end the run, a junction taught by the line itself, 400 segments for now, and a pale blue ghost that the dark does not hide.

1. **Bytes.** Every game so far used 1.8 to 2.0 times its spec's estimate. At that rate Rail Ghost fills its cartridge, so stretch items 2 to 5 are taken as not fitting. The ghost is protected: nothing from the stretch list goes in before it.
2. **The ghost is player 0.** It is always level with the cart, so it needs no reposition. Sharing player 1 would have made gaps and beams flicker, against decision 13.
3. **The trip.** The family title card with the canopy. The first screen is Piton's last, the lantern at the rail end. The last is Cloudbase's first, the canopy at the mine mouth.
4. **Decision 13's rules, applied for the first time to an older spec.** A teaching opening, presses that count a few frames early, colour by distance, no flicker to forgive.
5. **Lessons from the four games.** The strip at the bottom, warnings that say where, fire that starts a run, a crash you can see, a sweep for the kernel, and gate 8 runs that make the costly events meet.
6. **A replay ghost on the 2600.** Two more searches on 2026-12-02 found none. AtariAge's game lists were not read, so "none found" is still all it can say.

## 64. Rail Ghost's M1: the lane kernel

**Status:** Built by the implementer, 2026-12-02, after the revision pass in decision 63. Points 4, 9 and 10 are things a player would see, and wait on the author. Section 0 of the spec has the kernel as built.

1. **A lane is 28 pairs:** the reposition pair, 4 of rock, 17 of tunnel, a rail, sleepers and 4 more of rock. The spec had the reposition pair at the top of the tunnel and 8 pairs under the rail. As built the rock between two lanes is 18 lines with the reposition pair in its middle, and the place where one lane's light meets the next is inside the rock. The three lanes are lines 46 to 213, with rock above and below and the strip at the bottom.
2. **One loop draws every pair.** Line A writes the playfield's colour, the object's row and the playfield, all before pixel 16, and reads the cart's row. Line B writes the cart's row and works out the next pair's colour from a table by pair and the lane's mask. Only the reposition pair and the lane's last line have code of their own. HMOVE is strobed on every line.
3. **The edges are black.** Rock, rail and sleepers are playfield from x 16 to 143, and the background is black everywhere. A gap is black, so it can be anywhere and hide only rail and rock. It scrolls a pixel at a time across the whole width and in and out at both edges.
4. **A coloured object shows in the black edges.** Past x 143 it is drawn in the right edge, and past 159 it wraps into the left one. The game has to keep beams, lanterns and the rest inside the rails, or bring them in and out at the edges in a way the author likes. The `m1-edges` picture shows a beam at x 140.
5. **Player 1 reaches every x.** RESP1 lands at cycle 13 plus 5 a count, and counts 3 to 12 reach x 14 to 164, which wraps to 4. For x 5 to 13 the strobe lands at cycle 23, inside the blank HMOVE leaves, and the player is drawn 5 pixels later than the sum says. The packing allows for it. Gopher2600 and 6502.ts agree on all 160 places. No real console has tried them, so gate 9 should look at an object at the left edge early.
   - The first sweep passed with this wrong. The sweep's random lanes took an object's x and its kind from consecutive steps of the LFSR, and a small x always came with kind 0, so no object at x 0 to 13 was ever drawn. The sweep now steps each x and the cart's height by a number with no factor in common with their ranges, and counts an x only when the object there could be seen.
6. **Light is a mask, as the spec says.** Every colour written in a lane, the playfield's and the object's, is ANDed with the lane's mask, which is loaded on the last line of the lane above. The rock's colour is a byte of RAM, so it can warm toward the mouth. The cart and the ghost are not masked.
7. **The cart is at any height through two pointers a lane,** its picture and its colours, set in vertical blank. A lane the cart does not reach gets a blank picture, or on a ghost frame in the ghost's lane the cart's riding picture at the riding height, in pale blue. So the ghost is hidden in any lane the cart reaches into. While the cart slides between lanes that is both of them.
8. **Collisions are the TIA's latches,** read once a frame under the lanes into one byte, as in Downclimb. On a ghost frame player 0 is the ghost as well, so the game reads the cart's touches on the frames between.
9. **Colours.** Gopher2600 draws `$EE` and `$FE` in the rider's yellow, so the rails are `$8E`, a steel blue, with sleepers `$F4` and rock `$06`, the Hollow's grey. The beam is `$3E`, a pale timber, the lantern `$1E`, the gem `$CE`, the barricade `$4E` and a cross of planks. The ghost is `$9E`. Rails and ghost are both blue, of different shades. The author should look at `m1-lights` and `m1-dark`.
10. **The cart is 16 pixels wide at x 32,** so it sees 96 pixels ahead, three segments. It is drawn a pixel right of its place, as every wide player is. Its rows are 2 lines, so it jumps and slides in steps of 2 lines.
11. **A double gap cannot be NUSIZ copies.** A player four times wide has no copies. Copies work for single-width objects such as lanterns or gems. A wider gap needs its own picture.
12. **Checked.** Gates 1 to 5 at full length, on the ROM and on the SWEEP build: 101,142 frames of 262 lines and 95,579,190 kernel writes in their windows in each. Gate 6 has seven pictures. `tools/lane_sweep.py` has Gopher2600 draw 300 random screens and compares all 28,800 pixels of each with what the RAM says: an object that can be seen at every x from 0 to 159, every kind and copy setting, all five masks, the cart at all 93 heights in both poses, the ghost in each lane and hidden, and the collision latches agreeing with the picture's pixels in every one. Four kernels broken on purpose each fail it: the object's colour unmasked, RESP1 a cycle early, the cart a pair low, and the rail's colour unmasked. 6502.ts draws 330 frames of the SWEEP build with no pixel different from what the RAM says. No shared file changed.
13. **Cost.** ROM 2,696 bytes free of 4,064, with the test's logic, 218 bytes, still in. The kernel is 143 bytes and its footer 95, 238 in all, where the spec allowed 340, or 440 with its margin. Its set-up in vertical blank is 187 and its tables 70. The cart's pictures are 132 and the objects' 178, where the spec allowed 80 for every sprite, mostly blank rows. RAM 53 of 128 with a stack of 4. Vertical blank keeps 28.1 lines spare and overscan 21.1.
14. **Next: M2, on the model first.** The generator, its rules and the track proof, with the jump's length and the duck's time from the game's own tables.

## 65. Rail Ghost's M2: the model

**Status:** Built by the implementer, 2026-12-02, after the coordinator said to go on to M2 with the model first. M2 is for the author to review before any of it goes into the cartridge, which is unchanged. Every number is a first guess.

1. **The model,** `games/05-rail-ghost/tools/railghost_model.py`, makes a game's line from its seed and plays a run a frame at a time from a list of inputs, for gate 8 later. The line is made a segment at a time from the series' LFSR, three 3-bit codes a step, with the rules after. The cart's position is pixels and a fraction byte, as the cartridge will keep it. The lantern is a stub that drains and fills, and the ghost's record is kept as a list. Sound and the mark are left for M5 and M6.
2. **Where the spec left a rule open, or could not be met, the model chose:**
   - **Spacing.** A lane's objects are at least 5 segments apart, because the kernel draws one object a lane and an object needs the screen for 5. The spec's rule that a gap or beam is not followed by another within two segments is then always met. A rider meets a gap, a double gap or a beam in his own lane about every 3 seconds: 22 to 27 in a run.
   - **The gap** is a hole 16 pixels long in the middle of its segment. **The double gap** is its own picture, a hole the whole 32. About half the gaps are double, by a spare bit of the LFSR, from segment 24.
   - **The jump** is 48 pixels long at every speed, so it always clears one gap and never two: 32 frames at the slowest and 14 at the fastest. The spec had 24 frames at the slowest, 36 pixels, which would clear a double gap only from a 4-pixel window. The cart falls when its middle is over a hole while it is on the rail.
   - **Early presses.** Up is remembered for 8 frames and fire for 12, so a press made in a slide or a jump counts when the cart is back on the rail. A press of up within 8 frames of a hole's edge, which would land in the hole, jumps at the edge. There is no grace for a late press.
   - **The duck** is held, as the spec says. A beam the cart overlaps crashes it unless it is ducking on the rail, and a jump into a beam crashes it.
   - **A junction** is taken where the cart's middle crosses its ramp point, 8 pixels into the segment, on the rail with fire remembered. The slide takes 12 frames and nothing touches the cart while it slides. Its far end is plain rail for its own segment and the next two, where the spec had one: with one, a cart could slide into a lane 16 pixels before a double gap, which at top speed is under five frames.
   - **A barricade** comes 5 to 7 segments after its lane's junction, with nothing between, and only if no junction from another lane has led into the lane since. The spec had two segments, which the spacing does not allow.
   - **The opening.** Plain rail to segment 7. Gaps, lanterns and gems from 8. Beams and double gaps from 24. The first junction is placed at 40 in the middle lane, where the cart starts, up or down by a bit of the LFSR, with nothing else in any lane from 36 to 44. Junctions come from 48 and barricades from 56. The last four segments are plain. "Lanterns and gems come from the start" was read as from 8, with the first gaps, since 0 to 7 are plain rail.
   - **Lanterns** come half as often as the other codes, by a spare bit. A run rides through 2 to 8 of them, and the stub's drain of a level every 480 frames leaves the lantern at 0 to 3 at daylight. That balance is M4's.
   - **Speed** starts at 1.5 pixels a frame and rises 40/256 every 16 segments, reaching 3.5 at segment 208, and holds there. A run is then 4,663 frames, 77.7 seconds. The spec's 70 to 80 seconds cannot be had with a rise that lasts the whole line: rising to 3.5 only at segment 384 takes 91 seconds. So the click's tempo stops rising halfway.
   - **The edge rule.** The kernel shows a coloured object in the black edges. So every coloured object is 16 pixels wide or less: beams, ramps and barricades twice a player's width, lanterns and gems single. Each is shown only while wholly between x 16 and 143. It appears whole at the right end of the rails and goes whole at the left. The cart is at x 32, so an object 16 wide is past the cart when it goes. A gap is black and is shown at every x, so it slides in and out a pixel at a time. M1's beam and barricade pictures were four times wide and become twice.
   - **The ghost's record** is the lane after each junction the cart passes, taken or not, and stops at 64.
3. **The seeds** were chosen by `tools/find_seeds.py`, as Downclimb's cave was. It tried 4,096 seeds and kept the 961 lines with at least 4 barricades, at least 8 double gaps, 10 to 20 lanterns, and junctions up and down within a third of each other. It scored them on how evenly the hazards come: ten for each 50-segment stretch from 56 with at least six hazards, less the widest stretch without one. The best 24 all pass the proof. The four best are games 1 to 4, fewest hazards first: `$B2BE`, `$8F74`, `$AAE5` and `$DF20`. The first seeds tried passed the proof too, but game 1's had no barricade.
4. **The lines,** counted by kind:

   | Game | Seed | Gaps | Double gaps | Beams | Junctions up | Junctions down | Lanterns | Gems | Barricades |
   |---|---|---|---|---|---|---|---|---|---|
   | 1 | `$B2BE` | 21 | 20 | 40 | 25 | 30 | 19 | 33 | 4 |
   | 2 | `$8F74` | 19 | 19 | 43 | 27 | 30 | 20 | 32 | 5 |
   | 3 | `$AAE5` | 23 | 19 | 41 | 22 | 32 | 13 | 33 | 5 |
   | 4 | `$DF20` | 24 | 14 | 49 | 24 | 30 | 18 | 38 | 4 |

   `games/05-rail-ghost/track/game1.png` to `game4.png` chart each line, three lanes by 400 segments, with the proof's way through drawn on it.
5. **Checked.** `tools/prove_track.py`, gate 7, plays the model's own frame and keeps every state the cart can be in, trying up only within reach of a hole, fire only on the frame a ramp is crossed and down only under a beam. A way through found that way is a way through. For each game: the line can be ridden to daylight; from every lane the cart can be in as it enters a segment, 860 to 917 places a game, some way survives the next 8 segments, apart from the 9 to 22 places between a junction and its barricade, which are doomed as the spec means; the most junctions a run can pass is 31 to 37, of the ghost's 64; no barricade can be reached without its junction; and in no lane do two objects need the screen at once. `make walk` also walks the LFSR's whole period, 65,535 segments without the opening and at top speed: 183,559 places checked, none doomed but by design, and 688 barricades, none reachable without its junction. Four models broken on purpose each fail: a jump of 30 pixels, a slide of 60 frames, a spacing of 2 and a far end of one segment. `tools/ride_route.py` rides each game's way through on the model to daylight, and again with every up pressed 7 frames before the hole's edge and every fire 11 frames before the ramp.
6. **What the author should judge,** with the charts:
   - whether a hazard in his own lane every 3 seconds is enough for a rhythm game, or the spacing should cost the kernel a second object a lane;
   - the jump, 48 pixels, and the window for pressing up, measured on the model: 8 frames for a double gap at top speed and 10 near the slowest, 9 and 19 for a single gap;
   - no grace for a late jump;
   - the speed holding at 3.5 from segment 208, for a run of 78 seconds;
   - the opening, and the first junction at 40 coming alone;
   - junctions, about 55 a line, more than any other kind;
   - coloured objects appearing whole at the right end of the rails, 80 pixels before the cart for a beam;
   - the seeds' order by number of hazards, which differs by only 6 from game 1 to game 4.
7. **For the cartridge, at M3:** a ninth picture for the double gap, so the lane's kind takes four bits; the gap's picture becomes the 16-pixel hole; beams, ramps and barricades become twice as wide.

## 66. Rail Ghost's M3: a run can be played

**Status:** Built by the implementer, 2026-12-02, after the coordinator said to port the model so the author can play a run in Stella. Points 2, 3 and 9 are things a player will feel, and the author has asked to judge three of them in play.

1. **The game in the cartridge,** `games/05-rail-ghost/src/game.inc`, ported from `tools/railghost_model.py` routine by routine: the generator and its rules, the four seeds, speed by distance, the jump, the duck and the slide with the presses that count early, collisions, the distance on the strip, SELECT for the game number, and fire or RESET to start. The ghost, the lantern's drain, sound, the title card and the ending wait for M4 to M6. Every lane is at full light.
2. **One place for each number the author will judge.** `src/tune.inc` holds how sparse the hazards are (`SPACING`, 5), the speed and where it levels off (`SPEED_STEP`, 40, reaching `SPEED_TOP` at segment 208), and the jump's window (`JUMP_PX`, 48, `JUMP_EARLY`, 8, `LATE_GRACE`, 4). The model reads the same file, and `tools/make_tables.py` makes the jump's arc and the slide's steps from it, so a change there is proved and checked by the next `make`.
3. **A late jump counts, cheaply.** Collisions come from the latches, so the cart falls when its wheels touch a hole's picture, and the grace is a count: the wheels may be over a hole for 4 frames before the cart falls, and up pressed in those frames jumps. It costs a byte of RAM and about 15 bytes. The proof and the model have it. Measured on the model, the frames in which up clears a hole, the 4 late ones among them:

   | Speed | Gap | Double gap |
   |---|---|---|
   | 1.5 | 25 | 14 |
   | 2.5 | 19 | 12 |
   | 3.5 | 15 | 12 |

4. **The latches and the model agree.** `touch()` in the model works out from the picture's pixels what the latches will read, and `tools/lane_sweep.py` now checks it against Gopher2600's latches in every sample without the ghost: all pass. The ghost is off, so every frame's latches count. When it comes in M5, the cart's collisions will be read on the frames without it.
5. **What the port changed in the model.** The cart falls by its wheels on the hole, where M2 had its middle, so the holes and the edge are where the pictures put them. A jump that waits for the edge measures the distance with the position's fraction byte. One segment is made a frame at most: making four when a run starts ran overscan past its timer, which gate 8 found. The proof was run again on the changed model, and the lines are unchanged: the generator was rewritten in the cartridge's counters and makes the same line as M2's for 300 seeds.
6. **A crash is seen.** The cart stops and its lane flashes, 8 frames black and 8 lit, for 48 frames, then the run is over and the picture stays where it ended. Fire waits for the flash, which is longer than Piton's half second (decision 28). Sound is M6.
7. **Checked.** Gates 1 to 5 at full length on the game and on the SWEEP build: 101,720 frames of 262 lines and 96,125,400 kernel writes in their windows in each, and the game's walk the same as the model's on every frame. Gate 6 has fourteen pictures: eight of a run in progress, waiting, riding, a jump, a duck, a junction's slide, the crash's flash, the run over and game 4, and six of M1's kernel test, five of them approved again for the new gap. Gate 7 passes on all four lines and on 65,535 segments of the LFSR's period. Gate 8, `tools/gate8.py`, plays 48 runs, 277,200 frames, on the ROM and the model and finds them the same, byte for byte, every frame: riders on the proof's way through, the same with every press early and every jump late, random players, crashers that leave out their jumps, ducks or junctions, and a player that presses RESET as segments are made and crashes land. It saw 42 crashes at gaps, 28 at beams and 1 at a barricade, 232 junctions taken up and 207 down, and 17 runs to daylight. Five models broken on purpose each fail it: `LATE_GRACE` 3, `JUMP_PX` 47, `SPEED_STEP` 41, `FIRE_EARLY` 11 and `SPACING` 6. The lane sweep passes with the ninth kind.
8. **Cost.** ROM 1,480 bytes free of 4,064. The game is 1,409 bytes: the generator 287, the ride 539 with the edge 30, the kernel's inputs 191, a run's start and the making of segments 137, the frame's logic 109, and tables 103. RAM 102 of 128, with a stack of 8 of 8. Vertical blank keeps 28.0 lines. Overscan keeps 7.2 lines in the gates' random runs and 2.3, 177 cycles, at the least in gate 8, on a RESET that lands where a segment is made.
9. **For the author, in play:**
   - how sparse the hazards are: one in his own lane about every 3 seconds;
   - the speed levelling off at segment 208;
   - the jump's window, in the table above;
   - the crash's flash, 48 frames, and fire waiting for it;
   - coloured objects appearing whole at the right end of the rails and going whole at the left;
   - fire held from the start does not take the first junction; a fresh press up to 12 frames before the ramp does.
10. **Next: M4,** the lantern, the masks, the warnings and the play-by-ear test.

**The author's first play, 2026-12-02.** The pace and the settings feel about right: the spacing of hazards, the speed levelling off at segment 208 and the jump's window stay as they are. He could not tell which things were hazards and which were not, and he dropped a lane without knowing why, most likely a junction taken with a press of fire. There is no ghost in this build. Both are for the game to show more clearly.

**Junctions as signal posts, 2026-12-02, at the author's request.** A junction was a short slash in the rails' blue, which did not say "this goes to the rail above", and he dropped a lane without knowing why. It is now a white post standing on the rail, as tall as the tunnel, with an arrow over it a row apart, pointing up or down. White, `$0E`, is apart from the lantern, the gem, the barricade, the beam, the rails and the ghost, and Gopher2600 draws it white. It is twice a player's width, 16 pixels, so the edge rule holds. Collisions with a junction were already left out, so the press window and the proof do not change. Under the lantern's darkest mask white goes black where a colour would keep its hue, which M4 should look at. Gate 6 has two new pictures, `m3-signals` with both arrows and `m3-signal` with the first junction coming, and `m3-junction` approved again.

## 67. Rail Ghost: the track runs, and the cart can be nudged

**Status:** Built by the implementer, 2026-12-02, at the author's request after playing M3: "it currently feels like I'm sitting on a stationary shelf, not a track". He wanted a sense of motion, and something to do besides jump, duck and take junctions. Every number in point 2 is a first guess for him to judge in play.

1. **The sleepers move.** They are 8 pixels on and 8 off, fixed to the line, so they slide under the cart in 4-pixel steps, one phase of four for each 4 pixels of distance. At 1.5 to 3.5 pixels a frame that is a step every one to three frames, which reads as motion. The playfield is reflected, so a moving pattern would run the other way on the right half of the screen. The sleepers' two lines are drawn by code of their own, which writes the right half again: PF2 at cycle 48, between its two halves, as Undercut's kernel does, and PF1 at 54. The four phases need only two bytes, because the right half's bytes are the left half's in the other order. They live in two of Text48's bytes while the lanes are drawn. The rock and the rail stay still: they are solid, so moving them would show nothing.
2. **Left and right nudge the cart.** Section 2 had them do nothing, and is changed. Right creeps the cart forward along its lane and left lets it back, within a window of 32 pixels in front of its rest place, never behind it: a cart further back than x 32 would still be touching a coloured object after the edge rule had taken it away. With weight, as decision 13 asks: the speed, in 64ths of a pixel a frame, builds by 4 a frame toward 48, 0.75 of a pixel, while the stick is held, and with the stick let go the cart drifts back to rest at 16, a quarter of a pixel a frame. The four numbers are in `tune.inc`. Further forward there is less to see ahead, by up to 32 pixels: a beam then shows 48 pixels in front of the cart at the most, where it was 80.
3. **What the nudge changes.** The cart's back on the track is the scroll and the nudge, and the jump, its wait for an edge, the late grace, the junctions and the collisions all use it. The scroll, and so the distance, the speed, the segments made and the strip, do not change. The cart's x is set each frame in vertical blank, which was already done, so the nudge costs the kernel nothing. The ghost in M5 is drawn at the cart's x, whatever it is, so it stays level with you and needs no reposition.
4. **A frame that decides a jump makes no segment.** Gate 8 found a frame with both, a press of up with its sum of the speed eight times and a new segment, that left overscan 49 cycles. The segment comes the frame after. It is made where it first reaches the right of the screen, so a frame later shows nothing. The model does the same.
5. **Checked.** Gates 1 to 5 at full length on the game and the SWEEP build: 101,720 frames of 262 lines and 97,956,360 kernel writes in their windows in each. Gate 5 has the sleepers' writes at 48 and 54, and the cart's writes now only before x 33, since it can stand as far right as 64. Gate 6 has seventeen pictures: all but `m1-ghost-dark`, whose lanes are dark, approved again for the sleepers, and `m3-nudge` with the cart at the front of its window. Before approving, each picture was compared with the one before it: only the sleepers' lines differ. The lane sweep passes with the sleepers at every phase and the cart at every x from 32 to 63, and 6502.ts draws the same. Gate 7 starts the cart at every pixel of the window, the stick let go, in every lane it can be in as it enters a segment: about 28,000 places a game, all of them survive the next 8 segments. Its count of junctions is now every lane path the junctions allow, an upper bound whatever the nudge does: 31 to 37. Gate 8 plays 60 runs, 349,200 frames, with a new player that rides the proof's way while leaning forward and back at random, and finds the ROM and the model the same on every frame. 125 of its crashes came with the cart nudged. Two more models broken on purpose fail it: `NUDGE_ACC` 5 and `NUDGE_DRIFT` 15.
6. **Cost.** ROM 1,193 bytes free of 4,064, where M3 had 1,480. The sleepers' lines are 74 bytes of kernel, and the footer moved out of the kernel's page to make room. The nudge and the cart's back on the track are about 150 bytes of the ride. RAM 107 of 128, with a stack of 8. That leaves 13, and the ghost needs 21: M5 has to find about 10. Vertical blank keeps 27.8 lines. Overscan keeps 5.3 lines in the gates' random runs and 4.1, 308 cycles, at the least in gate 8.

## 68. Rail Ghost: a pit drops its rail into the tunnel under it

**Status:** Accepted by the author, 2026-12-03, after playing M3. He asked: "should we make the pit in one track be a box in the lower, so it looks like the track slipped down due to bad maintenance, so depending on the track you are on, you either jump over the pit or duck under the slipped track?" Yes. It is built before M4, and the implementer adds its numbers, its cost and its checks here.

1. **Nothing hangs in a tunnel unless a pit is above it.** Where a rail has broken, the broken length hangs in the tunnel under it, at the same place on the line, and moves with the pit. In the rail above you jump the pit. In the rail below you duck under the slipped rail. The top rail, with nothing above it, has pits only, as it has no junction up. A double pit drops one piece.
2. **The piece is drawn as a slipped rail,** a bent, rusty length with its sleeper marks, where M3 had an orange hook hung from the roof at both ends. Its bottom rows stay solid at head height, pairs 15 and 14, and there is nothing at 13 or under, so the duck is as it was. It is not the rails' blue: the author could not tell M1's blue ramps from the rail (decision 66).
3. **Why the generator has to change.** The kernel draws one object a lane, and each lane has something roughly every five segments, so a pit and its piece need both lanes clear at once. On the model, pairing them only where they happen to fit leaves 3 to 11 ducks a line, against 40 to 49 now, and a lane whose rolls all become pits leaves 1 to 5. A break in an upper lane is to wait for the lane under it to clear, and until it fires both lanes keep clear of everything else, so that every pit in the two upper rails has its piece.
4. **What the author will judge in play, on the model first:** pits and pieces in each rail on each of the four lines, and the longest stretch in each rail with nothing to jump or duck. They go here and in the spec's section 0 before the port. No rail is to be quiet for long, and the proof has to pass on all four lines and on the LFSR's whole period.
5. **The strip, the controls, the jump and the duck do not change.** The proof, gate 8 and the lane sweep follow the new generator. The piece is still the kind the code calls a beam.

**Built, 2026-12-03 (M3b).**

1. **The waiting rule.** Raw `BEAM` rolls become plain rail. When lane 0 or lane 1 rolls a pit (single or double) while that lane is clear, it queues a waiting break in the upper bits of `jok[ln]` (bit 7 set, bits 4–1 holding the pit kind shifted left by 1; bit 0 stays the barricade flag, so 0 bytes of new RAM). While a break waits, both lanes of its pair are kept clear of new objects. After junctions clear their far ends, waiting pairs fire lane 1–2 first, then 0–1, as soon as both lanes meet `SPACING`, have `far == 0`, and neither was entered by a junction from the third lane; a junction from the third lane defers the break without dropping it. Quiet segments (36–44 and the last four) hold any waiting break until they pass. Lane 0 pits start at segment 24 (so no slipped rail hangs in the starting middle lane before 24); lane 1 pits start at 8, dropping their pieces visibly into lane 2. Across the four games a waiting break waits at most 5 to 9 segments.
2. **Per-game numbers** (400 segments, unchanged seeds):

   | Game | Seed | Pits (L0 / L1 / L2, total) | Pieces (L0 / L1 / L2, total) | Hazards (L0 / L1 / L2, total) | Longest quiet (L0 / L1 / L2) | Most junctions | Barricades |
   |---|---|---|---|---|---|---|---|
   | 1 | `$B2BE` | 24 / 11 / 19 (54) | 0 / 24 / 11 (35) | 24 / 35 / 30 (89) | 47 / 47 / 42 | 27 | 2 |
   | 2 | `$8F74` | 27 / 14 / 21 (62) | 0 / 27 / 14 (41) | 27 / 41 / 35 (103) | 50 / 22 / 28 | 24 | 2 |
   | 3 | `$AAE5` | 25 / 14 / 22 (61) | 0 / 25 / 14 (39) | 25 / 39 / 36 (100) | 41 / 31 / 36 | 21 | 2 |
   | 4 | `$DF20` | 19 / 16 / 14 (49) | 0 / 19 / 16 (35) | 19 / 35 / 30 (84) | 53 / 35 / 45 | 22 | 4 |

   Every piece sits directly under a pit and every pit in lanes 0 and 1 drops its piece. Every rail's longest quiet stretch is at most 53 segments (down from 80 in game 2 and 72 in game 4 in M3), and the rails stay balanced (84 to 103 total jumps and ducks per line, vs 81 to 87 in M3).
3. **The piece's look.** Redrawn in `tools/make_tables.py` as a bent length of rail emerging from the rock ceiling under the pit's left edge (pairs 22–17), four sleeper notches along pair 16 (`01010101`), and a solid 16-pixel bar at head height (pairs 15–14; blank at 13 and below). Colour kept at `$3E` (warm rusty orange, deep terracotta under the lantern's dimmer masks). Same 203-byte `ObjPics` table.
4. **Cost.** ROM 1,105 bytes free of 4,064 (88 bytes added to `NextSeg`). RAM 107 of 128 (+0), stack 8 of 8. Vertical blank keeps 27.8 lines spare; overscan keeps 4.8 lines (362 cycles) in the gates' random runs and 2.7 lines (206 cycles) at the least in gate 8.
5. **Checked.** Gates 1 to 5 at full length on both builds (101,720 frames of 262 lines, 97,956,360 kernel writes each). Gate 6 passes on all 20 scenes (13 game, 7 sweep), with three new scenes (`m3b-slipped`, `m3b-duck`, `m3b-jump`) and five re-approved (`m3-ride`, `m3-over`, `m1-start`, `m1-start-ghost`, `m1-edges`). Lane sweep passes on 300 random screens against Gopher2600 (28,800 pixels each) and all collision latches. Gate 7 passes on all four lines (with the new slipped-rail invariant check) and across 65,535 segments of the LFSR's period (186,330 places, 0 failures, 389 barricades). Gate 8 plays 60 runs, 349,200 frames, matching ROM and model byte-for-byte on every frame (including 25,396 frames with a break waiting, 18 beam crashes, 134 gap crashes, 1 barricade crash, 20 runs to daylight); mutant `--mutate SLIPPED_WAIT=0` fails 27 of 28 runs. Track charts regenerated in `track/game1.png` to `game4.png`.

## 69. Rail Ghost: one lamp, and its fuel is its reach

**Status:** Accepted by the author, 2026-12-03, after playing M3, on the coordinator's proposal. It replaces the spec's lantern and gems, its strip and its fourth pip. It is built as M4, and the implementer adds its numbers, its cost and its checks here.

The author: "as the fuel drop low we see ahead less, the tracks we are not on are very dimly lit by lamp radiance. We can always see the arrows. If the lamp goes out we can't see a slipped track and may hit it. We could jump up or down a track into the dark and hope to find fuel. Part of the challenge is to manage lamp fuel or get lucky. Maybe very very dim if lamp is out, can almost see one Atari pixel ahead." And: "no gems, they mean nothing, but are replaced with lamp fuel, light from carriage, no hanging lamps."

1. **One lamp, on the cart.** It is the lantern handed on from Piton (decision 62), and a run starts with it full. It is drawn small at the cart's front and its colour follows its fuel. If bytes run short it is the first thing to go: the pool of light does its job.
2. **Its fuel is its reach.** Full, it lights the screen to the right edge. As it burns down, the lit stretch ahead of the cart shortens in steps, to a few pixels of the cart's own rail, very dim, at empty. The reach is measured from the cart, so the nudge does not carry the cart out of its own light.
3. **Inside the light, the rail the cart is on is bright and the other two are dim,** by the masks the kernel already has. At empty the cart's rail takes the dimmest step as well.
4. **Beyond the light is black,** but the signal posts show there, and so does fuel. So in the dark you can see where to go and not what will hit you on the way. The author was offered fuel that hides too and did not ask for it. Pits, slipped rails and barricades do not show past the light. The ghost, in M5, is not dimmed (decision 63). The warnings sound as section 9 has them, so the dark can be played by ear.
5. **Fuel replaces the gem, and there are no hanging lamps.** The gem's kind is lamp fuel, drawn as a small flame in the lamp's colour, where the cart rides through it. It adds a few seconds of light, and any of it relights a lamp that has gone out. The lantern's kind is gone and its rolls make plain rail. Section 0's "Lanterns come half as often" and the opening's "lanterns from 8" go with it: fuel comes from 8.
6. **First guesses, in `tune.inc`, for the model to set:** a full lamp burns about 25 seconds and a flame gives about 5, so that a rider who ignores fuel goes dark about a third of the way in, and one who takes most of the flames on the way stays lit with little to spare. The numbers go here and in the spec before the port.
7. **The pool is the meter.** The strip keeps its four digits and the game number. Section 2's pips and decision 66's "the lantern's pips wait for M4" are dropped.
8. **The mark's fourth pip** is "ride out without the lamp going out", where section 2 had five gems.
9. **Wicks stay,** as section 2 has them: one for each of the game number, each relighting a dead lamp once, to a small reach. They wait for M6.
10. **Daylight stays.** Over the last eight segments the light rises to full, and the finish is the first time all three rails are seen at full light.

**Built, 2026-12-03 (M4, including author playtest pass).**

1. **Cart headlamp, forward beam, reach, masks, and glow.** The headlamp sits on the cart's front prow (`CartRide`/`CartDuck` rows 4–5 bit 0 in `$1E` bright yellow, with the rider shifted 1 bit back behind a clear gap). `fuel` starts at 255 and ticks down 1 every `FUEL_TICK = 5` frames (21.25 s full burn; goes dark at segment 70 of 400 if fuel is ignored). Each fuel flame adds `FUEL_ADD = 70` (5.8 s, capped at 255) and relights an empty lamp. Horizontal reach is computed forward from `cartX` in 4-pixel Atari playfield columns (`cb = (cartX - 16) >> 2`, `reach = 1 + (fuel >> 4) + (fuel >> 5)`, `litLo = cb` so behind the cart stays pitch black, `litHi = min(31, cb + 3 + reach)`), stepping down to the cart plus 1 playfield pixel (4 color clocks) ahead at `fuel == 0`. `LaneKernel` writes asymmetric playfield masks (`litL1`, `litL2`, `litR2` at cycle 48, `litR1` at 54 on solid rows / 57 on sleeper rows), sharing `T48Ptr+5, +7, +9, +11` (restored to `>Font` on line 216 of `Footer`, 0 bytes of RAM) with a black seam at `RowPF[0]` so `ReposA` starts with `PF1 = PF2 = 0`. Pairs 7–10 draw a forward shaft of light (`COL_BEAM = $02`) straight ahead of the cart and lamp (below both standing and ducking visors); `$02 & $F1 = $00` automatically turns the beam off in other lanes and when empty. Inside the light, `LaneDrop = (0, 3, 4)`: the cart's rail is `$FF` (`$F7` for `1 <= fuel < 32`, `$F1` at `fuel == 0`), adjacent rails drop to `$F1` (no rock walls, only faint dark-blue rail glint and dim sleepers; `$00` below `fuel = 32`), and the far rail is `$00` (pitch black). Beyond `light_x = 16 + (litHi + 1) * 4`, pits, slipped rails, and barricades are hidden; signal posts (`$0E`) and fuel flames (`$1E`) set `KindGlow = $FF` so `ReposB` (`lda lmask; ora KindGlow,y; and KindCol,y; sta COLUP1`) renders them unmasked through pitch blackness. Across segments 392–399 (`posH == $31`), lane brightness and reach rise to full (full width by segment 396).
2. **Fuel replaces gems; hanging lamps removed; forgiving lane switching.** `K_LANTERN` (code 5) rolls become plain rail and `ObjLantern` aliases `ObjBlank` (`ObjPics` shrinks from 203 to 180 bytes). `K_GEM` (code 6) is redrawn as a small `$1E` yellow flame on Y=6..12. After playtest feedback on lane switching, `FIRE_EARLY` was raised from 12 to 24 frames (0.4 s), holding Fire once pressed during a run keeps `fireMem` armed until release or junction taken (the start-run press still must be released first), and a junction can be taken across a 16-pixel pass window (`slotX <= d_new <= slotX + 16`).
3. **Channel 0 audio warnings and play-by-ear.** Triggered when an obstacle on the cart's rail crosses 32 px (one segment) ahead: single gap `AUDC0=12, AUDF0=12, 6` frames (silenced when Left Difficulty is A); double gap `12, 7, 6` frames; slipped rail `12, 24, 6` frames; junction up `12, 6` double-blip (10 frames with silence on timers 5–7); junction down `12, 28` double-blip (10 frames); barricade `8, 18, 12` frames. `tools/by_ear.py` forces `fuel = 0` and gives its listener only `(audv0, audc0, audf0)`; it rides to daylight (400 segments, 4,663 frames) on all four games.
4. **Per-game numbers** (400 segments, unchanged seeds; dark at segment 70 ignoring fuel):

   | Game | Seed | Pits (L0 / L1 / L2, total) | Pieces (L0 / L1 / L2, total) | Longest quiet (L0 / L1 / L2) | Barricades | Fuel flames (L0 / L1 / L2, total; max path; best min margin) |
   |---|---|---|---|---|---|---|
   | 1 | `$B2BE` | 22 / 14 / 18 (54) | 0 / 22 / 14 (36) | 50 / 45 / 40 | 2 | 10 / 8 / 15 (33; 14; 3.2 s) |
   | 2 | `$8F74` | 25 / 13 / 21 (59) | 0 / 25 / 13 (38) | 50 / 34 / 40 | 2 | 8 / 7 / 15 (30; 13; 1.0 s) |
   | 3 | `$AAE5` | 26 / 16 / 22 (64) | 0 / 26 / 16 (42) | 46 / 29 / 26 | 3 | 9 / 10 / 15 (34; 13; 0.9 s) |
   | 4 | `$DF20` | 16 / 18 / 14 (48) | 0 / 16 / 18 (34) | 53 / 45 / 45 | 6 | 17 / 14 / 18 (49; 20; 1.9 s) |

5. **Cost and timing.** ROM 524 bytes free of 4,064 (581 bytes added). RAM 110 of 128 (+3: `litLo`, `litHi`, `warn`; `fuel`/`fuelTick` replace `gems`/`lanterns`). Moving `Prepare` into vertical blank (before `KernelSetup`) and tail-calling `NewRun`/`Generate` from `Logic` lowered stack use from 8 to 6 of 8 bytes and gave generous headroom: vertical blank keeps 12.9 lines (984 cycles), overscan keeps 9.4 lines (716 cycles) in the gates' random runs and 5.9 lines (452 cycles) at the least in gate 8.
6. **Checked.** Gates 1 to 5 at full length on both `railghost.bin` and `sweep.bin` (101,720 frames of 262 lines and 119,724,440 kernel writes in their windows each). Gate 6 passes on all 23 scenes (16 game, 7 sweep), including three new M4 scenes (`m4-low`, `m4-empty`, `m4-dark-signal`). Lane sweep passes on 300 random screens against Gopher2600 (28,800 pixels each, randomized `litLo..litHi`, `COL_BEAM`, `KindGlow`, and collision latches: 146 PF, 41 object). Gate 7 passes on all four games (22,226 to 31,437 nudge places each, 0 failures) and across 65,535 segments of the LFSR's period. `ride_route.py` reaches daylight on all four games (and with early/late presses); `by_ear.py` reaches daylight (400 segments) on all four games with `fuel = 0`. Gate 8 plays 60 runs, 349,200 frames, matching ROM and model byte-for-byte on every frame (including audio registers, 1,291 fuel flames taken, 11,197 frames with lamp out, 10,158 frames sounding a warning, 2 barricade crashes, 17 beam crashes, 111 gap crashes, 128 down / 139 up junctions taken, 16 runs to daylight). Track charts regenerated in `track/game1.png` to `game4.png`.

## 70. Rail Ghost: the rails wrap, fuel is jumped for, and the games get harder

**Status:** Decided by the author, 2026-12-06, after playing the M4 build. He had worked on it with another model in between, and asked for the game to be put right against what he wants: the dark, the cart with the hero and the lantern, a beam that shows the hazards and fades, pits with their slipped rail below, end stops, arrows that always show, fuel worth a risk, and a goal a player can find. Decisions 68 and 69 stand. This adds to them.

1. **The rails wrap.** The three rails are a ring. A junction up from the top rail goes to the bottom rail, and a junction down from the bottom rail goes to the top one. A pit in the bottom rail drops its piece into the top rail's tunnel. So every rail can have pits, slipped pieces and junctions both ways. The author chose this over three fixed rails and over a taller stack that scrolls, which would need a new kernel and more bytes than are left.
2. **Where an arrow is says where it goes.** An up arrow stands in the top half of its lane and a down arrow in the bottom half.
3. **Fuel hangs at jump height, and only a jump takes it.** There are about 10 flames a run, so the lamp runs low on most runs. A jump for fuel can land in a pit or meet a slipped rail, and that is the risk the author asked for.
4. **The games get harder from 1 to 4.** Game 1 has 3 spare wicks and the most fuel, game 4 none and the least. Each has its own line. The left difficulty switch at A still takes away the warning for a plain pit. Every game in the series uses SELECT and that switch the same way.
5. **The strip counts down,** 400 to 0, so that the goal reads as a distance to the end.
6. **The title is the family card** (decisions 60 and 61), with the rider and the canopy, as planned for M6.
7. **If bytes run short,** the lamp's stepped pool of light goes first. The dimming and the dark stay. The ghost goes last: it is the game's name.

**Built, 2026-12-06** (not yet played by the author).

1. **The audit of M4.** Every gate passed on the tree M4 left. Against decision 69 and decisions 63 to 68 it differed in these ways. The lamp's colour stays `$1E` whatever its fuel, where 69.1 has it follow the fuel: left for the author, about 10 bytes. The lamp was a stick 2 pixels wide. The rail two lanes from the cart was black, where 69.3 has both other rails dim. The grey rock under every rail and the grey shaft (`COL_BEAM`) on pairs 7 to 10 drew a solid band across the lane, which read as a shelf and not as light. Junctions take a press up to 24 frames early, a held button, and a 16-pixel window after the ramp, where decision 66 had 12 frames: these were the author's asks at the M4 playtest and are in 69's Built paragraph, so they stay. The rail click, the wicks and the mark waited for M6, as planned.
2. **A look that reads as light.** Underground the rock is black (`rockCol` takes `COL_ROCK` only in daylight) and the shaft is gone. Inside the lamp's reach the rail, its sleepers and whatever is on them show bright; a pit is a gap in the lit rail. The last five lit columns are dithered, every other 4-pixel column (`Dither` in `KernelSetup`, `lit_mask_pixels` in the model), so the light breaks up and fades out instead of ending at a wall. The lamp is a 4-pixel block on the prow. The rails are a ring now, so both other rails are next to the cart's and take the same dim step: `$F1` with the lamp at 32 or more, black below it. That took out the distance table and its absolute value, 9 bytes. Pictures: `m3-ride`, `m4-low`, `m4-empty`, `m70-fuel-jump`.
3. **The ring.** `UpOf` is 2, 0, 1 and `DownOf` 1, 2, 0, in the cartridge and the model. Every lane can have pits, slipped rails and junctions both ways; the rule that kept junctions off the edge lanes is gone. A pit in any lane waits for its pair, the lane and the one under it round the ring, so a pit in lane 2 drops its rail into lane 0's tunnel. The three pairs fire in the order 2, 1, 0, and a pair fires only when both of its lanes are clear. A junction's far end, which the barricade rule keeps plain, is found round the ring too, and so are gate 7's barricade, slipped-rail and junction checks. The cart's height `cartG` is kept modulo 84 (`RING`, `G_MAX` 83), and `KernelSetup`, the model's `touch_kernel` and the lane sweep take each lane's cart offset modulo 84. So for the 12 frames of a slide round the ring the cart's wheels leave one edge while its body comes in at the other. Pictures: `m70-wrap` (game) and `m70-sweep-wrap` (kernel test).
4. **Arrows.** The up sign stands on the rail with its arrow in the top half of the lane. The down sign hangs from the roof with its arrow in the bottom half. Pictures: `m3-signal`, `m3-signals`.
5. **Fuel at jump height.** The flame hangs on Y 18 to 22; a riding helmet's top is Y 15, so only a jump takes it. The window is wide: game 1's first flame in lane 1 is taken by a jump pressed on any of 26 frames. A line has 37, 30, 18 and 15 flames in games 1 to 4. In one run a rider can take at most 18, 16, 10 and 8 of them (gate 7), so most runs take fewer than 10, as asked.
6. **Gentle to hard.** Each game keeps its own share of the fuel rolls (`FUEL_KEEP` 5, 4, 3 and 2 eighths) and has its own spare wicks (`WICKS` 3, 2, 1, 0). A wick relights a dead lamp at once, to `WICK_FUEL` 48 (4 seconds), which was cheap enough to build now: 22 bytes and 1 byte of RAM. Nothing shows the wicks left yet; the pool shows the relight. `tools/find_seeds.py` now searches each game's slot on its own and takes the seed from a band of the lines by number of hazards: game 1 from a fifth to three tenths of the way up, game 2 four to five tenths, game 3 six to seven, game 4 85 to 95 hundredths. The quietest lines left a rail with nothing on it for 90 segments, so game 1 does not take them. A line also needs at least 12 flames. The left difficulty switch at A still silences the warning for a plain pit.

   | Game | Seed | Pits (L0 / L1 / L2, total) | Slipped rails | Longest quiet (L0 / L1 / L2) | Barricades | Junctions up, down | Flames (L0 / L1 / L2, total) | Most junctions passed | Most flames in a run |
   |---|---|---|---|---|---|---|---|---|---|
   | 1 | `$63AA` | 11 / 11 / 8 (30) | 30 | 42 / 59 / 64 | 8 | 36, 31 | 9 / 11 / 17 (37) | 50 | 18 |
   | 2 | `$A056` | 10 / 12 / 13 (35) | 35 | 47 / 32 / 42 | 10 | 32, 26 | 7 / 8 / 15 (30) | 44 | 16 |
   | 3 | `$7DCF` | 13 / 13 / 13 (39) | 39 | 34 / 32 / 41 | 9 | 32, 29 | 4 / 6 / 8 (18) | 44 | 10 |
   | 4 | `$E030` | 14 / 14 / 15 (43) | 43 | 29 / 40 / 46 | 7 | 30, 24 | 3 / 5 / 7 (15) | 34 | 8 |

7. **The mark's fourth pip.** Gate 7 now asks whether a run can ride out with its lamp never out and no wick used. Only game 1 can. With the wicks allowed, every game can reach daylight with the lamp still burning (game 4 only just: one way of three ends lit). Proposed for the author: the fourth pip is "come out into daylight with the lamp lit", spare wicks allowed.
8. **The strip counts down,** in BCD from `$0400`, one a segment, to 0000 at the mouth.
9. **Cost.** 450 bytes free of 4,064 (74 for this decision), RAM 111 of 128 (`wicks`), stack 6 of 8.
10. **Checked.** Gates 1 to 5 at full length on both builds (101,720 frames each); in the game ROM the timer keeps at least 633 cycles, 8.3 lines. Gate 6 passes on 19 game scenes and 9 kernel-test scenes, all redrawn for the new line and the new look and approved after looking: new are `m70-fuel-jump`, `m70-wrap`, `m70-wrap-past`, `m70-sweep-wrap` and `m70-sweep-fuel`. The lane sweep passes on 300 random screens with the cart at all 84 heights round the ring. Gate 7 passes on all four games. `ride_route.py` and `by_ear.py` reach daylight on all four. Gate 8 plays 60 runs, 349,200 frames, the ROM and the model the same every frame, with 304 slides round the ring, 325 flames taken by a jump, 57 wicks burnt, 453 junctions taken up and 294 down, a barricade crash and 18 runs to daylight; its least time left is 371 cycles, 4.9 lines. Gate 8 found one bug on the way: a slide over the top edge carried into the downward sum, so the ROM drew the cart at height 44 for the frames past the edge. Fixed. The charts in `track/` are redrawn.
11. **What is still to come, and the bytes for it.** 450 bytes are free. Estimates, from what the same parts cost in games 1 to 4: the ghost (M5) about 110; the family title card with the rider and the canopy about 230 (the card 75, the figures and their code 82 as in Piton, RAIL GHOST's glyphs about 35, the turn between card and waiting screen about 40); daylight's ending with the canopy and the mark about 90; the remaining sounds about 70; the reserve 32. That is about 530, some 80 short. The plan is a shrinking pass that changes no play, run beside the old ROM on gate 8's players, as Piton's was (decision 62, which found 151 bytes); the generator and the ride were written to be clear and not small, and are where to look first. If it finds too little, the stepped pool goes, as item 7 says: its masks in `KernelSetup`, `MaskOf` and its tables, the reach in `Prepare`, the kernel's mid-line writes and the footer's restore come to about 170 bytes. That is not done without asking the author first.

    RAM is 111 of 128, with 6 for the stack: 11 free. The ghost needs one bit a junction for the best run and one for the run being ridden. A run passes at most 50 junctions (game 1; 44, 44 and 34 in the others), so 7 bytes each, and with its junction count, slide and destination about 17 (the spec had 21). The other 6 or more can come from the strip's six character bytes, which can be written straight into Text48's pointers in vertical blank, the kernel test's `light` byte, which the game does not need, and `edges` and `downNow`, which can share a byte.

## 71. Rail Ghost: one track with bats, a beam and the ghost

**Status:** Decided by the author, 2026-12-06, after playing the decision 70 build, which was never committed. It replaces the three lanes of decisions 64 to 70. The three-lane build, with the beam it had begun to grow, is kept outside the repository and can be recovered.

Why one track. The three-lane route with its junctions was hard to read in play. The ROM was short of room for what was still to come. And one tall lane gives the lamp's beam the room the author asked for. In his words, the beam is "a wide triangle getting narrower and narrower and shorter as fuel runs out, so visually we see something happening."

1. **One track in one tall tunnel.** The cart rides one rail at a fixed x, with the nudge, and the room the other two lanes had goes to the tunnel above it.
2. **Three verbs.** Jump the pits, duck the low hazards, dodge the bats.
3. **The low hazard** is a slab of rock hanging from above down to head height, in the old duck rows, so the cart ducks under it. Earth brown.
4. **Bats.** An original small bat with two flaps flies through the tunnel in a pattern a player can read, so it is dodged by timing a jump or a duck. Touching one ends the run, as there is one life. Bats show only inside the lamp's light, so with the lamp low they are seen later. That is what makes the fuel matter. Each has a warning sound. No flicker if it can be helped.
5. **Gone:** the junctions and their signs, lane changes, the ring, the end stops and barricades, the dimming of other lanes, and the slipped slab.
6. **Kept:** the fuel flames at jump height, about 10 a run, each adding a third of a full lamp; the 400-segment countdown; games 1 to 4 from gentle to hard, now also by the number and speed of bats; the wicks, 3, 2, 1 and 0, relighting at once; daylight at the end.
7. **The beam.** A stepped triangle in the tunnel, widest at the lamp and narrowing to its tip, getting shorter and lower as the fuel drops, with the hazards drawn over it.
8. **The ghost**, approved later the same day, is a pale blue cart that follows behind in the dark. It creeps closer when the lamp is low and drops back when it is bright, and if it reaches the cart the run ends. It shows even in the dark, as decision 63 said. A careful game 1 run should never meet it, and game 4 should make the player chase flames.

**Built, 2026-12-06.**

1. **The screen and the kernel.** Lines 45 to 56 are the roof, seen only in daylight, and lines 57 to 157 the dark of the tall tunnel, both drawn by a short loop of WSYNCs. The track is the lowest band, lines 158 to 213, drawn by the old lane kernel run once, 28 pairs, with the tunnel from pair 26 down to the rail on pair 5. The cart is player 0. Every object is player 1, one at a time, placed at the top of the band and read through its own pointer, `objPtr`, so that a bat can be drawn at any height with no flicker. The band's code is 348 bytes with the beam.
2. **The beam** is drawn with the playfield on the second line of each tunnel row from pair 26 to pair 7, from the first column clear of the cart to the row's reach, in its own colour. `BeamRows`, read at the cart's height like its picture, gives each row's step back from the lamp's reach. The lamp's two rows reach the light's end with its dithered tip. Each pair of lines below them is `BEAM_FALL`, 6 columns, shorter, and each pair above `BEAM_RISE`, 3 half columns, shorter. At full fuel it stands 20 pairs, 40 lines, over the cart and comes to its point at the lamp's height. It rises with the cart on a jump. As the fuel falls the reach shortens, so fewer rows reach past the cart and the triangle gets both shorter and lower; below a fuel of about 32 none do. Its colour by quarters of the fuel is warm yellow `$16`, orange `$2A`, red orange `$36` and dull red `$42`, and none with the lamp out, for 4 bytes of table and about 15 of code. A pit's black picture is on rows 2 to 5 and never reaches a beam row, and every other object draws over the beam.
   The beam is on one line in two. On the first line of a row the kernel has no time to load the row's masks before the left half of the playfield is drawn, so it is drawn on the second line only, which reads as a striped glow. The beam's tables share the objects' page with the pictures: 232 bytes in all.
3. **Hazards.** Pits and double pits are as before. The low hazard is a slab in brown `$F6`, two wide over the same pixels as a pit, from the top of the band to Y 14, where a standing helmet meets it and a ducking one does not. Low hazards and bats show only inside the lamp's light.
4. **Bats.** A bat is 8 pixels wide and 3 rows tall, with two flaps of eight frames each. A low bat flies at Y 6 to 8, just over the rail, where a cart riding or ducking meets it and a jump clears it; a high bat at Y 14 to 16, which only a standing helmet meets. Each bobs a row higher every other 16 pixels it flies, so its path is a gentle wave. It flies at the cart `BAT_SPEED` pixels a frame faster than the track, 1, 1, 2 and 2 in games 1 to 4, and goes once it is well off the left of the screen. A bat squeaks twice when it is `BAT_WARN`, 64 pixels, ahead of the cart, lower for a low bat and higher for a high one. The warnings' code was there already, and the bat's own distance and flight in it cost about 40 bytes. On the proof's ways through, a jump over a low bat can be pressed on any of 6 to 14 frames.
5. **The line.** One kind a segment from three bits of the LFSR: plain, gap, low hazard, bat, bat, fuel, fuel, plain. Bit 1 of the high byte makes a gap double and bit 0 a bat high. Each game keeps 4, 3, 3 or 2 eighths of its fuel rolls and 1, 2, 3 or 4 quarters of its bat rolls. Plain rail runs to segment 7, gaps and fuel come from 8, low hazards from 16, bats and double pits from 24, the last four segments are plain, and objects are at least 5 segments apart. `tools/find_seeds.py` chose the seeds, each from a band of hazard counts, with 13 to 16 flames in game 1 down to 7 to 10 in game 4.

   | Game | Seed | Gaps | Double gaps | Low hazards | Low bats | High bats | Bat speed | Flames | Wicks | Longest quiet |
   |---|---|---|---|---|---|---|---|---|---|---|
   | 1 | `$0520` | 5 | 10 | 16 | 5 | 8 | 1 | 16 | 3 | 22 |
   | 2 | `$281F` | 6 | 8 | 17 | 12 | 6 | 1 | 14 | 2 | 16 |
   | 3 | `$030F` | 5 | 9 | 12 | 14 | 15 | 2 | 10 | 1 | 13 |
   | 4 | `$0086` | 4 | 4 | 21 | 10 | 22 | 2 | 7 | 0 | 11 |

6. **The ghost.** Its gap to the cart's back is a byte and a fraction, `ghostD` and `ghostF`. Each frame it closes by 24, 12, 6 or 3 256ths of a pixel while the fuel is under 32, 64, 96 or 128, and opens by 4, 8, 16 or 32 above that, up to 255 pixels, by `GhostRate` and the `GHOST_` numbers in `tune.inc`. A run starts with it 255 behind. When the gap closes the run ends. It is drawn on odd frames of a run while it is on the screen, as player 0 in the cart's place, riding, in pale blue, so near the ghost the cart flickers, and nowhere else. Those frames' latches are the ghost's, so the footer keeps the last cart frame's and the model does the same. The frame count starts again at each run, so a bat's flaps and the ghost's frames fall the same way in every run of a game, and a way through found from the start of a run works whenever the run starts. It costs about 106 bytes of ROM and 4 of RAM. The proof's ways through take 16, 13, 10 and 7 flames in games 1 to 4 and keep the ghost 253, 230, 235 and 54 pixels back at the nearest, where it shows within 15. Game 4's takes every flame on its line, and without the flames the ghost reaches the cart before daylight: gate 8's starver, which never jumps for fuel, is caught.
7. **Gate 7** proves each line can be ridden to daylight ahead of the ghost, and that from every place the cart can be riding as it enters a segment, at every pixel of the nudge, something survives the next eight segments. Places with a low bat less than 40 pixels in front of the cart's back are counted apart, as its jump was due before. The search keeps, of two states the same but for the lamp and the ghost, the one with the ghost further back. It also walks the LFSR's 65,535 segments with game 4's shares at top speed.
8. **Cost.** 629 bytes free of 4,064, where decision 70 left 450, and RAM 81 of 128 with 6 for the stack, where it was 111. The lanes' bytes went, and 41 bytes of RAM are free.
9. **Checked.** Gates 1 to 5 at full length on both builds, 101,720 frames each, with at least 1,157 cycles, 15.2 lines, left on the game's timers. Gate 6 on 17 scenes of the game and 5 of the kernel test, all new and approved after looking. The lane sweep on 800 random screens, with the roof, the dark, the band, the beam in its four colours, a bat's two flaps at all ten heights and the cart at every x it can have. Gate 7 on all four games and on the LFSR's walk, 53,528 places with none failing. `ride_route.py` reaches daylight on all four, with the jumps over pits early and late too. `by_ear.py` passes 100 segments on all four with the lamp held out; in games 1 and 2 it is the ghost that ends the run, at segment 187. Gate 8 plays 64 runs, 369,600 frames, with the ROM and the model the same every frame and at least 13.8 lines left on a timer, among them 743 bats flown past, 21 high bats and 6 low bats met, 58 low hazards, 167 pits, 783 flames taken by a jump, 10 wicks burnt, 320 frames drawing the ghost and 4 runs caught by it.

## 72. Rail Ghost: a cave roof, a beam that opens out, a bar, and two things at once

**Status:** Asked for by the author on 2026-12-08, after playing the decision 71 build. Built the same day. Decision 74 added ground under the track and three hearts. It changes decision 71's points 3, 6 and 7 and its built points 1 to 5. Decision 71's build is kept outside the repository at `deep-six-archive/railghost-decision71/`.

What he asked for, in his words: the beam "narrow from the lantern going out to a larger triangle"; a roof of "jagged rocks, perhaps dark grey (not black)"; "a bar that fills up" in place of the count from 400; jumps and ducks that "increase as we get towards the end"; and no brown slabs, since "the cave narrows, so it is just where the roof of the cave is lowest forcing us to duck". He also asked why only one thing could be on the track at a time.

1. **The beam opens out.** It starts as a point at the lamp and widens toward the end of the light. `BEAM_RISE` and `BEAM_FALL` in `tune.inc` set how fast it opens above and below the lamp.
2. **The cave.** Dark grey rock, `$02`, fills the screen above the tunnel, with a line of cracks every eighth line. Three rows of teeth hang from it and move with the track, a column every 4 pixels. The teeth come from their own 8-bit LFSR, so they cost no table.
3. **The dip.** The slab is gone. What the cart ducks is a dip in the roof, in the rock's own colour, hanging from the teeth down to head height. A dip shows in the dark too, since it is rock and the rock shows.
4. **The bar.** From the start of a run the strip shows a bar that fills from the left, one of its 32 columns for every 12.5 segments, and is full at the mouth. While a game waits the strip shows the game's number.
5. **Two things at once.** Player 1 is used twice down the screen: above the rail it is the thing in the air, a dip, a bat or a flame, and from the rail down it is the pit. So a pit and a thing in the air can be on the track together with no flicker. The missiles and the ball were the other way. They are single-colour bars with no shape, so they could not draw a bat or a dip.
6. **Bats in company.** High bats, which the cart ducks, come alone or two or three together, drawn with the player's copies. Low bats, which it jumps, always come alone. Two together left 2 frames to start the jump in at top speed.
7. **It gets harder toward the mouth.** The line has four stretches: segments 0 to 63, 64 to 127, 128 to 255 and 256 on. In the first a pit and a thing in the air are 5 segments apart like everything else. After it they may be 3, then 2, then 1 apart, by `MIX_1` to `MIX_3`. Bats' company grows the same way: alone in the first stretch, up to two close in the second, two apart in the third, three in the last.
8. **Room to land.** A dip is at least 2 segments after a pit and a bat at least 4, by `DIP_AFTER_PIT` and `BAT_AFTER_PIT`. Without them gate 7 found places where the cart had to be in the air and ducking at once, or landed from a pit with no time to jump a bat.
9. **The jump is higher**, 8 pairs of lines where it was 6. Player 1 changes from the thing in the air to the pit on the pair of lines just above the rail, so low bats moved up two pairs to clear it, and the jump went up with them. This is a change of feel he did not ask for. `JUMP_HIGH` in `tune.inc`.
10. **Still an algorithm.** The line is made from each game's seed as the cart rides it, as before. The screen holds one slot for the air and one for the pit, and the generator fills them. There is no table of rooms.

**Built, 2026-12-08.**

1. **The screen.** Lines 40 to 48 are black. Lines 49 to 147 are the rock, lines 148 to 159 the teeth, lines 160 to 213 the tunnel and the track in 27 pairs, and lines 220 to 231 the strip. A short routine, `PFBody`, draws a line of teeth, cracks or bar from four bytes, writing the playfield's right half between its two halves.
2. **The second use of player 1.** Pair 6, just above the rail, strobes player 1 to the pit's place, reads the collision latches for the thing in the air into `hitU`, and clears them. The footer's reading is then the pit's. Every picture in the air is blank on pair 7, so nothing is on the screen while player 1 moves.
3. **The lines.** New seeds, since the rules changed what a line holds.

   | Game | Seed | Gaps | Double gaps | Dips | Low bats | High bats | Of them in company | A pit and an air thing 2 or less apart | Flames | Longest quiet |
   |---|---|---|---|---|---|---|---|---|---|---|
   | 1 | `$F14C` | 15 | 11 | 22 | 6 | 6 | 2 | 11 | 16 | 12 |
   | 2 | `$3337` | 16 | 13 | 21 | 9 | 8 | 3 | 13 | 13 | 12 |
   | 3 | `$FED1` | 12 | 18 | 17 | 14 | 13 | 9 | 15 | 11 | 10 |
   | 4 | `$1A04` | 16 | 10 | 19 | 22 | 12 | 6 | 19 | 7 | 9 |

4. **Gate 7** passes on all four lines: each can be ridden to daylight ahead of the ghost, and from every place the cart can be riding, at every pixel of the nudge, something survives the next eight segments. The walk of the LFSR's whole period, 65,535 segments at top speed, finds no place that cannot be survived.
5. **The early and late jumps** in `tools/ride_route.py` now leave a jump where it is when a dip or a bat is beside the pit. There one jump is timed for both, and the dip or the bat sets when it can be made.
6. **The pictures.** `tools/make_scenes.py` writes gate 6's scenes for the game from the proof's way through game 1, so a new line needs no frame numbers worked out by hand.
7. **Cost.** 262 bytes free of 4,064, where decision 71 left 629, and RAM 101 of 128 with 8 for the stack. M6, the title card, the ending and the sounds, was reckoned at about 420 bytes, so it needs a pass to find room first.

## 73. Cloudbase's spec revision pass

**Status:** Made on 2026-12-08, after the author said to start on the last game. The spec's new section 0 has it. The author accepted all of it the same day.

1. **Bytes.** All five games used 1.8 to 2.0 times their estimate, so the stretch list is taken as not fitting and the variometer and the fly-by-ear test are protected from M1.
2. **M2 is played.** The model is flown in a window on the Mac, with the variometer, before any flight code goes into the cartridge. Every change to Rail Ghost came from the author playing it.
3. **The open questions.** The wing always moves; daylight is the only meter; birds are harmless; above the cloud is the sounding lead, pulled to answer the ping; feet here and fathoms in Soundings.
4. **Three games.** Daylight 7:00, 5:30 and 4:00.
5. **The trip.** The first screen is Rail Ghost's last, the canopy in its red at the mine mouth. The wing stays that red.
6. **Kept from what he liked.** Height as a filling bar, a sky that reddens from the start, a gentle first climb.

## 74. Rail Ghost: ground under the track, three hearts, a ghost that comes back, and the card

**Status:** Asked for by the author on 2026-12-08, after playing the decision 72 build, and built the same day. He played it and said "I think we are here". It adds to decision 72's cave and changes the one life of decision 71.

What he asked for: solid ground under the track, with the jagged edge and caverns below it; three hearts, going on from where the cart fell; the cart starting in the middle of the screen, so the ghost can be seen behind it and the player can back into it; the ghost coming back after it catches the cart; and the title card with the relic the run ends on.

1. **The ground.** Under the rail are rows of solid rock, then three rows of teeth pointing down, then a dark cavern, so the track runs on a ledge between the roof and the deep. The roof, its teeth and its dips stay as decision 72 built them.
2. **Three hearts.** A run starts with three, drawn as three small squares on the strip. A crash costs one, and after the crash the run goes on from where the cart fell, with the next `SPACING` segments clear. With no hearts left the run is over. `HEARTS` in `tune.inc`.
3. **The cart rests mid-screen.** Left and right nudge it in a window of 64 pixels, and it drifts back to its rest place 32 pixels in. Behind it there is room to see the ghost come. `NUDGE_RANGE` and `NUDGE_REST`.
4. **The ghost is always there.** It is drawn on odd frames while it is near, and one frame in four while it is 128 or more pixels behind, so it can be seen far off as a faint shape. It closes in as the lamp dims, as before.
5. **Caught costs a heart.** The ghost catching the cart is a crash. When the run goes on, the cart is back at its rest place and the ghost `GHOST_BACK`, 128 pixels, behind. Any other crash brings the ghost `GHOST_CRASH`, 64 pixels, nearer, but never nearer than 16.
6. **Three games**, easy, normal and hard, with seeds `$F14C`, `$D260` and `$1A04`.
7. **The title card** is the family card, `shared/title.inc` (decisions 60 and 61), with the name RAIL GHOST, the rider on the cart and the canopy. The card shows while a game waits, for the first 128 of every 256 frames. `TITLE_NO_REFP` lets this game's card leave the rider unmirrored.
8. **The canopy.** A run that reaches daylight with a heart left ends with the canopy, folded, beside the rail at the mine's mouth: the relic that starts Cloudbase.
9. **Left out:** the glow-worms offered for the caverns. Nothing else was added.

**Built, 2026-12-08.** ROM 5 bytes free of 4,064 and RAM 109 of 128, after two passes to make room. The game's own font has only the digits 1 to 3 and the six letters of its name. Gates 1 to 8, the sweep, the long walk, the rides and the play-by-ear test were run on 2026-12-12 before the commit. The build before decision 74 is kept outside the repository at `deep-six-archive/railghost-hearts-2026-12-08/`.

## 75. Cloudbase: the author's flight review, cloud floors, and the sky proved

**Status:** The author flew the model in the window, `tools/fly.py`, on 2026-12-09 to 2026-12-13. This is section 11's M2 review, and M3 built after it.

What he found, in his words: "Flying feel a little hard". He could not get far out of the gorge at first, and asked how to fly. After the changes below, "That feels better". He climbed above 2,200 feet, found a column, and took the cloud cap at its top for a checkpoint. He liked the idea, and asked for it as the easy game.

1. **The gorge's lift reaches further from the wall,** about a third of the way across, and its spurs are half as deep, 4 pixels. A simple pilot leaves the gorge in about 20 seconds.
2. **The wing is slower sideways:** 1.0 pixels a frame hands off, 0.625 braked, 1.5 on the bar, 0.75 with big ears. Turns come round sooner and the walls come slower.
3. **Rock pushes the wing off.** Touching a wall or a spur turns the wing away and drops it 8 lines, `ROCK_DROP`, and the rock flashes. There is no crash and no daylight lost. Rock was the only crash, so the CRASH state goes.
4. **Cloud floors in game 1.** A cloud cap once reached is a floor 5 bands under it, at the base of the next column: the wing skims there until it finds lift. `FLOOR_GAMES` is 1. Games 2 and 3 fall as before.
5. **The proof, M3.** `tools/prove_air.py` is gate 7. A reference pilot climbs every band of every column, makes every crossing from the top two bands of a column with at least 63 lines to spare, and flies the whole sky in 128 seconds in every game, 53 percent of the hard game's 4:00. The gorge is never narrower than 120 pixels. Every band comes out the same from below and above.
6. **The sky.** `tools/find_sky.py` tried every constant. 70 stage constants of 256 pass and give a mix of short, middling and long crossings. `HASH_STAGE` is `$10`: four of each kind of crossing, the wind turning 7 times on the way up, and eagles in stages 11 and 13, apart. `HASH_BAND` is `$F5`: birds in half the bands that have them, spurs in 22 gorge bands.

Still to prove: the left difficulty switch's narrower columns, once the model has them.

## 76. Cloudbase: the screen, M1

**Status:** Built 2026-12-13. Gates 1 to 6 pass. The author has not flown it yet: the build is a screen test, with the stick moving the view.

1. **A two-line kernel in bands of 12 pairs.** The sky is 90 pairs, lines 42 to 221, and shows nine bands at once. Each pair of a band has one job on its first line: the band's playfield, the thing's place, its reposition, its picture, the next band's playfield and sky colour. Line B jumps to the right one. `src/kernel.inc` lists them.
2. **The slots are kept.** What is fixed in a band, its sky colour, playfield and thing, is made once when the view reaches it and kept while it is on screen. Climbing a band moves the slots down one and makes the new top one. Only the birds' places are worked out every frame. Making all nine slots each frame took longer than both blanks together. After a restart the slots are made three a frame, and the stick does nothing until they are done.
3. **One thing a band.** A band shows at most one bird or one cloud cap, drawn with player 1. The wing is player 0, so it never disappears behind a cap. Things are placed between x 8 and 157, the range the reposition can reach. Caps are kept at x 127 or less, so the whole cap stays on screen.
4. **Spurs the same on both walls.** The playfield is reflected, so a spur on one wall shows on the other too. The model's spurs were made the same on both sides to match, in decision 75's proof.
5. **Playfield colour two pairs early.** A band's playfield colour goes to COLUPF on pair 10 of the band above it. Clear bands take the wisps' colour, so no band's playfield ever shows in the wrong colour.
6. **The strip.** The height bar and the daylight bar are 32 columns each, drawn under the sky in Soundings' way.

Accepted, for now: a band's playfield starts one line late.

## 77. Cloudbase: the flight in the cartridge, M4

**Status:** Built 2026-12-14. Gates 1 to 8 pass. The author has not flown the cartridge yet.

1. **The model, written out.** `src/fly.inc` is the model's `Game.frame()`, `move()` and `push_off()`, step for step, with the model's names. The cartridge starts its game at power-on, like the model's `new_run(PLAY)`. RESET starts again, and SELECT moves to the next game. The title and the waiting state come in M5.
2. **Gate 8.** `tools/gate8.py` plays the same input on the ROM and the model, and compares 19 values after every frame. It also checks every slot's pattern, thing and bird's column against the model's sky. Six kinds of player are run in all three games: random, the proof's pilot, rough air on the bar, flying at the gorge's walls, the day running out, and sinking to a cloud floor. Each says what it made happen, and a run where something never happens fails. Changing any of four model numbers makes it fail, so the gate can see a difference. It found five bugs that the other gates could not: the tilt, the wrap at the right edge, the rock's flash on the day's last frame, the gorge's spurs, and the band above the top.
3. **Tables made from the model.** The lift under a wingtip, the stages' hashes and the low four bits of the bands' hashes are tables, written by `tools/make_lift.py` from the model. The hash routine is gone. That was faster, and it freed RAM.
4. **Time.** The overscan flies the wing and moves the slots. Vertical blank makes the new slot and places the things. The wing's columns are kept while its band stays the same. After a restart the slots are made three on its own frame, then one a frame. The worst frame found leaves 3.4 lines spare.
5. **Scratch in the kernel's bytes.** Overscan uses the kernel's variables, which vertical blank sets again before each picture, as scratch. 237 bytes of ROM are left.

Not yet: the rock's flash on screen, the birds' and eagles' effects, the left difficulty switch, sound, the title and the ending. Those are M5 and M6.

## 78. Cloudbase: the run, M5

**Status:** Built 2026-12-14. Gates 1 to 8 pass. Gate 8 ran 178,291 frames in 42 runs, with 63 eagle hits, 8 tops and 5 marks of four pips; changing the eagle's reach, band or speed, or the mark's daylight, in the model makes it fail. The tightest frame leaves 4.8 lines in vertical blank and 2.8 in overscan.

**After the first flight** (the author, 2026-12-14). The author climbed out of the gorge but read the birds as arrows marking rising and sinking air, which flipped too soon. A bird swapped its two pictures, a V and a ^, once a second, so each one held long enough to read as a sign. Birds now flap every 8 frames, so they read as birds. The change cost no bytes: a shorter way to pick the bird's or the eagle's picture paid for it, and 70 bytes are free. If bytes run short in M6, the slow flap comes back. The variometer, due in M6, is meant to be the main clue to lift.

The author then found the birds high up hard to see: mid-grey birds on a dark blue sky differ in colour more than in brightness. Birds and the eagle are now near black, and wherever birds fly the sky is a middle brightness: the valley keeps its lighter half, and the eagles' layer turns pale blue again under the cloud. The blue, with no birds, stays dark. Dusk changes only the hue, so the contrast lasts all day. The change cost no bytes.

1. **Room first.** M4 left 237 bytes, and M5 and M6 need more than that. A shrinking pass came first, with no change to play: gate 8 held the cartridge to the same model all through it. It found 220 bytes, and more time in each frame.
   - The kernel's page moved to the top of the ROM. An `ALIGN` had been leaving 219 bytes of padding below it.
   - The lift table is one signed byte an entry, multiplied by 8 as it is read. That holds while every core's lift is a whole number of 64ths, and `make_lift.py` stops the build if one is not.
   - A column's lean and its base are worked out with shifts, in place of two tables.
   - The daylight is kept as its seconds times the strip's columns a second, so the strip's bar needs no multiply each frame, and each bar is drawn again only when it changes, one a frame, never on a frame that makes a slot.
   - The slots' shift moved from overscan to vertical blank, where there was room for it.
2. **States.** The cartridge waits at the mine mouth at power-on. Fire starts a run, RESET starts one at any time, and SELECT moves to the next game and waits. A run ends on top of the cloud or when the day is out, and fire then starts the next.
3. **Eagles.** A column whose stage's hash has bit 7 has one eagle, in its stage's band 12, the first of its weak bands. With this sky those are bands 188 and 220. While the wing is in that band the eagle flies at it from the far side of the screen, a pixel a frame, and within 6 pixels it collapses the wing unless big ears are held. It starts again from the far side whenever the wing comes into its band. Elsewhere it circles the far side of its column, brown and twice as wide as a bird. Two first tries were wrong:
   - An eagle in every bird band of an eagle column put ten in stage 13: the pictures showed a flock, where the spec has one eagle.
   - An eagle that followed the wing from band to band caught the reference pilot every time in bands 182 to 184, and it never got higher. Starting each time from the far side means a wing that climbs through is safe, and one that lingers in the eagle's band is not.
4. **The rock's flash.** While the rock pushes the wing off, the rock's colour changes each frame for 16 frames.
5. **Dusk.** Once an eighth of the day has gone, the sky's blues turn a step for every eighth more, through purple to red and orange. The gorge's haze and the cloud's grey stay. When the step changes, the slots are made again, one a frame, in the new colours.
6. **The left difficulty switch.** At A, every column above the gorge is about a quarter narrower: the distance from its middle counts 1 5/16 times. A first try narrowed the gorge too, and its bands could not be climbed; the gorge is the lesson, so it stays as it is. Gate 7 now runs at both settings, with the eagles. At A the reference pilot reaches the top in 158 seconds, 65 percent of the shortest day; at B in 128.
7. **The mark,** at `$80`, is 0 until a run reaches the top. Then it is one pip for the top, one for 8 or more of the strip's 32 daylight columns left, one for never falling more than 8 bands below the best height, and one for never collapsing.
8. **Gate 8** compares the eagle and the mark too, and every slot's sky colour against the model's dusk. It has two more players, one held in an eagle's band and one flying at A, and the random player sets the switch at random. Gate 6 has 13 pictures of the waiting screen, with the rock's flash, the dusk, the eagles and the chasing eagle among them.

**What is left, and the bytes for it.** 69 bytes are free. M6 needs the family title card with Text48, the variometer and channel 0's sounds, and the ending on top of the cloud: about 500 bytes, as the other games spent, with 32 kept free for the release. A second shrinking pass with no change to play could find about 440: the reposition table worked out, the bands' hash worked out, the lift table from its profiles, one copy of the strip's bar loop, and smaller flight code. That leaves about 100 short, so M6 may need a choice from the author, such as an ending with no digits.

## 79. Cloudbase: the variometer before the rest of M6

**Status:** Built 2026-12-14. Gates 1 to 8 pass. Gate 8 compares channel 1's volume, tone and pitch with the model's on every frame, and changing the quiet band or the beep's length in the model makes it fail. The author has not heard it yet.

The author, flying M5 without sound, climbed out of the gorge and through the valley, then lost the lift where the birds stop. The blue has no birds by design: there the variometer and the wing are the clues, and without the variometer only the wing was left. So the variometer comes first, ahead of the title card, channel 0's sounds and the ending.

1. **What it plays.** Climbing by an eighth of a line a frame or more, it beeps for 2 frames, at eight pitches that rise with the climb, and at four rates, one beep every 32, 16, 8 or 4 frames. Sinking by more than an eighth, it drones, louder as the sink gets worse, in four steps. Between, it is silent, as it is while waiting, after a run and from a restart.
2. **No RAM of its own.** RAM was full. The beeps keep time with the frame counter, so there is no timer. That is why there are four rates in place of the spec's eight; the eight pitches remain. The quiet band and the beep's length are in `tune.inc`.
3. **Bytes.** It takes 104 bytes, and 70 were free. The bands' hash table, 128 bytes, gave way to the hash worked out in 41, which is the model's own `hash8`. Working out PackT too was tried on paper and turned down: placing up to 9 things a frame that way would cost about 10 lines of vertical blank, and 4.8 were spare. 64 bytes are free.
4. **Time.** The hash takes about 50 cycles more than the table did, and a restart's frame makes three slots. The tightest frame now leaves 3.8 lines in vertical blank and 0.5 in overscan. Channel 0's sounds in M6 will need time found for them in overscan.

**Wider narrow columns** (after the author's second flight, 2026-12-14). With the sound working, the author still lost the climb partway up. Measured with the brake held and the wing turning, the gorge gives 123 pixels where the wing climbs, the valley 43, and the narrow columns, half the blue and all the eagles' layer, only 27. The reference pilot turns at the exact pixel; a person turns late and falls out of the side. The narrow profile is now as wide as the medium one where the wing climbs, 43 pixels, and 31 at A, while its strength 3 still climbs faster than the valley's. The top now takes 115 seconds at B and 122 at A. The author also found the steering felt reversed: the turn takes about 8 frames to reverse, and the wing's tilt, which shows the lift, reads as a bank into a turn. Holding the brake and turning back and forth, the author's own method, is the intended way to climb.

**Columns away from the edges** (the author's third flight). The author saved a Stella state where stuck, and `tools/where.py`, new, read it: halfway up the blue, at the top of one column, with the next column's middle at x 10. Its lift crossed the screen's edge, so every turn inside it wrapped the wing from one side of the screen to the other. One column band in five did that. A column's middle now stays from x 24 to x 136: the lean, worked out modulo 224, folds back at the ends, so a column bends back before the edge. Gate 7 passes with the new sky, the top in 121 seconds at B. The tightest frame now leaves 2.8 lines in vertical blank and 0.2 in overscan, so M6 must find overscan time before it adds anything there. 53 bytes are free.

## 80. Cloudbase: a shorter sky, and birds in the blue

**Status:** Built 2026-12-14. Gates 1 to 8 pass, and gate 6's pictures were approved after a look in colour and in greyscale. The author has not flown it yet.

The author's fourth flight ended halfway up the blue, 70 pixels east of a column that went on climbing. The column leans with the wind, about 4 pixels a band, and with nothing to see the author drifted out of its side. They also asked why the sky is so tall, and said that halfway was already a long way.

1. **Why it was tall.** Bands cost no ROM: each is worked out from its number. 251 was the most that fits a byte, and the length was set so the reference pilot reaches the top in half the shortest day. That pilot never loses a column. A person does, so the climb was far longer for a person than for the check.
2. **The shorter sky.** 176 bands, 11 stages. The gorge keeps its 3 stages, because it teaches. The valley, the blue and the eagles' layer have 2 stages each, and the cloud keeps its 27 bands. The top is now band 171, 8,064 feet, and cloudbase is at 6,800. The reference pilot takes 71 seconds at B, 29% of the shortest day.
3. **A new sky.** With two stages, the old hashes gave the eagles' layer no eagle. `tools/find_sky.py` chose `HASH_STAGE` $E5, which has one eagle and varied crossings, and `HASH_BAND` $C3, which spaces the blue's birds best.
4. **Birds in the blue.** One band in four, by bits 2 and 3 of the band's hash, against one in two elsewhere. The longest gap between them is 5 bands. The blue stays the layer where you mostly fly by ear, but a lost player can find the column again. The blue is now a middle brightness, $98 to $94, so its near-black birds stand out without colour (decision 78).
5. **Two faults the new sky found.** The column's wobble lost its carry when the column sat exactly at its turning point, so a bird was drawn 224 pixels off. The old sky never put a column there. The flight code also had the layers' stage numbers written as numbers; they now come from the layer constants.

58 bytes are free. The tightest frame leaves 5.8 lines in vertical blank and 0.6 in overscan. The author also asked for more cloud in the sky, because on a plain background only the sound shows the climb. Wisps in the blue are next.

## 81. Cloudbase: wisps in the blue, a darkening dusk, and a tick

**Status:** Built 2026-12-15. Gates 1 to 8 pass. The author looked at the six changed pictures in colour and greyscale and approved them on 2026-12-31.

The author asked how a player knows the day is running out, and whether the sky could darken, a sun could sink, or clouds could drift at different speeds. The order agreed: wisps in the blue, then a darker dusk, then a warning sound, then measure what is left for a sun.

1. **Wisps in the blue.** Bands in the blue whose hash has bit 7 get a wisp, 18 of the 32. They are wide and flat, behind the wing so the tilt still shows, and the band's parity picks one of two shapes, so wisps in bands next to each other do not stack into pillars. They move down the screen as the wing climbs. The cartridge's band hash now keeps all eight bits; every user already masked the bits it needed.
2. **Clouds drifting sideways: turned down.** The playfield moves in 4-pixel steps and its bytes would need reshuffling every frame. It would jump, and it would cost more than the ROM has.
3. **A darker dusk.** The blues now go purple, then straight to orange, skipping the wing's red, and drop a step of brightness. The cloud's grey drops by up to three steps. The blue's darkest bands rose from $94 to $96, so that at dusk its near-black birds still sit on a sky of brightness 4 or more. In greyscale the blue's darkening is slight and the cloud's is clear; the change of colour is large.
4. **A tick in the last quarter.** Once three quarters of the day are gone, channel 0 clicks once a second, louder and harsher to the end: tone 6, 7 and 8 at volume 6, 7 and 8. It lasts from the second's frame to the next frame's picture, about 4 milliseconds, because there is no RAM for a timer. Gate 8 compares it with the model.
5. **A fault the wisps showed.** When the top of the screen starts on the last pair or two of a band, the kernel skips the pairs that read the next band's playfield, so the second band showed the top band's playfield for that frame. It made the cloud's wisps and the gorge's spurs flicker. Prepare now reads the next band's playfield from slot 1, in a loop over the four tables. The gorge's pictures change for this.
6. **The sun: no room.** 3 bytes are free. A sinking sun needs the ball placed and drawn on its lines, tens of bytes and kernel time. The title card, channel 0's sounds and the ending still need bytes too, so M6 starts with a hunt for space.

The tightest frame leaves 4.0 lines in vertical blank and 0.6 in overscan.

## 82. Soundings: how to play, the manual's QR code and the ending, in 4K

**Status:** Built 2026-12-31. Gates 1 to 8 pass. The author looked at the three new pages in colour and greyscale and approved them on 2026-12-31.

The author asked for extras on every cartridge, in this order: the title card, an ending that hands on to the next game (and game 6 back to game 1), how to play on screen, a QR code that opens the manual, and stats at the end. Keeping each game in plain 4K matters more than any one extra. Soundings, with 416 bytes free, was tried first.

1. **The waiting screens go round.** While the cartridge waits it shows, every 128 frames: the title, the trench, HOW TO PLAY twice, the code three times, the trench. A new RAM byte counts the frame counter's wraps to pick the screen. Going round costs an 8-byte table and needs no button, like an arcade game's demo screens, and the code stays still while a phone scans it. A button would cost a byte of RAM and 15 to 20 bytes of code to notice a fresh press. The author likes the arcade feel.
2. **One routine draws every page.** Page draws lines of six 3 by 5 letters with Text48, and the code as 25 rows of 4 sprite copies, a dot wide and two lines tall, dark on light with a light margin. The timer ends the page, so its lines are not counted. Text48 takes its height from the caller when a game defines T48_LINES; the other games build as before.
3. **The code.** Version 2, level M, 25 by 25, for HTTPS://DEEP-SIX.RETROVERSE.STUDIO/1, made by segno in tools/make_pages.py with the words and letters. A QR reader decodes it from the emulator's picture. The short address /1 on the site sends on to the manual, and each game can have its own number.
4. **The ending.** After a dive that touched the hatch, every other turn shows HATCH OPENS DOWN THE SHAFT, the way into Downclimb. Running out of air stops the dive above 6,000 fathoms, so only the hatch shows it.
5. **The cost.** 331 bytes of data and about 85 of code. Nothing in the game was cut: small routines moved into the alignment gaps, power-on runs into the new-game code, and the title card is reached through Page. 6 bytes are left.
6. **Stats: no room.** The author could not think of stats worth keeping, so nothing is lost.

Rail Ghost, Piton and Cloudbase have under 40 bytes free, so the same extras would need cuts there. Downclimb has 202 and Undercut 239.

## 83. Downclimb: how to play and the ending, in 4K, with no QR code

**Status:** Built 2026-12-31. Gates 1 to 8 pass. The author looked at the two new pages in colour and greyscale and approved them on 2026-12-31.

Decision 82's extras, tried next on Downclimb, which had 202 bytes free and a 29-byte gap. The author's order was kept: the ending first, then how to play, then the QR code.

1. **The ending.** After a game won with the shovel, every other turn shows OUT WITH SHOVEL, the way into Undercut. A lost game has a mark of 0, so only a win shows it.
2. **HOW TO PLAY.** STICK MOVES, FIRE JUMPS, taking turns with the title and the first screen as in Soundings. Ropes and ladders are left to the manual.
3. **No QR code.** Its squares alone are 125 bytes, more than was left. The site's play page and the box carry the manual's address.
4. **How it fitted.** The pages are words only, so Text48 needed no change, and a page's lines need no height byte. The letters sit in their own page; Page points Text48 at them and gives the kernel back the font's page after. The ending reuses the words' letters. Room came from the code: one routine for getting on a ladder above and below, one fall set-up where there were three, Jump moved beside the mode dispatch so a jump stub went, Stride, Abs and the pointer routine moved into the gap. 1 byte is left.
5. **A trap found by the pictures.** The page tool wrote each letter's place inside the letter block; Soundings' letters start a page, so there it was the address too. Downclimb's do not, and the pages came out as noise. The assembler now works out the addresses.
6. **Gate 6's wait picture.** Since this change Gopher2600 gives a blank picture when stopped at the start of a waiting frame, though the CPU runs the same instructions at every line checked, VBLANK changes on the same lines, and the picture taken after the last visible line matches the approved one pixel for pixel. The scene now stops at line 250.

## 84. Undercut: how to play, the manual's QR code and the ending, in 4K

**Status:** Gates 1 to 8 pass. The author looked at the three new pages in colour and greyscale and approved them on 2026-12-31.

Decision 82's extras on Undercut, all three, as in Soundings.

1. **Room nobody had counted.** The build said 239 bytes free, counted after the code. The kernel's page leaves 234 more empty before the font's page starts. The letters and the code's squares, 220 bytes, fit there in one page.
2. **The waiting screens.** The title, the shaft, STICK DIGS, FIRE PUSHES, the code with MANUAL, the shaft. After SELECT the round starts a turn later, as the title card did. The code is for HTTPS://DEEP-SIX.RETROVERSE.STUDIO/3, which hub/3 sends on to the manual, and a QR reader decodes it from the emulator's picture.
3. **The ending.** After a game that broke through, every other turn shows INTO THE HOLLOW, the way into Piton.
4. **A borrowed byte moved.** The logic used T48Line as scratch for Tire. Page sets Text48's height there now, so Tire uses T48Tmp, which is also free outside the strip.
5. **Page clears the walls.** KernelSetup sets the shaft's walls before the choice is made, so Page clears PF0, or they cut into the code's light band.
6. **The cost.** About 360 bytes in all. Nothing in the game was cut. 5 bytes are left, and the stack reaches all 12 of its bytes, as gate 8 reports.

## 85. Cloudbase: room for the title card

**Status:** Gates 1 to 8 pass. Gate 6's fifteen pictures changed, in the strip and in one eagle scene; the author looked at them in colour and greyscale and approved them on 2026-12-31.

The title card and the words that hand on to Soundings need about 320 bytes. Cloudbase had 3.

1. **No change to play, 108 bytes.** The bars' lines became one routine, 34. The placing table lost the ten entries no place asks for. A squeeze found 64 more: MakeSlot no longer copies the byte past the last slot, which Prepare copies anyway, and power-on makes its slots with MakeSlot; Shift sets the band it follows once; the collapse test checks both wingtips in a loop; and smaller repeats went.
2. **Tried, and turned down for time.** The lift table could be stored as shapes times strengths, 34 bytes smaller, and the placing table worked out, about 100. Both cost time the frame where the wing changes band does not have: overscan and vertical blank are both nearly full on it. Making the columns in vertical blank moved the problem without solving it.
3. **The eagles circle, 72 bytes.** The author chose this over cutting them. An eagle no longer flies at the wing. It circles the far side of its column, 80 pixels from the middle with the birds' swing, where the lift is not, and a wing in its band that comes within EAGLE_HIT of it collapses, unless big ears are held. It is checked before the move, in the band the lift was found for, at the place SlotMove draws it. The model changed first; gate 8 fails when the eagle's reach is changed in the model. Eagles still look unlike birds: twice as wide, in their own colour, away from the core.
4. **The height bar is cut, 55 bytes and 6 of RAM.** The author's choice: the sky's colour and the cloud show the height. The daylight bar is now 6 lines tall, lines 224 to 229, in the strip's middle.
5. **The cost.** 238 bytes free. The tightest frame leaves 4.1 lines in vertical blank and 0.9 in overscan.

## 86. Cloudbase: three cuts, wider air, and both cards

**Status:** Gates 1 to 8 pass, with 5 bytes free. The author approved the late-day picture on 2026-12-31. The author approved the swapped title and ending cards the same day.

Decision 85 left 238 bytes, and the card with its figure and relic, and an ending, needed more. The author chose what went, each time with the reason in mind.

1. **Dusk is cut, 51 bytes.** The sky's blues no longer turn to orange as the day goes, and the cloud no longer darkens. Dusk changed no rule: the daylight bar and the tick in the last quarter already say the day is ending. Each layer keeps one sky colour all day, which is simpler to read. The tick stays.
2. **Rough air is cut, 99 bytes.** Crossing the edge of a strong column on the speed bar no longer collapses the wing. It was a hidden rule the screen never showed, and a second hazard in the eagles' layer. The eagle is now the only thing that collapses the wing.
3. **Floors are swapped for wider air in the easy game.** A cloud cap no longer becomes a floor in game 1. Above the gorge, game 1's columns are a third wider: a column's distance from its middle counts 3/4. With the left difficulty switch at A as well, the two cancel and neither is done, which also keeps the frame in time. The gorge stays as it is in every game, as it is the lesson. WIDE_GAMES in tune.inc.
4. **The mark keeps its four pips,** as in every cart: out on top, a quarter of the day left, never collapsed, never fell far back.
5. **The title card has the figure and a relic,** and **the ending is the card again,** with the words TO THE DEEP between the bands, taking turns with the top of the cloud. The words are the name's narrow letters, drawn whole across the 48 pixels so that their middle is the name's. A page in Soundings' big letters was built first and cost 212 bytes with HOW TO PLAY, so it came out.
6. **The relic changes.** The title shows the canopy Rail Ghost hands on, in the wing's red; the ending shows the sounding lead Soundings takes up. The figure is the hero as Piton draws him, arms up, here on the wing's lines. shared/title.inc gained TITLE_RELIC_PTR for this: a zero-page pointer to the relic's ten rows and its colour. The other five carts build byte for byte as before.
7. **Small savings on the way:** the speed's targets in one table, the daylight check and the stage lookup as routines, one loop to clear a restart, the card sharing the game's wait for vertical blank, and routines moved across the kernel to where the room was. The card's hookup at first reached the kernel 4 cycles late and moved the top line; it now arrives at the same cycle as before.
8. **The cost.** 5 bytes free. The tightest frame leaves 4.9 lines in vertical blank and 0.3 in overscan.

## 87. The series' cards: the same brand in every cart

**Status:** Agreed by the author on 2026-12-31, and built in all six carts the same day, all still in 4K. The author approved each cart's two cards.

Every cart opens on the series' title card with its figure and relic, and ends on the same card with a few words that hand on to the next game, game 6 back to game 1. That is the brand. The author's reason: the hand-on is what joins the six, and the games are simple enough that HOW TO PLAY adds little. The manual, on the site, builds the story round the circle.

1. **HOW TO PLAY comes out** of Soundings, Downclimb and Undercut.
2. **The endings move to the card,** in place of the big-letter pages, so that all six look the same. The card costs far less than a page, which is what gives Piton and Rail Ghost, with 3 and 5 bytes free, a chance of an ending at all.
3. **The QR code comes out** of Soundings and Undercut, the only two that had one. The author's rule: all six or none, and Piton, Rail Ghost and Cloudbase have no room for one. The manual's address goes on the box and the printed manual.
4. **The relics hand on.** The title shows the relic the game is played for, the one the last game ended with; the ending shows the next game's. The figure stays the same hero. The author's idea.
5. **The words.** TO THE SHAFT, TO THE DIG, THE HOLLOW, THE RAILS, TO THE SKY and TO THE DEEP, in Cloudbase's narrow letters, at most 12 to a line (shared/tools/end_words.py). THE HOLLOW lost its TO, which made 13.
6. **Piton and Rail Ghost found their room without a cut.** Piton had 3 bytes free and its ending cost 72; Rail Ghost had 5 and its ending cost 51. In both, the same game was written in fewer bytes: 86 in Piton, 128 in Rail Ghost. Examples: one loop places Piton's five objects where five calls did, and two of its routines that each measured a distance now share one. The models were not changed, and gate 8 compares every frame as before. Piton has 17 bytes free and Rail Ghost 82. The cost is time: Piton's tightest frame has 117 cycles to spare in overscan, where it had 183.
7. **Soundings, Downclimb and Undercut gained room** from what came out: 375, 140 and 188 bytes free.

## Open

1. **Licence.** Settled by decision 31: MIT for code, CC BY-NC 4.0 for text.
2. **The ending.** Settled by decision 18. What is above the cloud is still open.
3. **Cartridges.** Physical carts or downloads only? Ask AtariAge whether they will carry AI-assisted games before planning any.
4. **PAL.** No PAL build in version 1. Is one wanted later?
5. **Units.** Fathoms going down and feet going up, or one unit?
6. **Git.** Settled by decision 33: on GitHub, public.
7. Each game spec ends with its own open questions.
8. **Updraft's title.** Settled by decision 16: Cloudbase.
9. **Endings for Undercut and Rail Ghost.** Settled by decision 17. The two lengths still need tuning.
10. **The rules in decision 13.** Proposed. Cloudbase's spec was written with them, and decision 63 applied them to Rail Ghost's.
11. **The collection.** Settled by decision 50: a page first, a 32K cartridge with passwords later.
12. **The relics' print files.** Decision 57. Who models them, and their licence. CC BY-NC 4.0 would match the text.
