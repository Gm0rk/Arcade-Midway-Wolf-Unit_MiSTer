# Mortal Kombat 3

[Back to the main README](../README.md)

<img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Mortal_Kombat_3.png" width="400"> <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Mortal_Kombat_3_2.png" width="400">

MRA sets: mk3 (rev 2.1), with rev 2.0, rev 1.0 and rev 1 chip label p4.0
in `_alternatives`. Use the MRAs of the same release as the core: they tell
it where the game keeps its state and which finishing moves the set has.

## Contents

- [Extra content](#extra-content)
- [OSD](#osd)
- [Controls](#controls)
- [Cheats](#cheats)
- [EJB Menu](#ejb-menu)
- [Kombat Kodes](#kombat-kodes)
- [Ultimate Kombat Kode](#ultimate-kombat-kode)
- [Move List](#move-list)
- [Auto Finishing Moves](#auto-finishing-moves)
- [Fixed AI Difficulty](#fixed-ai-difficulty)
- [Sound Options](#sound-options)

<!-- extra-content: this section is copied from Extra-Content.md by tools/extra_content.py -->

## Extra content

In every revision (2.1, 2.0, 1.0, p4.0): the EJB Menu, 20 Kombat Kodes (19
plus the Ultimate Kombat Kode), a Move List for 15 fighters, the
Auto Finishing Moves, Fixed AI Difficulty, Sound Options and Cheats (15 on rev 2.1,
8 on the older revisions).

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

The core-wide extras every game gets, and the other games' extras:
[Extra content](Extra-Content.md).

<!-- /extra-content -->

## OSD

The main page, in order:

- Video Settings
- Sound Options: Attract Sound (below)
- System Options: Dip Switches (Attract Sound, Bill Validator, Blood,
  Coinage, Coinage Source, Counters, Service Credit, Test Switch, Tilt,
  Violence), Service Menu
- Extras: Auto Finishing Moves (below), Cheats (below), Fixed AI
  Difficulty (below), Kombat Kodes (below), Move List (below), Open EJB
  Menu (Attract Mode)
- Pause when OSD is Open
- Reset, Reset and close OSD

The Dip Switches start at MAME's settings (Powerup Test, not on the page,
stays Off). With Coinage Source at CMOS
(the default) the game takes its coinage from its own adjustments, not
from the Coinage switch. The Service Menu is the Test Switch: it opens the
game's operator menu, as the Test button does.

The pages opened from Extras (Auto Finishing Moves, Kombat Kodes)
go back to the main menu with Back, not to Extras: the OSD has only one
level of Back.

## Controls

High Punch, Low Punch, High Kick, Low Kick, Block, Run; two players.

## Cheats

The Cheats item in the OSD (under Extras) lists the cheats of the set; switch on as many as you like. A cheat of kind On works for as long as it is on; a cheat of kind Once acts one time, when you switch it on, and switching it off and on again repeats it. The cheats come from the MAME cheat collection ([credits](../README.md#cheat-credits)). They are off while a test menu is selected (Service Mode, the Test button or the Test Switch DIP) and come back when it is left. The core takes up to 16 cheat units and 4 one-shot writes at once (a cheat is one to 3 units), so with many cheats on at the same time the last ones are ignored.

| Menu name | MAME cheat | Kind | Not in |
|---|---|---|---|
| Always Play Galaxian | Always Play Galaxian Before Match | On | - |
| Animality Needs No Mercy | Animality Doesn't Need Mercy | On | Rev 2.0, rev 1.0 and p4.0 |
| Bloody Floors | same | On | Rev 2.0, rev 1.0 and p4.0 |
| CPU Won't Avoid or Block | CPU Players Don't Avoid or Block Your Attacks | On | Rev 2.0, rev 1.0 and p4.0 |
| Hit Anywhere (P1 + P2) | Hit Anywhere (Both Players) | On | Rev 2.0, rev 1.0 and p4.0 |
| Infinite Time | same | On | - |
| No Friend/Babality Limits | No Friendship/Babality Restrictions | On | Rev 2.0, rev 1.0 and p4.0 |
| P1 Drain all Energy Now! | same | Once | - |
| P1 Infinite Energy | same | On | - |
| P1 Infinite Turbo | same | On | - |
| P2 Drain all Energy Now! | same | Once | - |
| P2 Infinite Energy | same | On | - |
| P2 Infinite Turbo | same | On | - |
| Smoke on Character Select | Enable Smoke On Character Select Screen | On | Rev 2.0, rev 1.0 and p4.0 |
| Smoke's Flipping Portrait | Always See Smoke's Flipping Portrait | On | Rev 2.0, rev 1.0 and p4.0 |

Rev 2.1 has all 15. Rev 2.0, 1.0 and p4.0 have 8, the ones their own MAME files have (the other seven are not in those files). Seven more MAME cheats (Select Perm Fatality Type, Finish Him/Her After Every Round, Player Takes All Damage, Ultimate Kombat Code Always Correct, Shang Tsung Easy Morph into, Attract Mode Volume Never Decreases and Easily activate the hidden EJB menu) are not offered. Infinite Time, Hit Anywhere, Animality Needs No Mercy, Smoke on Character Select, Smoke's Flipping Portrait, Bloody Floors and CPU Won't Avoid or Block change an instruction of the program ROM; the core changes it only as the CPU fetches it, so the ROM checksums see the ROM unchanged. The others change the value the game reads from its RAM, or, for the Now! cheats, write it once. P1 and P2 Drain all Energy Now! act on the energy that Infinite Energy holds, so switch Infinite Energy off to use them. All 15 switched on at once need more than 16 units, so the last ones are ignored. Every cheat was checked against MAME's own cheat engine and the core's cheat logic was run in a simulator; none has been played on hardware yet.

## EJB Menu

The developers' test menu, in every revision. OSD Extras, "Open EJB
Menu (Attract Mode)" while the game is in attract mode (by hand: P1 Block
x5, P2 Block x10, P1 Block x3, P2 Block x1, P1 Block x2, P2 Block x2, P1
Block x3, P2 Block x3). It adds extra audits, the full credits, Character
Endings, the "Penacho/Miller" Galaga-style game and SMOKE / UN-SMOKE
(Smoke playable or not). Revisions 1.0 and p4.0 have an unfinished "Hello"
screen in place of the credits.

## Kombat Kodes

On the VS screen before a two-player fight each player steps three icons
with Low Punch, Block and Low Kick; the six digits (player 1's three, then
player 2's) switch something on for the fight. The OSD page "Kombat Kodes" (under
Extras) enters them for you: its "Fight and Messages" page has the Fight kodes, the
Round 1 Winner Battles and the Messages, each under its heading, and the
Kombat Kodes page itself lists the Ultimate Kombat Kode under its heading
(Back from either returns to the main menu). MK3 has no Kombat Zone (stage)
kodes; UMK3 added them.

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
a VS screen kode is on for that fight, and the Ultimate Kombat Kode is in the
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
| 460-460 | Randper Kombat (fighters morph at random) |
| 985-125 | Psycho Kombat: Dark and Randper Kombat, flickering powerbars, unlimited run, no blocking, fast uppercut recovery |
| 033-000 / 000-033 | Player 1 / player 2 half power |
| 707-000 / 000-707 | Player 1 / player 2 quarter power |
| 642-468 | "You are entering the Land of Rellim": the hidden Galaga-style game |
| 969-141 / 033-564 / 769-342 / 205-205 | The winner of the round battles Motaro / Shao Kahn / Noob Saibot / Smoke |
| 987-666, 282-282, 123-926 | Messages: "Hold flippers during casino run", "No Fear = EB button, skydive, max countdown", "There is no knowledge that is not power" |

## Ultimate Kombat Kode

At game over, while Smoke is still locked, the game asks for the Ultimate
Kombat Kode: ten icons, each player stepping five with High Punch, Low
Punch, Block, Low Kick and High Kick. Pick it under Ultimate Kombat Kodes
on the Kombat Kodes page before the game ends and the core enters it on that
screen; Smoke becomes playable and the game keeps that in its CMOS (use OSD "Save Settings" to
keep it on the SD card). Once Smoke is unlocked the game stops asking, and
a kode picked then just waits.

| Kode | Unlocks |
|---|---|
| 10902-22234 | Smoke |

The EJB Menu's SMOKE item unlocks Smoke too (UN-SMOKE locks him again, as
does a factory reset before revision 2.1).

## Move List

OSD "Move List": Off or On. On, the core shows a fighter's moves over the
MK3 logo, and the game waits while the window is up. Left and right on
either player's controller step through the fighters in alphabetical
order (hold the direction to keep stepping; after the last fighter it
comes round to the first). Open the OSD and set the option back to Off to
play on. The window lists:

- Special moves (with Shang Tsung's morphs), from MAME's command list
- Finishing moves, by type (Fatalities, Stage Fatality, Friendship,
  Babality, Mercy, then Animality), each with its input (what to press,
  in the notation below) and how far to stand (see Distances below)

The moves are the set's: revision 2.x or revision 1.x (1.0, p4.0), as
the MRA's finishing moves table says.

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

- Stage Fatality: on the Subway, The Pit 3 or the Bell Tower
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
  and from then on until the move is in, your own controls are off: the
  fighter stays where the move started (Build 84). The window is the game's
  own, to the pixel (the move's condition in the game's code, or measured in
  MAME where the code has none), so the core starts a move only where the
  game takes it. Up to Build 83 the window was 9 pixels wider each side, and a
  move started there went in as an ordinary attack that ended the FINISH HIM.
  A move whose input starts by holding a punch or kick (Kano's Fatality 2
  and Animality, Sonya's and Jax's Animality, Sheeva's Fatality 2, Shang
  Tsung's Fatality 1, 2 and Animality; revisions 2.0 and 2.1 also
  Nightwolf's Fatality 2 and Kabal's Animality) is pressed with Block (let go
  after 4 frames from Build 89, so you can still walk), so the press does not
  hit the loser (Build 85; before it, the Close ones never
  worked: the punch or kick ended the FINISH HIM)
- "FINISH HIM is over: the move stays set": FINISH HIM ran out while the core
  was entering the move. If that happens, or the winner drifts out of the
  move's distance while the move is entered, the core lets go of the controls
  and stops (a held button cannot be left down) and the move stays set: it
  starts again when the winner is back in range, or at the next FINISH HIM
- "The winner has no such move": the winner's game has no such move (the
  Mercy of Cyrax on MK3 1.0 and p4.0; in the Plus hack, a move its game
  does not have); the move stays set for a later winner

An MRA without the move's entry in the game's table types
the sequence instead; with no window to wait for, the core types it once as
soon as FINISH HIM starts.

Distances (on the OSD lines and in the Move List's Distance column; between
the fighters, the screen is 400 pixels wide):

| Word | Where the winner stands |
|---|---|
| Close | next to the opponent (80 pixels or nearer) |
| Sweep | where a sweep reaches (about 90-130) |
| Outside sweep | just out of sweep reach (about 130-165) |
| Half screen | about a jump away (about 165-260) |
| Full screen | farther |

Two words joined by a dash are a range from the first to the second
(Close-sweep: close or at sweep distance; Sweep-half: anywhere from sweep
to half screen). Not close is sweep distance or farther, Past sweep is
outside sweep or farther, Half or full is half screen or farther, and
Anywhere is any distance.

The moves come from the game's own move tables. Revisions 2.0 and 2.1
have the same moves as Ultimate MK3; revision 1.0 and the p4.0 chip set
have older ones: other fatalities, the same Stage Fatality for everybody,
a Babality for Kano only (the game's tables have one for Jax too, on a held Low Kick, that the core does not enter), no Friendships (the game has them switched off),
a Mercy that also works from sweep distance, and no Mercy (so no Animality)
for Cyrax: his page has no Mercy line, and a Mercy picked when he wins
brings a message instead.

## Fixed AI Difficulty

The game keeps the CPU opponent's difficulty as a **level from 0 (easiest)
to 9**, and the CPU's behaviour follows it. A 1-player game starts at the
level the game's own settings give (on the default settings, 0 in
revisions 2.1 and 2.0 and 3 in revisions 1.0 and p4.0). The game raises the
level after every match you win (by 1 on those settings) and changes it
after one you lose, so the CPU gets harder as you go.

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
- **Not in attract mode** (Build 93): the attract mode's demo fights set a
  level of their own (5) and keep it, so they play as the game made them. A
  game you start still plays every fight at the chosen level: the game sets
  the level on the fighter select screen.
- **Motaro and Shao Kahn do not follow it:** the game's code for them never
  reads the level, so they play the same at every setting (measured in
  Ultimate Mortal Kombat 3; the program of every MK3 revision has the same
  code, but it was not played in MAME). Making them hesitate to follow the
  setting was tried (Build 75) and taken out again (Build 76): they stop in
  whatever pose they are in.
- The option turns itself off while a test menu is selected (the Test
  button, Service Menu, or the Test Switch DIP set to On), as the menu's RAM
  test writes patterns over the game's memory.
- It needs the MRAs of the same release as the core: the MRA tells the core
  where the game keeps the level.

## Sound Options

OSD page "Sound Options" has one option, **Attract Sound**: Default or
Always On. The page says "Reset to Apply Changes": the option is read when
the game is reset (the OSD's Reset or Reset and close OSD), so a change does
nothing until then.

This is not the Attract Sound DIP of the Dip Switches (On / Off), which
decides whether the attract mode has any sound: it is On by default, and with
it Off the game is silent from the start. With the DIP On the game plays its
sound in attract mode and, after the attract screens have been through their loop four times,
about 28 minutes, turns the sound down for good and
keeps it down until a coin goes in. **Default** is the game's own way.
**Always On** keeps the sound from ever being turned down, however long the
attract mode runs.

- It does what MAME's cheat "Attract Mode Volume Never Decreases" does (MAME
  has it for revision 2.1 only): the game counts its trips through the
  attract screens and the option keeps the count from ever running out. The
  core changes the one instruction that decides it, as a cheat does: only
  when the game runs it, so the ROM and its checksums stay as they are.
- It works in every revision (2.1, 2.0, 1.0, p4.0): the core finds the
  instruction in each program ROM by its code, and the MRA tells the core
  where it is. Revision 2.1 was run in MAME with and without the change (the
  sound is turned down at the 28th minute without it and plays on with it);
  the other revisions have the same code and were not run.
- It is off while a test menu is selected (the Test button, Service Menu or
  the Test Switch DIP set to On), like the cheats.
