# Simulation

Verilator 5. None of these folders is part of the core's file list.

## `dma/` - blitter against MAME's code

`mame_dma.h` is MAME 0.289's `dma_w` / `dma_draw` with the template
arguments made run-time arguments. `tb_dma.cpp` drives `rtl/wunit_dma.sv`
through its register interface with random blits (every mode, 1-8 bpp,
skip compression, start / end skip in both forms, scaling, X/Y flip, both
clip banks, out-of-range offsets), a graphics ROM with random latency and a
model of the VRAM controller reading the row buffer, then compares the frame
store and the completion time with MAME's.

```
make && ./obj_dir/Vwunit_dma 3000 1              # tests, seed
./obj_dir/Vwunit_dma replay <seed> <18 registers> # one blit, as a failure prints it
```

## `board/` - the whole board

`sim_top.sv` is the board, the DCS sound board and the real SDRAM
controller; `tb_board.cpp` adds an SDRAM chip model on the controller's
pins, a DDR3 bridge model and video capture. Frames come out as MAME's
`screen:pixels()` does, so `tools/frame_compare.py` compares them directly.

```
python3 tools/wunit_roms.py --mame MAME_SRC --roms ROMDIR --out simroms umk3
make -C sim/board
sim/board/obj_dir/Vsim_top simroms umk3 out/umk3 1,60,120,150,200 -press 150:in0:0010:5
sim/board/run_ref.sh wtunit ROMDIR ref umk3 1,60,120,150,200 150:IN0:0010:5
python3 tools/frame_compare.py --scan out/umk3 ref/umk3
```

Frame numbers line up with MAME's frame notifier (simulator frame n = MAME
frame n). `altsyncram.sv` is a behavioural model of the one megafunction the
core instantiates.

Build 102: the SDRAM model is a 64 MB chip (10 column bits; the controller
sends address bit 25 as column bit 9), so the sets bigger than 32 MB run:
Mortal Kombat Trilogy (Arcade Backport). Its image and .cfg come from
`tools/trilogy.py --bench`, whose .cfg also gives `prog_lo` (the 2 MB
program's lower MB) and `snd_hi` (sound ROMs U6-U9); the reference is a
HBMAME build with `tools/hbmame_trilogy.patch`:

```
python3 tools/trilogy.py --zip HBMAMEDIR/umk3.zip --out /tmp/mra --bench simroms
sim/board/obj_dir/Vsim_top simroms mk3trlgy out 100,300,500,700,900,1100,1300,1400 -press 200:in0:0010:5
sim/board/run_ref.sh hbmame ROMDIR ref mk3trlgy 100,300,500,700,900,1100,1300,1400 200:IN0:0010:5
python3 tools/frame_compare.py --scan out ref/mk3trlgy
```

Build 117: its RC2 is `mk3trlgy_rc2` for the bench (`tools/trilogy.py --zip
RC2/mk3trlgy.zip --bench simroms`; from Build 123 without the security PIC,
which the core does not read); the HBMAME build runs it as `mk3trlgy` from a
zip that has the PIC (the one in the kit's `hbmame` folder).

Build 104: the .cfg also has the set's state variable, CPU level word and
attract units, so `-level`, `-lvlfile` and `-attract` work on it, and
`tools/wolf_cheats.py mk3trlgy NAME ...` gives `-cheat` its units.

Build 108: it also gives `alt`, the Spear Voice Fix's patched copy of the
top MB (0x1E02000), so `-alt` runs it.

When a picture goes wrong in the simulator but not in MAME:

- `-buslog FILE A B` logs the CPU's palette, blitter register, sound latch
  and UMK3 palette-ring writes in frames A-B, each with the time into the
  frame and the PC, plus the blitter's interrupt (with the CPU's cycle debt)
  and the moment it has drawn; `tools/lua/bus_log.lua` writes the same from
  MAME
- `-pctrace FILE -pcframes A B` lists the PC of every instruction (and
  interrupt) retired in frames A-B; MAME's debugger gives the matching list
  (`-debug -debugger none`, `trace FILE,maincpu` from a Lua frame notifier)
- `-nopalring` leaves out the UMK3 palette-ring penalty, to compare with a
  MAME run under `WU_NO_UMK3_HACK`
- Build 114: the .cfg's `ring` (from `tools/wunit_roms.py`, `tools/pal_ring.py`)
  is the main RAM word of the ring's first pointer word, where the board
  charges the penalty and `-buslog` logs the ring (`ring 0` the out pointer's
  low word, `ring 2` the in pointer's): 106A06 on UMK3 (absent: the same),
  10869A on WaveNet; `-ringlog W` logs the ring at word W instead (to see
  WaveNet's ring with the penalty left at UMK3's place, as up to Build 113)
- Build 114: `-v57` runs the OSD's 57 Hz frame (277 lines, the CPU and the
  blitter scaled up to keep the game's speed); the frame numbers still count
  frames

The OSD's hidden-menu items: `-code F` enters the game's hidden menu code
from frame F (EJB Menu, Secret Midway Menu), `-alt` runs the patched
program copy (UMK3's Spear Voice Fix: the voice fix and the
EJB Character Endings; the core always runs a set's copy from Build 112, the
bench only with `-alt`; `wunit_roms.py` adds the copy to the image and its
place to the .cfg). `-kode N@F` picks Kombat Kode N at frame F
(N is the kode player's index, the order of the OSD's "Kombat Kodes" lines,
as `tools/kombat_kodes.py --core` lists them); the player waits for its screen
through the state variable in the .cfg (`kode_state`) and the run prints its
OSD messages. `-plus` gives the player UMK3 Plus's kodes (the Ultimate Kombat
Kodes, 47-49, are Plus's own three, and 51-66 its VS kodes, the OSD's Plus VS
Kodes page: pass it for the `umk3p` set). `-kode-clear F` picks Clear Kombat Kode at
frame F (the player drops a kode that is waiting or being entered and says
so). The kode screens need a game in progress, so give the presses
too: MAME's frame numbers carry over (a fresh CMOS wants a button at frame
400, then coins, starts and the fighters, e.g. `-press 1300:in2:0001:5`).

