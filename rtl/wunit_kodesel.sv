// ============================================================================
//  wunit_kodesel.sv - which Kombat Kode the OSD picked
//
//  The OSD's Kombat Kodes lines are triggers on status bits; the top level
//  gives this module the status word and it turns the rising edge of one of
//  those bits into the player's kode number (rtl/wunit_kodes.sv): `sel` for one
//  clock, `idx` the number. The bits, in the player's order (tools/kombat_kodes.py
//  KODE_BITS and PLUS_BITS check them against the OSD page):
//
//    kodes 0-50   status 18-56, 103-108, 11, 64-67, then 73 (MK3's Smoke kode:
//                 on UMK3 Plus that bit is a VS kode's, so 73 counts as kode 50
//                 on the other sets only)
//    kodes 51-66  UMK3 Plus's VS kodes: 15, 109-112, 119-126, 93, 17, 73. Most
//                 of those bits are DIP options (119-126) or the Scorpion fix
//                 (17) on the other sets, so they count on a Plus set only
//
//  When two bits rise on the same clock the lower kode wins.
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
// ============================================================================

module wunit_kodesel
(
	input             clk,
	input     [127:0] status,
	input             plus,          // UMK3 Plus set
	output reg        sel,           // one clock: a kode was picked
	output reg  [6:0] idx            // which: the player's number (0-66)
);

wire [50:0] stock = {status[73] & ~plus, status[67:64], status[11], status[108:103], status[56:18]};
wire [15:0] vs    = {status[73], status[17], status[93], status[126:119], status[112:109], status[15]} & {16{plus}};
wire [66:0] bits  = {vs, stock};

reg  [66:0] bits_d;

integer i;
always @(posedge clk) begin
	bits_d <= bits;
	sel    <= 1'b0;
	for (i = 66; i >= 0; i = i - 1)
		if (bits[i] & ~bits_d[i]) begin
			sel <= 1'b1;
			idx <= i[6:0];
		end
end

endmodule
