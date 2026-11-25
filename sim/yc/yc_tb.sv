//============================================================================
//  yc_tb.sv - the core's analog video path into the framework's Y/C encoder
//
//  Copyright (C) 2026 Gm0rk. Distributed under GNU GPL v3 or later.
//
//  Wires what Arcade-Midway-Wolf-Unit.sv wires between the board's video and
//  the pins, and what sys/sys_top.v does with it for vga_mode=svideo:
//
//    board video -> wunit_crt (centred sync, CRT Adjust) -+
//                -> arcade_video (framework, native path) -+-> mux (crt_on)
//                -> csync (framework) -> yc_out (framework) -> Y, C, syncs, DE
//
//  The framework modules are the ones in sys/, unchanged. The OSD and the
//  scanline stage between the core and yc_out are pass-through here (Scandoubler
//  Fx "None", OSD closed).
//============================================================================

module yc_tb
(
	input         clk,             // 96 MHz
	input         ce_pix,          // 8 MHz dot enable

	// OSD settings (as the core wires them)
	input         crt_en,
	input   [4:0] hsize_osd,
	input   [6:0] hpos_osd,
	input   [4:0] vshift_osd,
	input   [3:0] vsize_osd,
	input         vsize_mode,
	input         vt57,
	input   [9:0] nat_lines,
	input   [2:0] fx,              // Scandoubler Fx (status[5:3])

	// board video
	input   [7:0] r_in,
	input   [7:0] g_in,
	input   [7:0] b_in,
	input         hs_in,
	input         vs_in,
	input         hb_in,
	input         vb_in,

	// what Main_MiSTer writes (cmd 0x41)
	input  [39:0] phase_inc,
	input  [16:0] burst_range,
	input         pal_en,
	input         cvbs,

	// the Y/C encoder's outputs (dout = {C, Y, 8'd0})
	output  [7:0] c_o,
	output  [7:0] y_o,
	output        yc_hs,
	output        yc_vs,
	output        yc_cs,
	output        yc_de,

	// the RGB analog stream that feeds it (what vga_mode=rgb sends)
	output  [7:0] rgb_r,
	output  [7:0] rgb_g,
	output  [7:0] rgb_b,
	output        rgb_hs,
	output        rgb_vs,
	output        rgb_de,

	output        vt_frame,
	output        crt_on_o
);

wire       c_hs, c_vs;
wire       crt_on, rd_ce, de_osd;
wire [7:0] str_r, str_g, str_b;
wire       str_hs, str_vs;

wire scandoubler = (fx != 3'd0);

wunit_crt wunit_crt
(
	.clk         (clk),
	.ce_pix      (ce_pix),

	.crt_en      (crt_en),
	.scandoubler (scandoubler),
	.hsize_osd   (hsize_osd),
	.hpos_osd    (hpos_osd),
	.vshift_osd  (vshift_osd),
	.vsize_osd   (vsize_osd),
	.vsize_mode  (vsize_mode),
	.vt57        (vt57),
	.nat_lines   (nat_lines),

	.r_in        (r_in),
	.g_in        (g_in),
	.b_in        (b_in),
	.hs_in       (hs_in),
	.vs_in       (vs_in),
	.hb_in       (hb_in),
	.vb_in       (vb_in),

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

wire [7:0] mix_r, mix_g, mix_b;
wire       mix_hs, mix_vs, mix_de, mix_ce;
wire [1:0] mix_sl;

wire [21:0] gamma_bus;
assign gamma_bus[20:0] = 21'd0;      // gamma curve off

arcade_video #(.WIDTH(512), .DW(24), .GAMMA(1)) arcade_video
(
	.clk_video          (clk),
	.ce_pix             (ce_pix),

	.RGB_in             ({r_in, g_in, b_in}),
	.HBlank             (hb_in),
	.VBlank             (vb_in),
	.HSync              (c_hs),
	.VSync              (c_vs),

	.CLK_VIDEO          (),
	.CE_PIXEL           (mix_ce),
	.VGA_R              (mix_r),
	.VGA_G              (mix_g),
	.VGA_B              (mix_b),
	.VGA_HS             (mix_hs),
	.VGA_VS             (mix_vs),
	.VGA_DE             (mix_de),
	.VGA_SL             (mix_sl),

	.fx                 (fx),
	.forced_scandoubler (1'b0),
	.gamma_bus          (gamma_bus)
);

// the core's output muxes; video_freak's DE is the input DE with no crop
wire [7:0] VGA_R  = crt_on ? str_r  : mix_r;
wire [7:0] VGA_G  = crt_on ? str_g  : mix_g;
wire [7:0] VGA_B  = crt_on ? str_b  : mix_b;
wire       VGA_HS = crt_on ? str_hs : mix_hs;
wire       VGA_VS = crt_on ? str_vs : mix_vs;
wire       VGA_DE = crt_on ? de_osd : mix_de;

assign rgb_r = VGA_R;  assign rgb_g = VGA_G;  assign rgb_b = VGA_B;
assign rgb_hs = VGA_HS; assign rgb_vs = VGA_VS; assign rgb_de = VGA_DE;
assign crt_on_o = crt_on;

// sys_top: composite sync from HS/VS, then the encoder on clk_vid
wire cs;
csync csync_vga(clk, VGA_HS, VGA_VS, cs);

wire [23:0] yc_data;
yc_out yc_out
(
	.clk              (clk),
	.PAL_EN           (pal_en),
	.CVBS             (cvbs),
	.PHASE_INC        (phase_inc),
	.COLORBURST_RANGE (burst_range),
	.hsync            (VGA_HS),
	.vsync            (VGA_VS),
	.csync            (cs),
	.de               (VGA_DE),
	.dout             (yc_data),
	.din              ({VGA_R, VGA_G, VGA_B}),
	.hsync_o          (yc_hs),
	.vsync_o          (yc_vs),
	.csync_o          (yc_cs),
	.de_o             (yc_de)
);

assign c_o = yc_data[23:16];
assign y_o = yc_data[15:8];

endmodule
