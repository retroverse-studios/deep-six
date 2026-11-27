# Feasibility review

**Changed on 2026-11-27, after this review was written.** The author retired Low Pull, added Cloudbase, and reordered the series as a trip through the world. `decisions.md`, number 12, has the reasons. The sections below still discuss Low Pull where they did, as a record. Cloudbase's prior art and name check were added at the end of sections 3, 4 and 6.

Written 2026-11-27, before any code. It answers four questions from the concept document. Do these games already exist on the Atari 2600? Are they different enough? Is plain 4K a worthy limit? Are the names good?

Most of the facts below come from web research done on the same day. AtariAge's forums and store refused direct fetches, so anything sourced from them was read through search extracts. ZeroPage Homebrew and MobyGames could not be reached. Treat a "not found" as "not found in what we could read". Section 8 lists what was not checked.

## 1. Short answers

- **Do they exist already?** Two of the six twists do. A 2013 homebrew already reveals an invisible cave with a sonar ping, in 4K. A 2022 homebrew already digs downward forever, in 4K, without boulders. The other four were not found.
- **Are they different enough?** Yes, after two of them lean on what is new in them. Soundings has to be more than the ping. Low Pull has to be more than a parachute game.
- **Is plain 4K a worthy limit?** Yes. It is the format of Pitfall!, River Raid, Yars' Revenge and Adventure, and it is the one category of homebrew that no coprocessor can help with.
- **Can we say "beyond what people thought possible"?** Not as a blanket claim. Most single techniques here have a 4K precedent. Two claims look defensible, and they are in section 4.
- **Names?** Four of the six working titles collided with existing games. All six now have titles that were clean in what we checked.
- **The climate.** Research reports that the Atari Homebrew Awards were suspended on 23 November 2026 over a flood of AI-made games. Six AI-built games arriving together would be read as more of the same. Section 5 says what follows from that.

## 2. What "plain 4K" means here

A 4,096-byte ROM with no bankswitching hotspots. The console's own 128 bytes of RAM and nothing else. No Supercharger, no SuperChip, no DPC, no ARM. One joystick and the console switches.

Nine classics were checked against the No-Intro database and all nine are 4,096-byte ROMs: Adventure, Yars' Revenge, Pitfall!, River Raid, Demon Attack, Enduro, Seaquest, Keystone Kapers and Frostbite.

Three homebrews often quoted as 4K are not.

- Thrust is 16K. Its author's own 1.0 announcement describes four ROM banks.
- Tower of Rubble is 8K in the AtariAge store.
- Stay Frosty is reported as 12K inside a 64K cart.

Modern 4K work worth knowing before claiming anything:

| Game | Author, year | Why it matters |
|---|---|---|
| Halo 2600 | Ed Fries, 2010 | 64 screens, four zones and a boss in 4K |
| Amoeba Jump | Dionoid, 2018 | Endless vertical platformer with about 50 bytes free |
| Soul of the Beast | Christophersson, 2021 | Parallax side-scroller with bosses in 4K |
| Pac-Man 4K | Dennis Debro, 2008 | An arcade-faithful Pac-Man in the size of the 1982 cart |
| Cave 1K, Splatform | 2004 minigame compo | Whole games in 1K |

So the 4K bar is high, and it has been raised recently by people who are very good at this.

## 3. Prior art, game by game

### Soundings (was Undertow)

| Title | Year | Size | How close |
|---|---|---|---|
| Ping (A Batty Adventure) | 2013 | 4K, batari Basic | The same twist. A bat in an invisible cave, fire sends a ping that reveals walls and creatures. Scrolls sideways. No oxygen |
| CAVERN | 2013 | 4K | Dark cave descent with a lit area and an air meter. Fixed map, no ping |
| Aquaventure | 1983 prototype | 8K | Vertical dive with an air meter. Everything visible |
| Polaris | 1983 | 8K | Submarine in a scrolling channel with mines. Visible |
| Maze Craze | 1980 | 4K | Invisible maze variants that flash the maze briefly |
| Seaquest | 1983 | 4K | Oxygen only, single screen |

The ping is taken. What was not found is the combination: a submarine, an endless generated trench, one resource, ocean zones that change how much you can see, and sound you can steer by. Soundings should be sold on that combination and never on "the first sonar game".

### Undercut (was Undermine)

