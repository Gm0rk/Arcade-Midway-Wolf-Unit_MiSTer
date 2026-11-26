//============================================================================
//  Cheat engine for the Wolf Unit board
//
//  The Y Unit core's engine (yunit_cheat.sv), for this board's memory map:
//  main RAM is 512 KB (word addresses 0x100000-0x13FFFF) in SDRAM behind a
//  cache, so a one-shot write is done by the board's bus state machine (the
//  engine asks for it, the board reads the word, merges it and writes it back).
//
//  The MRA's <cheats size="8" max="16"> section holds one hex string per
//  cheat, one or more 8-byte units each. Main_MiSTer sends the units of every
//  enabled cheat in one transfer (ioctl index 255) each time a cheat is
//  switched in the Cheats menu: the whole table is replaced. A unit is four
//  16-bit words (the bytes of each word low byte first, as in the MRA):
//
//    word 0   word address [15:0]   (CPU bit address >> 4)
//    word 1   bit 15: poke (one-shot write); bits 11:0: word address [27:16]
//    word 2   data
//    word 3   mask: the bits of the word the cheat controls
//
//  Reads. While a cheat is on, every CPU read of its word returns
//  (game word & ~mask) | (data & mask), so a cheat can change one byte or a
//  few bits and leave the rest of the word to the game. Entries on main RAM
//  (0x100000-0x13FFFF) act on any read. Entries on the program ROM
//  (0xFF80000 up) act on instruction fetches only (the CPU's PC is the word
//  read or up to two words before it, for immediates), so the games' ROM
//  checksums, which read the ROM as data, still see the ROM unchanged. Units
//  that hit the same word are ORed; cheats should not overlap.
//
//  Pokes. A unit with the poke flag writes (word & ~mask) | data to main RAM
//  once, when it first appears in a transfer. Main_MiSTer re-sends all
//  enabled cheats whenever any cheat is toggled, so the unit is compared with
//  the pokes of the previous transfer and only a new one fires. The poke is
//  held in pk_wa / pk_mask / pk_data with pk_req up until the board has
//  written it and pulses pk_done; the board takes it in a bus cycle in which
//  the CPU has nothing to do.
//
//  Capacity: N read units and NP pokes; more are dropped and `ovf` is set.
//  A unit outside main RAM and the program ROM is ignored. A new ROM download
//  (`clr`) forgets everything. `en` low (a test menu is selected) switches
//  reads and pokes off without losing the table.
//
//  Attract units. Two more ROM units, outside the table, come from the MRA's
//  configuration (the board's `at_a0` / `at_w0`, `at_a1` / `at_w1`: the word
//  in the program ROM and the word it becomes) and work while `at_en` is high
//  (OSD: Sound Options, Attract Sound Always On). They are the same kind
//  of unit as a ROM unit of a cheat, instruction fetches only (see
//  tools/attract_sound.py). A unit whose word is 0 is not used.
//
//  Level sites. Up to four more come from the MRA's configuration too (the
//  board's `dif_a`: the index in the program ROM of the first word of a CALLA
//  of the game's adjustment reader that reads the difficulty adjustment;
//  tools/ai_level.py sites()) and work while `dif_en` is high (OSD: Fixed AI
//  Difficulty). On an instruction fetch of the three words of the CALLA they
//  return MOVI dif_val,A0 and a NOP instead (09C0, the level, 0300), so the
//  game gets the chosen level where it asks for its adjustment and goes on:
//  the reader returns its answer in A0 and nothing else, and the program
//  ROM as the checksums read it is unchanged. A site whose index is 0 is
//  not used.
//
//  The stage site (Build 87). One more site from the MRA's configuration (the
//  board's `st_a`, `st_kind`, `st_reg`: MK3 / UMK3 config bytes 28-31;
//  tools/stage_random.py) works while `st_en` is high (OSD Extras, Stage
//  Order: Random). It is the instruction that gives the game the stage of the
//  next fight, and on its instruction fetch the engine gives a random stage
//  instead: kind 0, MK3's per-fight read MOVE @stage,Rd (3 words)
//  becomes MOVI stage,Rd / NOP; kind 1, UMK3's one-word load from its stage
//  turn, MOVE *A0,Rd, becomes MOVK stage,Rd (CLR Rd for stage 0). The game
//  still does the rest: it stores the stage, and the special fighters (the
//  bosses, Noob Saibot, Smoke and the hidden characters, as the game has
//  them) still get their own. The stage is one of the family's fighting
//  stages (UMK3: 16, MK3: 13, st_umk3; tools/stage_random.py STAGES), from
//  a free-running LFSR when the fetch of the site's
//  first word begins, never the stage it gave last; it holds for the
//  site's other words.
//============================================================================

