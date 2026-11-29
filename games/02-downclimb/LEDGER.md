# Downclimb: ledger

Bytes after every build that matters. ROM free is counted to $FFE0: a game has 4,064 bytes (decision 27).

| Date | Build | ROM free | RAM used | Stack | Notes |
|---|---|---|---|---|---|
| 2026-11-29 | M1: the cave kernel | 2,214 of 4,064 | 65 of 128 | 8 of 8 | No game. The cave kernel is 400 bytes in two pages and its footer 92. Its set-up is 188. Tables: the ledges 56, the mask 183, six pictures 127, the climber's two poses 20. Text48 and the font 202. The test's logic is about 360 and will go. 77 bytes lie in three gaps before page boundaries. Vertical blank keeps 24.3 lines spare; overscan 3.5 with a whole room made again at random, which the game will never do. Decision 44 |
