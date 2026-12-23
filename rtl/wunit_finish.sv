//============================================================================
//  Finishing move player (Mortal Kombat 3, Ultimate Mortal Kombat 3)
//
//  The OSD's "Auto Finishing Moves" page picks a character and one of its moves
//  (Fatality 1 and 2, Stage Fatality, Animality, Friendship, Babality, or
//  the Mercy every character shares). A pick sets the move; at the winner's
//  FINISH HIM this module enters it on the controls of the round's winner,
//  turned to the side that player faces, once the winner stands at the move's
//  distance (see Arming below). The player walks to that distance: the module
//  only enters the inputs.
//
//  The moves are the games' own: each character has a table per button
//  (pressed, and for some moves released) of the joystick or button
//  sequences that start a move, how many frames the sequence may take and
//  what else must hold (distance, round, no block pressed in the round, ...).
//  tools/finishing_moves.py reads those tables out of the program ROMs and
//  writes the inputs as short programs in wunit_finish_moves.vh: UMK3 (all
//  revisions) and MK3 rev 2.0 / 2.1 share one table (MK3 has the first 15
//  characters), MK3 rev 1.0 and the p4.0 chip set have their own. The MRA
//  says which (config byte 14: 0 none, 1 the shared table, 2 MK3 1.x);
//  tools/lua/finishing_moves.lua plays every program in MAME at each
//  distance to check it.
//
//  What the game keeps in main RAM, from its state variable's word (MRA
//  config bytes 12-13, as the Kombat Kode player), UMK3 / MK3:
//    +7 / +5      player 1's block, player 2's 0BBh words on: +0 the
//                 fighter's object (32-bit pointer), +6 the character,
//                 +9 the energy (0: beaten), +0C the rounds won (0: none)
//    +194 / +18F  3 while a FINISH HIM runs
//  and in the fighter's object, word 9 its X position (written every
//  frame). The module watches the board's main RAM writes for these.
//
//  Arming (Build 54, as the Y Unit and T Unit cores): a pick in the OSD sets
//  the move (message 12) at any time, in a fight or between games, and the
//  module plays it at the winner's FINISH HIM: it looks at every running
//  frame of a FINISH HIM, in which exactly one fighter's energy is 0 (the
//  winner) and, but for the Mercy, the winner fights as the picked character
//  (otherwise message 5 once: the move waits for a later FINISH HIM). The Mercy
//  waits for a FINISH HIM in which the loser has won a round (round 3 of a 1-1
//  match): the game refuses it in any other, even typed on the real controls
//  (Build 61: message 14 once, the move stays set; in the sets measured in
//  MAME, not the hacks). In a set
//  whose MRA says its distance windows hold (config byte 15 bit 2: the sets
//  measured in MAME, and UMK3 Plus, measured in HBMAME) a direct move waits until the winner is at
//  a distance the game takes it at: the window win_q has for the move
//  (generated from tools/finishing_moves.py's EXACT, the game's own window,
//  Build 84) against the distance between the fighters' X positions
//  (message 10 too close, 11 too far, each once in a FINISH HIM). Then it
//  plays the program, the winner's own controls held off (mask0, mask1).
//  The same checks go on while the program plays:
//  when FINISH HIM ends (message 4) or the winner leaves the window (10 / 11)
//  the program stops, the controls and the read patch are let go, and the move
//  stays set; it starts again when the winner is back in the window (or at
//  the next FINISH HIM). It is cleared when the game takes it (message 6),
//  when the game does not (9; UMK3 Plus tries again, in the window, until the
//  game takes it or FINISH HIM is over: its windows were not played out
//  move by move, only swept), when a typed sequence has been entered (6),
//  or by the OSD's Clear line (13). A set with no such move for the
//  winner (8) is told once in a FINISH HIM and the move stays set. The game
//  still has the last word (its own distance and state checks).
//  The Mercy is the winner's own, whatever the OSD's character (MK3 1.0 /
//  p4.0's Cyrax has none: a message says so, as for any move a table lacks).
//  The player starts 10 frames after it has found the move to play (frames
//  are the top level's running frames, osd_frame, so the OSD pausing the game
//  holds the player too), then runs the program, one step at a time:
//    tap      the inputs pressed for 4 frames, then 4 frames released
//    hold     the inputs pressed from now on, then 4 frames
//    release  the inputs let go, then 4 frames
//    wait     n frames
//    timing   taps from now on n frames pressed, n' after (also after a
//             hold or release); one frame
//    ready    (Build 89) waits for the loser dizzy and the winner in the
//             window, holds the controls off, waits for the winner to
//             stand; then SETTLE frames
//  4 + 4 fits every sequence but one (the tightest that fits: Cyrax's Stage
//  Fatality, 18 frames allowed from its first button to its third); MK3
//  1.x's Jax Fatality 1 (five directions) needs 3 + 3. Forward and Back
//  become Right or Left by the side the opponent stands on.
//
//  Direct finishers: the game's matcher takes a move table entry as matched
//  at once when the entry's frame limit word is 0 (no sequence to compare;
//  see tools/finishing_moves.py), and the board can read one program ROM
//  word as 0 (midway_wunit.sv, the read patch). A move's program starts with
//  a DIRECT step: if the MRA has a site for the picked fighter and move (the
//  table fd_q, config bytes 32 on), it turns the patch on for that move's
//  frame limit word (fp_en, fp_wa) and plays the direct steps that follow,
//  the inputs the entry's condition wants and the firing button only, then
//  ends; the game still checks FINISH HIM, the distance and the loser's
//  state. The patch is off again at the end of the program, when the game
//  starts the move (it writes the finishing move type, kstate + 17Dh / 17Bh)
//  and on reset. A set with no site for the move plays the sequence instead,
//  unless the MRA says direct finishers only (fd_only: a set whose
//  sequences are not the table's, UMK3 Plus), when the move is "not there".
//
//  UMK3 Plus (fd_plus, Builds 72-73): before it had no windows, so a move started at
//  the winner's FINISH HIM and was tried again every 26 frames, pressing the
//  firing button wherever the winner stood, before he had walked to the move's
//  distance. Its windows are the UMK3's (its move conditions are UMK3's code,
//  routine for routine) but for the 55 moves whose condition ends in the Close
//  window: there the far edge is 68 pixels, not 80 (plus_close_q, PLUS_HI).
//  Build 73 measured them in HBMAME (which runs Plus): the game takes a Close
//  move out to 68 pixels and not at 69, and every other move at every distance
//  of its window (at steps of 10 pixels).
//  Build 84: the windows are the game's own, exactly (tools/finishing_moves.py
//  EXACT: the move's condition routine, or measured one pixel at a time in MAME
//  where it has none). Before, the stock sets' windows were 9 pixels wider on
//  each side than the steps of 10 that MAME measured, and a move started in
//  that margin was refused by the game, its firing button going in as an
//  ordinary attack that ended the FINISH HIM (Human Smoke's Fatality 2 from 81
//  to 89 pixels). And while a program plays, the winner's own controls are
//  held off (mask0, mask1), so the fighter stands where the move started and
//  the player's inputs do not mix with the move's.
//  Build 89: the fighters must be ready. FINISH HIM comes up 2 to 4 frames
//  after the last hit, while the loser is still knocked back (after an
//  uppercut for about 95 frames, across half the stage), and the winner
//  may still be getting over his own hit, so a move used to go in before
//  the loser stood dizzy, often at a distance the loser was only passing
//  through, and the game took it as an attack. The module now follows both
//  fighters' processes (player block words 4-5; a process's resume address,
//  its words 0Eh-0Fh, says which loop it sleeps in): rd_diz is the loser's
//  dizzy loop, rd_stn the winner's stance loop (MRA config bytes 1056-1061,
//  tools/finish_ready.py). A move starts once the loser stands dizzy and the
//  winner is in the window; the winner's controls are held off from then on
//  and the program's READY step (OP_READY, first in a program) waits for the
//  winner to stand, SETTLE frames. A charge (a released button: chg_q) has to
//  hold its button for 70 frames, more than is left of a FINISH HIM after an
//  uppercut once the loser is dizzy: it starts once the winner has stood
//  in the FINISH HIM (seen1 / seen2) and holds the button (Block with an
//  attack button, let go after 4 frames) while only the buttons are held off,
//  so the player still walks to the distance; its READY, before the release,
//  waits for the loser dizzy and the winner in the window, then holds all
//  the controls off and waits for the winner to stand (or to hold Block).
//  Without the two addresses (an MRA from before Build 89) both fighters
//  count as ready, as before.
//  Build 74: UMK3 Plus's move tables have 8 moves UMK3's lack (Ermac's
//  Animality, Friendship and Babality, Classic Sub-Zero's Fatality 2,
//  Friendship and Babality, Human Smoke's Fatality 1 and Friendship). They are
//  in the generated tables as direct moves only, marked plus_only_q: any other
//  set takes them as no such move; the OSD shows their lines on Plus only
//  (menu mask bit 4, the top level's cfg_plus) and the Plus MRA has their sites.
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
//============================================================================