`-level N` turns the OSD's Fixed AI Difficulty on at level N (0-9; MK3 and
UMK3 sets: the .cfg's `lvl_word` is the game's CPU level word, as
`tools/ai_level.py` finds it). `-lvlfile FILE` lists every write to that word
as the SDRAM takes it (`fFRAME VALUE`, after the board's replacement), with or
without `-level`, so a run with the option on and one without show the
game's own levels and the held one. The writes that matter come at the power-on
RAM clear and when a game starts, so give the presses too (a fresh CMOS: a
button at frame 400, coins, then the start button and the fighters).

`-aidiff N` turns the OSD's Fixed AI Difficulty on at level N (1-10) on Open
Ice, WWF and the Hangtimes: the set's `.cfg` `level_site0` to `level_site3` are the
index in the program ROM of the CALLAs of the game's difficulty adjustment that
the board answers with `MOVI N,A0` / `NOP` (`tools/ai_level.py sites()`); `-rdlog` on
a site's three words shows the words the CPU fetches. Open Ice's game start
(about 1.2 s of host time per frame, so about 20 minutes):
`Vsim_top simroms openice out 1000 -aidiff 7 -press 450:in0:0010:5 -press
700:in2:0001:5 -press 740:in2:0001:5 -press 800:in2:0004:5 -rdlog rd.txt FFB6D5E
FFB6D60 780 1000` logs the three fetches at frame 801 as `09c0`, `0007`, `0300`;
without `-aidiff` they are the CALLA's `0d5f`, `9fd0`, `ffd7`.

`-wav FILE` writes the sound board's DAC words (16-bit mono, 31250 Hz).
`tools/dcs_trace.py dac` compares them with MAME's (`tools/lua/dcs_trace.lua`
with `DCS_DAC`, same presses): the streams agree word for word as long as
the 34010 sends its sound commands in the same half buffer as MAME's.

