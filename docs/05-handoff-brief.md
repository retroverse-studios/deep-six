# Handoff brief

For whoever writes the code, person or model. Read it after the engine and verification specs.

## 1. The job

Build six Atari 2600 games, one at a time, each in exactly 4,096 bytes of ROM and 128 bytes of RAM. Start with Piton.

The specs say what to build. They were written before any code and they contain guesses. Section 7 lists the ones we know about.

## 2. Reading order

1. `README.md`
2. `docs/03-engine-spec.md`
3. `docs/04-verification-spec.md`
4. `games/04-piton/SPEC.md`
5. `docs/01-feasibility-review.md`, sections 3 to 5 and 7
6. The tools in `../stellas-evolution/games/01-stella-was-alone/tools`, and that project's `docs/decisions.md` numbers 16, 32, 35, 37, 42 and 43

## 3. Rules

1. **The spec is the contract.** If it is wrong, fix the spec and record why in `docs/decisions.md`. Do not let the code drift from it without saying so.
2. **A milestone is done when its gates pass.** Paste the gate output into the report. "Should work" is not a result.
3. **Model first.** For physics and for generated worlds, write the Python model with the ROM's integer arithmetic, get the author's view on it, then port it.
4. **Cycle numbers in the specs are targets.** The harness decides what is true.
5. **Keep a ledger.** After every build, record bytes free and RAM used. When either is tight, say so before it runs out.
6. **Documented opcodes only**, until a decision says otherwise.
7. **These are original games.** Do not copy the name, characters, graphics, music, level layouts or look of any existing game. Each spec names the games to stay clear of.
8. **Ask the author** about anything the player would notice: feel, difficulty, rules, story, names, sound. Each spec ends with the questions already waiting.
9. **Say how it was made.** Commits carry a `Co-Authored-By` trailer. Manuals and the README use the disclosure wording already in `README.md`: generative AI models, no vendor named, the author's review stated.

## 4. Order of work

| Step | What | Why here |
|---|---|---|
| 0 | `shared/` and the test tools, as Piton's M0 | Everything else stands on them |
| 1 | Piton to release candidate | The pilot. The cleanest gap in the 2600's library and a kernel of moderate risk |
| 2 | Undercut's kernel spike, two weeks at most | The series' biggest claim rests on a kernel nobody has measured. Find out early |
| 3 | Soundings | The first Band game. Piton does not use the Band kernel, so this is where that risk gets met |
| 4 | Cloudbase, then Rail Ghost, then Downclimb | All Band games. Cloudbase takes Soundings' scrolling kernel and adds the second direction |
| 5 | Undercut in full, if its spike passed | The hardest game gets the most mature tools |

The hub and each manual are built alongside the game they belong to.

Two things are on hold under decision 3 and must not be built: any cart reading another cart's result, and the hub reading the emulator's memory.

Each later spec gets one revision pass before its game starts, to fold in what the games before it taught.

## 5. First tasks, in detail

Piton's M0.

1. Create `shared/`, `shared/tools/`, and `games/04-piton/src`, `tools` and `manual`. Model the `Makefile` on Stella Was Alone's, including its check that the ROM is exactly 4,096 bytes.
2. Port `headless.py` into `shared/tools/` as a general machine with no game in it. Add:
   - a count of scanlines per frame, as in `docs/reference/measure_scaffold.py`,
   - a log of every TIA register write with the cycle it lands on,
   - a per-game table of allowed windows and a check against it,
   - random-input runs with a seed.
3. Install Gopher2600 and try the headless commands in section 3 of the verification spec. Rewrite that section with what really works.
4. Write `frame.inc`, `switches.inc`, `rand.inc`, `pos.inc`, `text48.inc` and `font.inc`.
5. Build a ROM that shows a 262-line frame with six digits in the status strip and nothing else. Pass gates 1 to 5.
6. Report.

`docs/reference/scaffold-fixed.asm` is the original scaffold with the label fix that makes it assemble. Use it to read from. Do not build on it.

## 6. Done, for a release candidate

- Gates 1 to 8 pass on the committed source.
- Gate 9 has been run on a real console and on a 2600+, and the checklist is in the report.
- The author has played it and signed gate 10.
- The ROM has at least 32 bytes free, or the report says why not.
- The RAM map and ROM budget in the spec match the build.
- The manual is drafted, with pictures drawn from the ROM.
- The proof tool's output is saved in the repository.
- `docs/decisions.md` records every departure from the spec.

## 7. Known guesses in the specs

| Guess | Where | How to settle it |
|---|---|---|
| Every ROM estimate | All specs | Build and measure |
| The leftmost position a band object can reach | Engine spec 7.1 | Measure in the first Band test ROM |
| Text48's pointers can overlap kernel scratch | All RAM maps | Check which bytes are live during the strip |
| The rope's end meets the climber within a pixel | Piton 11, M1 | Settled in M1: 200 ropes, all within a pixel. `make sweep` |
| The swing neither gains nor loses energy | Piton 6 | The model's energy report |
| A partial bottom row fits in the Grid kernel's line | Undercut 4 | The spike |
| Twenty free bytes of RAM is enough for Undercut | Undercut 7 | The spike, and the packed fallback |
| Gopher2600's headless commands | Verification 3 | Try them |
| Stellerator's data tap and switch calls | Series bible 6 | Try them in a test page |
| No 2600 game has a replay ghost | Rail Ghost 1 | Search before saying so |
| No 2600 game climbs on rising air | Cloudbase 1 | Read AtariAge's release lists, which the search could not open |
| A band can be filled from above or below inside vertical blank | Cloudbase 4 | The first two-way test ROM |
| Turning back and forth through a column you cannot see is fun | Cloudbase 11, M2 | The author's review of the model |
| A shaft of 1,000 rows and a line of 400 segments are the right lengths | Undercut 2, Rail Ghost 2 | Each game's model, with the author |
| The awards story and the forum quotes | Feasibility review 5 | Read the sources |

## 8. Useful to know

- dasm 2.20.17 and Stella 7.0 are installed through Homebrew on the author's machine. dasm's include files are in `/opt/homebrew/Cellar/dasm/2.20.17/machines/atari2600`.
- This folder is on an exFAT drive. macOS scatters `._` files across it. `.gitignore` already excludes them.
- Stella Was Alone is a finished 4K game by the same author with the same tools. When a question comes up about how something was done, the answer is probably in its decision log.
- A public set of Atari 2600 development skills for coding agents exists at `github.com/dionoid/atari2600-dev-skills`. It was not reviewed for this project and its author was not confirmed. Read it with that in mind.
