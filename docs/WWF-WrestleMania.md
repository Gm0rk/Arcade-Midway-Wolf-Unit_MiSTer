# WWF WrestleMania

[Back to the main README](../README.md)

<img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/WWF_Wrestlemania.png" width="400"> <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/WWF_Wrestlemania_2.png" width="400">

MRA sets: wwfmania (rev 1.30), with rev 1.20, rev 1.1 and proto 2.01 in
`_alternatives`.

<!-- extra-content: this section is copied from Extra-Content.md by tools/extra_content.py -->

## Extra content

Two extras: Fixed AI Difficulty, in all four sets, and the Cheats menu: 42
entries on rev 1.30 and 40 on rev 1.20 and 1.1. The prototype 2.01 has no
cheats (its Cheats item is not shown). The core-wide extras apply to all
four sets. The Dip Switches also have
the Realtime Clock switch, which should stay at No because the game's
real-time clock is not emulated. The 12-press code in the credits does
nothing in the game, so the core does not offer it.

| Extra | What it does | Where in the OSD |
|---|---|---|
| Fixed AI Difficulty | Gives the game the level you pick, 1 (easiest) to 10, in place of its GAME DIFFICULTY adjustment (Service Mode; 5 by default), wherever the game reads it; Off (the default) leaves the adjustment as the operator set it. The computer's wrestlers still get tougher as you climb the ladder, from the level you pick. Set it before you press Start | Extras |
| Cheats | MAME's cheats: Infinite Energy and Drain All Energy Now! for each player (and for AI1), Instant Recover for each player, Infinite Time, Infinite Select Time, Hyper Speed, Buddy Mode, Instant Combo, No Block, Ring Out Match, Sans Ring, Enable Shadows, Move Names and Drone Meters on, Finish this Round Now!, a palette for each player (8 entries each) and Opponents at Once (1 to 3); Walk Anywhere and Walk Through Opponent on rev 1.30 only. Off in the test menus | Extras, Cheats |

The core-wide extras every game gets, and the other games' extras:
[Extra content](Extra-Content.md).

<!-- /extra-content -->

## OSD

The main page, in order: Video Settings; System Options (Dip Switches:
Bill Validator, Coinage, Coinage Source, Counters, Powerup Test, Realtime
Clock, Service Credit, Test Switch, Tilt; then Service Menu); Extras
(Cheats (below), not shown in the prototype 2.01, which has none; Fixed AI
Difficulty (below)); Pause when OSD is Open; Reset and Reset and close OSD.
The Dip Switches start at MAME's settings
(Country, not on the page, stays USA). With Coinage Source at CMOS (the
default) the game takes its coinage from its own adjustments, not from the
Coinage switch.

## Controls

Punch, Defense, Power Punch, Kick, Power Kick; two players.

## Cheats

