# Undercut

Deep Six No. 3. Working title: Undermine.

Dig downward through dirt that keeps every hole you make. Boulders stay up only while something is under them. Dig that something away and they fall, on whatever is below.

Read `docs/03-engine-spec.md` and `docs/04-verification-spec.md` first.

## 1. Why this one, and what to stay clear of

This is the game with the strongest claim and the highest risk. The 2012 Boulder Dash for the 2600 needed 32K and RAM in the cartridge. Atari's own Dig Dug needed a SuperChip. Programmers on AtariAge said twenty years ago that a small version would fit stock RAM, and nobody appears to have shipped one. Dwarf, from 2022, digs down forever in 4K but has no boulders.

Undercut is not Boulder Dash and must not look like it. No Rockford, no butterflies, no amoeba, no timed caves with an exit door. It is one shaft 1,000 rows deep, a digger, boulders, gems and one kind of grub.

The claim to earn: falling-rock digging in a scrolling world that remembers every hole, in 4,096 bytes and 128 bytes of RAM.

**Before anything else is built, the kernel must pass the spike in section 11.** If it fails, stop and report.

## 2. Play

### Goal

Dig down 1,000 rows and break through. The view creeps upward all the time. If the top of the screen reaches you, the roof has come down.

The dirt ends at row 1,000. Below it there is nothing, and the rows that scroll into view are black. Dig through the last row and the digger falls into the Hollow. That is the ending, and the one place in the game where he falls.

### Controls

| Input | Action |
|---|---|
| Left, right, up, down | Move one cell. If the cell is dirt, dig it first |
| Fire | Nothing in version 1. On the stretch list it pushes a boulder sideways |

Movement is by whole cells, as in the games this one descends from. Digging a cell takes two bites and each bite removes half of it.

### Rules

- The shaft is 16 cells wide between two rock walls. You see about 11 rows of it.
- A cell is dirt or open. Each row can also hold one thing: a boulder, a gem or a diamond.
- A boulder stays put while the cell under it is dirt or holds another thing. Take that away and the boulder wobbles for about a second, then falls.
- A falling boulder drops a cell at a time until it lands on dirt or on another thing. It kills the digger or a grub if it falls into their cell.
- **One thing per row.** A boulder that lands in a row which already holds a thing shatters.
- **Pressure makes diamonds.** A boulder that falls three rows or more and lands in an empty row becomes a diamond.
- Grubs crawl down the tunnels you leave. They cannot dig. Touching one costs a life.
- Nothing pulls the digger down. You can stand in a shaft.

The one-thing-per-row rule comes from the hardware, which has one spare sprite per row. The game is designed around it instead of hiding it. It also guarantees the digger can never be boxed in, because a row can never hold a boulder on both sides of you.

### Scoring and the mark

Depth in rows is the score, shown as four digits. A gem adds 5 rows' worth, a diamond 20, a crushed grub 10.

The mark: one pip at a score of 100, two at 250, three at 500. The fourth is for breaking through, whatever the score. The numbers are for the author to tune.

The game number sets lives to two plus the game number. Left difficulty switch at A makes the creep faster.

## 3. Screen

| Lines | Use |
|---|---|
| 12 | Status strip: four digits of depth, lives as pips |
| 180 | The shaft |

A row is 16 scanlines: 2 seam lines and 14 body lines. A cell is 8 pixels wide. The shaft is 128 pixels wide with a 16-pixel wall each side, drawn by PF0.

The dirt is shaded line by line inside each row, lighter at the top and darker at the bottom, so every row reads as a lit block. Seam lines are black right across, walls included. That gives the shaft a look of laid courses and hides the work the seam does.

## 4. Kernel plan

The Grid kernel. One-line, repeat mode, PF0 solid on both sides.

| Object | Use |
|---|---|
| Player 0 | The digger. Positioned once per frame. Blank in every row but its own |
| Player 1 | The thing in each row. Repositioned in every seam |
| Playfield | The dirt, from 48 bytes of RAM |

Missiles and ball are unused in version 1.

### Body line

X holds the row and Y the line within the row, counting down. `VDELP1` is set, so a GRP1 store late in one line takes effect when GRP0 is stored at the start of the next.

| Step | Lands at cycle | Must land |
|---|---|---|
| PF1, left half | 7 | by 27 |
| COLUPF, this line's shade | 14 | by 22 |
| GRP0, which also releases GRP1 | 22 | by 27, because nothing is drawn left of pixel 16 |
| PF2, left half | 29 | by 37 |
| PF1, right half | 40 | 40 to 53 |
| PF2, right half | 51 | 51 to 64 |
| GRP1 for the next line | 61 | any time before the next GRP0 store |
| Loop and `WSYNC` | about 70 | by 76 |

There are about six cycles to spare. Two of the steps need padding to reach their window. The spike measures all of this.

### Seam lines

Every shape's bottom row is blank, so both sprites are already empty when a seam begins.

- **Last body line of a row.** After the right-half PF2 store there is time to advance X, read the next row's thing, and look up its packed position byte from a 16-entry table. Keep it in one scratch byte.
- **Seam line 1.** Set COLUPF to black. Write the fine shift to `HMP1`, run the delay loop, strobe `RESP1`. The strobe can land as early as cycle 23, which reaches the leftmost cell.
- **Seam line 2.** Strobe `HMOVE`. The comb it leaves is black on black. Load player 1's shape pointer and colour from the thing's kind. Point player 0 at the digger's shape if this is the digger's row, and at a blank otherwise. Store the first GRP1 value for the row.

### Scrolling by the line

The picture scrolls one scanline at a time. The top row and the bottom row are both partly shown, so no row pops in whole. The top row starts with Y part-way down. The bottom row ends early. One way to end it early is to compare Y with an end value on every line in place of the plain count-down, which costs three cycles a line. The spike decides whether that fits or whether the body loop is written out twice.

The scroll offset skips the two seam positions, so a row is never cut inside its seam.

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
| Grub | 10 frames | One cell toward the digger, through open cells only |
| Creep | A table by depth | One scanline of scroll |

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
| Kernel scratch | 6 | Two shape pointers, position byte, end line |
| Text48 | 3 | The pointer bytes that cannot overlap scratch |
| Sound | 3 | Effect index, effect timer, pattern step |
| Scratch | 3 | Shared temporaries |
| **Total** | **102** | |
| Stack | 6 | |
| **Free** | **20** | |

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
| 1 | A low rumble whose tempo follows the creep speed |

The wobble has to be audible. It is the warning that makes the game fair when the boulder is off to one side of where the player is looking.

## 10. Stretch list, in order

1. Push a boulder sideways with fire and the stick, when the cell beyond is open.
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