| Title | Year | Size | How close |
|---|---|---|---|
| Boulder Dash | 2011 or 2012 | 32K with cartridge RAM | The full mechanic. AtariAge says it "requires more than the 128 bytes of RAM built into the console to be feasible" |
| Dig Dug | 1983 | 16K with SuperChip RAM | Persistent tunnels, falling rocks, fixed screen |
| Mr. Do! | 1983 | 8K | Persistent tunnels, falling apples, fixed screen |
| Dwarf | 2022 | 4K | Dig down screen after screen with persistent dirt and lava chasing from above. No boulders |
| Minigun Miner | 2025 | 32K | Endless digging by gun recoil. No boulders |

No plain 4K game was found where rocks fall after you dig out their support. In two mid-2000s AtariAge threads, programmers said a full Boulder Dash needs extra RAM and that a single-screen version at 2 bits per cell, about 80 bytes, "would be doable" without it. Nobody appears to have shipped that version. Undercut is that version, with scrolling.

### Piton (was Tether)

| Title | Year | Size | How close |
|---|---|---|---|
| Spider-Man | 1982 | 4K | Fire a web line and swing up a building. Not a room-based cave, and the swing is not a pendulum |
| Pitfall! | 1982 | 4K | A scripted vine swing and 255 flip screens |
| Roc 'n Rope | 1984 | 8K | A rope gun, then climbing. No swinging |
| Jungle Hunt | 1983 | 8K | Vine to vine by timing. Scripted |

No grapple game with real momentum turned up at any ROM size. This is the cleanest gap of the six, and the reason Piton is the pilot.

### Low Pull (was Terminal Velocity)

| Title | Year | Size | How close |
|---|---|---|---|
| Sky Diver | 1979 | 2K | Ripcord timing and a landing pad on one screen |
| Parachute | 1983 | 4K | Descend several screens under canopy dodging aircraft and birds, land near the centre |
| Drop & Shoot | Nov 2026 | 4K | A parachutist in a scrolling shaft. Its README says a dive was tried and cut |
| Dare Devil | 2018 | unconfirmed | A Parachute homage |

Scrolling descent with dodging exists. Ripcord timing exists. A free-fall phase with a tuck, a pull you choose, and then canopy flight was not found in one game.

### Rail Ghost

Single-lane runners exist in 4K, for example Jump VCS. Keystone Kapers has stacked floors with obstacles. H.E.R.O. and Haunted House have darkness. No mine-cart game, no three-lane runner with junctions, and no game that dims the whole screen as a light runs down was found. No game with a replay ghost was found either, but nobody searched for that specifically, so check it before saying so in public.

### Downclimb (was Long Fall)

| Title | Year | Size | How close |
|---|---|---|---|
| H.E.R.O. | 1984 | 8K | Mine-shaft levels, hand built |
| Pitfall II | 1984 | 8K plus the DPC chip | Vertical caverns |
| Montezuma's Revenge | 1984 | 8K | Flip-screen rooms, ladders, ropes |
| Dwarf | 2022 | 4K | Endless descent by ladder, apparently one way |
| CAVERN | 2013 | 4K | Vertical cave, climbing, no jump button, fixed map |

Every part exists somewhere. A generated world you can travel both ways, with things you place staying where you put them, was not found.

### Games the author remembered, checked later on 2026-11-27

Each row is from one web search. Nobody read the forum threads or played the games.

| What was remembered | What it probably is | What it means here |
|---|---|---|
| An Activision designer's game about jumping along a train | Casey's Gold, Audacity Games, 2025. Dan Kitchen built it out of Keystone Cannonball, his unfinished 1983 Activision game set on a train of eleven cars. Circus Convoy, 2021, from the same company, is also set on a train. Sizes not found | A platform game along the top of a train. Rail Ghost is a three-lane cart runner, so the overlap is the railway setting |
| Games with elevators | Keystone Kapers, 1983, 4K. Elevator Action, an unreleased Atari prototype | Closest to Downclimb. Neither generates its world |
| A newer spy game with a light beam | Spies in the Night, 2015, and its sequel. A spy crosses ground swept by a lighthouse beam | Light as a danger. Rail Ghost and Soundings use light as the thing you run out of |
| Balloon games, up and down | Sky Patrol, an unreleased Imagic prototype: you work the burner and the wind decides where you go. Balloon Trip and Crazy Balloon are homebrews | A balloon you cannot steer was suggested as a swap for Low Pull. Sky Patrol is that game. Dropped |
| Tetris | Edtris 2600, 1994 or 1995, with 2K and 4K versions reported. Chetiry, 2600tris and Rightris came later | Done, and done in 4K. It is also another company's game |
| Bubble Bobble | No 2600 version found. A 7800 port is in progress | Another company's game, and outside the theme |

