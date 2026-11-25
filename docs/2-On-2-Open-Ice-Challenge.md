# 2 On 2 Open Ice Challenge

[Back to the main README](../README.md)

<img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NHL_Open_Ice.png" width="400"> <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NHL_Open_Ice_2.png" width="400">

MRA sets: openice (rev 1.21), with rev 1.2A in `_alternatives`.

## Contents

- [Extra content](#extra-content)
- [OSD](#osd)
- [Controls](#controls)
- [Cheats](#cheats)
- [Secret Code List](#secret-code-list)
- [Sound Options](#sound-options)
- [Fixed AI Difficulty](#fixed-ai-difficulty)
- [Notes](#notes)

<!-- extra-content: this section is copied from Extra-Content.md by tools/extra_content.py -->

## Extra content

Four extras: the Secret Code List, an Off / On option that shows the game's 161
secret players and 25 codes over the game's logo while the game waits (left
and right on a controller turn the page; the lists come from the program
ROM, the same in rev 1.21 and 1.2A; you still enter the players and codes
yourself), the Cheats menu, 9 cheats in both sets, Sound
Options and Fixed AI Difficulty. The game has no hidden menu.

| Page (OSD Extras, Secret Code List) | What it lists |
|---|---|
| Secret Players 1-3 | 161 secret players: initials and birthday to enter, and who each one is |
| Tonight's Game | 13 joystick-and-button codes: big, huge, tiny and normal heads for players and goalies, Big Puck, Baby Size Players, Fat Heads, Dark Rink, Top Display Off |
| Face-off | 12 codes for the time before the first face-off: Throwing Off, Super Goalies, Tournament Mode, Computer Assistance Off, Unlimited Turbo, Turbo Checks Off, Speed Up, the four Better codes and Fast Turbo Recovery |

Sound Options (OSD page Sound Options, Attract Sound: Default or Always On): the game turns its attract mode's sound down for good after its attract mode has counted five passes (about 8 minutes), until a coin goes in. Default is the game's own way (the default); Always On keeps the sound from ever being turned down. A change applies at the next reset (the page says "Reset to Apply Changes"), and it needs the Attract Sound DIP (Dip Switches) On.

The Cheats menu (OSD Extras, Cheats) has MAME's Infinite Time and, for each team, Score always 0 or 99 and Set Score 0 or 99 Now!. The cheats are off in the test menus.

Fixed AI Difficulty (OSD Extras, Off or 1 to 10; Off by default): gives the game the level you pick, 1 (easiest) to 10, in place of its COMPUTER DIFFICULTY adjustment (Service Mode; 5 by default), wherever the game reads it. The game plays 10 as 9. Off leaves the adjustment as the operator set it. The game still eases or toughens the computer with the score, as it does at any difficulty. Set it before you press Start.

The core-wide extras every game gets, and the other games' extras:
[Extra content](Extra-Content.md).

<!-- /extra-content -->

## OSD

The main page, in order: Video Settings; Sound Options (Attract Sound,
below); System Options (Dip Switches: Attract Sound, Bill Validator,
Cabinet, Coinage, Coinage Source, Counters, Head Size, Service Credit, Test
Switch, Tilt; then Service Menu); Extras (Cheats (below), Fixed AI
Difficulty (below), Secret Code List (below)); Pause when OSD is Open; Reset and
Reset and close OSD. The Dip Switches start at MAME's settings (Powerup Test, not on the page,
stays Off). With Coinage Source at CMOS (the default) the game takes its
coinage from its own adjustments, not from the Coinage switch.

## Controls

Turbo, Shoot / Block, Pass / Steal; up to four players.

## Cheats

The Cheats item in the OSD (under Extras) lists the cheats of the set; switch on as many as you like. A cheat of kind On works for as long as it is on; a cheat of kind Once acts one time, when you switch it on, and switching it off and on again repeats it. The cheats come from the MAME cheat collection ([credits](../README.md#cheat-credits)). They are off while a test menu is selected (Service Mode, the Test button or the Test Switch DIP) and come back when it is left. The core takes up to 16 cheat units and 4 one-shot writes at once (a cheat is one or 2 units), so with many cheats on at the same time the last ones are ignored.

| Menu name | MAME cheat | Kind | Not in |
|---|---|---|---|
| Infinite Time | same | On | - |
| Team 1 Score always 0 | same | On | - |
| Team 1 Score always 99 | same | On | - |
| Team 1 Set Score 0 Now! | Team 1 Set score = 0 Now! | Once | - |
| Team 1 Set Score 99 Now! | Team 1 Set score = 99 Now! | Once | - |
| Team 2 Score always 0 | Team 2 Score always = 0 | On | - |
| Team 2 Score always 99 | Team 2 Score always = 99 | On | - |
| Team 2 Set Score 0 Now! | Team 2 Set score = 0 Now! | Once | - |
| Team 2 Set Score 99 Now! | Team 2 Set score = 99 Now! | Once | - |

Both sets have all 9. They change RAM values only: the game's own values are substituted while a cheat is on, or written once by the Set Score Now! cheats. Infinite Time keeps two bytes of the game's time at 10. A team's Score always 0, Score always 99 and Set Score cheats write the same byte: use one at a time. All 9 switched on at once need 6 read units and 4 one-shot writes, which the core takes. The MAME file (one file for both sets, whose programs use its addresses) has 6 more cheats that are not offered: Select Score Now! for each team (a score from 0 to 99, 100 entries each) and Select Special Character for each of the four players (192 players each; the file warns that goalies have graphics glitches and crash the game). Every cheat was run in MAME's own cheat engine on both sets and the core's cheat logic was run in a simulator with other games' cheats; none has been played on hardware yet.

## Secret Code List

The game hides 161 secret players behind initials and a birthday, and has
codes entered with the joystick and buttons before a game. OSD Extras, "Secret
Code List" (Off or On) shows them over the game's logo, and the game waits
while the list is up. Left and right on either player's controller turn the
page:

- Secret Players 1-3: the secret players, with who each one is
- Tonight's Game: the codes for the "Tonight's Game" screen
- Face-off: the codes for the time before the first face-off

The list stays up with the OSD closed: open the OSD and set the option back
to Off to play on. The lists are the ones in the program ROM (the same in
both revisions); you enter the codes yourself.

### Secret players

After Start, answer YES to "Enter initials for record keeping?", then pick
the three initials (`_` is SP, the space), the birth month and the day.
The player joins your team.

| Initials | Birthday | Player | Initials | Birthday | Player |
|---|---|---|---|---|---|
| A_M | Feb 18 | Alexander Mogilny | JWH | Sep 20 | Jon Hey |
| A_Z | Oct 1 | Alexei Zhamnov | K_M | Feb 8 | Kirk Muller |
| AJT | Oct 23 | Art Tianis | KJH | Sep 9 | Kevin Hatcher |
| AL_ | Aug 31 | Al Lasko | KMS | Apr 15 | Kevin Stevens |
| AL_ | Nov 23 | Andy Lycke | KMT | Mar 28 | Keith Tkachuk |
| ALD | Feb 7 | Alexandre Daigle | L_R | Feb 17 | Luc Robitaille |
| ARM | Jul 19 | Tony Metke | LM_ | Apr 18 | Luis Mangubat |
| ARO | Aug 27 | Adam Oates | M_L | Oct 5 | Mario Lemieux |
| AWC | Jul 23 | Andrew Cassels | M_S | Feb 13 | Mats Sundin |
| B_B | Jan 21 | Brian Bradley | MAC | Jul 7 | Mary Ann Rohn |
| B_H | Aug 9 | Brett Hull | MAM | Aug 7 | Martin Martinez |
| BAR | Dec 5 | Ted Barber | MBR | May 5 | Mikael Renberg |
| BFC | Dec 18 | Bob Corkum | MDM | Jan 18 | Mark Messier |
| BFS | Jan 23 | Brendan Shanahan | MDP | Jan 13 | Mark Penacho |
| BIN | Feb 24 | Bernie Nicholls | ME_ | May 12 | Chris Bobrowski |
| BJL | Mar 3 | Brian Leetch | MJC | Jun 6 | Matt Cooney |
| BMF | May 9 | Bridgitte Fedesna | MJD | Aug 19 | Matt Davis |
| BRE | Apr 20 | Brian Eddy | MJL | Feb 28 | Mike Lynch |
| C_J | Sep 26 | Craig Janney | MJT | Mar 22 | Mark Turmell |
| CCP | Nov 15 | Carlos Pesina | MJW | Jan 9 | Mike Waldron |
| CET | Nov 28 | Josh Tsui | ML_ | May 25 | Mark Loffredo |
| CKC | Jan 25 | Chris Chelios | MLR | Feb 1 | Mark Recchi |
| CLW | Jul 9 | Christa Woss | MTM | Jun 7 | Mike Modano |
| CMM | Jul 2 | Cary Mednick | MVB | Apr 18 | Matt Booty |
| CMN | Jun 6 | Cam Neely | MXV | Oct 14 | Mike Vinikour |
| CPL | Jul 16 | Claude Lemieux | NIK | Nov 17 | Nik Ehrlich |
| D_C | Feb 8 | Dino Ciccarelli | O_N | Sep 22 | Owen Nolan |
| D_H | Apr 4 | Dale Hawerchuk | OEG | Nov 5 | Eugene Geer |
| D_K | Feb 11 | Derek King | OTT | Jan 11 | Mike Ossian |
| D_S | Feb 4 | Denis Savard | P_B | Feb 7 | Peter Bondra |
| DDW | Jan 21 | Doug Weight | P_K | Dec 23 | Petr Klima |
| DGB | Jun 18 | Doug Bodger | P_N | Dec 9 | Petr Nedved |
| DJA | Sep 29 | Dave Andreychuk | P_T | Aug 29 | Pierre Turgeon |
| DJP | Jan 17 | Derek Plante | PDC | Jun 1 | Paul Coffey |
| DJT | Jun 4 | Dan Thompson | PFH | Mar 9 | Phil Housley |
| DJT | Oct 20 | Jim Tianis | PGC | Apr 11 | Pat Cox |
| DLM | Aug 6 | Dave Michicich | PGD | Dec 17 | Paul Dussault |
| DOZ | Dec 31 | Bill Dabelstein | PJF | Dec 23 | Pat Foley |
| DRG | Dec 11 | Dave Gagner | PML | Feb 22 | Pat LaFontaine |
| DRG | Jun 25 | Doug Gilmour | PTK | Oct 16 | Paul Kariya |
| E_D | Jun 14 | Eric Desjardins | PVB | Mar 31 | Pavel Bure |
| EBL | Feb 28 | Eric Lindros | R_B | Jan 9 | Radek Bonk |
| EF_ | Jun 10 | Eddie Ferrier | R_H | Apr 12 | Roman Hamrlik |
| EJB | Feb 22 | Ed Boon | R_T | Apr 9 | Rick Tocchet |
| EJK | Apr 10 | Ed Keenan | REM | Mar 26 | Ray Macika |
| EKT | Jan 25 | Esa Tikkanen | RJB | Aug 9 | Rod Brind'Amour |
| EPJ | Jan 27 | Eugene Jarvis | RJB | Dec 28 | Ray Bourque |
| FRS | Apr 13 | Ross Shaffer | RMG | Aug 11 | Ray Gay |
| G_H | Mar 31 | Gordie Howe | RS_ | Sep 27 | Rebecca Scott |
| GJM | Mar 23 | Gord Murphy | RSC | Sep 16 | Steve Correll |
| GMS | Feb 1 | Geoff Sanderson | RVF | Aug 23 | Ray Ferraro |
| GWS | Jun 11 | Glenn Shipp | S_C | Jan 19 | Sylvain Cote |
| HAB | Mar 24 | Heather Beach | S_O | Aug 3 | Sandis Ozolinsh |
| IAK | Sep 13 | Igor Kravchuk | S_R | Jun 7 | Stephane Richer |
| J_J | Feb 15 | Jaromir Jagr | S_S | Apr 1 | Scott Stevens |
| J_J | Jan 5 | Joe Juneau | SAB | Aug 29 | Steve Beran |
| J_M | Nov 20 | John MacLean | SAL | Feb 1 | Sal Divita |
| J_N | Sep 10 | Joe Nieuwendyk | SAT | Jul 15 | Steve Thomas |
| J_R | Sep 15 | Kevin Daley | SEM | Jun 11 | Scott Mellanby |
| JAH | Jan 6 | Jack A. Haeger | SGY | May 9 | Steve Yzerman |
| JBF | Jul 17 | Joan Faux | SID | Feb 12 | Sidney Strong |
| JBJ | Nov 4 | Jeff Johnson | SNO | Jan 3 | Sheridan Oursler |
| JDB | Jun 15 | Jesse Belanger | SPC | Aug 13 | Shayne Corson |
| JDG | May 31 | Jim Greene | SVF | Dec 13 | Sergei Fedorov |
| JEH | Jul 13 | Jack Haeger | T_S | Jul 3 | Teemu Selanne |
| JH_ | Jul 13 | Evil Haeger | TJK | Sep 14 | Tom Kurvers |
| JJH | May 3 | Jennifer Hedrick | TJL | Apr 11 | Trevor Linden |
| JKF | Feb 25 | Jennifer Fedesna | TOB | Aug 24 | John Tobias |
| JMC | Aug 5 | John Carlton | TV_ | Oct 3 | Ted Valavanis |
| JML | Nov 4 | John Lowes | TWF | Jun 29 | Theoren Fleury |
| JMS | Feb 22 | Jake Simpson | TWG | Dec 7 | Tony Goskie |
| JMS | Jul 29 | Jason Skiles | URD | Jan 12 | Ulf Dahlen |
| JNC | Jun 4 | Jay Cohen | VFD | Dec 17 | Vincent Damphousse |
| JPG | Jan 23 | Jim Gentile | W_G | Jan 26 | Wayne Gretzky |
| JPK | May 18 | Jari Kurri | WBD | Aug 17 | Warren Davis |
| JR_ | May 22 | Jim Rohn | WKW | May 30 | Ken Williams |
| JRN | Jun 18 | John Newcomer | WLC | Oct 25 | Wendel Clark |
| JSR | Jan 17 | Jeremy Roenick | XC_ | Aug 9 | Xion Cooper |
| JSS | Jul 7 | Joe Sakic | ZAB | May 28 | Dave Zabloudil |
| JTP | Dec 15 | Jeff Peters | ZBZ | Apr 22 | Zarley Zalapski |
| JWA | Oct 11 | Jason Arnott |  |  |  |

The ROM holds no names: the game shows the player's photo and a surname
plate. The surnames here are those plates (every entry entered in MAME);
the first names come from the game's credits (Midway staff), Chris
Blaney's GameFAQs FAQ, and, for the NHL players, the birthdays the entries
carry. A few birthdays are the game's own and differ from the player's
(Bernie Nicholls, Pierre Turgeon). "Evil Haeger" is the FAQ's name for the
third Haeger entry. In the OSD list a name too long for its column shows
its first name as an initial.

### Codes

Each code is a series of joystick and button states, entered on your own
controls. Every state has to follow the last within about a quarter of a
second, so enter them briskly.

| Notation | Meaning |
|---|---|
| U D L R | the joystick up, down, left, right as seen on the screen (UL, UR, DL, DR: diagonals) |
| T S P | Turbo, Shoot, Pass |
| `D+S` | at once |
| `(P) U UR R` | hold P through the moves after it |

On the "Tonight's Game" screen (the head codes change your own player, or
your team's goalie):

| Code | Inputs |
|---|---|
| Big Heads | `U+P+T` |
| Huge Heads | `U+S+P U U+S+P U U+S+P U` |
| Tiny Heads | `T T U S S U` |
| Normal Heads | `D+S P` |
| Big Goalie Heads | `P P T S P` |
| Huge Goalie Heads | `(P) U UR R DR D DL L UL U UL L DL D DR R UR U` |
| Tiny Goalie Heads | `(S) U UL L DL D DR R UR U` |
| Normal Goalie Heads | `S T P` |
| Big Puck | `U U D D T` |
| Baby Size Players | `D DR R UR U (T) U UR R DR D` |
| Fat Heads (others) | `L UL U UR R UR U UL L DL D DR R` |
| Dark Rink | `P+T P P+T P S+P P S+P P S+P P P+T P` |
| Top Display Off | `L+T L L+T L L+T L L+S L L+S L L+P L L+P L L+P` |

After "Tonight's Game", before the first face-off's help windows show:

| Code | Inputs |
|---|---|
| Throwing Off | `D+T U+S` |
| Super Goalies | `D D D D D P` |
| Tournament Mode | `R+S+P+T` |
| Computer Assistance Off | `U UR R DR D DL L UL U UR R DR D DL L UL U` |
| Unlimited Turbo | `T S S U UR R DR D DL L UL U` |
| Turbo Checks Off | `L+T L L+T L L+T L DL D DR R R+T R R+T R` |
| Speed Up | `S+T S+T R S+T D` |
| Better Shooting | `S S S S S T S S S S P` |
| Better Passing | `P T P T P P P P P T` |
| Better Checking | `U+P+T P+T U+P+T P+T U+P+T P+T L+P+T P+T R+P+T P+T R+P+T P+T` |
| Better Puck Handling | `S+P S+P P P S S T T T` |
| Fast Turbo Recovery | `R R R R T L L T R` |

Speed Up, the Better codes and Fast Turbo Recovery give your own player
one of these at a time. Tournament Mode (no power-ups, secret players or
computer assistance) and Unlimited Turbo need human players on both teams.
With the operator's Tournament Mode on, the game takes no codes.

The game does not name its codes: the names follow (shortened) the ones
published for the arcade game. Where a published input differs from the program's
(Throwing Off, Super Goalies, Better Puck Handling), the list gives the
program's, which was checked. Turbo Checks Off is in the program but in no
published list; its name says what it does there (Turbo with Pass, away
from the puck, gives the plain move), not checked in play.

## Sound Options

OSD page "Sound Options" has one option, **Attract Sound**: Default or
Always On. The page says "Reset to Apply Changes": the option is read when
the game is reset (the OSD's Reset or Reset and close OSD), so a change does
nothing until then.

This is not the Attract Sound DIP of the Dip Switches (On / Off), which
decides whether the attract mode has any sound: it is On by default, and with
it Off the game is silent from the start. With the DIP On the game plays its
sound in attract mode and, after its attract mode has counted five passes, about 8
minutes, turns the sound down for good and
keeps it down until a coin goes in. **Default** is the game's own way.
**Always On** keeps the sound from ever being turned down, however long the
attract mode runs.

- MAME has no cheat for it; the core makes the game's own test of the count
  (the attract process counts its passes, and the fifth is the one that
  turns the sound down) always pass, as a cheat does: only when the game
  runs the instruction, so the ROM and its checksums stay as they are.
- Both sets (rev 1.21 and 1.2A) have the same code. Rev 1.21 was run in
  MAME with and without the change: the sound is turned down at about 27,000
  frames (8 minutes) without it and plays on to the end of a 60,000-frame
  run with it. Rev 1.2A was not run.
- It is off while a test menu is selected (the Test button, Service Menu or
  the Test Switch DIP set to On), like the cheats.

## Fixed AI Difficulty

The game's **COMPUTER DIFFICULTY** is an operator adjustment (Service Mode,
adjustments; 1 to 10, 5 by default).

**OSD -> Extras -> Fixed AI Difficulty** (Off, then 1 to 10; Off by default) gives the
game the level you pick in its place, so the computer plays at it whatever the
adjustment says. Off leaves the game on the adjustment. The adjustment in
Service Mode is not changed.

The game keeps its difficulty as an operator adjustment and reads it from
the CMOS through one function whenever it needs it; there is no copy in RAM
to hold. Where the game asks for it, the core answers with the level you
pick instead: it returns `MOVI level,A0` and a no-op for the call, as the Cheats
menu's ROM cheats and Attract Sound do (only when the game runs the
instruction, so the ROM's checksums stay as they are). The MRA tells the core
where those places are in each revision.

- **Place of the call:** one in each revision (rev 1.21 and 1.2A): the game
  reads the adjustment when it sets the computer's skill, once per game and
  again during play.
- **The scale:** the game uses levels 1 to 9, so 10 plays as 9. From the level
  the game takes the computer's skill, then moves it up or down with the score
  of the game, as at any difficulty, so the computer still plays differently
  when ahead or behind.
- **When to set it:** in the OSD, before you press Start. A change in a game
  shows the next time the game reads the adjustment.
- It turns itself off while a test menu is selected (the Test button, Service
  Mode, or the Test Switch DIP set to On), like the cheats.
- It needs the MRAs of the same release as the core: the MRA names the call.
- Both sets were run in MAME with the call replaced by `MOVI level,A0` and a
  no-op: on the factory settings the game's call comes back with 5, and with
  the call replaced by 8 it comes back with 8 (rev 1.21 and rev 1.2A). In rev
  1.21 the skill number the game works out from it follows the level: the
  first two it computed were 1 and 2 at level 1, 2 and 3 at level 5, and 3 and
  4 at level 9.

## Notes

"OCTOPUS MENU" in the ROM is only the operator menu's internal name; there
is no hidden menu to open.