The cheat engine on the board: `-cheat F:FILE` sends the cheat units in FILE
(one MRA hex string per line; `tools/wolf_cheats.py SET [NAME ...]` writes them)
at frame F, as Main_MiSTer does (ROM index 255); `-cheatmenu A:B` has the
cheats off in frames A-B, as with a test menu selected. Every one-shot write
the board makes is checked in the SDRAM and in the cache (the run exits with 2
when a word is wrong). `-rdlog FILE LO HI [F0 F1]` logs every CPU read of the
words LO-HI (hex word addresses) with the PC, the word the CPU got and, for
main RAM, the word the SDRAM holds; `-rdnofetch` leaves out the program ROM's
instruction fetches. `-attract F[:A0:W0[:A1:W1]]` switches the attract units
(OSD Sound Options, Attract Sound Always On) on from frame F: the units
are the set's `.cfg` `attract_a0` / `attract_w0`, `attract_a1` / `attract_w1`
(the word's index in the program ROM and the word it becomes, hex) unless
given. `-stage F:A:K:R:U` switches Stage Order: Random on from frame F (the
stage site at program ROM index A, kind K, register R, U 1 for UMK3's list).
`check_cheats.py ROMDIR` runs the five scenarios (`poke`, `held`,
`rom`, `attract`, `stage`) on Rampage and MK3 and checks them (`wunit_roms.py` makes
the images). `stage` (Build 87) puts a one-word site on the boot's RAM-clear
store (fetched 25,000 times in two frames: every fetch a MOVK / CLR of an MK3
stage, never the one before, all 13 come up) and a three-word one on its MOVI:

```
python3 sim/board/check_cheats.py simroms [poke|held|rom|attract|stage ...]
```

## `cheat/` - the cheat engine on its own

`tb_cheat.cpp` drives `rtl/wunit_cheat.sv` the way Main_MiSTer's transfer
does: directed checks of the rules in the file's header (RAM units on any
read, ROM units on instruction fetches only, masks, ORed units, the capacity,
one-shot writes that fire once, the two attract units: fetches only, at_en and
en, a unit with word 0 unused; the stage site of Build 87: both kinds, both
lists, 3,000 fights each: every stage of the list comes up, never the same
twice in a row, held while the fetch waits, other registers, data reads and
neighbours untouched), then random transfers and random attract
units against a model of the same rules.

```
make && ./obj_dir/Vwunit_cheat [seed [rounds]]
```

## `dcs/` - the sound board against MAME's DSP

`tb_dcs.cpp` runs the DCS board (`rtl/dcs_audio.sv`, `rtl/adsp2105`) on its
own: the sound ROMs from the set's ROM image behind a fixed-latency channel
0, and the host side (latch writes, resets) played back from MAME, each at
the same instruction as there. `run_ref.sh` makes MAME trace the DSP from
power-on (`tools/lua/dcs_trace.lua`: every instruction with the registers
before it), drops the main loop's waits for the DAC buffer on the way (they
are most of the trace; the simulator drops them the same way, `-raw` keeps
them on both sides for short runs) and writes the events. `tools/dcs_trace.py
compare` then checks the simulator's trace instruction by instruction, every
register included, `dac` the DAC words.

Build 102: `-hi ADDR` gives the image's place of sound ROMs U6-U9 (hex byte
address; Mortal Kombat Trilogy's image from `tools/trilogy.py --bench` has
them at 2800000): banks 1024-2047 then come from there, as on the core. The
bench's image is 64 MB (it was cut to 32 MB). The game first reads U8 for
command 2AF8 (frame 687 of an attract run); `DCS_INJECT_LIST=150:11000`
(2AF8 in decimal) sends it at frame 150 so a short exact run covers it:

```
DCS_INJECT_LIST=150:11000 sim/dcs/run_ref.sh HBMAME ROMDIR mk3trlgy ref/dcs 240 0
sim/dcs/obj_dir/Vdcs_audio simroms/mk3trlgy.rom ref/dcs/events.txt out/dcs.txt -samples out/dac.txt -hi 2800000 -n LINES
```

(`LINES`: the line count of `ref/dcs/ref.txt`.)

`-host FILE` plays the host side by time instead, from a MAME run without
the trace (`dcs_trace.lua` with only `DCS_HOST` and `DCS_DAC`, full speed):
the way to check minutes of game sound. Commands then reach the DSP at
nearly, not exactly, MAME's instruction, so one that lands on the edge of
the main loop's check can be taken a half buffer apart.

```
sim/dcs/run_ref.sh wtunit ROMDIR mk3 ref/dcs 560 500 400:IN0:0010:5,500:IN2:0001:5
make -C sim/dcs
sim/dcs/obj_dir/Vdcs_audio simroms/mk3.rom ref/dcs/events.txt out/dcs.txt -samples out/dac.txt
python3 tools/dcs_trace.py compare ref/dcs/ref.txt out/dcs.txt
python3 tools/dcs_trace.py dac ref/dcs/dac.txt out/dac.txt
```