module wunit_finish
(
	input             clk,
	input             reset,
	input       [4:0] opt,           // the OSD's character option (its alphabetical list)
	input             sel,           // one clock: a move was picked in the OSD
	input       [2:0] sel_slot,      // 0-5 the character's moves, 6 the Mercy
	input             clr,           // one clock: the OSD's Clear line (drop the set move)
	input       [1:0] table_id,      // MRA config byte 14: 0 none, 1 UMK3 / MK3 2.x, 2 MK3 1.x
	input             umk3,          // the RAM layout: UMK3 (else MK3)
	input      [15:0] kstate,        // the game's state variable, main RAM word (0: none)
	input             ram_wr,        // the board's main RAM writes
	input      [17:0] ram_wa,
	input      [15:0] ram_wd,
	input             frame,         // one clock at the start of each running frame
	input      [18:0] rd_diz,        // the loser's dizzy loop, its resume address (word index in the program ROM; 0: none)
	input      [18:0] rd_stn,        // the winner's stance loop, the same (MRA config bytes 1056-1061, tools/finish_ready.py)
	input             fd_on,         // the MRA has a table of direct finisher sites
	input             fd_only,       // ... and the moves' sequences are not to be typed
	input             fd_gate,       // ... and the moves' distance windows hold (the MRA's flag)
	input             fd_plus,       // UMK3 Plus: its Close moves' windows end nearer; a refused move is tried again
	output      [7:0] fd_a,          // the site table's address: character * 8 + slot
	input       [3:0] fd_qh,         // its word: {site present, window[2:0]} ...
	input      [15:0] fd_ql,         // ... and the low 16 bits of the frame limit's word address
	output reg        fp_en,         // the board reads program ROM word fp_wa as 0
	output reg [18:0] fp_wa,
	output reg [15:0] press0,        // IN0 bits held (active high)
	output reg [15:0] press1,        // IN1 bits held (active high)
	output reg [15:0] mask0,         // IN0 bits of the player's own controls held off (active high):
	output reg [15:0] mask1,         // ... and IN1's: the winner's, while a program plays (Build 84)
	output reg        info_req,      // one clock: show OSD info message `info`
	output reg  [7:0] info,          // 4 FINISH HIM is over, 5 not the winner's character,
	                                 // 6 entered, 7 the MRA has no table, 8 the winner
	                                 // has no such move, 9 the game did not take the move,
	                                 // 10 the winner is too close, 11 too far,
	                                 // 12 the move is set, 13 cleared, 14 the Mercy
	                                 // waits for round 3 (the loser has won no round)
	output reg [15:0] menu,          // OSD menu mask bits (set: hide): 0, 7-14 the
	                                 // character (0 7 8 9 A: its group, B-E: its index; Build 113: PLACE),
	                                 // 3 clear for the MK3 1.x table (Build 105: the top
	                                 // level does not use bit 0, its lines for number / 5
	                                 // = 0 carry h7h8h9hA; its bit 0 is the no-extras flag)
	output      [4:0] char_id,       // the picked character, the game's number
	output            busy           // a move is being looked up or played
);