module wunit_cheat #(parameter N = 16, parameter NP = 4)
(
	input             clk,
	input             reset,          // board reset: no pokes
	input             clr,            // ROM download: forget the table
	input             en,

	// transfer (ioctl index 255, 16-bit words)
	input             dl,
	input             dl_wr,
	input      [25:0] dl_wi,          // word index = ioctl_addr[26:1]
	input      [15:0] dl_data,

	// read side: registered bus word address and the instruction-fetch flag
	input      [27:0] wa,
	input             fetch,
	input             at_en,          // the attract units work
	input      [18:0] at_a0,          // their words in the program ROM
	input      [15:0] at_w0,          // and what the words become
	input      [18:0] at_a1,
	input      [15:0] at_w1,
	input             dif_en,         // the level sites work
	input       [3:0] dif_val,        // the level the game gets
	input      [75:0] dif_a,          // four sites: the index of their CALLA in the program ROM, 19 bits each
	input             st_en,          // the stage site works (OSD Stage Order: Random)
	input             st_umk3,        // its stages: UMK3's 16, else MK3's 13
	input      [18:0] st_a,           // the site: the index of its first word in the program ROM (0: none)
	input             st_kind,        // 0: MOVE @stage,Rd (3 words) -> MOVI stage,Rd / NOP; 1: a one-word load -> MOVK stage,Rd / CLR Rd
	input       [4:0] st_reg,         // Rd: {file, register}
	output reg [15:0] ch_mask,
	output reg [15:0] ch_data,

	// poke side
	output            pk_req,         // a poke is waiting
	output reg [17:0] pk_wa,          // its word within the 512 KB of main RAM
	output reg [15:0] pk_mask,
	output reg [15:0] pk_data,        // already ANDed with the mask
	input             pk_done,        // the board wrote it (one clock)

	output reg        ovf,            // a transfer had more units than the table holds
	output reg  [5:0] units           // units held (reads + pokes)
);

//----------------------------------------------------------------------------
// Tables
//----------------------------------------------------------------------------

reg  [18:0] e_addr [0:N-1];           // word within the ROM or the RAM
reg  [15:0] e_data [0:N-1];
reg  [15:0] e_mask [0:N-1];
reg [N-1:0] e_valid;
reg [N-1:0] e_rom;
reg [N-1:0] e_hit;

reg  [17:0] p_addr [0:NP-1];
reg  [15:0] p_data [0:NP-1];
reg  [15:0] p_mask [0:NP-1];
reg [NP-1:0] p_valid;
// the pokes of the previous transfer (to tell a new poke from a re-sent one)
reg  [17:0] q_addr [0:NP-1];
reg  [15:0] q_data [0:NP-1];
reg  [15:0] q_mask [0:NP-1];
reg [NP-1:0] q_valid;
reg [NP-1:0] p_pend;

//----------------------------------------------------------------------------
// Transfer
//----------------------------------------------------------------------------

reg         dl_d;
reg  [15:0] s0, s1, s2;
reg   [5:0] ne;                      // read units taken in this transfer
reg   [3:0] np;                      // pokes taken
reg         cmp_go;
reg  [NP*NP-1:0] same;               // new poke j equals old poke i

