# Soundings: ledger

Bytes after every build that matters. ROM free is counted to $FFE0: a game has 4,064 bytes (decision 27).

| Date | Build | ROM free | RAM used | Stack | Notes |
|---|---|---|---|---|---|
| 2026-11-29 | M1: the scrolling Band kernel | 2,464 of 4,064 | 78 of 128 | 6 of 6 | No game. The kernel's timed page is 229 bytes. Tables: walls 96, pillars 8, the submarine's picture by pair 85. Six things' pictures with their blank rows, 76. Text48 and the font 202. Vertical blank keeps 10.6 lines spare, overscan 13.9. Decision 37 |
| 2026-11-29 | The oxygen gauge | 2,449 of 4,064 | 79 of 128 | 6 of 6 | A bar in lines 41 to 45, 32 steps, three colours. One byte of RAM, the oxygen itself: its playfield bytes are the kernel's own, set after it is drawn. Vertical blank keeps 8.4 lines spare, overscan 13.4. Decision 38 |
| 2026-11-29 | The dive: M2 and most of M4 | 1,588 of 4,064 | 92 of 128 | 6 of 6 | The generator, collisions from the TIA's latches, oxygen, the five things, depth, spare tanks, the mark, fire to start: 735 bytes of rules and tables. Vertical blank keeps 11.7 lines spare; overscan 3.8 at the least, on a frame that moves the slots and makes a band. Decision 39 |
| 2026-11-29 | Solid rock | 1,446 of 4,064 | 92 of 128 | 8 of 8 | The box test and its two tables, 142 bytes. A new band is made the frame after the slots move, which needs a fourth call: the stack is 8. Overscan keeps 408 cycles at the least. Decision 40 |
| 2026-11-29 | M3: the ping and the dark | 1,118 of 4,064 | 110 of 128 | 8 of 8 | Light a byte a row, made in vertical blank: 16 bytes of RAM, and one each for the ping and the next thing's colour. 10 bytes of RAM are free. Vertical blank keeps 134 cycles at the least after the band places were moved to tables. Decision 41 |
