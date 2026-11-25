// Stands in for sys/gamma_corr.sv, which Verilator cannot build (blocking and
// non-blocking assignments to one variable). The gamma curve is off in this
// testbench (gamma_en = 0), where the module passes the picture straight through.
module gamma_corr
(
	input             clk_sys,
	input             clk_vid,
	input             ce_pix,
	input             gamma_en,
	input             gamma_wr,
	input       [9:0] gamma_wr_addr,
	input       [7:0] gamma_value,
	input             HSync,
	input             VSync,
	input             HBlank,
	input             VBlank,
	input      [23:0] RGB_in,
	output reg        HSync_out,
	output reg        VSync_out,
	output reg        HBlank_out,
	output reg        VBlank_out,
	output reg [23:0] RGB_out
);
always @(posedge clk_vid) if (ce_pix) begin
	HSync_out <= HSync; VSync_out <= VSync; HBlank_out <= HBlank; VBlank_out <= VBlank;
	RGB_out <= RGB_in;
end
endmodule
