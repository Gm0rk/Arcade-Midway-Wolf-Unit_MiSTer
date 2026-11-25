#!/usr/bin/env python3
"""check_yc.py - check what the framework's Y/C encoder makes of the core's analog
stream (capture from sim/yc/obj_dir/Vyc_tb -out FILE).

  python3 check_yc.py cap.bin [--fs 96e6] [--cstart 86 --cend 327]

The capture is the encoder's output clock by clock (8 bytes: Y C flags 0 R G B 0)
for the Wolf Unit raster (506 dots x 12 clocks = 6072 clocks a line, 289 lines)
with eight 75 % colour bars of 50 dots on the picture lines (white, yellow,
cyan, green, magenta, red, blue, black). It checks:

  frame/line   line and frame length, three VSync lines
  burst        a colour burst on every line, starting and ending inside the back
               porch (clear of HSync and of the picture), about 9 cycles long,
               every line at the same phase (the subcarrier frequency is right)
  chroma       outside the burst and the picture the chroma output rests at its
               neutral level; Y is 0 outside the picture
  colours      each bar's chroma phase against the burst (NTSC: burst at 180
               degrees, U = 0.492 (B-Y), V = 0.877 (R-Y)), its amplitude in
               proportion to the colour's saturation, and its luma level
  sync         the picture starts where a broadcast line puts it (HSync leading
               edge 10.75 us before the first dot of a 50 us picture), composite
               sync follows HSync on normal lines

Exit status 1 if a check fails. Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
"""
import sys, math, argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("capture")
ap.add_argument("--fs", type=float, default=96e6)
ap.add_argument("--cstart", type=int, default=86)
ap.add_argument("--cend", type=int, default=327)
ap.add_argument("--free", action="store_true",
                help="CRT Adjust settings that move or resize the picture (H-Size, H-Position, V-Size): "
                     "the line, frame and picture geometry are printed, not checked; the burst, chroma and colour checks stay")
args = ap.parse_args()

fs = args.fs
F_NTSC = 315e6 / 88.0
LINE = 506 * 12
FRAME = 289 * LINE

a = np.fromfile(args.capture, dtype=np.uint8).reshape(-1, 8)
Y = a[:, 0].astype(np.int32)
C = a[:, 1].astype(np.int32) - 128
fl = a[:, 2]
hs = (fl & 1).astype(np.int8)
vs = ((fl >> 1) & 1).astype(np.int8)
cs = ((fl >> 2) & 1).astype(np.int8)
de = ((fl >> 3) & 1).astype(np.int8)
N = len(a)

fails = []
def check(ok, what, detail=""):
    print(("  ok    " if ok else "  FAIL  ") + what + (("  " + detail) if detail else ""))
    if not ok:
        fails.append(what)
def geo(ok, what, detail=""):
    """a geometry check: only a check without --free"""
    if args.free:
        print("  info  " + what + (("  " + detail) if detail else "") + ("" if ok else "  (differs; --free)"))
    else:
        check(ok, what, detail)

def rises(x):
    return np.flatnonzero((x[1:] == 1) & (x[:-1] == 0)) + 1
def falls(x):
    return np.flatnonzero((x[1:] == 0) & (x[:-1] == 1)) + 1

carrier_cache = {}
def demod(lo, hi):
    n = np.arange(lo, hi)
    z = np.sum(C[lo:hi] * np.exp(-2j * np.pi * F_NTSC * n / fs))
    return z, hi - lo

# ---------------------------------------------------------------- frame / line
hr = rises(hs)
vr = rises(vs)
print("capture: %d clocks, %d HSync pulses, %d VSync pulses" % (N, len(hr), len(vr)))
lens = np.diff(hr)
print("== frame / line")
vals, cnts = np.unique(lens, return_counts=True)
geo(len(vals) == 1 and vals[0] == LINE, "line length %d clocks (63.25 us) every line" % LINE,
      "got %s" % dict(zip(vals.tolist(), cnts.tolist())))
fr = np.diff(vr)
geo(len(fr) >= 1 and np.all(fr == FRAME), "frame length %d clocks (289 lines, 54.7 Hz)" % FRAME,
      "got %s" % fr.tolist())
vwid = []
for v0 in vr:
    v1 = falls(vs[v0:v0 + 6 * LINE])
    if len(v1):
        vwid.append(int(((hr >= v0) & (hr < v0 + v1[0])).sum()))
geo(len(vwid) > 0 and all(w == 3 for w in vwid), "VSync three lines wide", "got %s" % vwid)
hsw = np.diff(np.concatenate([[0], falls(hs)[:1]])) if False else None
hw = []
for h0 in hr[:-1]:
    f = falls(hs[h0:h0 + 2000])
    hw.append(int(f[0]) if len(f) else -1)
check(len(set(hw)) == 1 and 4.5 <= hw[0] / fs * 1e6 <= 5.0, "HSync 4.5 - 5.0 us wide (4.75 us at H-Size 0)",
      "got %s clocks = %.2f us" % (sorted(set(hw)), hw[0] / fs * 1e6))

