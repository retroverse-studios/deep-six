# Undercut

Deep Six No. 3. Working title: Undermine.

Dig downward through dirt that keeps every hole you make. Boulders stay up only while something is under them. Dig that something away and they fall, on whatever is below.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 1. Why this one, and what to stay clear of

This is the game with the strongest claim and the highest risk. The 2012 Boulder Dash for the 2600 needed 32K and RAM in the cartridge. Atari's own Dig Dug needed a SuperChip. Programmers on AtariAge said twenty years ago that a small version would fit stock RAM, and nobody appears to have shipped one. Dwarf, from 2022, digs down forever in 4K but has no boulders.

Undercut is not Boulder Dash and must not look like it. No Rockford, no butterflies, no amoeba, no timed caves with an exit door. It is one shaft 1,000 rows deep, a digger, boulders, gems and one kind of grub.

The claim to earn: falling-rock digging in a scrolling world that remembers every hole, in 4,096 bytes and 128 bytes of RAM.

**Before anything else is built, the kernel must pass the spike in section 11.** If it fails, stop and report. It passed on 2026-11-29: section 11 has the result.

## 2. Play

### Goal

Dig down 1,000 rows and break through. The view creeps upward all the time. If the top of the screen reaches you, the roof has come down.

The dirt ends at row 1,000. Below it there is nothing, and the rows that scroll into view are black. Dig through the last row and the digger falls into the Hollow. That is the ending, and the one place in the game where he falls. He catches a rope: a piton, kind 13, is driven into the side of the hole he came down, and he hangs from its rope until the next game. The piton is the relic that hands over to Piton (decision 57).

### Controls

| Input | Action |
|---|---|
| Left, right, up, down | Move one cell. If the cell is dirt, dig it first |
| Fire | Held, with left or right into a boulder: push it a cell along its row, if the cell beyond is open. He steps where it was. Decision 54 |

Movement is by whole cells, as in the games this one descends from. Digging a cell takes two bites and each bite removes half of it.

### Rules

- The shaft is 16 cells wide between two rock walls. You see about 11 rows of it.
- A cell is dirt or open. Each row can also hold one thing: a boulder, a gem, a diamond, a rock or the pick.
- A rock cannot be dug or pushed until he has the pick. The pick lies in the cavern at row 317. With it a rock goes in one bite and every bite is quicker. Decision 55.
- Every 64 rows from row 124, three rows are a cavern: open, but for pillars of dirt under whatever is above, so every boulder still starts on dirt.
- A boulder stays put while the cell under it is dirt or holds another thing. Take that away and the boulder wobbles for about a second, then falls.
- A falling boulder drops a cell at a time until it lands on dirt or on another thing. It hurts the digger, or crushes a grub or a worm, if it falls into their cell.
- **One thing per row.** A boulder that lands in a row which already holds a thing shatters.
- **Pressure makes diamonds.** A boulder that falls three rows or more and lands in an empty row becomes a diamond.
- Grubs crawl down the tunnels you leave. They cannot dig. Touching one costs stamina.
- Worms come out of either wall, two rows below the digger, and eat a straight tunnel across the row until a thing stops them. They can undermine boulders. Touching one costs stamina.
- Nothing pulls the digger down. You can stand in a shaft.

The one-thing-per-row rule comes from the hardware, which has one spare sprite per row. The game is designed around it instead of hiding it. It also guarantees the digger can never be boxed in, because a row can never hold a boulder on both sides of you.

### Stamina

Decision 55. He has stamina, not lives, shown as a bar under the shaft that shrinks to its middle. It starts at 255. Every cell he digs out costs 1, and a rock dug with the pick costs 2. A gem gives back 24, and 8 more for each game number after the first. A diamond gives 64 and a crushed grub or worm 16. A falling boulder takes 64, the roof 48, the grub 24 and a worm 16. Under 64 the bar turns red and every bite takes 6 frames longer. At 0 the game is over. A digger who takes no gems wears out at about row 220.

### Scoring and the mark

Depth in rows is the score, shown as four digits. A gem adds 5 rows' worth, a diamond 20, a crushed grub 10.

The mark: one pip at a score of 100, two at 250, three at 500. The fourth is for breaking through, whatever the score. The numbers are for the author to tune.

The game number sets what a gem gives back. Left difficulty switch at A makes the creep faster.

## 3. Screen

| Lines | Use |
|---|---|
| 1 | Set-up, black |
| 176 | The shaft: always twelve rows, the top and bottom ones in part |
| 3 | Black |
| 12 | Status strip: four digits of depth, lives as pips |

As built in the spike, with the strip at the bottom as in Piton. Section 7 says what a strip at the top would give back.

