# Engine spec

The hardware rules all six games keep, the code they share, and the three display kernels. Each game's own spec builds on this one.

Cycle numbers in this document are design targets. The checks in `04-verification-spec.md` decide whether the code meets them.

## 1. Ground rules

| Rule | Value |
|---|---|
| ROM | Exactly 4,096 bytes at `$F000` to `$FFFF`. No bankswitching hotspots |
| RAM | `$80` to `$FF` only. 128 bytes, shared with the stack |
| TV | NTSC, 262 lines, 60 Hz. No PAL build in version 1 |
| Frame | 3 lines VSYNC, 37 VBLANK, 192 visible, 30 overscan. Every frame, in every state |
| Controllers | One joystick in the left port, plus the console switches |
| Opcodes | The 151 documented 6502 opcodes only, in version 1 |
| Extra hardware | None. No SaveKey, no AtariVox |

Why documented opcodes only. The project's cycle counter knows only those, the Flashback 2 lacks some undocumented ones, and a reviewer cannot object to them. If a game ends up a few bytes short, `LAX`, `SAX` and `DCP` are stable on every real 6507 and can be allowed by a logged decision, after the cycle counter has learned them.

dasm's stock `macro.h` uses the undocumented `LXA` in `CLEAN_START` and an undocumented `NOP` in `SLEEP`. Assemble with `-DNO_ILLEGAL_OPCODES=1`, or use the project's own macros.

dasm scopes local labels such as `.loop` by the `SUBROUTINE` directive, not by the nearest global label. Every routine starts with `SUBROUTINE`.

## 2. Timing facts the kernels depend on

One scanline is 76 CPU cycles and 228 colour clocks. The first 68 colour clocks are horizontal blank, so the picture starts 22.67 cycles into the line. One CPU cycle is 3 pixels.

A write takes effect at the end of the instruction's last cycle. "Lands at cycle N" below means that.

**Playfield.** Each half of the screen shows PF0, then PF1, then PF2, 4 pixels per bit.

| Register | Left half shows during cycles | Right half, repeat mode |
|---|---|---|
| PF0 | 22.7 to 28 | 49.3 to 54.7 |
| PF1 | 28 to 38.7 | 54.7 to 65.3 |
| PF2 | 38.7 to 49.3 | 65.3 to 76 |

For a playfield that is the same on both halves, PF0 must land by cycle 22, PF1 by 27 and PF2 by 37. Writing all three by cycle 22 is the simple rule.

For different left and right halves, use repeat mode, write the left values early and the right values inside these windows:

| Register | Left value lands | Right value lands |
|---|---|---|
| PF0 | by cycle 22 | cycle 29 to 48 |
| PF1 | by cycle 27 | cycle 40 to 53 |
| PF2 | by cycle 37 | cycle 51 to 64 |

These windows leave one cycle of guard at each end.

**Reflect mode can do it too, and Undercut has to.** In repeat mode PF0 is drawn again at the start of the right half, at pixels 80 to 95, so it cannot be a wall on each side. In reflect mode the right half shows PF2, PF1, PF0 with their bits reversed, which puts PF0 at both edges. The right half's PF2 begins the instant the left half's ends, so its store must end on cycle 48 exactly. The right PF1 may land from 40 to 59. This spec first said reflect mode could not do it. Undercut's spike showed it can: 200 random grids, compared pixel by pixel in Gopher2600, and the same picture in 6502.ts (decision 35). It has not been tried on a real console.

**Sprites.** Write GRP0 and GRP1 before cycle 22 so the write is finished before any pixel is drawn. The reliable pattern is to look the byte up on the line before and store it straight after `WSYNC`. With `VDELP1` set, a GRP1 write waits until the next GRP0 write, which lets one early store update both.

**Positioning.** Strobing `RESPx` puts the object at about three pixels per cycle. `HMOVE` then shifts it by 7 pixels left to 8 right. Strobe `HMOVE` straight after `WSYNC`. It blanks the first 8 pixels of that line. A kernel that strobes it on every line gets an even black bar down the left edge, and one that strobes it on some lines gets a comb. Do not write an HM register for 24 cycles after `HMOVE`.

**Collisions.** The latches set when two objects overlap on screen, whatever their colours. An object drawn in the background colour still collides. Soundings and Rail Ghost depend on this.

## 3. Shared library

Source-level include files in `shared/`. A game includes only what it uses, so nothing here costs a game bytes it does not spend. Sizes are the estimates, then the size built in M0 where there is one.