`run_ref.sh` arguments: end frame, the frame from which MAME logs every
register (before it only the latch, about five times faster; the PCs are
compared all the way), presses as `WU_PRESS`. MAME traces about 250,000
instructions a second (50,000 with the registers), so an emulated second of
the 10 MHz DSP takes a minute or more.

## `finish/` - the finishing move player

`tb_finish.cpp` runs `rtl/wunit_finish.sv` on its own: it writes a FINISH
HIM into the player through main RAM writes as the game makes them (state
variable, the player blocks, the fighters' objects and X positions, the
FINISH HIM state), picks a move and prints what the player then holds on
IN0 / IN1, one line a frame, and its OSD messages. `tools/finishing_moves.py
--mame ... --rtl sim/finish/obj_dir/Vwunit_finish` plays those frames in
MAME at the FINISH HIM of a real game (`tools/lua/finishing_moves.lua`) and
reads the game's result, for every move of a set, with either player
winning.

Since Build 54 a pick arms the move: it plays at the winner's FINISH HIM, not
at the pick. By default the bench picks with FINISH HIM already running and
stops as soon as the player is idle (the lines are those of the pick at the
FINISH HIM, as before); `-fhat F` picks first and starts FINISH HIM F frames
later, `-wait N` goes on for up to N idle frames (a move set waits for its
FINISH HIM, the winner's distance, a retry), `-clear F` uses the OSD's Clear
line F frames after the pick, `-maxf N` ends the run after N frames, and
`-opt` different from the winner's fighter (`-char`) picks another fighter's
move than the winner's. The last line (`-cfg` runs) says `armed 0 / 1`: whether
a move is still set.

```
make -C sim/finish
sim/finish/obj_dir/Vwunit_finish -umk3 -opt 8 -char 15 -slot 0      # Kitana, Fatality 1
python3 tools/finishing_moves.py --mame wtunit ROMDIR umk3 out/finish --dists label \
        --rtl sim/finish/obj_dir/Vwunit_finish
```

`-opt` is the OSD's character option (its alphabetical list), `-char` the
winner's character as the game numbers it (`tools/finishing_moves.py`'s
`CHARS`), `-slot` the move (0-5, 6 the Mercy); `-table`, `-winner 2`,
`-left` (the winner faces left), `-nofinish` and `-kstate` change the rest.

Direct finishers (Build 47): `-cfg FILE` gives the bench an MRA's
configuration bytes (1056 of them: the flags in byte 15, the sites from byte
32 on; `-table` defaults to byte 14), and the lines then say `patch on WWWWW`
and `patch off` when the player turns the board's one-word ROM read patch
on (word WWWWW) and off. `-take F` has the game start the move F frames
later (it writes the finishing move type), `-noise F` has it write other
words, `-reset F` resets the core with the patch on, `-nosite` takes the
picked move's site away and `-only` makes the set direct finishers only.
`check_direct.py` runs every move of every MK3 / UMK3 MRA in `mra/` through
the bench in these ways, both ways round, and compares the lines with a model
of the player it holds (72,594 runs since Build 74, no ROMs needed):

```
python3 sim/finish/check_direct.py [BENCH] [MRA_DIR]
```

Arming (Build 54): the model in `check_direct.py` is a frame-level model of the
whole player (`Player`: set, waiting for the FINISH HIM, the winner's fighter,
the window, the program, the game taking or not taking the move, retries in UMK3
Plus and in a set with the gate off, the Clear line); the runs cover the move set before
FINISH HIM, set with none running, picked at a winner out of the window who walks
in or never does, picked for another fighter than the winner, cleared while it
waits and while it plays, FINISH HIM ending while it waits or plays, and the
game taking or not taking it (71,810 runs for the 8 MRAs in Build 72). Build 61 adds `-wins N` (the
loser's rounds won, default 1): with 0 the Mercy waits (message 14, once in a FINISH HIM)
in a set whose windows hold and every other move plays. UMK3 Plus (Build 72: config byte 15
bit 3 sets `fd_plus`; bit 2, the gate, is set in its MRA now) has the UMK3 windows (exact since Build 84, as every set's;
measured in HBMAME, `gate_plus()`), its 55 Close
moves ending at 68 pixels (`plus_close_q`, `PLUS_HI`), tries a refused move again in the window
and enters the Mercy whatever `-wins` says. Build 74: UMK3 Plus's own 8 moves (table 3 in `finishing_moves.py`;
`plus_only_q` in the vh: the player takes them only with `fd_plus`, and answers them with message 8 in any other
set) are in the Plus MRA's sites, run with the rest, and the other MRAs are checked to say "no such move" for them
(72,594 runs for the 8 MRAs). Build 113: the Juggernauts, Tournament Edition and WaveNet MRAs have the gate
on too (their moves' conditions are rev 1.2's), so their runs are checked against UMK3's windows (133,980 runs
for the 11 MK3 / UMK3 MRAs); `check_replay.py` runs them in HBMAME (`umk3j`, `umk3te42`, `umk3wn`).

