// ============================================================================
//  wunit_mlnav.sv - which fighter the Move List window shows (MK3, UMK3,
//  Mortal Kombat Trilogy)
//
//  With the window up (OSD "Move List" On) the game is paused and the
//  controllers' left and right (either player's) step through the fighters
//  in the OSD's alphabetical order: right to the next, left to the one
//  before, round the ends. A press steps once; held, it steps again after
//  FIRST ticks and then every REPEAT ticks (a tick is 2**PRE clk cycles:
//  10.9 ms at the core's 96 MHz).
//
//  idx is 0 .. count-1, the same order as the OSD's Character option, so the
//  window's page is its first page + idx. It keeps its value while the
//  window is down (the window comes back on the fighter it was left at).
//  Build 110: 6 bits (Mortal Kombat Trilogy's list has 35 pages).
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
// ============================================================================

module wunit_mlnav
#(
	parameter       PRE    = 20,        // a tick is 2**PRE clocks
	parameter [6:0] FIRST  = 7'd40,     // ticks from the press to the first repeat
	parameter [6:0] REPEAT = 7'd10      // ticks between repeats
)
(
	input            clk,
	input            active,            // the window is up
	input      [5:0] count,             // fighters in the list (15, 23, 25 or 35)
	input            left,
	input            right,
	output reg [5:0] idx = 6'd0
);

reg  [PRE-1:0] pre  = {PRE{1'b0}};
reg      [1:0] last = 2'd0;             // the direction seen at the last clock: 1 right, 2 left
reg      [6:0] wait_n = 7'd0;           // ticks to the next step

wire [1:0] dir  = (right & ~left) ? 2'd1 : (left & ~right) ? 2'd2 : 2'd0;
wire       tick = &pre;

wire [5:0] next = (idx + 6'd1 >= count) ? 6'd0 : idx + 6'd1;
wire [5:0] prev = (idx == 6'd0) ? count - 6'd1 : idx - 6'd1;

always @(posedge clk) begin
	pre <= pre + 1'b1;

	if (idx >= count) begin
		idx  <= 6'd0;                   // another game's list: start over
		last <= 2'd0;
	end
	else if (!active || dir == 2'd0) begin
		last <= 2'd0;
	end
	else if (dir != last) begin
		// a new press (or the other way): step now, repeat after FIRST
		last   <= dir;
		wait_n <= FIRST;
		idx    <= (dir == 2'd1) ? next : prev;
	end
	else if (tick) begin
		if (wait_n <= 7'd1) begin
			wait_n <= REPEAT;
			idx    <= (dir == 2'd1) ? next : prev;
		end
		else
			wait_n <= wait_n - 7'd1;
	end
end

endmodule
