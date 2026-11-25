# --------------------------------------------------------------------------
#
# release.tcl - Quartus post-flow script: file the finished core
#
# After a successful compilation, renames output_files/<revision>.rbf to
# <name>_YYYYMMDD.rbf (the local date) and moves it to releases/. A second
# build on the same day replaces that day's file.
#
# The <revision> is the project's name: Arcade-Midway-Wolf-Unit in Production
# (the file is Arcade-Midway-Wolf-Unit_YYYYMMDD.rbf), Arcade-Midway-Wolf-Unit_test
# in Test (the file is Arcade-Midway-Wolf-Unit-Test_YYYYMMDD.rbf: the revision's
# "_test" becomes "-Test"). The hyphen matters: MiSTer gives an MRA's <rbf> the
# latest file whose name starts with it and goes on with "_" or ".", so a Test
# file named Arcade-Midway-Wolf-Unit_test_YYYYMMDD.rbf would be loaded by
# Production's MRAs ("t" sorts after the date's digits).
#
# Run by post_flow.tcl, which the .qsf hooks up as the project's one post-flow
# script:
#   set_global_assignment -name POST_FLOW_SCRIPT_FILE "quartus_sh:post_flow.tcl"
# (it can still be hooked up on its own as "quartus_sh:release.tcl"). Quartus
# runs the script from the project folder with
#   $quartus(args) = {flow project revision}.
#
# A compilation that failed leaves no new core: the script only takes an .rbf
# written after this run's Analysis & Synthesis report, so a core left over
# from an earlier run is never filed by mistake.
#
# (Based on Arcade-Midway-Y-Unit's script, with this core's names and the
# Test name.)
#
# --------------------------------------------------------------------------

set output_dir       "output_files"
set release_dir      "releases"

proc release_msg {type text} {
	if {[catch {post_message -type $type "release.tcl: $text"}]} {
		puts "release.tcl: $text"
	}
}

# the name the core goes by on the SD card: the revision's, with a trailing
# "_word" written "-Word" (Arcade-Midway-Wolf-Unit_test -> Arcade-Midway-Wolf-Unit-Test)
proc release_name {revision} {
	if {[regexp {^(.*)_([A-Za-z0-9]+)$} $revision -> base word]} {
		return "${base}-[string totitle $word]"
	}
	return $revision
}

proc release_core {revision} {
	global output_dir release_dir

	set rbf [file join $output_dir "$revision.rbf"]
	set map [file join $output_dir "$revision.map.rpt"]

	if {![file exists $rbf]} {
		release_msg warning "no $rbf; nothing to release"
		return
	}
	if {[file exists $map] && [file mtime $rbf] < [file mtime $map]} {
		release_msg warning "$rbf is older than this run's synthesis report; not released"
		return
	}

	set stamp  [clock format [clock seconds] -format %Y%m%d]
	set target [file join $release_dir "[release_name $revision]_${stamp}.rbf"]

	file mkdir $release_dir
	file rename -force $rbf $target
	release_msg info "released [file normalize $target]"
}

# the revision: the third argument Quartus passes, else the name of the one .qpf
# in the project folder
set revision ""
if {[info exists quartus(args)]} {
	set revision [lindex $quartus(args) 2]
}
if {$revision eq ""} {
	set release_qpf [glob -nocomplain *.qpf]
	if {[llength $release_qpf] == 1} {
		set revision [file rootname [lindex $release_qpf 0]]
	}
}

if {$revision ne ""} {
	if {[catch {release_core $revision} err]} {
		release_msg error "could not release the core: $err"
	}
}