wire [1:0]  w = dl_wi[1:0];
wire [27:0] u_addr = {s1[11:0], s0};
wire [15:0] u_mask = dl_data;
wire [15:0] u_data = s2 & dl_data;
wire        u_poke = s1[15];
wire        u_rom  = (u_addr[27:19] == 9'h1FF);
wire        u_ram  = (u_addr[27:18] == 10'h004);

reg         pk_busy;                 // the poke at pj is out to the board
reg   [1:0] pj;

integer i, j;
always @(posedge clk) begin
	dl_d   <= dl;
	cmp_go <= 1'b0;

	if (clr) begin
		e_valid <= {N{1'b0}};
		p_valid <= {NP{1'b0}};
		q_valid <= {NP{1'b0}};
		p_pend  <= {NP{1'b0}};
		ne      <= 6'd0;
		np      <= 4'd0;
		ovf     <= 1'b0;
	end
	else begin
		// a new transfer replaces the table
		if (dl && !dl_d) begin
			e_valid <= {N{1'b0}};
			q_valid <= p_valid;
			for (i = 0; i < NP; i = i + 1) begin
				q_addr[i] <= p_addr[i];
				q_data[i] <= p_data[i];
				q_mask[i] <= p_mask[i];
			end
			p_valid <= {NP{1'b0}};
			p_pend  <= {NP{1'b0}};
			ne      <= 6'd0;
			np      <= 4'd0;
			ovf     <= 1'b0;
		end

		if (dl && dl_wr) begin
			case (w)
				2'd0: s0 <= dl_data;
				2'd1: s1 <= dl_data;
				2'd2: s2 <= dl_data;
				default: begin
					// fourth word: the unit is complete
					if (u_poke) begin
						if (u_ram) begin
							if (np < NP) begin
								p_addr[np[1:0]]  <= u_addr[17:0];
								p_data[np[1:0]]  <= u_data;
								p_mask[np[1:0]]  <= u_mask;
								p_valid[np[1:0]] <= 1'b1;
								np <= np + 4'd1;
							end
							else ovf <= 1'b1;
						end
					end
					else if (u_rom || u_ram) begin
						if (ne < N) begin
							e_addr[ne[3:0]]  <= u_addr[18:0];
							e_data[ne[3:0]]  <= u_data;
							e_mask[ne[3:0]]  <= u_mask;
							e_rom[ne[3:0]]   <= u_rom;
							e_valid[ne[3:0]] <= 1'b1;
							ne <= ne + 6'd1;
						end
						else ovf <= 1'b1;
					end
				end
			endcase
		end

		// end of the transfer: which pokes are new
		if (!dl && dl_d) begin
			for (j = 0; j < NP; j = j + 1)
				for (i = 0; i < NP; i = i + 1)
					same[j*NP + i] <= q_valid[i] && p_valid[j] &&
					                  q_addr[i] == p_addr[j] && q_data[i] == p_data[j] &&
					                  q_mask[i] == p_mask[j];
			cmp_go <= 1'b1;
		end
		if (cmp_go) begin
			for (j = 0; j < NP; j = j + 1)
				p_pend[j] <= p_valid[j] && !(|same[j*NP +: NP]);
		end

		// poke done
		if (pk_done) begin
			p_pend[pj] <= 1'b0;
		end
	end

	units <= ne[5:0] + {2'b00, np};
end

// The poke in hand: picked when the board is not busy with one, copied out so
// that a transfer arriving meanwhile cannot change it under the board.
wire       pend_any   = |p_pend;
wire [1:0] pend_first = p_pend[0] ? 2'd0 : p_pend[1] ? 2'd1 : p_pend[2] ? 2'd2 : 2'd3;

assign pk_req = pk_busy && en && !reset;

always @(posedge clk) begin
	if (clr)
		pk_busy <= 1'b0;
	else if (pk_done)
		pk_busy <= 1'b0;
	else if (!pk_busy && pend_any && !cmp_go) begin
		pj      <= pend_first;
		pk_wa   <= p_addr[pend_first];
		pk_mask <= p_mask[pend_first];
		pk_data <= p_data[pend_first];
		pk_busy <= 1'b1;
	end
end

//----------------------------------------------------------------------------
// Read side: the match is registered from the bus address (as the board's
// program ROM patches are) and the combine follows it
//----------------------------------------------------------------------------

wire wa_rom = (wa[27:19] == 9'h1FF);
wire wa_ram = (wa[27:18] == 10'h004);

integer k;
always @(posedge clk) begin
	for (k = 0; k < N; k = k + 1)
		e_hit[k] <= en && e_valid[k] && (wa[18:0] == e_addr[k]) &&
		            (e_rom[k] ? (wa_rom && fetch) : wa_ram);
end

// the attract units: an instruction fetch of their word
reg [1:0] at_hit;
always @(posedge clk) begin
	at_hit[0] <= en && at_en && (at_w0 != 16'h0000) && wa_rom && fetch && (wa[18:0] == at_a0);
	at_hit[1] <= en && at_en && (at_w1 != 16'h0000) && wa_rom && fetch && (wa[18:0] == at_a1);
end

// the level sites: an instruction fetch of one of the three words of the CALLA
reg  [3:0] dif_h0, dif_h1, dif_h2;
reg [18:0] dif_n1 [0:3];
reg [18:0] dif_n2 [0:3];
integer l;
always @(posedge clk) begin
	for (l = 0; l < 4; l = l + 1) begin
		dif_n1[l] <= dif_a[19 * l +: 19] + 19'd1;
		dif_n2[l] <= dif_a[19 * l +: 19] + 19'd2;
		dif_h0[l] <= en && dif_en && (dif_a[19 * l +: 19] != 19'd0) && wa_rom && fetch && (wa[18:0] == dif_a[19 * l +: 19]);
		dif_h1[l] <= en && dif_en && (dif_a[19 * l +: 19] != 19'd0) && wa_rom && fetch && (wa[18:0] == dif_n1[l]);
		dif_h2[l] <= en && dif_en && (dif_a[19 * l +: 19] != 19'd0) && wa_rom && fetch && (wa[18:0] == dif_n2[l]);
	end
end

// the stage site: a stage at the start of each fetch of its first word, the
// same one for its other words
reg  [15:0] st_lfsr = 16'hACE1;
reg   [7:0] st_last = 8'hFF;              // the stage given last (FF: none yet)
reg   [7:0] st_cur  = 8'h00;
reg         st_m0_d;
reg         st_h0, st_h1, st_h2;
reg  [18:0] st_n1, st_n2;

function [7:0] st_list(input umk3, input [3:0] si);
	if (umk3)
		case (si)
			4'd0:  st_list = 8'h00;   4'd1:  st_list = 8'h01;   4'd2:  st_list = 8'h03;   4'd3:  st_list = 8'h04;
			4'd4:  st_list = 8'h05;   4'd5:  st_list = 8'h06;   4'd6:  st_list = 8'h07;   4'd7:  st_list = 8'h08;
			4'd8:  st_list = 8'h09;   4'd9:  st_list = 8'h0A;   4'd10: st_list = 8'h0B;   4'd11: st_list = 8'h0C;
			4'd12: st_list = 8'h0D;   4'd13: st_list = 8'h0E;   4'd14: st_list = 8'h10;   default: st_list = 8'h18;
		endcase
	else
		st_list = (si < 4'd12) ? {4'd0, si} : 8'h12;            // 0-B, then 12h (13 stages)
endfunction

wire  [4:0] st_cnt  = st_umk3 ? 5'd16 : 5'd13;
wire [12:0] st_prod = st_lfsr[7:0] * st_cnt;                 // the index: (r * n) / 256, 0 to n-1
wire  [3:0] st_i    = st_prod[11:8];
wire  [3:0] st_j    = ({1'b0, st_i} == st_cnt - 5'd1) ? 4'd0 : st_i + 4'd1;
wire  [7:0] st_pick = (st_list(st_umk3, st_i) == st_last) ? st_list(st_umk3, st_j) : st_list(st_umk3, st_i);
wire        st_on   = en && st_en && (st_a != 19'd0) && wa_rom && fetch;
wire        st_m0   = st_on && (wa[18:0] == st_a);

always @(posedge clk) begin
	st_lfsr <= {st_lfsr[0], st_lfsr[15:1]} ^ (st_lfsr[0] ? 16'hB400 : 16'h0000);
	st_n1   <= st_a + 19'd1;
	st_n2   <= st_a + 19'd2;
	st_m0_d <= st_m0;
	if (st_m0 && !st_m0_d) begin
		st_cur  <= st_pick;
		st_last <= st_pick;
	end
	st_h0 <= st_m0;
	st_h1 <= st_on && !st_kind && (wa[18:0] == st_n1);
	st_h2 <= st_on && !st_kind && (wa[18:0] == st_n2);
end

wire [15:0] st_w0 = !st_kind      ? (16'h09C0 | {11'd0, st_reg}) :                        // MOVI IW,Rd
                    st_cur == 8'd0 ? (16'h5600 | {7'd0, st_reg[3:0], st_reg}) :           // CLR Rd (XOR Rd,Rd)
                                     (16'h1800 | {6'd0, st_cur[4:0], st_reg});            // MOVK stage,Rd

integer m;
always @(*) begin
	ch_mask = 16'h0000;
	ch_data = 16'h0000;
	for (m = 0; m < N; m = m + 1)
		if (e_hit[m]) begin
			ch_mask = ch_mask | e_mask[m];
			ch_data = ch_data | e_data[m];
		end
	if (at_hit[0]) begin
		ch_mask = 16'hFFFF;
		ch_data = at_w0;
	end
	if (at_hit[1]) begin
		ch_mask = 16'hFFFF;
		ch_data = at_w1;
	end
	if (|dif_h0) begin
		ch_mask = 16'hFFFF;
		ch_data = 16'h09C0;                 // MOVI IW,A0
	end
	if (|dif_h1) begin
		ch_mask = 16'hFFFF;
		ch_data = {12'd0, dif_val};         // ... the level
	end
	if (|dif_h2) begin
		ch_mask = 16'hFFFF;
		ch_data = 16'h0300;                 // NOP
	end
	if (st_h0) begin
		ch_mask = 16'hFFFF;
		ch_data = st_w0;
	end
	if (st_h1) begin
		ch_mask = 16'hFFFF;
		ch_data = {8'd0, st_cur};           // ... the stage
	end
	if (st_h2) begin
		ch_mask = 16'hFFFF;
		ch_data = 16'h0300;                 // NOP
	end
end

endmodule
