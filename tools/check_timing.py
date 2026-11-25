#!/usr/bin/env python3
"""Did the last compilation meet timing?  The gate every build goes through.

Reads output_files/<project>.sta.summary (<project> is the name of the .qpf next
to tools/: Arcade-Midway-Wolf-Unit in Production, Arcade-Midway-Wolf-Unit_test in
Test), Quartus's list of the
worst slack of every clock for Setup, Hold, Recovery, Removal and Minimum Pulse
Width, prints all of them and fails when ANY is negative: not the main clock
alone, and not on the Fitter's say-so ("Fitter was successful" has been seen on
a build that failed setup by almost 9 ns).

Also checked, from the same compilation:
  - the summary is this compilation's (not older than its synthesis report);
  - the SEED the .qsf pins: a clean report belongs to one placement, so a
    changed RTL or seed is a new result that needs its own report;
  - the resources (ALMs, M10K blocks) from output_files/*.fit.rpt, with a note
    from 90 % up, where blocks have to be counted and the Fitter gets hard;
  - the blocks that must be in the fitted netlist (REQUIRED_BLOCKS): a build
    can meet timing because part of the design was optimised away (an undriven
    clock takes a whole block with it), and slack alone cannot show that.

  python tools/check_timing.py                      # the last compilation
  python tools/check_timing.py --summary X.sta.summary --fit X.fit.rpt

Exit status: 0 timing met, 1 timing missed or a block missing, 2 unverified (no
summary, no clock lines in it, or not this compilation's).

When it fails, do not guess which path is at fault: output_files/<project>.paths.txt
(written after every build by post_flow.tcl)
lists the worst paths of every clock; `quartus_sta -t tools/timing_paths.tcl`
rewrites it without recompiling. The method (after the MiSTer-CoreSkill's
"Timing closure" section): measurements taken on a build with negative slack
are discarded; look at which module the worst paths share; a missing
constraint on a vendored block, a table built from LUTs instead of M10K, or a
peripheral's CPU interface that needs a register are the usual causes; re-read
the report after every constraint change.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def project_revision(root):
    """the revision of the project in root: the name of its one .qpf"""
    names = [f[:-4] for f in os.listdir(root) if f.endswith(".qpf")]
    if len(names) != 1:
        sys.exit("expected one .qpf in %s, found %d" % (root, len(names)))
    return names[0]


REVISION = project_revision(ROOT)

# Blocks that must survive to the fitted netlist, as the fit report names them.
# Add a name in the commit that adds the module.
REQUIRED_BLOCKS = (
    "hps_io:hps_io",
    "midway_wunit:board",
    "tms34010:cpu",
    "tms34010_gfx:gfx",
    "wunit_dma:dma",
    "wunit_video:video",
    "wunit_vram:vram",
    "wunit_crt:wunit_crt",
    "wunit_finish:finish",
    "wunit_kodes:kodes",
    "sdram:sdram",
    "dcs_audio:sound",
    "adsp2105:dsp",
)

KINDS = ("Setup", "Hold", "Recovery", "Removal", "Minimum Pulse Width")
CLK_SYS = "emu|pll|pll_inst|altera_pll_i|general[0].gpll~PLL_OUTPUT_COUNTER|divclk"
NEAR_FULL = 90  # percent


def read_summary(path):
    """[(kind, clock, slack, tns)] in file order."""
    lines = open(path, errors="replace").read().splitlines()
    out = []
    for i, ln in enumerate(lines):
        m = re.match(r"Type\s*:\s*(.+?)\s+'(.*)'\s*$", ln)
        if not m or i + 2 >= len(lines):
            continue
        try:
            slack = float(lines[i + 1].split(":", 1)[1])
            tns = float(lines[i + 2].split(":", 1)[1])
        except (IndexError, ValueError):
            continue
        out.append((m.group(1), m.group(2), slack, tns))
    return out


def clock_label(clock):
    if clock == CLK_SYS:
        return "clk_sys (emu PLL output 0)"
    if len(clock) <= 60:
        return clock
    parts = clock.split("|")
    return "%s|...|%s" % (parts[0], "|".join(parts[-2:]))


def qsf_seed(qsf):
    try:
        for ln in open(qsf, errors="replace"):
            m = re.match(r"\s*set_global_assignment\s+-name\s+SEED\s+(\d+)", ln)
            if m:
                return m.group(1)
    except OSError:
        return None
    return "not pinned (Quartus default, 1)"


def resources(fit_text):
    out = []
    for label, pat in (
        ("ALMs", r"^; Logic utilization \(in ALMs\)\s*;\s*([\d,]+) / ([\d,]+) \( *(\d+) %"),
        ("M10K blocks", r"^; Total RAM Blocks\s*;\s*([\d,]+) / ([\d,]+) \( *(\d+) %"),
    ):
        m = re.search(pat, fit_text, re.M)
        if m:
            out.append((label, m.group(1), m.group(2), int(m.group(3))))
    return out


def main():
    root = ROOT
    ap = argparse.ArgumentParser(description="Did the last compilation meet timing?")
    ap.add_argument("--dir", default=os.path.join(root, "output_files"),
                    help="the compilation's output_files folder")
    ap.add_argument("--summary", help="the .sta.summary (default: DIR/%s.sta.summary)" % REVISION)
    ap.add_argument("--fit", help="the .fit.rpt (default: DIR/%s.fit.rpt)" % REVISION)
    ap.add_argument("--qsf", default=os.path.join(root, REVISION + ".qsf"))
    a = ap.parse_args()

    summary = a.summary or os.path.join(a.dir, REVISION + ".sta.summary")
    fit = a.fit or os.path.join(a.dir, REVISION + ".fit.rpt")
    mapr = os.path.join(a.dir, REVISION + ".map.rpt")

    print("timing summary: %s" % summary)
    if not os.path.exists(summary):
        print("UNVERIFIED: no timing summary. The compilation did not get as far as the timing analysis.")
        return 2
    rows = read_summary(summary)
    if not rows:
        print("UNVERIFIED: no clock lines in the summary.")
        return 2
    stale = (not a.summary and os.path.exists(mapr)
             and os.path.getmtime(summary) < os.path.getmtime(mapr))
    if stale:
        print("UNVERIFIED: the summary is older than this run's synthesis report; it is a previous compilation's.")
        return 2

    failing = []
    for kind in KINDS:
        part = [r for r in rows if r[0] == kind]
        if not part:
            continue
        print("\n%s" % kind)
        for _, clock, slack, tns in part:
            bad = slack < 0
            if bad:
                failing.append((kind, clock, slack, tns))
            print("  %-60s %8.3f ns   TNS %10.3f   %s"
                  % (clock_label(clock), slack, tns, "FAIL" if bad else "ok"))
    others = sorted({r[0] for r in rows} - set(KINDS))
    for kind in others:
        for _, clock, slack, tns in [r for r in rows if r[0] == kind]:
            if slack < 0:
                failing.append((kind, clock, slack, tns))
        print("\n%s: %d line(s) not listed above%s" % (
            kind, len([r for r in rows if r[0] == kind]),
            ", FAILING" if any(f[0] == kind for f in failing) else ""))

    print("\nseed: %s (%s)" % (qsf_seed(a.qsf), os.path.basename(a.qsf)))

    missing = []
    if os.path.exists(fit):
        text = open(fit, errors="replace").read()
        for label, used, total, pct in resources(text):
            print("%s: %s / %s (%d %%)%s" % (
                label, used, total, pct,
                "  <- over %d %%: count blocks, not bits; remove memory before adding features" % NEAR_FULL
                if pct >= NEAR_FULL else ""))
        missing = [n for n in REQUIRED_BLOCKS if "|%s|" % n not in text]
        print("blocks in the fitted netlist: %d of %d present"
              % (len(REQUIRED_BLOCKS) - len(missing), len(REQUIRED_BLOCKS)))
    else:
        print("fit report not given (%s): resources and blocks not checked" % fit)

    print("")
    status = 0
    if missing:
        print("DESIGN INCOMPLETE: missing from the fitted netlist: %s" % ", ".join(missing))
        print("  Whatever the timing says, it is not a measurement of the whole design.")
        print("  Look for an undriven clock or reset: grep 'Stuck at GND due to stuck port clock' in the .map.rpt")
        status = 1
    if failing:
        print("TIMING MISSED on %d clock line(s):" % len(failing))
        for kind, clock, slack, tns in failing:
            print("  %-20s %-45s %8.3f ns  TNS %.3f" % (kind, clock_label(clock)[-45:], slack, tns))
        print("  No feature goes into a build that misses timing, and nothing measured on it counts.")
        print("  Find the path with the paths file (output_files/%s.paths.txt) before changing anything." % REVISION)
        status = 1
    if status == 0:
        setups = [r for r in rows if r[0] == "Setup"]
        worst = min(setups, key=lambda r: r[2]) if setups else min(rows, key=lambda r: r[2])
        print("TIMING MET on every clock and check. Closest: %s %s at %.3f ns."
              % (worst[0], clock_label(worst[1]), worst[2]))
        print("This is one placement (the seed above): any change to the RTL or the seed needs its own report.")
    return status


if __name__ == "__main__":
    sys.exit(main())
