#!/usr/bin/env python3
# ============================================================================
#  pal_ring.py - where an MK3 / UMK3 program keeps its palette ring's pointers
#
#  The game queues palette changes in a ring of 32 entries of 64 bits (the
#  palette's address, the colour index, the count) and the display interrupt
#  copies them into palette RAM. The add routine stores an entry and moves the
#  "in" pointer:
#
#      MOVE  @IN,A3,1          07A3 lo hi
#      MOVE  A0,*A3+,1         9203
#      MOVE  A1,*A3+,0         9023
#      MOVE  A2,*A3+,0         9043
#      CMPI  END,A3            0B63 ~lo ~hi      (END: the ring's end = OUT)
#
#  and the "out" pointer sits right after the ring (END), the "in" pointer 20h
#  bits further. Taking 32 entries before the interrupt empties it wraps the
#  ring to empty and every change queued since is lost (wrong colours).
#  MAME slows the CPU at every write of UMK3's pointers (umk3_palette_hack_w,
#  bit addresses 0106A060-0106A09F) and the core does the same
#  (rtl/midway_wunit.sv). UMK3 rev 1.1 / 1.2 and every hack built on them
#  but WaveNet have the pointers there (rev 1.0 at 0106A050 / 0106A070: MAME's
#  range catches its in pointer); WaveNet moved its RAM and keeps them at
#  010869A0 / 010869C0.
#
#  config(prog) gives MRA config bytes 1070-1073 (Build 114): the main RAM
#  word of the out pointer (its bit address - 01000000h, >> 4), 3 bytes low
#  first, then a 0, for a program whose pointers are outside MAME's range;
#  b"" when MAME's range already covers them (the core's default, 06A06h).
#
#      python3 tools/pal_ring.py PROGRAM.BIN [...]   prints each one's ring
# ============================================================================
import struct
import sys

ADD = struct.pack("<3H", 0x9203, 0x9023, 0x9043)
RAM = 0x01000000
MAME_LO, MAME_HI = 0x0106A060, 0x0106A09F      # umk3_palette_hack_w
DEFAULT_WORD = 0x06A06                          # the core's default (rtl/midway_wunit.sv)
CFG_AT = 1070


class NoRing(Exception):
    pass


def find(prog):
    """(out, in, start): the bit addresses of the ring's out and in pointers
    and of its first entry, from the add routine (the only one in the
    program)"""
    hits = []
    i = prog.find(ADD)
    while i >= 0:
        hits.append(i)
        i = prog.find(ADD, i + 1)
    if len(hits) != 1:
        raise NoRing(f"{len(hits)} palette ring add routines")
    i = hits[0]
    op, lo, hi = struct.unpack_from("<3H", prog, i - 6)
    cop, clo, chi = struct.unpack_from("<3H", prog, i + 6)
    if op != 0x07A3 or cop != 0x0B63:
        raise NoRing("the add routine is not MOVE @IN,A3,1 / ... / CMPI END,A3")
    inp = lo | hi << 16
    end = ~(clo | chi << 16) & 0xFFFFFFFF
    if inp != end + 0x20:
        raise NoRing(f"in pointer {inp:08X} is not 20h after out {end:08X}")
    return end, inp, end - 0x800


def word(prog):
    """the main RAM word the core charges the penalty from (four words)"""
    out, inp, _ = find(prog)
    if MAME_LO <= out <= MAME_HI or MAME_LO <= inp <= MAME_HI:
        return DEFAULT_WORD
    return (out - RAM) >> 4


def config(prog):
    """MRA config bytes 1070-1073, or b"" for MAME's place"""
    w = word(prog)
    if w == DEFAULT_WORD:
        return b""
    return bytes([w & 0xFF, (w >> 8) & 0xFF, w >> 16, 0])


def main():
    for path in sys.argv[1:]:
        prog = open(path, "rb").read()
        try:
            out, inp, start = find(prog)
        except NoRing as e:
            print(f"{path}: {e}")
            continue
        c = config(prog)
        print(f"{path}: ring {start:08X}-{out - 1:08X}, out @{out:08X}, in @{inp:08X}; "
              f"core word {word(prog) | 0x100000:07X}; MRA bytes {CFG_AT}: {c.hex(' ').upper() if c else 'none (MAME place)'}")


if __name__ == "__main__":
    main()