//////////////////////////////////////////////////////////////////
// What the game keeps in main RAM
//////////////////////////////////////////////////////////////////

reg  [17:0] a_b1, a_b2, a_fh, a_ft; // player blocks, FINISH HIM state, finishing move type
reg  [17:0] a_o1, a_o2;             // the X positions in the fighters' objects
reg  [31:4] obj1, obj2;             // the objects (34010 bit addresses)
reg  [17:0] a_r1, a_r2;             // the resume addresses' low words in the fighters' processes (word 0Eh)
reg  [17:0] a_r1h, a_r2h;           // ... and their high words (0Fh)
reg  [31:4] prc1, prc2;             // the processes (player block words 4-5, 34010 bit addresses)
reg  [15:0] r1lo, r1hi, r2lo, r2hi; // the resume addresses (where each process goes on after its sleep)
reg  [15:0] x1, x2;                 // the X positions
reg  [15:0] e1, e2;                 // energy
reg   [4:0] c1, c2;                 // characters
reg         won1, won2;             // the fighter has won a round (the player block's word C is not 0)
reg  [15:0] fh;                     // FINISH HIM state (3: running)
reg         ft_ev;                  // one clock: the game wrote a finishing move type (not 0)

reg         w_wr;                   // the write, registered
reg  [17:0] w_a;
reg  [15:0] w_d;
reg  [17:0] w_b1, w_b2;             // its offsets in the player blocks