A row is 16 scanlines: 2 seam lines and 14 body lines. A cell is 8 pixels wide. The shaft is 128 pixels wide with a 16-pixel wall each side, drawn by PF0.

The dirt is shaded line by line inside each row, lighter at the top and darker at the bottom, so every row reads as a lit block. Seam lines are black right across, walls included. That gives the shaft a look of laid courses and hides the work the seam does.

## 4. Kernel plan

The Grid kernel. One-line, reflect mode, PF0 solid on both sides. This spec first said repeat mode, which cannot work: in repeat mode PF0 is drawn again in the middle of the screen. The sections below are as built in the spike, `src/kernel.inc`.

| Object | Use |
|---|---|
| Player 0 | The digger. Positioned once per frame. Blank in every row but its own |
| Player 1 | The thing in each row. Repositioned in every seam |
| Playfield | The dirt, from 48 bytes of RAM |

Missiles and ball are unused in version 1.

### The playfield

| Pixels | 0 to 15 | 16 to 47 | 48 to 79 | 80 to 111 | 112 to 143 | 144 to 159 |
|---|---|---|---|---|---|---|
| Register | PF0 | PF1 | PF2 | PF2 | PF1 | PF0 |
| RAM | wall | `dirtA` | `dirtB` | `dirtC` | `dirtD` | wall |
| Bits, left to right | | 7 to 0 | 0 to 7 | 7 to 0 | 0 to 7 | |

### Body line

X holds the row and Y the line within the row, 14 down to 1. `VDELP1` is set, so a GRP1 store shows when GRP0 is next stored. Player 1's shape pointer is one byte early, so the store made on a line is the next line's picture.

| Step | Lands at cycle | Must land |
|---|---|---|
| PF1, left half | 7 | by 27 |
| COLUPF, this line's shade | 14 | by 22 |
| GRP0, which also lets GRP1 through | 22 | by 27, because nothing is drawn left of pixel 16 |
| PF2, left half | 29 | by 37 |
| GRP1 for the next line | 37 | any time |
| PF2, right half | 48 | 48 exactly |
| PF1, right half | 55 | 40 to 59 |
| Loop and `WSYNC` | 65 | by 76 |

Eleven cycles are spare, and four more are padding before the right PF2.

### A row's last line, and the seam

Every shape's bottom row is blank, so both players are empty when a seam begins.

- **The last body line, Y = 1.** Its own code. After its playfield stores it advances X, reads the next row's thing and looks up that column's packed position byte, which stays in A across the `WSYNC`. No RAM is needed for it.
- **Seam line 1.** Write the byte to `HMP1`, set COLUPF to black, count its low four bits down in a 5-cycle loop and strobe `RESP1`. The strobe lands at cycle 19 plus 5 a count, counts 1 to 9 for the 16 columns.
- **Seam line 2.** Strobe `HMOVE`. The comb it leaves is black on black. Load player 1's shape pointer and colour from the thing's kind. Point player 0 at the digger's shape if this is the digger's row, and at a blank otherwise. Store the first GRP1 value for the row.

### Scrolling by the line

`scroll` is 0 to 13: the body lines of the top row that have scrolled away. The shaft is always 176 lines and always shows twelve rows:

| Row | What shows |
|---|---|
| 0 | Its last 14 less `scroll` body lines. Its thing is placed in vertical blank |
| 1 to 10 | Whole: seam and body |
| 11 | Its seam and its first `scroll` body lines |

The bottom row has its own copy of the body line, which stops when Y reaches the top row's line count. One loop for both would need a byte of RAM and nine cycles in a seam that does not have them. The copy costs 40 bytes of ROM.

The scroll skips the two seam positions, so a row is never cut inside its seam. That means one step in every 14 moves the picture 3 lines and the others move it 1. It can be seen as a small hitch in the spike. Two more entry points into the kernel would remove it, and that is a question for the author once the creep can be played.

### More than one thing in a row

Residents live in one byte per row. Things that move between rows, which are the grub and up to two falling boulders, are swapped into their row's byte before the kernel on their turn and swapped out after it. When a mover shares a row with a resident, they take alternate frames. That is the only flicker in the game, and it lasts while a boulder passes.

## 5. World

One 16-bit LFSR step per new bottom row.

- The row is solid dirt, except that some rows get a pocket of two to four open cells.
- One row in three holds a boulder to begin with. The share rises with depth.
- One row in eight holds a gem. The share falls with depth.
- A thing is never generated in the column directly under the thing in the row above, so a generated boulder always starts supported by dirt.

The generator stops at row 1,000. Every row after that is open and empty.

### The proof

`tools/prove_rows.py` walks all 65,535 generated rows and checks:

- no row has more than one thing,
- every generated boulder sits on dirt,
- the cell below, left or right of any reachable cell can always be entered.