The Cheats item in the OSD (under Extras) lists the cheats of the set; switch on as many as you like. A cheat of kind On works for as long as it is on; a cheat of kind Once acts one time, when you switch it on, and switching it off and on again repeats it. The cheats come from the MAME cheat collection ([credits](../README.md#cheat-credits)). They are off while a test menu is selected (Service Mode, the Test button or the Test Switch DIP) and come back when it is left. The core takes up to 16 cheat units and 4 one-shot writes at once (a cheat is one to 4 units), so with many cheats on at the same time the last ones are ignored.

| Menu name | MAME cheat | Kind | Not in |
|---|---|---|---|
| Buddy Mode | same | On | - |
| Drain All Energy Now! AI1 | same | Once | - |
| Drone Meters 'ON' | same | On | - |
| Enable Shadows | same | On | - |
| Finish this Round Now! | same | Once | - |
| Hyper Speed | same | On | - |
| Infinite Energy AI1 | same | On | - |
| Infinite Select Time | Infinite Character Selection Time | On | - |
| Infinite Time | same | On | - |
| Instant Combo | same | On | - |
| Move Names 'ON' | same | On | - |
| No Block | same | On | - |
| Opponents at Once: 1 | Select Number of Opponents at Once (All Rounds): 1 | On | - |
| Opponents at Once: 2 | Select Number of Opponents at Once (All Rounds): 2 | On | - |
| Opponents at Once: 3 | Select Number of Opponents at Once (All Rounds): 3 | On | - |
| P1 Drain All Energy Now! | same | Once | - |
| P1 Infinite Energy | same | On | - |
| P1 Instant Recover | same | On | - |
| P1 Invincible vs Punches | P1 Invincibility against many Punches | On | - |
| P1 Palette: +1 | P1 Select Palette: +1 | On | - |
| P1 Palette: +2 | P1 Select Palette: +2 | On | - |
| P1 Palette: +3 | P1 Select Palette: +3 | On | - |
| P1 Palette: +4 | P1 Select Palette: +4 | On | - |
| P1 Palette: +5 | P1 Select Palette: +5 | On | - |
| P1 Palette: +6 | P1 Select Palette: +6 | On | - |
| P1 Palette: +7 | P1 Select Palette: +7 | On | - |
| P1 Palette: Default | P1 Select Palette: Default | On | - |
| P2 Drain All Energy Now! | same | Once | - |
| P2 Infinite Energy | same | On | - |
| P2 Instant Recover | same | On | - |
| P2 Palette: +1 | P2 Select Palette: +1 | On | - |
| P2 Palette: +2 | P2 Select Palette: +2 | On | - |
| P2 Palette: +3 | P2 Select Palette: +3 | On | - |
| P2 Palette: +4 | P2 Select Palette: +4 | On | - |
| P2 Palette: +5 | P2 Select Palette: +5 | On | - |
| P2 Palette: +6 | P2 Select Palette: +6 | On | - |
| P2 Palette: +7 | P2 Select Palette: +7 | On | - |
| P2 Palette: Default | P2 Select Palette: Default | On | - |
| Ring Out Match | same | On | - |
| Sans Ring | same | On | - |
| Walk Anywhere | same | On | Rev 1.20 and rev 1.1 |
| Walk Through Opponent | same | On | Rev 1.20 and rev 1.1 |

Rev 1.30 has 42 entries, rev 1.20 and 1.1 have 40 (Walk Anywhere and Walk Through Opponent are not in their MAME files). The prototype 2.01 has none: its MAME file lists no cheats, and its Cheats item is greyed out. A cheat with options in the MAME file is one entry per option here (the palettes, Opponents at Once): switch on one per player, as two entries for the same setting would mix their values. P1 Invincible vs Punches, Walk Anywhere and Walk Through Opponent change an instruction of the program ROM; the core changes it only as the CPU fetches it, so the ROM checksums see the ROM unchanged. The others change the value the game reads from its RAM, or, for the Now! cheats, write it once. Buddy Mode, Drone Meters, Hyper Speed, Instant Combo, No Block, Ring Out Match and Sans Ring each control their own bit of the same two game words, so they can be on together. Infinite Time and Finish this Round Now! act on the same timer, and Drain All Energy Now! on the energy that Infinite Energy holds: use one at a time. Every cheat was checked against MAME's own cheat engine and the core's cheat logic was run in a simulator; none has been played on hardware yet.

## Fixed AI Difficulty

The game's **GAME DIFFICULTY** is an operator adjustment (Service Mode,
adjustments; 1 to 10, 5 by default).

**OSD -> Extras -> Fixed AI Difficulty** (Off, then 1 to 10; Off by default) gives the
game the level you pick in its place, so the computer's wrestlers fight at it
whatever the adjustment says. Off leaves the game on the adjustment. The
adjustment in Service Mode is not changed.

The game keeps its difficulty as an operator adjustment and reads it from
the CMOS through one function whenever it needs it; there is no copy in RAM
to hold. Where the game asks for it, the core answers with the level you
pick instead: it returns `MOVI level,A0` and a no-op for the call, as the Cheats
menu's ROM cheats and Attract Sound do (only when the game runs the
instruction, so the ROM's checksums stay as they are). The MRA tells the core
where those places are in each revision.

- **Places of the call:** two in each of the four sets (rev 1.30, 1.20, 1.1
  and the prototype 2.01). One is where the game works out an opponent's AI
  level at the start of a match: the game adds the opponent's own strength
  (it gets stronger as you climb the ladder) to a term from the difficulty
  (the level less 2, doubled) and keeps the sum from 0 to 29. The other uses
  the level in a later part of the match.
- **So the ladder is still there:** each opponent is stronger than the one
  before, from the level you pick; the option moves the whole ladder up or
  down.
- **When to set it:** in the OSD, before you press Start. A change in a game
  shows the next time the game reads the adjustment (the next match).
- It turns itself off while a test menu is selected (the Test button, Service
  Mode, or the Test Switch DIP set to On), like the cheats.
- **Not in attract mode** (Build 94): the attract mode's demo matches read
  the GAME DIFFICULTY too, and with the option on they played differently
  from the game's own. Now they get the adjustment as the operator set it.
  The core knows the attract mode by the game's state word, which is 1 for
  all of it (the MRA names the word for each set). A game you start plays
  at the level you pick from its first match: the game reads the difficulty
  when a match starts, in another state.
- It needs the MRAs of the same release as the core: the MRA names the calls
  and the state word.
- All four sets were run in MAME with the first call replaced by `MOVI
  level,A0` and a no-op: on the factory settings the game's call comes back
  with 5, and with the call replaced by 8 it comes back with 8. The second
  call was not reached in those runs (3,500 frames from a fresh CMOS), so it
  is replaced on the same pattern but not seen working.

## Notes

- The game keeps a real-time clock that is not emulated (MAME does not
  emulate it either): leave the Realtime Clock switch at No.
- A 12-press code during the credits sets a flag in the game, but nothing
  in the game reads it, so the core does not offer it.
