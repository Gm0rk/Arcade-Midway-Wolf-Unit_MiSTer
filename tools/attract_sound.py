#!/usr/bin/env python3
# ============================================================================
#  attract_sound.py - the attract sound's lowering in MK3, UMK3 and Open Ice
#  (OSD: Sound Options, "Attract Sound": Default / Always On)
#
#  The games play their attract mode with sound (the Attract Sound DIP), and
#  after a while the sound is lowered for good (silenced until a coin goes
#  in): the attract process counts its passes and, when the count runs out,
#  sets the sound off flag the sound command routine reads first (a word of
#  main RAM; the routine sends nothing while it is not 0).
#
#  MK3 and UMK3: the attract process runs its screens in a loop of four
#  passes (MK3) or three (UMK3: MOVK 3,A0 starts the count) and, when the
#  count runs out, stops every sound and sets the flag:
#
#      MMFM  A12,A0              the loop counter, from the stack
#      DSJ   A0,top              next pass while the count lasts (0D80 d)
#      [MOVE A0,-*SP]            (MK3)
#      CALLA stop sounds         the sound command routine, command 0
#      MOVK  1,A0
#      MOVE  A0,@flag            the sound off flag
#      ...
#      JR    top
#
#  MAME's cheat "Attract Mode Volume Never Decreases" (MK3 rev 2.1; the Y
#  Unit core has the same one for its games) turns the DSJ into JR (C000, the
#  displacement is the same), so the count never runs out. The option does the
#  same for every MK3 and UMK3 set: the board (rtl/wunit_cheat.sv) returns
#  the new word for the instruction fetch of the DSJ while the option is on,
#  as the Cheats menu's ROM units do, so the ROM's checksums see the program
#  unchanged.
#
#  Open Ice: the attract process (a process data word, *A13(100h), is its
#  pass counter) sets the flag after the fifth pass:
#
#      MOVE  *A13(100h),A14 / INC A14 / MOVE A14,*A13(100h)
#      CMPI  4,A14
#      JRLS  go on               (C200 d: the count is 4 or less)
#      MOVK  1,A14
#      MOVE  A14,@flag           the sound off flag
#  go on:
#
#  and the option makes the JRLS a JR (C000, the same displacement), so the
#  flag is never set there. (The flag is also set when an attract mode
#  starts and cleared again if the Attract Sound DIP is on; that is the DIP's
#  business, not touched.) Rampage World Tour has the same sound command
#  routine but nothing that sets its flag, NBA Hangtime, Maximum Hangtime
#  and WWF WrestleMania have none of the two (and no Attract Sound DIP).
#
#  scan() finds the sites in a program ROM: for MK3 and UMK3 the MMFM, a DSJ
#  on A0 (or, in the Plus Beta II hack's own copy of the routine, DEC A0 /
#  JRNE), the CALLA, and the flag's store; for Open Ice the compare, the
#  branch and the flag's store; in both the flag's address must be the word
#  the sound command routine tests (MK3: 098F F800 05A0 flag CB10 ...; Open
#  Ice: 05AE flag CBxx 05AE last 480E CAxx ...). mra_gen.py puts the units
#  in the MRA's configuration bytes 18-27, five bytes each: the word's index
#  in the program ROM (3 bytes, low first), the word it becomes (2 bytes).
#
#  Usage:
#    attract_sound.py PROGRAM.BIN [...]   the sites of each program ROM
#                                         (1 MB images, as tools/wunit_roms.py
#                                         builds them)
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import struct
import sys

FAMILIES = ("mk3", "umk3", "openice")   # the sets (mra_gen.py's families) that have the option
JRUC = 0xC000                       # JR (unconditional), 16-bit displacement
MAX_UNITS = 2                       # config bytes 18-27
UNIT_BYTES = 5


def _words(prog):
    n = len(prog) // 2
    return struct.unpack("<%dH" % n, prog[:n * 2])


