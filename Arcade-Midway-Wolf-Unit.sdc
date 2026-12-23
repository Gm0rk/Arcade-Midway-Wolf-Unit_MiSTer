derive_pll_clocks
derive_clock_uncertainty

# core specific constraints

# TMS34010 (rtl/tms34010): its logic runs on every other clk_sys cycle
# (cpu_ce in rtl/midway_wunit.sv) and every register inside it changes only on
# an enabled edge, so paths from one of its registers to another have two
# clocks. Paths into it from the rest of the board keep the normal check.
set_multicycle_path -setup -end 2 -from [get_registers {*|tms34010:cpu|*}] -to [get_registers {*|tms34010:cpu|*}]
set_multicycle_path -hold  -end 1 -from [get_registers {*|tms34010:cpu|*}] -to [get_registers {*|tms34010:cpu|*}]

# HQ2x blender (sys/hq2x.sv, Blend, in the framework's scandoubler): every
# register in it loads on clk_en, the scandoubler's ce_x4i. With this core's
# pixel, one every 12 clk_sys cycles, ce_x4i comes every 3 cycles: at
# 3, 6 and 9 clocks into each pixel and at its start; the HSync edge that
# also restarts that count comes on a pixel boundary (the board's and the
# centred sync both change on the pixel enable, and a line is 506 pixels),
# so it lands on the same phase. Paths from one of its registers to another
# therefore have three clocks; two are claimed.
set_multicycle_path -setup -end 2 -from [get_registers {*|Hq2x:Hq2x|Blend:blender|*}] -to [get_registers {*|Hq2x:Hq2x|Blend:blender|*}]
set_multicycle_path -hold  -end 1 -from [get_registers {*|Hq2x:Hq2x|Blend:blender|*}] -to [get_registers {*|Hq2x:Hq2x|Blend:blender|*}]

# HDMI scaler (sys/ascal.vhd, the framework's; Build 95): its output counters
# run on the HDMI clock (148.5 MHz, 6.73 ns), and the line counter's update
# from the pixel counter (o_hcpt -> o_vcpt) is the domain's thinnest path:
# +0.11 to +0.62 ns over the Test compiles, and -0.061 ns in the Production
# compile of Build 94 (the same RTL that met +0.617 ns in Test: only the
# placement differs). The framework is not changed, and the seed stays 1
# Instead the Fitter alone is given 0.25 ns less on the HDMI clock's setup checks, so it places and routes the
# scaler for that margin; the Timing Analyzer (quartus_sta: the compile's
# timing report and tools/timing_paths.tcl) checks the true requirement.
#
# clk_sys (96 MHz, 10.42 ns; Build 99): its thinnest paths are all inside the
# DCS board's ADSP-2105 (rtl/adsp2105: the opcode through the decode to the
# DAG registers, op -> br, seven logic levels): +0.459 ns in the Production
# compile of Build 95, -0.046 ns in the Test compile of Build 98, whose RTL
# changes are elsewhere (the Kombat Kode player and the OSD: only the
# placement differs). The same way: the Fitter alone is given 0.20 ns less on
# clk_sys's setup checks; the Timing Analyzer checks the true requirement.
if {[info exists ::TimeQuestInfo(nameofexecutable)] && [string equal "quartus_fit" $::TimeQuestInfo(nameofexecutable)]} {
	set_clock_uncertainty -add -setup \
		-from [get_clocks {pll_hdmi|pll_hdmi_inst|altera_pll_i|*[0].*|divclk}] \
		-to   [get_clocks {pll_hdmi|pll_hdmi_inst|altera_pll_i|*[0].*|divclk}] 0.250
	set_clock_uncertainty -add -setup \
		-from [get_clocks {emu|pll|pll_inst|altera_pll_i|general[0].*|divclk}] \
		-to   [get_clocks {emu|pll|pll_inst|altera_pll_i|general[0].*|divclk}] 0.200
}
