#!/usr/bin/env python3
"""mkmixer.py SRC DST - a copy of sys/video_mixer.sv that Verilator reads as Quartus does.

video_mixer.sv declares R_in/G_in/B_in inside one unnamed generate block and uses
them in another; Quartus resolves that, Verilator makes them undriven 1-bit nets
and the picture comes out black. The copy declares them once at module level
(for HALF_DEPTH = 0, which is how arcade_video uses it here)."""
import re, sys
s = open(sys.argv[1]).read()
pat = re.compile(r"generate\s+if\(GAMMA && HALF_DEPTH\) begin.*?end\s+else begin\s+"
                 r"(wire \[DWIDTH:0\] R_in.*?wire \[DWIDTH:0\] B_in[^\n]*\n)\s*end\s+endgenerate", re.S)
m = pat.search(s)
if not m:
    sys.exit("video_mixer.sv: the generate block this script patches is not where it was")
s = s[:m.start()] + m.group(1) + s[m.end():]
open(sys.argv[2], "w").write(s)
