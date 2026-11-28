# Ultimate Mortal Kombat 3

[Back to the main README](../README.md)

<img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Ultimate_Mortal_Kombat_3.png" width="400"> <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Ultimate_Mortal_Kombat_3_2.png" width="400">

MRA sets: umk3 (rev 1.2), with rev 1.1 and rev 1.0 in `_alternatives`, and
the HBMAME hack [Plus](#rom-hacks-hbmame), there too.
Use the MRAs of the same release as the core: they tell it where the game
keeps its state and carry the patched program copy for the Spear Voice Fix
option.

## Contents

- [Extra content](#extra-content)
- [OSD](#osd)
- [Controls](#controls)
- [Cheats](#cheats)
- [EJB Menu](#ejb-menu)
- [Spear Voice Fix](#spear-voice-fix)
- [Kombat Kodes](#kombat-kodes)
- [Ultimate Kombat Kodes](#ultimate-kombat-kodes)
- [Move List](#move-list)
- [Auto Finishing Moves](#auto-finishing-moves)
- [Fixed AI Difficulty](#fixed-ai-difficulty)
- [Sound Options](#sound-options)
- [ROM hacks (HBMAME)](#rom-hacks-hbmame)

<!-- extra-content: this section is copied from Extra-Content.md by tools/extra_content.py -->

## Extra content

The most extras of any game, in every revision (1.2, 1.1, 1.0): the EJB
Menu, a voice fix, 50 Kombat Kodes (47 plus the 3 Ultimate Kombat Kodes), a
Move List for 23 fighters, the Auto Finishing Moves, Fixed AI Difficulty, Sound Options
and Cheats (25 on rev 1.2, 18 on rev 1.1 and 1.0). The HBMAME hack Plus runs too:
with the EJB Menu, the Kombat Kodes and 15 more of its own, its own three
Ultimate Kombat Kodes, a Move List of its own for 25 fighters, the Auto Finishing Moves, Fixed AI
Difficulty and Sound Options, and no Cheats (see
[ROM hacks](Ultimate-Mortal-Kombat-3.md#rom-hacks-hbmame)).

| Extra | What it does | Where in the OSD |
|---|---|---|
| Open EJB Menu (Attract Mode) | Enters the developers' test menu code for you in attract mode (the OSD notes it as the Hidden Alternate Test Menu): extra audits, the full credits, the "Penacho/Miller" Galaga-style game, the hidden characters on and off and a fatality demonstration | Extras |
| Spear Voice Fix | Off by default; changing it restarts the game. Scorpion's "Get over here!" and "Come here!" no longer cut off after "Get ov..." when the spear's blood sounds come (the game's own sound priority does it, the same on the original PCB). The same patched program copy gives the EJB menu back the Character Endings item UMK3 left out, and each ending shows its story before the cast roll | Sound Options |
| Kombat Kodes | 47 kodes entered on the VS screen: 18 Fight, 4 Round 1 Winner Battles and 9 Messages, all on the Fight and Messages page, and 16 Kombat Zone (the fight's stage) on the Kombat Zone page. Pick one in a two-player game and the core presses the buttons at the next VS screen. Clear Kombat Kode, on the Kombat Kodes page, drops a kode that is still waiting. UMK3 Plus has all of them and 15 more of its own (Life Bars like a boss, three more Kombat Zones, uppercuts, Kolorful, Bloody, Doge and Kritical Kombat and more), and its 444-444 is the original Randper Kombat: they are on the Plus VS Kodes page, one button each, which the Kombat Kodes page links to | Extras, Kombat Kodes, Plus VS Kodes |
| Ultimate Kombat Kodes | Mileena (22264-22264), Ermac (12344-44321) and Classic Sub-Zero (81835-81835), entered on the game-over screen; the game unlocks the fighter and keeps it in its CMOS. UMK3 Plus has its own three: Chameleon (78737-87465), Super Sub-Zero (53555-04552) and Triborg (82796-67984) | Extras, Kombat Kodes |
| Move List | All 23 fighters, the hidden ones too: special moves with Shang Tsung's morphs, and finishing moves with the input and the distance to stand at, over the UMK3 logo; the game waits while it is up, and left and right choose the fighter. UMK3 Plus has a list of its own: 25 fighters | Extras |
| Auto Finishing Moves | Pick the fighter and a move any time during a fight to set it; at the winner's FINISH HIM, once the loser stands dizzy and the winner at the move's distance (Build 89), the core enters it on the winner's controls, turned to the side the winner faces: Fatalities, Stage Fatality (Subway, The Pit 3, Bell Tower, Scorpion's Lair), Friendship, Babality, the Mercy (entered for whoever won) and Animality, listed in that order. "Clear the set move" drops it | Extras, Auto Finishing Moves |
| Fixed AI Difficulty | Holds the CPU opponent at one of the game's ten levels, 0 (easiest) to 9, from the first fight to the last; Off (the default) is the game's own curve, which gets harder as you win. Set it before you press Start | Extras |
| Sound Options | Attract Sound: Default or Always On. The game turns its attract mode's sound down for good after three trips through its attract screens (about 8 minutes), until a coin goes in; Default is the game's own way (the default), Always On keeps the sound from ever being turned down. Read at reset (the page says "Reset to Apply Changes"); needs the Attract Sound DIP (Dip Switches) On | Sound Options |
| Cheats | MAME's cheats: infinite energy and turbo and Drain all Energy Now! for each player, Infinite Time, Infinite Fatality Time, Always Play Galaxian, No Powerbars, No Throwing, No Blocking, Unlimited Run, Fast Uppercut Recovery, and on rev 1.2 also Hit Anywhere, No Friend/Babality Limits, Animality Needs No Mercy, Hiddens on Char Select, Single Opponent Endurance, Always Krispy! Easter Egg and Bloody Floors; and four of the core's own, in every revision: Enable Mileena, Enable Ermac and Enable Classic Sub-Zero (each hidden character unlocked on its own, as the game's own unlock does) and Play as Human Smoke. Off in the test menus. Not on UMK3 Plus: the item is not shown | Extras, Cheats |

The core-wide extras every game gets, and the other games' extras:
[Extra content](Extra-Content.md).

<!-- /extra-content -->

## OSD

The main page, in order:

- Video Settings
- Sound Options: Attract Sound (below), Spear Voice Fix (below;
  not on UMK3 Plus)
- System Options: Dip Switches (Attract Sound, Bill Validator, Blood,
  Coinage, Coinage Source, Counters, Service Credit, Test Switch, Tilt,
  Violence; UMK3 Plus has no Bill Validator, Coinage, Coinage Source or
  Counters), Service Menu
- Extras: Auto Finishing Moves (below), Cheats (below; UMK3 Plus has none:
  the item is not shown), Fixed AI Difficulty (below), Kombat Kodes
  (below), Move List (below), Open EJB Menu (Attract Mode)
- Pause when OSD is Open
- Reset, Reset and close OSD

The pages opened from Extras (Auto Finishing Moves, Kombat Kodes)
go back to the main menu with Back, not to Extras: the OSD has only one
level of Back. The Service Menu is the Test Switch: it opens the game's
operator menu, as the Test button does.

The Dip Switches start at MAME's settings (Powerup Test, not on the page,
stays Off). With Coinage Source at CMOS
(the default) the game takes its coinage from its own adjustments, not
from the Coinage switch.

UMK3 Plus has no Bill Validator, Coinage, Coinage Source or Counters line:
it runs with MAME's settings for them (Bill Validator Off, USA-1, CMOS
coinage, Two counters), and the game's own Service Menu has the pricing and
Free Play (Game Adjustment: Standard Pricing, Custom Multipliers, Custom
Pricing, Free Play, Computer Difficulty). Counters and Bill Validator are
not in that menu in UMK3 either: it only shows them, on the Dip Switch Test
page. The status bits those lines used are the buttons of Plus's VS kodes.
A setting an earlier build saved for those lines is dropped when the Plus
MRA loads.

## Controls

High Punch, Low Punch, High Kick, Low Kick, Block, Run; two players.

## Cheats

The Cheats item in the OSD (under Extras) lists the cheats of the set; switch on as many as you like. A cheat of kind On works for as long as it is on; a cheat of kind Once acts one time, when you switch it on, and switching it off and on again repeats it. The cheats come from the MAME cheat collection ([credits](../README.md#cheat-credits)), except four of the core's own (below). They are off while a test menu is selected (Service Mode, the Test button or the Test Switch DIP) and come back when it is left. The core takes up to 16 cheat units and 4 one-shot writes at once (a cheat is one to 4 units), so with many cheats on at the same time the last ones are ignored.

| Menu name | MAME cheat | Kind | Not in |
|---|---|---|---|
| Always Krispy! Easter Egg | Always Get Scorpion's Lair Krispy! Easter Egg | On | Rev 1.1 and rev 1.0 |
| Always Play Galaxian | Always Play Galaxian before a 2 player Match | On | - |
| Animality Needs No Mercy | Animality Doesn't Need Mercy | On | Rev 1.1 and rev 1.0 |
| Bloody Floors | same | On | Rev 1.1 and rev 1.0 |
| Enable Classic Sub-Zero | none (the core's own) | On | - |
| Enable Ermac | none (the core's own) | On | - |
| Enable Mileena | none (the core's own) | On | - |
| Fast Uppercut Recovery | Always have Fast Uppercut Recovery: Enabled | On | - |
| Hiddens on Char Select | Enable Hiddens On Character Select Screen | On | Rev 1.1 and rev 1.0 |
| Hit Anywhere (P1 + P2) | Hit Anywhere (Both Players) | On | Rev 1.1 and rev 1.0 |
| Infinite Fatality Time | same | On | - |
| Infinite Time | same | On | - |
| No Blocking | Always have No Blocking: Enabled | On | - |
| No Friend/Babality Limits | No Friendship/Babality Restrictions | On | Rev 1.1 and rev 1.0 |
| No Powerbars | Always have No Powerbars: Enabled | On | - |
| No Throwing | Always have No Throwing: Enabled | On | - |
| P1 Drain all Energy Now! | same | Once | - |
| P1 Infinite Energy | same | On | - |
| P1 Infinite Turbo | same | On | - |
| P2 Drain all Energy Now! | same | Once | - |
| P2 Infinite Energy | same | On | - |
| P2 Infinite Turbo | same | On | - |
| Play as Human Smoke | none (the core's own) | On | - |
| Single Opponent Endurance | Enable Single Opponent Endurance Matches | On | Rev 1.1 and rev 1.0 |
| Unlimited Run | Always have Unlimited Run: Enabled | On | - |

Rev 1.2 has all 25. Rev 1.1 and 1.0 have 18: the 14 their own MAME files have (the other seven are not in those files) and the core's four. Always Krispy! Easter Egg, Bloody Floors, Hiddens on Char Select, Hit Anywhere, Infinite Fatality Time, Infinite Time, Play as Human Smoke and Single Opponent Endurance change instructions of the program ROM (rev 1.1 and 1.0: Infinite Fatality Time, Infinite Time and Play as Human Smoke); the core changes them only as the CPU fetches them, so the ROM checksums see the ROM unchanged. The others change the value the game reads from its RAM, or, for the Now! cheats, write it once. Switch on Hiddens on Char Select before the character select screen; Always Krispy! needs a stage fatality on the Scorpion's Lair stage. P1 and P2 Drain all Energy Now! write once, so use them after the fight has started, with Infinite Energy off. No Powerbars, No Throwing, No Blocking, Unlimited Run, Fast Uppercut Recovery and Always Play Galaxian are also Kombat Kodes of the Fight page; the kodes are entered at the VS screen of a two-player game, the cheats stay on for as long as they are switched on. The MAME file of rev 1.2 has 73 cheats; 52 are not offered. Four are left out as on Mortal Kombat 3 (Select Perm Fatality Type, Finish Him/Her After Every Round, Player Takes All Damage and Shang Tsung Easy Morph into). Ten are too big for the engine or need a test of the game's state that it cannot make (Select Kombat Code, P1 and P2 Select Character, MAME's Enable Mileena, Enable Ermac and Enable Classic Subzero, which are not the core's cheats of those names, Stop Game reset with pack fatality in subway, Free Fly Camera and the two FIX entries). Thirty-eight are risky: the Easier Finishing Moves of the 23 fighters change the move table, which the game's ROM check would see while they are on (the Finishing Moves page already plays those moves); the 4 Profile Modifiers and Human Smoke Transformation Character Modifier take 26 menu lines each; Select Alternate Outfit and the two Select Body Move Set cheats take more than half of the engine; Enable Finishers During Round and Repeatable Finishers can crash the game; Select Kombat Zone, Stage Modifier, Select Stage-plan Position, Start at Motaro and Start at Shao Kahn list screens that are not fights or depend on when they are switched on. All 21 switched on at once need more than 16 units, so the last ones are ignored. Every cheat was run in MAME's own cheat engine on all three sets and its data checked against the ROM; the core's cheat logic was run in a simulator with Mortal Kombat 3 and Rampage cheats; none has been played on hardware yet.

The core's own four, found in the game's code (the same in all three revisions) and checked in MAME, not on the FPGA yet:

- **Enable Mileena**, **Enable Ermac**, **Enable Classic Sub-Zero**: the game reads its own unlock word of that character as on. It sets those words at power-on from its CMOS, where the Ultimate Kombat Kode and the EJB Menu's hidden character switch keep the unlock. That character's spot on the select screen can then be picked (the middle three of the second row, between Kano and Sub-Zero: Mileena, Ermac, Classic Sub-Zero), and the game's stage choice treats the character as unlocked. Each one works on its own; nothing is written to the CMOS. Switch them on before the select screen. Hiddens on Char Select, MAME's, takes the select screen's three tests out instead, all three characters at once.
- **Play as Human Smoke**: a player who picks Smoke turns into Human Smoke before the fight, as when the game's own code is held on the battle screen. Both players.

## EJB Menu

The developers' test menu, in every revision. OSD Extras, "Open EJB
Menu (Attract Mode)" while the game is in attract mode (by hand: P1 Block
x5, P2 Block x10, P1 Block x3, P2 Block x1, P1 Block x2, P2 Block x2, P1
Block x3, P2 Block x3). It adds extra audits, the full credits, the
"Penacho/Miller" Galaga-style game, the hidden characters (Mileena, Ermac,
Classic Sub-Zero) on/off and a fatality demonstration.

## Spear Voice Fix

OSD Sound Options, "Spear Voice Fix" (Off by default; not shown on UMK3 Plus). In all
three revisions Scorpion's spear cuts his voice off when it hits ("Get ov..."
/ "Come..."). That is the game, not the sound board: the game plays its sounds
through five channels of its own, a sound taking the channel with the lowest
priority, and gives the two spear voices, "Get over here!" and "Come here!",
the lowest priority of all. The blood of the hit sends a dozen sounds in the
next 18 frames; the second takes the voice's channel and the sound board
stops the voice after 12 frames. (Blood off in the DIP switches avoids it, as
it avoids the blood.) MAME does the same, and its developers report that the
original board does too. With the option on, the two voices have a higher
priority than the blood, so they play out and the blood sounds take the
other channels; nothing else changes.

The option runs a patched copy of the program ROM that the MRA loads next to
the original; changing it restarts the game. With the option Off the game
runs the arcade board's program exactly. The same copy also gives the EJB
menu its **Character Endings** item back: UMK3 dropped Mortal Kombat 3's
Character Endings item from that menu, but the item and its submenu (Kano to
Smoke) are still in the ROM, and the endings' stories are the game's own. With
the option on, each ending shows its story before the cast roll.

## Kombat Kodes

On the VS screen before a two-player fight each player steps three icons
with Low Punch, Block and Low Kick; the six digits (player 1's three, then
player 2's) switch something on for the fight. The OSD page "Kombat Kodes" (under
Extras) enters them for you: its "Fight and Messages" page has the Fight kodes, the
Round 1 Winner Battles and the Messages, each under its heading, its "Kombat
Zone" page the stages; the Kombat Kodes page itself lists the Ultimate
Kombat Kodes under their heading (Back from a page returns to the main
menu). On the Plus MRA a "Plus VS Kodes" page, linked from the Kombat Kodes
page, has Plus's own VS kodes, one button each.

Pick a kode at any time in a two-player game; a message says it is
waiting, and at the next VS screen the core presses the buttons as the two
players would. The game then shows the kode's message under the fighters.
A kode picked when the VS screen is nearly over waits for the next one.
With "Pause when OSD is Open" on (the default), the game waits while you
choose, so you can also open the OSD once the VS screen is up.

"Clear Kombat Kode" at the bottom of the Kombat Kodes page drops a kode that
is still waiting for its screen, or is being entered (the buttons are let go
at once): the message says "Kombat Kode cleared", or "No Kombat Kode was
waiting" when there was none. A kode the game has already taken stays taken:
a VS screen kode is on for that fight, and an Ultimate Kombat Kode is in the
game's CMOS.

Every kode on the page comes from the game's own kode table, the same in
all revisions. Kodes listed for the home versions (239-494, 978-243,
972-279, 432-234) are not in the arcade game.

| Kode | Message / effect |
|---|---|
| 100-100 | Throwing disabled |
| 020-020 | Blocking disabled |
| 987-123 | No powerbars |
| 466-466 | Unlimited run |
| 688-422 | Dark Kombat |
| 460-460 | Randper Kombat (fighters morph at random; the game also takes 444-444) |
| 985-125 | Psycho Kombat: Dark and Randper Kombat, flickering powerbars, unlimited run, no blocking, fast uppercut recovery |
| 033-000 / 000-033 | Player 1 / player 2 half power |
| 707-000 / 000-707 | Player 1 / player 2 quarter power |
| 044-440 | "Unikoriv Referri: Sans Power": both players start with a sliver of energy |
| 788-322 | Fast uppercut recovery |
| 010-010 | Throwing encouraged |
| 300-300 | Silent Kombat (no music) |
| 227-227 | Explosive Kombat (2 on 2 mode only) |
| 022-220 | Explosive Kombat with throwing disabled (2 on 2 mode only) |
| 642-468 | "You are entering the Land of Rellim": the hidden Galaga-style game |
| 969-141 / 033-564 / 769-342 / 205-205 | The winner of the round battles Motaro / Shao Kahn / Noob Saibot / Smoke |
| 880-088 ... 050-050 | Kombat Zone: the fight's stage (16 stages, listed on the page) |
| 987-666, 282-282, 123-926 | Messages: "Hold flippers during casino run", "No Fear = EB button, skydive, max countdown", "There is no knowledge that is not power" |
| 999-999 | The game's revision |
| 550-550, 717-313, 448-844, 122-221, 004-400 | More messages: "See the Mortal Kombat live tour !!", "Rain can be found in the Graveyard", and three signed by the team |

### UMK3 Plus's own Kombat Kodes

UMK3 Plus has every kode above, in the same places of its table, and 16 more
of its own after them. The Plus MRA has a "Plus VS Kodes" page for them (a
link on the Kombat Kodes page; the OSD has only nine pages) with a button for
each; the page is longer than the OSD's screen and scrolls. Pressing one
sets that kode for the next VS screen of a two-player fight, as a kode on the
other pages does. The 16th table entry is not on the page: 00CCCC (the message
"Just for Tony") has digits that the icons, which count 0 to 9, do not have.

| Button | Kode | The game shows |
|---|---|---|
| Life Bars | 123-123 | Life bars like a boss! |
| P1 Life Bar | 123-100 | P1 life bar like a boss! |
| P2 Life Bar | 100-123 | P2 life bar like a boss! |
| Suswerd Het II | 220-022 | Kombat Zone: Suswerd Het II |
| Hidden Portal | 033-330 | Kombat Zone: Hidden Portal |
| Running Disabled | 777-777 | Running disabled |
| No Blockjabs | 123-321 | `NNROTN DEUTOEAMITI: BLOCKJABS DISABLED` (the game's own scrambled words, like UMK3's "Unikoriv Referri") |
| The Bank | 222-888 | Kombat Zone: The Bank |
| Super Uppercuts | 121-212 | Super uppercuts! |
| Fast Uppercuts | 212-121 | Super fast uppercuts!! |
| Kolorful Kombat | 414-259 | Kolorful Kombat |
| Bloody Kombat | 021-483 | Bloody Kombat |
| Bloody Kolorful | 061-291 | Bloody Kolorful Kombat |
| Doge Kombat | 696-969 | Doge Kombat |
| Kritical Kombat | 072-179 | Kritical Kombat |
| Randper Original | 444-444 | Randper Kombat |

The messages come from Plus's program; the effects were not tried (HBMAME
runs Plus, stock MAME does not, and HBMAME has so far been used for the
finishing moves only). In Plus the kodes above work as in UMK3 with two
differences: 460-460 is "Randper Kombat (incl Noob and Rain)", and 444-444,
which UMK3 takes as the same kode, is the original Randper Kombat (the last
entry of the list); 999-999 shows "MortalKombatPlus.com Beta II" in place of
the revision. Plus's program has two more ways to start a kode (two of its own
adjustments force one, and button combinations are read on the VS screen); the
core uses neither.

## Ultimate Kombat Kodes

At game over, while Mileena, Ermac or Classic Sub-Zero is still locked,
the game asks for an Ultimate Kombat Kode: ten icons, each player stepping
five with High Punch, Low Punch, Block, Low Kick and High Kick. Pick one
under Ultimate Kombat Kodes on the Kombat Kodes page before the game ends and
the core enters it on that screen; the game unlocks the character and keeps it in its CMOS (use OSD
"Save Settings" to keep it on the SD card). Once nobody is left to unlock
the game stops asking, and a kode picked then just waits.

| Kode | Unlocks |
|---|---|
| 22264-22264 | Mileena |
| 12344-44321 | Ermac |
| 81835-81835 | Classic Sub-Zero |

UMK3 Plus asks for the same kind of kode on the same screen, with the same
ten icons and the same five buttons, but takes three of its own (they are in
its program where UMK3's three are). On the Plus MRA the Ultimate Kombat Kodes
list on the Kombat Kodes page has these three in place of UMK3's, and the core enters them the same way.
It only enters the kode: the unlocked fighter has to be picked the way the
hack asks, and the core does not do that part.

| Kode | Unlocks | How to pick the fighter |
|---|---|---|
| 78737-87465 | Chameleon | Select Human Smoke and, before the fight starts, hold Back + High Punch + High Kick + Block + Run |
| 53555-04552 | Super Sub-Zero | Select Unmasked Sub-Zero and, before the fight starts, hold Up + High Punch + High Kick |
| 82796-67984 | Triborg | Highlight Cyber Smoke and select the character with Down + High Punch |
| (all three unlocked) | Shao Kahn | Select Mileena and, before the fight starts, hold Back + High Kick |

Shao Kahn needs no kode of his own: he follows once the three above are
unlocked. The holds were not tried on Plus (HBMAME runs it); see UMK3
Plus under ROM hacks below for what was checked.

## Move List

OSD "Move List": Off or On. On, the core shows a fighter's moves over the
UMK3 logo, and the game waits while the window is up. Left and right on
either player's controller step through the fighters in alphabetical
order (hold the direction to keep stepping; after the last fighter it
comes round to the first). Open the OSD and set the option back to Off to
play on. The window lists:

- Special moves (with Shang Tsung's morphs), from MAME's command list
- Finishing moves, by type (Fatalities, Stage Fatality, Friendship,
  Babality, Mercy, then Animality), each with its input (what to press,
  in the notation below) and how far to stand (see Distances below)

All 23 fighters have a page, the hidden ones too.

UMK3 Plus has a list of its own (it has fighters and moves UMK3 does not):
25 fighters, in alphabetical order, Noob Saibot and Rain too. It is taken
from MKKomplete's "Ultimate Mortal Kombat 3 Plus - Move List/Bios"
(Ver. 2.0.0, [the page](https://icemantraveler.github.io/mkksg/fan_made/umk3plus/default.htm)) and shows, for each fighter, the special
moves (Shang Tsung's morphs too), every finishing move with its input and
the distance to stand at, the Mercy, and the Brutality's 11 buttons (not its
conditions: the page's MKX requirements are not shown). A `+` marks a move
Plus added, which needs Extra Moves on in the CMOS menu and Base Game Mode
Balanced. The moves the page lists as not yet programmed (Noob Saibot's
Friendship and Animality, Classic Sub-Zero's Animality) are left out, and
so are the bosses and the characters you cannot pick. The window's inputs
are the page's; the Auto Finishing Moves type the game's own entries, which
were compared with them (see ROM hacks below).

How the inputs read:

| Notation | Meaning |
|---|---|
| F B U D | the joystick, F toward the opponent (DF, DB, UF, UB: diagonals) |
| HP LP HK LK BL RN | High / Low Punch, High / Low Kick, Block, Run |
| `D F HP` | one after the other |
| `A+B` | together: `D+RN` is Run with Down held |
| `(X)` | hold X through the moves after it (finishing moves) |
| `,` | let go of what `(X)` held (finishing moves) |
| Hold LK 2s | hold for two seconds, let go |
| (air) / Air: | also in the air / in the air only |
| (tap) | tap the button fast |
| (2P) | in two-player games only |

## Auto Finishing Moves

OSD page "Auto Finishing Moves" (under Extras) enters finishing moves for you. Pick the
fighter under "Character"; the lines below it list that fighter's moves
(Fatality 1 and 2, Stage Fatality, Friendship, Babality and the Mercy,
then Animality: the ones it has), by type in that order, each by name with
the distance to stand at on the right (the words under Distances below).
The game does not name its fatalities; the names here say what each one
shows. The Move List window lists the same moves with the same
distances.

Pick the move at any time, during a fight or before one: the core sets it
(the OSD says "Finishing move set: it plays at the winner's FINISH HIM")
and plays it itself at the winner's FINISH HIM, on the winner's controls,
player 1 or 2, turned to the side the winner faces. It starts when the
winner is the fighter you picked (the Mercy is entered for whoever won,
whichever fighter is picked) and stands at the distance beside the move,
so set a move, win the round and walk into place while FINISH HIM runs.
From Build 89 the core also waits for both fighters to be ready, as a
player at the real controls does. FINISH HIM comes up a few frames after the
last hit, while the loser is still knocked back (after an uppercut for about
a second and a half, across half the screen), and the winner may still be
getting over his own hit. Before, the core entered the move as soon as the
distance fitted, often while the loser was flying through it, and the game
took the move as an ordinary attack. Now the core follows both fighters (the
game's own loops for a dizzy loser and a standing fighter; the MRA says where
they are): a move starts once the loser stands dizzy and the winner is at the
move's distance, your controls go off then, and the move's buttons go in once
the winner stands still. A move that has to hold its button for a while first
(the Mercy and the ones held with Block, below) starts holding it as soon as
the winner has got over the last hit, while you still walk the fighter into
place (only the buttons are off), and lets go once the loser is dizzy and the
winner at the distance; after an uppercut there would not be time for the
hold otherwise. Jax's Fatality 1 (let go of Block) needs no long hold and
holds Block only briefly. With an MRA from before Build 89 the core starts the
moves as it did.

With "Pause when OSD is Open" on (the default) the game waits while you
choose. A move stays set until the game takes it or refuses it, or you pick
"Clear the set move" at the bottom of the page ("Set finishing move
cleared"); picking another move replaces it. The game's own rules still
apply:

- Stage Fatality: on the Subway, The Pit 3, the Bell Tower or Scorpion's
  Lair
- Friendship and Babality: only if the winner did not press Block in the
  last round
- Mercy: in round 3, when each player has won a round; the loser gets back
  up with a little energy. An Animality needs a Mercy in the same round
  first: Mercy, beat the opponent again, then the Animality
- Kabal's Fatality 1 also needs room behind the opponent (not at the edge
  of the screen)

The core enters a move one of two ways. Where the MRA has the move's entry
in the game's own move table (every MK3 and UMK3 MRA has them, 69 to 150
moves a set), the core makes the game accept that entry without its
joystick sequence: it holds what the move's conditions want held, then
presses the button that fires it, and the game still checks FINISH HIM, the
distance and the loser's state. Otherwise it types the sequence. If the
inputs go in and the game does not start the move, the OSD says "The game
did not take the move", usually the distance or one of the rules above, and
the move is cleared: set it again for the next FINISH HIM.

While the move waits, the OSD says why, once in each FINISH HIM:

- "Not this fighter's FINISH HIM: the move waits for a later one": the
  winner is not the fighter you picked
- "Mercy is only in round 3: the move waits for a later one": the game takes
  the Mercy only when the loser has won a round (round 3 of a 1-1 match) and
  refuses it in a match won 2-0, even typed on the real controls, so the core
  does not enter it there and the move stays set for the next FINISH HIM. (Not
  checked in the Plus hack, which keeps entering it.)
- "Too close: step back" or "Too far: step closer": the winner is not at the
  move's distance yet (told once the loser stands dizzy). The core starts the
  move when the winner gets there,
  and presses nothing until then; from then on until the move is in, your own
  controls are off, so the fighter stays where the move started (Build 84).
  A move whose input starts by holding a punch or kick (Kano's Fatality 2
  and Animality, Sonya's, Jax's and Kabal's Animality, Sheeva's Fatality 2,
  Shang Tsung's Fatality 1, 2 and Animality, Nightwolf's Fatality 2) is pressed
  with Block (let go after 4 frames from Build 89, so you can still walk), so
  the press does not hit the loser (Build 85; before it, the
  Close ones never worked: the punch or kick ended the FINISH HIM).
  The window is the game's own, to the pixel: the move's condition in the
  game's code, or measured in MAME where the code has none (Build 84; HBMAME
  for the Plus hack, which stock MAME does not run). In the Plus hack it is
  UMK3's, but for its 55 Close moves, whose far edge is 12 pixels nearer (68
  pixels, not 80: the game takes one at 68 and not at 69). A move the game
  refuses goes in as an ordinary attack and ends the FINISH HIM, so the core
  starts one only where the game takes it. Up to Build 83 the stock sets'
  windows were 9 pixels wider each side: a winner who stopped in those 9
  pixels (Human Smoke at 81-89 pixels, say) got a kick instead of the move
- "FINISH HIM is over: the move stays set": FINISH HIM ran out while the core
  was entering the move. If that happens, or the winner drifts out of the
  move's distance while the move is entered, the core lets go of the controls
  and stops (a held button cannot be left down) and the move stays set: it
  starts again when the winner is back in range, or at the next FINISH HIM
- "The winner has no such move": the winner's game has no such move (the
  Mercy of Cyrax on MK3 1.0 and p4.0; in the Plus hack, a move its game
  does not have); the move stays set for a later winner

Before Build 72 the Plus hack had no windows: the core started a move at the
winner's FINISH HIM and tried again about twice a second, pressing the firing
button wherever the winner stood, so the button went in before the winner had
walked to the move's distance. Now it waits for the distance as the other sets
do. In the Plus hack, when the game does not take a move at the right
distance (its other rules, or the very edge of a window), the core still tries
again, in the window, until the game takes it or FINISH HIM runs out; the
other sets clear the move. An MRA without the move's entry in the game's
table types the sequence instead; with no window to wait for, the core types
it once as soon as FINISH HIM starts.

Distances (on the OSD lines and in the Move List's Distance column; between
the fighters, the screen is 400 pixels wide):

| Word | Where the winner stands |
|---|---|
| Close | next to the opponent (80 pixels or nearer; 68 in the Plus hack) |
| Sweep | where a sweep reaches (about 90-130) |
| Outside sweep | just out of sweep reach (about 130-165) |
| Half screen | about a jump away (about 165-260) |
| Full screen | farther |

Two words joined by a dash are a range from the first to the second
(Close-sweep: close or at sweep distance; Sweep-half: anywhere from sweep
to half screen). Not close is sweep distance or farther, Past sweep is
outside sweep or farther, Half or full is half screen or farther, and
Anywhere is any distance.

The moves come from the game's own move tables, the same in every
revision. The one exception is UMK3 Plus, whose tables have 8 moves the other games do not (Ermac's Animality, Friendship and Babality; Classic Sub-Zero's Fatality 2, Friendship and Babality; Human Smoke's Fatality 1 and Friendship): with the Plus MRA those lines are on the page, and in every other game they are not.

## Fixed AI Difficulty

The game keeps the CPU opponent's difficulty as a **level from 0 (easiest)
to 9**, and the CPU's behaviour follows it. A 1-player game starts at the
level the game's own settings give (0 on the default settings). The game
raises the level after every match you win (by 1 on those settings) and
changes it after one you lose, so the CPU gets harder as you go.

**OSD -> Extras -> Fixed AI Difficulty** (Off, then 0 to 9; Off by default) holds the
level at the one you pick, so the CPU is as hard in the last fight as in the
first. Off leaves the game's own curve.

- **When to set it:** in the OSD, before you press Start to begin a game.
  The game sets the level as the game starts and the core stores yours in
  its place, so the first fight is already at it.
- **Changed during a game**, it takes effect the next time the game sets the
  level, which is when the current match ends; until then the CPU stays at
  the level it had. Set back to Off in a game, the level stays where it is
  and the game's own curve carries on from there.
- It is for 1-player games; a 2-player game has no CPU opponent.
- **Not in attract mode** (Build 93): the attract mode's demo fights set
  levels of their own (9 for Rain against Shao Kahn, 5 for the others) and
  keep them. Before, the chosen level replaced theirs, and at a lower one
  the demo of Rain against Shao Kahn could freeze and reset the game (in
  MAME at level 0, every time). A game you start still plays every fight at the chosen
  level: the game sets the level on the fighter select screen.
- **Motaro and Shao Kahn do not follow it** (Build 72): the game's code for
  them never reads the level, so they play the same at every setting, 0
  included, and stay hard. In MAME, with the level held at 0 and at 9, Motaro
  landed his first hit after 71 frames and 10 hits in the 1,500 frames
  measured, both times, and Shao Kahn 46 frames and 17 hits both times; an
  ordinary fighter (Reptile) played differently at the two. The same test on
  Plus (in HBMAME) gave the same result for Motaro: first hit after 69
  frames and 9 hits both times.
  Build 75 tried to make them follow the setting by making them pause before
  each decision, but they stop in whatever pose they happen to be in, which
  does not look natural at all, so Build 76 took that out again: the setting
  does not apply to them.
- The option turns itself off while a test menu is selected (the Test
  button, Service Menu, or the Test Switch DIP set to On), as the menu's RAM
  test writes patterns over the game's memory.
- Levels next to each other can play alike: the game's tables do not tell all ten
  apart. In UMK3 1.2, as far as MAME showed, the CPU plays the same at levels
  0 and 1 and at levels 7 and 8, while 0, 2, 4, 5 and 9 differ from each other.
- It needs the MRAs of the same release as the core: the MRA tells the core
  where the game keeps the level.

## Sound Options

OSD page "Sound Options" has **Attract Sound**: Default or
Always On (and, off UMK3 Plus, the Spear Voice Fix above). The page says "Reset to Apply Changes": the option is read when
the game is reset (the OSD's Reset or Reset and close OSD), so a change does
nothing until then.

This is not the Attract Sound DIP of the Dip Switches (On / Off), which
decides whether the attract mode has any sound: it is On by default, and with
it Off the game is silent from the start. With the DIP On the game plays its
sound in attract mode and, after the attract screens have been through their loop three times,
about 8 minutes, turns the sound down for good and
keeps it down until a coin goes in. **Default** is the game's own way.
**Always On** keeps the sound from ever being turned down, however long the
attract mode runs.

- It does what MAME's cheat "Attract Mode Volume Never Decreases" does (MAME
  has it for Mortal Kombat 3 revision 2.1 only): the game counts its trips
  through the attract screens and the option keeps the count from ever
  running out. The core changes the one instruction that decides it, as a
  cheat does: only when the game runs it, so the ROM and its checksums stay
  as they are.
- It works in every revision (1.2, 1.1, 1.0) and in the Plus hack: the core
  finds the instruction in each program ROM by its code, and the MRA tells
  the core where it is. Revision 1.2 was run in MAME with and without the
  change: without it the game stops sending sounds at frame 26,260 (8
  minutes) and keeps the sound off; with it the sound plays on past frame
  106,000 (30 minutes). Revisions 1.1 and 1.0 and Plus have the same
  code (Plus's second copy of the routine is changed too) and were not run.
- It is off while a test menu is selected (the Test button, Service Menu or
  the Test Switch DIP set to On), like the cheats.

## ROM hacks (HBMAME)

Ultimate Mortal Kombat 3 Plus has an MRA in `_alternatives`. It is a HBMAME 289.4 merged
set: the zips go in `games/hbmame`.

| MRA | Zip in `games/hbmame` | What is different from rev 1.2 |
|---|---|---|
| Ultimate Mortal Kombat 3 (Plus Beta II, hack) | `umk3.zip` (HBMAME's merged set) | The boot screen reads "MortalKombatPlus.com Beta II". The two program ROMs, the sound boot ROM (U2) and four more graphics chips (U114-U117, in the sockets UMK3 leaves empty) |

Plus comes from HBMAME's merged `umk3.zip`: the game's own files and, in a
folder for each hack, the files that hack changes (Plus takes its program
ROMs and its sound boot ROM from `umk3plus20220307` and its four extra
graphics chips from `umk3plus20190921`; Main_MiSTer finds a file by its CRC,
so the folders make no difference). Keep MAME's `umk3.zip` in `games/mame`:
an MRA looks in its own folder only, so the two do not mix. Plus needs 29 MB
of the 32 MB SDRAM.

The core's extras read their tables out of the program ROM when the MRA is
made, so what the OSD offers depends on what the hack kept:

| Extra | Plus Beta II |
|---|---|
| EJB Menu | Yes: the same menu, its title reads "MortalKombatPlus.com Beta II" |
| Spear Voice Fix | No: the places the two patches change are not in Plus's program, so the MRA has no patched copy and the option does nothing |
| Dip Switches | Attract Sound, Blood, Test Switch and Violence only. Bill Validator, Coinage, Coinage Source and Counters are not on its page (the game has MAME's settings for them, and its Service Menu has the pricing: the menu text is UMK3's, only its title differs; it was not opened on Plus; HBMAME runs it and has not been used for this): their status bits are the buttons of its VS kodes |
| Kombat Kodes | All 47 are in its table, in the same order (the first 48 entries are UMK3's in every revision and the TAG hack), and Plus's table goes on with 16 kodes of its own. The Plus MRA's "Plus VS Kodes" page (a link on the Kombat Kodes page) has a button for 15 of them, and 444-444 (see Kombat Kodes above). They were checked against the table and the game's handler for each; none was entered in the game (HBMAME runs Plus; not tried) |
| Ultimate Kombat Kodes | Its own three (see Ultimate Kombat Kodes above): Chameleon 78737-87465, Super Sub-Zero 53555-04552 and Triborg 82796-67984. Plus's program has them in the places UMK3's tables are, and the Ultimate Kombat Kodes list on the Kombat Kodes page has them in place of UMK3's three. The three kodes were checked against the tables in Plus's program; none was entered in the game (HBMAME runs Plus; not tried) |
| Auto Finishing Moves | All 157 moves in Plus's tables, with the game's own entry for each (see Auto Finishing Moves above): the 149 UMK3 has too (Plus's joystick sequences are not UMK3's, so the core never types them) and 8 of Plus's own: Ermac's Animality, Friendship and Babality, Classic Sub-Zero's Fatality 2, Friendship and Babality, Human Smoke's Fatality 1 and Friendship (Build 74). Their lines are on the OSD for Plus only (UMK3 and the other games do not show them, and their MRAs would answer one with "The winner has no such move"). Mileena's Fatality 1 is not in Plus's table: the OSD says "The winner has no such move". Plus's distance windows were measured in HBMAME: the 149 in Build 73, the 8 in Build 74 (every one was played in HBMAME at its edges through the core's player, and the core refuses the distances the game does). They are UMK3's, which Plus's code agrees with (every move's condition is the same routine as UMK3's), but for the 55 Close moves and Ermac's Animality, whose far edge is 68 pixels there (the game takes a Close move at 68 and not at 69). Seven of the 55 (Kano's Fatality 2 and Animality, Sonya's and Jax's Animality, Sheeva's Fatality 2, Shang Tsung's Fatality 1 and 2) start with a held button: the core holds it with Block, as in UMK3, so it does not hit the loser (Build 85; played close up in HBMAME) |
| Move List | Its own list, 25 fighters (see Move List above). It was written from the fan page, not played (HBMAME runs Plus; not tried). Compared with the game's own move tables for the 23 fighters UMK3 has, 101 of 113 inputs are the same and most of the rest are written differently (the page's Nightwolf Fatality 2 is `B B D HP`, the game's entry is `(HP) B B D`) |
| Fixed AI Difficulty | Yes: the level function is UMK3's, at the same place in the program; it has not been tried in play |
| Sound Options | Yes: the loop is UMK3's, and the hack's own copy of the same routine is changed too; neither was run |
| Cheats | No: the MAME collection has no cheats for the hack, and UMK3's were written for UMK3's program (two of its 21 rewrite program words that are different in Plus, and the rest were not tried on Plus in HBMAME), so the Cheats item is not shown |

Plus's own characters have no OSD items; its Move List shows them. Its own
Kombat Kodes are on the Plus VS Kodes page, its Ultimate Kombat Kodes on the
Kombat Kodes page.