always @(posedge clk) begin
	a_b1 <= {2'b00, kstate} + (umk3 ? 18'd7 : 18'd5);
	a_b2 <= {2'b00, kstate} + (umk3 ? 18'd7 + 18'hBB : 18'd5 + 18'hBB);
	a_fh <= {2'b00, kstate} + (umk3 ? 18'h194 : 18'h18F);
	a_ft <= {2'b00, kstate} + (umk3 ? 18'h17D : 18'h17B);
	a_o1 <= obj1[31:22] == 10'h004 ? obj1[21:4] + 18'd9 : 18'h3FFFF;
	a_o2 <= obj2[31:22] == 10'h004 ? obj2[21:4] + 18'd9 : 18'h3FFFF;
	a_r1 <= prc1[31:22] == 10'h004 ? prc1[21:4] + 18'h0E : 18'h3FFFF;
	a_r2 <= prc2[31:22] == 10'h004 ? prc2[21:4] + 18'h0E : 18'h3FFFF;
	a_r1h <= prc1[31:22] == 10'h004 ? prc1[21:4] + 18'h0F : 18'h3FFFF;
	a_r2h <= prc2[31:22] == 10'h004 ? prc2[21:4] + 18'h0F : 18'h3FFFF;

	w_wr <= ram_wr && kstate != 16'd0;
	w_a  <= ram_wa;
	w_d  <= ram_wd;
	w_b1 <= ram_wa - a_b1;
	w_b2 <= ram_wa - a_b2;
	ft_ev <= w_wr && w_a == a_ft && w_d != 16'd0;

	if (reset) begin
		obj1 <= 28'd0;
		obj2 <= 28'd0;
		prc1 <= 28'd0;
		prc2 <= 28'd0;
		fh   <= 16'd0;
	end
	else if (w_wr) begin
		case (w_b1)
			18'd0: obj1[15:4]  <= w_d[15:4];
			18'd1: obj1[31:16] <= w_d;
			18'd4: prc1[15:4]  <= w_d[15:4];
			18'd5: prc1[31:16] <= w_d;
			18'd6: c1          <= w_d[4:0];
			18'd9: e1          <= w_d;
			18'd12: won1       <= w_d != 16'd0;
			default: ;
		endcase
		case (w_b2)
			18'd0: obj2[15:4]  <= w_d[15:4];
			18'd1: obj2[31:16] <= w_d;
			18'd4: prc2[15:4]  <= w_d[15:4];
			18'd5: prc2[31:16] <= w_d;
			18'd6: c2          <= w_d[4:0];
			18'd9: e2          <= w_d;
			18'd12: won2       <= w_d != 16'd0;
			default: ;
		endcase
		if (w_a == a_fh) fh <= w_d;
		if (w_a == a_o1) x1 <= w_d;
		if (w_a == a_o2) x2 <= w_d;
		if (w_a == a_r1) r1lo <= w_d;
		if (w_a == a_r1h) r1hi <= w_d;
		if (w_a == a_r2) r2lo <= w_d;
		if (w_a == a_r2h) r2hi <= w_d;
	end
end

// Build 89: where the fighters' processes are (tools/finish_ready.py). The
// loser is ready when its process sleeps in the dizzy loop, the winner when
// its process sleeps in the stance loop; st_seen: the winner has stood in
// this FINISH HIM (it has got over its last hit). Without the two addresses
// (an older MRA) both count as ready, as before.
wire        rd_on  = rd_diz != 19'd0 && rd_stn != 19'd0;
wire [31:0] t_diz  = {9'h1FF, rd_diz, 4'h0};
wire [31:0] t_stn  = {9'h1FF, rd_stn, 4'h0};
reg         diz1, diz2, stn1, stn2;
reg         seen1, seen2;
always @(posedge clk) begin
	diz1 <= {r1hi, r1lo} == t_diz;
	diz2 <= {r2hi, r2lo} == t_diz;
	stn1 <= {r1hi, r1lo} == t_stn;
	stn2 <= {r2hi, r2lo} == t_stn;
	seen1 <= fh == 16'd3 && (seen1 || stn1);
	seen2 <= fh == 16'd3 && (seen2 || stn2);
end

//////////////////////////////////////////////////////////////////
// The programs (generated: tools/finishing_moves.py)
//
// idx_q <= the first step of move idx_a = {MK3 1.x table, character,
// slot}, 0 if there is no such move; step <= step pc of the programs
//   [15:13] 0 end, 1 tap, 2 hold, 3 release, 4 wait ([7:0] frames),
//           5 tap timing ([7:4] frames pressed, [3:0] after),
//           6 direct ([7:0] steps to skip when there is no site, bit 8 watch
//           for the game taking the move), 7 ready (Build 89)
//   [9:0]   the inputs: U D F B HP LP HK LK BL RN (bit 9 to bit 0)
//////////////////////////////////////////////////////////////////

reg   [8:0] idx_a;
reg  [10:0] idx_q;
reg  [17:0] win_q;                  // the move's distance window {lowest, highest}
reg         plus_close_q;           // UMK3 Plus: the move ends in the Close window (shorter there)
reg         plus_only_q;            // a move only UMK3 Plus has (its tables have 8 that UMK3's lack)
reg         chg_q;                  // the move's direct program holds its button before its READY (a charge)
reg  [10:0] pc;
/* verilator lint_off UNUSEDSIGNAL */
reg  [15:0] step;                   // [12:10] unused
/* verilator lint_on UNUSEDSIGNAL */

`include "wunit_finish_moves.vh"

// the picked character, and the OSD lines to show for it: the menu mask
// bits of its group (7-A; group 0 has none: 7-A all set) and of its index
// in the group (B, C, D, E for 0, 1, 2, 4; index 3 has none: B-E all set)
// clear. Build 113: the places are tools/finishing_moves.py's PLACE (were
// number / 5 and number mod 5 on bits 7-A and B-F; the tool's check_core()
// compares this table with PLACE); bit F is the top level's now.
wire  [4:0] sel_char = opt_char(umk3, opt);
assign      char_id  = sel_char;
reg   [5:0] place;                  // {group, index}
always @(*) begin
	case (sel_char)
		5'd0 : place = {3'd3, 3'd2};   // Kano
		5'd1 : place = {3'd0, 3'd3};   // Sonya
		5'd2 : place = {3'd1, 3'd3};   // Jax
		5'd3 : place = {3'd1, 3'd2};   // Nightwolf
		5'd4 : place = {3'd0, 3'd1};   // Sub-Zero
		5'd5 : place = {3'd0, 3'd0};   // Stryker
		5'd6 : place = {3'd2, 3'd1};   // Sindel
		5'd7 : place = {3'd0, 3'd4};   // Sektor
		5'd8 : place = {3'd1, 3'd0};   // Cyrax
		5'd9 : place = {3'd0, 3'd2};   // Kung Lao
		5'd10: place = {3'd2, 3'd0};   // Kabal
		5'd11: place = {3'd1, 3'd1};   // Sheeva
		5'd12: place = {3'd2, 3'd2};   // Shang Tsung
		5'd13: place = {3'd2, 3'd3};   // Liu Kang
		5'd14: place = {3'd1, 3'd4};   // Smoke
		5'd15: place = {3'd3, 3'd0};   // Kitana
		5'd16: place = {3'd3, 3'd3};   // Jade
		5'd17: place = {3'd3, 3'd4};   // Mileena
		5'd18: place = {3'd3, 3'd1};   // Scorpion
		5'd19: place = {3'd4, 3'd4};   // Reptile
		5'd20: place = {3'd4, 3'd0};   // Ermac
		5'd21: place = {3'd4, 3'd1};   // Classic Sub-Zero
		5'd22: place = {3'd4, 3'd2};   // Human Smoke
		5'd23: place = {3'd4, 3'd3};   // (no fighter)
		5'd24: place = {3'd2, 3'd4};   // (no fighter)
		default: place = {3'd0, 3'd3};
	endcase
end
wire  [2:0] grp = place[5:3];
wire  [2:0] ind = place[2:0];

always @(posedge clk) begin
	menu        <= 16'hFFFF;
	menu[2:1]   <= 2'b00;
	menu[6:4]   <= 3'b000;
	menu[3]     <= table_id != 2'd2;
	menu[0]     <= grp != 3'd0;
	menu[10:7]  <= ~(4'b0001 << (grp - 3'd1)) | {4{grp == 3'd0}};
	menu[14:11] <= ~(ind == 3'd0 ? 4'b0001 : ind == 3'd1 ? 4'b0010 : ind == 3'd2 ? 4'b0100 :
	                 ind == 3'd4 ? 4'b1000 : 4'b0000);
	menu[15]    <= 1'b1;
end

//////////////////////////////////////////////////////////////////
// The distance between the fighters and the picked move's window
//////////////////////////////////////////////////////////////////

localparam   [8:0] PLUS_HI = 9'd68;              // Plus's Close far edge (tools/finishing_moves.py PLUS_FAR)
// the game's own window, both edges inclusive (Build 84: exact, no margin);
// UMK3 Plus's Close moves end at PLUS_HI, not 80
wire         [8:0] win_lo = win_q[17:9];         // 0: no lower limit
// Build 106: the Plus flag through a register of its own here (it comes from
// the top level's MRA configuration, far from this logic: Build 105's next
// worst paths, 0.107 ns, ran from it to fp_wa); it only changes with the MRA
reg                fd_plus_q;
always @(posedge clk) fd_plus_q <= fd_plus;
wire         [8:0] win_hi = (fd_plus_q && plus_close_q) ? PLUS_HI : win_q[8:0];   // 511: no upper limit
wire signed [16:0] dx     = $signed({x1[15], x1}) - $signed({x2[15], x2});
wire        [16:0] ndx    = 17'd0 - dx;
// Build 106: the distance is a register (X positions, subtract, negate, the
// window compare and the player's step were one clock: Build 105's Test
// compile missed timing by 0.055 ns on it, x1 / x2 to fp_wa). It follows the
// X positions a clock later, which the game moves once a frame
reg         [16:0] gap;
always @(posedge clk) gap <= dx[16] ? ndx : dx;
wire               too_near = gap < {8'd0, win_lo};
wire               too_far  = win_hi != 9'd511 && gap > {8'd0, win_hi};

//////////////////////////////////////////////////////////////////
// The player
//////////////////////////////////////////////////////////////////

localparam [7:0] LEAD = 8'd10;
localparam [7:0] SETTLE = 8'd2;    // frames from READY to the next step
localparam [2:0] OP_TAP = 3'd1, OP_HOLD = 3'd2, OP_REL = 3'd3, OP_WAIT = 3'd4, OP_TIME = 3'd5, OP_DIRECT = 3'd6,
                 OP_READY = 3'd7;

reg   [1:0] lk;                    // looking the pick up: 1 address, 2 read, 3 start
reg   [2:0] pick_slot;
reg   [4:0] pick_char;
reg         run;
reg         on;                    // a tap is pressed
reg   [7:0] left;                  // frames left in this phase
reg   [3:0] t_on, t_off;           // a tap: frames pressed, frames after
reg   [9:0] held, tapm;
reg         p2;                    // the winner is player 2
reg         right;                 // the winner faces right
reg   [2:0] arm_slot;              // the set move: 0-5 the fighter's moves, 6 the Mercy
reg   [4:0] arm_char;              // ... and the fighter (the Mercy: the winner's own)
reg         armed;                 // a move is set
reg         evt;                   // a pick was just set: look at FINISH HIM now, not at the next frame
reg         w_not, w_near, w_far, w_none, w_rnd;   // told in this FINISH HIM: not this fighter's, too close, too far,
                                            // no such move (w_none also: do not try again until the next one),
                                            // the Mercy's round has not come (w_rnd also: the same)

assign busy = (lk != 2'd0) | run;

// the site table's word for the pick, and what the program's DIRECT step uses
assign fd_a = {pick_char, pick_slot};
reg         fd_has;                // the pick has a site
reg  [18:0] fd_site;
reg         watch;                 // the game's taking the move ends the program
reg         take;                  // the winner's controls are all held off (else, while the program
                                   // holds a button before its READY, only the buttons: the player walks)

// Build 89: the fighters are ready for the move: the loser stands dizzy and
// the winner is at the move's distance (a direct move in a set whose windows
// hold); at READY the winner must also stand (or hold Block)
wire        los_diz = !rd_on || (p2 ? diz1 : diz2);
wire        win_stn = !rd_on || (p2 ? stn2 : stn1);
wire        win_seen = !rd_on || (p2 ? seen2 : seen1);
wire        bad_win = fd_has && fd_gate && (too_near || too_far);

// the inputs as the winner's IN0 / IN1 bits (MAME's midwunit.cpp MK3
// ports: IN0 P1 U D L R HP BL HK in bits 0-6, P2 in bits 8-14; IN1 P1 LP
// LK RN in bits 0-2, P2 in bits 4-6)
wire  [9:0] m    = held | tapm;
wire        r_on = right ? m[7] : m[6];
wire        l_on = right ? m[6] : m[7];
wire  [6:0] pad0 = {m[3], m[1], m[5], r_on, l_on, m[8], m[9]};  // HK BL HP R L D U
wire  [2:0] pad1 = {m[0], m[2], m[4]};                          // RN LK LP

always @(posedge clk) begin
	idx_a  <= {table_id == 2'd2, pick_char, pick_slot};
	press0 <= !run ? 16'h0000 : p2 ? {1'b0, pad0, 8'h00} : {9'h000, pad0};
	press1 <= !run ? 16'h0000 : p2 ? {9'h000, pad1, 4'h0} : {13'h0000, pad1};
	// the winner's own controls (all of them, not Start or the coins) are off
	// while the program plays: the fighter does not walk out of the window,
	// and nothing the player holds mixes with the move's inputs. Build 89:
	// while a charge holds its button before its READY only the buttons are
	// off (the player walks to the distance), and until then nothing is
	mask0  <= !run ? 16'h0000 : take ? (p2 ? 16'h7F00 : 16'h007F) : held != 10'd0 ? (p2 ? 16'h7000 : 16'h0070) : 16'h0000;
	mask1  <= !run ? 16'h0000 : (take || held != 10'd0) ? (p2 ? 16'h0070 : 16'h0007) : 16'h0000;
end

always @(posedge clk) begin
	info_req <= 1'b0;
	evt      <= 1'b0;

	// what was told in a FINISH HIM is told again in the next one
	if (fh != 16'd3) begin
		w_not  <= 1'b0;
		w_near <= 1'b0;
		w_far  <= 1'b0;
		w_none <= 1'b0;
		w_rnd  <= 1'b0;
	end

	if (reset) begin
		lk    <= 2'd0;
		run   <= 1'b0;
		held  <= 10'd0;
		tapm  <= 10'd0;
		fp_en <= 1'b0;
		armed <= 1'b0;
	end
	else if (clr) begin
		// the OSD's Clear line: the set move goes, and so does the program if one plays
		lk    <= 2'd0;
		run   <= 1'b0;
		held  <= 10'd0;
		tapm  <= 10'd0;
		fp_en <= 1'b0;
		armed <= 1'b0;
		if (armed) begin
			info     <= 8'd13;
			info_req <= 1'b1;
		end
	end
	else if (sel && !busy) begin
		if (table_id == 2'd0 || kstate == 16'd0) begin
			info     <= 8'd7;
			info_req <= 1'b1;
		end
		else begin
			// set the move; a FINISH HIM that is running is looked at at once
			armed    <= 1'b1;
			arm_slot <= sel_slot;
			arm_char <= sel_char;
			evt      <= 1'b1;
			w_not    <= 1'b0;
			w_near   <= 1'b0;
			w_far    <= 1'b0;
			w_none   <= 1'b0;
			w_rnd    <= 1'b0;
			if (fh != 16'd3) begin
				info     <= 8'd12;
				info_req <= 1'b1;
			end
		end
	end
	else if (lk != 2'd0) begin
		lk <= lk + 2'd1;
		if (lk == 2'd3) begin
			if (idx_q == 11'd0 || (plus_only_q && !fd_plus)) begin
				// the table has no such move for this fighter (or it is one only UMK3 Plus has):
				// not tried again in this FINISH HIM
				w_none <= 1'b1;
				if (!w_none) begin
					info     <= 8'd8;
					info_req <= 1'b1;
				end
			end
			else if (chg_q ? !win_seen : !los_diz) begin
				// Build 89: a charge waits for the winner to have got over the last
				// hit (it has stood in this FINISH HIM), any other move for the loser
				// to stand dizzy (until then the loser may still be knocked back
				// through the move's distance)
			end
			else if (!chg_q && fd_on && fd_qh[3] && fd_gate && (too_near || too_far)) begin
				// a direct move at a distance the game does not take it at: wait for the winner
				if (too_near) w_near <= 1'b1; else w_far <= 1'b1;
				if (too_near ? !w_near : !w_far) begin
					info     <= too_near ? 8'd10 : 8'd11;
					info_req <= 1'b1;
				end
			end
			else begin
				fd_has  <= fd_on && fd_qh[3];
				fd_site <= {fd_qh[2:0], fd_ql};
				watch   <= 1'b0;
				fp_en   <= 1'b0;
				// the winner's controls: all held off from the start, but for a
				// charge (then from its READY)
				take    <= !chg_q;
				run  <= 1'b1;
				pc   <= idx_q;
				on    <= 1'b0;
				// the DIRECT step takes a frame: without a site the sequence
				// starts when it always did
				left  <= (fd_on && fd_qh[3]) ? LEAD : LEAD - 8'd1;
				held  <= 10'd0;
				tapm  <= 10'd0;
				t_on  <= 4'd4;
				t_off <= 4'd4;
			end
		end
	end
	else if (run && fp_en && watch && ft_ev) begin
		// the game started the move: done
		run      <= 1'b0;
		held     <= 10'd0;
		tapm     <= 10'd0;
		fp_en    <= 1'b0;
		armed    <= 1'b0;
		info     <= 8'd6;
		info_req <= 1'b1;
	end
	else if (frame && run && (fh != 16'd3 || (take && bad_win))) begin
		// FINISH HIM is over, or the winner has left the move's distances (once
		// the controls are held off; a charge's player walks there first): the
		// program stops, the move stays set
		run      <= 1'b0;
		held     <= 10'd0;
		tapm     <= 10'd0;
		fp_en    <= 1'b0;
		if (fh != 16'd3) begin
			info     <= 8'd4;
			info_req <= 1'b1;
		end
		else begin
			if (too_near) w_near <= 1'b1; else w_far <= 1'b1;
			if (too_near ? !w_near : !w_far) begin
				info     <= too_near ? 8'd10 : 8'd11;
				info_req <= 1'b1;
			end
		end
	end
	else if (frame && run) begin
		if (left > 8'd1)
			left <= left - 8'd1;
		else if (on) begin
			on   <= 1'b0;
			tapm <= 10'd0;
			left <= {4'd0, t_off};
		end
		else begin
			pc <= pc + 11'd1;
			case (step[15:13])
				OP_TAP: begin
					on   <= 1'b1;
					tapm <= step[9:0];
					left <= {4'd0, t_on};
				end
				OP_HOLD: begin
					held <= held | step[9:0];
					left <= {4'd0, t_off};
				end
				OP_REL: begin
					held <= held & ~step[9:0];
					left <= {4'd0, t_off};
				end
				OP_WAIT:
					left <= step[7:0];
				OP_TIME: begin
					t_on  <= step[7:4];
					t_off <= step[3:0];
					left  <= 8'd1;
				end
				OP_READY: begin
					// Build 89: the loser stands dizzy and the winner is at the
					// distance: the controls are held off (all of them); then the
					// winner stands (or holds Block): on after SETTLE frames. Until
					// then the step is looked at again every frame
					left <= 8'd1;
					if (!(los_diz && !bad_win)) begin
						pc <= pc;
						if (los_diz) begin
							if (too_near) w_near <= 1'b1; else w_far <= 1'b1;
							if (too_near ? !w_near : !w_far) begin
								info     <= too_near ? 8'd10 : 8'd11;
								info_req <= 1'b1;
							end
						end
					end
					else if (!take || !(win_stn || held[1])) begin
						pc   <= pc;
						take <= 1'b1;
					end
					else begin
						left  <= SETTLE;
						// the side the winner faces now (a charge's player has walked)
						right <= p2 ? $signed(x1) > $signed(x2) : $signed(x2) > $signed(x1);
					end
				end
				OP_DIRECT: begin
					left <= 8'd1;
					if (fd_has) begin
						fp_en <= 1'b1;
						fp_wa <= fd_site;
						watch <= step[8];
					end
					else if (fd_only) begin
						// a set whose sequences are not typed, and no site: no such
						// move (told once; not tried again in this FINISH HIM)
						run      <= 1'b0;
						w_none   <= 1'b1;
						if (!w_none) begin
							info     <= 8'd8;
							info_req <= 1'b1;
						end
					end
					else
						pc <= pc + 11'd1 + {3'd0, step[7:0]};
				end
				default: begin
					run      <= 1'b0;
					held     <= 10'd0;
					fp_en    <= 1'b0;
					if (fp_en && watch) begin
						// a direct move the game did not take: the set move goes, unless
						// the set is UMK3 Plus (its refusals were not looked into move by
						// move, only its windows): then it tries again, in the window,
						// until the game takes it or FINISH HIM is over
						if (fd_gate && !fd_plus) begin
							armed    <= 1'b0;
							info     <= 8'd9;
							info_req <= 1'b1;
						end
					end
					else begin
						armed    <= 1'b0;
						info     <= 8'd6;
						info_req <= 1'b1;
					end
				end
			endcase
		end
	end
	else if ((frame || evt) && armed && fh == 16'd3 && !w_none && ((e1 == 16'd0) != (e2 == 16'd0))) begin
		// a FINISH HIM with a winner: the set move, if it is this fighter's
		if (arm_slot != 3'd6 && (e1 == 16'd0 ? c2 : c1) != arm_char) begin
			w_not <= 1'b1;
			if (!w_not) begin
				info     <= 8'd5;
				info_req <= 1'b1;
			end
		end
		else if (arm_slot == 3'd6 && fd_gate && !fd_plus && !(e1 == 16'd0 ? won1 : won2)) begin
			// the game's Mercy needs the loser to have won a round (round 3 of a
			// 1-1 match) and refuses it otherwise, even typed: the move waits
			// for a later FINISH HIM (Build 61; it used to play and be refused).
			// Measured in MAME, so only in the sets whose MRA says its rules
			// were (fd_gate, not UMK3 Plus, which keeps entering it)
			w_rnd <= 1'b1;
			if (!w_rnd) begin
				info     <= 8'd14;
				info_req <= 1'b1;
			end
		end
		else begin
			pick_slot <= arm_slot;
			// the Mercy: the winner's own (every fighter's is the same input,
			// but a table may have none for one)
			pick_char <= (arm_slot == 3'd6) ? (e1 == 16'd0 ? c2 : c1) : arm_char;
			p2        <= e1 == 16'd0;
			right     <= e1 == 16'd0 ? $signed(x1) > $signed(x2) : $signed(x2) > $signed(x1);
			lk        <= 2'd1;
		end
	end
end

endmodule