The distance gate (Build 50): the player refuses a move whose window (the set's
flag, MRA config byte 15 bit 2; the window from `rtl/wunit_finish_moves.vh`) the
fighters' X distance is outside, with message 10 (too close) or 11 (too far), and
stops with the same message if they drift out while it plays or with message 4 if
FINISH HIM ends. `-dist D` sets the distance the fighters start at (default 100), `-ends F`
makes FINISH HIM end F frames after the player starts, `-walk F D` has the winner
at distance D from frame F on, and `-nogate` ignores the flag. `check_direct.py` covers both sides of
each window edge, FINISH HIM ending, walks out of range, a site with no window and
`-nogate`. Build 84: the bench also looks at `mask0` / `mask1` every clock (the
winner's own controls held off while the program plays, and only then, on the
winner's side) and exits with 3 if one is wrong, which fails `check_direct.py`
(74,934 runs for the 8 MRAs). `-replay FILE` replays a recorded RAM write
trace (`FM_DUMP` in the harness) through the same tracker, and
`check_replay.py` compares its game-state view (FINISH HIM, characters,
energies, X positions, and from Build 61 whether each fighter has won a round)
with the game's own in MAME over a whole game:

```
python3 sim/finish/check_replay.py WTUNIT ROMDIR SET [BENCH] [--winner N] [--char C] [--scenario f|m] [--slot S] [--dist D] [--typed on] [--arm on] [--keep DIR]
```

`--arm on` (Build 54) has the player pick the move on the replay's first frame instead,
long before the fight, and checks that it starts on the first frame the game's own
state allows (FINISH HIM, one fighter's energy 0, the winner the picked fighter, the
fighters' distance inside the window for a gated direct move; the Mercy also the loser
having won a round). The Mercy is played in `--scenario m` (round 3 of a 1-1 match,
where the game takes it); in `--scenario f` (a 2-0 match) the game refuses it even
typed, and the player must not start it (message 14, the move stays set).

Build 89, the fighters' processes: with a 1064-byte `-cfg` (an MRA from Build 89 on,
bytes 1056-1061 the dizzy and stance loops, `tools/finish_ready.py`) the bench keeps
the fighters' processes in the player blocks' words 4-5 and writes their resume
addresses (process words 0Eh-0Fh): the loser dizzy and the winner standing from the
start, or from frame F on with `-dizzy F` / `-stance F` (before: knocked back, getting
over the last hit); `-noready` leaves the loops out, as an older MRA. The model has the
start rule (a move that is not a charge waits for the loser dizzy and the winner in the
window, a charge for the winner to have stood), the READY step and the masks (all the
winner's controls once taken, only the buttons while a charge holds its button before
its READY); the new runs: knocked back, getting over the hit, both, FINISH HIM ending
while the loser is knocked back, no loops, no site, and a winner out of the window
walking in during a charge (91,092 runs for the 8 MRAs; Build 106: 132,180 for the 11 MRAs that
have a finishing move table, a set without one, Mortal Kombat Trilogy, is passed over). `check_replay.py --arm on`
takes the start from the game's own processes too (the harness's `FM_DUMP` has the
process words). `tools/finishing_moves.py --ready` plays READY in MAME with a player who
walks (`FM_SCENARIO=r` of the harness, below).

The same frames play in MAME with the direct finishers too: `finishing_moves.py
--mame ... --rtl BENCH --cfg CONFIG_FILE` (`CONFIG_FILE` the 1056 config bytes
of the set's MRA) has the harness (`tools/lua/finishing_moves.lua`) read the
site's program ROM word as 0 from `patch on` to `patch off`, as the board does,
and stop the player when the game writes the finishing move type. MAME then
shows whether the game's own matcher, distance condition and handler take the
move; what it cannot show is the core's SDRAM read path or its real timing.
With the config's gate flag set, `--gate on` makes the harness refuse a move the
core's gate refuses (a run the gate lets through is played and the game's verdict
compared), and `--gate probe` plays every run and writes `gate.txt`: runs where
the gate refuses a move the game takes are flagged FALSE REFUSAL (the gate must
have none). `--dists edges` tries each window's edges and one step outside.

