//============================================================================
//  Kombat Kode player (Mortal Kombat 3, Ultimate Mortal Kombat 3)
//
//  The OSD's "Kombat Kodes" page picks a kode; this module waits for the
//  screen the game takes it on and enters it on the player controls, as two
//  players would.
//
//  Kombat Kodes (both games, every revision). On the VS screen before a
//  two-player fight each player has three icons, each 0-9, stepped by Low
//  Punch, Block and Low Kick (P1 the first three digits, P2 the last three).
//  When the screen ends the game looks the six digits up in a table in its
//  program ROM and runs the matching kode, which shows its message under
//  the fighters. MK3 has 19 kodes, UMK3 those and 29 more (stages, more
//  messages, 2 on 2 Explosive Kombat), UMK3 Plus all of UMK3's and 16 of its
//  own (15 can be typed: the 16th, 00CCCC, has digits the icons do not
//  have); tools/kombat_kodes.py checks every kode below against each set's
//  table.
//
//  Ultimate Kombat Kodes. At game over, while a hidden character is still
//  locked (UMK3: Mileena, Ermac or Classic Sub-Zero; UMK3 Plus: Chameleon,
//  Super Sub-Zero or Triborg, whose three kodes replace those; MK3 from
//  revision 1.0 on: Smoke), the game shows "ENTER (AN / THE) ULTIMATE KOMBAT KODE": ten
//  icons, P1 then P2 stepping theirs with High Punch, Low Punch, Block, Low
//  Kick and High Kick, and a countdown. A kode that matches unlocks its
//  character and the game stores that in its CMOS (MK3: CMOS item 10h =
//  EDB0h, also set by the EJB menu's SMOKE item). Both games use the same
//  screen state and buttons.
//
//  Build 98, the HBMAME hacks (MRA config byte 15): UMK3 Tournament Edition
//  2.0.042 moved six VS kodes to other numbers (the same entries of its
//  table, the same effects): with `te` the player enters its numbers (and the
//  OSD shows its lines, menu mask bit 5). Juggernauts, Tournament Edition and
//  WaveNet never show the Ultimate Kombat Kode screen at game over: with
//  `noukk` those kodes are refused (message 17) instead of waiting for it.
//
//  Both screens set the game's state variable (in main RAM, its address
//  from the MRA: config bytes 12-13) and run for a few seconds: the VS
//  screen state 9, about 230 frames, the Ultimate Kombat Kode screen state
//  13h, about 580. The game starts reading the buttons 11-16 frames in.
//  The player starts 24 frames after the state was written, and only while
//  the kode still fits in the screen (the VS screen: up to frame 120, the
//  game over screen: up to frame 400); a kode picked later waits for the
//  next such screen.
//
//  Entering: in round n (1-9) every button whose digit is n or more is
//  pressed, all at once, for 4 frames, then released for 4. A kode takes as
//  many rounds as its largest digit, at most 72 frames. The game steps an
//  icon on each press (backwards while the player holds Up, which the
//  player never does).
//
//  Frames are the top level's running frames (osd_frame), so a paused game
//  pauses the kode with it.
//
//  Clear Kombat Kode (the OSD's line on the Kombat Kodes page): drops the
//  kode that is waiting for its screen or being entered and lets the buttons
//  go. A kode the game has already taken stays taken (a VS screen kode is on
//  for that fight, an Ultimate Kombat Kode is stored in the CMOS).
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
//============================================================================

module wunit_kodes
(
	input             clk,
	input             reset,
	input             sel,           // one clock: a kode was picked in the OSD
	input       [6:0] sel_idx,       // which, as numbered in kode() below
	input             clr,           // one clock: Clear Kombat Kode was picked in the OSD
	input             plus,          // UMK3 Plus: its own Ultimate Kombat Kodes (47-49) and VS kodes (51-66)
	input             te,            // Build 98: UMK3 Tournament Edition's numbers for six VS kodes (5, 7, 8, 42, 43, 45)
	input             noukk,         // Build 98: the game shows no Ultimate Kombat Kode screen: 47-49 are refused (message 17)
	input             state_wr,      // one clock: the game wrote its state variable
	input      [15:0] state_val,
	input             frame,         // one clock at the start of each running frame
	output reg [15:0] press0,        // IN0 bits held (active high)
	output reg [15:0] press1,        // IN1 bits held (active high)
	output reg        info_req,      // one clock: show OSD info message `info`
	output reg  [7:0] info,          // 1 waiting for a VS screen, 2 for game over, 3 entered, 15 cleared, 16 none to clear,
	                                 // 17 no Ultimate Kombat Kode screen in this game
	output            busy           // a kode is waiting or being entered
);

