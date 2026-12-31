# The 4K way

The Deep Six is six games for the Atari 2600, and every one of them is a plain 4K cartridge. That means 4,096 bytes for the whole program, its pictures, its sounds and its words, and the console's 128 bytes of memory. There is no bankswitching and no extra chip. It is the size of the first cartridges of 1977 to 1979.

This page gathers the design decisions that made that work: what each cartridge carries beyond the game, how it all fits, and what did not fit. The full record is in the decision log and the making-of notes, in the source on GitHub.

## Six cartridges, one trip

The real game is to play all six in order. Each one stands on its own, and each one ends where the next begins.

1. **Soundings.** A submarine goes down the deepest trench in the sea. At six thousand fathoms the trench ends at a floor, and in the floor there is a hatch.
2. **Downclimb.** Under the hatch is a dry shaft. You climb down to a dig that strangers left, take their shovel and climb back out.
3. **Undercut.** With the shovel you dig your own way down, a thousand rows, until the floor gives way. A piton and a rope are waiting there.
4. **Piton.** On that rope you swing round the Hollow, a ring of 255 chambers round the centre of the world, and find a lantern.
5. **Rail Ghost.** A mine cart takes you out through a mine on the far side, with something behind you, to a canopy at the mine's mouth.
6. **Cloudbase.** With the canopy you climb into the far-side sky on rising air. It is to end on a sounding lead, the thing Soundings starts with, so the six make a circle.

Each game ends on the thing the next one needs: the hatch, the shovel, the rope and piton, the lantern, the canopy, the sounding lead. Nothing carries from one cartridge to the next. The relic is on one game's last screen and in its manual, and the next game starts with it. Each game still stands alone.

On the cartridges that have room, the last screen also takes turns with a few words that hand you on: HATCH OPENS DOWN THE SHAFT, OUT WITH SHOVEL, INTO THE HOLLOW. Each manual says what they mean.

Linking cartridges into one story is also where Cartridge Worlds came from. There the same idea is turned on games that already exist: a world spun across old cartridges, at https://worlds.retroverse.studio/.

## What each cartridge carries

In order of priority, Michael asked for these on every cartridge:

1. a title card;
2. the ending that hands on to the next game;
3. how to play, on the screen;
4. a QR code that opens the manual on a phone;
5. a few statistics at the end of a game.

Above all of them he put one rule. Everything stays in 4K. An extra that does not fit is left out, and an 8K cartridge is the last resort. Most people play these games in an emulator or in the browser, so the QR code is for a phone held beside the screen. The boxes and labels carry it too.

| Game | Title card | Relic at the end | Words to the next game | How to play | QR code | Bytes left |
|---|---|---|---|---|---|---|
| Soundings | yes | the hatch | yes | yes | yes | 6 |
| Downclimb | yes | the shovel | yes | yes | no room | 1 |
| Undercut | yes | the rope and piton | yes | yes | yes | 5 |
| Piton | yes | the lantern | not yet | not yet | not yet | 3 |
| Rail Ghost | yes | the canopy | not yet | not yet | not yet | 5 |
| Cloudbase | not yet | not yet | not yet | not yet | not yet | 3 |

Statistics were dropped everywhere. Nobody could name a number worth the bytes.