A second tool plays the Python model with random input for a million moves and checks that the digger always has a legal move.

## 6. Game logic

Positions are a row, 0 to 11, and a column, 0 to 15. There is no fixed point anywhere in this game.

| Tick | Every | What happens |
|---|---|---|
| Digger | 6 frames while the stick is held, 10 when digging | One bite or one cell |
| Boulders | 6 frames | Support test for every resident boulder, bottom row first. Fallers move one cell |
| Grub | 24 frames | One cell toward the digger, through open cells only. A little faster than digging down, so it catches a digger who stops |
| Creep | A table by depth | One scanline of scroll. A row in about 81 frames at the top and 41 at the deepest. Decision 54 |

**Cell addressing.** A cell is two playfield bits. One routine turns a row and column into a RAM offset and a two-bit mask, using a 16-byte mask table. PF1 runs left to right from its top bit and PF2 from its bottom bit, and the table hides that.

**Things.** A thing is one byte. The low four bits are the column. The high four bits are the kind.

| Kind | Meaning |
|---|---|
| 0 | Nothing |
| 1 | Boulder |
| 2 to 4 | Boulder wobbling, three stages |
| 5 | Gem |
| 6 | Diamond |
| 7 | Falling boulder |
| 8, 9 | Grub facing left, right |

A 16-entry table gives the shape for each kind and another gives its colour.

**Scroll.** When 16 lines have scrolled, every row moves up one slot, the generator fills the bottom slot, and the digger and the movers lose one from their row numbers. If that takes the digger above row 0, the roof has him. When the digger is below row 6 the view scrolls two lines a frame until he is not.

## 7. RAM map

RAM is the tight resource in this game.

| Group | Bytes | Contents |
|---|---|---|
| Series | 2 | `mark`, `variation` |
| Game | 9 | Frame counter, state, lives, LFSR low and high, depth low and high, gem bonus, creep timer |
| Scroll | 1 | Scanlines scrolled within the row |
| Digger | 4 | Row, column, facing and pose, move timer |
| Dirt | 48 | 12 rows of 4 bytes |
| Row things | 12 | One per row |
| Movers | 9 | One grub and two fallers, 3 bytes each: row and fall distance, thing byte, the resident it displaced |
| Timers | 2 | Boulder tick, grub tick |
| Kernel scratch | 5 | Two shape pointers, and the top row's line count. The spike needed no position byte and no end line |
| Text48 | 14 | Twelve pointer bytes, a line counter and a temporary. The 3 shared temporaries below live inside them |
| Sound | 3 | Effect index, effect timer, pattern step |
| Scratch | 0 | Inside Text48's bytes: they are free in overscan, when the logic runs |
| **Total** | **109** | |
| Stack | 6 | |
| **Free** | **13** | |

This map first had 20 bytes free. It counted 3 bytes for Text48, taking the rest to overlap the kernel's scratch. With the strip at the bottom they cannot: the strip's pointers are made in vertical blank and used after the shaft is drawn, so they are live right through it. Only the logic's temporaries can share them.

A strip at the top would let the kernel's 5 bytes share them too, for 18 free. It needs the four black lines between strip and shaft to place both players again, and the shaft has exactly four to give. It is not built.

If 20 bytes turns out to be too few, the dirt can be packed to two bytes per row, one bit per cell, and doubled to playfield bits by a 16-entry table during a third seam line. That returns 24 bytes and costs one scanline per row and about 50 bytes of ROM.

## 8. ROM budget

| Part | Estimate | With 30 percent |
|---|---|---|
| Frame, reset, switches | 110 | 145 |
| Grid kernel, seams, partial rows | 330 | 430 |
| Text48, font, status | 190 | 250 |
| Cell addressing and mask table | 40 | 50 |
| Digger | 220 | 285 |
| Boulders: support, wobble, fall, land, diamond | 260 | 340 |
| Grub | 150 | 195 |
| Scroll, row shift, generator | 180 | 235 |
| Mover swap and flicker | 70 | 90 |
| Position table, kind tables, six shapes | 132 | 170 |
| States, lives, score, the breakthrough, title, ending, mark | 270 | 350 |
| Sound | 170 | 220 |
| **Total** | **2,122** | **2,760** |
| **Free of 4,096** | **1,974** | **1,336** |

ROM is not the problem here. Cycles and RAM are.

## 9. Sound

| Channel | Use |
|---|---|
| 0 | Dig bite, boulder wobble, boulder landing, shatter, gem, diamond, life lost |
| 1 | A low rumble whose tempo follows the creep speed: a knock each time the rows move up |

The wobble has to be audible. It is the warning that makes the game fair when the boulder is off to one side of where the player is looking.