// a kode: {Ultimate Kombat Kode, ten BCD digits, the first on top}; a VS
// screen kode fills the first six
function automatic [40:0] vs(input [23:0] d);
	vs = {1'b0, d, 16'h0000};
endfunction

function automatic [40:0] ukk(input [39:0] d);
	ukk = {1'b1, d};
endfunction

// the OSD's kodes, in its order (status bits 18-56, 103-108, 11, 64-67, then 73
// in rtl/wunit_kodesel.sv: tools/kombat_kodes.py KODE_BITS); 51-66 are UMK3 Plus's
// own VS kodes, one trigger each on the OSD's Plus VS Kodes page (status bits in
// rtl/wunit_kodesel.sv), numbered in the order of the ROM's table from index 48, then
// 444-444
function automatic [40:0] kode(input [6:0] n, input is_plus, input is_te);
	case (n)
		// fighting (11-16 UMK3 only)
		7'd0:  kode = vs(24'h100100);       // THROWING DISABLED
		7'd1:  kode = vs(24'h020020);       // BLOCKING DISABLED
		7'd2:  kode = vs(24'h987123);       // NO POWERBARS
		7'd3:  kode = vs(24'h466466);       // UNLIMITED RUN
		7'd4:  kode = vs(24'h688422);       // DARK KOMBAT
		7'd5:  kode = is_te ? vs(24'h411411) : vs(24'h460460);   // RANDPER KOMBAT
		7'd6:  kode = vs(24'h985125);       // PSYCHO KOMBAT
		7'd7:  kode = is_te ? vs(24'h303000) : vs(24'h033000);   // PLAYER 1 HALF POWER
		7'd8:  kode = is_te ? vs(24'h000303) : vs(24'h000033);   // PLAYER 2 HALF POWER
		7'd9:  kode = vs(24'h707000);       // PLAYER 1 QUARTER POWER
		7'd10: kode = vs(24'h000707);       // PLAYER 2 QUARTER POWER
		7'd11: kode = vs(24'h044440);       // UNIKORIV REFERRI: SANS POWER
		7'd12: kode = vs(24'h788322);       // FAST UPPERCUT RECOVERY ENABLED
		7'd13: kode = vs(24'h010010);       // THROWING ENCOURAGED
		7'd14: kode = vs(24'h300300);       // SILENT KOMBAT
		7'd15: kode = vs(24'h227227);       // EXPLOSIVE KOMBAT (2 on 2)
		7'd16: kode = vs(24'h022220);       // EXPLOSIVE KOMBAT / THROWING DISABLED (2 on 2)
		7'd17: kode = vs(24'h642468);       // YOU ARE ENTERING THE LAND OF RELLIM (Galaga)
		// the winner of round 1 battles
		7'd18: kode = vs(24'h969141);       // MOTARO
		7'd19: kode = vs(24'h033564);       // SHAO KAHN
		7'd20: kode = vs(24'h769342);       // NOOB SAIBOT
		7'd21: kode = vs(24'h205205);       // SMOKE
		// KOMBAT ZONE: (UMK3)
		7'd22: kode = vs(24'h880088);       // SUBWAY
		7'd23: kode = vs(24'h079035);       // STREET
		7'd24: kode = vs(24'h343343);       // ROOFTOP
		7'd25: kode = vs(24'h880220);       // KAHN'S TOWER
		7'd26: kode = vs(24'h077022);       // THE BRIDGE
		7'd27: kode = vs(24'h123901);       // SOUL CHAMBER
		7'd28: kode = vs(24'h091190);       // BELL TOWER
		7'd29: kode = vs(24'h600040);       // KOMBAT TEMPLE
		7'd30: kode = vs(24'h666333);       // THE GRAVEYARD
		7'd31: kode = vs(24'h820028);       // THE PIT 3
		7'd32: kode = vs(24'h002003);       // RIVER KOMBAT
		7'd33: kode = vs(24'h666444);       // SCORPION'S LAIR
		7'd34: kode = vs(24'h004700);       // KAHN'S KAVE
		7'd35: kode = vs(24'h330033);       // JADE'S DESERT
		7'd36: kode = vs(24'h933933);       // SCISLAC BUSOREZ
		7'd37: kode = vs(24'h050050);       // NOOB SAIBOT DORFEN
		// messages (41-46 UMK3 only)
		7'd38: kode = vs(24'h987666);       // HOLD FLIPPERS DURING CASINO RUN
		7'd39: kode = vs(24'h282282);       // NO FEAR = EB BUTTON, SKYDIVE, MAX COUNTDOWN
		7'd40: kode = vs(24'h123926);       // THERE IS NO KNOWLEDGE THAT IS NOT POWER
		7'd41: kode = vs(24'h999999);       // REVISION 1.x
		7'd42: kode = is_te ? vs(24'h101000) : vs(24'h550550);   // SEE THE MORTAL KOMBAT LIVE TOUR !!
		7'd43: kode = is_te ? vs(24'h000101) : vs(24'h717313);   // RAIN CAN BE FOUND IN THE GRAVEYARD
		7'd44: kode = vs(24'h448844);       // DON'T JUMP AT ME - MXV
		7'd45: kode = is_te ? vs(24'h100001) : vs(24'h122221);   // SKUNKY !! - E.F.
		7'd46: kode = vs(24'h004400);       // WHATCHA GUN DO ? - E.B.
		// Ultimate Kombat Kodes (47-49 UMK3 and UMK3 Plus, 50 MK3: status bit 73);
		// Plus has three of its own in the same three slots (the ROM tables at
		// the same addresses hold them: tools/kombat_kodes.py)
		7'd47: kode = is_plus ? ukk(40'h78737_87465) : ukk(40'h22264_22264); // Mileena | Plus: Chameleon
		7'd48: kode = is_plus ? ukk(40'h53555_04552) : ukk(40'h12344_44321); // Ermac | Plus: Super Sub-Zero
		7'd49: kode = is_plus ? ukk(40'h82796_67984) : ukk(40'h81835_81835); // Classic Sub-Zero | Plus: Triborg
		7'd50: kode = ukk(40'h10902_22234); // Smoke (MK3)
		// UMK3 Plus's own VS screen kodes: its ROM table's entries 48-62 (handlers
		// from FFE53D80; entry 63, 00CCCC, JUST FOR TONY, has digits above 9 and
		// cannot be entered), in the order of the OSD's Plus VS Kodes page
		7'd51: kode = is_plus ? vs(24'h123123) : 41'd0;   // LIFE BARS LIKE A BOSS!
		7'd52: kode = is_plus ? vs(24'h123100) : 41'd0;   // P1 LIFE BAR LIKE A BOSS!
		7'd53: kode = is_plus ? vs(24'h100123) : 41'd0;   // P2 LIFE BAR LIKE A BOSS!
		7'd54: kode = is_plus ? vs(24'h220022) : 41'd0;   // KOMBAT ZONE: SUSWERD HET II
		7'd55: kode = is_plus ? vs(24'h033330) : 41'd0;   // KOMBAT ZONE: HIDDEN PORTAL
		7'd56: kode = is_plus ? vs(24'h777777) : 41'd0;   // RUNNING DISABLED
		7'd57: kode = is_plus ? vs(24'h123321) : 41'd0;   // (scrambled) BLOCKJABS DISABLED
		7'd58: kode = is_plus ? vs(24'h222888) : 41'd0;   // KOMBAT ZONE: THE BANK
		7'd59: kode = is_plus ? vs(24'h121212) : 41'd0;   // SUPER UPPERCUTS!
		7'd60: kode = is_plus ? vs(24'h212121) : 41'd0;   // SUPER FAST UPPERCUTS!!
		7'd61: kode = is_plus ? vs(24'h414259) : 41'd0;   // KOLORFUL KOMBAT
		7'd62: kode = is_plus ? vs(24'h021483) : 41'd0;   // BLOODY KOMBAT
		7'd63: kode = is_plus ? vs(24'h061291) : 41'd0;   // BLOODY KOLORFUL KOMBAT
		7'd64: kode = is_plus ? vs(24'h696969) : 41'd0;   // DOGE KOMBAT
		7'd65: kode = is_plus ? vs(24'h072179) : 41'd0;   // KRITICAL KOMBAT
		// and, in Plus, UMK3's second Randper Kombat kode (table entry 22): Plus's
		// 460-460 is "RANDPER KOMBAT (INCL NOOB AND RAIN)", this one the original
		7'd66: kode = is_plus ? vs(24'h444444) : 41'd0;   // RANDPER KOMBAT (without Noob and Rain)
		default: kode = 41'd0;
	endcase
