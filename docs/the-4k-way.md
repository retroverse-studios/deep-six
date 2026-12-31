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
6. **Cloudbase.** With the canopy you climb into the far-side sky on rising air, and on top of the cloud you find a sounding lead, the thing Soundings starts with. So the six make a circle.

Each game ends on the thing the next one needs: the hatch, the shovel, the rope and piton, the lantern, the canopy, the sounding lead. Nothing carries from one cartridge to the next. The relic is on one game's last screen and in its manual, and the next game starts with it. Each game still stands alone.

Every cartridge opens on the same title card: the game's name between two rolling rainbows, and on the top one the hero and the relic the last game handed on. After a game won, the last screen takes turns with the same card, now with the next game's relic and a few words that hand you on: TO THE SHAFT, TO THE DIG, THE HOLLOW, THE RAILS, TO THE SKY, and TO THE DEEP, back to the first. Each manual says what they mean.

![Piton's two cards: the title, with the piton Undercut hands on, and the ending, with the lantern and THE RAILS](the-4k-way/piton-cards.png)

Linking cartridges into one story is also where Cartridge Worlds came from. There the same idea is turned on games that already exist: a world spun across old cartridges, at https://worlds.retroverse.studio/.

## What each cartridge carries

Michael first asked for these on every cartridge, in order of priority:

1. a title card;
2. the ending that hands on to the next game;
3. how to play, on the screen;
4. a QR code that opens the manual on a phone;
5. a few statistics at the end of a game.

Above all of them he put one rule. Everything stays in 4K. An extra that does not fit is left out, and an 8K cartridge is the last resort.

Statistics were dropped first. Nobody could name a number worth the bytes. How to play and the QR code went in where they fitted, and came out again later, for the reasons below. What every cartridge carries now is the brand: the title card with the hero and a relic, and the ending card that hands on.

| Game | Title card's relic | Ending card's relic | Words to the next game | Bytes left |
|---|---|---|---|---|
| Soundings | the sounding lead | the hatch | TO THE SHAFT | 375 |
| Downclimb | the hatch | the shovel | TO THE DIG | 140 |
| Undercut | the shovel | the piton and rope | THE HOLLOW | 188 |
| Piton | the piton and rope | the lantern | THE RAILS | 17 |
| Rail Ghost | the lantern | the canopy | TO THE SKY | 82 |
| Cloudbase | the canopy | the sounding lead | TO THE DEEP | 5 |

## The hard choices

The first three cartridges had room for everything on the list. Soundings and Undercut had how to play, a QR code and an ending page in big letters. Downclimb had all but the QR code. The last three had 3 to 5 bytes free and none of it.

- **Cloudbase's cuts.** Cloudbase needed about 260 bytes for the title card alone. Two clever ways of storing its air saved bytes and broke the timing on the one frame where the glider changes band, so they came out. Then Michael cut features, asking each time what the feature added to play. The height bar went, because the sky and the cloud show the height. The eagles stopped chasing and now circle where the lift is not. Dusk went: it changed no rule, and the daylight bar and the tick already say the day is ending. Rough air went: it was a hidden rule the screen never showed. The easy game's cloud floors became wider air, which fitted where the floors did not.
- **One brand, not a list.** With Cloudbase done, Michael looked at the six together. The games are simple, so how to play added little, and the QR code only made sense if all six had it. Three had no room. His rule: all six or none. So both came out of the carts that had them, and the endings moved from big-letter pages to the title card, which every cart already draws. The card costs far less than a page. That is what gave Piton and Rail Ghost a chance of an ending at all.
- **The relic swap.** The cards were Michael's idea: the title shows the relic a game was handed, and the ending shows the one it hands on. The hero stays the same figure on all twelve cards.

![The circle: Cloudbase's ending, with the sounding lead and TO THE DEEP, and Soundings' title, where the lead is picked up again](the-4k-way/the-circle.png)

## The screens go round

A waiting cartridge shows its screens in turn, every two seconds or so: the title card, then the first screen of the game, round and round. Michael said it reminds him of watching the screens change on an arcade machine. Going round on its own is cheap: a frame counter's top bit picks the screen. It also works for someone who does not know which button to try.

## Twelve cards, one routine

Every card is drawn by one shared routine, the same in all six cartridges. It places the hero and the relic, draws the two rainbows from a sum, with no colour table, and writes six characters of narrow letters between them with the routine that draws each game's score. A game only says where its hero, its relic and its letters are.

For the relic swap the routine learned to take the relic from a pointer, so a game can point it at one relic for the title and another for the ending. Its colour can sit after the relic's rows, or in a byte of memory. The other cartridges build byte for byte as before.

The ending's words are made by a small program, in letters three dots wide, so that a line of up to twelve letters fits in the six characters. The words were picked to fit: TO THE HOLLOW was one letter too long, so Undercut says THE HOLLOW. In Piton, THE RAILS leaves its first character blank, and that blank is also the space after PITON's name, which saved five bytes.

## Finding the room

Soundings had 416 bytes free when the extras began. Downclimb had 202. Undercut's build said 239. Piton had 3, Rail Ghost 5 and Cloudbase 3. Here is where the room came from.

- **Count every gap.** Parts of a 2600 program must start at the top of a 256-byte page, and the bytes before such a start are left empty. The build counted only the space at the very end. Undercut had 234 more empty bytes after its kernel.
- **Fill the gaps with small routines and tables.** A routine of a few bytes fits in the space before a page starts. Rail Ghost's small tables were split three ways to fill three gaps exactly.
- **Make two copies one.** Downclimb checked for a ladder above and a ladder below with two near copies of the same code. It now has one routine that both call. In Piton, two routines that each measured a distance now share one, and five calls that placed five objects became one loop.
- **Run into the next routine.** A routine that ends by calling another can run straight into it instead, which saves the call and the return.
- **Move code within reach.** A short branch reaches 127 bytes. Moving code next to the code that jumps to it lets a 3-byte jump become a 2-byte branch.
- **Write it again, tighter.** Piton and Rail Ghost needed 72 and 51 bytes for their endings. Nothing was cut from either game. A fresh read of code that had been called full found 86 bytes in Piton and 128 in Rail Ghost: values already in a register, flags already set, two loops that could be one. The price was time: Piton's busiest frame now has 117 cycles to spare where it had 183.

None of this changed how a game plays. The checks below run each new cartridge beside the model of its rules, frame by frame.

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

The gates caught real faults in this work. Downclimb's first pages showed noise where the words should be: the page tool had worked in Soundings only because its letters happened to start a page. Cloudbase's card at first reached the game's kernel 4 cycles late, and the picture gate showed the top line moved in six pictures. In Soundings the ending's pointer, set a moment too early, spoiled the first row of the trench. When Undercut's QR page came out, the word under it moved up a line, because its data no longer crossed a page; the gate showed that too, before the page went altogether.

Mistakes may remain. If you find one, please open an issue or send a pull request: https://github.com/retroverse-studios/deep-six/issues

## Who made this

The series idea and the game concepts are Michael Borck's. The specs, the code, the tools and this page were made with the help of generative AI models, working under his direction. The full account is in AI-USE.md: https://github.com/retroverse-studios/deep-six/blob/main/AI-USE.md

Michael is a long-time watcher of the 2600 scene, not an expert. The tricks here stand on the work of the people who wrote the guides, the tools and the emulators the scene shares. More of the studio's 2600 work is at https://2600.retroverse.studio/, and the book *Design the Game, Direct the AI* is at https://michael-borck.github.io/design-the-game-direct-ai/.