As built, decision 54: a short hiss for each bite, a scrape for a push, a rattle for each stage of a wobble, a knock when a boulder lands, a longer hiss when it shatters, a clean note twice when a fall makes a diamond, a high note for a gem and the same twice for a diamond, a buzz twice for a life lost and a note twice for the breakthrough.

When he is hit the shaft flashes red behind him and he blinks while the creep waits. Each bite shows him raising the shovel and then with its blade in the dirt.

## 10. Stretch list, in order

1. ~~Push a boulder sideways with fire and the stick, when the cell beyond is open.~~ Built, decision 54.
2. A second grub.
3. Hard rock cells that cannot be dug, drawn as a third shade.
4. A two-frame slide when the digger moves, so cell steps look smooth.
5. A lamp. Rows far below the digger are drawn darker.

## 11. The kernel spike

A test ROM with no game in it. Two weeks at most.

It shows:

- a 16 by 12 dirt grid from RAM with a test pattern that has different left and right halves,
- the digger at a chosen cell,
- one thing per row at chosen columns, including columns 0 and 15,
- scrolling by one scanline per frame with partial top and bottom rows.

It passes when:

- every frame is 262 lines,
- gate 5 shows every playfield and sprite store inside its window on every line,
- a screenshot from a full emulator shows no torn sprite and no stray playfield pixel at any of the 16 columns,
- RAM use matches section 7.

The report from the spike says go or no-go, and if no-go, which of these could not be met.

### The result: go

Built on 2026-11-29 (decision 35). `make`, `make pictures` and `make sweep` in `games/03-undercut`.

| It passes when | Result |
|---|---|
| Every frame is 262 lines | Yes. All 102,371 frames of the full-length gate run |
| Gate 5 shows every playfield and sprite store inside its window on every line | Yes. All 144,752,594 kernel writes, the store on cycle 48 among them |
| A screenshot from a full emulator shows no torn sprite and no stray playfield pixel at any of the 16 columns | Yes, and more than a screenshot. `tools/grid_sweep.py` has Gopher2600 draw random grids and compares all 28,160 pixels of each with what the RAM and the ROM's tables say should be there: every pixel right in 200 grids, which cover every scroll, every column for the digger and for a thing, every row and all 16 kinds. Four kernels broken on purpose each fail it. A second emulator, 6502.ts, draws the same frame with no pixel different in lit or dark |
| RAM use matches section 7 | No: 13 bytes free where the map said 20. The kernel needs a byte less than planned. Text48 needs 14 and can share only 3. Section 7 is corrected |

What the spike changed in this spec: reflect mode in place of repeat mode, a second copy of the body line for the bottom row, a shaft of 176 lines, and the RAM map. What it leaves open: the hitch in the scroll, and a real console, where the store on cycle 48 has not been tried.

The spike's kernel, its set-up and its tables take about 490 bytes, against 430 allowed with margin for the kernel and 170 for the tables and shapes.

## 12. Milestones

| No. | What exists at the end | Gates |
|---|---|---|
| S | The spike | 1 to 6 |
| M1 | The Python model: cells, digging, boulders, diamonds, grub, scroll | author review |
| M2 | Digging and scrolling in the ROM | 1 to 6, 8 |
| M3 | Boulders, wobble, falling, landing, shatter, diamond | 1 to 8 |
| M4 | Grub, lives, score, the breakthrough, states, mark | 1 to 8 |
| M5 | Sound, title, ending, stretch items | 1 to 8 |
| M6 | Release candidate on hardware, manual drafted | 9, 10 |

## 13. Changed from the concept

| Concept said | Spec says | Why |
|---|---|---|
| A mirrored playfield at 3 bytes a row | Different left and right halves at 4 bytes a row | With a mirror, digging on the left digs on the right |
| 16 rows in 48 bytes | 12 rows in 48 bytes | Same RAM, twice the bits per row |
| Boulders flicker past two per band | One thing per row, and flicker only while a boulder passes | A rule the player can learn is better than flicker the player has to forgive |
| Gems and boulders, a mix of two named games | Diamonds made by long falls | It gives the falling physics a reason to be played with, and it is this game's own |
| Scroll only when the player nears the bottom | The view creeps all the time and catches up when the player is low | Descent needs a reason, and a creeping roof costs no sprite |
| No kernel change needed | The hardest kernel in the series | See section 4 |
| A shaft with no end | 1,000 rows, then the floor gives way | The series is one trip, and this cart has to arrive at the Hollow |

## 14. Open questions for the author

1. Is cell-by-cell movement acceptable, or does the digger need to slide?
2. Should a shattered boulder leave anything behind?
3. Is the creeping roof the right pressure, or would a grub that never gives up be better?
4. The mark thresholds in section 2.
5. Is 1,000 rows the right depth? Digging straight down with nothing in the way takes about seven minutes.
