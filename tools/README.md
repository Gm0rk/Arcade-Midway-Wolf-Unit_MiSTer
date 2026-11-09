# Tools

| File | Use |
|---|---|
| `mra_gen.py` | Writes `mra/` from MAME's `midwunit.cpp` (without DIP switches: the core has every game's in its OSD); `--check ROMDIR` assembles every MRA from the zips the way Main_MiSTer does (md5 included) and compares it with MAME's regions; `--regions DIR` also compares with region dumps taken from MAME; `--hbmame DIR` adds the HBMAME hacks (`HACKS` in the script: UMK3 TAG and Plus, each its parent's ROM set with some files swapped and, for Plus, four more graphics chips), whose MRAs read their zips from `games/hbmame` |
| `wunit_roms.py` | ROM image and configuration of a set (the hacks too, with `--hbmame DIR`), for the board simulation |
| `cut_content.py` | Program ROM patches, found in the ROM by pattern (UMK3: Character Endings in the EJB menu, the sound priority that cuts Scorpion's spear voice off); `mra_gen.py` puts them in the MRA as a patched copy of the program. `cut_content.py umk3 PROGRAM.BIN` lists them |
| `kombat_kodes.py` | MK3 / UMK3 Kombat Kodes: finds the game's state variable the core's kode player watches (`mra_gen.py` puts it in the MRA's config bytes 12-13) and checks the core's kodes (OSD pages, status bits and the player's table) against the game's own kode tables. `kombat_kodes.py PROGRAM.BIN mk3\|umk3` lists an image's kodes, `--core` the core's |
| `finishing_moves.py` | MK3 / UMK3 finishing moves: reads them out of a program ROM's move tables (`finishing_moves.py PROGRAM.BIN mk3\|umk3` lists them and the core table they match; `mra_gen.py` puts that in the MRA's config byte 14), writes the core's programs (`--write UMK3.BIN MK3R10.BIN`: `rtl/wunit_finish_moves.vh` and the OSD lines: the Move List option and each move's name and input), checks the OSD page (every character's move lines with each table; lines several characters share) and the Move List option (`--check`), lists the core's moves (`--list`), and plays them in MAME (`--mame WTUNIT ROMDIR SET OUTDIR [--rtl sim/finish/obj_dir/Vwunit_finish] [--winner 2] [--chars N,..] [--slots N,..] [--dists D,..\|label]`: every move at every distance, or at each end of its window and the middle (`label`); with `--rtl`, what the core's player holds frame by frame) |
| `move_list.py` | The pages of the Move List window (MK3 / UMK3: the special moves of `move_list.txt`, from MAME's command.dat, and the finishing moves of `finishing_moves.py`, one page per fighter and game, in the OSD's order) and of the Secret Codes window (the Hangtimes: `hangtime_secrets.txt`, two pages per version; Open Ice: `openice_secrets.txt`, four pages); `--write` writes the window's ROM images (`rtl/wunit_movelist_*.hex`), `--check` compares them with the sources, `--show PAGE\|NAME\|all` prints pages as text |
| `move_list.txt` | The special moves per game and fighter, in the core's notation (`move_list.py`) |
| `movelist_logo.py` | The logos behind the Move List and Secret Codes windows (MK3, UMK3, Open Ice, NBA Hangtime, NBA Maximum Hangtime): brings a picture of each game's title down to 200 x 127 dots of 16 dimmed colours and writes `rtl/wunit_movelist_logo.hex` and `_pal.hex` (`--write MK3.png UMK3.png OPENICE.png NBAHANGT.png NBAMHT.png`), checks them (`--check` with the same pictures), draws them (`--show OUT.png`); the pictures are not in the repository. Needs Pillow |
| `hangtime_secrets.py` | NBA Hangtime / Maximum Hangtime: who each secret player is (FULL_NAMES, with its sources); reads the secret players (name, PIN) and the match-up codes out of a program ROM (`hangtime_secrets.py PROGRAM.BIN`), writes `hangtime_secrets.txt` from one image of each version (`--write`), checks it (`--check`); `mra_gen.py` puts a set's version in the MRA's config byte 14 |
| `hangtime_secrets.txt` | The secret players each version accepts and the match-up codes with their effects (`hangtime_secrets.py --write`) |
| `openice_secrets.py` | 2 On 2 Open Ice Challenge: who each secret player is (FULL_NAMES, with its sources); reads the secret players (initials, birthday) and the codes (joystick and button sequences, the Tonight's Game and the face-off lists) out of a program ROM (`openice_secrets.py PROGRAM.BIN`), writes `openice_secrets.txt` (`--write PROGRAM.BIN`), checks it against an image (`--check PROGRAM.BIN`) |
| `openice_secrets.txt` | Open Ice's secret players and codes with their names (`openice_secrets.py --write`) |
| `extra_content.py` | Copies each game's section of `docs/Extra-Content.md` into that game's page in `docs/` (`--write`); `--check` fails when a page differs, the README does not link the page, or an OSD item the page names is not in the core's CONF_STR. Run after any change to the core's extras |
| `frame_compare.py` | Compares simulator frames with MAME's (`--scan`), writes side-by-side PNGs |
| `dcs_trace.py` | The DCS sound DSP against MAME (`sim/dcs`): collapses MAME's trace and writes the host events for the simulator, compares the simulator's trace with it instruction by instruction, compares DAC word streams |
| `timing_paths.tcl` | The 100 worst setup paths of every clock of the last compile, the 10 worst in full, then up to 600 worst paths of the core clock (if that list ends in positive slack, every failing path is in it), in `output_files/Arcade-Midway-Wolf-Unit.paths.txt`. Written by itself after every compilation (`post_flow.tcl`, below); by hand, without recompiling: `quartus_sta -t tools/timing_paths.tcl` |
| `check_timing.py` | Did the last compilation meet timing? Reads `output_files/Arcade-Midway-Wolf-Unit.sta.summary` and fails (exit 1) when any clock misses setup, hold, recovery, removal or minimum pulse width, not only the main clock; shows the pinned seed and the ALM / M10K use, and checks from `output_files/*.fit.rpt` that the core's blocks (`REQUIRED_BLOCKS`) are still in the fitted netlist, since a build can meet timing because part of the design was optimised away. Exit 2: no summary, or one that is not this compilation's. `--summary` and `--fit` take files from elsewhere |
| `lua/dump_regions.lua` | MAME: dumps every ROM region it loaded |
| `lua/ref_trace.lua` | MAME: frames at chosen points, CRT controller / sound latch / blitter / control writes, timed button presses |
| `lua/bus_log.lua` | MAME: palette, blitter register, sound latch and UMK3 palette-ring writes with the time into the frame and the PC, in the format of the simulator's `-buslog` |
| `lua/finishing_moves.lua` | MAME: a two-player MK3 / UMK3 game to FINISH HIM, then each finishing move at each distance, with the game's result (for `finishing_moves.py --mame`) |
| `lua/dcs_trace.lua` | MAME: the DCS DSP's trace from power-on with its registers, the host's latch and reset writes, the DAC words; `DCS_INJECT` / `DCS_INJECT_LIST` send chosen sound commands in attract mode |
| `lua/fight_sound.lua` | MAME: a UMK3 fight (chosen fighters, one move at a chosen distance) with the sound commands the game sends and the DAC words; `FS_TAP` / `FS_WTAP` log the 34010's reads / writes of a table, `FS_PATCH` patches the program ROM first |

## After a build

Quartus runs one post-flow script per project: `post_flow.tcl` in the project
folder (`POST_FLOW_SCRIPT_FILE` in `Arcade-Midway-Wolf-Unit.qsf`). After a
compilation it runs `release.tcl`, which files
`output_files/Arcade-Midway-Wolf-Unit.rbf` as
`releases/Arcade-Midway-Wolf-Unit_YYYYMMDD.rbf`, and then
`tools/timing_paths.tcl` (above), which takes a minute or two and runs
whether timing is met or not. A build that failed before the timing analysis
leaves the last paths file alone. A problem in either script is a warning in
the Messages window, never a failed build. They are the same scripts as the
Arcade-Midway-Y-Unit core's, with this core's names.

Then `python tools/check_timing.py` says whether the compilation met timing on
every clock. "Fitter was successful" does not: Quartus reports it on a design
that misses timing, so the gate reads the timing summary itself. A clean report
is one placement; any change to the RTL, the constraints or the seed is a new
compilation that needs its own. When it fails, nothing measured on that build
counts: `output_files/Arcade-Midway-Wolf-Unit.paths.txt` names the paths to
look at before anything is changed.

## MAME reference build

MAME 0.289, headless subset with both Midway boards:

```
make SUBTARGET=wtunit SOURCES=src/mame/williams/midwunit.cpp,src/mame/williams/midtunit.cpp \
     NO_X11=1 NO_USE_XINPUT=1 NO_USE_PULSEAUDIO=1 NO_USE_PIPEWIRE=1 NO_USE_PORTAUDIO=1 \
     NO_USE_MIDI=1 USE_QTDEBUG=0 NOWERROR=1 TOOLS=0 -j2
```

Two local changes. The first, so its frames can be compared with the core's:
the serial PIC simulation (`src/mame/williams/midwayic.cpp`, `generate_serial_data`)
uses 0 for bytes 12 and 13 instead of `machine().rand()`, as the core does.
The two `rand()` calls stay, so nothing else draws different numbers.

A second, switchable change: with `WU_NO_UMK3_HACK` set in the environment,
`init_umk3` leaves out MAME's UMK3 palette-ring write penalty
(`umk3_palette_hack_w`), to see what the penalty does to the timing. Without
the variable MAME runs as released.

Reference runs always start from an empty CMOS: give MAME a fresh
`-nvram_directory` (`sim/board/run_ref.sh` does).

UMK3, NBA Hangtime and Rampage run their dumped PIC code in MAME, so their
boot screens show the real board's serial number; the core shows the
simulation's (123456).
