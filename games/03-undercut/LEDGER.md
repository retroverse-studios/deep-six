# Undercut: ledger

Bytes after every build that matters. ROM free is counted to $FFE0: a game has 4,064 bytes (decision 27).

| Date | Build | ROM free | RAM used | Stack | Notes |
|---|---|---|---|---|---|
| 2026-11-29 | S: the kernel spike | 2,939 of 4,064 | 88 of 128 | 6 of 6 | No game. The Grid kernel is 202 bytes in one page, its footer 38, its set-up 91, its tables and four shapes 139, Text48 and the font 202. A body line ends at cycle 65 of 76. Vertical blank keeps 25.8 lines spare; overscan 8.3 with all twelve rows made again at random, which the game will never do. Decision 35 |

| 2026-11-30 | M2 to M4: the game | 1,538 of 4,064 | 110 of 128 | 12 of 12 | About 1,400 bytes of rules. A new game is made on a black frame and the creep runs in vertical blank. Overscan keeps 575 cycles at the least, vertical blank 916. Decision 53 |
| 2026-11-30 | After the first play | 1,261 of 4,064 | 113 of 128 | 12 of 12 | A faster creep and grub, the push, sound on both channels, the shovel swing, the hit flash, the diamond's shape. Decision 54 |
| 2026-11-30 | Stamina, rock, pick, worms, caverns | 510 of 4,064 | 115 of 128 | 12 of 12 | About 750 bytes of rules. The stamina bar is drawn by the footer. Overscan keeps 266 cycles at the least. Decision 55 |
| 2026-12-01 | The piton at the breakthrough | 474 of 4,064 | 115 of 128 | 12 of 12 | 36 bytes: a hanging pose, the piton as kind 13 in the side of his hole, and the pick glyph moved to the font's page to make room in the kernel's. Decision 57 |
