# Midway Wolf Unit for [MiSTer](https://github.com/MiSTer-devel/Main_MiSTer/wiki)

> **AI disclosure:** this core was developed using AI and MAME as a reference.
> (Claude, by Anthropic - Opus 5.5 & Sonnet 5.5).

An FPGA implementation of the Midway Wolf Unit arcade board (1994-1997), the
TMS34010-based platform behind Mortal Kombat 3, Ultimate Mortal Kombat 3, WWF
WrestleMania, 2 On 2 Open Ice Challenge, NBA Hangtime and Rampage World Tour.

## Table of Contents

- [Hardware](#hardware)
- [Games](#games)
- [Timing and resources](#timing-and-resources)
- [ROMs](#roms)
- [Credits and references](#credits-and-references)
- [License](#license)
- [Extra content](docs/Extra-Content.md)
- [Release notes](RELEASE_NOTES.md)

## Hardware

| | |
|---|---|
| Main CPU | TMS34010 graphics system processor, 50 MHz master clock (6.25 MHz instruction clock) |
| Main RAM | 512 KB |
| Video | 512 x 512 x 16-bit frame store; DMA blitter with 1-8 bits per pixel, compressed rows, X/Y scaling, X/Y flip and clipping on all four edges |
| Palette | 32768 colours from 15-bit RGB |
| Display | 8 MHz pixel clock, 400 x 254 visible, 54.7 Hz |
| Sound | DCS: ADSP-2105 DSP at 10 MHz, 8K words of RAM, up to 8 MB of sound ROM, 16-bit DAC |
| Security | PIC16C57 giving the game ID and serial number |
| CMOS | 48 KB, battery backed |

## Games

Each game has its own page in [`docs`](docs) with its controls and
game-specific features. Everything the core adds, core-wide and per game, is
listed in [Extra content](docs/Extra-Content.md).

| Game | Main set | Title Screen | Gameplay |
|---|---|---|---|
| [2 On 2 Open Ice Challenge](docs/2-On-2-Open-Ice-Challenge.md) | openice (rev 1.21) + rev 1.2A | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NHL_Open_Ice.png" width="300" alt="2 On 2 Open Ice Challenge title screen"> | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NHL_Open_Ice_2.png" width="300" alt="2 On 2 Open Ice Challenge gameplay"> |
| [Mortal Kombat 3](docs/Mortal-Kombat-3.md) | mk3 (rev 2.1) + rev 2.0, 1.0, p4.0 | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Mortal_Kombat_3.png" width="300" alt="Mortal Kombat 3 title screen"> | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Mortal_Kombat_3_2.png" width="300" alt="Mortal Kombat 3 gameplay"> |
| [NBA Hangtime](docs/NBA-Hangtime.md) | nbahangt (L1.3) + M1.3, L1.2, M1.2, L1.1, M1.1 | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Hangtime.png" width="300" alt="NBA Hangtime title screen"> | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Hangtime_2.png" width="300" alt="NBA Hangtime gameplay"> |
| [NBA Maximum Hangtime](docs/NBA-Hangtime.md) | nbamht (L1.03) + L1.0, M1.0, L0.9 | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Maximum_Hangtime.png" width="300" alt="NBA Maximum Hangtime title screen"> | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/NBA_Maximum_Hangtime_2.png" width="300" alt="NBA Maximum Hangtime gameplay"> |
| [Rampage World Tour](docs/Rampage-World-Tour.md) | rmpgwt (rev 1.3) + rev 1.1 | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Rampage_World_Tour.png" width="300" alt="Rampage World Tour title screen"> | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Rampage_World_Tour_2.png" width="300" alt="Rampage World Tour gameplay"> |
| [Ultimate Mortal Kombat 3](docs/Ultimate-Mortal-Kombat-3.md) | umk3 (rev 1.2) + rev 1.1, 1.0 + hack: Plus | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Ultimate_Mortal_Kombat_3.png" width="300" alt="Ultimate Mortal Kombat 3 title screen"> | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/Ultimate_Mortal_Kombat_3_2.png" width="300" alt="Ultimate Mortal Kombat 3 gameplay"> |
| [WWF WrestleMania](docs/WWF-WrestleMania.md) | wwfmania (rev 1.30) + rev 1.20, 1.1, proto 2.01 | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/WWF_Wrestlemania.png" width="300" alt="WWF WrestleMania title screen"> | <img src="https://github.com/Gm0rk/Arcade-Midway-Wolf-Unit_MiSTer/blob/main/media/WWF_Wrestlemania_2.png" width="300" alt="WWF WrestleMania gameplay"> |


## Timing and resources

Built with Quartus Prime 17.0.2 Lite for the DE10-Nano (Cyclone V
5CSEBA6U23I7), timing model Slow 1100 mV 100 C. Timing and resource use are
from the latest compilation (2026-12-23, Build 123's Production compile).

Timing is met on every clock, and on every hold, recovery, removal and minimum
pulse width check. The margins move a little with every compilation.

| Clock | Frequency | Setup slack |
|---|---|---|
| System (core PLL) | 96 MHz | 0.621 ns |
| HDMI PLL | 148.54 MHz | 0.244 ns |

Every other clock has at least 3.0 ns of setup slack.

| Resource | Used |
|---|---|
| Logic (ALMs) | 31,160 / 41,910 (74 %) |
| Block RAM (M10K blocks) | 464 / 553 (84 %) |
| DSP blocks | 67 / 112 (60 %) |

## ROMs

ROMs are **not** included in this repository; you need your own dumps of the
games.  Use **merged** ROM sets (MAME 0.289). Files are found by CRC.  Put the zips in `games/mame`, the MRA files in
`_Arcade` and the core in `_Arcade/cores`. The Ultimate Mortal Kombat 3 hacks (Plus,
Juggernauts, Tournament Edition and WaveNet) and Mortal Kombat Trilogy
(Backport, 2026-12-15), RC1, are in HBMAME's merged `umk3.zip` (289.8), which goes in
`games/hbmame`. Mortal Kombat Trilogy (Backport, 2026-12-20), RC2, needs only the hack's own
`mk3trlgy.zip`, which you build with its kit ([arcadepatches.com](https://arcadepatches.com/mk-trilogy/)):
take the one in the kit's `mister/games/mame` folder and put it in `games/hbmame`. RC1 and RC2 need a 64 MB
or 128 MB SDRAM module (see [Ultimate Mortal Kombat 3](docs/Ultimate-Mortal-Kombat-3.md#mortal-kombat-trilogy-arcade-backport)).

## Credits and references

- MAME Wolf Unit driver and T-Unit video: Alex Pasadyn, Zsolt Vasvari,
  Ernesto Corvi, Aaron Giles (thanks to Kurt Mahan); MAME TMS34010 core, DCS
  and Midway IC emulation (Aaron Giles) - the reference for this core's
  behaviour
- Texas Instruments TMS34010 User's Guide
- SDRAM controller and MiSTer framework: Sorgelig and the MiSTer-devel team
- CRT Adjust and CRT V-Size: Umberto Parisi (rmonic79), with Andrea Bogazzi
  (@asturur)
- Move List special moves: MAME's command.dat (Command List by Fabricio
  Coroquer, revised by AntoPISA); UMK3 Plus's list: MKKomplete's "Ultimate
  Mortal Kombat 3 Plus - Move List/Bios" (Ver. 2.0.0, [the page](https://icemantraveler.github.io/mkksg/fan_made/umk3plus/default.htm));
  window font: the MiSTer OSD's (Main_MiSTer); backgrounds: the games' own
  logos (Midway)
- [Template_MiSTer](https://github.com/MiSTer-devel/Template_MiSTer),
  [MiSTer-CRT-Adjust](https://github.com/rmonic79/MiSTer-CRT-Adjust)
- ppriest: [MiSTer-CoreSkill](https://github.com/ppriest/MiSTer-CoreSkill),
  the arcade core guidance used while developing and checking this core
- Mortal Kombat Trilogy (Arcade Backport): the arcade backport of Midway's
  Mortal Kombat Trilogy to the Wolf Unit is by Steve Gordon (the game's own
  credits); the core runs the hack's ROMs as released

### Cheat credits

The cheats for these games come from the MAME cheat collection
([mamecheat.co.uk](https://www.mamecheat.co.uk)), kept by Martin Pugh
(Pugsy) with the cheat finders named in its contributor list. The Cheats
menu offers the ones chosen for each game; the games' MAME files are not
used as they are: the core runs their addresses and values itself. A file
names the author of a ROM cheat in a comment; RAM cheats are credited to
the contributor list as a whole. Per game, as the files give it:

| Game | Credit in the MAME files |
|---|---|
| Mortal Kombat 3 | nolberto82: Hit Anywhere and Animality Needs No Mercy. Abystus: Smoke on Character Select, Bloody Floors, CPU Won't Avoid or Block and Smoke's Flipping Portrait |
| Ultimate Mortal Kombat 3 | nolberto82: Hit Anywhere. Abystus: Hiddens on Char Select, Single Opponent Endurance, Always Krispy! Easter Egg and Bloody Floors |
| WWF WrestleMania | Abystus: Walk Anywhere and Walk Through Opponent |
| 2 On 2 Open Ice Challenge, NBA Hangtime, NBA Maximum Hangtime, Rampage World Tour | no author is named for the cheats offered: the contributor list |

## License

GPL-3.0-or-later. Third-party modules keep their own licenses (see
`rtl/crt_adjust`).
