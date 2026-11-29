# Verification spec

The checks every build must pass. They exist because the public failures of AI-written Atari 2600 games have been timing failures, and because "it looked fine in the emulator" is not evidence.

Rule for whoever writes the code: a milestone is done when its gates pass and the output is in the report. Saying it should work does not count.

## 1. What already exists

`stellas-evolution/games/01-stella-was-alone/tools` has four tools to port.

| Tool | What it does | Use here |
|---|---|---|
| `headless.py` | A 6502 with the RIOT timer, the inputs and the audio registers. Counts cycles, sleeps on `WSYNC`, runs a frame at a time, compares two ROMs under the same random input | The base of the cycle, frame and register checks |
| `check_levels.py` | Replays the engine's physics in Python and proves every level can be finished | The model for the world proofs |
| `manual_pictures.py` | Draws the manual's pictures from the ROM's own bytes | Same job here |
| `tune_preview.py` | Renders a tune to WAV | Same job here |

`headless.py` does not model the TIA. It cannot see the picture. That gap is closed two ways: by checking the cycle at which each TIA register is written, and by taking real screenshots from a full emulator.

During this review, a 30-line script on top of `headless.py` measured the original scaffold: 262 lines per frame, GRP1 landing at cycles 38 to 44. That script is the seed of gates 4 and 5. The line count was wrong. The M0 harness measures 261 lines and Gopher2600 260.

## 2. The gates

`make` runs gates 1 to 8 and fails if any fails. Gates 9 and 10 need a person.

### Gate 1. Size

The ROM is exactly 4,096 bytes. The build prints bytes free. No hotspot addresses are read or written. The hotspots are $FFE0 to $FFFB, so code and tables must end by $FFDF and the build counts free bytes to there: a game has 4,064 bytes to use. Piton found this at M6 (decision 27). Make that check in the Makefile, from the symbol file. An `ERR` inside the assembler fires on an early pass, when sizes can still be a few bytes too large, and stops a build that fits (decision 28).

### Gate 2. Opcodes

A pass over the listing finds no opcode outside the allowed set. Version 1 allows the 151 documented ones.

### Gate 3. Memory

Run from the harness trace over a long random-input session.

- No write lands outside `$80` to `$FF`, the TIA write registers, and the RIOT registers.
- The stack never goes below the reserved 6 bytes.
- A cold boot with random RAM reaches the title screen. The reset routine in Stella Was Alone once failed to clear RAM, and only this test found it.

### Gate 4. Frame

Every frame is 262 lines. Checked over at least 100,000 frames of random joystick, fire, SELECT and RESET input, with at least 20 different seeds, and over a scripted walk through every game state, including every change of state.

### Gate 5. Cycles and register timing

- No kernel line runs past 76 cycles.
- Logic in vertical blank and overscan always ends before its timer.
- Each game has a table of which TIA registers its kernel writes and the cycle window each write must land in, taken from section 2 of the engine spec. The harness records the landing cycle of every write on every kernel line and fails on any write outside its window.

This is the gate that catches tearing. It is the one to show a sceptical reviewer.

### Gate 6. Picture

A full emulator renders named moments, and the images are compared with approved ones.

- Each game has a short list of scenes: title, first screen, each object type on screen, the worst case for flicker, the ending.
- A scene is a seed plus an input script, so it can be reproduced.
- When the picture changes on purpose, a person looks at the new image and approves it.

The emulator for this is Gopher2600 in headless mode, with Stella as a second opinion. See section 3.

### Gate 7. World proof

Every generated world is proved passable. Each game's spec says what "passable" means for it.

| Game | What is proved | Size of the search |
|---|---|---|
| Soundings | A channel wide enough for the submarine always exists, and steering can follow it at top speed | 65,535 rows |
| Downclimb | The shovel can be reached and carried out with the ropes available, in all four games | 256 rooms, four shovel positions |
| Undercut | The digger can never be walled in by generated rows | 65,535 rows |
| Piton | Every room can be crossed left to right and right to left from a standing start | 255 rooms, two directions |
| Rail Ghost | From any lane a surviving line always exists | 65,535 segments |
| Cloudbase | Every crossing between columns can be made, every column can be climbed, and every band fills the same from below as from above | 256 bands, four games, both switch settings |

The proof runs a Python model that uses the same integer arithmetic as the ROM. Gate 8 keeps the two honest.

### Gate 8. Model against ROM

