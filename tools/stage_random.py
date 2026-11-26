#!/usr/bin/env python3
# ============================================================================
#  stage_random.py - the stage site of OSD Extras, Stage Order: Random
#  (MK3, UMK3; Build 87)
#
#  Each fight's stage comes from one instruction of the game's program, and
#  with Random on the core's cheat engine gives a random stage there instead,
#  on the CPU's instruction fetches only (rtl/wunit_cheat.sv, the stage
#  site), so the ROM checksums still see the ROM unchanged. The game does the
#  rest: it stores the stage, and the bosses and the other special fighters
#  still get their own stages.
#
#    UMK3 (rev 1.2, 1.1, 1.0): the stage turn (FF810E00 in all three) counts
#      a word of RAM up, indexes its table of stages with it, loads the stage
#      with MOVE *A0,A0,0 (8400) and stores it: MOVE A0,@stage,0 ; RETS.
#      Kind 1: the load becomes MOVK stage,A0 (CLR A0 for stage 0). The
#      routine that gives the bosses, Noob Saibot, Human Smoke and the
#      locked hidden characters their stages runs after it, in one-player
#      games (FF8104D0); in two-player games the game uses the turn's stage
#      as it is.
#    MK3 (rev 2.1, 2.0, 1.0, p4.0): the turn counts the stage itself up (0 to
#      A); the routine that runs before every fight, in one- and two-player
#      games, reads it, MOVE @stage,A11,0, gives Motaro, Shao Kahn, Noob
#      Saibot and Smoke their own and stores it. Kind 0: the read becomes
#      MOVI stage,A11 ; NOP (3 words, as the read is).
#
#  The stages are the family's fighting stages (UMK3 16, MK3 13: those of
#  MAME's Stage Modifier lists that are fights, each played in MAME in Build
#  86; the RTL has them as st_list).
#  UMK3 Plus has its own stage choice in its adjustments and its own code in
#  place of the per-fight routine: no site (mra_gen.py leaves it out, the OSD
#  hides the line there).
#
#  MRA config bytes 28-31 (MK3, UMK3; were zeros): the site's word index in
#  the program ROM (19 bits, low byte first, bytes 28-30 bits 0-2), byte 30
#  bit 7 the kind, byte 31 the register ({file, register}: A0 0x00, A11 0x0B).
#  Zeros: no site.
#
#    stage_random.py PROGRAM.BIN mk3|umk3      the site, its words, the stage
#                                               variable and the config bytes
#    stage_random.py --check                   the lists here against the RTL's
#
#  Checked in MAME 0.289 (Build 87): the site fed MOVI / MOVK of a random
#  stage, many one- and two-player matches in every stock set, every fight
#  on the stage given, the MK3 bosses on their own stages.
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FAMILIES = ("mk3", "umk3")
ROM_BASE = 0xFF800000          # the program ROM's first bit address
STAGES = {
    "umk3": [0x00, 0x01, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x10, 0x18],
    "mk3": [0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x12],
}
KIND_READ, KIND_LOAD = 0, 1    # MOVE @stage,Rd (3 words) / a one-word load
A0, A11 = 0x00, 0x0B


class NoSite(Exception):
    pass


def words(prog):
    n = min(len(prog), 0x100000) // 2
    return struct.unpack("<%dH" % n, prog[:n * 2])


def find(prog, family):
    """(word index, kind, register, stage variable's bit address) of the set's site"""
    w = words(prog)
    hits = []
    if family == "umk3":
        # ... MOVE *A0,A0,0 ; MOVE A0,@stage,0 ; RETS, where the same stage is read by
        # the per-fight routine: MOVE @stage,A11,0 ; MOVE @x,A0,0 ; MOVE @y,A1,0
        reads = {(w[i + 1] | w[i + 2] << 16) for i in range(len(w) - 9)
                 if w[i] == 0x05AB and w[i + 3] == 0x05A0 and w[i + 6] == 0x05A1}
        for i in range(len(w) - 4):
            if w[i] == 0x8400 and w[i + 1] == 0x0580 and w[i + 4] == 0x0960:
                a = w[i + 2] | w[i + 3] << 16
                if a in reads:
                    hits.append((i, KIND_LOAD, A0, a))
    elif family == "mk3":
        # MOVE @stage,A11,0 ; MOVE @p1,A0,0 ; MOVE @p2,A1,0 ; MOVI Fh,A2 (Motaro, the first special)
        for i in range(len(w) - 10):
            if w[i] == 0x05AB and w[i + 3] == 0x05A0 and w[i + 6] == 0x05A1 and w[i + 9] == 0x09C2 and w[i + 10] == 0x000F:
                hits.append((i, KIND_READ, A11, w[i + 1] | w[i + 2] << 16))
    else:
        raise NoSite(f"{family}: no Stage Order")
    if len(hits) != 1:
        raise NoSite(f"{family}: {len(hits)} sites")
    return hits[0]


def config(prog, family):
    """MRA config bytes 28-31"""
    i, kind, reg, _ = find(prog, family)
    return bytes([i & 0xFF, (i >> 8) & 0xFF, ((i >> 16) & 7) | (kind << 7), reg])


def check():
    """[] if the RTL's lists (rtl/wunit_cheat.sv st_list) are STAGES"""
    err = []
    src = open(os.path.join(REPO, "rtl", "wunit_cheat.sv"), encoding="utf-8").read()
    umk3 = [int(x, 16) for x in re.findall(r"4'd\d+:\s+st_list = 8'h([0-9A-F]{2});", src)]
    umk3 += [int(x, 16) for x in re.findall(r"default: st_list = 8'h([0-9A-F]{2});", src)]
    if umk3 != STAGES["umk3"]:
        err.append(f"rtl: UMK3 list {umk3}")
    m = re.search(r"st_list = \(si < 4'd(\d+)\) \? \{4'd0, si\} : 8'h([0-9A-F]{2});", src)
    mk3 = list(range(int(m.group(1)))) + [int(m.group(2), 16)] if m else None
    if mk3 != STAGES["mk3"]:
        err.append(f"rtl: MK3 list {mk3}")
    if not re.search(r"st_cnt\s*=\s*st_umk3 \? 5'd16 : 5'd13;", src):
        err.append("rtl: st_cnt is not 16 / 13")
    return err


def main():
    a = sys.argv[1:]
    if a == ["--check"]:
        err = check()
        print("stage lists: " + ("OK" if not err else "; ".join(err)))
        sys.exit(1 if err else 0)
    if len(a) == 2 and a[1] in FAMILIES:
        prog = open(a[0], "rb").read()
        i, kind, reg, var = find(prog, a[1])
        w = words(prog)
        n = 3 if kind == KIND_READ else 1
        print(f"site {ROM_BASE + i * 16:08X} (word index {i:05X}), kind {kind} "
              f"({'MOVE @stage,Rd -> MOVI stage,Rd / NOP' if kind == KIND_READ else 'one-word load -> MOVK stage,Rd / CLR Rd'}), "
              f"register {'A' if reg < 16 else 'B'}{reg & 15}; words " + " ".join(f"{w[i + k]:04X}" for k in range(n)))
        print(f"stage variable {var:08X} (main RAM word {(var >> 4) - 0x100000:04X}h); stages "
              + " ".join(f"{s:X}" for s in STAGES[a[1]]))
        print("config bytes 28-31: " + " ".join(f"{b:02X}" for b in config(prog, a[1])))
        return
    print(__doc__ or "usage: stage_random.py PROGRAM.BIN mk3|umk3 | --check")
    sys.exit(2)


if __name__ == "__main__":
    main()
