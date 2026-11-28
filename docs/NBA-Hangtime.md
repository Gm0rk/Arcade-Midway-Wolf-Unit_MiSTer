# NBA Hangtime and NBA Maximum Hangtime

[Back to the main README](../README.md)

<img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Hangtime.png" width="400"> <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Hangtime_2.png" width="400">
<img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Maximum_Hangtime.png" width="400"> <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Maximum_Hangtime_2.png" width="400">

MRA sets: nbahangt (L1.3), with M1.3, L1.2, M1.2, L1.1 and M1.1 in
`_alternatives`; nbamht (NBA Maximum Hangtime, L1.03), with L1.0, M1.0 and
L0.9. NBA Maximum Hangtime uses `nbahangt.zip`. Use the MRAs of the same
release as the core: they tell it which version of the game a set is, for
the Secret Code List.

## Contents

- [Extra content](#extra-content)
- [OSD](#osd)
- [Controls](#controls)
- [Cheats](#cheats)
- [Fixed AI Difficulty](#fixed-ai-difficulty)
- [Midway Menu](#midway-menu)
- [Secret Code List](#secret-code-list)

<!-- extra-content: this section is copied from Extra-Content.md by tools/extra_content.py -->

## Extra content

Four extras: the Midway Menu and the Secret Code List, the same
in all ten sets of both games, Fixed AI Difficulty (also in all ten), and the
Cheats menu (38 in the six L
versions, 15 in the four M versions: Hangtime M1.3, M1.2 and M1.1,
Maximum Hangtime M1.0). The lists follow the version of the set (the MRA
tells the core which it is), so some names exist only in Maximum
Hangtime.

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

The core-wide extras every game gets, and the other games' extras:
[Extra content](Extra-Content.md).

<!-- /extra-content -->

## OSD

The main page, in order: Video Settings; System Options (Dip Switches:
Cabinet, Coinage, Coinage Source, Counters, Country, Powerup Test, Service
Credit, Test Switch, Tilt; then Service Menu); Extras (Cheats (below),
Fixed AI Difficulty (below), Secret Code List (below), Midway Menu (below));
Pause when OSD is Open; Reset and Reset and close OSD. The
Dip Switches start at MAME's settings (Bill Validator, not on the page,
stays Off). With Coinage Source at CMOS (the default) the game takes its
coinage from its own adjustments, not from the Coinage switch.

## Controls

Turbo, Shoot / Block, Pass / Steal; up to four players.

## Cheats

The Cheats item in the OSD (under Extras) lists the cheats of the set; switch on as many as you like. A cheat of kind On works for as long as it is on; a cheat of kind Once acts one time, when you switch it on, and switching it off and on again repeats it. The cheats come from the MAME cheat collection ([credits](../README.md#cheat-credits)). They are off while a test menu is selected (Service Mode, the Test button or the Test Switch DIP) and come back when it is left. The core takes up to 16 cheat units and 4 one-shot writes at once (a cheat is one to 3 units), so with many cheats on at the same time the last ones are ignored.

The M versions are Hangtime M1.3, M1.2 and M1.1 and Maximum Hangtime M1.0.

| Menu name | MAME cheat | Kind | Not in |
|---|---|---|---|
| Finish this Quarter Now! | same | Once | - |
| Get 'Big Head' Now! | same | Once | M versions |
| Get 'Drone Bighead' Now! | Get 'Drone Big Head' Now! | Once | M versions |
| Get 'Hide Attribs' Now! | Get 'Hide Attributes' Now! | Once | M versions |
| Get 'No Tag Arrow' Now! | same | Once | M versions |
| Get 'Smarter Drone' Now! | same | Once | M versions |
| Get 'Stealth Turbo' Now! | same | Once | M versions |
| Get 'Super Rebound' Now! | same | Once | M versions |
| Get Maximum Block Now! | same | Once | M versions |
| Get Maximum Dunks Now! | same | Once | M versions |
| Get Maximum Height Now! | same | Once | M versions |
| Get Maximum Power Now! | same | Once | M versions |
| Get Maximum Shoot Now! | same | Once | M versions |
| Get Maximum Speed Now! | same | Once | M versions |
| Get Maximum Steal Now! | same | Once | M versions |
| Get Maximum Weight Now! | same | Once | M versions |
| Infinite Edit Time | Infinite Time To Edit Character | On | M versions |
| Infinite Quarter Time | same | On | - |
| Infinite Shot Time | same | On | - |
| Lose 'Big Head' Now! | same | Once | M versions |
| Lose 'Drone Bighead' Now! | Lose 'Drone Big Head' Now! | Once | M versions |
| Lose 'Hide Attribs' Now! | Lose 'Hide Attributes' Now! | Once | M versions |
| Lose 'No Tag Arrow' Now! | same | Once | M versions |
| Lose 'Smarter Drone' Now! | same | Once | M versions |
| Lose 'Stealth Turbo' Now! | same | Once | M versions |
| Lose 'Super Rebound' Now! | same | Once | M versions |
| No Shot Time Left Now! | same | Once | - |
| On Fire: P1 + P2 Teams | Select Always on Fire Players: P1 + P2 Teams | On | - |
| On Fire: P1 Team | Select Always on Fire Players: P1 Team | On | - |
| On Fire: P2 Team | Select Always on Fire Players: P2 Team | On | - |
| P1 Score always 0 | same | On | - |
| P1 Score always 150 | same | On | - |
| P1 Set score = 0 Now! | same | Once | - |
| P1 Set score = 150 Now! | same | Once | - |
| P2 Score always = 0 | same | On | - |
| P2 Score always = 150 | same | On | - |
| P2 Set score = 0 Now! | same | Once | - |
| P2 Set score = 150 Now! | same | Once | - |

The six L versions (Hangtime L1.3, L1.2, L1.1, Maximum Hangtime L1.03, L1.0 and L0.9) have all 38; the four M versions have 15. The "Get ... Now!" and "Lose ... Now!" cheats and Infinite Edit Time use the variables of the character edit screen, which the L versions' programs use at the addresses the MAME file gives and the M versions' programs do not; they are left out of the M versions rather than guessed. The MAME collection has one file for most of the sets, so each set's addresses were checked against its own program. These cheats work on RAM values only; none changes the program ROM. The core takes only 4 one-shot writes at once, and 28 of the cheats are Now! ones (Finish this Quarter Now! is two writes): a Now! cheat that is still switched on keeps its place, so switch it off once it has acted, and the ones beyond the fourth are ignored until you do. The three On fire entries, the score cheats of one player (always 0, always 150, set to 0 or 150), a Get and a Lose of the same item, Infinite Quarter Time with Finish this Quarter Now! and Infinite Shot Time with No Shot Time Left Now! act on the same value: use one of each at a time. Every cheat was checked against MAME's own cheat engine and the core's cheat logic was run in a simulator; none has been played on hardware yet.

## Fixed AI Difficulty

The game's **DRONE DIFFICULTY** is an operator adjustment (Service Mode,
adjustments; 1 to 5, 3 by default).

**OSD -> Extras -> Fixed AI Difficulty** (Off, then 1 to 5; Off by default) gives the
game the level you pick in its place, so the computer's drones play at it
whatever the adjustment says. Off leaves the game on the adjustment. The
adjustment in Service Mode is not changed.

The game keeps its difficulty as an operator adjustment and reads it from
the CMOS through one function whenever it needs it; there is no copy in RAM
to hold. Where the game asks for it, the core answers with the level you
pick instead: it returns `MOVI level,A0` and a no-op for the call, as the Cheats
menu's ROM cheats and Attract Sound do (only when the game runs the
instruction, so the ROM's checksums stay as they are). The MRA tells the core
where those places are in each revision.

- **Places of the call:** two in each of the ten sets (Hangtime L1.3, L1.2,
  L1.1, M1.3, M1.2, M1.1; Maximum Hangtime L1.03, L1.0, M1.0, L0.9). The game
  reads the adjustment when it rates the computer's players for a quarter (it
  works from the level less 4, three rating points to the step) and in one
  more place of its drone play that is rarely reached.
- **When to set it:** in the OSD, before you press Start. A change in a game
  shows from the next quarter, when the game rates the computer's players
  again.
- The game's own help for catching up ("Computer Assistance" in its
  adjustments) is a separate setting and stays as it is.
- It turns itself off while a test menu is selected (the Test button, Service
  Mode, or the Test Switch DIP set to On), like the cheats.
- **Not in attract mode** (Build 94): the attract mode's demo games read the
  DRONE DIFFICULTY too, and with the option on they played differently from
  the game's own. Now they get the adjustment as the operator set it. The
  core knows the attract mode by the game's state word, which is 1 for all
  of it (the MRA names the word for each set). A game you start still plays
  at the level you pick: the game rates the drones during play, in another
  state.
- It needs the MRAs of the same release as the core: the MRA names the calls
  and the state word.
- All ten sets were run in MAME with the first call replaced by `MOVI
  level,A0` and a no-op: on the factory settings the game's call comes back
  with 3, and with the call replaced by 5 it comes back with 5 (the game
  makes it about 4,500 to 5,000 frames into a game started from a fresh
  CMOS). The second call was not reached in those runs (6,000 frames), so it
  is replaced on the same pattern but not seen working.

## Midway Menu

Statistics pages meant for Midway's staff, in every revision of both
games: dunks, play time, game averages, team picks, the stored initials
with their PINs. OSD Extras, "Midway Menu", best in attract mode (by
hand: both players hold Up and all three buttons, then Down; on the design
team screen that follows, P1 Turbo x2, P2 Shoot x3, P2 Pass x2, P1 Shoot,
P1 Pass, P2 Turbo x2, P1 Turbo x4). A button turns the page; after the
last page the game restarts.

The OSD item is a button, like Open EJB Menu in Mortal Kombat 3: select it
and the OSD closes; the core enters the code as soon as the game runs
again.

## Secret Code List

Both games hide secret players behind a name and PIN, and have codes for
the "Tonight's Matchup" screen. OSD Extras, "Secret Code List" (Off or On)
shows them over the game's logo (NBA Hangtime's or Maximum Hangtime's), and
the game waits while the list is up. Left and right on either player's
controller turn the page:

- Page 1: the secret players (Midway staff and guests) with their PINs
  and who each one is, and the match-up codes
- Page 2: the hidden NBA players with who each one is (all with PIN 0000)

The list stays up with the OSD closed: open the OSD and set the option back
to Off to play on. The lists are the ones in the set's program ROM; you
enter the codes yourself.

### Secret players

Pick "Enter Name" after pressing Start. Type the name on the letter grid
(END after a name shorter than six letters; `_` in a name or PIN is the
SPC key), then the four PIN keys. The player joins your squad, shown with
"HIDDEN ATTRIBUTES".

| Name | PIN | Who | | Name | PIN | Who |
|---|---|---|---|---|---|---|
| AMRICH | 2020 | Dan Amrich | | MATT_B | 0184 (Maximum Hangtime) | Matt Bettleman |
| BARDO | 6000 | Steve Bardo | | MDOC | 2000 (Maximum Hangtime L1.03) | M.Doc |
| CARLOS | 1010 | Carlos Pesina | | MEDNIK | 6000 | Cary Mednick |
| DANIEL | 0604 | Dan Thompson | | MINIFE | 6000 | Marcus Minifee |
| DANR | 0000 | Dan Roan | | MORRIS | 6000 | Willie Morris Jr. |
| DIVITA | 0201 | Sal Divita | | MORTAL | 0004 | John Tobias |
| EDDIE | 6213 | Eddie Ferrier | | MUNDAY | 5432 | Larry Munday |
| EUGENE | 6767 | Eugene Geer | | MXV | 1014 | Mike Vinikour |
| HEITH | 1079 (Maximum Hangtime) | Heith Bettleman | | NFUNK | 0101 | Neil Funk |
| JAMIE | 1000 | Jamie Rivett | | NICK | 7000 | Nick Ehrlich |
| JAPPLE | 6660 | Jeff Johnson | | NOBUD | 1010 | Bud Fletcher |
| JASON | 0729 (Maximum Hangtime: 072_) | Jason Skiles | | NORTH | 5050 | Mike North |
| JC | 0000 | John Carlton | | PATF | 2000 | Pat Fitzgerald |
| JFER | 0503 | Jennifer Hedrick | | PERRY | 3500 | Matthew Perry |
| JIGGET | 1010 | Dan Jiggetts | | QUIN | 0330 | Kevin Quinn |
| JONHEY | 6000 | Jon Hey | | ROOT | 6000 | John Root |
| K_DAY | 4242 (Maximum Hangtime, not L0.9) | Kevin Day | | SHAWN | 0123 | Shawn Liptak |
| KOMBAT | 0004 | Ed Boon | | SNO | 0103 | Sheridan Oursler |
| MARIUS | 1005 | Marius Mateescu | | TURMEL | 0322 | Mark Turmell |
| MARTY | 1010 | Marty Martinez | | ZIRIN | 1010 (Maximum Hangtime) | Jonathan Zirin |

MDOC is in the other versions' tables too, but with a PIN no key can give,
so it cannot be entered there; the list leaves it out.

Hidden NBA players, PIN 0000 (both games unless noted):

| Name | Player | | Name | Player |
|---|---|---|---|---|
| AHRDWY | Anfernee Hardaway | | MCKEE | Derrick McKey (Maximum Hangtime) |
| ALVINR | Alvin Robertson (Maximum Hangtime) | | MCLOUD | George McCloud (Maximum Hangtime) |
| BENJMN | Benoit Benjamin (Maximum Hangtime) | | MILLER | Reggie Miller |
| BENOIT | David Benoit (Maximum Hangtime) | | MOTUMB | Dikembe Mutombo |
| BSCOTT | Byron Scott (Maximum Hangtime) | | MOURNG | Alonzo Mourning |
| BUCK | Buck Williams (Maximum Hangtime) | | MURDCK | Eric Murdock (Maximum Hangtime) |
| CHAPMN | Rex Chapman (Maximum Hangtime) | | MURRAY | Murray (Maximum Hangtime) |
| CLIFFR | Cliff Robinson | | MURSAN | Gheorghe Muresan |
| DAVIDR | David Robinson | | OAKLEY | Charles Oakley (Maximum Hangtime) |
| DOUGLS | Sherman Douglas (Maximum Hangtime) | | OMILLR | Oliver Miller (Maximum Hangtime) |
| DREAM | Hakeem Olajuwon | | PERSON | Chuck Person (Maximum Hangtime) |
| ELLIOT | Sean Elliott | | PIPPEN | Scottie Pippen |
| EWING | Patrick Ewing | | RICE | Glen Rice |
| FINLEY | Michael Finley (Maximum Hangtime) | | RODMAN | Dennis Rodman |
| GHILL | Grant Hill | | RUFFIN | Trevor Ruffin (Maximum Hangtime) |
| GILIAM | Armon Gilliam (Maximum Hangtime) | | SMITS | Rik Smits |
| GLENNR | Glenn Robinson | | SPUD | Spud Webb (Maximum Hangtime) |
| HGRANT | Horace Grant | | STACKH | Jerry Stackhouse |
| JOHNSN | Larry Johnson | | STARKS | John Starks |
| KEMP | Shawn Kemp | | TMILLS | Terry Mills (Maximum Hangtime) |
| KEVINE | Kevin Edwards (Maximum Hangtime) | | WEBB | Spud Webb (NBA Hangtime) |
| KIDD | Jason Kidd | | WEBBER | Chris Webber |
| KSMITH | Kenny Smith (Maximum Hangtime) | | WESLEY | Wesley Person (Maximum Hangtime) |
| MALONE | Karl Malone | |  |  |

The ROM holds no names: the game shows a surname plate. The names come
from the games' credits, the surname plates (each entry entered in MAME),
and the published code lists (exotica.org.uk, Dan Amrich's bunnyears.net,
GameFAQs). The plates settle a few: WESLEY wears PERSON (Wesley Person, so
PERSON is Chuck Person), MCKEE wears MCKEY. MURRAY's first name is in none
of them (Tracy or Lamond Murray), so only the surname is given. In the OSD
list a name too long for its column shows its first name as an initial.

### Match-up codes

On "Tonight's Matchup", tap Turbo, Shoot and Pass to set the three digits
under your team (each tap adds one). The game reads them when the screen
ends.

| Code | Effect |
|---|---|
| 111 | Tournament Mode (no power-ups or computer assistance) |
| 025 | Baby Players |
| 048 | No Music |
| 937 | Goaltending Called |
| 616 | Max Blocking |
| 709 | Quick Hands |
| 802 | Max Power |
| 284 | Max Speed |
| 552 | Hyper Speed |
| 273 | Stealth Turbo |
| 461 | Unlimited Turbo |
| 390 | No Pushing |
| 120 | Fast Passing |

With human players on both teams, a code takes effect only if a player of
each team enters it. Tournament Mode needs two or more human players. The
codes are the same in every version of both games; the game does not name
them, so the effects are the names published for it.