def mute_flag(w):
    """The sound off flag's bit address: the word the sound command routine
    reads first, MMTM SP,A0-A4 / MOVE @flag,A0,0 / JRNE exit (None: not found
    exactly once)"""
    found = set()
    for i in range(len(w) - 6):
        if w[i] == 0x098F and w[i + 1] == 0xF800 and w[i + 2] == 0x05A0 and w[i + 5] == 0xCB10:
            found.add(w[i + 3] | (w[i + 4] << 16))
    return found.pop() if len(found) == 1 else None


def mute_flag_oi(w):
    """Open Ice's sound off flag: the word its sound command routine reads
    first, MOVE @flag,A14 / JRNE exit / MOVE @last,A14 / CMP A0,A14 / JREQ
    exit (None: not found, or not one flag)"""
    found = set()
    for i in range(len(w) - 9):
        if (w[i] == 0x05AE and (w[i + 3] & 0xFF00) == 0xCB00 and w[i + 4] == 0x05AE
                and w[i + 7] == 0x480E and (w[i + 8] & 0xFF00) == 0xCA00):
            found.add(w[i + 1] | (w[i + 2] << 16))
    return found.pop() if len(found) == 1 else None


def scan_openice(w):
    """Open Ice: [(word index, new word, original word)] of the pass count's
    JRLS (CMPI 4,A14 / JRLS / MOVK 1,A14 / MOVE A14,@flag)"""
    flag = mute_flag_oi(w)
    if flag is None:
        return []
    out = []
    for i in range(len(w) - 8):
        if (w[i] == 0x0B4E and w[i + 1] == 0xFFFB and w[i + 2] == 0xC200 and w[i + 4] == 0x182E
                and w[i + 5] == 0x058E and (w[i + 6] | (w[i + 7] << 16)) == flag):
            out.append((i + 2, JRUC, w[i + 2]))
    return out


def scan(prog):
    """[(word index in the program ROM, new word, original word)] of the
    sites in a program ROM (1 MB image), in address order: MK3 and UMK3 the
    count's DSJ (or DEC A0 / JRNE), Open Ice the count's JRLS, replaced by a
    jump that is always taken"""
    w = _words(prog)
    out = scan_openice(w)
    if out:
        return out
    flag = mute_flag(w)
    if flag is None:
        return []
    for i in range(len(w) - 14):
        if w[i] != 0x09AC or w[i + 1] != 0x0001:
            continue
        # MMFM A12,A0 then DSJ A0,top / [MOVE A0,-*SP] / CALLA x / MOVK 1,A0 / MOVE A0,@flag
        if w[i + 2] == 0x0D80:
            j = i + 4
            if w[j] == 0xA20F:
                j += 1
            if w[j] == 0x0D5F and w[j + 3] == 0x1820 and w[j + 4] == 0x0580 and w[j + 5] | (w[j + 6] << 16) == flag:
                out.append((i + 2, JRUC, w[i + 2]))
        # DEC A0 / JRNE top (long) then the same
        elif w[i + 2] == 0x1420 and w[i + 3] == 0xCB00:
            j = i + 5
            if w[j] == 0x0D5F and w[j + 3] == 0x1820 and w[j + 4] == 0x0580 and w[j + 5] | (w[j + 6] << 16) == flag:
                out.append((i + 3, JRUC, w[i + 3]))
    return out


def config(prog):
    """The configuration bytes 18-27 for a program ROM (bytes, 10; all zero:
    none found, or more loops than the board takes)"""
    sites = scan(prog)
    if not sites or len(sites) > MAX_UNITS:
        return bytes(MAX_UNITS * UNIT_BYTES)
    b = bytearray()
    for wi, new, _ in sites:
        b += bytes([wi & 0xFF, (wi >> 8) & 0xFF, wi >> 16, new & 0xFF, new >> 8])
    return bytes(b.ljust(MAX_UNITS * UNIT_BYTES, b"\0"))


def main(argv):
    if not argv:
        print("usage: attract_sound.py PROGRAM.BIN [...]", file=sys.stderr)
        return 1
    for f in argv:
        prog = open(f, "rb").read()
        sites = scan(prog)
        print(f, ": ", end="")
        if not sites:
            print("none")
        else:
            print(", ".join("byte %#x %04X -> %04X" % (wi * 2, old, new) for wi, new, old in sites))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