For each game the harness plays input scripts on the ROM and on the Python model and compares the game state after every frame. A proof about the model is a proof about the cartridge only while this gate passes.

### Gate 9. Hardware

Before a release candidate is called one.

- A real NTSC console with a 6507, through a flash cart. Harmony, UnoCart and PlusCart all run plain 4K.
- An Atari 2600+ or 7800+. These dump the cart and run it in Stella, so a flash cart's menu will not work there. A burned cartridge or the console's own loader is needed.
- A CRT if one is available, to check for roll and colour.
- The checklist: boots from cold ten times, holds a steady picture, sound on both channels, all switches work, one full run played to the mark.

### Gate 10. Play

The author plays it and signs off on feel. No tool can do this. Numbers such as gravity, swing strength and scroll speed are the author's to tune, and they live in one include file per game so that tuning does not mean reading the kernel.

## 3. Emulators for the picture gate

Rewritten on 2026-11-27 after M0, from what was run.

**Gopher2600** v0.57.2, built from source by `shared/tools/get-gopher2600.sh` into `.tools/gopher2600`, which git ignores. The release download for Apple Silicon is signed ad hoc. Gatekeeper rejects it, and started from a script it waits for approval and never runs. Building needs Go and SDL2, both from Homebrew. The tag is pinned, because the approved pictures belong to one emulator.

Headless mode reads debugger commands from standard input. These work:

| Command | What it does |
|---|---|
| `BREAK FR 200` then `RUN` | Run to the start of frame 200 |
| `STEP FRAME` | One frame |
| `PANEL HOLD SELECT`, `PANEL RELEASE SELECT` | Press and let go of SELECT. RESET works the same way |
| `PANEL SET P0PRO`, `PANEL SET P0AM` | Left difficulty to A (`PRO`) or B (`AM`). `P1` for the right |
| `STICK LEFT FIRE` | Player 0's stick. The first word is the port, then the directions |
| `TV FRAME` | Prints `top: 29, bottom: 242, total: 262`. `total` is the last frame's line count |
| `SCREENSHOT file.png` | The visible part of the frame, scaled |
| `QUIT` | |

Three things to know:

- The headless terminal hands whatever one read of 255 bytes returns to the command parser. When commands are piped in, a line that straddles two reads is cut in half. `scenes.py` sends them through a pseudo-terminal in line mode, which returns one line per read.
- The screenshot is the crop from colour clock 68 to 228 and from `top` to `bottom`, scaled by 6.41 across and 3.27 down. `scenes.py` samples it back to 160 pixels and one row per scanline.
- Gopher2600 numbers scanlines from a different point from this project. In M0 its line 38 is frame line 42 here.

`shared/tools/scenes.py` runs a game's `tools/scenes.txt`, saves the pictures, and compares them with the approved ones in `tools/scenes/`. `make pictures` in a game folder runs it.

`regress` was not tried.

**Stella 7.0** is installed here and has no headless mode. It is the second opinion by eye: `make run`. Stella 8.0's `-rawstream` is still the plan for when it ships.

**Do not use** the Arcade Learning Environment, which exits on ROMs it does not recognise, or any tool built on the 2014 Stella core for timing work. That core predates the current TIA emulation.

### What the harness models, and what it does not

`shared/tools/vcs.py` is the 6507 with the 151 documented opcodes, the 13-bit bus with its mirrors, the RIOT timer and ports, and a beam clock. It does not draw. Gates 3 to 5 come from it. Gate 4 also needs VSYNC on and off to land by cycle 10 of their lines, so that every emulator counts the same frame. M0 found that the original scaffold starts VSYNC later in a line, and there the harness counts 261 lines and Gopher2600 260.

`shared/tools/selftest.py` checks the checkers. It runs all 151 opcodes and compares their cycles with the 6502 data sheet. It builds a test ROM four ways, three of them broken on purpose: a late write, a 263-line frame, and logic that outlasts its timer. Each gate has to catch its fault. It also checks the LFSRs and `PosObject` for every x.

## 4. Order of trust

When two checks disagree, believe them in this order.

1. A real console.
2. Stella.
3. Gopher2600.
4. The Python cycle counter.
5. Reading the source.

## 5. What goes in every report

Whoever writes the code ends each milestone with a short report holding:

- bytes free and RAM bytes used,
- the gate results, pasted from the tool output,
- the list of scenes rendered, with the images,
- anything that failed and was not fixed,
- any spec change, with the decision number that records it.