| File | What it holds | Bytes |
|---|---|---|
| `frame.inc` | VSYNC, the two timer waits, the 262-line frame skeleton, the cold start | 45, built 56 |
| `switches.inc` | RESET and SELECT presses with debounce. The game acts on them | 35, built 15 |
| `pos.inc` | Divide-by-15 positioning, and the packed form used between bands | 40, built 19 without the packed form |
| `rand.inc` | 16-bit LFSR step, 8-bit LFSR forward and back, the 8-bit hash that Downclimb and Cloudbase use | 47, built 37 without the hash |
| `text48.inc` | Six characters across 48 pixels, used for score, status and title | 120, built 142 |
| `font.inc` | Ten digits at 5 rows each, plus the pip and a blank | 60, built 60 |
| `audio.inc` | Sound effects on channel 0, a 16-step pattern on channel 1 | 110 |
| `mark.inc` | Shows the mark, writes `$80`, optional data-tap write for the hub | 25 |
| `math.inc` | 8 by 8 multiply, quarter-wave sine table | 60 |

The LFSR routines and tap values come from the original scaffold, where they were checked: Galois, taps `$B400` for 16 bits and `$B8` for 8 bits, with the inverse step for the 8-bit one.

**Text48** is the standard six-digit technique: both players set to three close copies with vertical delay, and six graphics stores timed across the middle of the line. It needs 12 bytes of pointers while it draws. Those 12 bytes overlap RAM that only the main kernel uses, and each game's RAM map says which.

As built in M0: it takes 14 bytes of RAM in all, starts at cycle 11 of the first visible line straight after `VBLANK_END`, draws 12 lines, and returns at about cycle 29 of the next line with both players cleared. So the game's 180 lines begin with a line that is already part used. The glyphs sit at x = 56 to 101. The file's header has the cycle plan, and `shared/tools/windows.py` has the windows gate 5 holds it to.

**Audio.** Channel 0 plays one effect at a time from a table of five bytes per effect: waveform, start pitch, pitch step per frame, length, and priority. Channel 1 runs a 16-step pattern with its own step counter. A pure TIA tone cannot be transposed in tune, a lesson already recorded in Stella's Evolution decision 16, so urgency comes from tempo and never from pitch shift. Port `tune_preview.py` so that every tune can be heard as a WAV before it goes into a ROM.

## 4. RAM conventions

- `$80` is `mark` and `$81` is `variation` in every game. The collection page in decision 50 reads `mark` when a game ends, to open the next game.
- The stack starts at `$FF`. Subroutines nest two deep at most, and no subroutine is called from inside a kernel. Reserve 6 bytes. Piton nests three deep in overscan and reserves 8. Decision 20.
- A kernel may park the stack pointer in the TIA for the `php` trick, and must put it back before any `jsr`.
- Every game publishes a RAM map in its spec and keeps it current. The build prints bytes used.
- Reset clears all RAM except `variation`, so that the game chosen with SELECT survives it. Rail Ghost also keeps the ghost, as its spec describes. Decision 19.
- A kernel may reuse bytes as scratch only if the map names the overlap.

## 5. ROM conventions

- Each spec has a budget table. The build prints bytes free after every assembly.
- Aim to reach release candidate with 32 bytes free. Bugs found on hardware need somewhere to go.
- Generate, do not store. A world comes from a seed and a small routine. A table is the last resort.
- Reflect, copy and reuse before drawing anything twice. One facing per sprite. Shared blank rows between sprites.
- Outside the kernels, prefer zero-page variables, fall-through over `JMP`, shared routine tails and indexed loops.
- Inside the kernels, spend bytes to save cycles.
- Every kernel loop sits inside one page. Use `ALIGN` or a build-time check, because a branch that crosses a page costs a cycle the budget does not have.

## 6. Screen layout common to all six

192 visible lines.

| Lines | Use |
|---|---|
| 12 | Status strip. One Text48 row, 2 blank lines above and below |
| 180 | The game's own kernel |

The strip may go at the top or the bottom. Piton puts it at the bottom, so that everything the kernel draws can be placed after the strip has moved the players. Decision 20.

Title and ending screens reuse Text48 for the logo and the mark. A title logo is 48 pixels wide and costs 6 bytes per row.

## 7. The three kernels

The original scaffold was one kernel for all six games. It could show two sprites and a mirrored playfield, and it wrote sprite 1 after the beam had passed. Three kernels replace it.

| Kernel | Games | What it is for |
|---|---|---|
| Band | Soundings, Downclimb, Rail Ghost, Cloudbase | Many moving things, one per horizontal band |
| Cave | Piton | A rope at any angle and a free-swinging figure |
| Grid | Undercut | A playfield with different left and right halves, fed from RAM, that the game can change |

### 7.1 Band kernel

The play area is a stack of bands. Each band owns one object, drawn with player 1. That object has its own horizontal position, picture, colour, copy count and reflection. The hero is player 0 and crosses bands freely. This is how River Raid shows a river full of things with two sprites.

It is a two-line kernel. Every pair of lines does the same work.

