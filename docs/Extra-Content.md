# Extra content

What this core adds to the Wolf Unit games, core-wide and game by game.
Every game has extras of its own, and every set that has cheats gets a
Cheats menu. Every extra is started from the OSD and does nothing until you pick
it. Each game's page in this folder has the details: controls, how to enter
the codes, the full lists.

## Contents

- [At a glance](#at-a-glance)
- [Core-wide](#core-wide)
- [Mortal Kombat 3](#mortal-kombat-3)
- [Ultimate Mortal Kombat 3](#ultimate-mortal-kombat-3)
- [WWF WrestleMania](#wwf-wrestlemania)
- [2 On 2 Open Ice Challenge](#2-on-2-open-ice-challenge)
- [NBA Hangtime and NBA Maximum Hangtime](#nba-hangtime-and-nba-maximum-hangtime)
- [Rampage World Tour](#rampage-world-tour)

## At a glance

| Extra | Mortal Kombat 3 | Ultimate Mortal Kombat 3 | WWF WrestleMania | 2 On 2 Open Ice Challenge | NBA Hangtime / Maximum Hangtime | Rampage World Tour |
|---|---|---|---|---|---|---|
| Hidden menu opened from the OSD | EJB Menu | EJB Menu | - | - | Midway Menu | - |
| Kombat Kodes entered for you | 19 | 47 | - | - | - | - |
| Ultimate Kombat Kodes (unlock a fighter) | 1 | 3 | - | - | - | - |
| Finishing Moves entered for you | Yes | Yes | - | - | - | - |
| Move List window | 15 fighters | 23 fighters | - | - | - | - |
| Fixed AI Difficulty (the CPU's difficulty) | Off, 0 to 9 | Off, 0 to 9 | Off, 1 to 10 | Off, 1 to 10 | Off, 1 to 5 | - (the game never reads it) |
| Sound Options (attract sound never lowered) | Yes | Yes | - | Yes | - | - |
| Cheats (MAME's, and on UMK3 four of the core's own, in the Cheats menu) | up to 15 | up to 25 | up to 42 | 9 | up to 38 | 16 |
| Secret Code List | - | - | - | 161 players, 25 codes | up to 40 players, 47 NBA players, 13 codes | - |
| Patched program (always on) | - | Spear Voice Fix | - | - | - | - |

## Core-wide

All seven games share one OSD layout and the video, DIP switch and control
extras below.

| Extra | What it adds | Where |
|---|---|---|
| Same OSD layout | Video Settings, Sound Options (Mortal Kombat 3, Ultimate Mortal Kombat 3 and Open Ice), System Options (the Dip Switches and the Service Menu), Extras (the game's own extras, and Cheats unless the set has none), Pause when OSD is Open, Reset, Reset and close OSD | Main page |
| Video Timing | The board's own 54.7 Hz, or 57 Hz frames for TVs that cannot hold 54.7 Hz. Only blank lines are dropped; games run about 4 % faster at 57 Hz, and the sound board keeps its own clock. It can be changed while a game runs, and a CRT keeps its sync | Video Settings |
| CRT Adjust | H-Size, H-Position and V-Shift for analog CRTs, on a sync centred for a standard 15 kHz screen that never stops: the picture is black while a game loads. HDMI shows the adjusted picture too | Video Settings (Scandoubler Fx off) |
| Dip Switches | MAME's switches as OSD options in alphabetical order, MAME's defaults first, plus Service Credit and Tilt buttons. No switches are stored in the MRAs | System Options |
| Service Menu | Opens the game's operator menu (Service Mode); the Test button does the same | System Options |
| Pause when OSD is Open | The game waits while the OSD is up (On by default); a Pause button works too | Main page, controller |
| Reset and Reset and close OSD | A reset, and a reset that also closes the OSD | Main page |
| Save Settings | The CMOS is kept as NVRAM: settings, audits and high scores survive power-off | OSD |
| Start, Coin, Test, Pause | On every controller, after each game's own buttons | Controller |
| Windows over the game | The Move List and the Secret Code List are drawn over the paused game on its own logo, and left and right on a controller turn the page; four games use them | OSD |
| Merged ROM sets | One zip per game holds every revision and every MRA falls back to it (NBA Maximum Hangtime runs from nbahangt.zip) | ROM folder |
| HBMAME hacks | The Ultimate Mortal Kombat 3 hacks Plus, Juggernauts, Tournament Edition and WaveNet, and Mortal Kombat Trilogy (Arcade Backport, RC1; Build 119), run from HBMAME's merged `umk3.zip` (289.8) in `games/hbmame`; Trilogy's RC2 from the hack's own `mk3trlgy.zip` in `games/hbmame` (Build 123) | ROM folder |
| Sets bigger than 32 MB | Mortal Kombat Trilogy (Arcade Backport) is 44 MB in the core: it uses a 64 MB or 128 MB SDRAM module's second 32 MB. On a 32 MB module the OSD says so and the game does not start. Every other set fits in 32 MB, as before | SDRAM module |

## Mortal Kombat 3

In every revision (2.1, 2.0, 1.0, p4.0): the EJB Menu, 20 Kombat Kodes (19
plus the Ultimate Kombat Kode), a Move List for 15 fighters, the
Auto Finishing Moves, Fixed AI Difficulty, Sound Options and Cheats (15 on rev 2.1,
8 on the older revisions). [Details](Mortal-Kombat-3.md).

| Extra | What it does | Where in the OSD |
|---|---|---|
| Open EJB Menu (Attract Mode) | Enters the developers' test menu code for you in attract mode: extra audits, the full credits (an unfinished "Hello" screen on 1.0 and p4.0), Character Endings, the "Penacho/Miller" Galaga-style game and SMOKE / UN-SMOKE | Extras |
| Kombat Kodes | 19 kodes entered on the VS screen: 12 Fight, 4 Round 1 Winner Battles (Motaro, Shao Kahn, Noob Saibot, Smoke) and 3 Messages, all on the Fight and Messages page. Pick one in a two-player game and the core presses the buttons at the next VS screen. Clear Kombat Kode, on the Kombat Kodes page, drops a kode that is still waiting | Extras, Kombat Kodes |
| Ultimate Kombat Kode | Smoke (10902-22234), entered on the game-over screen; Smoke becomes playable and the game keeps it in its CMOS | Extras, Kombat Kodes |
| Move List | Each fighter's special moves with Shang Tsung's morphs, and their finishing moves with the input and the distance to stand at, over the MK3 logo; the game waits while it is up, and left and right choose the fighter. Shows the revision's own moves (2.x or 1.x) | Extras |
| Auto Finishing Moves | Pick the fighter and a move any time during a fight to set it; at the winner's FINISH HIM, once the loser stands dizzy and the winner at the move's distance (Build 89), the core enters it on the winner's controls, turned to the side the winner faces: Fatalities, Stage Fatality, Friendship, Babality, the Mercy (entered for whoever won; Cyrax has none on MK3 1.x) and Animality, listed in that order. "Clear the set move" drops it | Extras, Auto Finishing Moves |
| Fixed AI Difficulty | Holds the CPU opponent at one of the game's ten levels, 0 (easiest) to 9, from the first fight to the last; Off (the default) is the game's own curve, which gets harder as you win. Set it before you press Start | Extras |
| Sound Options | Attract Sound: Default or Always On. The game turns its attract mode's sound down for good after four trips through its attract screens (about 28 minutes), until a coin goes in; Default is the game's own way (the default), Always On keeps the sound from ever being turned down. Read at reset (the page says "Reset to Apply Changes"); needs the Attract Sound DIP (Dip Switches) On | Sound Options |
| Cheats | MAME's cheats: infinite energy and turbo and Drain all Energy Now! for each player, Infinite Time, Always Play Galaxian, and on rev 2.1 also Hit Anywhere, No Friend/Babality Limits, Animality Needs No Mercy, Smoke on Character Select, Smoke's Flipping Portrait, Bloody Floors and CPU Won't Avoid or Block. Off in the test menus | Extras, Cheats |

## Ultimate Mortal Kombat 3

The most extras of any game, in every revision (1.2, 1.1, 1.0): the EJB
Menu, a voice fix, 50 Kombat Kodes (47 plus the 3 Ultimate Kombat Kodes), a
Move List for 23 fighters, the Auto Finishing Moves, Fixed AI Difficulty, Sound Options
and Cheats (25 on rev 1.2, 18 on rev 1.1 and 1.0). The HBMAME hack Plus runs too:
with the EJB Menu, the Kombat Kodes and 15 more of its own, its own three
Ultimate Kombat Kodes, a Move List of its own for 25 fighters, the Auto Finishing Moves, Fixed AI
Difficulty and Sound Options, and no Cheats. Three more HBMAME hacks run
with the extras their programs kept: Juggernauts v1.0, Tournament Edition
2.0.042 and WaveNet (see
[ROM hacks](Ultimate-Mortal-Kombat-3.md#rom-hacks-hbmame)); from Build 113
the OSD does not show what they lack (Cheats, the Ultimate Kombat Kodes, and
on WaveNet Open EJB Menu), and their Auto Finishing Moves wait for the move's
distance as on the stock sets. Mortal Kombat
Trilogy (Arcade Backport, RC1 and, from Build 117, RC2), a hack built on UMK3
by Steve Gordon, runs with Fixed AI Difficulty, Attract Sound and 19 of UMK3's cheats so far (Build
104), the Spear Voice Fix (Build 108, the voice only) and a Move List of its
own (Build 110, 35 pages over its title screen); it needs a 64 MB or 128 MB
SDRAM module (see
[Mortal Kombat Trilogy](Ultimate-Mortal-Kombat-3.md#mortal-kombat-trilogy-arcade-backport)).
[Details](Ultimate-Mortal-Kombat-3.md).

| Extra | What it does | Where in the OSD |
|---|---|---|
| Open EJB Menu (Attract Mode) | Enters the developers' test menu code for you in attract mode (the OSD notes it as the Hidden Alternate Test Menu): extra audits, the full credits, the "Penacho/Miller" Galaga-style game, the hidden characters on and off and a fatality demonstration | Extras |
| Spear Voice Fix | Always on (Build 112; it was an option, Off by default). Scorpion's "Get over here!" and "Come here!" no longer cut off after "Get ov..." when the spear's blood sounds come (the game's own sound priority does it, the same on the original PCB). The same patched program copy gives the EJB menu back the Character Endings item UMK3 left out, and each ending shows its story before the cast roll | - (not an option) |
| Kombat Kodes | 47 kodes entered on the VS screen: 18 Fight, 4 Round 1 Winner Battles and 9 Messages, all on the Fight and Messages page, and 16 Kombat Zone (the fight's stage) on the Kombat Zone page. Pick one in a two-player game and the core presses the buttons at the next VS screen. Clear Kombat Kode, on the Kombat Kodes page, drops a kode that is still waiting. UMK3 Plus has all of them and 15 more of its own (Life Bars like a boss, three more Kombat Zones, uppercuts, Kolorful, Bloody, Doge and Kritical Kombat and more), and its 444-444 is the original Randper Kombat: they are on the Plus VS Kodes page, one button each, which the Kombat Kodes page links to | Extras, Kombat Kodes, Plus VS Kodes |
| Ultimate Kombat Kodes | Mileena (22264-22264), Ermac (12344-44321) and Classic Sub-Zero (81835-81835), entered on the game-over screen; the game unlocks the fighter and keeps it in its CMOS. UMK3 Plus has its own three: Chameleon (78737-87465), Super Sub-Zero (53555-04552) and Triborg (82796-67984) | Extras, Kombat Kodes |
| Move List | All 23 fighters, the hidden ones too: special moves with Shang Tsung's morphs, and finishing moves with the input and the distance to stand at, over the UMK3 logo; the game waits while it is up, and left and right choose the fighter. UMK3 Plus has a list of its own: 25 fighters | Extras |
| Auto Finishing Moves | Pick the fighter and a move any time during a fight to set it; at the winner's FINISH HIM, once the loser stands dizzy and the winner at the move's distance (Build 89), the core enters it on the winner's controls, turned to the side the winner faces: Fatalities, Stage Fatality (Subway, The Pit 3, Bell Tower, Scorpion's Lair), Friendship, Babality, the Mercy (entered for whoever won) and Animality, listed in that order. "Clear the set move" drops it | Extras, Auto Finishing Moves |
| Fixed AI Difficulty | Holds the CPU opponent at one of the game's ten levels, 0 (easiest) to 9, from the first fight to the last; Off (the default) is the game's own curve, which gets harder as you win. Set it before you press Start | Extras |
| Sound Options | Attract Sound: Default or Always On. The game turns its attract mode's sound down for good after three trips through its attract screens (about 8 minutes), until a coin goes in; Default is the game's own way (the default), Always On keeps the sound from ever being turned down. Read at reset (the page says "Reset to Apply Changes"); needs the Attract Sound DIP (Dip Switches) On | Sound Options |
| Cheats | MAME's cheats: infinite energy and turbo and Drain all Energy Now! for each player, Infinite Time, Infinite Fatality Time, Always Play Galaxian, No Powerbars, No Throwing, No Blocking, Unlimited Run, Fast Uppercut Recovery, and on rev 1.2 also Hit Anywhere, No Friend/Babality Limits, Animality Needs No Mercy, Hiddens on Char Select, Single Opponent Endurance, Always Krispy! Easter Egg and Bloody Floors; and four of the core's own, in every revision: Enable Mileena, Enable Ermac and Enable Classic Sub-Zero (each hidden character unlocked on its own, as the game's own unlock does) and Play as Human Smoke. Off in the test menus. Not on UMK3 Plus, Juggernauts, Tournament Edition or WaveNet: the item is not shown (Build 113 for the last three) | Extras, Cheats |

## WWF WrestleMania

Two extras: Fixed AI Difficulty, in all four sets, and the Cheats menu: 42
entries on rev 1.30 and 40 on rev 1.20 and 1.1. The prototype 2.01 has no
cheats (its Cheats item is not shown). The core-wide extras apply to all
four sets. The Dip Switches also have
the Realtime Clock switch, which should stay at No because the game's
real-time clock is not emulated. The 12-press code in the credits does
nothing in the game, so the core does not offer it.
[Details](WWF-WrestleMania.md).

| Extra | What it does | Where in the OSD |
|---|---|---|
| Fixed AI Difficulty | Gives the game the level you pick, 1 (easiest) to 10, in place of its GAME DIFFICULTY adjustment (Service Mode; 5 by default), wherever the game reads it; Off (the default) leaves the adjustment as the operator set it. The computer's wrestlers still get tougher as you climb the ladder, from the level you pick. Set it before you press Start | Extras |
| Cheats | MAME's cheats: Infinite Energy and Drain All Energy Now! for each player (and for AI1), Instant Recover for each player, Infinite Time, Infinite Select Time, Hyper Speed, Buddy Mode, Instant Combo, No Block, Ring Out Match, Sans Ring, Enable Shadows, Move Names and Drone Meters on, Finish this Round Now!, a palette for each player (8 entries each) and Opponents at Once (1 to 3); Walk Anywhere and Walk Through Opponent on rev 1.30 only. Off in the test menus | Extras, Cheats |

## 2 On 2 Open Ice Challenge

Four extras: the Secret Code List, an Off / On option that shows the game's 161
secret players and 25 codes over the game's logo while the game waits (left
and right on a controller turn the page; the lists come from the program
ROM, the same in rev 1.21 and 1.2A; you still enter the players and codes
yourself), the Cheats menu, 9 cheats in both sets, Sound
Options and Fixed AI Difficulty. The game has no hidden menu.
[Details](2-On-2-Open-Ice-Challenge.md).

| Page (OSD Extras, Secret Code List) | What it lists |
|---|---|
| Secret Players 1-3 | 161 secret players: initials and birthday to enter, and who each one is |
| Tonight's Game | 13 joystick-and-button codes: big, huge, tiny and normal heads for players and goalies, Big Puck, Baby Size Players, Fat Heads, Dark Rink, Top Display Off |
| Face-off | 12 codes for the time before the first face-off: Throwing Off, Super Goalies, Tournament Mode, Computer Assistance Off, Unlimited Turbo, Turbo Checks Off, Speed Up, the four Better codes and Fast Turbo Recovery |

Sound Options (OSD page Sound Options, Attract Sound: Default or Always On): the game turns its attract mode's sound down for good after its attract mode has counted five passes (about 8 minutes), until a coin goes in. Default is the game's own way (the default); Always On keeps the sound from ever being turned down. A change applies at the next reset (the page says "Reset to Apply Changes"), and it needs the Attract Sound DIP (Dip Switches) On.

The Cheats menu (OSD Extras, Cheats) has MAME's Infinite Time and, for each team, Score always 0 or 99 and Set Score 0 or 99 Now!. The cheats are off in the test menus.

Fixed AI Difficulty (OSD Extras, Off or 1 to 10; Off by default): gives the game the level you pick, 1 (easiest) to 10, in place of its COMPUTER DIFFICULTY adjustment (Service Mode; 5 by default), wherever the game reads it. The game plays 10 as 9. Off leaves the adjustment as the operator set it. The game still eases or toughens the computer with the score, as it does at any difficulty. Set it before you press Start.

## NBA Hangtime and NBA Maximum Hangtime

Four extras: the Midway Menu and the Secret Code List, the same
in all ten sets of both games, Fixed AI Difficulty (also in all ten), and the
Cheats menu (38 in the six L
versions, 15 in the four M versions: Hangtime M1.3, M1.2 and M1.1,
Maximum Hangtime M1.0). The lists follow the version of the set (the MRA
tells the core which it is), so some names exist only in Maximum
Hangtime. [Details](NBA-Hangtime.md).

| Extra | What it does | Where in the OSD |
|---|---|---|
| Midway Menu | Closes the OSD and enters the hidden code for you, as Open EJB Menu does in Mortal Kombat 3. Shows the staff statistics pages: dunks, play time, game averages, team picks and the stored initials with their PINs. A button turns the page and the game restarts after the last | Extras |
| Secret Code List, Page 1 | Up to 40 secret players (Midway staff and guests) with their PINs and who each one is, and 13 match-up codes: Tournament Mode, Baby Players, No Music, Goaltending Called, Max Blocking, Quick Hands, Max Power, Max Speed, Hyper Speed, Stealth Turbo, Unlimited Turbo, No Pushing, Fast Passing | Extras, Secret Code List |
| Secret Code List, Page 2 | Up to 47 hidden NBA players and who each one is (all PIN 0000) | Extras, Secret Code List |
| Fixed AI Difficulty | Gives the game the level you pick, 1 (easiest) to 5, in place of its DRONE DIFFICULTY adjustment (Service Mode; 3 by default), where the game reads it; Off (the default) leaves the adjustment as the operator set it. The game reads it when it rates the computer's players for each quarter, so a change shows from the next quarter | Extras |
| Cheats | MAME's cheats: Infinite Quarter Time, Infinite Shot Time, No Shot Time Left Now!, Finish this Quarter Now!, the teams on fire, each team's score always or set to 0 or 150, and on the L versions the Get and Lose "... Now!" cheats (Big Head, Stealth Turbo, Super Rebound and the like; Maximum Speed, Dunks, Height and the other attributes) and Infinite Edit Time. Off in the test menus | Extras, Cheats |

The Secret Code List (Off / On) is drawn over the game's own logo while the
game waits, and left and right on a controller turn the page; you enter the
players and codes yourself. It stays up until you open the OSD and set it Off.

## Rampage World Tour

One extra, the Cheats menu: 16 cheats in both sets (rev 1.3 and 1.1). The
core-wide extras apply to both. The game's secret and hidden levels are
part of normal play, not a menu, so there is nothing else to open from the
OSD. There is no Fixed AI Difficulty: the game never reads its COMPUTER
DIFFICULTY adjustment, so there is nothing to hold. [Details](Rampage-World-Tour.md).

| Extra | What it does | Where in the OSD |
|---|---|---|
| Cheats | MAME's cheats, for each of the three players: Infinite Energy, Infinite Lives, Always be V.E.R.N., Become V.E.R.N. Now! and Game Over Now!; and Finish this Round Now!. Off in the test menus | Extras, Cheats |
