# Piton ledger

ROM and RAM after each milestone's build, as the handoff brief asks. The spec's budget is in `SPEC.md`, sections 7 and 8.

| Date | Milestone | ROM free | RAM used | Stack used | Notes |
|---|---|---|---|---|---|
| 2026-11-27 | M0 | 3,632 of 4,096 | 20 of 128 | 3 of 6 | 74 of the free bytes are the gap that `ALIGN 256` leaves before Text48 and the font, which share one page. Later code can fill it |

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