![Soundings while it waits, the title card, HOW TO PLAY and the manual's QR code](the-4k-way/soundings-wait.png)

## The screens go round

A waiting cartridge shows its screens in turn, every two seconds or so: the title card, the first screen of the game, HOW TO PLAY, the QR code, the first screen again. Michael said it reminds him of watching the screens change on an arcade machine.

Going round on its own was also the cheaper choice. It needs an 8-byte table of turns and a byte that counts how often the frame counter has wrapped. Choosing a screen with the joystick would need another byte of memory and some more code to notice a fresh press. Going round also works for someone who does not know which button to try, and the QR code holds still while a phone reads it.

## One routine draws every page

HOW TO PLAY, the QR code and the endings are all drawn by one short routine, Page. It reads a list of lines from the end backwards: a top margin, then for each line its height and six letters, then a zero.

Page starts the console's timer as it begins, and the timer ends the page. So the routine never counts the lines it has drawn, and a page can hold any mix of lines that fits on the screen.

Each letter is 5 rows tall, so it takes 5 bytes. A cartridge stores only the letters its pages use, and the words are picked to share them. Downclimb's ending, OUT WITH SHOVEL, needs only three letters that HOW TO PLAY had not used already.

## A QR code drawn by the score

The score at the foot of each screen is six characters, 48 dots across. It is drawn by a routine every game already has, which uses both of the console's sprites, each copied three times, and changes their pictures as the beam crosses the screen.

The QR code is drawn by the same routine. It is the smallest code that holds the address, 25 squares by 25. Each square is one dot wide and two lines tall, so the code is 25 dots across. Four of the six characters hold its columns, and the two at the sides point at a column of zero bytes. Dark squares sit on a light band, with light lines above and below, so a phone sees the quiet margin every QR code needs. The routine needed one change. A caller can now tell it how tall to draw.

The code is made by a program from the address, along with the letters and the words, so it can be checked. A QR reader then decodes it from the emulator's picture before anything is published.

The address is a signpost, deep-six.retroverse.studio/1 for Soundings and /3 for Undercut. The site sends the phone on to the manual. If the manual ever moves, the cartridge does not change.

![Downclimb's two pages, HOW TO PLAY and its ending](the-4k-way/downclimb-pages.png)

## Finding the room

Soundings had 416 bytes free. Its extras took nearly 480. Downclimb had 202. Undercut's build said 239. Here is where the rest came from.

- **Count every gap.** Parts of a 2600 program must start at the top of a 256-byte page, and the bytes before such a start are left empty. The build counted only the space at the very end. Undercut had 234 more empty bytes after its kernel, enough for all its letters and the QR code.
- **Fill the gaps with small routines.** A routine of a few bytes fits in the space before a page starts. Soundings and Downclimb moved several there.
- **Make two copies one.** Downclimb checked for a ladder above and a ladder below with two near copies of the same code. It now has one routine that both call. Three copies of the code that starts a fall became one.
- **Run into the next routine.** Power-on sets a new game waiting. Its two instructions now run straight on into the new game's code, which saves the jump between them. The title card is reached through Page, which saves a branch in the main loop.
- **Move code within reach.** A short branch reaches 127 bytes. Downclimb's jump code moved next to the code that picks the climber's mode, so the 3-byte jump that used to bridge the distance could go.

None of this changed how a game plays. The checks below run the new cartridge beside the old rules, frame by frame.

## Worked out, not stored

The series saved its biggest amounts long before this work, by working things out instead of keeping them.

- **Worlds from numbers.** Soundings' trench is not stored. A short calculation makes each band of it from the one before, as the submarine goes down, so the whole dive of 1,200 rows costs only the code.
- **Two halves for every ledge.** Each half of a Downclimb ledge is one of eight patterns, so 40 bytes give 64 different ledges.
- **Places from the clock.** Piton's bat is drawn where the frame count says it is. It needs no memory at all.
- **Colours from a sum.** Piton's cave blues came from a 12-byte table. They are now worked out from the line being drawn, the same colours for 10 bytes less.
- **Sound with no tables.** In Piton each sound channel has a count that runs down one step a frame, and its low four bits are the volume. A count of 15 is one fading note, and 31 is the same note twice.
- **Memory used twice.** In Downclimb the letters, the climber and the cave's objects share one page. So the score's pointers keep the same high byte all frame, and their low bytes are the cave's scratch while the picture is drawn.
- **Fewer ropes, more memory.** Piton keeps the ropes you hang as a list of 12 places, where the plan had a bit for each of 256 rooms. That gave back 19 bytes of the console's 128.

## How the work is checked

Michael plays the games in Stella. He looks at every new picture, in colour and in greyscale, before it is approved. He checks the work by playing it and by looking at what it shows. He does not review the code line by line; the automated checks do that job.

Every build runs eight gates. They check the size, the timing of every line the television draws, the pictures against the approved ones, that every game can be finished, and that the cartridge's memory matches a model of the game's rules byte for byte, frame after frame.

The gates caught real faults in this work. Downclimb's first pages showed noise where the words should be. The page tool had worked in Soundings only because its letters happened to start a page; it now leaves the addresses to the assembler. Later the emulator behind the picture gate began giving a blank frame of a screen that had not changed. Tracing the processor line by line in the old and new builds showed the same instructions and the same picture, and the gate now takes its picture lower in the frame.

Mistakes may remain. If you find one, please open an issue or send a pull request: https://github.com/retroverse-studios/deep-six/issues

## Who made this

The series idea and the game concepts are Michael Borck's. The specs, the code, the tools and this page were made with the help of generative AI models, working under his direction. The full account is in AI-USE.md: https://github.com/retroverse-studios/deep-six/blob/main/AI-USE.md

Michael is a long-time watcher of the 2600 scene, not an expert. The tricks here stand on the work of the people who wrote the guides, the tools and the emulators the scene shares. More of the studio's 2600 work is at https://2600.retroverse.studio/, and the book *Design the Game, Direct the AI* is at https://michael-borck.github.io/design-the-game-direct-ai/.