Three searches for a 2600 game about soaring on rising air found none. The nearest is Ewok Adventure, an unreleased 1983 Parker Brothers prototype in which you fly a hang glider and the stick sets dive and climb. One search for a game about rising through water to the surface found none. This is thin evidence.

### Cloudbase (was Updraft), added 2026-11-27

A second, longer search ran before Cloudbase's spec was written. It found no 2600 game at any size in which an unpowered flyer gains height only from rising air.

| Title | Year | Size | How close |
|---|---|---|---|
| Ewok Adventure | 1983, unreleased | 8K, from the cartridge label | A hang glider. Patches of forest boost your height, and its designer said catching thermals kept you up. The stick still climbs and dives at will |
| Good Luck, Charlie Brown | 1984, unreleased | Not stated | Kite flying on one screen, with a gauge for wind speed and direction |
| Kite! | 2009 | Not stated | Steer a kite by its lines. No wind or height system described |
| Blinky Goes Up | 2013 | 4K | A platform game whose screen only scrolls up |
| Sheep It Up! | Homebrew | 4K | Climb by grabbing straps |
| Spider-Man | 1982 | 4K, from a search extract | Climb a scrolling building |

Climbing in 4K has been done, and so has a glider. A climb that depends on finding lift was not found.

The search read every row above on its own page except Spider-Man's size. It could not open AtariAge's forums or store catalogue, MobyGames, or ZeroPage's video list. It read all 189 entries under itch.io's Atari 2600 tag.

## 4. What each game can honestly claim

| Game | A fair claim | Do not claim |
|---|---|---|
| Undercut | Falling-rock digging with a scrolling world that keeps every hole, in plain 4K and stock RAM. We found no earlier one | "Boulder Dash in 4K". It is a different, smaller game, and the name is licensed |
| Piton | A pendulum you can pump and reel, drawn at any angle, across 255 generated rooms. We found no earlier grapple game with momentum on the 2600 | "First" without "that we could find" |
| Soundings | A blind descent you can play by ear, with five ocean zones | Anything about inventing the ping. Credit Ping |
| Low Pull | Free fall, pull and canopy flight in one cart | That skydiving is new on the console |
| Rail Ghost | Lane-by-lane lighting, and a ghost of your last run stored in 19 bytes | "First replay ghost" until someone has searched |
| Downclimb | A 256-room cave from a 12-byte hash, where your ropes stay put | That vertical caves are new |
| Cloudbase | A climb on lift you cannot see, flown by ear, through a sky that scrolls both ways. We found no earlier 2600 game that climbs on rising air | That gliders or upward scrolling are new. Ewok Adventure has a hang glider and four 4K games climb |

Two claims apply to all six and are easier to defend than any "first".

- **Every generated world is proved passable by machine.** A program walks the whole generator, all 65,535 rows or all 255 rooms, and the build fails if one of them cannot be passed.
- **Every frame of every game is 262 lines, with no register written after the beam has passed it.** A program checks that too, and the source and the tools are public.

The honest one-line pitch is closer to "the versions people said would fit but nobody built, with proof that they work" than to "what nobody thought possible".

## 5. The climate for AI-made homebrew

This section rests on one research pass and could not be re-checked. Read the sources in section 8 before acting on it.

- In 2026 the AtariAge yearly release list began tagging entries "Made With AI".
- A 2026 thread titled "Bit War, a simple 100% AI game" drew a reply from Thomas Jentzsch reporting tearing in later levels and saying the AI "has no idea of scanline timings".
- One GitHub account posted seven Atari 2600 repositories in two days in November 2026.
- On 23 November 2026 the organiser of the Atari Homebrew Awards suspended them, citing developers "releasing multiple games a week with the aid of AI" and some who "would not say whether AI was used".
- Some new releases now advertise "no AI usage" as a feature.

What follows for this project:

1. **One game first, finished properly.** Announce the series when the first cart is done and has run on a real console. Do not announce six.
2. **Say how it was made, first, in the same words everywhere.** The disclosure pattern from Stella's Evolution decision 43 applies unchanged.
3. **Expect the first review to be about timing.** The checks in `04-verification-spec.md` exist because that is where AI-written 2600 games have failed in public.
4. **Publish the tools.** A reader who doubts the claims should be able to run the checks.
5. **Space the releases.** One cart every few months reads as a series. Six in a month reads as a flood.

There is no statement on whether the AtariAge store will sell AI-assisted games. Ask before planning cartridges through them.

## 6. Names

Decided 2026-11-27: the full renamed set.