## `crt/` - the analog CRT stage

`tb_crt.cpp` runs `rtl/video/wunit_crt.sv` (centred sync, CRT V-Size, CRT
Adjust) on its own with the Wolf Unit raster (506 dots x 289
lines, the picture on dots 101-500 of lines 20-273, a dot every 12 clocks)
and a test picture whose colours say where each dot came from (R the
picture line, G/B the column). It prints each output frame (clocks, lines,
VSync lines, picture lines, shortest and longest line) and checks the last
frames against the settings: whole lines in order and the board's frame
time in PVM mode with 289 - 3n lines, the board's line timing in Cabinet
mode with the picture on 254 + 3n lines.

```
make -C sim/crt
sim/crt/obj_dir/Vwunit_crt -vsize 3 -frames 34              # PVM, 3 steps taller
sim/crt/obj_dir/Vwunit_crt -vsize -7 -cabinet -frames 34    # Cabinet, 7 steps shorter
sim/crt/obj_dir/Vwunit_crt -vsize 7 -change 30 0 -frames 60 # back to 0, ramping down
```

`-hsize`, `-hpos`, `-vshift`, `-off` set the rest of CRT Adjust,
`-vtot 277` the 57 Hz Video Timing frame from the start. `-log FILE` writes every
output line (dots, a hash of them, first and last dot); built with
`-DNO_VSIZE` the testbench drives a stage without the V-Size ports, so two
builds of the stage can be compared line for line.

The board model drops blank lines the way `tms34010.sv` does, from the
option the stage hands back, so Video Timing can be changed while the game
runs:

```
sim/crt/obj_dir/Vwunit_crt -frames 60 -vtchange 30 277 -vtline 150   # to 57 Hz at line 150 of frame 30
sim/crt/obj_dir/Vwunit_crt -vtot 277 -frames 60 -vtchange 30 289     # and back
```

Every output frame from three before the change must have VSync (three
lines wide) and a length that is not a frame doubled by a lost VSync; with no
V-Size the lengths must be 289 or 277 and the picture whole (V-Shift above
-8); with a V-Size, after 8 frames of CRT V-Size measuring the new frame
time, the whole-frame checks of the last three frames apply as well.

## `yc/` - the analog stream through the framework's Y/C encoder

S-Video needs nothing in the core: `sys/yc_out.sv` (compiled in, the .qsf does
not define `MISTER_DISABLE_YC`) encodes the same analog stream the RGB pins
carry, when Main_MiSTer sets `vga_mode=svideo`. `yc_tb.sv` wires what the
core wires from the board's video to the pins (`wunit_crt`, the framework's
`arcade_video`, the output muxes) and what `sys/sys_top.v` does after that
(`csync`, `yc_out`); `tb_yc.cpp` feeds it the Wolf raster (as `crt/`) with
eight 75 % colour bars and the encoder what Main_MiSTer writes for NTSC on the
96 MHz clock (the 40-bit phase increment, a burst window of 0.9 us to 3.4 us
after the end of HSync); `check_yc.py` reads the capture (Y, C, syncs and DE
of the encoder, clock by clock).

```
make -C sim/yc
sim/yc/obj_dir/Vyc_tb -off -out cap.bin && python3 sim/yc/check_yc.py cap.bin   # CRT Adjust off
sim/yc/obj_dir/Vyc_tb -out cap.bin && python3 sim/yc/check_yc.py cap.bin        # CRT Adjust on
sim/yc/obj_dir/Vyc_tb -hpos -20 -warm 22 -frames 25 -out cap.bin && python3 sim/yc/check_yc.py --free cap.bin
```

It checks: 63.25 us lines, 54.7 Hz frames, three VSync lines; a colour burst
on every line, 9 cycles long, inside the window and clear of the picture, at
the same phase on every line; chroma at rest and Y at 0 outside the picture;
the picture 50 us wide, 10.75 us after the start of HSync (broadcast
placement); every bar's chroma phase against the burst (within 0.6 degrees of
NTSC), its amplitude in proportion to its saturation and its luma; composite
sync following HSync. Both with CRT Adjust off and on, all of it passes.
`--free` turns the line, frame and picture geometry into information for the
CRT Adjust settings that move or resize the picture (H-Size, H-Position,
V-Size, V-Shift): the burst, chroma and colour checks still pass
for every setting where the picture stays clear of the burst. The picture's
left edge enters the burst window when H-Position moves it left by about 20
steps (2.5 us): the first dots then lose their chroma, as they would on any
NTSC picture that starts inside the back porch.