endfunction

// the button of each digit, digit 0 in the low 16 bits (MAME's midwunit.cpp
// MK3 ports: IN0 P1 HP 0010 BL 0020 HK 0040, P2 HP 1000 BL 2000 HK 4000;
// IN1 P1 LP 0001 LK 0002, P2 LP 0010 LK 0020)
//                              9        8        7        6        5        4        3        2        1        0
localparam [159:0] VS_IN0  = {16'h0000,16'h0000,16'h0000,16'h0000,16'h0000,16'h2000,16'h0000,16'h0000,16'h0020,16'h0000};
localparam [159:0] VS_IN1  = {16'h0000,16'h0000,16'h0000,16'h0000,16'h0020,16'h0000,16'h0010,16'h0002,16'h0000,16'h0001};
localparam [159:0] UKK_IN0 = {16'h4000,16'h0000,16'h2000,16'h0000,16'h1000,16'h0040,16'h0000,16'h0020,16'h0000,16'h0010};
localparam [159:0] UKK_IN1 = {16'h0000,16'h0020,16'h0000,16'h0010,16'h0000,16'h0000,16'h0002,16'h0000,16'h0001,16'h0000};

// the buttons pressed in round r: {IN1, IN0}
function automatic [31:0] round_mask(input [40:0] k, input [3:0] r);
	reg [15:0] m0, m1;
	reg  [3:0] d;
	integer i;
	begin
		m0 = 16'h0000;
		m1 = 16'h0000;
		for (i = 0; i < 10; i = i + 1) begin
			d = k[39 - 4 * i -: 4];
			if (r != 4'd0 && d >= r) begin
				m0 = m0 | (k[40] ? UKK_IN0[16 * i +: 16] : VS_IN0[16 * i +: 16]);
				m1 = m1 | (k[40] ? UKK_IN1[16 * i +: 16] : VS_IN1[16 * i +: 16]);
			end
		end
		round_mask = {m1, m0};
	end
endfunction

localparam [15:0] ST_VS  = 16'h0009;   // the game's state: VS screen of a two-player fight
localparam [15:0] ST_UKK = 16'h0013;   // Ultimate Kombat Kode screen
localparam  [9:0] FIRST    = 10'd24;   // frames after the state write: the first press
localparam  [9:0] VS_LAST  = 10'd120;  // the last start that fits the VS screen
localparam  [9:0] UKK_LAST = 10'd400;  // and the game over screen
localparam  [2:0] HOLD = 3'd4, GAP = 3'd4;

reg  [40:0] k;                 // the kode
reg         armed;             // waiting for its screen
reg         run;               // entering it
reg   [3:0] rnd;               // round
reg         gap_phase;         // released between rounds
reg   [2:0] left;              // frames left in this phase
reg  [15:0] gstate;            // the game's state variable as last written
reg   [9:0] since;             // running frames since that write (saturates)

wire [40:0] sel_kode  = kode(sel_idx, plus, te);
wire [31:0] next_mask = round_mask(k, rnd + 4'd1);
wire        window    = (gstate == (k[40] ? ST_UKK : ST_VS)) && (since >= FIRST) &&
                        (since <= (k[40] ? UKK_LAST : VS_LAST));

assign busy = armed | run;

always @(posedge clk) begin
	info_req <= 1'b0;

	if (reset) begin
		armed  <= 1'b0;
		run    <= 1'b0;
		press0 <= 16'h0000;
		press1 <= 16'h0000;
		gstate <= 16'h0000;
		since  <= 10'd0;
	end
	else begin
		if (state_wr) begin
			gstate <= state_val;
			since  <= 10'd0;
		end
		else if (frame && since != 10'h3FF)
			since <= since + 10'd1;

		if (clr) begin
			// drop a waiting or running kode: the buttons go at once
			armed    <= 1'b0;
			run      <= 1'b0;
			press0   <= 16'h0000;
			press1   <= 16'h0000;
			info     <= (armed | run) ? 8'd15 : 8'd16;
			info_req <= 1'b1;
		end
		else if (sel && !run && sel_kode[40] && noukk) begin
			// Build 98: an Ultimate Kombat Kode in a game that never shows
			// their screen (the HBMAME hacks Juggernauts, Tournament Edition
			// and WaveNet): nothing is set, one still waiting stays
			info     <= 8'd17;
			info_req <= 1'b1;
		end
		else if (sel && !run && sel_kode != 41'd0) begin
			// a new pick replaces one still waiting
			k        <= sel_kode;
			armed    <= 1'b1;
			info     <= sel_kode[40] ? 8'd2 : 8'd1;
			info_req <= 1'b1;
		end
		else if (frame && armed && window) begin
			armed            <= 1'b0;
			run              <= 1'b1;
			rnd              <= 4'd1;
			gap_phase        <= 1'b0;
			left             <= HOLD;
			{press1, press0} <= round_mask(k, 4'd1);
		end
		else if (frame && run) begin
			if (left > 3'd1)
				left <= left - 3'd1;
			else if (!gap_phase) begin
				press0    <= 16'h0000;
				press1    <= 16'h0000;
				gap_phase <= 1'b1;
				left      <= GAP;
			end
			else if (next_mask == 32'd0) begin
				run      <= 1'b0;
				info     <= 8'd3;
				info_req <= 1'b1;
			end
			else begin
				rnd              <= rnd + 4'd1;
				gap_phase        <= 1'b0;
				left             <= HOLD;
				{press1, press0} <= next_mask;
			end
		end
	end
end

endmodule
