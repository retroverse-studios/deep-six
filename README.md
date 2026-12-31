# The Deep Six

Six games for the Atari 2600. Each one is a plain 4K cartridge: 4,096 bytes of ROM, 128 bytes of RAM, no bankswitching, no extra chips. Together they are one trip through the world: down through the sea and the rock, round the centre, and up and out on the far side.

**[The site](https://deep-six.retroverse.studio/)** has the story, and **[Piton](https://deep-six.retroverse.studio/piton/)** can be played there in the browser.

**Status, 2026-12-31:** Soundings, Downclimb, Undercut and Piton are out, each with a manual and a page on the site. Rail Ghost and Cloudbase are early releases, playable on the site, and their manuals are next. All six are plain 4K cartridges with no bankswitching. Every cartridge opens on the series' title card, with the hero and the relic the last game handed on, and a game won ends on the same card with the next game's relic and the words that hand you on, the last game back to the first (decision 87). The author plays the games in Stella. `docs/the-4k-way.md` tells how it all fits in 4K.

## The six

| No. | Title | Where | Which way | What you do | Kernel | Working title |
|---|---|---|---|---|---|---|
| 1 | Soundings | The sea | Down | Take a submarine down a trench you can only see by sonar | Band | Undertow |
| 2 | Downclimb | The shaft | Down, and back up | Climb down 16 levels with a few ropes, find the shovel, climb back out | Band | Long Fall |
| 3 | Undercut | The rock | Down | Dig through dirt that remembers, drop boulders on what follows you | Grid | Undermine |
| 4 | Piton | The Hollow, at the centre | Round | Cross a ring of 255 chambers on a rope, with no jump button | Cave | Tether |
| 5 | Rail Ghost | A mine dug from the far side | Out | Ride a mine cart over three rail lanes by lantern light, next to the ghost of your last run | Band | Rail Ghost |
| 6 | Cloudbase | The far-side sky | Up | Climb 11,900 feet under a canopy on rising air you cannot see | Band | Updraft |

The numbers are the order of the story. The build order is different and starts with Piton. See `docs/05-handoff-brief.md`.

The first plan was six descents, with a skydiving game called Low Pull at the top. The author changed it on 2026-11-27. `docs/decisions.md`, number 12, has the reasons.

## Layout

```
docs/
  00-original-concept.md     the concept document this project started from, unchanged
  01-feasibility-review.md   prior art, names, what a 4K claim can honestly say, audit of the first scaffold
  02-series-bible.md         the story, what links the carts, manuals, the web hub
  03-engine-spec.md          hardware rules, shared library, the three kernels
  04-verification-spec.md    the checks every build must pass
  05-handoff-brief.md        instructions for whoever writes the code
  decisions.md               the decision log
  reference/                 the original scaffold fixed to assemble, the script that measured it,
                             and the retired Low Pull spec
games/
  01-soundings/SPEC.md
  02-downclimb/SPEC.md
  03-undercut/SPEC.md
  04-piton/SPEC.md
  05-rail-ghost/SPEC.md
  06-cloudbase/SPEC.md
```

`shared/` holds the engine library and, in `shared/tools`, the test tools. Each game folder grows `src/`, `tools/`, `manual/`, a `MANUAL.md` and a `Makefile`, the same shape as `stellas-evolution/games/01-stella-was-alone`.

`hub/` is the web site: the series page, a page for each released game with a player that runs the cartridge in the browser, the manuals and the cartridge files. `hub/build.py` makes its manual pages from each game's `MANUAL.md` and copies in the pictures and the ROM. In a game's folder, `make manual` draws the pictures and runs it. `hub/player` is the 6502.ts emulator, built from `hub/player-src` with `npm install && npm run build`. The site is static: serve `hub/` as it is.

## Reading order

1. `docs/01-feasibility-review.md` if you want to know whether this is worth doing.
2. `docs/02-series-bible.md` for what the six games are together.
3. `docs/03-engine-spec.md` and `docs/04-verification-spec.md` before touching any code.
4. The spec of the game you are building.
5. `docs/05-handoff-brief.md` for the order of work and the definition of done.

## Toolchain

- Assembler: dasm 2.20 or later. Version 2.20.17 is installed here through Homebrew.
- Emulator: Stella 7.0 for play and debugging. Gopher2600 v0.57.2 for the picture gate, built from source by `shared/tools/get-gopher2600.sh` because macOS rejects the release download.
- Python 3 for the cycle counter, the world proofs and the manual pictures. These start as ports of the tools in `stellas-evolution/games/01-stella-was-alone/tools`.
- Hardware: a real console through a flash cart, and an Atari 2600+, before any release.

## How this is made

The series idea and the game concepts are Michael Borck's. The specs, the code, the test tools and the paintings are developed with the help of generative AI models, working under his direction. He reviews, edits and approves all of it, and decides what goes into the games. `AI-USE.md` says in full what the models did and how the work is checked.

Programs written for this project check every build. They count the cycles of every scanline, play every screen without a television, and prove that every generated room, row and track can be passed. None of them ships in a cartridge. The source, the tools and the decision log are meant to be public so that anyone can check these claims.

## Licence

Code, tools and cartridge files: MIT, in `LICENSE`. Manuals, story and other written text, and the manuals' pictures: CC BY-NC 4.0, in `LICENSE-DOCS`. Decision 31.