Main_MiSTer chooses the subcarrier from the frame rate: PAL (4.43 MHz) below
55 Hz, NTSC (3.58 MHz) from 55 Hz up. The board's own 54.7 Hz is PAL to it, and
an NTSC-only set then shows black and white; Video Timing 57 Hz is NTSC. This
testbench drives the encoder as for NTSC at the native timing; `vmode/` covers
the core's part in getting Main to measure again when Video Timing changes.

`-ppm n` (the subcarrier n parts per million off) and `-cstart` / `-cend` (the burst window; give
`check_yc.py` the same) make faults for the checks to catch: at 500 ppm the burst-phase and colour
checks fail, a window that runs into the picture fails the burst-length and clearance checks.

What it is not: Main_MiSTer's own numbers (the real phase increment comes from
the measured video clock, or a `yc.txt` line; the real burst window is its
choice, and the test only needs it to fall between the end of HSync and the
picture), the OSD and scanline stages between the core and the encoder (pass
through here), and a television's colour lock: it shows the encoder's output
for this core's raster is right, not how a set takes it. Verilator cannot read
`sys/gamma_corr.sv` (blocking and non-blocking assignments to one variable),
so `gamma_stub.sv` stands in with the gamma curve off, and `mkmixer.py` makes
a copy of `sys/video_mixer.sv` with the picture wires declared where Verilator
finds them (Quartus builds the original as it stands); nothing in `sys/` is changed.

## `vmode/` - the frame-rate monitor for Y/C

