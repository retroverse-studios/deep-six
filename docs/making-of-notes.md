# How Deep Six was made: notes and outline

Working notes for a plain-language essay on how the series was designed and built. It is written after Cloudbase is finished, so the story has its ending. Add to the log at the bottom as the work goes on.

## Who it is for, and what it should show

It is for a player or a reader from the 2600 scene who sees six finished cartridges and assumes they were made in one go. It should show these things:

- The games were found by playing them, one change at a time. Ideas were tried, kept, changed and dropped.
- The speed came from not writing 6502 assembly by hand. The design work and the iterating still happened.
- A person played every build and said what felt wrong. Programs checked that the cartridge did what the design said.
- The 4K limit shaped every choice, and that was the point of the project.

## Where it goes

Follow the pattern Last Spur set on 2026-12-14:

- `MAKING-OF.md` at the top of the repo, linked from the README and from the hub page's "Who made this" section.
- A short version in each manual's About page, with a link.
- A PDF only if Michael still wants one when the text is done.
- Link `AI-USE.md`, https://2600.retroverse.studio/, https://worlds.retroverse.studio/ and the book *Design the Game, Direct the AI*.

## Three threads to run through it

1. **The question.** Can six plain 4K cartridges, with no bankswitching, add up to one world and one story? Each cart is small. Together they are a trip down through a cave and up into the sky. This question later led to Cartridge Worlds.
2. **Interesting decisions.** Sid Meier's line that a game is a series of interesting decisions. Use it twice: for the player, who makes choices in each game, and for us, since each turning point below was a real choice between options that both had a case.
3. **Open-world ideas.** A goal, questions the player asks, places to explore, and things that carry from one game to the next. The relics do this: each game ends on the thing the next one needs.

## How the work was done, in plain words

One loop, repeated for every game:

1. Write the spec, then question it in a revision pass.
2. Build the rules as a Python model first, where they are quick to change and test.
3. Prove the generated world can always be finished, as a build check.
4. Build the cartridge to match the model exactly. Gate 8 plays the same inputs on both and compares them every frame.
5. Michael plays it in Stella, in the browser and on a real Atari, and says what feels wrong.
6. Change the model, then the cartridge, and play again.
7. Squeeze bytes when the 4K runs out.

Explain the eight gates once, with what each one is for. Keep it short.

## Turning points to tell

Each one gives what was tried, what went wrong or felt wrong, what was chosen and why. Decision numbers point into `decisions.md`.

| # | Turning point | Decisions |
| --- | --- | --- |
| 1 | The concept met the feasibility review. "Plain 4K" was defined, and the original scaffold was replaced by three kernels. | 5, 6, 11 |
| 2 | Six games become one linked descent, then a trip through the world and out the far side. | 3, 12, 13 |
| 3 | Every generated world must be proved finishable, as a build gate. | 8 |
| 4 | Piton's physics model found problems before any cartridge code was written. | 21, 22 |
| 5 | Michael's first plays changed Piton: any landing is safe, the throw is aimed with the stick. | 28, 29 |
| 6 | Running out of room: the shrinking passes, 48 to 270 bytes free. | 26, 62 |
| 7 | Soundings: rock is solid and costs only time, and a dive can be played by ear. | 40, 42 |
| 8 | Downclimb has to say what it is for. | 49 |
| 9 | Undercut after the first play: pressure, push and stamina. | 54, 55 |
| 10 | The relics tie the games together, and the hero's face is never shown. | 57, 58 |
| 11 | Rail Ghost: the ghost run that taught the track was tried and dropped. One rail, a chasing ghost and a lamp running down took its place. The idea is kept for later. | 63, 69, 71, 74 |
| 12 | Cloudbase: flying was too hard, so it was made easier, and the cloud floors came from Michael's own playtest and became the easy game. | 73, 75 |
| 13 | Cloudbase: gate 8 found five faults in the cartridge that no picture showed. | 77 |
| 14 | The ending. | 18, plus what Cloudbase ends on |

Pick about ten for the essay. The rest can be short lines in a timeline.

