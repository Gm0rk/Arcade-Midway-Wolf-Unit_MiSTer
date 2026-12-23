//============================================================================
//  Midway Wolf Unit for MiSTer
//
//  Top level (emu): HPS interface, ROM loading, memories, per-game
//  configuration and inputs, the OSD's code players (hidden menus, Kombat
//  Kodes, finishing moves), video output with CRT Adjust and CRT V-Size,
//  audio. Nothing in sys/ is changed (MiSTer-devel rule): the CRT stage sits
//  here, in front of the framework's video path.
//
//  Clocks: everything runs from one 96 MHz clock (clk_sys). The 34010 and
//  the pixel clock (8 MHz) are clock enables derived from it.
//
//  Memory:
//    SDRAM  program ROM, DCS sound ROMs, security PIC, graphics ROM, and the
//           512 KB main RAM (in the top 512 KB of the module)
//    DDR3   the 1 MB frame store (VRAM)
//    BRAM   CMOS, palette, caches and line buffers
//
//  Sound: the DCS board (rtl/dcs_audio.sv: an ADSP-2105 at 10 MHz, its
//  sound ROMs in SDRAM, 16-bit mono at 31250 Hz).
//
//  This program is free software; you can redistribute it and/or modify it
//  under the terms of the GNU General Public License as published by the Free
//  Software Foundation; either version 3 of the License, or (at your option)
//  any later version.
//
//  Copyright (C) 2026 Gm0rk
//============================================================================