`rtl/video/yc_vmode.sv` toggles the framework's `new_vmode` when the frame
length of the video output goes from one side of 55 Hz to the other (1,745,455
clocks of 96 MHz or more is PAL to MiSTer's Main program, shorter NTSC), so
that the framework counts the clocks of a frame again, and Main reads it again,
after a Video Timing change that came after the first count (see the file's
header: a count of a 54.7 Hz frame with a 57 Hz frame time gives a subcarrier
4.15 % low, and a black and white picture).
`tb_vmode.cpp` drives it with frames of 54.7, 55.1 and 57.1 Hz, and of
1,745,454 and 1,745,455 clocks, with VSync active high and active low, and
counts the toggles: one at every crossing, none otherwise, none in the first
frames.

```
make -C sim/vmode && sim/vmode/obj_dir/Vyc_vmode
```

## `movelist/` - the Move List and Secret Code List windows

`tb_movelist.cpp` runs `rtl/wunit_movelist.sv` on its own with the Wolf
Unit raster (as `crt/`, the board's outputs changing with each dot) and a
test picture, and writes the picture that goes out to a PPM file
(`-logo N`: over logo N, 1-6: MK3, UMK3, Open Ice, NBA Hangtime, Maximum
Hangtime, Mortal Kombat Trilogy's title screen). `check.py` runs it for every page, each over its game's logo
(the Hangtime page shown without the version's MRA over the dimmed
picture), and compares each dot with the page as
`tools/move_list.py` lays it out (the logo from its ROM images or the test
picture dimmed, the characters in the OSD font on the grid), and with the
window off, where the picture must come out unchanged.

```
make -C sim/movelist
python3 sim/movelist/check.py              # every page
sim/movelist/obj_dir/Vwunit_movelist 12 umk3.ppm -logo 2
```

## `kodes/` - the Kombat Kode player

`tb_kodes.cpp` runs `rtl/wunit_kodes.sv` on its own, with the bench in the
top level's place: it picks kodes, writes the game's state variable (9 the
VS screen, 13h the Ultimate Kombat Kode screen) and gives a frame pulse every
16 clocks. Directed checks: a VS kode is entered on the VS screen and the OSD
says "set" then "entered"; Clear Kombat Kode (Build 68) with a kode waiting
(nothing is entered on the screen that follows), while one is being entered
(the buttons go at once and the rest is not entered), with nothing to clear
and after the kode was entered (the OSD says no kode was waiting), for an
Ultimate Kombat Kode and a UMK3 Plus VS kode, twice in a row, with a pick on
the same clock (the Clear wins), and a pick after a Clear that is entered
normally. The checks fail against each of eight deliberate breakages of the
Clear branch (no branch, buttons kept, `run` or `armed` kept, the wrong
message, no message, the pick winning). Build 98: with `te` the six kodes UMK3
Tournament Edition moved are entered with its numbers (counted from the
presses) and the other kodes as before; with `noukk` an Ultimate Kombat Kode
is refused (message 17, nothing waits or is pressed on its screen) while a VS
kode is entered, and a VS kode already waiting stays.

```
make && ./obj_dir/Vwunit_kodes      # prints PASS or the failed checks
```

`board/`'s `-kode-clear F` puts the same Clear into a run of the whole board.

`tb_kodesel.cpp` runs `rtl/wunit_kodesel.sv`, which turns the OSD's trigger
bits into the player's kode numbers (Build 71: UMK3 Plus's 16 VS kodes are one
button each, on bits 15, 109-112, 119-126, 93, 17 and 73, which count on a Plus
set only). Directed checks: every stock kode's bit gives its number on a Plus
set and on any other (status 73 is MK3's Smoke kode, 50, off Plus, and VS kode
66 on it); each VS bit gives 51-66 on Plus and nothing elsewhere (the DIP
options 119-126, the Scorpion fix 17); a trigger picks once (not while it stays
set, not on the falling edge, again on the next rise); two bits on one clock give
the lower kode; a bit left set when `plus` rises counts once (the top level
holds the player in reset while a set loads). The checks fail against each of
six deliberate breakages (the Smoke or VS bits not gated by `plus`, two bits
swapped, the order of a group, the wrong winner, level instead of edge).

```
make sel && ./obj_dir_sel/Vwunit_kodesel      # prints PASS or the failed checks
```

## `mlnav/` - the Move List's fighter and the Secret Code List's page stepping

`tb_mlnav.cpp` runs `rtl/wunit_mlnav.sv` on its own (a tick of 8 clocks, the
first repeat 5 ticks after the press, then every 2: the Makefile's
parameters): presses and the order of the fighters, the wrap at both ends
(23 and 15 fighters, and the Secret Code List's 2 and 5 pages; Build 110: Mortal Kombat Trilogy's 35, a 6-bit index), left and right together, swapping direction while
held, the window down (the fighter or page is kept), a window that comes up on a held
direction, a shorter list (another game), the steps over a long hold, then 2
million clocks of random presses against a second model of the rules.

```
make -C sim/mlnav
sim/mlnav/obj_dir/Vwunit_mlnav             # PASS or FAIL
```

## `sdram/` - the SDRAM controller's command timing

`tb_sdram.cpp` runs `rtl/sdram.sv` on its own with random traffic as the
core makes it (sound reads in bank 0; the CPU's main RAM writes, back to
back, and its reads anywhere; blitter reads; the RAM clear on the write
port, all main RAM in bank 3) and checks every command it sends against
the chips of the MiSTer SDRAM modules (AS4C16M16SA / AS4C32M16SB, -6 and
-7): ACTIVE to ACTIVE in a bank (tRC), ACTIVE to READ / WRITE (tRCD), a
bank's auto precharge over before its next ACTIVE and before a refresh
(tRAS, tWR, tRP), refresh to the next command (tRFC). It prints the
shortest gaps and the shortfalls; the read path's 2-clock tRCD and
precharge (20.8 ns, 0.2 ns under the -7 figure) are the original
controller's and only reported.

```
make -C sim/sdram
sim/sdram/obj_dir/Vsdram 400000          # clocks [seed]
```

## `vram/` - the VRAM controller against the DDRAM port, through resets

`tb_vram.cpp` runs `rtl/wunit_vram.sv` against a model of the DDR3 port
(Avalon-MM: random waitrequest, read latency, gaps between read beats), the
four clients making random requests (display rows, shift-register loads and
stores, blitter rows, CPU reads and writes; in reset each sets its request
to its acknowledge, as the board's do) and random resets, many in the
middle of a burst. It checks that a waiting command stays as it is, that a
write burst gets all its beats back to back before anything else, that
every read beat is taken, that operations without a reset move the right
data, and that no client waits forever.

```
make -C sim/vram
sim/vram/obj_dir/Vwunit_vram 4000000 3000    # clocks, one reset in about 3000 clocks
```