## How to tell it

- Do not lead with how few days it took. It reads as bragging and may provoke the scene.
- Lead with design taking longer than the build, the options turned down, and what Michael sent back after playing.
- Use prompt counts and sizes as evidence. Git undercounts the iteration. Claude Code sessions are in `~/.claude/projects/`.
- Leave gaps only Michael can fill as HTML comment TODOs.

## Things worth showing

- A timeline of the 64+ commits from 27 November 2026, with the six games marked.
- Before and after pictures where a design changed, from `tools/scenes/` and old builds.
- One small piece of the model beside the matching cartridge code, to show what "model first" means.
- Bytes free over time for one game, to show the 4K squeeze.

## Honest limits to state once, plainly

- Michael does not read the code line by line. The gates do that job. He checks by playing.
- Some games are still simple. Note what we would deepen next, such as the replay ghost.

## Log: add as the work goes on

- 2026-12-14: Cloudbase M4 done. Gate 8 found five faults: the wing tilting the wrong way, a pixel jump at the right edge, a wisp pattern in the gorge walls, rock above the cloud at the top, a timing slip on the day's last frame. 237 bytes free.
- 2026-12-14: Michael raised that several games feel like "get to the end as fast as you can". Kept for after the series is finished. Worth telling honestly in the essay.
- 2026-12-14: Cloudbase M5. Two first tries were wrong and the checks showed it. Ten eagles stacked in one column showed up in the pictures, where the spec has one. An eagle that followed the wing from band to band caught the reference pilot every time, so the proof failed until each eagle started again from the far side. The narrow-column switch first narrowed the gorge too, and the proof showed its bands could not be climbed. Before any of it, a shrinking pass found 219 bytes lost to padding in front of the kernel.
- 2026-12-14: Cloudbase, the first flights of M5. The theme: the proof's pilot is perfect, and a person is not. Every gate passed, and the author still could not climb. Five things came only from playing, each turned into a change or a plain answer the same day:
  - The birds read as arrows marking rising and sinking air, which "flipped too soon". They had swapped pictures once a second. They now flap every 8 frames.
  - The birds high up were hard to see. Their contrast with the sky was in colour, not brightness. Birds are now near black on a mid-bright sky, checked in greyscale before approval, so colour-blind players can see them too.
  - Where the birds stop, in the blue, there was nothing left to find lift by. The variometer moved ahead of the rest of M6. RAM was full, so it keeps time with the frame counter and has four beep rates, not eight. A 128-byte table gave way to a 41-byte routine to make room.
  - The narrow columns were 27 pixels where the wing climbs. The perfect pilot turns on the exact pixel; a person turns late. They are now 43, as wide as the valley's.
  - Steering felt reversed. Nothing was wrong: the wing takes 8 frames to turn, and its tilt, which shows the lift, looks like a bank into a turn. The author's own way of climbing, brake held and turning back and forth, is the intended one.
  - Turned down on cost: working out a 160-byte placing table (it would take 10 lines of a 4.8-line margin), and showing the wing's heading at all times (a third wing picture needs about 60 bytes of empty space around it).
