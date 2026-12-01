# Downclimb: ledger

Bytes after every build that matters. ROM free is counted to $FFE0: a game has 4,064 bytes (decision 27).

| Date | Build | ROM free | RAM used | Stack | Notes |
|---|---|---|---|---|---|
| 2026-11-29 | M1: the cave kernel | 2,214 of 4,064 | 65 of 128 | 8 of 8 | No game. The cave kernel is 400 bytes in two pages and its footer 92. Its set-up is 188. Tables: the ledges 56, the mask 183, six pictures 127, the climber's two poses 20. Text48 and the font 202. The test's logic is about 360 and will go. 77 bytes lie in three gaps before page boundaries. Vertical blank keeps 24.3 lines spare; overscan 3.5 with a whole room made again at random, which the game will never do. Decision 44 |
| 2026-11-29 | M2 to M4: the cave and the climber | 825 of 4,064 | 90 of 128 | 8 of 8 | The cave's builder and its hashes about 450 bytes, the climber's movement about 520, the cave's tables 73. The mask is 201 bytes. Hung ropes are a list of 12 cells, which gave back 19 bytes of RAM. A screen is made on a black frame: the build keeps 11,725 cycles of that frame's 14,528. Overscan keeps 1,743. Decision 46 |
| 2026-11-29 | M5 and M6: shovel, hazards, clock, sound | 620 of 4,064 | 97 of 128 | 8 of 8 | About 700 bytes of rules. The layout was packed, with one ALIGN where there were four, the cave's numbers out of the kernel's page and Text48's unused helpers left out: 488 bytes back. Overscan keeps 1,421 cycles at the least. Decision 47 |
| 2026-11-30 | The rotten floor | 507 of 4,064 | 99 of 128 | 8 of 8 | 113 bytes: the patch, its stones, and telling it apart from the shaft's hole in four places. Overscan keeps 1,420 cycles at the least. Decision 48 |
| 2026-11-30 | The shovel on the title, the ping on each level up | 482 of 4,064 | 99 of 128 | 8 of 8 | 25 bytes. Decision 49 |
| 2026-12-01 | The family title card | 307 of 4,064 | 99 of 128 | 8 of 8 | 175 bytes: the card 75 (shared/title.inc), DOWNCLIMB's six glyphs 30, the main loop's second way through 47, the collision read moved to a subroutine for both ways 17 (the 13 it left in the footer became padding), SELECT 6. While the game waits the card and the first screen take turns, 128 frames each: the card first at power-on, the first screen first after SELECT (bit 0 of flags). No RAM. The card's overscan starts at cycle 40 of line 232, the strip's at 37. Decision 60 |
| 2026-12-01 | The title card's figure and relic | 202 of 4,064 | 99 of 128 | 8 of 8 | The climber and the shovel on the card, both already in the ROM. Decision 61 |