# ---------------------------------------------------------------- per line
lines = [(int(hr[i]), int(hr[i + 1])) for i in range(len(hr) - 1)]
burst_start, burst_end, burst_amp, burst_ph, burst_len = [], [], [], [], []
de_rise, de_width = [], []
pic = []
ok_chroma = ok_y = True
bad_chroma = bad_y = 0
for (l0, l1) in lines:
    hf = l0 + hw[0]                       # HSync falls
    seg_de = de[l0:l1]
    r = rises(seg_de)
    f = falls(seg_de)
    if len(r) and len(f) and f[0] > r[0]:
        d0, d1 = l0 + int(r[0]), l0 + int(f[0])
        de_rise.append(d0 - l0); de_width.append(d1 - d0); pic.append((l0, l1, d0, d1))
        win_hi = min(d0, hf + args.cend + 40)       # the burst is looked for in its own window
    else:
        d0 = d1 = None
        win_hi = l0 + 1400
    # burst: where the chroma leaves neutral between the end of HSync and the picture
    seg = np.abs(C[hf:win_hi])
    idx = np.flatnonzero(seg >= 6)
    if len(idx) == 0:
        burst_start.append(None); continue
    b0, b1 = hf + int(idx[0]), hf + int(idx[-1]) + 1
    burst_start.append(b0 - hf); burst_end.append(b1 - hf); burst_len.append(b1 - b0)
    z, n = demod(b0, b1)
    burst_amp.append(2 * abs(z) / n); burst_ph.append(math.degrees(np.angle(z)))
    # chroma at rest elsewhere (margin around burst and picture for the pipeline's edges)
    m = np.ones(l1 - l0, dtype=bool)
    m[:(b1 - l0) + 40] = False                                  # HSync, burst
    if d0 is not None:
        m[(d0 - l0) - 40:(d1 - l0) + 40] = False                # picture
    bad_chroma += int((np.abs(C[l0:l1][m]) > 1).sum())
    m2 = (de[l0:l1] == 0)
    bad_y += int((Y[l0:l1][m2] != 0).sum())

if not pic or not any(b is not None for b in burst_start):
    check(False, "picture and burst found", "%d picture lines" % len(pic))
    print("FAILED: %d check(s)" % len(fails)); sys.exit(1)
print("== burst")
n_none = sum(1 for b in burst_start if b is None)
check(n_none == 0, "colour burst on every line (%d lines)" % len(lines), "%d lines without" % n_none)
bs = np.array([b for b in burst_start if b is not None])
be = np.array([b for b in burst_end if b is not None])
bl = np.array(burst_len)
us = lambda c: c / fs * 1e6
print("        burst starts %.2f us after HSync ends, ends %.2f us after (window set: %.2f - %.2f us),"
      " %.2f us long = %.1f cycles"
      % (us(bs.mean()), us(be.mean()), us(args.cstart), us(args.cend), us(bl.mean()), bl.mean() / fs * F_NTSC))
check(bs.min() >= args.cstart - 8 and be.max() <= args.cend + 8, "burst inside the window it was given",
      "start %d-%d, end %d-%d clocks (window %d-%d)" % (bs.min(), bs.max(), be.min(), be.max(), args.cstart, args.cend))
check(abs(bl.mean() / fs * F_NTSC - 9) < 1.0, "burst about 9 cycles long", "%.1f cycles" % (bl.mean() / fs * F_NTSC))
dr = np.array(de_rise)
# clearance between the burst's end and the first dot of the picture
clear = dr.min() - hw[0] - be.max()
geo(us(clear) >= 1.0, "burst clear of the picture by %.2f us (>= 1 us)" % us(clear),
    "" if us(clear) >= 1.0 else "the picture's left edge is inside the burst window: its first dots lose their chroma")
ph = np.array(burst_ph)
mean_ph = math.degrees(np.angle(np.mean(np.exp(1j * np.radians(ph)))))
dev = np.degrees(np.angle(np.exp(1j * np.radians(ph - mean_ph))))
check(np.abs(dev).max() < 3.0, "burst at the same phase on every line (subcarrier on frequency)",
      "max %.2f deg from the mean over %d lines" % (np.abs(dev).max(), len(dev)))
ba = np.array(burst_amp)
check(ba.std() / ba.mean() < 0.03, "burst amplitude steady", "%.1f +- %.2f (8-bit units)" % (ba.mean(), ba.std()))

print("== chroma / luma outside the picture")
check(bad_chroma == 0, "chroma at rest (neutral) outside burst and picture", "%d samples off neutral" % bad_chroma)
check(bad_y == 0, "Y is 0 outside the picture (DE low)", "%d samples non-zero" % bad_y)