- **Line A.** Store the hero's graphic, looked up on the line before. Look up the band object's graphic. Any per-band colour write.
- **Line B.** Store the band object's graphic. Write the playfield if this pair starts a new playfield row. Look up the hero's next graphic.

The first pair of every band is a reposition pair.

- **Line A.** Store the hero's graphic as usual. Then run a delay loop of 5 cycles per pass and strobe `RESP1`. The delay count and the fine shift come packed in one byte per band, worked out during vertical blank, so the loop starts at a known cycle.
- **Line B.** Strobe `HMOVE`. Load the band's picture pointer, colour, `NUSIZ1` and `REFP1`. Look up the hero's next graphic.

Because the hero's graphic is always stored first thing on line A, the hero is drawn cleanly through every band boundary.

Limits to design around:

- A band object cannot sit in the leftmost 16 pixels or so, because the delay loop starts after the hero's store. The harness measures the true limit.
- Every band's first two lines show no band object.
- Band objects move sideways only. They move down the screen by scrolling with their band.
- More than one thing in a band means `NUSIZ` copies at fixed spacing, or flicker.

**Scrolling bands.** In Soundings the bands scroll upward as the submarine descends. A `fineScroll` value shortens the top band. When it wraps, every band slot moves up one and the generator fills the bottom slot. The object for the first, partly hidden band is positioned during vertical blank.

Cloudbase scrolls both ways, because the pilot climbs and sinks. Climbing, the slots move down one and the generator fills the top slot. That needs a generator that gives the same band from either direction, so Cloudbase hashes the band number where Soundings steps an LFSR.

**Fixed bands.** In Downclimb and Rail Ghost the bands do not move. The reposition pair hides inside a ledge or under a rail.

**RAM.** Two to four bytes per band slot. Packed position, type and flags, and playfield row data if the game has terrain.

### 7.2 Cave kernel

Piton only. Also a two-line kernel, with three zones down the screen.

| Zone | Line pairs | Playfield | What is drawn |
|---|---|---|---|
| Roof | 16 | Four rows from 12 bytes of RAM | Hero, rope, hook, falling rock |
| Cave | 60 | None | Hero, rope, hook, creature, drip |
| Floor and pit | 14 | One row from 3 bytes of RAM, then a colour band | Hero |

The rope is the ball. Each pair, the kernel adds an 8-bit slope fraction to an accumulator and writes one of two precomputed values to `HMBL`, depending on the carry. `HMOVE` is strobed on every line, so the left edge has an even 8-pixel bar. Strobing it on line A only, as this spec first said, would leave a comb. All other HM registers are cleared before the kernel starts. This is how Pitfall! draws its vine. The difference is that Piton computes the slope from a division every frame, so the rope can connect any two points.

As built in M1 the zones are 16, 60, 8 and 5 pairs, and the strip is at the bottom. Piton's spec, section 4, describes the kernel as built.

Piton's spec has the line plan and the rope setup.

### 7.3 Grid kernel

Undercut only. A one-line kernel, in reflect mode, with PF0 held solid as the side walls. The dirt is a 32 by 12 bitmap in RAM, four bytes per row. Every line writes PF1 and PF2 twice, once for each half, inside the windows in section 2. Rows are separated by two blank seam lines, and the seam is where player 1 is repositioned for the next row.

This is the hardest kernel in the series. Undercut's spec has the line plan. It must be proved in a small test ROM before the game is started.

## 8. What each game adds

| Game | Kernel | Extra RAM for the display | The trick to get right |
|---|---|---|---|
| Soundings | Band, scrolling | 8 bands at 3 bytes, 16 wall rows at 1 byte | Wall colour per row from the ping radius |
| Downclimb | Band, fixed | 4 bands at 3 bytes | Ledges hide the reposition lines |
| Undercut | Grid | 48 bytes of dirt, 12 of residents | Four timed playfield writes on every line |
| Piton | Cave | 15 bytes of roof and floor | The rope |
| Rail Ghost | Band, fixed | 3 lanes at 4 bytes | Black sprites as gaps in the rail, a colour mask per lane |
| Cloudbase | Band, scrolling both ways | 8 bands at 4 bytes | Filling a band from either direction, sky colour by height and time of day, cloud drawn in front of sprites |

## 9. What was kept from the original scaffold

- The frame skeleton and timer values. The first measurement said 262 lines and was wrong; see `01-feasibility-review.md`, section 7. `shared/frame.inc` keeps the timer values and starts VSYNC straight after a WSYNC.
- Both LFSRs and the inverse step.
- The divide-by-15 positioning routine.
- The wall tables, for Soundings.
- The fine and coarse scroll idea, for the scrolling Band kernel.
- The pointer-minus-Y sprite indexing.

What was dropped: the single shared kernel loop, the mid-line GRP1 write, the 51-byte playfield buffer, and the 21-entry wall tables in favour of one packed byte per row.
