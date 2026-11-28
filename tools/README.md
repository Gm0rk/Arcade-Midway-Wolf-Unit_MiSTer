# Tools

| File | Use |
|---|---|
| `mra_gen.py` | Writes `mra/` from MAME's `midwunit.cpp` (without DIP switches: the core has every game's in its OSD); `--check ROMDIR` assembles every MRA from the zips the way Main_MiSTer does (md5 included) and compares it with MAME's regions; `--regions DIR` also compares with region dumps taken from MAME; `--hbmame DIR` adds the HBMAME hacks (`HACKS` in the script: UMK3 Plus, its parent's ROM set with some files swapped and four more graphics chips; UMK3 TAG is parked, its entry commented out), whose MRA reads its zip from `games/hbmame` (HBMAME's merged `umk3.zip`, where Plus's files are in folders; `--check` also looks every part up in its zip the way Main_MiSTer does, by CRC and then by name, and reports a part the zip lacks, or finds under another name); the MK3 / UMK3 MRAs carry the CPU level word of `ai_level.py` in config bytes 16-17 (and the WWF and Hangtime MRAs, Build 94, their state word of `ai_level.py state_word()` in bytes 12-13 and 40-41), and the MK3, UMK3 and Open Ice MRAs the units of `attract_sound.py` in bytes 18-27; each MRA of a set that has cheats carries its `<cheats>` section (`wolf_cheats.py`), the ROM units checked against the set's program image as it writes |
| `wunit_roms.py` | ROM image and configuration of a set (the hacks too, with `--hbmame DIR`), for the board simulation; the .cfg carries the set's `lvl_word` (the CPU level word, `ai_level.py`) for the bench's `-level` option and its two attract units (`attract_a0` / `attract_w0`, `attract_a1` / `attract_w1`, `attract_sound.py`) for the bench's `-attract` option |
| `cut_content.py` | Program ROM patches, found in the ROM by pattern (UMK3: Character Endings in the EJB menu, the sound priority that cuts Scorpion's spear voice off); `mra_gen.py` puts them in the MRA as a patched copy of the program. `cut_content.py umk3 PROGRAM.BIN` lists them |
| `kombat_kodes.py` | MK3 / UMK3 Kombat Kodes: finds the game's state variable the core's kode player watches (`mra_gen.py` puts it in the MRA's config bytes 12-13) and checks the core's kodes (the OSD page of each, the Clear Kombat Kode line and its wiring, status bits and the player's table) against the game's own kode tables. `kombat_kodes.py PROGRAM.BIN mk3\|umk3` lists an image's kodes (`--plus` for UMK3 Plus's program, whose three Ultimate Kombat Kodes and 16 VS kodes are its own) and checks that the game's original VS kodes are all still in its table in their places, `--core` the core's (the Plus ones marked PLUS, each with its status bit) |
| `finishing_moves.py` | MK3 / UMK3 finishing moves: reads them out of a program ROM's move tables (`finishing_moves.py PROGRAM.BIN mk3\|umk3` lists them and the core table they match; `mra_gen.py` puts that in the MRA's config byte 14, and the set's direct finisher sites in bytes 15 on; `--sites PROGRAM.BIN mk3\|umk3` lists them and `--check-direct PROGRAM.BIN mk3\|umk3` re-derives them and the game's matcher from the disassembly; `--check-edges UMK3.BIN MK3R10.BIN UMK3P.BIN` reads every move's distance window out of its condition routine in the images (`MOVI lo,A5` / `MOVI hi,A6`) and compares it with `EXACT`, the windows the core uses (Build 84: the game's own, to the pixel; the moves whose condition has none were measured in MAME, `MEASURED`), `--check-plus UMK3.BIN PLUS.BIN` compares UMK3 Plus's move conditions and distance windows with UMK3's: the same routine for each of its 149 moves, the same windows but for the 55 Close moves, whose far edge is 68 pixels, `PLUS_CLOSE`, and UMK3 Plus's 8 moves of its own (Build 74, table 3: `PLUS_EXTRAS`, `PLUS_WHERE`, found in Plus's program by `rom_extras()`; the core has no typed program for them and only Plus's MRA has their sites); the game agrees, measured in HBMAME in Build 73), writes the core's programs (`--write UMK3.BIN MK3R10.BIN UMK3P.BIN`: `rtl/wunit_finish_moves.vh` and the top level's OSD lines: the Move List option, Off or On, and each fighter's moves by type, `TYPE_ORDER`: Fatality 1 and 2, Stage Fatality, Friendship, Babality, Mercy, then Animality, each with the distance to stand at), checks the OSD page (every character's move lines, in that order, with each table; lines several characters share) and the Move List option (`--check`), lists the core's moves (`--list`), and plays them in MAME (`--mame WTUNIT ROMDIR SET OUTDIR [--rtl sim/finish/obj_dir/Vwunit_finish [--cfg MRA_CONFIG_FILE]] [--winner 2] [--chars N,..] [--slots N,..] [--dists D,..\|label\|edges] [--gate on\|probe] [--arm on] [--lead FRAMES]`: every move at every distance, or at each end of its window and the middle (`label`); with `--rtl`, what the core's player holds frame by frame, and with `--cfg` (the 1056 config bytes of the set's MRA in a file) the direct finishers: the harness reads the move's frame limit word as 0 while the player's patch is on and stops the player when the game starts the move; `--gate on` / `probe` runs the core's distance gate against the game's verdicts, `--dists edges` tries each window's edges (for UMK3 Plus's MRA also the pixel either side of each edge), UMK3 Plus runs only in HBMAME: pass its binary as WTUNIT and the set `umk3plus20220307` with the Plus MRA's config bytes (its 8 own moves are swept too, with their windows), `--arm on` has the player set the move before FINISH HIM and start it on its own at FINISH HIM, as the OSD does since Build 54), plays Build 89's READY with a player who walks (`--ready WTUNIT ROMDIR SET OUTDIR --cfg MRA_CONFIG_FILE [--last punch\|upper\|sweep] [--chars N,..] [--slots N,..] [--target mid\|far]`: the last round's one hit as given, the player walking to the move's distance during the knockback, the core's start rule and READY as `rtl/wunit_finish.sv` has them; the harness's `FM_SCENARIO=r`), and measures the windows from a sweep (`--windows SWEEPDIR SET TABLE` prints each move's window and label; `WHERE` holds them) |
| `finishing_audit.py` | Does every finishing move a MK3 / UMK3 set has have a direct finisher? `finishing_audit.py PROGDIR [--sets a,b]` (PROGDIR holds the sets' program images, `wunit_roms.py`) lists, for each of the nine sets, every move in the game's tables (every entry whose handler is one of the finishing moves' shared handlers, any condition) against the sites the MRA gets, and says why a move has none: `never` (the entry's condition cannot pass: MK3 1.0's and p4.0's Friendships), `no mercy` (an Animality needs the Mercy: MK3 1.x's Cyrax), `release LK`, `mirror` (no typed sequence; the direct finisher needs none), `other`; exit status 1 when a gap is left (Build 74: MK3 1.x's Jax Babality; UMK3 Plus's 157 moves all have a site since Build 74, its 8 of its own among them). `--mame WTUNIT ROMPATH PROGDIR OUTDIR --sets SET [--driver NAME]` plays each entry without a site in MAME (`lua/finishing_moves.lua`) with its frame limit read as 0 and its firing input, at 29 distances (30 to 310 by 10), with a control of each kind that has a site, and says whether the game takes it |
| `tms34010_dis.py` | TMS34010 disassembler (written from MAME's `34010dsm.cpp` table; `tms34010_dis.py PROGRAM.BIN ADDRESS [COUNT]`, the address a 34010 bit address in the program ROM, 0xFF800000 up). `finishing_moves.py` uses it to check that a set's move matcher is the routine the direct finishers need: it reads the entry's frame limit word, and a 0 ends in `SETC` / `RETS` |
| `move_list.py` | The pages of the Move List window (MK3 / UMK3: the special moves of `move_list.txt`, from MAME's command.dat, and the finishing moves of `finishing_moves.py`, by type with the input and where to stand, one page per fighter and game, in the OSD's order; the fighter shown is stepped with left and right, `rtl/wunit_mlnav.sv`; UMK3 Plus has 25 pages of its own from `move_list_plus.txt`, chosen by the MRA's config byte 15 bit 3) and of the Secret Code List window (the Hangtimes: `hangtime_secrets.txt`, two pages per version; Open Ice: `openice_secrets.txt`, five pages); `--write` writes the window's ROM images (`rtl/wunit_movelist_*.hex`), `--check` compares them with the sources, `--show PAGE\|NAME\|all` prints pages as text, `--plus-audit UMK3P.bin` compares Plus's inputs with its program image's move tables |
| `move_list.txt` | The special moves per game and fighter, in the core's notation (`move_list.py`) |
| `move_list_plus.txt` | UMK3 Plus's Move List: its 25 fighters' special moves, morphs and finishing moves (from MKKomplete's fan page), in the core's notation (`move_list.py`) |
| `ai_level.py` | Fixed AI Difficulty. MK3 / UMK3: finds the main RAM word that holds the CPU opponent's level (0-9) in a program ROM, by the level adjust function every MK3 and UMK3 set has (`ai_level.py PROGRAM.BIN [...]`; `mra_gen.py` puts the word in the MRA's config bytes 16-17, low byte first, and the board holds it at the chosen level, `rtl/midway_wunit.sv`). Open Ice, WWF WrestleMania, NBA Hangtime, Maximum Hangtime: `sites()` finds the game's difficulty adjustment (its title in the adjustment menu's table: COMPUTER, GAME or DRONE DIFFICULTY), the function that reads an adjustment by index (by its code) and the CALLAs of it that load the difficulty's index (`ai_level.py --sites PROGRAM.BIN [...]`; `mra_gen.py` puts up to four in the MRA's config bytes 28-39, three bytes each, and the board returns `MOVI level,A0` / `NOP` for them, `rtl/wunit_cheat.sv`; Rampage World Tour's menu has the entry but nothing reads it: no sites). It also plays the sets in MAME (`--mame WTUNIT ROMDIR PROGDIR OUTDIR [--sets a,b] [--jobs N]`, `lua/ai_level.lua`): the game's own levels, then won matches with the level held at 7 and lost ones held at 4 (every fight must be at the held level), and the hits the CPU lands on a player who stands still at level 0 and at level 9 (they must differ) Build 94, WWF and the Hangtimes: `state_word()` finds the game's state word (1 for the whole attract mode, by the instructions that set it there, the same in all 14 sets; `--sites` lists it too), which `mra_gen.py` puts in config bytes 12-13 and 40 and the board uses to turn the option off in attract mode; `--state WTUNIT ROMDIR PROGDIR OUTDIR [--sets a,b] [--jobs N]` (`lua/ai_state.lua`) plays attract mode, a game and attract mode again in MAME with every read of the difficulty logged against the word: each read in attract mode must be at 1 and none in the game |
| `finish_ready.py` | MK3 / UMK3 Auto Finishing Moves (Build 89): finds the loser's dizzy loop and the winner's stance loop (the resume addresses after their sleeps, one of each per image; UMK3 Plus's stance loop is UMK3's) for `mra_gen.py`'s config bytes 1056-1061; `finish_ready.py PROGRAM.BIN` prints them, `--check A.BIN ..` compares them with the addresses measured in MAME and HBMAME |
| `stage_random.py` | MK3 / UMK3 OSD Extras, Stage Order: Random (Build 87): finds the instruction that gives the game the next fight's stage (UMK3: the turn's `MOVE *A0,A0`, kind 1, MOVK / CLR; MK3: the per-fight `MOVE @stage,A11`, kind 0, MOVI / NOP; none in UMK3 Plus) for `mra_gen.py`'s config bytes 28-31; `stage_random.py PROGRAM.BIN mk3\|umk3` prints the site, `--check` compares its stage lists with the RTL's (`rtl/wunit_cheat.sv` `st_list`) and the Stage cheats' |
| `attract_sound.py` | MK3 / UMK3 / Open Ice Sound Options (Attract Sound: Always On): finds the instruction that counts the attract mode's passes and, when the count runs out, turns the sound down for good: MK3, UMK3 `DSJ A0` (or, in the Plus Beta II hack's own copy of the routine, `DEC A0` / `JRNE`) become a jump that is always taken, as MAME's cheat "Attract Mode Volume Never Decreases" does; Open Ice `CMPI 4,A14` / `JRLS` likewise. It checks the flag the loop sets is the word the game's sound command routine tests first (`attract_sound.py PROGRAM.BIN [...]` lists the sites; `mra_gen.py` puts up to two units of 5 bytes in the MRA's config bytes 18-27: the word's index in the program ROM, 3 bytes, then the new word, 2 bytes; the board returns the new word for the instruction fetch while the option is Always On, `rtl/wunit_cheat.sv`). Rampage World Tour, NBA Hangtime, Maximum Hangtime and WWF WrestleMania have no such loop |
| `movelist_logo.py` | The logos behind the Move List and Secret Code List windows (MK3, UMK3, Open Ice, NBA Hangtime, NBA Maximum Hangtime): brings a picture of each game's title down to 200 x 127 dots of 16 dimmed colours and writes `rtl/wunit_movelist_logo.hex` and `_pal.hex` (`--write MK3.png UMK3.png OPENICE.png NBAHANGT.png NBAMHT.png`), checks them (`--check` with the same pictures), draws them (`--show OUT.png`); the pictures are not in the repository. Needs Pillow |
| `hangtime_secrets.py` | NBA Hangtime / Maximum Hangtime: who each secret player is (FULL_NAMES, with its sources); reads the secret players (name, PIN) and the match-up codes out of a program ROM (`hangtime_secrets.py PROGRAM.BIN`), writes `hangtime_secrets.txt` from one image of each version (`--write`), checks it (`--check`); `mra_gen.py` puts a set's version in the MRA's config byte 14 |
| `hangtime_secrets.txt` | The secret players each version accepts and the match-up codes with their effects (`hangtime_secrets.py --write`) |
| `openice_secrets.py` | 2 On 2 Open Ice Challenge: who each secret player is (FULL_NAMES, with its sources); reads the secret players (initials, birthday) and the codes (joystick and button sequences, the Tonight's Game and the face-off lists) out of a program ROM (`openice_secrets.py PROGRAM.BIN`), writes `openice_secrets.txt` (`--write PROGRAM.BIN`), checks it against an image (`--check PROGRAM.BIN`) |
| `openice_secrets.txt` | Open Ice's secret players and codes with their names (`openice_secrets.py --write`) |
| `extra_content.py` | Copies each game's section of `docs/Extra-Content.md` into that game's page in `docs/` (`--write`); `--check` fails when a page differs, the README does not link the page, or an OSD item the page names is not in the core's CONF_STR. Run after any change to the core's extras |
| `wolf_cheat_data.py` | The cheats of the Cheats menu: per MAME set, each cheat's menu name and units (word address, data, mask, one-shot, the ROM word it replaces), made from the MAME cheat files with the cheats the project chose; `MAME_NAMES` says which MAME cheat (and option) each entry is |
| `wolf_cheats.py` | The `<cheats>` section of an MRA from `wolf_cheat_data.py` (`mra_gen.py` calls it; it checks the names, the order, the capacity and, for a ROM unit, the original word against the program image). `wolf_cheats.py` lists the cheats and units of every set; `wolf_cheats.py --table GAME` (mk3, umk3, openice, wwfmania, nbahangt, rmpgwt) writes the Cheats table of the game's page in `docs/`; `wolf_cheats.py SET [NAME ...]` writes the unit strings of a set's cheats, one per line, for `sim/board`'s `-cheat` option. The unit format is in the file's header and in `rtl/wunit_cheat.sv` |
| `verify_cheats_mame.py` | Do the units of every cheat do what MAME's own cheat engine does? `verify_cheats_mame.py --mame MAME --roms ROMDIR --cheats CHEATDIR [SET ...]` switches the cheats on in a MAME with `mame_wu_cheat.patch` and has `lua/cheat_units.lua` check each unit: a RAM unit's masked bits must end as the table's data, a ROM unit must hold the original word before and the table's data after. 24 sets, 548 entries, no failure on the last run |
| `mame_wu_cheat.patch` | The MAME change `verify_cheats_mame.py` needs (`src/frontend/mame/cheat.cpp` and `.h`): with `WU_CHEAT` set (`DESC|K;DESC|K`: the cheats' MAME names, K the item chosen of a cheat with options, 0 for the rest) it switches those cheats on at the frame in `WU_CHEAT_FRAME`, as the Cheats menu does. Not for any other use |
| `frame_compare.py` | Compares simulator frames with MAME's (`--scan`), writes side-by-side PNGs |
| `dcs_trace.py` | The DCS sound DSP against MAME (`sim/dcs`): collapses MAME's trace and writes the host events for the simulator, compares the simulator's trace with it instruction by instruction, compares DAC word streams |
| `timing_paths.tcl` | The 100 worst setup paths of every clock of the last compile, the 10 worst in full, then up to 600 worst paths of the core clock (if that list ends in positive slack, every failing path is in it), in `output_files/<project>.paths.txt` (the project is the `.qpf`'s name: see Test and Production, below). Written by itself after every compilation (`post_flow.tcl`, below); by hand, without recompiling: `quartus_sta -t tools/timing_paths.tcl` |
| `test_mras.py` | The Test copy's MRAs and Production's, and the change from one to the other. Test's have `[Test]` in the file name and `<name>`, `_test` on `<setname>` and `<rbf>Arcade-Midway-Wolf-Unit-Test</rbf>`. `mra_gen.py` writes the form of the copy it runs in, `promote.py` turns Test's into Production's with it, and `python tools/test_mras.py` converts `mra/` to the form of the copy it is in (`--check` only lists; an MRA for another core is left alone) |
| `promote.py` | Promotes the Test copy to Production: lists the files that differ from the Production folder and, with `--copy` or `--zip`, carries them over. Gives the Test project files Production's names; never copies `core_id.vh`; ignores line-ending differences; refuses unless `check_timing.py` passes on the Test compile |
| `check_timing.py` | Did the last compilation meet timing? Reads `output_files/<project>.sta.summary` and fails (exit 1) when any clock misses setup, hold, recovery, removal or minimum pulse width, not only the main clock; shows the pinned seed and the ALM / M10K use, and checks from `output_files/*.fit.rpt` that the core's blocks (`REQUIRED_BLOCKS`) are still in the fitted netlist, since a build can meet timing because part of the design was optimised away. Exit 2: no summary, or one that is not this compilation's. `--summary` and `--fit` take files from elsewhere |
| `lua/dump_regions.lua` | MAME: dumps every ROM region it loaded |
| `lua/ref_trace.lua` | MAME: frames at chosen points, CRT controller / sound latch / blitter / control writes, timed button presses |
| `lua/bus_log.lua` | MAME: palette, blitter register, sound latch and UMK3 palette-ring writes with the time into the frame and the PC, in the format of the simulator's `-buslog` |
| `lua/finishing_moves.lua` | MAME: a two-player MK3 / UMK3 game to FINISH HIM, then each finishing move at each distance, with the game's result (for `finishing_moves.py --mame`); `p:WWWWW:F` / `p:off` steps zero a program ROM word for the direct finishers (the core's read patch) and stop the move when the game starts it; `FM_TRACE=1` prints a line a frame (frame, FINISH HIM word, move type, energies, X positions, IN0 / IN1), `FM_DUMP=FILE` with `FM_SCENARIO=f\|m` plays a game start to finish and dumps the RAM writes for `sim/finish/check_replay.py`; fighters are placed loser first and the winner once the loser has stopped sliding |
| `lua/ai_level.lua` | MAME: a one-player MK3 / UMK3 game from power-on in which the harness wins (or loses) every round; logs each write of the CPU level word (frame, data, PC) and the level at each fight start; `AI_LEVEL` holds the word at a level by replacing the data of every write under 10 (the board's rule), `AI_FROM` / `AI_TO` limit that to a frame window (the option switched on or off mid-game), `AI_HIT` stands the player still, tops it up when low and logs the hits and energy the CPU takes off it (for `ai_level.py --mame`) |
| `lua/ai_state.lua` | MAME: WWF / Hangtime attract mode, a 1-player game and back, with each read of the difficulty logged with the game's state word (log mode: the calls go through a stub that writes the index), or the board's rule played (rule: the level only while the state is not 1), Build 93's (always) or none (off); for `ai_level.py --state` |
| `lua/dcs_trace.lua` | MAME: the DCS DSP's trace from power-on with its registers, the host's latch and reset writes, the DAC words; `DCS_INJECT` / `DCS_INJECT_LIST` send chosen sound commands in attract mode |
| `lua/cheat_units.lua` | MAME: checks the units of a batch of cheats once they are on (run by `verify_cheats_mame.py`; RAM units are first set to the opposite of the cheat's bits so that a cheat that does nothing fails) |
| `lua/fight_sound.lua` | MAME: a UMK3 fight (chosen fighters, one move at a chosen distance) with the sound commands the game sends and the DAC words; `FS_TAP` / `FS_WTAP` log the 34010's reads / writes of a table, `FS_PATCH` patches the program ROM first |

## Test and Production

The core has two copies, each its own project folder (and Git repository):
**Production** is what is released; **Test** is where every change starts. A
change is compiled and tried in Test, and goes to Production only when Test has
met timing on every clock (`check_timing.py`) and its features work on the
MiSTer.

The two copies hold the same files except the project's own files and
`core_id.vh`. The project is named for the copy it belongs to, and every script
takes its names from the project (the `.qpf` in the folder, or the revision
Quartus passes), so each copy's reports and RBF carry its name and one copy's
are never taken for the other's. That is also what lets both cores sit on one
SD card:

| | Production | Test |
|---|---|---|
| Project files | `Arcade-Midway-Wolf-Unit.qpf`, `.qsf`, `.sdc`, `.srf` | `Arcade-Midway-Wolf-Unit_test.qpf`, `.qsf`, `.sdc`, `.srf` |
| Reports in `output_files/` | `Arcade-Midway-Wolf-Unit.sta.summary`, `.fit.rpt`, `.paths.txt` | `Arcade-Midway-Wolf-Unit_test.sta.summary`, `.fit.rpt`, `.paths.txt` |
| RBF in `releases/` (the name on the SD card) | `Arcade-Midway-Wolf-Unit_YYYYMMDD.rbf` | `Arcade-Midway-Wolf-Unit-Test_YYYYMMDD.rbf` |
| `CORE_NAME` in `core_id.vh` (the CONF_STR name; MiSTer names the core's config file after it) | `MIDWAYW` | `MIDWAYWT` |
| MRAs in `mra/` | as MAME names the sets | `[Test]` in the file name and `<name>`, `_test` on the `<setname>`, `<rbf>Arcade-Midway-Wolf-Unit-Test</rbf>` |

The Test RBF and the Test `<rbf>` have a hyphen where the project has `_test`, on purpose: MiSTer
gives an MRA's `<rbf>` the latest file in `_Arcade/cores/` whose name starts with
it and goes on with `_` or `.`, and `Arcade-Midway-Wolf-Unit_test_YYYYMMDD.rbf` would be taken for
Production's `Arcade-Midway-Wolf-Unit` (`t` sorts after the date's digits), so Production's MRAs
would load the Test core.

The core name and the setname differ, so the two cores' config files and
saves should too. Nothing else in the logic differs; `core_id.vh` only changes
the names.

To promote, from the Test folder:

```
python tools/promote.py ..\arcade-midway-wolf-unit_mister            (what would change)
python tools/promote.py ..\arcade-midway-wolf-unit_mister --copy     (copy it into Production)
python tools/promote.py ..\arcade-midway-wolf-unit_mister --zip P.zip
```

It carries every file that differs, except `core_id.vh`, and lists any file
that exists only in Production without deleting it. The Test project files go
to Production under Production's names, with `_test` taken out of what is in
them (`.qpf`, `.qsf`, `files.qip`), and the MRAs go back to Production's form;
nothing else is changed on the way. The
first promotion also gives Production a `core_id.vh` with Production's value.
It stops unless `output_files/` holds the Test project's timing report that
`check_timing.py` passes (`--dir` reads another folder; `--no-timing-check` is
for a change that touches nothing the core is built from).

## After a build

Quartus runs one post-flow script per project: `post_flow.tcl` in the project
folder (`POST_FLOW_SCRIPT_FILE` in the project's `.qsf`). After a
compilation it runs `release.tcl`, which files `output_files/<project>.rbf` as
`releases/<name>_YYYYMMDD.rbf` (the names are in the table above), and then
`tools/timing_paths.tcl` (above), which takes a minute or two and runs
whether timing is met or not. A build that failed before the timing analysis
leaves the last paths file alone. A problem in either script is a warning in
the Messages window, never a failed build. `post_flow.tcl` also writes
`output_files/post_flow.log` on every compilation: what Quartus handed it, what
`release.tcl` did, the `quartus_sta` command and everything `quartus_sta`
printed. A compilation with no `post_flow.log` was never given to the script;
one with a log but no `paths.txt` says why in it. `release.tcl` is the same
script as the Arcade-Midway-Y-Unit core's, with this core's names and the Test name.

Then `python tools/check_timing.py` says whether the compilation met timing on
every clock. "Fitter was successful" does not: Quartus reports it on a design
that misses timing, so the gate reads the timing summary itself. A clean report
is one placement; any change to the RTL, the constraints or the seed is a new
compilation that needs its own. When it fails, nothing measured on that build
counts: `output_files/<project>.paths.txt` names the paths to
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

A third, only for `verify_cheats_mame.py`: `mame_wu_cheat.patch` (`patch -p1` in the MAME source;
`cheat_entry::wu_apply`, run from `WU_CHEAT` / `WU_CHEAT_FRAME`) switches cheats on without the
menu. Without the variable MAME runs as released.

Reference runs always start from an empty CMOS: give MAME a fresh
`-nvram_directory` (`sim/board/run_ref.sh` does).

`finishing_moves.py --mame` needs neither change; an unmodified MAME 0.289 of
the W-Unit driver alone does (built in about 20 minutes with 2 jobs):

```
make SOURCES=src/mame/williams/midwunit.cpp REGENIE=1 NOWERROR=1 NO_OPENGL=1 \
     NO_USE_PORTAUDIO=1 NO_USE_MIDI=1 USE_QTDEBUG=0 TOOLS=0 OPTIMIZE=2 SYMBOLS=0 -j2
```

UMK3, NBA Hangtime and Rampage run their dumped PIC code in MAME, so their
boot screens show the real board's serial number; the core shows the
simulation's (123456).
