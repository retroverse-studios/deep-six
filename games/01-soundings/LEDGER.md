# Soundings: ledger

Bytes after every build that matters. ROM free is counted to $FFE0: a game has 4,064 bytes (decision 27).

| Date | Build | ROM free | RAM used | Stack | Notes |
|---|---|---|---|---|---|
| 2026-11-29 | M1: the scrolling Band kernel | 2,464 of 4,064 | 78 of 128 | 6 of 6 | No game. The kernel's timed page is 229 bytes. Tables: walls 96, pillars 8, the submarine's picture by pair 85. Six things' pictures with their blank rows, 76. Text48 and the font 202. Vertical blank keeps 10.6 lines spare, overscan 13.9. Decision 37 |
| 2026-11-29 | The oxygen gauge | 2,449 of 4,064 | 79 of 128 | 6 of 6 | A bar in lines 41 to 45, 32 steps, three colours. One byte of RAM, the oxygen itself: its playfield bytes are the kernel's own, set after it is drawn. Vertical blank keeps 8.4 lines spare, overscan 13.4. Decision 38 |
