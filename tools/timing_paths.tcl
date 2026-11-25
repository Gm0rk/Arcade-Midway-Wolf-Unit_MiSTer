# --------------------------------------------------------------------------
#
# timing_paths.tcl - list the worst setup paths of the last compilation
#
# Run automatically after every compilation by post_flow.tcl (the project's
# post-flow script, set in the project's .qsf). By hand, from the project
# folder and without recompiling:
#   quartus_sta -t tools/timing_paths.tcl
# (quartus_sta is in the Quartus bin64 folder, e.g.
#  C:\intelFPGA_lite\17.0\quartus\bin64\quartus_sta.exe)
#
# Writes output_files/<project>.paths.txt, <project> being the name of the .qpf
# in the folder it runs from (Arcade-Midway-Wolf-Unit in Production,
# Arcade-Midway-Wolf-Unit_test in Test); the file's first line names it too.
# The file holds a one-line summary of the 100 worst setup paths of every
# clock, then the full detail of the 10 worst, then up to 600 worst paths of
# the core clock in summary form.
# The compilation's own .sta.rpt also shows the worst path of each clock now
# (TIMEQUEST_DO_REPORT_TIMING in the .qsf).
#
# Whether timing was met is tools/check_timing.py's job (every clock, every
# check type); this file says which paths to look at when it was not.
#
# --------------------------------------------------------------------------

# the project is the one .qpf in the folder this runs from
set qpfs [glob -nocomplain *.qpf]
if {[llength $qpfs] != 1} {
	error "timing_paths.tcl: expected one .qpf in [pwd], found [llength $qpfs]; run it from the project folder"
}
set project  [file rootname [lindex $qpfs 0]]
set out_file "output_files/$project.paths.txt"

project_open $project -revision $project
create_timing_netlist
read_sdc
update_timing_netlist

file delete -force $out_file
set fh [open $out_file w]
puts $fh "timing_paths.tcl: project $project, [clock format [clock seconds] -format {%Y-%m-%d %H:%M:%S}]\n"
close $fh
foreach_in_collection clk [all_clocks] {
	set name [get_clock_info -name $clk]
	report_timing -setup -to_clock $name -npaths 100 -detail summary -file $out_file -append
}
report_timing -setup -npaths 10 -detail full_path -file $out_file -append

# The 100 worst paths of a clock can be 100 paths into a handful of registers
# (a few endpoints can hold over half of the failing slack), so the end of the
# file has up to 600 paths of the core clock, in summary form, as
# MiSTer-CoreSkill's sta_all_fail.tcl: if the list ends in positive slack, every
# failing path is in it. The name is the one check_timing.py reads; if the PLL
# is ever renamed this section says so and the rest of the file is unharmed.
set core_clk {emu|pll|pll_inst|altera_pll_i|general[0].gpll~PLL_OUTPUT_COUNTER|divclk}
set fh [open $out_file a]
puts $fh "\n===== Core clock (clk_sys): up to 600 worst setup paths ====="
close $fh
if {[catch {report_timing -setup -to_clock $core_clk -npaths 600 -detail summary -file $out_file -append} err]} {
	set fh [open $out_file a]
	puts $fh "(not listed: $err)"
	close $fh
}

delete_timing_netlist
# -dont_export_assignments: project_close otherwise re-saves the .qsf, which
# can reorder it and revert a hand edit (MiSTer-CoreSkill, WORKFLOW.md)
project_close -dont_export_assignments
puts "timing_paths.tcl: wrote $out_file"
