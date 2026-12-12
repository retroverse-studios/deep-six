# Rail Ghost: handover, 2026-12-12

For whoever picks this up next, person or model. Read this first, then `docs/05-handoff-brief.md`, then decisions 71, 72 and 74 in `docs/decisions.md`, then `SPEC.md`, rewritten on 2026-12-12 to say what the game is now.

## Where things stand

The Deep Six is six plain 4K Atari 2600 games. Soundings, Downclimb, Undercut and Piton are finished. Rail Ghost, game 5, is playable and the author is happy with how it plays. It is committed. Its manual, web page and box are still to make.

Rail Ghost is one side-on track through a mine. Decision 71 made it one track, decision 72 gave it the beam that opens out, the bar and two things on the track at once, and decision 74 gave it ground under the track, three hearts, a ghost that comes back, the title card and the canopy.

- **The player** rides a cart with the hero and the lantern from Piton. Up jumps, down ducks, left and right nudge the cart forward and back in a window of 64 pixels. It rests 32 pixels in, so the ghost can be seen behind it.
- **Hazards:** pits to jump, dips in the roof to duck, low bats to jump, high bats to duck. Dips are rock and always show. Bats show only inside the lamp's light.
- **Two at once.** A pit can be on the track with a dip, a bat or a flame. High bats come in twos and threes later in a run. Hazards crowd closer in each of the line's four stretches.
- **The cave.** Dark grey rock above the tunnel with teeth along the roof that move with the track, and solid ground under the rail with teeth along its underside and a dark cavern below.
- **The lamp** drains over about 21 seconds. Its beam is a cone that opens out from the lamp, getting shorter and going yellow, orange, red as fuel falls. Flames hang at jump height and a jump into one adds a third of a full lamp. Spare wicks relight a dead lamp at once.
- **The ghost** is a pale blue cart behind you, always on the screen, faint when far off. It closes in when the lamp is low and drops back when it is bright.
- **Three hearts**, three small squares on the strip. A crash or the ghost costs one, and the run goes on from where the cart fell. After the ghost, it starts again 128 pixels behind.
- **The run** is 400 segments, shown as a bar along the foot of the screen, ending in daylight. A run that gets there ends with the canopy beside the rail, the relic that starts Cloudbase. Games 1 to 3 are easy, normal and hard.
- **The title** is the family card with RAIL GHOST, the rider and the canopy.

ROM has 5 bytes free of 4,064, and RAM 109 of 128 used plus 8 for the stack. Release needs at least 32 bytes free, so a small shrinking pass is still owed.

## Committed

Everything up to decision 74 is committed. The build before decision 74 is kept outside the repository at `/Volumes/Crucial X9/Projects/retroverse/deep-six-archive/railghost-hearts-2026-12-08/`, decision 71's at `.../railghost-decision71/`, and the three-lane build at decision 70 at `.../railghost-3lane/`. `src/objects.inc` and `src/beam.inc` are made by the build and committed with it.

## Building and checking

From `games/05-rail-ghost/`:

| Command | What it does |
|---|---|
| `make` | Builds `build/railghost.bin` and the SWEEP test build, then runs every gate |
| `make quick` | Gates 1 to 5 over short runs, for use while working |
| `make pictures` | Gate 6: renders the scenes in `tools/scenes.txt` and `tools/scenes-sweep.txt` into `build/scenes/` and compares them with the approved ones. Approve a changed scene with `shared/tools/scenes.py --approve NAME` only after looking at it |
| `make sweep` | Random screens drawn by Gopher2600, compared pixel by pixel with what RAM says |
| `make proof` | Gate 7: proves each game's line can be ridden to daylight ahead of the ghost |
| `make ride`, `make by_ear` | Rides the proof's ways through, and plays by the warning sounds alone |
| `make gate8` | The ROM against the Python model, RAM byte for byte, every frame |
| `make run` | Opens the ROM in Stella |

The numbers the author tunes are all in `src/tune.inc`. The model is `tools/railghost_model.py`. Any change to play must go into both, or gate 8 fails. The object pictures and the beam's tables come from `tools/make_tables.py`, which writes `src/objects.inc` and `src/beam.inc`. Gate 6's scenes for the game come from `tools/make_scenes.py`, which reads the proof's way through game 1. Run it again after `make proof` when a line changes, then look at every picture before approving. `LEDGER.md` records bytes after every build that matters.

## Waiting on the author

Nothing. He played the decision 74 build and said "I think we are here". He has said the games feel a little simple, more a dash to the end than a puzzle, and wants to finish the series first. Come back to that after Cloudbase.

Offered and not agreed: a heartbeat that quickens as the ghost nears, and a game with a new line every run.

## Still to build

- **Room:** find at least 27 bytes, for the 32 a release keeps free.
- **The mark and channel 1's sounds.** The mark's byte is kept but never set, and only channel 0's warnings sound. Both need room past the 32 bytes.
- **M7:** the manual, the hub page and the box. The manual and the page carry the AI paragraph, as the other games' do, and link `AI-USE.md`.
- **Release:** gate 9 on real hardware, gate 10 signed by the author.

Later, outside Rail Ghost: the author's Undercut playthrough, the relic print files' licence (open item 12), and Soundings' title ping light. Cloudbase, game 6, has started: decision 73 and its folder.

## Working with the author

- **Ask him** about anything a player would notice: feel, difficulty, rules, look, sound. Log what he decides in `docs/decisions.md`. The next number is 75.
- **Replies** should be short. Lead with where things stand, ask at most one question, and say when nothing is waiting on him. Explain any gate or rule with its reason, since he does not know every rule's purpose.
- **With any playable build** give the path and the Stella keys: Space starts, F1 picks the game, F2 starts again, held with Fn on a Mac laptop.
- **Writing in docs and replies:** no em dashes; no parentheses or en dashes standing in for dashes; colons only before lists; no "not X but Y" lines; no forced groups of three; plain words.
- **The hero's face is never shown.** The hero wears a yellow suit and a full yellow helmet with a dark visor. The in-game colour is `$1C`.
- **AI disclosure** in manuals and the README: "generative AI models", no vendor named, and that he reviewed, edited and approved the work.
- **Keep his name, email and project out of any request to an outside service.**
- **A push that touches `hub/` publishes the site.** Push only when he asks.
- **These are original games.** Use a genre's mechanics freely, but copy no existing game's name, characters, art, music, levels or look.
