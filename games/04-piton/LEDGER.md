# Piton ledger

ROM and RAM after each milestone's build, as the handoff brief asks. The spec's budget is in `SPEC.md`, sections 7 and 8.

| Date | Milestone | ROM free | RAM used | Stack used | Notes |
|---|---|---|---|---|---|
| 2026-11-27 | M0 | 3,632 of 4,096 | 20 of 128 | 3 of 6 | 74 of the free bytes are the gap that `ALIGN 256` leaves before Text48 and the font, which share one page. Later code can fill it |
| 2026-11-27 | M1 | 2,246 of 4,096 | 79 of 128 | 6 of 8 | Vertical blank keeps 8.1 lines spare, overscan 9.4. The physics in M3 needs room: the rope's arithmetic, about 1,100 cycles, is the first thing to make cheaper. RAM is generous for now: Text48's 14 bytes can overlap the kernel's |
| 2026-11-27 | M2 | no ROM change | | | The physics model, `make model`. Waiting for the author's review: decision 21 |
| 2026-11-28 | M2 answers | no ROM change | | | Decision 22: standing tied on, a 64-pair rope, landing at 4.0, reeling kept. About 100 more bytes for M3 |
| 2026-11-28 | M3 | 577 of 4,096 | 104 of 128 | 8 of 8 | The physics, about 1,700 bytes with its tables, twice the spec's estimate: decision 23. Overscan keeps 6.5 lines spare, vertical blank 3.1. The costliest frame, a piton holding in mid-air, is 1,661 cycles. Gate 8: 72,000 frames identical to the model |
| 2026-11-28 | Walking | 534 of 4,096 | 104 of 128 | 8 of 8 | The author asked for it: a second pose, legs together, taken in turn with the standing one every 4 pixels while walking, from x. 43 bytes, no RAM. Stretch item 1's first half. Vertical blank's tightest frame now keeps 2.1 lines |
| 2026-11-28 | M4 | 314 of 4,096 | 106 of 128 | 8 of 8 | Rooms from the room byte, room changes, gate 7 (all 510 crossings) and its crossings replayed in gate 8. The room build is about 200 bytes and 1,500 cycles, in a frame of its own: decision 24. Overscan keeps 5.5 lines spare, vertical blank 2.1 |
| 2026-11-28 | Shrinking | 380 of 4,096 | 106 of 128 | 8 of 8 | One path for the rope's ball position, the playfield bit worked out, one clamp, a loop for the throw, sprite tops in the table: 66 bytes |
| 2026-11-28 | M5, first half | 48 of 4,096 | 104 of 128 | 8 of 8 | Lives, the clock, relics, the echo's room, the mark, the run's states: decision 25. Overscan keeps 2.8 lines spare, vertical blank 1.9. The hazards and sound do not fit as they stand |

## M0 in detail

| Part | Bytes |
|---|---|
| Cold start and frame macros | 56 |
| M0's main loop: switches, clock, the six characters | 101 |
| `ReadSwitches` | 15 |
| Text48: `T48Prep`, `T48Bcd`, `Text48` | 142 |
| Font | 60 |
| Vectors | 6 |

RAM: `mark`, `variation`, `frameCnt`, two bytes of seconds, `swPrev`, and Text48's 14.

The VBLANK timer had at least 28.9 lines to spare in every frame of the gate run, and overscan at least 29.4. M0 does almost no logic.
| 2026-11-28 | Second shrinking | 270 of 4,096 | 104 of 128 | 8 of 8 | Arithmetic on sizes (no signed multiply), the rope set-up by shifts, a smaller roof walk and head bump, SELECT as a waiting new game: decision 26. Vertical blank keeps 5.8 lines spare, overscan 3.6 |
| 2026-11-28 | M5, second half | 133 of 4,096 | 105 of 128 | 8 of 8 | The falling rock and the drip, 76 bytes with the hazard byte's share; the bat, 48. Overscan keeps 2.9 lines spare. Sound is what is left |
| 2026-11-28 | M6: sound | 8 of 4,064 | 107 of 128 | 8 of 8 | The ping, the rope's creak and seven other sounds in 107 bytes: decision 27. The driver is 14 bytes with no tables. Vertical blank keeps 4.8 lines spare, overscan 2.7. Free is now counted to $FFE0, because gate 1 lets nothing read the 26 bytes from there to the vectors. Every row above counts to the vectors and is 26 too high. The title logo does not fit |
| 2026-11-29 | Decision 28: rules after the author played | 12 of 4,064 | 107 of 128 | 8 of 8 | Any landing is safe, 12 bytes back. The floor throw goes straight up, 2. Fire starts a run, 8, with a buzz for a lost run, 7. The bat's test moved into the rope step, 9 back: with a piton holding in the same frame it had outlasted overscan. Vertical blank keeps 4.8 lines spare, overscan 3.0. The size check is in the Makefile now |
| 2026-11-29 | Decision 29: the throw aimed with the stick | 16 of 4,064 | 107 of 128 | 8 of 8 | Fire alone throws straight up; in the air, left or right with fire throws at 45 degrees that way. 4 bytes back. Vertical blank keeps 4.8 lines spare, overscan 3.0 |
| 2026-11-29 | Decision 30: the cave turns grey when a run is over | 26 of 4,064 | 107 of 128 | 8 of 8 | The game-state byte is exclusive-ored into the cave's background, and the blue is worked out from the line number: the 12-byte table is gone, 10 bytes back. The cave's second line ends one cycle later. Vertical blank keeps 4.8 lines spare, overscan 3.0 |
| 2026-12-01 | Shrinking for the title and the lantern | 177 of 4,064 | 107 of 128 | 8 of 8 | No change in play, sound or picture: the ROM was run beside the old one, frame by frame, on gate 8's players, with every RAM byte but the physics' scratch and every TIA write the same. 151 bytes back: one wrap helper for walking, falling and the rope, 23; the rope's set-up, 19; the 26 bytes of page gaps filled and PosMB falling into PosObject, 29; the roof test taking the pair, 10; the mode dispatch by branches, 6; the room index worked out from the entry side, 11; the other 53 a few at a time, from carries already known, shared tails and the like. Vertical blank keeps 4.8 lines spare, overscan 2.9: the frame that builds a room is 4 cycles slower |
| 2026-12-01 | The family title card | 40 of 4,064 | 108 of 128 | 8 of 8 | Decision 60's card, `shared/title.inc`, 75 bytes; the name PITON in four glyphs after the font with a blank either side, 20; choosing card frames, the name's loop and the branch round the kernel, 39; SELECT starting the count at $80, 3. Card frames: waiting before a run, with the new `cardCnt` (which counts only while waiting) under $80, so the card shows first at power-on and the waiting screen first after SELECT. `RelicHere` moved into Text48's page and `Walk`, `AbsU` and `SinMag` out, so the page stays full. Overscan starts at cycle 36 on a card frame, 37 otherwise. Vertical blank keeps 4.7 lines spare, overscan 2.9 |
| 2026-12-01 | The title card's rolling rainbow | 7 of 4,064 | 108 of 128 | 8 of 8 | The rolling rainbow and the yellow name, without the figures: they wait for another shrinking pass. Decision 61 |