- 2026-12-14: Cloudbase, a debugging tool built for the author, not the code. The author could not say where they were stuck: not the height, and not the sky's colour. A Stella save state holds the console's RAM, so `tools/where.py` reads it and says the band, the layer, the nearest column and where the lift is. The first state it read showed the cause at once: the next column straddled the screen's edge, and the author's "the updraft feels far right, on the edge" was exact. Columns now bend back before the edge. Worth telling: the player's own words, taken literally, were right.
- 2026-12-14: Cloudbase, the sky cut by a third. The author asked what so many bands were for. The honest answer: nothing on the cartridge forced it. Bands cost no ROM, 251 is the most a byte holds, and the length had been set for the perfect pilot of the checks. The theme again: a test pilot sets the length of a game badly. Shortening it shook out a bug the old sky had hidden, and the blue gained a few birds so that losing the column is no longer final.
- 2026-12-15: Cloudbase, the passing of time. The author asked how a player knows the day is running out. Wisps in the blue, a darker dusk and a tick each second in the last quarter went in, and the ROM is now full: 3 bytes left. The wisps' first picture showed tall white pillars, and measuring it showed an old kernel fault: when the screen's top band showed only its last pair, the band below borrowed its playfield, which had made the gorge and the cloud flicker since M4. No gate looks at that; the picture did. Turned down: clouds drifting sideways, and, for now, a sinking sun.
- 2026-12-31: Soundings, how far the little cart goes. How to play, a QR code to the manual and an ending that hands on to Downclimb all went into the 416 free bytes, leaving 6. The QR code is drawn with the same six-letter routine as the score, a sprite dot wide. The first try drew the same stripes on every page: the page routine kept its place in a register the text routine also uses. A QR reader decoding the emulator's picture was the check that the code was right; a phone still has to try it on a screen. The screens go round on their own, and the author said it reminds them of watching arcade screens change.
- 2026-12-31: Downclimb, the same extras with half the room. The ending and HOW TO PLAY fit, with 1 byte left, after finding about 60 bytes in the game's code: two ladder checks made one, three fall set-ups made one, a jump stub removed, small routines moved into a gap. The QR code did not fit. The first pictures showed noise where the words should be: the page tool had only worked in Soundings because its letters happened to start a page. Then Gopher2600 began giving a blank picture of a screen that had not changed; tracing the CPU line by line in both builds showed the cartridge draws it the same, and the gate now takes its picture lower in the frame.
- 2026-12-31: Undercut, the easy one. The build had always reported 239 bytes free, but that number only counted the end of the ROM. A page after the kernel held 234 bytes of nothing but padding, enough for the letters and the QR code, so Undercut got everything Soundings has. The lesson for the hunt across all six: count every gap, not only the last one.
- 2026-12-31: Cloudbase, the hard one. It had 3 bytes and no text at all, so the title card alone needed about 260. Two clever ideas, storing the lift as shape times strength and working out a placing table, each saved bytes and each broke the timing on the one frame where the glider changes band: there was no time left to trade. The room came from plain tidying, 108 bytes, and two choices only Michael could make: the eagles stop chasing and circle away from the lift, and the height bar goes. 238 bytes free.
- 2026-12-31: Cloudbase, the cuts. The title card fitted, and then the figure, the relic and an ending did not. The author cut dusk, then rough air, and swapped the easy game's floors for wider air, asking each time what the feature added to play. A big-letter ending page like Soundings' was built and cost too much with HOW TO PLAY, so it came out, and the ending became the title card again with new words. That led to the series' rule: every cart opens and ends on the card, and HOW TO PLAY goes. A first squeeze moved the top line of the picture: the card's new hookup reached the kernel 4 cycles late. Gate 6 caught it in six pictures, one row each.
- 2026-12-31: The brand, in all six. The author asked what made the six feel like one series, and chose the title card with a figure and a relic, and an ending that hands on to the next game. HOW TO PLAY came out of the three carts that had it, because the games are simple enough not to need it. The QR code came out of the two that had it, on the author's rule: all six or none, and three had no room. The relic on each card swaps, the author's idea: the title shows the relic handed in, the ending the one handed on. Piton and Rail Ghost had 3 and 5 bytes free and needed 72 and 51. A helper rewrote their code to do the same work in fewer bytes, 86 in Piton and 128 in Rail Ghost, with the models unchanged and gate 8 comparing every frame. Nothing was cut from either game. The lesson for the essay: the first cuts were features the author weighed one by one; the last room came from writing the same game more tightly, and a fresh read found it in code that had been called full.
- 2026-12-31: The last two manuals. Rail Ghost and Cloudbase got their booklets, written from each game's spec, its numbers file and the decisions, with every picture a frame the cartridge drew and gate 6 approved. Writing them found two things the spec still promised that the cartridge does not do: an answered ping at Cloudbase's ending, never built, and a mark that neither game draws. The booklets describe the cartridges as they are, and Cloudbase's spec now says the ping was dropped. All six are now out, each with its manual.
