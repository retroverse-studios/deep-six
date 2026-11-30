# Undercut: ledger

Bytes after every build that matters. ROM free is counted to $FFE0: a game has 4,064 bytes (decision 27).

| Date | Build | ROM free | RAM used | Stack | Notes |
|---|---|---|---|---|---|
| 2026-11-29 | S: the kernel spike | 2,939 of 4,064 | 88 of 128 | 6 of 6 | No game. The Grid kernel is 202 bytes in one page, its footer 38, its set-up 91, its tables and four shapes 139, Text48 and the font 202. A body line ends at cycle 65 of 76. Vertical blank keeps 25.8 lines spare; overscan 8.3 with all twelve rows made again at random, which the game will never do. Decision 35 |

| 2026-11-30 | M2 to M4: the game | 1,538 of 4,064 | 110 of 128 | 12 of 12 | About 1,400 bytes of rules. A new game is made on a black frame and the creep runs in vertical blank. Overscan keeps 575 cycles at the least, vertical blank 916. Decision 53 |
