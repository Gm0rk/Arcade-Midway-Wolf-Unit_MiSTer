# --------------------------------------------------------------------------
#
# post_flow.tcl - Quartus post-flow script of Arcade-Midway-Wolf-Unit (and, in the
# Test copy, of Arcade-Midway-Wolf-Unit_test)
#
# Quartus runs one post-flow script per project, so this one does the jobs in
# turn after a compilation:
#
#   1. release.tcl: files the finished core under releases/.
#   2. tools/timing_paths.tcl: writes output_files/<revision>.paths.txt
#      (the 100 worst setup paths of every clock, the 10 worst in full, then up
#      to 600 worst paths of the core clock). It is run with quartus_sta, which
#      takes a minute or two.
#
# The <revision> is the project's name: Arcade-Midway-Wolf-Unit in Production,
# Arcade-Midway-Wolf-Unit_test in Test. Quartus passes it to the script, which
# reads and writes only files named after it, so a report is never taken for the
# other copy's.
#
# Hooked up in the .qsf of each copy:
#   set_global_assignment -name POST_FLOW_SCRIPT_FILE "quartus_sh:post_flow.tcl"
# Quartus runs it from the project folder with
#   $quartus(args) = {flow project revision}.
#
# The paths file is written for every compilation that got as far as the
# timing analysis, whether timing is met or not (that is when it is wanted).
# A compilation that failed earlier has no new timing report, so the script
# leaves the last paths file alone and says so. A problem in either job is a
# warning in the Messages window; it never fails the build.
#
# Everything this script does, and what quartus_sta said, is also written to
# output_files/post_flow.log (overwritten by each compilation). If that file is
# not there after a compilation, Quartus never ran this script.
#
# By hand, without recompiling: quartus_sta -t tools/timing_paths.tcl
#
# --------------------------------------------------------------------------

# the folder of this script; Quartus runs it from the project folder, which is
# the answer when [info script] comes back empty
set post_script [info script]
if {$post_script ne ""} {
	set post_dir [file dirname [file normalize $post_script]]
} else {
	set post_dir [pwd]
}
set post_log_file [file join $post_dir output_files post_flow.log]

# The revision of this compilation: the third argument Quartus passes, else the
# name of the one .qpf in the project folder.
set post_revision ""
if {[info exists quartus(args)]} {
	set post_revision [lindex $quartus(args) 2]
}
if {$post_revision eq ""} {
	set post_qpf [glob -nocomplain -directory $post_dir *.qpf]
	if {[llength $post_qpf] == 1} {
		set post_revision [file rootname [file tail [lindex $post_qpf 0]]]
	}
}

proc post_now {} {
	return [clock format [clock seconds] -format "%Y-%m-%d %H:%M:%S"]
}

# one line in output_files/post_flow.log (mode w starts a new log)
proc post_log {text {mode a}} {
	global post_log_file
	catch {
		file mkdir [file dirname $post_log_file]
		set fh [open $post_log_file $mode]
		puts $fh $text
		close $fh
	}
}

proc post_msg {type text} {
	post_log "[post_now] $type: $text"
	if {[catch {post_message -type $type "post_flow.tcl: $text"}]} {
		puts "post_flow.tcl: $text"
	}
}

# what Quartus handed this script
post_log "post_flow.tcl started [post_now]" w
post_log "  info script : '$post_script'"
post_log "  pwd         : [pwd]"
post_log "  script dir  : $post_dir"
post_log "  revision    : '$post_revision'"
foreach post_key {args binpath} {
	if {[info exists quartus($post_key)]} {
		post_log "  quartus($post_key) : $quartus($post_key)"
	} else {
		post_log "  quartus($post_key) : (not set)"
	}
}

# quartus_sta next to the quartus_sh that is running this script, else on the PATH
proc post_sta_exe {} {
	global quartus
	if {[info exists quartus(binpath)]} {
		foreach name {quartus_sta.exe quartus_sta} {
			set path [file join $quartus(binpath) $name]
			if {[file isfile $path]} {
				return $path
			}
		}
	}
	return "quartus_sta"
}

proc post_timing_paths {revision} {
	global post_dir

	set script  [file join $post_dir tools timing_paths.tcl]
	set summary [file join output_files "$revision.sta.summary"]
	set map     [file join output_files "$revision.map.rpt"]
	set paths   [file join output_files "$revision.paths.txt"]

	if {![file exists $script]} {
		post_msg warning "no $script; timing paths not listed"
		return
	}
	if {![file exists $summary]} {
		post_msg warning "no $summary; the compilation did not reach the timing analysis, timing paths not listed"
		return
	}
	if {[file exists $map] && [file mtime $summary] < [file mtime $map]} {
		post_msg warning "$summary is older than this run's synthesis report; timing paths not listed"
		return
	}

	set exe     [post_sta_exe]
	set started [clock seconds]
	post_log "  $summary: [clock format [file mtime $summary] -format {%H:%M:%S}]; $map: [expr {[file exists $map] ? [clock format [file mtime $map] -format {%H:%M:%S}] : {none}}]"
	post_msg info "listing the worst timing paths (takes a minute or two)"
	post_log "  running: $exe -t $script"

	# 2>&1: what quartus_sta prints comes back here, to be logged
	set failed [catch {exec $exe -t $script 2>&1} output]
	post_log "  quartus_sta [expr {$failed ? {failed} : {finished}}] after [expr {[clock seconds] - $started}] s; its output:\n$output\n  (end of its output)"

	if {![file exists $paths] || [file mtime $paths] < $started} {
		set lines [split [string trim $output] "\n"]
		set tail  [join [lrange $lines end-4 end] " | "]
		post_msg warning "timing_paths.tcl wrote no new $paths: $tail"
		return
	}
	if {$failed} {
		post_msg warning "quartus_sta reported a problem after writing $paths"
	}
	post_msg info "wrote [file normalize $paths]"
}

# work from the project folder, as release.tcl and timing_paths.tcl expect
cd $post_dir

# 1. file the finished core
post_log "1. release.tcl"
if {[catch {source [file join $post_dir release.tcl]} err]} {
	post_msg warning "release.tcl failed: $err"
}
post_log "  releases/: [glob -nocomplain -tails -directory releases *.rbf]"

# 2. list the worst timing paths
post_log "2. timing_paths.tcl"
if {$post_revision ne ""} {
	if {[catch {post_timing_paths $post_revision} err]} {
		post_msg warning "could not list the timing paths: $err"
	}
} else {
	post_msg warning "no revision from Quartus and no single .qpf in $post_dir; timing paths not listed"
}
post_log "post_flow.tcl finished [post_now]"