print("== picture")
npic = len(pic)
geo(npic >= 254 * 2, "picture lines found", "%d lines" % npic)
geo(set(de_width) == {4800}, "picture 400 dots (4800 clocks, 50 us) wide on every line", "got %s" % sorted(set(de_width)))
print("        picture starts %.2f us after HSync starts (broadcast placement: 10.75 us)" % us(dr.mean()))
geo(abs(us(dr.mean()) - 10.75) < 0.3, "picture where a broadcast line puts it", "%.2f us" % us(dr.mean()))

# ---------------------------------------------------------------- colours
names = ["white", "yellow", "cyan", "green", "magenta", "red", "blue", "black"]
bars = [(191, 191, 191), (191, 191, 0), (0, 191, 191), (0, 191, 0), (191, 0, 191), (191, 0, 0), (0, 0, 191), (0, 0, 0)]
meas = {k: [] for k in range(8)}
lum = {k: [] for k in range(8)}
bi = 0
for (l0, l1, d0, d1) in pic:
    # burst phase of this line
    bidx = [i for i, (x0, x1) in enumerate(lines) if x0 == l0]
    if not bidx or burst_start[bidx[0]] is None:
        continue
    k = bidx[0]
    zb, _ = demod(l0 + hw[0] + burst_start[k], l0 + hw[0] + burst_end[k])
    bw = (d1 - d0) // 8                   # a bar's width in clocks (600 at H-Size 0)
    for b in range(8):
        lo, hi = d0 + b * bw + bw // 4, d0 + (b + 1) * bw - bw // 4
        z, n = demod(lo, hi)
        meas[b].append((2 * abs(z) / n, math.degrees(np.angle(z) - np.angle(zb))))
        lum[b].append(Y[lo:hi].mean())

print("== colour bars (phase against the burst, amplitude, luma)")
print("        %-8s %8s %8s %8s %8s %8s %8s" % ("bar", "phase", "want", "amp", "want", "Y", "want"))
ratio = []
worst_ph = 0.0
worst_y = 0.0
bamp = ba.mean()
for b in range(8):
    R, G, B = [c / 255.0 for c in bars[b]]
    y = 0.299 * R + 0.587 * G + 0.114 * B
    U, V = 0.492 * (B - y), 0.877 * (R - y)
    amp_t = math.hypot(U, V)
    ph_t = (math.degrees(math.atan2(V, U)) - 180.0 + 180.0) % 360.0 - 180.0
    amps = np.array([m[0] for m in meas[b]])
    phs = np.array([m[1] for m in meas[b]])
    pm = math.degrees(np.angle(np.mean(np.exp(1j * np.radians(phs)))))
    am = amps.mean()
    ym = np.mean(lum[b])
    ywant = 255.0 * y
    if amp_t > 0.1:
        e = (pm - ph_t + 180.0) % 360.0 - 180.0
        worst_ph = max(worst_ph, abs(e))
        ratio.append(am / amp_t)
    worst_y = max(worst_y, abs(ym - ywant))
    print("        %-8s %7.1f° %7.1f° %8.1f %8.3f %8.1f %8.1f" % (names[b], pm, ph_t, am, amp_t, ym, ywant))
check(worst_ph <= 6.0, "chroma phase of every colour within 6 degrees of NTSC", "worst %.1f deg" % worst_ph)
ratio = np.array(ratio)
check(ratio.max() / ratio.min() <= 1.12, "chroma amplitude in proportion to saturation (within 12 %)",
      "spread %.1f %%" % (100 * (ratio.max() / ratio.min() - 1)))
grey = max(np.mean([m[0] for m in meas[b]]) for b in (0, 7))
check(grey < 0.03 * ratio.mean() * 0.4, "no chroma on white and black bars", "%.2f (8-bit units)" % grey)
check(worst_y <= 3.0, "luma level of every bar", "worst %.1f" % worst_y)
print("        chroma / burst amplitude, 75%% yellow: %.2f (NTSC broadcast: 33.5 IRE / 20 IRE = 1.68)"
      % (np.mean([m[0] for m in meas[1]]) / bamp))

# ---------------------------------------------------------------- sync
print("== sync")
ok = 0
tot = 0
for i in range(2, len(hr) - 2):
    l0 = int(hr[i])
    if vs[l0 - LINE:l0 + 2 * LINE].any():
        continue
    tot += 1
    c0 = rises(cs[l0 - 20:l0 + 40])
    cw = falls(cs[l0:l0 + 2000])
    if len(c0) and len(cw) and abs(int(cw[0]) - hw[0]) <= 2:
        ok += 1
check(tot > 0 and ok == tot, "composite sync follows HSync (same start and width) on normal lines", "%d of %d" % (ok, tot))
cr = rises(cs)
print("        composite sync pulses per frame: %d (289 lines)" % int(((cr >= vr[0]) & (cr < vr[0] + FRAME)).sum() if len(vr) else 0))
print("        subcarrier cycles per line: %.3f (NTSC: 227.5)" % (LINE * F_NTSC / fs))

print()
if fails:
    print("FAILED: %d check(s)" % len(fails))
    sys.exit(1)
print("all checks passed")