| Final title | Working title | Why the working title went | Collisions for the final title |
|---|---|---|---|
| Low Pull | Terminal Velocity | A 1995 game re-released in 2023, a 2023 Steam game, and a 1994 skydiving film | None found anywhere. It is skydiving slang for opening late, so the label art must explain it |
| Soundings | Undertow | A 2007 Xbox Live Arcade underwater shooter with the same name and theme | One small browser game on itch.io |
| Downclimb | Long Fall | Clean, but the game is a climb | A PICO-8 jam game called Downclimber |
| Rail Ghost | Rail Ghost | Kept | None found anywhere |
| Undercut | Undermine | UnderMine, 2020, and UnderMine 2, 2025, both mining roguelikes | A motorsport manager on Steam. The word also means a haircut |
| Piton | Tether | Three Steam games called Tether, two of them about swinging | Two itch.io jam games. Also a beer from Saint Lucia |
| Cloudbase | Updraft | A browser game, "Updraft, Online Multiplayer Paragliding Game", has the same name and the same subject. About a dozen small itch.io and Google Play games share it. None is well known and Steam has none | No game has the bare title. Cloudbase Prime is a 2017 PC shooter, and a skydiving logbook app is called Cloudbase |

The author chose Cloudbase on 2026-11-27. The other candidates, checked the same day against Steam and Google Play:

- Cloud Street. None found. It is the soaring term for a line of thermals. It is also one space away from Cloudstreet, Tim Winton's novel.
- Ridge Lift. None found.
- Top Out. An unreleased Steam climbing game and two Google Play games have it.

Series name: **The Deep Six**. A 1982 Tomy Tutor game and an unreleased Steam stealth game share "Deep Six", and so do a Clive Cussler novel and a 1958 film. None is an Atari game or a descent game.

Names held in reserve, all clean in the same check: Blackdamp for the mine game, Overburden for the digging game, Belay for the grapple game, Winze for the shaft game. Ripcord is a strong word for the skydiving game, but Exidy released an arcade skydiving game called Rip Cord in 1979.

Names to avoid: Hadal, Pay Dirt, Rockfall, Strata, Freefall, Sump and Nadir. Each has a same-theme game on Steam, several of them released in 2026.

No trademark search was done.

## 7. Audit of the original scaffold

The concept document ends with a 360-line kernel scaffold. It was assembled with dasm 2.20.17 and run through the cycle-counting 6502 from the Stella's Evolution tools.

| Finding | Detail |
|---|---|
| It does not assemble as written | The local label `.noTap` appears three times. dasm scopes local labels by `SUBROUTINE`, and the file has none. Adding one before each routine fixes it |
| It is bigger than stated | 551 bytes with the vectors. The document says 450 to 500 |
| The frame is right | Corrected on 2026-11-27 by the M0 harness: the frame is 261 lines by the harness and 260 by Gopher2600, not 262. VSYNC starts part of the way through a line, with no WSYNC before it, so the two tools count it from different points. The first measurement summed WSYNC lines and was wrong. `shared/frame.inc` replaces this code |
| Sprite 1 tears | The GRP1 write lands at cycle 38 to 44, which is 46 to 64 pixels into the picture. A sprite left of that is drawn one line late |
| Sprite 0 is marginal | Its GRP0 write lands at cycle 24, two cycles after the picture starts |
| Two sprites is all it can show | There is no way to reuse a sprite lower down the screen. Five of the six games need more than two moving things |
| `CLEAN_START` uses an undocumented opcode | The macro in dasm's current `macro.h` uses `LXA` unless `NO_ILLEGAL_OPCODES` is defined |
| The rest is sound | Both LFSRs, the inverse room step, the wall tables and the joystick read are correct |

Design points in the concept that do not work as written:

1. **Sonar by blanking the playfield.** If the kernel writes zero instead of the wall, the hardware collision latch never sets, and the submarine passes through walls it cannot see. Soundings writes the real wall every time and changes only its colour.
2. **A mirrored playfield for the digging game.** Dig on the left and the same hole opens on the right. Undercut needs a playfield with different left and right halves, which costs four register writes at fixed cycles on every line and changes the RAM sums.
3. **One kernel for six games.** The scaffold suits a symmetric vertical scroller with two sprites. The specs use three kernels instead: Band, Cave and Grid. See `03-engine-spec.md`.
4. **Missing costs.** The ROM estimates leave out a score display, a title, and sound beyond one noise burst. Those are 400 to 600 bytes per game.
5. **One AND for lighting.** It works, in four steps and only if every colour is chosen with that in mind. Rail Ghost's spec gives the palette rule.

