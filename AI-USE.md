# How generative AI is used in The Deep Six

The Deep Six is made with the help of generative AI models. This page says what they did, what the author did, and how the work is checked, so that anyone can judge the games with the facts in front of them.

## What the author does

The series idea, the story, the six game concepts and the hero are Michael Borck's. He decides what goes into each game and what is cut. He checks the work by its results: he plays every build, tunes how each game feels, looks at every picture and painting before it is approved, and signs off each decision in `docs/decisions.md`. He reads a spec, a prompt or a test only when a result needs it. Nothing goes into a game without his approval. He does not review the code line by line; the automated checks do that job.

## What the AI models do

Working under his direction, generative AI models help with:

- the specs and design documents, drafted from his ideas and revised with him;
- the 6502 assembly code of the cartridges;
- the sound and music data;
- the test tools and the Python models of each game;
- much of the writing in the manuals and on the web pages;
- the paintings on the boxes and the web pages, made with a generative image model on his own computer. He judges each painting by looking at it, and it is made again until he is happy with it.

He reviews, edits and approves all of it.

## The songs

The songs on the games' pages, *Listen to the Hull* for Soundings, *One for Home* for Downclimb, *Dig On Down* for Undercut, *Grey Rock Will Hold* for Piton, *Keep It Lit* for Rail Ghost and *Above the Cloud* for Cloudbase, are not in the cartridges. Generative AI models wrote their words, each from its game's own documents, and made their music and singing. Michael Borck picked each one by ear from three takes. [How the songs were made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## The trailers

The trailers at the top of the front page and the games' pages were made with [Trailerwright](https://github.com/retroverse-studios/trailerwright). The gameplay in them is recorded from the cartridges, played by a program. Generative AI models wrote the narration and made the paintings, the music and the voice. Michael Borck chose the style, watched the first versions of the studio's trailers and asked for changes. [How the trailers are made](https://trailerwright.retroverse.studio/making-trailers.html).

## How the work is checked

He has played the games built so far in Stella, at each stage as they were built. He will test them next on a real Atari 2600, from a Harmony cartridge, an UnoCart and a Wi-Fi cartridge.

AI models make confident mistakes, so no build is trusted on its look or on anyone's word. Programs written for this project check every build, and `make` fails if any check fails. `docs/04-verification-spec.md` describes them in full. In short:

1. The cartridge is exactly 4K and uses only documented 6502 instructions.
2. Every frame is 262 lines, over at least 100,000 frames of random input.
3. Every write to the video chip on every line lands in its allowed cycle window. This is the check that catches tearing.
4. Every generated room, row or track is proved passable, by a search of the whole world.
5. The cartridge is run beside a Python model of the game, frame by frame, and the two must agree exactly. The proofs are made on the model, so this check is what makes them true of the cartridge.
6. Named scenes are rendered in an emulator and compared with pictures a person approved.

Two checks need a person. Before release a game must run on a real console through a flash cart, and the author must play it and sign off on its feel.

These checks prove that a game keeps time, draws cleanly and can be finished. They cannot prove it is fun. That judgement is the author's.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/deep-six/issues) or send a pull request.

## Where to see it

The source, the tools, the specs and the full decision log are public in this repository. Every claim on this page can be checked by building a game and running its gates.

## Why this page exists

Many people in the Atari 2600 community care how a homebrew game was made, and some object to AI help. They should not have to guess. This page and the shorter notes in the README, the manuals and on each game's web page say the same thing.
