# Rampage World Tour

[Back to the main README](../README.md)

<img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Rampage_World_Tour.png" width="400"> <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Rampage_World_Tour_2.png" width="400">

MRA sets: rmpgwt (rev 1.3), with rev 1.1 in `_alternatives`.

<!-- extra-content: this section is copied from Extra-Content.md by tools/extra_content.py -->

## Extra content

One extra, the Cheats menu: 16 cheats in both sets (rev 1.3 and 1.1). The
core-wide extras apply to both. The game's secret and hidden levels are
part of normal play, not a menu, so there is nothing else to open from the
OSD. There is no Fixed AI Difficulty: the game never reads its COMPUTER
DIFFICULTY adjustment, so there is nothing to hold.

| Extra | What it does | Where in the OSD |
|---|---|---|
| Cheats | MAME's cheats, for each of the three players: Infinite Energy, Infinite Lives, Always be V.E.R.N., Become V.E.R.N. Now! and Game Over Now!; and Finish this Round Now!. Off in the test menus | Extras, Cheats |

The core-wide extras every game gets, and the other games' extras:
[Extra content](Extra-Content.md).

<!-- /extra-content -->

## OSD

The main page, in order: Video Settings; System Options (Dip Switches:
Bill Validator, Coinage, Coinage Source, Counters, Powerup Test, Service
Credit, Test Switch, Tilt; then Service Menu); Extras (Cheats, below);
Pause when OSD is Open; Reset and Reset and close OSD. The Dip Switches
start at MAME's settings. With Coinage Source
at CMOS (the default) the game takes its coinage from its own adjustments,
not from the Coinage switch.

## Controls

Jump, Punch, Kick; up to three players.

## Cheats

The Cheats item in the OSD (under Extras) lists the cheats of the set; switch on as many as you like. A cheat of kind On works for as long as it is on; a cheat of kind Once acts one time, when you switch it on, and switching it off and on again repeats it. The cheats come from the MAME cheat collection ([credits](../README.md#cheat-credits)). They are off while a test menu is selected (Service Mode, the Test button or the Test Switch DIP) and come back when it is left. The core takes up to 16 cheat units and 4 one-shot writes at once (a cheat is one unit), so with many cheats on at the same time the last ones are ignored.

| Menu name | MAME cheat | Kind | Not in |
|---|---|---|---|
| Finish this Round Now! | same | Once | - |
| P1 Always be V.E.R.N. | P1 Always play as V.E.R.N. | On | - |
| P1 Become V.E.R.N. Now! | P1 Transform into V.E.R.N. Now! | Once | - |
| P1 Game Over Now! | same | Once | - |
| P1 Infinite Energy | same | On | - |
| P1 Infinite Lives | same | On | - |
| P2 Always be V.E.R.N. | P2 Always play as V.E.R.N. | On | - |
| P2 Become V.E.R.N. Now! | P2 Transform into V.E.R.N. Now! | Once | - |
| P2 Game Over Now! | same | Once | - |
| P2 Infinite Energy | same | On | - |
| P2 Infinite Lives | same | On | - |
| P3 Always be V.E.R.N. | P3 Always play as V.E.R.N. | On | - |
| P3 Become V.E.R.N. Now! | P3 Transform into V.E.R.N. Now! | Once | - |
| P3 Game Over Now! | same | Once | - |
| P3 Infinite Energy | same | On | - |
| P3 Infinite Lives | same | On | - |

Both sets have all 16. They change RAM values only: the game's own values are substituted while a cheat is on, or written once by the Now! cheats. Become V.E.R.N. Now! and Game Over Now! of one player write the same value: use one at a time. Every cheat was checked against MAME's own cheat engine and the core's cheat logic was run in a simulator; none has been played on hardware yet.

## Notes

"OCTOPUS MENU" in the ROM is only the operator menu's internal name; the
game's secret and hidden levels are part of normal play, not a menu.

There is no Fixed AI Difficulty here, though the other Wolf Unit games have it.
The adjustment menu has a COMPUTER DIFFICULTY (1 to 10), but nothing in the
game reads it: the program has no call of the adjustment function that loads
its index (rev 1.3 and rev 1.1 alike), and in MAME the function was logged
over 6,000 frames of play (rev 1.3) without one call for it. The menu's setting
is stored and shown and does nothing, so there is nothing to hold and the core
has no option for it.