Nothing here sinks a concept. Each game's spec has a short section listing what changed from the concept and why.

## 8. Sources and gaps

Cart sizes: [No-Intro DAT](https://raw.githubusercontent.com/libretro/libretro-database/master/metadat/no-intro/Atari%20-%202600.dat), [Kevin Horton's size list](http://kevtris.org/files/sizes.txt).

Prior art: [Ping](https://ludum-dare.foon.uk/games/26/22470), [CAVERN](https://github.com/jeredw/cavern), [Dwarf](https://memelvar.itch.io/dwarf), [Boulder Dash at AtariAge](https://atariage.com/software_page.php?SoftwareLabelID=2789), [Boulder Dash feasibility thread](https://forums.atariage.com/topic/58220-game-idea-boulder-dash-2600/), [Spider-Man](https://en.wikipedia.org/wiki/Spider-Man_(1982_video_game)), [Parachute](https://en.wikipedia.org/wiki/Parachute_(video_game)), [Sky Diver](https://en.wikipedia.org/wiki/Sky_Diver), [Drop & Shoot](https://github.com/rgremill/dropandshoot), [Aquaventure](https://www.atariprotos.com/2600/software/aquaventure/aquaventure.htm), [Halo 2600](https://en.wikipedia.org/wiki/Halo_2600), [Soul of the Beast](https://aeriform.itch.io/beast), [Amoeba Jump](https://forums.atariage.com/topic/280211-amoeba-jump/), [Thrust 1.0 announcement](https://www.biglist.com/lists/stella/archives/200007/msg00055.html).

Checked later on 2026-11-27: [Casey's Gold and Keystone Cannonball](https://www.atariprotos.com/2600/software/cannonball/cannonball.htm), [Audacity Games' first titles](https://www.dankitchengames.com/post/audacity-games-first-titles-announced), [Elevator Action prototype](https://www.atariprotos.com/2600/software/elevator/elevator.htm), [Spies in the Night](https://store.atariage.com/products/spies-in-the-night-atari-2600), [Sky Patrol](https://www.atariprotos.com/2600/software/skypatrol/skypatrol.htm), [Edtris 2600](https://tetris.wiki/Edtris_2600), [Edtris sizes, forum post](https://forums.atariage.com/topic/10758-edtris-vs-tetris2600/), [Chetiry](https://forums.atariage.com/topic/282280-chetiry-2600/), [Bubble Bobble on the 7800](https://indieretronews.com/2024/02/bubble-bobble-looks-great-on-atari-7800.html), [Ewok Adventure](https://www.atariprotos.com/2600/software/ewok/ewok.htm), [Good Luck, Charlie Brown](https://www.atariprotos.com/2600/software/charliebrown/charliebrown.htm), [Kite!](https://gamesdb.launchbox-app.com/games/details/420480-kite), [Blinky Goes Up](https://store.atariage.com/products/blinky-goes-up-atari-2600), [Sheep It Up!](https://drludos.itch.io/sheep-it-up-2600), [the paragliding game called Updraft](https://updraft.theparaglider.com), [Top Out on Steam](https://store.steampowered.com/app/2479560).

Names: [UnderMine](https://en.wikipedia.org/wiki/UnderMine), [Undertow](https://en.wikipedia.org/wiki/Undertow_(video_game)), [Terminal Velocity](https://en.wikipedia.org/wiki/Terminal_Velocity_(video_game)), [Rip Cord](https://arcade-museum.com/Videogame/rip-cord), [Deep Six](https://en.wikipedia.org/wiki/Deep_Six).

Climate: [Time Extension on the awards](https://www.timeextension.com/news/2026/11/i-saw-no-path-forward-atari-homebrew-awards-cancelled-following-flood-of-ai-made-games), [Kotaku on the awards](https://kotaku.com/atari-homebrew-awards-canceled-over-torrent-of-ai-games-i-saw-no-path-forward-2001000096), [Bit War thread](https://forums.atariage.com/topic/390298-bit-war-a-simple-100-ai-game/), [2026 release list](https://forums.atariage.com/topic/387079-atari-2600-homebrew-games-releasedcompletedwip-in-2026/).

Not checked:

- AtariAge forum threads at first hand. Every quote from them is from a search extract.
- The 2025 and 2026 AtariAge release lists in full, and ZeroPage Homebrew's coverage.
- Whether any 2600 game has a replay ghost.
- AtariAge's yearly homebrew lists for 2020 to 2026, for Cloudbase. They were seen only as search extracts.
- Trademarks.
- The awards story. It is cited from two news sites and was not re-read by a second pass.