module emu
(
	`include "sys/emu_ports.vh"
);

///////// Default values for ports not used in this core /////////

assign ADC_BUS  = 'Z;
assign USER_OUT = '1;
assign {UART_RTS, UART_TXD, UART_DTR} = 0;
assign {SD_SCK, SD_MOSI, SD_CS} = 'Z;

assign VGA_F1        = 0;
assign VGA_SCALER    = 0;
assign VGA_DISABLE   = 0;
assign HDMI_FREEZE   = 0;
assign HDMI_BLACKOUT = 0;
assign HDMI_BOB_DEINT = 0;

assign LED_DISK  = 0;
assign LED_POWER = 0;
assign BUTTONS   = 0;

//////////////////////////////////////////////////////////////////
// OSD
//////////////////////////////////////////////////////////////////

`include "build_id.v"
`include "core_id.vh"   // CORE_NAME: Test or Production (see core_id.vh)
// The main page of every game: Video Settings (P1), Sound Options (P5: MK3,
// UMK3 and Open Ice), System Options (P2: the DIP Switches of the game, Service
// Credit, Tilt, then Service Menu), a blank, Extras (P8), a blank, Pause when
// OSD is Open, Reset and Reset and close OSD. Extras holds what the game adds,
// in alphabetical order: MK3 / UMK3 (lines H2) Auto Finishing Moves (P9),
// Cheats, Fixed AI Difficulty, Kombat Kodes (P3, with the Ultimate Kombat
// Kodes on it and its pages P4 Fight and Messages, P6 Kombat Zone and, on UMK3
// Plus, P7 Plus VS Kodes), Move List and Open EJB Menu; the other games
// Cheats, Fixed AI Difficulty, Secret Code List (Off / On; left and right turn
// its pages) and (the Hangtimes) Midway Menu (a trigger like Open EJB Menu:
// it closes the OSD). A set with no cheats has no Cheats line (MRA
// config byte 15 bit 4; on MK3 / UMK3 that is UMK3 Plus). See status_menumask
// for the mask bits. The framework reads at most 10,239 bytes of this string
// and has pages 1-9 only (all nine are in use; the DIP Switches are on the
// System Options page itself, and the Round 1 Winner Battles and Messages
// kodes are on the Fight page, P4, to leave P7 to UMK3 Plus's VS kodes).
localparam CONF_STR = {
	"A.", `CORE_NAME, ";;",
	"-;",
	"P1,Video Settings;",
	"P1-;",
	"P1O[2:1],Aspect Ratio,Original,Full Screen,[ARC1],[ARC2];",
	"P1O[5:3],Scandoubler Fx,None,HQ2x,CRT 25%,CRT 50%,CRT 75%;",
	"P1O[7:6],Scale,Normal,V-Integer,Narrower HV-Integer,Wider HV-Integer;",
	"P1-;",
	"P1O[14],Video Timing,Native 54.7Hz,57Hz;",
	"P1O[101],CRT Adjust,Off,On;",
	"H1P1O[100:96],CRT H-Size,0,+1,+2,+3,+4,+5,+6,+7,+8,+9,+10,+11,+12,+13,+14,+15,-16,-15,-14,-13,-12,-11,-10,-9,-8,-7,-6,-5,-4,-3,-2,-1;",
	"H1P1O[85:79],CRT H-Position,0,+1,+2,+3,+4,+5,+6,+7,+8,+9,+10,+11,+12,+13,+14,+15,+16,+17,+18,+19,+20,+21,+22,+23,+24,+25,+26,+27,+28,+29,+30,+31,+32,+33,+34,+35,+36,+37,+38,+39,+40,+41,+42,+43,+44,+45,+46,+47,+48,-48,-47,-46,-45,-44,-43,-42,-41,-40,-39,-38,-37,-36,-35,-34,-33,-32,-31,-30,-29,-28,-27,-26,-25,-24,-23,-22,-21,-20,-19,-18,-17,-16,-15,-14,-13,-12,-11,-10,-9,-8,-7,-6,-5,-4,-3,-2,-1;",
	"H1P1O[78:74],CRT V-Shift,0,+1,+2,+3,+4,+5,+6,+7,+8,+9,+10,+11,+12,+13,+14,+15,-16,-15,-14,-13,-12,-11,-10,-9,-8,-7,-6,-5,-4,-3,-2,-1;",
	"H1P1O[89:86],CRT V-Size,0,+1,+2,+3,+4,+5,+6,+7,-7,-6,-5,-4,-3,-2,-1;",
	"H1P1O[90],CRT V-Size Mode,PVM,Cabinet;",
	// the main page: Sound Options (MK3 / UMK3, Open Ice), System Options, Extras, then Pause when OSD is Open and Reset
	"H2P5,Sound Options;",
	"h2H7P5,Sound Options;",
	"P2,System Options;",
	"-;",
	"P8,Extras;",
	"-;",
	// System Options (P2, every game): the DIP Switches, one list in alphabetical order, each game's lines shown (see DSW),
	// then Service Menu (the test switch)
	"P2-;",
	"P2-,Dip Switches;",
	"H2P2O[127],Attract Sound,On,Off;",
	"h2H7P2O[127],Attract Sound,On,Off;",
	"H4P2O[126],Bill Validator,Off,On;",
	"h2H8P2O[126],Bill Validator,Off,On;",
	"H2P2O[94],Blood,On,Off;",
	"h2HAP2O[94],Cabinet,2-player,4-player;",
	"H2H4P2O[124:120],Coinage,USA-1,USA-2,USA-3,USA-4,USA-ECA,USA-Free Play,German-1,German-2,German-3,German-4,German-5,German-ECA,German-Free Play,French-1,French-2,French-3,French-4,French-ECA,French-Free Play;",
	"h2H9P2O[124:120],Coinage,USA-1,USA-2,USA-3,USA-4,USA-9,USA-10,USA-ECA,USA-Free Play,German-1,German-2,German-3,German-4,German-5,German-ECA,German-Free Play,French-1,French-2,French-3,French-4,French-11,French-12,French-ECA,French-Free Play;",
	"h2h4P2O[122:120],Coinage,1,2,3,4,ECA,Free Play;",
	"H4P2O[125],Coinage Source,CMOS,Dipswitch;",
	"h2h4P2O[125],Coinage Source,CMOS,Dipswitch;",
	"H4P2O[119],Counters,Two,One;",
	"h2h4P2O[116:115],Counters,One 1/1,One Totalizing,Two 1/1;",
	"h2h5P2O[114:113],Country,USA,French,German;",
	"h2H7P2O[95],Head Size,Normal,Large;",
	"h2h7P2O[117],Powerup Test,Off,On;",
	"h2H8P2O[94],Realtime Clock,No,Yes;",
	"P2T[12],Service Credit;",
	"P2O[118],Test Switch,Off,On;",
	"P2T[13],Tilt;",
	"H2P2O[95],Violence,On,Off;",
	"P2-;",
	"P2O[9],Service Menu,Off,On;",
	// Sound Options (P5; MK3 / UMK3 and Open Ice): Attract Sound (status bit 10, read at reset; the units are the MRA's,
	// tools/attract_sound.py). Build 112: UMK3's Spear Voice Fix (Build 89, status bit 17) is no longer an option: the
	// fix is always on where the MRA brings its patched program copy (Gm0rk: "Make Scorpion/Smoke spear sound default
	// and the only option for all that have the option. i can be removed from the osd."), see Hidden menus and cut content
	"P5O[10],Attract Sound,Default,Always On;",
	"P5-;",
	"P5-,Reset to Apply Changes;",
	// MK3 / UMK3: Kombat Kodes (P3, opened from the Extras page: the links to P4 Fight and Messages, P6 Kombat Zone
	// and, on UMK3 Plus, P7 Plus VS Kodes; then the Ultimate Kombat Kodes with their note and Clear Kombat Kode,
	// which come after the other kodes in the string because a page lists its lines in file order and the kode
	// lines are in KODE_BITS order, see tools/kombat_kodes.py)
	"P3-;",
	"P3P4,Fight and Messages;",
	"H6P3P6,Kombat Zone;",
	"h4H6P3P7,Plus VS Kodes;",
	"P4-;",
	"P4RI,Throwing Disabled 100-100;",
	"P4RJ,Blocking Disabled 020-020;",
	"P4RK,No Powerbars 987-123;",
	"P4RL,Unlimited Run 466-466;",
	"P4RM,Dark Kombat 688-422;",
	"H5P4RN,Randper Kombat 460-460;",
	"h5P4RN,Randper Kombat 411-411;",
	"P4RO,Psycho Kombat 985-125;",
	"H5P4RP,P1 Half Power 033-000;",
	"h5P4RP,P1 Half Power 303-000;",
	"H5P4RQ,P2 Half Power 000-033;",
	"h5P4RQ,P2 Half Power 000-303;",
	"P4RR,P1 Quarter Power 707-000;",
	"P4RS,P2 Quarter Power 000-707;",
	"H6P4RT,Sans Power 044-440;",
	"H6P4RU,Uppercut Recovery 788-322;",
	"H6P4RV,Throwing Encouraged 010-010;",
	"H6P4r0,Silent Kombat 300-300;",
	"H6P4r1,Explosive Kombat 227-227;",
	"H6P4r2,Explosive No Throws 022-220;",
	"P4r3,Galaga 642-468;",
	"P4-;",
	"P4-,Round 1 Winner Battles;",
	"P4r4,Motaro 969-141;",
	"P4r5,Shao Kahn 033-564;",
	"P4r6,Noob Saibot 769-342;",
	"P4r7,Smoke 205-205;",
	"P6-;",
	"H6P6r8,Subway 880-088;",
	"H6P6r9,Street 079-035;",
	"H6P6rA,Rooftop 343-343;",
	"H6P6rB,Kahn's Tower 880-220;",
	"H6P6rC,The Bridge 077-022;",
	"H6P6rD,Soul Chamber 123-901;",
	"H6P6rE,Bell Tower 091-190;",
	"H6P6rF,Kombat Temple 600-040;",
	"H6P6rG,The Graveyard 666-333;",
	"H6P6rH,The Pit 3 820-028;",
	"H6P6rI,River Kombat 002-003;",
	"H6P6rJ,Scorpion's Lair 666-444;",
	"H6P6rK,Kahn's Kave 004-700;",
	"H6P6rL,Jade's Desert 330-033;",
	"H6P6rM,Scislac Busorez 933-933;",
	"H6P6rN,Noob Saibot Dorfen 050-050;",
	"P4-;",
	"P4-,Messages;",
	"P4rO,Hold Flippers 987-666;",
	"P4R[103],No Fear 282-282;",
	"P4R[104],No Knowledge 123-926;",
	"H6P4R[105],Revision 999-999;",
	"H5H6P4R[106],MK Live Tour 550-550;",
	"h5H6P4R[106],MK Live Tour 101-000;",
	"H5H6P4R[107],Rain Can Be Found 717-313;",
	"h5H6P4R[107],Rain Can Be Found 000-101;",
	"H6P4R[108],Don't Jump At Me 448-844;",
	"H5H6P4R[11],Skunky !! 122-221;",
	"h5H6P4R[11],Skunky !! 100-001;",
	"H6P4R[64],Whatcha Gun Do ? 004-400;",
	"HFP3-;",
	"HFP3-,Ultimate Kombat Kodes;",
	"H4H6HFP3R[65], Mileena 22264-22264;",
	"H4H6HFP3R[66], Ermac 12344-44321;",
	"H4H6HFP3R[67], Classic Sub-Zero 81835-81835;",
	"h4H6P3R[65], Chameleon 78737-87465;",
	"h4H6P3R[66], Super Sub-Zero 53555-04552;",
	"h4H6P3R[67], Triborg 82796-67984;",
	"h6P3R[73], Smoke 10902-22234;",
	"HFP3-;",
	"HFP3-,Set at the next game over;",
	"HFP3-,while the fighter is locked;",
	"P3-;",
	"P3R[92],Clear Kombat Kode;",
	// UMK3 Plus: its 16 VS kodes, one button each, on a page of their own (P7): the bits are the ones the DIP lines
	// it does not show (Counters, Coinage, Coinage Source, Bill Validator), 15, 109-112 and three more nothing there uses
	"h4H6P7-;",
	"h4H6P7-,Entered at the next VS screen;",
	"h4H6P7R[15],Life Bars 123-123;",
	"h4H6P7R[109],P1 Life Bar 123-100;",
	"h4H6P7R[110],P2 Life Bar 100-123;",
	"h4H6P7R[111],Suswerd Het II 220-022;",
	"h4H6P7R[112],Hidden Portal 033-330;",
	"h4H6P7R[119],Running Disabled 777-777;",
	"h4H6P7R[120],No Blockjabs 123-321;",
	"h4H6P7R[121],The Bank 222-888;",
	"h4H6P7R[122],Super Uppercuts 121-212;",
	"h4H6P7R[123],Fast Uppercuts 212-121;",
	"h4H6P7R[124],Kolorful Kombat 414-259;",
	"h4H6P7R[125],Bloody Kombat 021-483;",
	"h4H6P7R[126],Bloody Kolorful 061-291;",
	"h4H6P7R[93],Doge Kombat 696-969;",
	"h4H6P7R[17],Kritical Kombat 072-179;",
	"h4H6P7R[73],Randper Original 444-444;",
	// Auto Finishing Moves (P9, opened from the Extras page): tools/finishing_moves.py --write writes these lines
	"P9-;",
	"h6P9O[72:68],Character,Cyrax,Jax,Kabal,Kano,Kung Lao,Liu Kang,Nightwolf,Sektor,Shang Tsung,Sheeva,Sindel,Smoke,Sonya,Stryker,Sub-Zero;",
	"H6P9O[72:68],Character,Classic Sub-Zero,Cyrax,Ermac,Human Smoke,Jade,Jax,Kabal,Kano,Kitana,Kung Lao,Liu Kang,Mileena,Nightwolf,Reptile,Scorpion,Sektor,Shang Tsung,Sheeva,Sindel,Smoke,Sonya,Stryker,Sub-Zero;",
	"P9-;",
	"H9HDP9rP,Eye Laser      Outside-half;",
	"h7h8h9hAhBhChDhEP9rP,Kiss of Death      Anywhere;",
	"H7hBhChDhEP9rP,Arm Blades            Close;",
	"H7HDP9rP,Spirit Light          Close;",
	"h7h8h9hAHCP9rP,Ice Breath     Outside-half;",
	"h7h8h9hAHBP9rP,Taser           Full screen;",
	"H8HCP9rP,Scream                Close;",
	"h7h8h9hAHEP9rP,Compactor     Sweep-outside;",
	"H7HBP9rP,Self-Destruct         Close;",
	"h7h8h9hAHDP9rP,Tornado            Anywhere;",
	"H8HBP9rP,Head Inflation   Sweep-half;",
	"H7HCP9rP,Ground Pound          Close;",
	"H8HDP9rP,Spike Bed             Close;",
	"H8hBhChDhEP9rP,Inferno            Anywhere;",
	"H7HEh3P9rP,Earth Bomb     Half or full;",
	"H9HBP9rP,Fan Decap             Close;",
	"H9hBhChDhEP9rP,Staff Shake           Close;",
	"H9HEP9rP,Nail Spit      Half or full;",
	"H9HCP9rP,Hell Clones           Close;",
	"HAHEP9rP,Head Snack     Outside-half;",
	"HAHBP9rP,TK Slam          Sweep-half;",
	"HAHCP9rP,Head Rip              Close;",
	"HAHDh4P9rP,Fatality       Outside-half;",
	"H9HDP9rQ,Skeleton Rip          Close;",
	"h7h8h9hAhBhChDhEh3P9rQ,Bubble Crush   Half or full;",
	"H7hBhChDhEP9rQ,Giant Stomp    Half or full;",
	"H7HDP9rQ,Axe Lightning  Outside-half;",
	"h7h8h9hAHCP9rQ,Freeze Shatter        Close;",
	"h7h8h9hAHBP9rQ,Time Bomb             Close;",
	"H8HCP9rQ,Hair Spin     Close-outside;",
	"h7h8h9hAHEP9rQ,Flamethrower    Half screen;",
	"H7HBP9rQ,Helicopter         Anywhere;",
	"h7h8h9hAHDP9rQ,Hat Slice       Close-sweep;",
	"H8HBh3P9rQ,Scary Face            Close;",
	"H8HBH3P9rQ,Scary Face         Anywhere;",
	"H7HCP9rQ,Skin Rip              Close;",
	"H8HDP9rQ,Soul Steal            Close;",
	"H8hBhChDhEP9rQ,Arcade Drop        Anywhere;",
	"H7HEh3P9rQ,Bomb Swallow  Sweep-outside;",
	"H9HBP9rQ,Kiss of Death         Close;",
	"H9hBhChDhEP9rQ,Staff Impale          Close;",
	"H9HEP9rQ,Bone Spit             Close;",
	"H9HCP9rQ,Toasty         Outside-half;",
	"HAHEP9rQ,Acid Spit             Sweep;",
	"HAhChEP9rQ,Head Punch            Close;",
	"HAHCh4P9rQ,Fatality              Close;",
	"hEP9rR,Stage Fatality        Close;",
	"h7HEP9rR,Stage Fatality        Close;",
	"H7HEh3P9rR,Stage Fatality        Close;",
	"h9hAhDhEh3P9rT,Friendship         Anywhere;",
	"h7hAHDh3P9rT,Friendship         Anywhere;",
	"H7HDh3P9rT,Friendship       Past sweep;",
	"h9hAHEh3P9rT,Friendship     Half or full;",
	"H9hChDP9rT,Friendship         Anywhere;",
	"H9HCP9rT,Friendship      Close-sweep;",
	"HAHEP9rT,Friendship      Close-sweep;",
	"HAHBh4P9rT,Friendship       Past sweep;",
	"HAHCh4P9rT,Friendship      Close-sweep;",
	"HAHDh4P9rT,Friendship         Anywhere;",
	"H9P9rU,Babality           Anywhere;",
	"HAhBhCP9rU,Babality           Anywhere;",
	"h9hAh3P9rU,Babality           Anywhere;",
	"HAhDhEh4P9rU,Babality           Anywhere;",
	"hBP9rV,Mercy            Past sweep;",
	"h7HBP9rV,Mercy            Past sweep;",
	"H7HBh3P9rV,Mercy            Past sweep;",
	"h8hAhBhEP9rS,Animality             Close;",
	"h7HEP9rS,Animality             Close;",
	"h7h8h9hAHBP9rS,Animality             Sweep;",
	"H8HCP9rS,Animality          Anywhere;",
	"H7HBh3P9rS,Animality             Close;",
	"H8HBh3P9rS,Animality             Close;",
	"H8hBhCP9rS,Animality     Sweep-outside;",
	"H7HEH3P9rS,Animality        Past sweep;",
	"H9HBP9rS,Animality       Close-sweep;",
	"HAHBh4P9rS,Animality             Close;",
	"P9-;",
	"P9R[91],Clear the set move;",
	"hEH3P9-;",
	"h7HEH3P9-;",
	"HAhBhEP9-;",
	"H7HEP9-;",
	"HAHBH4P9-;",
	"P9-,Select a finishing move;",
	"P9-,and move to the;",
	"P9-,required distance;",
	// Extras (P8, every game): the lines of each game in alphabetical order. MK3 / UMK3: Auto Finishing Moves (P9),
	// Cheats (not on a set with no cheats), Fixed AI Difficulty (status bits 116-113; the board holds the CPU level,
	// rtl/midway_wunit.sv), Kombat Kodes (P3), Move List, Open EJB Menu. Stage Order (status bit 102: Normal, Random;
	// not on UMK3 Plus, mask bit 4) is out of the page from Build 90 (Gm0rk: "hide the stage select order option in the
	// osd until we can work things out more"); to put it back, its line goes here again, after Open EJB Menu's
	// lines (H2H4P8O[102],Stage Order,Normal,Random), and st_on below. Open Ice, WWF, NBA Hangtime, Maximum Hangtime:
	// Cheats, Fixed AI Difficulty (status bits 72-68; the MRA's call sites, rtl/wunit_cheat.sv; hidden without sites),
	// Secret Code List (Hangtimes bit 92, Open Ice bit 110: Off / On; the window stays up until it is turned Off and
	// left and right turn its pages), Midway Menu (Hangtimes: a trigger on bit 16, like Open EJB Menu). Rampage: Cheats.
	"P8-;",
	"H0H2P8P9,Auto Finishing Moves;",
	"H2h0hFP8P9,Auto Finishing Moves;",
	"H2H4HFP8C,Cheats;",
	"h2HCP8C,Cheats;",
	"H2P8O[116:113],Fixed AI Difficulty,Off,0,1,2,3,4,5,6,7,8,9;",
	"h2H7HBP8O[72:68],Fixed AI Difficulty,Off,1,2,3,4,5,6,7,8,9,10;",
	"h2H8HBP8O[72:68],Fixed AI Difficulty,Off,1,2,3,4,5,6,7,8,9,10;",
	"h2h5HBP8O[72:68],Fixed AI Difficulty,Off,1,2,3,4,5;",
	"H0H2P8P3,Kombat Kodes;",
	"H2h0hFP8P3,Kombat Kodes;",
	"H2P8O[117],Move List,Off,On;",
	"H0H2P8R[16],Open EJB Menu (Attract Mode);",
	"H0H2P8-,  Hidden Alternate Test Menu;",
	"h2H3P8O[92],Secret Code List,Off,On;",
	"h2H7P8O[110],Secret Code List,Off,On;",
	"h2H3P8R[16],Midway Menu;",
	"O[8],Pause when OSD is Open,On,Off;",
	"-;",
	"T[0],Reset;",
	"R[0],Reset and close OSD;",
	"J1,B1,B2,B3,B4,B5,B6,Start,Coin,Test,Pause;",
	"jn,A,B,X,Y,L,R,Start,Select,,;",
	"I,Kode set for next VS screen,Kode set for next game over,Kombat Kode entered,FINISH HIM is over: the move\nstays set,Not this fighter's FINISH HIM:\nthe move waits for a later one,Finishing move entered,Finishing moves need this release's MRA,The winner has no such move,The game did not take the move,Too close: step back,Too far: step closer,Finishing move set: it plays\nat the winner's FINISH HIM,Set finishing move cleared,Mercy is only in round 3:\nthe move waits for a later one,Kombat Kode cleared,No Kombat Kode was waiting,This game shows no Ultimate\nKombat Kode screen,This game's EJB menu code\nis not in its program,This set needs a 64 MB\nor 128 MB SDRAM module;",
	"V,v",`BUILD_DATE
};

// OSD items a game has (see "Hidden menus and cut content")
reg         is_mk;                   // MK3 / UMK3: EJB menu, Kombat Kodes
reg         is_umk3;                 // UMK3: its own Kombat Kodes
wire        kode_info_req;           // the Kombat Kode player's OSD messages
reg         ejb_info_req;            // Open EJB Menu on a game without the menu's code (Build 98): message 18
reg         room_info_req;           // Build 102: the set needs a 64 MB or 128 MB SDRAM module: message 19 (20 until Build 105)
wire [15:0] sdram_sz;                // the module's size from Main_MiSTer: [15] known, [1:0] 1 32 MB, 2 64 MB, 3 128 MB
wire  [7:0] kode_info;
wire        fin_info_req;            // the finishing move player's
wire  [7:0] fin_info;
wire [15:0] fin_menu;                // and its menu mask bits
reg         is_hangtime;             // NBA Hangtime / Maximum Hangtime: Midway Menu, Secret Code List
reg         is_openice;              // 2 On 2 Open Ice Challenge: its Secret Code List line
reg         is_wwf;                  // WWF WrestleMania
reg         is_rampage;              // Rampage World Tour
reg         dif_have;                // the MRA names call sites of the game's difficulty (the Fixed AI Difficulty option shows)
reg         alt_present;             // the MRA brought a patched program copy (UMK3)
reg         plus_clr;                // one clock when a UMK3 Plus set has loaded: clears the bits below
// UMK3 Plus's VS kodes' buttons (status bits 15, 109-112, 119-126, 93, 17, 73): the dead settings an
// older build saved there are cleared once, so that a stale 1 cannot hide a button's first press
localparam [127:0] PLUS_VS_MASK = (128'd1 << 15) | (128'hF << 109) | (128'hFF << 119) | (128'd1 << 93) |
                                  (128'd1 << 17) | (128'd1 << 73);

wire        forced_scandoubler;
wire        direct_video;
wire        vm_tog;                 // toggles when the frame rate crosses 55 Hz: MiSTer measures again (see "Y/C")
wire  [1:0] buttons;
wire [127:0] status;
wire [10:0] ps2_key;
wire [31:0] joy0, joy1, joy2, joy3;
wire [21:0] gamma_bus;

wire        ioctl_download;
wire        ioctl_upload;
wire        ioctl_upload_req;
wire [15:0] ioctl_index;
wire        ioctl_wr;
wire        ioctl_rd;
wire [26:0] ioctl_addr;
wire [15:0] ioctl_dout;
wire [15:0] ioctl_din;
reg         ioctl_wait;

hps_io #(.CONF_STR(CONF_STR), .CONF_STR_BRAM(1), .WIDE(1)) hps_io
(
	.clk_sys             (clk_sys),
	.HPS_BUS             (HPS_BUS),
	.EXT_BUS             (),
	.gamma_bus           (gamma_bus),
	.sdram_sz            (sdram_sz),

	.forced_scandoubler  (forced_scandoubler),
	.direct_video        (direct_video),
	.new_vmode           (vm_tog),

	.buttons             (buttons),
	.status              (status),
	.info_req            (kode_info_req | fin_info_req | ejb_info_req | room_info_req),
	.info                (fin_info_req ? fin_info : ejb_info_req ? 8'd18 : room_info_req ? 8'd19 : kode_info),

	// no option is written back to the OSD (the Midway Menu is a trigger now)
	.status_in           (status & ~PLUS_VS_MASK),
	.status_set          (plus_clr),

	// bits (set: an H line hides): 1 CRT Adjust off, 2 not MK3 / UMK3 (H2:
	// their lines, h2: the other games'), 4 WWF or a Hangtime, on MK3 / UMK3
	// UMK3 Plus (its own Kombat Kodes, no Cheats item; the lines that use 4
	// for the other games carry h2 or H2 as well), 5 a
	// Hangtime (its lines carry h2: on MK3 / UMK3 bit 5 is UMK3 Tournament
	// Edition's, Build 98: its six kode lines with its own numbers, h5, in
	// place of the stock ones, H5), 6 not UMK3. Bits 3 and
	// 7-14 are on MK3 / UMK3 the finishing moves' (character, MK3 1.x
	// table; their lines are on the MK-only page P9; Build 105: the
	// characters of group 0 have no bit of their own, their lines carry
	// h7h8h9hA; Build 113: nor those of index 3, hBhChDhE, and the places
	// are tools/finishing_moves.py's PLACE, which freed bit 15), and bit 0
	// (Build 105) is set on a set the core's MK3 / UMK3 extras are not on
	// yet (MRA config byte 1068 bit 0, Mortal Kombat Trilogy): their lines
	// carry H0 and hide (Gm0rk: "Instead of 'The core's extras are not on
	// this set yet' just hide the osd item."): Auto Finishing Moves,
	// Kombat Kodes and Open EJB Menu (and Spear Voice Fix until Build 108,
	// which gives the set its patched copy, and Move List until Build 110,
	// which gives it its own list). Build 113 (Gm0rk: "Some alternate mras
	// have grayed out option. Remove any options from the osd that arent
	// available."): bit 15 is set on the hacks whose MRA has no cheats and
	// whose game never shows the Ultimate Kombat Kode screen (Juggernauts,
	// Tournament Edition, WaveNet: mk_bare): the Cheats line (Main_MiSTer
	// greys it out when the MRA has none) and the Ultimate Kombat Kodes
	// carry HF; bit 0 is set on WaveNet too (cfg_noejb: no EJB menu code in
	// its program), so Open EJB Menu hides there, and the Auto Finishing
	// Moves and Kombat Kodes links have a second line, h0hF, for WaveNet
	// (bits 0 and F set; Trilogy has F clear). On the other games 3
	// not a Hangtime, 7 not Open Ice, 8 not WWF, 9 not Open Ice or Rampage,
	// A (10) not a Hangtime or Open Ice, B (11) no Fixed AI Difficulty call
	// sites in the MRA, C (12) the MRA has no cheats (no Cheats line)
	.status_menumask     (is_mk ? {mk_bare, fin_menu[14:7], ~is_umk3, cfg_te, cfg_plus, fin_menu[3], 1'b0, ~status[101], cfg_noext | cfg_noejb} :
	                              {3'b111, cfg_nocheat, ~dif_have, ~(is_hangtime | is_openice), ~(is_openice | is_rampage), ~is_wwf, ~is_openice,
	                               1'b1, is_hangtime, is_wwf | is_hangtime, ~is_hangtime, 1'b1, ~status[101], 1'b1}),

	.ps2_key             (ps2_key),

	.joystick_0          (joy0),
	.joystick_1          (joy1),
	.joystick_2          (joy2),
	.joystick_3          (joy3),

	.ioctl_download      (ioctl_download),
	.ioctl_upload        (ioctl_upload),
	.ioctl_upload_req    (ioctl_upload_req),
	.ioctl_upload_index  (8'd2),
	.ioctl_index         (ioctl_index),
	.ioctl_wr            (ioctl_wr),
	.ioctl_rd            (ioctl_rd),
	.ioctl_addr          (ioctl_addr),
	.ioctl_dout          (ioctl_dout),
	.ioctl_din           (ioctl_din),
	.ioctl_wait          (ioctl_wait)
);

//////////////////////////////////////////////////////////////////
// Clocks and reset
//////////////////////////////////////////////////////////////////

wire clk_sys;
wire pll_locked;

pll pll
(
	.refclk   (CLK_50M),
	.rst      (1'b0),
	.outclk_0 (clk_sys),
	.locked   (pll_locked)
);

wire rom_download = ioctl_download && (ioctl_index == 16'd0);
reg  rom_loaded = 1'b0;
reg  rom_was_dl;

// The NVRAM file follows the ROMs in a separate transfer. Hold the board in
// reset for half a second after any download so the game never boots on an
// empty CMOS that is about to be replaced. The Cheats menu's transfers (index
// 255, one at every switch of a cheat) are not downloads of that kind: the
// game keeps running.
reg  [25:0] boot_hold;
always @(posedge clk_sys) begin
	if (ioctl_download && ioctl_index != 16'd255)
		boot_hold <= 26'd48_000_000;
	else if (boot_hold != 26'd0)
		boot_hold <= boot_hold - 26'd1;
end

wire ram_clearing;
// the core's reset, registered: its sources (a 26-bit count among them) and
// its fan-out into every block then each get a clock of their own; this
// also takes the framework's RESET into clk_sys
reg  no_room = 1'b0;                // Build 102: the set needs more SDRAM than the module has (see below)
wire reset_in = RESET | status[0] | buttons[1] | rom_download | ~rom_loaded | (boot_hold != 26'd0) | ram_clearing |
                no_room;
reg  reset = 1'b1;
always @(posedge clk_sys) reset <= reset_in;

// Sound Options: Attract Sound (Always On) is read while the core is in reset, so a change
// applies at the next reset (the OSD says "Reset to Apply Changes")
reg at_on = 1'b0;
always @(posedge clk_sys) if (reset) at_on <= status[10];

//////////////////////////////////////////////////////////////////
// Game configuration
//
// MRA ROM index 1: byte 0 the game id, bytes 1-8 where each 4 MB slot of
// MAME's graphics region went in the ROM image (FF: not present), byte 9
// FF, bytes 10-11 where a patched copy of the program ROM starts (8 KB
// units, little endian; 0: none), bytes 12-13 the word in main RAM of the
// game's state variable that the Kombat Kode and finishing move players
// watch (MK3, UMK3; little endian; 0: none; Build 94: on WWF and the
// Hangtimes the one Fixed AI Difficulty watches, bits 17-16 of the word in
// byte 40; tools/ai_level.py state_word()), byte 14 the finishing moves'
// table on MK3 / UMK3 (rtl/wunit_finish.sv: 0 none, 1 UMK3 / MK3 2.x, 2
// MK3 1.x) and on the Hangtimes the secret player variant
// (tools/hangtime_secrets.py: 0 none, 1 NBA Hangtime, 2-4 Maximum
// Hangtime L1.03, L1.0 / M1.0, L0.9). Bytes 15-1055 are the MK3 / UMK3
// direct finishers (rtl/wunit_finish.sv, tools/finishing_moves.py): byte 15
// flags (bit 0 the sites below are valid, bit 1 the set's moves are direct
// finishers only: its sequences are not the table's), bytes 16-31 0, then
// 256 sites at bytes 32 on, 4 bytes each by character * 8 + move slot: a
// 16-bit little endian word (the low 16 bits of the word address of the
// move's table entry's frame limit in the program ROM), then one in which
// bit 15 says there is a site and bits 2-0 are the address's bits 18-16.
// Open Ice, WWF and the Hangtimes: bytes 28-39 the Fixed AI Difficulty's
// sites (below), then (WWF, the Hangtimes; Build 94) bytes 40-41 the state
// word's bits 17-16 and a 0.
// Older MRAs end at byte 9, 11, 13 or 15 (WWF and the Hangtimes at 39).
//////////////////////////////////////////////////////////////////

localparam G_MK3      = 3'd0;    // Mortal Kombat 3
localparam G_UMK3     = 3'd1;    // Ultimate Mortal Kombat 3
localparam G_WWF      = 3'd2;    // WWF WrestleMania
localparam G_OPENICE  = 3'd3;    // 2 On 2 Open Ice Challenge
localparam G_NBAHANGT = 3'd4;    // NBA Hangtime, NBA Maximum Hangtime
localparam G_RMPGWT   = 3'd5;    // Rampage World Tour

reg   [2:0] game_id;
reg  [63:0] gfx_slots;
reg  [11:0] cfg_year;            // the game's year (security PIC date)
reg         cfg_io_remap;        // WWF: I/O order chosen by the game
reg         cfg_pal_ring;        // UMK3: MAME's palette-ring penalty
reg   [1:0] cfg_layout;

localparam L_MK = 2'd0, L_WWF = 2'd1, L_4P = 2'd2, L_3P = 2'd3;

always @(posedge clk_sys) begin
	cfg_year     <= 12'd1994;
	cfg_io_remap <= 1'b0;
	cfg_pal_ring <= 1'b0;
	cfg_layout   <= L_MK;
	case (game_id)
		G_MK3:      ;
		G_UMK3:     cfg_pal_ring <= 1'b1;
		G_WWF:      begin cfg_year <= 12'd1995; cfg_io_remap <= 1'b1; cfg_layout <= L_WWF; end
		G_OPENICE:  begin cfg_year <= 12'd1995; cfg_layout <= L_4P; end
		G_NBAHANGT: begin cfg_year <= 12'd1996; cfg_layout <= L_4P; end
		G_RMPGWT:   begin cfg_year <= 12'd1997; cfg_layout <= L_3P; end
		default: ;
	endcase
end

//////////////////////////////////////////////////////////////////
// Downloads: ROMs (index 0), game configuration (1), NVRAM (2). The MRAs
// carry no DIP switches: they are in the core's OSD (see DSW)
//
// ROM layout (byte addresses, the same in the MRA and in SDRAM):
//   0x000000  program, 1 MB (16-bit little endian)
//   0x100000  DCS sound ROMs, 4 x 1 MB
//   0x500000  security PIC program, 8 KB
//   0x502000  graphics, the used 4 MB slots of MAME's video region
// Main RAM is the top 512 KB of the SDRAM (0x1F80000); it is cleared after
// each ROM download, as MAME starts with it zeroed.
//////////////////////////////////////////////////////////////////

reg   [7:0] cfg [0:41];              // the configuration bytes as they arrive
reg  [15:0] cfg_alt;                 // patched program copy, 8 KB units (0: none)
reg  [17:0] cfg_kstate;              // the game's state variable, word in main RAM (0: none; bits 17-16 from byte 40 on WWF and the Hangtimes)
reg  [15:0] cfg_lvl;                 // the CPU opponent's level word, word in main RAM (0: none; MK3, UMK3)
reg   [1:0] cfg_fin;                 // the finishing moves' table (0: none)
reg   [2:0] cfg_ht;                  // the Hangtimes' secret player variant (0: none)
reg         cfg_fd_on;               // the MRA has direct finisher sites
reg         cfg_fd_only;             // ... and the moves are not to be typed
reg         cfg_fd_gate;             // ... and the moves' distance windows hold (the core refuses outside them)
reg         cfg_plus_d;
reg         cfg_plus;                // UMK3 Plus (MRA config byte 15 bit 3): the Move List has pages of its own (25 fighters), the
                                     // Ultimate Kombat Kodes are its own three, and there is no Cheats item (menu mask bit 4)
reg         cfg_nocheat;             // the MRA has no <cheats> (MRA config byte 15 bit 4: UMK3 Plus, WWF proto 2.01): no Cheats line
                                     // (menu mask bit 12 on the games that are not MK3 / UMK3; on those only Plus has none)
reg         cfg_te;                  // Build 98, UMK3 (byte 15 bit 5): six VS kodes have Tournament Edition 2.0.042's numbers
                                     // (the kode player enters them; menu mask bit 5 shows their lines)
reg         cfg_noukk;               // Build 98, UMK3 (byte 15 bit 6): the game never shows the Ultimate Kombat Kode screen
                                     // (the HBMAME hacks Juggernauts, Tournament Edition, WaveNet): those kodes are refused
reg         cfg_noejb;               // Build 98, MK3 / UMK3 (byte 15 bit 7): the EJB menu's button code is not in the program
wire        mk_bare = cfg_noukk | (cfg_nocheat & ~cfg_plus);   // Build 113: no cheats, no UKK screen (menu mask bit 15)
                                     // (UMK3 WaveNet): Open EJB Menu says so (message 18) instead of entering it
reg  [18:0] cfg_at_a0, cfg_at_a1;    // the attract sound's lowering: its two words in the program ROM (MK3, UMK3, Open Ice)
reg  [15:0] cfg_at_w0, cfg_at_w1;    // ... and the words they become (0: no unit)
reg  [75:0] cfg_dif_a;               // Fixed AI Difficulty (Open Ice, WWF, the Hangtimes): four call sites in the program ROM, 19 bits each (0: none)
reg  [18:0] cfg_st_a;                // Stage Order: Random (MK3, UMK3): the stage site in the program ROM (0: none), config bytes 28-30
reg         cfg_st_kind;             // its kind (byte 30 bit 7: 0 MOVE @stage,Rd, 1 a one-word load)
reg   [4:0] cfg_st_reg;              // its register (byte 31)
reg   [7:0] cfg_rd [0:5];            // Build 89 (MK3, UMK3): config bytes 1056-1061, the fighters' dizzy and stance loops
reg   [7:0] cfg_bg [0:5];            // Build 102: config bytes 1064-1069 (sets bigger than 32 MB, see below)
reg   [7:0] cfg_pr [0:3];            // Build 114: config bytes 1070-1073 (the palette ring's pointers, see below)
reg  [17:0] cfg_ring;                // Build 114: main RAM word of the first palette ring pointer word
reg  [12:0] cfg_prog_lo;             // ... a 2 MB program's lower MB in SDRAM, 8 KB units (0: a 1 MB program)
reg  [12:0] cfg_snd_hi;              // ... the sound ROMs U6-U9 in SDRAM, 8 KB units (0: U2-U5 only)
reg         cfg_noext;               // ... MK3 / UMK3 family: the core's extras are not on this set yet (Build 105: their OSD lines
                                     // hide, menu mask bit 0; Fixed AI Difficulty and Attract Sound go by their own bytes)
reg         cfg_mlt;                 // ... Build 110, UMK3 family: the set's own Move List, Mortal Kombat Trilogy's (byte 1068
                                     // bit 1: pages 92-126 over logo 6, tools/move_list.py; Build 112: or bit 0)
reg  [18:0] cfg_rd_diz, cfg_rd_stn;  // ... as word indexes in the program ROM (0: none; tools/finish_ready.py)

// the direct finisher sites (config bytes 32 on): the low 16 bits of a
// move's frame limit word address, and {site present, address bits 18-16}
wire [26:0] fd_off = ioctl_addr - 27'd32;
wire        fd_wr  = ioctl_wr && ioctl_index == 16'd1 && ioctl_addr >= 27'd32 && fd_off < 27'd1024;
wire  [7:0] fd_a;                    // the finishing move player's pick: character * 8 + slot
reg  [15:0] fd_lo [0:255];
reg   [3:0] fd_hi [0:255];
reg  [15:0] fd_ql;
reg   [3:0] fd_qh;

always @(posedge clk_sys) begin
	if (fd_wr) begin
		if (!fd_off[1]) fd_lo[fd_off[9:2]] <= ioctl_dout[15:0];
		else            fd_hi[fd_off[9:2]] <= {ioctl_dout[15], ioctl_dout[2:0]};
	end
	fd_ql <= fd_lo[fd_a];
	fd_qh <= fd_hi[fd_a];
end

always @(posedge clk_sys) begin
	if (ioctl_wr && ioctl_index == 16'd1 && ioctl_addr == 27'd0) begin
		// a new configuration: forget the optional bytes of the last one
		cfg_rd[0] <= 8'd0;
		cfg_rd[1] <= 8'd0;
		cfg_rd[2] <= 8'd0;
		cfg_rd[3] <= 8'd0;
		cfg_rd[4] <= 8'd0;
		cfg_rd[5] <= 8'd0;
		cfg_bg[0] <= 8'd0;
		cfg_bg[1] <= 8'd0;
		cfg_bg[2] <= 8'd0;
		cfg_bg[3] <= 8'd0;
		cfg_bg[4] <= 8'd0;
		cfg_bg[5] <= 8'd0;
		cfg_pr[0] <= 8'd0;
		cfg_pr[1] <= 8'd0;
		cfg_pr[2] <= 8'd0;
		cfg_pr[3] <= 8'd0;
		cfg[10] <= 8'd0;
		cfg[11] <= 8'd0;
		cfg[12] <= 8'd0;
		cfg[13] <= 8'd0;
		cfg[14] <= 8'd0;
		cfg[15] <= 8'd0;
		cfg[16] <= 8'd0;
		cfg[17] <= 8'd0;
		cfg[18] <= 8'd0;
		cfg[19] <= 8'd0;
		cfg[20] <= 8'd0;
		cfg[21] <= 8'd0;
		cfg[22] <= 8'd0;
		cfg[23] <= 8'd0;
		cfg[24] <= 8'd0;
		cfg[25] <= 8'd0;
		cfg[26] <= 8'd0;
		cfg[27] <= 8'd0;
		cfg[28] <= 8'd0;
		cfg[29] <= 8'd0;
		cfg[30] <= 8'd0;
		cfg[31] <= 8'd0;
		cfg[32] <= 8'd0;
		cfg[33] <= 8'd0;
		cfg[34] <= 8'd0;
		cfg[35] <= 8'd0;
		cfg[36] <= 8'd0;
		cfg[37] <= 8'd0;
		cfg[38] <= 8'd0;
		cfg[39] <= 8'd0;
		cfg[40] <= 8'd0;
		cfg[41] <= 8'd0;
	end
	if (ioctl_wr && ioctl_index == 16'd1 && ioctl_addr < 27'd42) begin
		cfg[ioctl_addr[5:0]]         <= ioctl_dout[7:0];
		cfg[ioctl_addr[5:0] + 6'd1]  <= ioctl_dout[15:8];
	end
	if (ioctl_wr && ioctl_index == 16'd1 && ioctl_addr >= 27'd1056 && ioctl_addr < 27'd1062) begin
		cfg_rd[ioctl_addr[2:0]]        <= ioctl_dout[7:0];
		cfg_rd[ioctl_addr[2:0] + 3'd1] <= ioctl_dout[15:8];
	end
	if (ioctl_wr && ioctl_index == 16'd1 && ioctl_addr >= 27'd1064 && ioctl_addr < 27'd1070) begin
		cfg_bg[ioctl_addr[2:0]]        <= ioctl_dout[7:0];
		cfg_bg[ioctl_addr[2:0] + 3'd1] <= ioctl_dout[15:8];
	end
	if (ioctl_wr && ioctl_index == 16'd1 && ioctl_addr >= 27'd1070 && ioctl_addr < 27'd1074) begin
		cfg_pr[ioctl_addr[1:0] - 2'd2]        <= ioctl_dout[7:0];    // 1070: index 0 (1070 = 2 mod 4)
		cfg_pr[ioctl_addr[1:0] - 2'd2 + 2'd1] <= ioctl_dout[15:8];
	end

	game_id   <= cfg[0][2:0];
	gfx_slots <= {cfg[8], cfg[7], cfg[6], cfg[5], cfg[4], cfg[3], cfg[2], cfg[1]};
	cfg_alt   <= {cfg[11], cfg[10]};
	cfg_kstate <= {(cfg[0][2:0] == G_WWF || cfg[0][2:0] == G_NBAHANGT) ? cfg[40][1:0] : 2'b00, cfg[13], cfg[12]};
	cfg_lvl   <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3) ? {cfg[17], cfg[16]} : 16'd0;
	cfg_fin   <= (cfg[0][2:0] != G_MK3 && cfg[0][2:0] != G_UMK3) || cfg[14] > 8'd2 ? 2'd0 : cfg[14][1:0];
	cfg_ht    <= cfg[0][2:0] != G_NBAHANGT || cfg[14] > 8'd4 ? 3'd0 : cfg[14][2:0];
	cfg_fd_on   <= cfg[15][0];
	cfg_fd_only <= cfg[15][1];
	cfg_fd_gate <= cfg[15][2];
	cfg_plus    <= cfg[0][2:0] == G_UMK3 && cfg[15][3];
	cfg_plus_d  <= cfg_plus;
	plus_clr    <= cfg_plus & ~cfg_plus_d;
	cfg_nocheat <= cfg[15][4];
	cfg_te      <= cfg[0][2:0] == G_UMK3 && cfg[15][5];
	cfg_noukk   <= cfg[0][2:0] == G_UMK3 && cfg[15][6];
	cfg_noejb   <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3) && cfg[15][7];
	// config bytes 18-27: two units of five bytes, the word's index in the
	// program ROM (three bytes, low first) and the word it becomes (two)
	cfg_at_a0 <= {cfg[20][2:0], cfg[19], cfg[18]};
	cfg_at_w0 <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3 || cfg[0][2:0] == G_OPENICE) ? {cfg[22], cfg[21]} : 16'd0;
	cfg_at_a1 <= {cfg[25][2:0], cfg[24], cfg[23]};
	cfg_at_w1 <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3 || cfg[0][2:0] == G_OPENICE) ? {cfg[27], cfg[26]} : 16'd0;
	// config bytes 28-39 on Open Ice, WWF and the Hangtimes: four sites of three
	// bytes, the index in the program ROM of a CALLA that reads the difficulty
	// (on MK3 and UMK3 they are the finisher sites' first bytes: not used)
	cfg_dif_a <= (cfg[0][2:0] == G_OPENICE || cfg[0][2:0] == G_WWF || cfg[0][2:0] == G_NBAHANGT) ?
	             {cfg[39][2:0], cfg[38], cfg[37], cfg[36][2:0], cfg[35], cfg[34],
	              cfg[33][2:0], cfg[32], cfg[31], cfg[30][2:0], cfg[29], cfg[28]} : 76'd0;
	dif_have  <= (cfg_dif_a != 76'd0);
	cfg_st_a    <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3) ? {cfg[30][2:0], cfg[29], cfg[28]} : 19'd0;
	cfg_st_kind <= cfg[30][7];
	cfg_st_reg  <= cfg[31][4:0];
	cfg_rd_diz  <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3) ? {cfg_rd[2][2:0], cfg_rd[1], cfg_rd[0]} : 19'd0;
	cfg_rd_stn  <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3) ? {cfg_rd[5][2:0], cfg_rd[4], cfg_rd[3]} : 19'd0;
	// Build 102, config bytes 1064-1069 (Mortal Kombat Trilogy, Arcade
	// Backport: 2 MB program, eight sound ROMs, eight graphics slots; it
	// needs a 64 MB or 128 MB SDRAM module): 1064-1065 the SDRAM address of
	// the program's lower MB, 1066-1067 that of sound ROMs U6-U9 (8 KB
	// units, little endian, 0: none), 1068 bit 0 the core's MK3 / UMK3
	// extras are not on the set yet (Build 104: but for Fixed AI Difficulty
	// and Attract Sound, which go by their own bytes; Build 105: the others'
	// OSD lines hide), 1068 bit 1 (Build 110) the set's Move List is
	// Mortal Kombat Trilogy's own, 1069 0. Its graphics slots 8-15 in the
	// slot bytes are in the SDRAM's second 32 MB (rtl/midway_wunit.sv).
	cfg_prog_lo <= {cfg_bg[1][4:0], cfg_bg[0]};
	cfg_snd_hi  <= {cfg_bg[3][4:0], cfg_bg[2]};
	cfg_noext   <= (cfg[0][2:0] == G_MK3 || cfg[0][2:0] == G_UMK3) && cfg_bg[4][0];
	// Build 112: bit 0 alone counts too (Mortal Kombat Trilogy is the only
	// set with it, and its MRAs from Builds 102-109 have 01, not 03)
	cfg_mlt     <= (cfg[0][2:0] == G_UMK3) && (cfg_bg[4][1] || cfg_bg[4][0]);
	// Build 114, config bytes 1070-1072 (UMK3 family): the main RAM word of the
	// palette ring's first pointer word, little endian (tools/pal_ring.py), where
	// the board charges MAME's palette-ring penalty (four words from it); 0, or
	// absent: MAME's place, 06A06h (UMK3 and its hacks but WaveNet), 1073 0
	cfg_ring    <= ({cfg_pr[2][1:0], cfg_pr[1], cfg_pr[0]} == 18'd0) ? 18'h06A06 : {cfg_pr[2][1:0], cfg_pr[1], cfg_pr[0]};
end

// Build 102: a set with data above 32 MB (config bytes 1064-1067) on a
// module Main_MiSTer reports as 32 MB: the upper data went over the lower
// (a 32 MB chip ignores column bit 9), so the board stays in reset (a black
// screen) and the OSD says why (message 20) once the download is done. An
// unknown size (bit 15 clear) lets it run.
reg room_d;
always @(posedge clk_sys) begin
	no_room       <= (cfg_prog_lo != 13'd0 || cfg_snd_hi != 13'd0) && sdram_sz[15] && sdram_sz[1:0] == 2'd1;
	room_d        <= no_room & rom_loaded;
	room_info_req <= no_room & rom_loaded & ~room_d;
end

reg  [25:1] sd_wr_addr;
reg  [15:0] sd_wr_data;
reg         sd_wr_req;
wire        sd_wr_ack;

// main RAM clear after a ROM download: 256 K zero words
reg         ram_clr;
reg  [18:1] ram_clr_a;
assign ram_clearing = ram_clr;

always @(posedge clk_sys) begin
	rom_was_dl <= rom_download;
	if (rom_download) begin
		rom_loaded <= 1'b0;
		ram_clr    <= 1'b0;
	end
	else if (rom_was_dl) begin
		rom_loaded <= 1'b1;
		ram_clr    <= 1'b1;
		ram_clr_a  <= 18'd0;
	end

	if (ioctl_wr && rom_download) begin
		sd_wr_addr <= ioctl_addr[25:1];
		sd_wr_data <= ioctl_dout;
		sd_wr_req  <= ~sd_wr_req;
		ioctl_wait <= 1'b1;
	end
	else if (sd_wr_req == sd_wr_ack) begin
		ioctl_wait <= 1'b0;
		if (ram_clr && !rom_was_dl) begin
			sd_wr_addr <= {7'b0111111, ram_clr_a};         // 0x1F80000 + word * 2
			sd_wr_data <= 16'h0000;
			sd_wr_req  <= ~sd_wr_req;
			ram_clr_a  <= ram_clr_a + 18'd1;
			if (ram_clr_a == 18'h3FFFF) ram_clr <= 1'b0;
		end
	end
end

// NVRAM (CMOS): loaded through port B of the CMOS RAM, cleared when a new
// ROM set arrives so a game never sees another game's settings
reg  [14:0] cmos_clr_addr;
reg         cmos_clr;
reg         cmos_dirty;
wire [15:0] nv_dout;
wire        cmos_write;

wire        nv_dl = ioctl_download && ioctl_index == 16'd2;

always @(posedge clk_sys) begin
	if (rom_download && !rom_was_dl) begin
		cmos_clr      <= 1'b1;
		cmos_clr_addr <= 15'd0;
	end
	else if (cmos_clr) begin
		cmos_clr_addr <= cmos_clr_addr + 15'd1;
		if (cmos_clr_addr == 15'd24575) cmos_clr <= 1'b0;
	end

	// ask the HPS to save once the game has changed its CMOS
	if (cmos_write) cmos_dirty <= 1'b1;
	else if (ioctl_upload && ioctl_index == 16'd2) cmos_dirty <= 1'b0;
end

assign ioctl_upload_req = cmos_dirty;
assign ioctl_din        = nv_dout;

wire [14:0] nv_addr = cmos_clr ? cmos_clr_addr : ioctl_addr[15:1];
wire        nv_we   = cmos_clr | (nv_dl & ioctl_wr & (ioctl_addr[16:1] < 16'd24576));
wire [15:0] nv_din  = cmos_clr ? 16'h0000 : ioctl_dout;

//////////////////////////////////////////////////////////////////
// Inputs
//
// Joystick bits: 0 R, 1 L, 2 D, 3 U, then the MRA's <buttons> list in
// order: the game's buttons from bit 4, then Start, Coin, Test, Pause. The
// games have 6 (MK3, UMK3), 5 (WWF) or 3 buttons (Open Ice, NBA Hangtime,
// Rampage), so Start is bit 10, 9 or 7 (the CONF_STR's J1 line, used
// without an MRA, has 6 buttons). Ports are active low. The layouts follow MAME's input ports
// (midwunit.cpp): IN0 holds players 1 and 2 (stick and three buttons each),
// IN1 the fighting games' other three buttons or players 3 and 4, IN2 the
// coins, starts and cabinet switches.
//
// Service Credit and Tilt are not on the controllers: they are OSD items
// (DIP Switches page), handled in "OSD service credit and tilt" below.
//////////////////////////////////////////////////////////////////

// {R, L, D, U} as MAME orders them (bit 0 up, 1 down, 2 left, 3 right)
function automatic [3:0] udlr(input [31:0] j);
	udlr = {j[0], j[1], j[2], j[3]};
endfunction

// the three IN0 / IN1 buttons of the team sports and Rampage: MAME's
// button 2 (shoot / punch) at bit 4, button 3 (pass / kick) at bit 5,
// button 1 (turbo / jump) at bit 6. MiSTer B1-B3 are buttons 1-3.
function automatic [6:0] team(input [31:0] j);
	team = {j[4], j[6], j[5], udlr(j)};
endfunction

// Start, Coin, Test, Pause of a controller: the four bits after the
// layout's buttons
wire [4:0] sys_at = (cfg_layout == L_MK) ? 5'd10 : (cfg_layout == L_WWF) ? 5'd9 : 5'd7;
wire [3:0] sys0 = joy0[sys_at +: 4], sys1 = joy1[sys_at +: 4];
wire [3:0] sys2 = joy2[sys_at +: 4], sys3 = joy3[sys_at +: 4];

wire       test_sw = status[9] | sys0[2] | sys1[2];
reg  [3:0] svc_cnt  = 4'd0;                 // service credit held while non-zero
reg  [3:0] tilt_cnt = 4'd0;                 // slam tilt held while non-zero
wire       svc_sw  = |svc_cnt;
wire       tilt_sw = |tilt_cnt;

// active-high port images, inverted at the end
reg  [15:0] in0, in1, in2;
always @(*) begin
	in0 = 16'h0000;
	in1 = 16'h0000;
	in2 = 16'h0000;

	// IN2: common to every game
	in2[0]  = sys0[1];                // coin 1
	in2[1]  = sys1[1];                // coin 2
	in2[2]  = sys0[0];                // start 1
	in2[3]  = tilt_sw;                // tilt (slam switch)
	in2[4]  = test_sw;                // test
	in2[5]  = sys1[0];                // start 2
	in2[6]  = svc_sw;                 // service credit
	in2[7]  = sys2[1];                // coin 3
	in2[8]  = sys3[1];                // coin 4
	in2[9]  = sys2[0];                // start 3
	in2[10] = sys3[0];                // start 4

	case (cfg_layout)
		L_MK: begin
			// B1 high punch, B2 low punch, B3 high kick, B4 low kick, B5 block,
			// B6 run; MAME's IN0 has high punch, block, high kick (bits 4-6),
			// IN1 low punch, low kick, run (bits 0-2)
			in0[3:0]  = udlr(joy0);  in0[6:4]  = {joy0[6], joy0[8], joy0[4]};
			in0[11:8] = udlr(joy1);  in0[14:12] = {joy1[6], joy1[8], joy1[4]};
			in1[2:0]  = {joy0[9], joy0[7], joy0[5]};
			in1[6:4]  = {joy1[9], joy1[7], joy1[5]};
		end
		L_WWF: begin
			// B1 punch, B2 defense, B3 power punch, B4 kick, B5 power kick
			in0[3:0]  = udlr(joy0);  in0[6:4]  = joy0[6:4];
			in0[11:8] = udlr(joy1);  in0[14:12] = joy1[6:4];
			in1[1:0]  = joy0[8:7];
			in1[5:4]  = joy1[8:7];
		end
		L_4P: begin
			// B1 turbo, B2 shoot / block, B3 pass / steal; four players
			in0[6:0]  = team(joy0);
			in0[14:8] = team(joy1);
			in1[6:0]  = team(joy2);
			in1[14:8] = team(joy3);
		end
		default: begin
			// Rampage: B1 jump, B2 punch, B3 kick; three players
			in0[6:0]  = team(joy0);
			in0[14:8] = team(joy1);
			in1[6:0]  = team(joy2);
		end
	endcase
end

//////////////////////////////////////////////////////////////////
// Pause
//////////////////////////////////////////////////////////////////

reg  pause_toggle;
reg  pause_btn_d;
always @(posedge clk_sys) begin
	pause_btn_d <= sys0[3] | sys1[3];
	if (reset) pause_toggle <= 1'b0;
	else if ((sys0[3] | sys1[3]) & ~pause_btn_d) pause_toggle <= ~pause_toggle;
end

// the Move List and Secret Code List windows (see Video) hold the game too
wire movelist_on = is_mk && (!cfg_noext || cfg_mlt) && status[117];  // OSD Move List: Off / On (Build 102: not on a set without
                                                                     // the extras; Build 110: but on Mortal Kombat Trilogy, its own list)

// OSD Fixed AI Difficulty (MK3 / UMK3; status bits 116-113: Off, 0 to 9): the
// board stores the chosen level in the game's CPU level word (config bytes
// 16-17). It is off while a test menu is selected: the Test button or
// Service Mode, or the Test Switch DIP (the test menu's RAM test writes
// patterns over the word). Build 93: and in attract mode (the game's state
// variable 1, game_state): the demo fights set a level of their own (UMK3's
// Rain against Shao Kahn 9), and at another one that demo freezes and the
// game resets (Gm0rk; MAME: at level 0, every time). A game sets the level
// at its start in another state (UMK3 0Dh, the fighter select), so its first
// fight is still at the chosen level.
reg [15:0] game_state;               // the game's state variable as last written (MK3, UMK3, WWF, the Hangtimes: 1 attract mode; set below)
wire       lvl_pick = (status[116:113] != 4'd0) && (status[116:113] <= 4'd10);
wire       lvl_on   = is_mk && lvl_pick && (cfg_lvl != 16'd0) && !test_sw && !status[118] && (game_state != 16'd1);
wire [3:0] lvl_val  = status[116:113] - 4'd1;

// OSD Fixed AI Difficulty (Open Ice, WWF, NBA Hangtime, Maximum Hangtime;
// status bits 72-68, the MK3 / UMK3 Character option's: Off, then the game's
// own scale, 1 to 10 or the Hangtimes' 1 to 5): the board gives the game that
// level where it reads its difficulty adjustment, at the call sites the MRA
// names (config bytes 28-39). Off in a test menu, as the MK3 / UMK3 option is.
// Build 94: off in attract mode too, on WWF and the Hangtimes (their state
// word in the MRA, config bytes 12-13 and 40, 1 for the whole attract mode):
// their demo matches read the difficulty as well and played differently
// with the option on (Gm0rk: "ignore fixed ai difficulty for WWF and NBA
// Hangtime's attract as well"). A game reads it in its matches, in other
// states (WWF 4, the Hangtimes 3; MAME, every set). Open Ice's attract mode
// never reads it, and its MRA has no word: the option stays as it was.
wire [4:0] dif_pick = status[72:68];
wire       dif_ok   = (dif_pick != 5'd0) && (is_hangtime ? dif_pick <= 5'd5 : dif_pick <= 5'd10);
wire       dif_att  = (cfg_kstate != 18'd0) && (game_state == 16'd1);   // attract mode (WWF, the Hangtimes)
wire       dif_on   = !is_mk && dif_ok && dif_have && !test_sw && !status[118] && !dif_att;
wire [3:0] dif_val  = dif_pick[3:0];

// OSD Extras, Stage Order (MK3 / UMK3; status bit 102: Normal, Random; not on
// UMK3 Plus, which has its own stage choice in its adjustments and no site):
// Random gives the game a random stage at the instruction the MRA names
// (config bytes 28-31, tools/stage_random.py), each fight, never the same
// stage twice in a row; the game's own stages for the bosses and the other
// special fighters stay (rtl/wunit_cheat.sv). Off in a test menu (the cheat
// engine's enable). Kept in the core's settings, like every OSD option.
// Build 90: hidden from the OSD and off, whatever a saved setting has in bit
// 102 (was: is_mk && status[102]); the stage site and its MRA bytes stay.
wire       st_on    = 1'b0;
wire secrets_on  = (status[92] & is_hangtime) | (status[110] & is_openice);  // OSD Secret Code List: Off / On
reg  window_on;                           // either window is up (registered: see Video)
wire pause = pause_toggle | (OSD_STATUS & ~status[8]) | window_on;

//////////////////////////////////////////////////////////////////
// DSW
//
// Every game takes its DIP switches from the OSD's "DIP Switches" page
// (P2, with Service Credit and Tilt), not the MRA (the MRAs have none, so
// the framework's own DIP entry stays hidden). Each option's first setting
// is MAME's default for that game (MK3 / UMK3 0xFD7D, WWF 0x7FFD, the
// Hangtimes 0x7F7D, Open Ice 0xEBBE, Rampage 0xFBBE). Options of the same
// name share status bits across games; games without one (names left off
// a game's list) keep MAME's default:
//   118 Test Switch      119 Counters (Two, One)   116-115 Counters (3-way)
//   124-120 Coinage (each game's list, MAME's order)  125 Coinage Source
//   126 Bill Validator   127 Attract Sound         117 Powerup Test
//   94 Blood / Cabinet / Realtime Clock            95 Violence / Head Size
//   114-113 Country (Hangtimes; MK3 / UMK3 use 117 for the Move List)
//////////////////////////////////////////////////////////////////

reg  [4:0] mk_coin;                  // MK3 / UMK3: USA-1 ... French-Free Play
always @(*) begin
	case (status[124:120])
		5'd0:  mk_coin = 5'd31;  5'd1:  mk_coin = 5'd15;  5'd2:  mk_coin = 5'd23;  5'd3:  mk_coin = 5'd7;
		5'd4:  mk_coin = 5'd27;  5'd5:  mk_coin = 5'd3;   5'd6:  mk_coin = 5'd29;  5'd7:  mk_coin = 5'd13;
		5'd8:  mk_coin = 5'd21;  5'd9:  mk_coin = 5'd5;   5'd10: mk_coin = 5'd25;  5'd11: mk_coin = 5'd9;
		5'd12: mk_coin = 5'd1;   5'd13: mk_coin = 5'd30;  5'd14: mk_coin = 5'd14;  5'd15: mk_coin = 5'd22;
		5'd16: mk_coin = 5'd6;   5'd17: mk_coin = 5'd26;  5'd18: mk_coin = 5'd2;
		default: mk_coin = 5'd31;
	endcase
end

reg  [4:0] coin23;                   // Open Ice, Rampage: USA-1 ... French-Free Play
always @(*) begin
	case (status[124:120])
		5'd0:  coin23 = 5'd31;  5'd1:  coin23 = 5'd30;  5'd2:  coin23 = 5'd29;  5'd3:  coin23 = 5'd28;
		5'd4:  coin23 = 5'd26;  5'd5:  coin23 = 5'd25;  5'd6:  coin23 = 5'd27;  5'd7:  coin23 = 5'd24;
		5'd8:  coin23 = 5'd23;  5'd9:  coin23 = 5'd22;  5'd10: coin23 = 5'd21;  5'd11: coin23 = 5'd20;
		5'd12: coin23 = 5'd18;  5'd13: coin23 = 5'd19;  5'd14: coin23 = 5'd16;  5'd15: coin23 = 5'd15;
		5'd16: coin23 = 5'd14;  5'd17: coin23 = 5'd13;  5'd18: coin23 = 5'd12;  5'd19: coin23 = 5'd10;
		5'd20: coin23 = 5'd9;   5'd21: coin23 = 5'd11;  5'd22: coin23 = 5'd8;
		default: coin23 = 5'd31;
	endcase
end

reg  [2:0] coin6;                    // WWF, Hangtimes: 1, 2, 3, 4, ECA, Free Play
always @(*) begin
	case (status[122:120])
		3'd0: coin6 = 3'd7;  3'd1: coin6 = 3'd3;  3'd2: coin6 = 3'd5;
		3'd3: coin6 = 3'd1;  3'd4: coin6 = 3'd6;  3'd5: coin6 = 3'd0;
		default: coin6 = 3'd7;
	endcase
end

wire [1:0] counters3 = 2'd3 - status[116:115];     // One 1/1, One Totalizing, Two 1/1: 3, 2, 1
wire [1:0] country   = 2'd3 - status[114:113];     // USA, French, German: 3, 2, 1

//                    15 Violence  14 Blood     13    12 Attract    11    10 Bill        9 Powerup 8
// UMK3 Plus has no Counters, Coinage, Coinage Source or Bill Validator lines: those
// bits are its VS kodes' buttons (see Kombat Kodes), and the game gets MAME's defaults
// (Two counters, USA-1, CMOS coinage, Bill Validator Off; its service menu has the pricing)
wire       mk_cnt  = ~cfg_plus & status[119];
wire [4:0] mk_cn   = cfg_plus ? 5'd31 : mk_coin;
wire       mk_src  = ~cfg_plus & status[125];
wire       mk_bill = ~cfg_plus & status[126];
wire [15:0] mk_dsw = {~status[95], ~status[94], 1'b1, ~status[127], 1'b1, ~mk_bill,    1'b0,     1'b1,
                      mk_src, mk_cn, mk_cnt, ~status[118]};
//                    7 Source  6-2 Coinage  1 Counters  0 Test Switch

//                     15 Source    14-12 Coinage 11-10 Country 9-8 Counters 7     6 Bill        5-4
wire [15:0] wwf_dsw = {status[125], coin6,        2'd3,         counters3,   1'b1, ~status[126], 2'b11,
                       ~status[94], 1'b1, status[117], ~status[118]};
//                     3 Realtime Clock 2  1 Powerup   0 Test Switch

//                    15 Source    14-12 Coinage 11-10 Country 9-8 Counters 7 Cabinet   6 Bill  5-2
wire [15:0] ht_dsw = {status[125], coin6,        country,      counters3,   status[94], 1'b1,   4'b1111,
                      status[117], ~status[118]};
//                    1 Powerup    0 Test Switch

//                    15 Test       14-13  12 Cabinet  11 Head Size  10 Powerup 9 Attract     8 Bill
wire [15:0] oi_dsw = {~status[118], 2'b11, status[94], ~status[95],  1'b0,      ~status[127], ~status[126],
                      1'b1, status[119], coin23, status[125]};
//                    7     6 Counters   5-1 Coinage 0 Source

//                    15 Test       14-11    10 Powerup   9     8 Bill
wire [15:0] rw_dsw = {~status[118], 4'b1111, status[117], 1'b1, ~status[126],
                      1'b1, status[119], coin23, status[125]};
//                    7     6 Counters   5-1 Coinage 0 Source

reg [15:0] dsw;
always @(posedge clk_sys)
	dsw <= is_mk ? mk_dsw : is_wwf ? wwf_dsw : is_hangtime ? ht_dsw : is_openice ? oi_dsw : rw_dsw;

//////////////////////////////////////////////////////////////////
// Wolf Unit board
//////////////////////////////////////////////////////////////////

wire [25:1] cpu_sd_addr;
wire [25:3] dma_sd_addr, snd_sd_addr;
wire        cpu_sd_req, dma_sd_req, snd_sd_req;
wire        cpu_sd_ack, dma_sd_ack, snd_sd_ack, sp_sd_ack;
wire [63:0] cpu_sd_data, dma_sd_data, snd_sd_data;
wire        cpu_sd_we;
wire [15:0] cpu_sd_din;

wire        snd_wr, snd_rd, snd_reset;
wire  [7:0] snd_wdata, snd_rdata;
wire [15:0] snd_ctrl;

wire        ce_pix;
wire  [7:0] core_r, core_g, core_b;      // the picture: the board's, or black while it loads (see vid_black)
wire  [7:0] brd_r,  brd_g,  brd_b;       // the board's own
wire        vt_frame;               // Video Timing option as the CRT stage hands it to the board (frame start)
wire  [9:0] board_lines;            // the game's own frame length, from the 34010
wire        core_hs, core_vs, core_hb, core_vb;

//////////////////////////////////////////////////////////////////
// OSD service credit and tilt
//
// Each OSD item is a trigger: the HPS sets its status bit briefly when it
// is selected. The matching cabinet switch is then held closed for 8
// frames (about 150 ms), long enough for the game's switch scan to accept
// it, like a real coin or slam switch. Frames are counted only while the
// game runs, so with "Pause when OSD is open" the switch closes when the
// OSD is shut.
//////////////////////////////////////////////////////////////////

reg  [1:0] osd_sw_d;
reg        osd_vb_d;
wire       osd_frame = core_vb & ~osd_vb_d & ~pause;   // start of a running frame

always @(posedge clk_sys) begin
	osd_sw_d <= status[13:12];
	osd_vb_d <= core_vb;

	if (reset) begin
		svc_cnt  <= 4'd0;
		tilt_cnt <= 4'd0;
	end
	else begin
		if (status[12] & ~osd_sw_d[0])   svc_cnt  <= 4'd8;
		else if (osd_frame && svc_sw)    svc_cnt  <= svc_cnt - 4'd1;

		if (status[13] & ~osd_sw_d[1])   tilt_cnt <= 4'd8;
		else if (osd_frame && tilt_sw)   tilt_cnt <= tilt_cnt - 4'd1;
	end
end

//////////////////////////////////////////////////////////////////
// Hidden menus and cut content
//
// "Open EJB Menu" (MK3, UMK3) and "Midway Menu" (NBA Hangtime, Maximum
// Hangtime), both on the Extras page (P8) and both triggers (R[16]: the OSD
// closes), enter the game's own button code for its hidden menu
// (rtl/wunit_macro.sv lists the codes); the buttons are pressed on IN0 on
// top of the controls. They share status bit 16; only the game's own line
// is shown. Build 98: on a game whose program has no EJB menu code (MRA
// config byte 15 bit 7: the HBMAME hack UMK3 WaveNet points the attract
// mode's check at other data) the trigger shows message 18 instead.
//
// The Spear Voice Fix (UMK3) runs the patched copy of the program ROM the
// MRA loads after the graphics: Scorpion's "Get over here!" and "Come
// here!" keep their sound channel when the spear's blood sounds come (the
// game gave them the lowest priority, so the hit cut them off after 12
// frames); the same copy gives the EJB menu back the CHARACTER ENDINGS item
// that MK3 had and UMK3 left out of its menu (its code is still in the ROM),
// and an ending shows the story as well as the cast roll.
// (tools/cut_content.py) Build 108: Mortal Kombat Trilogy's MRA loads a copy
// of its program's top MB with the voice patch only (no EJB menu on that
// set), under main RAM after the lower MB; the lower MB (prog_lo) is the
// same either way. (tools/trilogy.py) Build 112: no longer an OSD option
// (it was status bit 17, Off by default, on Sound Options): a set whose MRA
// brings a copy (config bytes 10-11: UMK3 rev 1.0-1.2, Juggernauts,
// Tournament Edition, whose copy has the Character Endings only, and
// Mortal Kombat Trilogy) always runs it; the others (Plus, WaveNet) run
// their program as it is.
//////////////////////////////////////////////////////////////////

reg         prog_alt;                // running the patched program copy (Build 112: whenever the MRA brings one)
reg         code_d;
wire [15:0] macro_press;

always @(posedge clk_sys) begin
	is_mk       <= (game_id == G_MK3) || (game_id == G_UMK3);
	is_hangtime <= (game_id == G_NBAHANGT);
	is_openice  <= (game_id == G_OPENICE);
	is_wwf      <= (game_id == G_WWF);
	is_rampage  <= (game_id == G_RMPGWT);
	alt_present <= (cfg_alt != 16'd0);

	if (reset)
		prog_alt <= alt_present;

	code_d <= status[16];
	// Build 98: a game whose program has no EJB menu code (UMK3 WaveNet)
	// gets message 18 for Open EJB Menu, and no buttons
	ejb_info_req <= is_mk && cfg_noejb && !cfg_noext && status[16] && !code_d;
end

wunit_macro macro
(
	.clk    (clk_sys),
	.reset  (reset),
	.start  (status[16] & ~code_d),
	.code   (is_mk ? ((cfg_noejb | cfg_noext) ? 2'd0 : 2'd1) : is_hangtime ? 2'd2 : 2'd0),
	.frame  (osd_frame),
	.press  (macro_press),
	.busy   ()
);

//////////////////////////////////////////////////////////////////
// Kombat Kodes (MK3, UMK3)
//
// The "Kombat Kodes" page (P3) links to pages (Fight and Messages, Kombat
// Zone, and on UMK3 Plus Plus VS Kodes: P4, P6, P7; the OSD has one level of
// pages, so Back from one goes to the main menu, and nine pages in all: the
// Round 1 Winner Battles and the Messages kodes are headed sections of the
// Fight page, P4, to leave P7 free for UMK3 Plus's VS kodes), lists the
// Ultimate Kombat Kodes itself, under a heading, and has the Clear Kombat
// Kode line. The kodes are the
// ones the game's program ROM has (the UMK3-only lines and pages hidden on
// MK3, MK3's Smoke kode on UMK3), each a trigger on status bits 18-56,
// 103-108, 11, 64-67, then 73, in order (tools/kombat_kodes.py KODE_BITS: 57-63
// went to the finishing moves, 68-72 were taken).
// Clear Kombat Kode is one more trigger, on status bit 92 (free on every MK3
// / UMK3 set; the Hangtimes' Secret Code List uses it on theirs): it drops the
// kode that is waiting for its screen or being entered.
// UMK3 Plus has 15 more VS kodes of its own, and 444-444, which is the original
// Randper Kombat there (460-460 includes Noob Saibot and Rain): 16 triggers, one
// each, on the Plus VS Kodes page (P7), for the player's kodes 51-66. Their status
// bits are the ones nothing else on Plus uses (rtl/wunit_kodesel.sv, tools/kombat_kodes.py
// PLUS_BITS): 15, 109-112 (Open Ice's Secret Code List uses 110 on its own game),
// 119-126 (the DIP lines Plus does not have: Counters, Coinage, Coinage Source,
// Bill Validator, which the game gets MAME's defaults for, see DSW), 93, 17 (the
// Spear Voice Fix's option until Build 112, which nothing else reads now) and 73
// (MK3's Smoke kode). They
// count only on a Plus set, and a Plus set clears them once when it loads
// (PLUS_VS_MASK), as an older build saved DIP values there. A kode is entered by
// the player (rtl/wunit_kodes.sv) at the next screen that takes it: the VS screen
// of a two-player fight, or, for an Ultimate Kombat Kode, the game over screen. It finds those by
// the game's state variable, whose main RAM word the MRA gives (config
// bytes 12-13). An OSD message says the kode is waiting, then entered.
//////////////////////////////////////////////////////////////////

reg         kode_clr_d;
reg         kode_clr;                // Clear Kombat Kode (status bit 92), one clock
wire        kode_sel;                // a kode was picked: one clock
wire  [6:0] kode_idx;                // which (rtl/wunit_kodesel.sv: the status bits' order)
wire [15:0] kode_press0, kode_press1;

wire        ram_wr;                  // main RAM writes from the board
wire [17:0] ram_wa;
wire [15:0] ram_wd;
reg         kstate_wr;               // one of them was to the state variable
reg  [15:0] kstate_val;

always @(posedge clk_sys) begin
	is_umk3 <= (game_id == G_UMK3);

	kode_clr_d  <= status[92];
	kode_clr    <= status[92] & ~kode_clr_d;

	kstate_wr  <= ram_wr && (cfg_kstate != 18'd0) && (ram_wa == cfg_kstate);
	kstate_val <= ram_wd;
	if (kstate_wr) game_state <= kstate_val;   // (Fixed AI Difficulty is off in attract mode, state 1)
end

wunit_kodesel kodesel
(
	.clk    (clk_sys),
	.status (status),
	.plus   (cfg_plus),
	.sel    (kode_sel),
	.idx    (kode_idx)
);

wunit_kodes kodes
(
	.clk       (clk_sys),
	.reset     (reset),
	.sel       (kode_sel & is_mk & ~cfg_noext),
	.sel_idx   (kode_idx),
	.clr       (kode_clr & is_mk),
	.state_wr  (kstate_wr & is_mk),     // (Build 94: WWF's and the Hangtimes' state is Fixed AI Difficulty's only)
	.state_val (kstate_val),
	.plus      (cfg_plus),
	.te        (cfg_te),
	.noukk     (cfg_noukk),
	.frame     (osd_frame),
	.press0    (kode_press0),
	.press1    (kode_press1),
	.info_req  (kode_info_req),
	.info      (kode_info),
	.busy      ()
);

//////////////////////////////////////////////////////////////////
// Finishing moves (MK3, UMK3)
//
// The "Auto Finishing Moves" page (P9) has a Character option (the game's
// characters in alphabetical order, MK3's 15 or UMK3's 23: status bits
// 72-68) and below it the moves of that character only, each by name and
// the distance to stand at (the Move List's words): each line carries
// two menu mask bits, the character's number / 5 and % 5, that the player
// clears for the picked character (see rtl/wunit_finish.sv; lines that
// differ for MK3 1.0 / p4.0 also bit 3, which on MK3 / UMK3 says whether
// the MRA gave the MK3 1.x table). Each move is a trigger on status bits
// 57-62 by slot (Fatality 1, Fatality 2, Stage Fatality, Animality,
// Friendship, Babality), the Mercy on 63 (written rP-rV, MiSTer's short
// form for bits 32-63: the page has 80-odd lines). The Mercy line shows
// for every fighter that has one (all but MK3 1.x's Cyrax) and enters the
// winner's own. The player
// sets a pick at any time (Build 54: it is armed, as in the Y Unit and T Unit
// cores) and enters it at the winner's FINISH HIM on the winner's controls,
// once the winner is the picked fighter and, for a move with a measured
// window, stands in it (messages 5, 10, 11); the Clear line (status bit 91)
// drops the set move. The lines, the programs and the table byte of the MRA
// (config byte 14) come from tools/finishing_moves.py.
//////////////////////////////////////////////////////////////////

wire  [6:0] fin_bits = status[63:57];
reg   [6:0] fin_bits_d;
reg         fin_sel;
reg   [2:0] fin_slot;
reg         fin_clr_d, fin_clr;      // the Clear line (status bit 91)
wire [15:0] fin_press0, fin_press1;
wire [15:0] fin_mask0, fin_mask1;      // the winner's own controls, off while a finishing move plays
wire        fin_pt_en;               // direct finishers: program ROM word fin_pt_wa reads as 0
wire [18:0] fin_pt_wa;

integer fi;
always @(posedge clk_sys) begin
	fin_bits_d <= fin_bits;
	fin_sel    <= 1'b0;
	for (fi = 6; fi >= 0; fi = fi - 1)
		if (fin_bits[fi] & ~fin_bits_d[fi]) begin
			fin_sel  <= 1'b1;
			fin_slot <= fi[2:0];
		end
	fin_clr_d <= status[91];
	fin_clr   <= status[91] & ~fin_clr_d;
end

// Build 102 said so (message 19) when one of the MK3 / UMK3 extras was
// picked on a set the core has none of them for yet (Mortal Kombat Trilogy,
// MRA config byte 1068 bit 0); Build 105 hides their OSD lines instead (menu
// mask bit 0, above). The extras stay off there all the same (cfg_noext in
// the kode and finishing move players' selects, Open EJB Menu), whatever a
// saved setting holds. Fixed AI Difficulty and Attract Sound work on it
// (Build 104), Spear Voice Fix (Build 108: its MRA loads a patched copy of
// the program's top MB, the voice patch only) and the Move List (Build 110:
// its own pages, config byte 1068 bit 1, cfg_mlt).

wunit_finish finish
(
	.clk       (clk_sys),
	.reset     (reset),
	.opt       (is_mk ? status[72:68] : 5'd0),     // (the other games' Fixed AI Difficulty is on the same bits)
	.sel       (fin_sel & is_mk & ~cfg_noext),
	.sel_slot  (fin_slot),
	.clr       (fin_clr & is_mk),
	.table_id  (cfg_fin),
	.umk3      (is_umk3),
	.kstate    (is_mk ? cfg_kstate[15:0] : 16'd0),
	.ram_wr    (ram_wr),
	.ram_wa    (ram_wa),
	.ram_wd    (ram_wd),
	.frame     (osd_frame),
	.rd_diz    (cfg_rd_diz),
	.rd_stn    (cfg_rd_stn),
	.fd_on     (cfg_fd_on),
	.fd_only   (cfg_fd_only),
	.fd_gate   (cfg_fd_gate),
	.fd_plus   (cfg_plus),
	.fd_a      (fd_a),
	.fd_qh     (fd_qh),
	.fd_ql     (fd_ql),
	.fp_en     (fin_pt_en),
	.fp_wa     (fin_pt_wa),
	.press0    (fin_press0),
	.press1    (fin_press1),
	.mask0     (fin_mask0),
	.mask1     (fin_mask1),
	.info_req  (fin_info_req),
	.info      (fin_info),
	.menu      (fin_menu),
	.char_id   (),
	.busy      ()
);

wire        ch_ovf;                          // the last cheat transfer held more units than the engine takes
wire  [5:0] ch_units;                        // units held by the cheat engine

midway_wunit board
(
	.clk            (clk_sys),
	.reset          (reset),
	.pause          (pause),

	.gfx_slots      (gfx_slots),
	.year           (cfg_year),
	.io_remap       (cfg_io_remap),
	.pal_ring       (cfg_pal_ring),
	.ring_wa        (cfg_ring),
	.prog_base      (prog_alt ? cfg_alt[12:0] : 13'd0),
	.prog_lo        (cfg_prog_lo),
	.pt_en          (fin_pt_en),
	.pt_wa          (fin_pt_wa),
	.lvl_on         (lvl_on),
	.lvl_val        (lvl_val),
	.lvl_wa         (cfg_lvl),
	.dif_en         (dif_on),
	.dif_val        (dif_val),
	.dif_a          (cfg_dif_a),
	.st_en          (st_on),
	.st_umk3        (is_umk3),
	.st_a           (cfg_st_a),
	.st_kind        (cfg_st_kind),
	.st_reg         (cfg_st_reg),
	.ch_en          (!test_sw && !status[118]),   // cheats are off in a test menu, like the fixed AI level
	.ch_clr         (rom_download),
	.ch_dl          (ioctl_download && ioctl_index == 16'd255),
	.ch_wr          (ioctl_wr && ioctl_index == 16'd255),
	.ch_wi          (ioctl_addr[26:1]),
	.ch_wd          (ioctl_dout),
	.ch_ovf         (ch_ovf),
	.ch_units       (ch_units),
	.at_en          (at_on),            // Sound Options: Attract Sound, Always On, as it was at the last reset (the units are the MRA's: MK3, UMK3, Open Ice)
	.at_a0          (cfg_at_a0),
	.at_w0          (cfg_at_w0),
	.at_a1          (cfg_at_a1),
	.at_w1          (cfg_at_w1),
	.vtiming        (vt_frame),         // 54.7 / 57 Hz frames, from the CRT stage's frame start (see wunit_crt.sv)
	.frame_native   (board_lines),

	.in0            (~(((in0 | macro_press) & ~fin_mask0) | kode_press0 | fin_press0)),
	.in1            (~((in1 & ~fin_mask1) | kode_press1 | fin_press1)),
	.dsw            (dsw),
	.in2            (~in2),

	.snd_wr         (snd_wr),
	.snd_wdata      (snd_wdata),
	.snd_rd         (snd_rd),
	.snd_rdata      (snd_rdata),
	.snd_ctrl       (snd_ctrl),
	.snd_reset      (snd_reset),

	.cpu_sd_addr    (cpu_sd_addr),
	.cpu_sd_req     (cpu_sd_req),
	.cpu_sd_ack     (cpu_sd_ack),
	.cpu_sd_data    (cpu_sd_data),
	.cpu_sd_we      (cpu_sd_we),
	.cpu_sd_din     (cpu_sd_din),

	.dma_sd_addr    (dma_sd_addr),
	.dma_sd_req     (dma_sd_req),
	.dma_sd_ack     (dma_sd_ack),
	.dma_sd_data    (dma_sd_data),

	.ddr_busy       (DDRAM_BUSY),
	.ddr_burstcnt   (DDRAM_BURSTCNT),
	.ddr_addr       (DDRAM_ADDR),
	.ddr_dout       (DDRAM_DOUT),
	.ddr_dout_ready (DDRAM_DOUT_READY),
	.ddr_rd         (DDRAM_RD),
	.ddr_din        (DDRAM_DIN),
	.ddr_be         (DDRAM_BE),
	.ddr_we         (DDRAM_WE),

	.nv_addr        (nv_addr),
	.nv_we          (nv_we),
	.nv_din         (nv_din),
	.nv_dout        (nv_dout),
	.cmos_write     (cmos_write),

	.ram_wr         (ram_wr),
	.ram_wa         (ram_wa),
	.ram_wd         (ram_wd),

	.ce_pix         (ce_pix),
	.vid_r          (brd_r),
	.vid_g          (brd_g),
	.vid_b          (brd_b),
	.vid_hs         (core_hs),
	.vid_vs         (core_vs),
	.vid_hb         (core_hb),
	.vid_vb         (core_vb),

	.dbg_pc         (),
	.dbg_retire     ()
);

assign DDRAM_CLK = clk_sys;

// The picture is black while the ROMs load and the board is held in reset, and
// for a quarter of a second after it starts: until then the frame store and
// the palette hold whatever was in them (random colours and patterns). Only
// the colour goes black; sync and blanking run on (the 34010's raster does in
// reset), so a CRT and the HDMI scaler stay locked.
reg  [24:0] vid_hold = 25'd24_000_000;
always @(posedge clk_sys) begin
	if (reset)                  vid_hold <= 25'd24_000_000;
	else if (vid_hold != 25'd0) vid_hold <= vid_hold - 25'd1;
end
wire vid_black = reset | (vid_hold != 25'd0);
assign core_r = vid_black ? 8'd0 : brd_r;
assign core_g = vid_black ? 8'd0 : brd_g;
assign core_b = vid_black ? 8'd0 : brd_b;

//////////////////////////////////////////////////////////////////
// Sound board: DCS (mono, signed 16-bit to both channels)
//////////////////////////////////////////////////////////////////

wire [15:0] snd_sample;

dcs_audio sound
(
	.clk           (clk_sys),
	.reset         (reset),
	.dcs_reset     (snd_reset),

	.host_wr       (snd_wr),
	.host_data     (snd_wdata),
	.host_rd       (snd_rd),
	.host_q        (snd_rdata),
	.control       (snd_ctrl),

	.rom_addr      (snd_sd_addr),
	.rom_hi        (cfg_snd_hi),
	.rom_req       (snd_sd_req),
	.rom_ack       (snd_sd_ack),
	.rom_data      (snd_sd_data),

	.sample        (snd_sample),
	.sample_strobe (),

	.dbg_pc        (),
	.dbg_op        (),
	.dbg_retire    (),
	.dbg_irq       (),
	.dbg_wr        (),
	.dbg_waddr     (),
	.dbg_wdata     ()
);

assign AUDIO_L   = snd_sample;
assign AUDIO_R   = snd_sample;
assign AUDIO_S   = 1'b1;
assign AUDIO_MIX = 2'd0;

//////////////////////////////////////////////////////////////////
// SDRAM: sound board first (it cannot wait long), then the 34010 (program
// ROM, main RAM, graphics read-back), then the blitter; channel 3 is spare.
// ROM downloads and the main RAM clear use the write port.
//////////////////////////////////////////////////////////////////

sdram sdram
(
	.init        (~pll_locked),
	.clk         (clk_sys),

	.SDRAM_DQ    (SDRAM_DQ),
	.SDRAM_A     (SDRAM_A),
	.SDRAM_DQML  (SDRAM_DQML),
	.SDRAM_DQMH  (SDRAM_DQMH),
	.SDRAM_BA    (SDRAM_BA),
	.SDRAM_nCS   (SDRAM_nCS),
	.SDRAM_nWE   (SDRAM_nWE),
	.SDRAM_nRAS  (SDRAM_nRAS),
	.SDRAM_nCAS  (SDRAM_nCAS),
	.SDRAM_CKE   (SDRAM_CKE),
	.SDRAM_CLK   (SDRAM_CLK),

	.ch0_addr    (snd_sd_addr),
	.ch0_req     (snd_sd_req),
	.ch0_ack     (snd_sd_ack),
	.ch0_dout    (snd_sd_data),

	.ch1_addr    (cpu_sd_addr),
	.ch1_req     (cpu_sd_req),
	.ch1_ack     (cpu_sd_ack),
	.ch1_dout    (cpu_sd_data),
	.ch1_we      (cpu_sd_we),
	.ch1_din     (cpu_sd_din),
	.ch1_be      (2'b11),

	.ch2_addr    (dma_sd_addr),
	.ch2_req     (dma_sd_req),
	.ch2_ack     (dma_sd_ack),
	.ch2_dout    (dma_sd_data),

	.ch3_addr    (23'd0),
	.ch3_req     (sp_sd_ack),
	.ch3_ack     (sp_sd_ack),
	.ch3_dout    (),

	.wr_addr     (sd_wr_addr),
	.wr_data     (sd_wr_data),
	.wr_be       (2'b11),
	.wr_req      (sd_wr_req),
	.wr_ack      (sd_wr_ack)
);

//////////////////////////////////////////////////////////////////
// Video
//////////////////////////////////////////////////////////////////

// ---- Move List window (MK3, UMK3) and Secret Code List window (NBA Hangtime,
// Maximum Hangtime, Open Ice): rtl/wunit_movelist.sv ----
//
// OSD "Move List" (status bit 117: Off, On) draws a fighter's moves over
// the game's logo (tools/movelist_logo.py), and the game pauses while the
// window is up. The controllers' left and right (wunit_mlnav) step through
// the game's fighters in the OSD's alphabetical order. Pages
// (tools/move_list.py, in the same order): UMK3 0-22, MK3 rev
// 2.x 23-37, MK3 rev 1.x 38-52 (the MRA's finishing moves table), UMK3 Plus
// 67-91 (its own list: 25 fighters; the MRA's config byte 15 bit 3),
// Mortal Kombat Trilogy 92-126 (Build 110: its own list, 35 pages over its
// title screen, logo 6; config byte 1068 bit 1). OSD
// "Secret Code List" (Off / On: bit 92 on the Hangtimes, bit 110 on Open
// Ice) shows the Hangtimes' lists the same way, over the game's logo, and
// left and right turn its pages (the same wunit_mlnav): page 1 the secret
// players with who they are and the match-up codes, page 2 the hidden NBA
// players; pages 53-60, two per variant (MRA byte 14), 61 (over the dimmed
// game, no page to turn) when the MRA names none; on Open Ice five pages
// (Secret Players 1-3, the Tonight's Game codes, the face-off codes) are
// 62-66. The window stays up until the option is turned Off again. The
// picture passes unchanged otherwise.

wire [5:0] ml_idx;                        // the fighter shown (0 .. 22 UMK3, 0 .. 24 Plus, 0 .. 14 MK3, 0 .. 34 Trilogy) or the page of the Secret Code List (0 .. 1 Hangtimes, 0 .. 4 Open Ice)
wunit_mlnav mlnav
(
	.clk    (clk_sys),
	.active (movelist_on | secrets_on),
	.count  (is_openice ? 6'd5 : is_hangtime ? 6'd2 : is_umk3 ? (cfg_mlt ? 6'd35 : cfg_plus ? 6'd25 : 6'd23) : 6'd15),
	.left   (joy0[1] | joy1[1]),
	.right  (joy0[0] | joy1[0]),
	.idx    (ml_idx)
);

wire [6:0] ml_page = is_openice  ? 7'd62 + {1'b0, ml_idx} :
                     is_hangtime ? (cfg_ht == 3'd0 ? 7'd61 : 7'd51 + {3'b000, cfg_ht, 1'b0} + {1'b0, ml_idx}) :
                     (is_umk3 ? (cfg_mlt ? 7'd92 : cfg_plus ? 7'd67 : 7'd0) : cfg_fin == 2'd2 ? 7'd38 : 7'd23) + {1'b0, ml_idx};
// behind the text the game's logo (tools/movelist_logo.py: 1 MK3, 2 UMK3,
// 3 Open Ice, 4 NBA Hangtime, 5 Maximum Hangtime, 6 Mortal Kombat Trilogy),
// the dimmed game when the Hangtime MRA names no variant
wire [2:0] ml_logo = movelist_on ? (cfg_mlt ? 3'd6 : is_umk3 ? 3'd2 : 3'd1) :
                     is_openice  ? 3'd3 :
                     is_hangtime ? (cfg_ht == 3'd0 ? 3'd0 : cfg_ht == 3'd1 ? 3'd4 : 3'd5) : 3'd0;
wire [7:0] ml_r, ml_g, ml_b;

// the window's selection, registered: it only changes with the OSD, and the
// game-type and option logic behind it then stays off the window's
// per-dot paths (the logo ROM's address, the picture into the CRT stage)
reg  [6:0] window_page;
reg  [2:0] window_logo;
always @(posedge clk_sys) begin
	window_on   <= movelist_on | secrets_on;
	window_page <= ml_page;
	window_logo <= ml_logo;
end

wunit_movelist movelist
(
	.clk     (clk_sys),
	.ce_pix  (ce_pix),
	.enable  (window_on),
	.page    (window_page),
	.logo    (window_logo),
	.r_in    (core_r),
	.g_in    (core_g),
	.b_in    (core_b),
	.hb_in   (core_hb),
	.vb_in   (core_vb),
	.r_out   (ml_r),
	.g_out   (ml_g),
	.b_out   (ml_b)
);

// ---- analog CRT stage: centred sync, CRT V-Size, CRT Adjust (rtl/video/wunit_crt.sv) ----
//
// The analog sync is always the centred one (picture in the middle of a
// standard 15 kHz line and frame); HDMI sees the same picture either way.
// CRT Adjust (and with it CRT V-Size) is off while a scandoubler effect is
// on (its read rate assumes native 15 kHz).

wire scandoubler = (status[5:3] != 3'd0) || forced_scandoubler;

wire       c_hs, c_vs;
wire       crt_on, rd_ce, de_osd;
wire [7:0] str_r, str_g, str_b;
wire       str_hs, str_vs;

wunit_crt wunit_crt
(
	.clk         (clk_sys),
	.ce_pix      (ce_pix),

	.crt_en      (status[101]),
	.scandoubler (scandoubler),
	.hsize_osd   (status[100:96]),
	.hpos_osd    (status[85:79]),
	.vshift_osd  (status[78:74]),
	.vsize_osd   (status[89:86]),
	.vsize_mode  (status[90]),
	.vt57        (status[14]),
	.nat_lines   (board_lines),

	.r_in        (ml_r),
	.g_in        (ml_g),
	.b_in        (ml_b),
	.hs_in       (core_hs),
	.vs_in       (core_vs),
	.hb_in       (core_hb),
	.vb_in       (core_vb),

	.c_hs        (c_hs),
	.c_vs        (c_vs),
	.vt_frame    (vt_frame),

	.crt_on      (crt_on),
	.rd_ce       (rd_ce),
	.r_out       (str_r),
	.g_out       (str_g),
	.b_out       (str_b),
	.hs_out      (str_hs),
	.vs_out      (str_vs),
	.de_osd      (de_osd),

	.centred     (),
	.pic_dots    (),
	.h_eff       (),
	.str_act     ()
);

// ---- scandoubler / gamma (native stream) ----

wire [7:0] mix_r, mix_g, mix_b;
wire       mix_hs, mix_vs, mix_de;
wire [1:0] mix_sl;
wire       mix_ce;

arcade_video #(.WIDTH(512), .DW(24), .GAMMA(1)) arcade_video
(
	.clk_video          (clk_sys),
	.ce_pix             (ce_pix),

	.RGB_in             ({ml_r, ml_g, ml_b}),
	.HBlank             (core_hb),
	.VBlank             (core_vb),
	.HSync              (c_hs),               // centred sync
	.VSync              (c_vs),

	.CLK_VIDEO          (CLK_VIDEO),
	.CE_PIXEL           (mix_ce),
	.VGA_R              (mix_r),
	.VGA_G              (mix_g),
	.VGA_B              (mix_b),
	.VGA_HS             (mix_hs),
	.VGA_VS             (mix_vs),
	.VGA_DE             (mix_de),
	.VGA_SL             (mix_sl),

	.fx                 (status[5:3]),
	.forced_scandoubler (forced_scandoubler),
	.gamma_bus          (gamma_bus)
);

assign CE_PIXEL = crt_on ? rd_ce  : mix_ce;
assign VGA_R    = crt_on ? str_r  : mix_r;
assign VGA_G    = crt_on ? str_g  : mix_g;
assign VGA_B    = crt_on ? str_b  : mix_b;
assign VGA_HS   = crt_on ? str_hs : mix_hs;
assign VGA_VS   = crt_on ? str_vs : mix_vs;
assign VGA_SL   = crt_on ? 2'd0   : mix_sl;

wire [1:0] ar = status[2:1];

video_freak video_freak
(
	.CLK_VIDEO   (CLK_VIDEO),
	.CE_PIXEL    (CE_PIXEL),
	.VGA_VS      (VGA_VS),
	.HDMI_WIDTH  (HDMI_WIDTH),
	.HDMI_HEIGHT (HDMI_HEIGHT),
	.VGA_DE      (VGA_DE),
	.VIDEO_ARX   (VIDEO_ARX),
	.VIDEO_ARY   (VIDEO_ARY),

	.VGA_DE_IN   (crt_on ? de_osd : mix_de),
	.ARX         ((ar == 2'd0) ? 12'd4 : ({10'd0, ar} - 12'd1)),
	.ARY         ((ar == 2'd0) ? 12'd3 : 12'd0),
	.CROP_SIZE   (12'd0),
	.CROP_OFF    (5'd0),
	.SCALE       ({1'b0, status[7:6]})
);

//////////////////////////////////////////////////////////////////

//----------------------------------------------------------------------------
// Y/C: MiSTer's Main program measures the video timing once, counting the
// clocks of one frame, and works the colour subcarrier out from that count
// and the frame time it reads later. When the Video Timing option reaches the
// board after the count has started (the saved 57 Hz setting arrives from
// the HPS while the core is already running), the count is of a 54.7 Hz frame
// and the time is that of a 57 Hz one: the subcarrier comes out 4 % low and
// the TV shows black and white. This makes the framework count again
// (new_vmode) when the frame length of the video output crosses 55 Hz, the
// line between PAL and NTSC for Main (see rtl/video/yc_vmode.sv).
//----------------------------------------------------------------------------

yc_vmode yc_vmode
(
	.clk (CLK_VIDEO),
	.vs  (VGA_VS),
	.tog (vm_tog)
);

reg [26:0] act_cnt;
always @(posedge clk_sys) act_cnt <= act_cnt + 1'd1;
assign LED_USER = rom_download ? act_cnt[23] : 1'b0;

endmodule
