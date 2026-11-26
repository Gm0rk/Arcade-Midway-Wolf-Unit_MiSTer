#!/usr/bin/env python3
# ============================================================================
#  finish_ready.py - when the fighters are ready for a finishing move
#  (MK3, UMK3; Build 89)
#
#  The core's finishing move player (rtl/wunit_finish.sv) used to enter the
#  move as soon as FINISH HIM came up with the winner at the move's distance.
#  FINISH HIM comes up 2 to 4 frames after the last hit, while the loser is
#  still knocked back (after an uppercut for about 95 frames, flying across
#  the stage), so the move went in before the loser was standing dizzy, at a
#  distance the loser was only passing through, and the game took it as an
#  ordinary attack. From Build 89 the player follows what both fighters'
#  processes are doing, as the T Unit core's Mortal Kombat II player does:
#
#    - the loser stands dizzy: its process sleeps a frame at a time in the
#      dizzy loop until FINISH HIM is over,
#          MOVI 1,A0 ; CALLA sleep ; <here> CALLA x ;
#          MOVE @finish_him,A0,0 ; CMPI 3,A0 ; JREQ loop ;
#          MOVE @y,A0,0 ; JRNE loop
#    - the winner stands: its process sleeps in the stance loop, which reads
#      the controls each frame (walking, blocking, crouching and attacks are
#      other loops),
#          MOVI 1,A0 ; CALLA sleep ; <here> CALLR a ; JRC b ; CALLR c ;
#          BTST 3,A0 ; JRNE d ; BTST 2,A0 ; JRNE e ; BTST 0,A0
#
#  A process's resume address (where it goes on after its sleep) is in its
#  process block's words 0Eh-0Fh; the fighter's process is player block words
#  4-5 (the player blocks: tools/finishing_moves.py). <here> is that address.
#  Both loops are found here by their code, one of each in every set (UMK3
#  Plus changes the stance loop after its third test; the pattern stops
#  before it), and checked in MAME 0.289: the processes logged frame by frame
#  through FINISH HIMs ended by a punch, a sweep and an uppercut, in every
#  stock set.
#
#    set        dizzy     stance
#    umk3       FFB5DC70  FF81FC00     (UMK3 Plus: the same)
#    umk3r11    FFB5D5F0  FF81FBE0
#    umk3r10    FFB5D3B0  FF81FBE0
#    mk3        FFAAB110  FF81C580
#    mk3r20     FFAAA770  FF81C500
#    mk3r10     FFA83AB0  FF81C7A0     (p4.0: the same)
#
#  MRA config bytes 1056-1063 (MK3, UMK3; the configuration grows from 1056
#  bytes to 1064): the dizzy address's word index in the program ROM (19
#  bits, 3 bytes low byte first), the stance address's (3 bytes), 2 bytes 0.
#  Zeros (an older MRA, a set without the loops): the player starts as it
#  did, at the distance only.
#
#    finish_ready.py PROGRAM.BIN       the two addresses and the config bytes
#    finish_ready.py --check A.BIN ..  the table above against the images
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================
import struct
import sys

ROM_BASE = 0xFF800000          # the program ROM's first bit address
CFG_AT = 1056                  # the config bytes' place in the MRA's configuration
KNOWN = {                      # measured in MAME (see above)
    "umk3": (0xFFB5DC70, 0xFF81FC00), "umk3p": (0xFFB5DC70, 0xFF81FC00),
    "umk3r11": (0xFFB5D5F0, 0xFF81FBE0), "umk3r10": (0xFFB5D3B0, 0xFF81FBE0),
    "mk3": (0xFFAAB110, 0xFF81C580), "mk3r20": (0xFFAAA770, 0xFF81C500),
    "mk3r10": (0xFFA83AB0, 0xFF81C7A0), "mk3p40": (0xFFA83AB0, 0xFF81C7A0),
}


class NoLoops(Exception):
    pass


def words(prog):
    n = min(len(prog), 0x100000) // 2
    return struct.unpack("<%dH" % n, prog[:n * 2])


def find(prog):
    """(dizzy, stance): the resume addresses (bit addresses) of the two loops"""
    w = words(prog)
    diz, st = [], []
    for i in range(len(w) - 20):
        # MOVI 1,A0 ; CALLA sleep
        if not (w[i] == 0x09C0 and w[i + 1] == 0x0001 and w[i + 2] == 0x0D5F):
            continue
        # CALLA x ; MOVE @fh,A0,0 ; CMPI 3,A0 ; JREQ loop ; MOVE @y,A0,0 ; JRNE loop
        if (w[i + 5] == 0x0D5F and w[i + 8] == 0x05A0 and w[i + 10] == 0x0106 and w[i + 11] == 0x0B40
                and w[i + 12] == 0xFFFC and w[i + 13] == 0xCAF2 and w[i + 14] == 0x05A0
                and w[i + 16] == 0x0106 and w[i + 17] == 0xCBEE):
            diz.append(i + 5)
        # CALLR a ; JRC b ; CALLR c ; BTST 3,A0 ; JRNE d ; BTST 2,A0 ; JRNE e ; BTST 0,A0
        if (w[i + 5] == 0x0D3F and w[i + 7] == 0xC800 and w[i + 9] == 0x0D3F and w[i + 11] == 0x1F80
                and w[i + 12] == 0xCB00 and w[i + 14] == 0x1FA0 and w[i + 15] == 0xCB00 and w[i + 17] == 0x1FE0):
            st.append(i + 5)
    if len(diz) != 1 or len(st) != 1:
        raise NoLoops(f"{len(diz)} dizzy loops, {len(st)} stance loops")
    return ROM_BASE + diz[0] * 16, ROM_BASE + st[0] * 16


def config(prog):
    """MRA config bytes 1056-1063"""
    out = b""
    for a in find(prog):
        i = (a - ROM_BASE) >> 4
        out += bytes([i & 0xFF, (i >> 8) & 0xFF, (i >> 16) & 7])
    return out + b"\0\0"


def main():
    a = sys.argv[1:]
    if a and a[0] == "--check":
        bad = 0
        for p in a[1:]:
            name = p.replace("\\", "/").split("/")[-1].split(".")[0]
            got = find(open(p, "rb").read())
            want = KNOWN.get(name)
            ok = want is None or got == want
            bad += not ok
            print(f"{name}: dizzy {got[0]:08X} stance {got[1]:08X}" + ("" if want is None else " OK" if ok else
                  f" (measured {want[0]:08X} {want[1]:08X})"))
        sys.exit(1 if bad else 0)
    if len(a) == 1:
        prog = open(a[0], "rb").read()
        d, s = find(prog)
        print(f"dizzy {d:08X}, stance {s:08X}; config bytes {CFG_AT}-{CFG_AT + 7}: "
              + " ".join(f"{b:02X}" for b in config(prog)))
        return
    print("usage: finish_ready.py PROGRAM.BIN | --check PROGRAM.BIN ...")
    sys.exit(2)


if __name__ == "__main__":
    main()
