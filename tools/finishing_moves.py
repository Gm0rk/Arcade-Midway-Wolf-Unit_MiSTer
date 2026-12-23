#!/usr/bin/env python3
# ============================================================================
#  finishing_moves.py - the finishing moves of the MK3 / UMK3 program ROMs
#
#  The core's finishing move player (rtl/wunit_finish.sv) enters a picked
#  move on the winner's controls. Its programs (rtl/wunit_finish_moves.vh)
#  come from the games' own move tables, read here out of the program ROM:
#
#    - a button event (press of HP LP BL HK LK RN U D L R, release of HP LP
#      BL HK LK RN) is looked up in a table of 32-bit pointers, one list per
#      event, one entry per character (found by the dispatch code:
#          MOVI press,A4 ; MOVE A3,A3 ; JRNE +3 ; MOVI release,A4
#      ), each pointing at a stub that loads the character's move table
#      (MOVI table,A14) and joins the matcher
#    - a move table entry is 22 words: the buttons allowed to be held as it
#      fires (P1, P2 masks of the IN1:IN0 word), a type, a condition routine
#      (distance, round, ...), the move's handler, the frames the sequence
#      may take, then the sequence twice (facing right, facing left): codes
#      0-5 HP LP BL HK LK RN in the button history, 6-9 U D L R in the
#      joystick history, newest first, 0 ends
#    - the finishing moves are the entries whose handler is shared by many
#      characters: by type 3 the Mercy, 6 Friendship, 7 Babality, 4/5
#      Animality; the Stage Fatality's condition first reads the stage
#      (MOVE @stage,A0,0 ; JREQ ; CMPI ...); the two most common type 2
#      handlers are Fatality 1 and 2 (in address order)
#    - a condition that starts with MOVI m,A0 ; MOVI m',A1 ; CALL to the
#      exact-buttons check wants exactly those buttons held as the move
#      fires; one that starts with a call to a joystick check (BTST n,A0 on
#      the joystick bits) wants that direction held
#
#  From that, each move becomes a program for the player: the sequence
#  tapped (4 frames each, 4 apart) and the firing input; Block held through
#  a joystick sequence with Up in it (so the fighter does not jump), let go
#  before the end where the move does not allow it held; a released
#  button held 66 frames before its sequence (the Mercy wants Run held 48);
#  buttons and directions the condition wants held, held. tools/lua/
#  finishing_moves.lua plays every program in MAME at each distance; the
#  distances in WHERE below are what it measured.
#
#  Direct finishers (Build 47). Typing a sequence takes the game's own
#  matcher a few frames and some moves are fussy about the timing. The
#  matcher (the routine every character's stub joins, one entry of the
#  move table after another) reads the entry's frame limit (word 9, the
#  22 words' offset 90h) first, and takes the entry as matched at once
#  when it is 0: no sequence to compare (the games have a dozen such
#  entries, single-button moves). The core can read a program ROM word as
#  0 (rtl/midway_wunit.sv's read patch); while a finishing move's program
#  plays it does that for the picked move's limit word, so the move needs
#  only its firing button (hold the buttons its condition wants, tap the
#  firing one three times, or hold and let go of a released one). The
#  game still runs the entry's condition (FINISH HIM, distance, the loser's
#  state), so a call at the wrong moment is refused as it was. Where the
#  limit words are goes to the core in the MRA (config bytes 15 on:
#  flags, the 64 K word window, then one 16-bit offset for each character
#  and slot, 0 none); the program is `DIRECT n, direct steps, END, the
#  sequence, END` and the sequence is the fallback if the set has no site.
#  `finishing_moves.py --sites PROGRAM.BIN mk3|umk3` lists a set's sites,
#  `--check-direct PROGRAM.BIN mk3|umk3` re-derives them and the matcher
#  from the disassembly (tools/tms34010_dis.py).
#
#  The games have two tables: UMK3 (all revisions) and MK3 2.0 / 2.1 share
#  one (MK3 has its first 15 characters, and Kano a second way into his
#  Animality, not used), MK3 1.0 and the p4.0 chip set have their own
#  (other fatalities, one Stage Fatality for everybody, no Babalities).
#  mra_gen.py writes which one a set has into config byte 14. UMK3 Plus's
#  tables have 8 moves UMK3's lack (Ermac's Animality, Friendship and
#  Babality, Classic Sub-Zero's Fatality 2, Friendship and Babality, Human
#  Smoke's Fatality 1 and Friendship): the core has them as a table 3 that
#  only UMK3 Plus uses (Build 74; PLUS_WHERE, rom_extras()), direct only,
#  with the OSD lines for them shown only on Plus (mask bit 4).
#
#  Usage:
#    finishing_moves.py PROGRAM.BIN mk3|umk3   the image's moves, the table
#                                              it matches
#    finishing_moves.py --write UMK3.BIN MK3R10.BIN UMK3P.BIN
#                                              write rtl/wunit_finish_moves.vh
#                                              and the OSD lines in the top
#                                              level (Arcade-Midway-Wolf-Unit.sv)
#    finishing_moves.py --check                the OSD page against the
#                                              programs and the labels
#    finishing_moves.py --check-edges UMK3.BIN MK3R10.BIN UMK3P.BIN
#                                              the exact windows (EXACT) against
#                                              the images' condition routines
#    finishing_moves.py --check-plus UMK3.BIN PLUS.BIN
#                                              UMK3 Plus's move conditions and
#                                              distance windows against UMK3's
#                                              (PLUS_CLOSE, the core's Plus gate)
#    finishing_moves.py --windows DIR SET TABLE [--old DIR] [--write]
#                                              what a sweep (--mame ... --dists
#                                              30,40,..,310 under DIR) says
#                                              WHERE should be for TABLE: the
#                                              moves whose window differs
#    finishing_moves.py --list                 the core's moves
#    finishing_moves.py --mame WTUNIT ROMDIR SET OUTDIR [--winner 1|2]
#        [--chars N,..] [--slots N,..] [--dists D,..|label]
#        [--rtl sim/finish/obj_dir/Vwunit_finish [--cfg MRA_CONFIG_FILE]]
#                                              play the moves in MAME (MAME's
#                                              wtunit binary, a set of SETS):
#                                              at each distance, or at each
#                                              end of WHERE and its middle
#                                              (label); --rtl plays what the
#                                              core's player puts out, --cfg
#                                              (an MRA's 1056 configuration
#                                              bytes in a file) with that
#                                              MRA's direct finishers: the
#                                              move's frame limit ROM word
#                                              reads 0 while the player's
#                                              patch is on
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import os
import re
import struct
import sys

ROM_BIT = 0xFF800000            # 34010 bit address of the program ROM's byte 0
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = os.path.join(REPO, "Arcade-Midway-Wolf-Unit.sv")
VH = os.path.join(REPO, "rtl", "wunit_finish_moves.vh")
FIN = os.path.join(REPO, "rtl", "wunit_finish.sv")

# the game's character numbers
CHARS = ["Kano", "Sonya", "Jax", "Nightwolf", "Sub-Zero", "Stryker", "Sindel", "Sektor", "Cyrax",
         "Kung Lao", "Kabal", "Sheeva", "Shang Tsung", "Liu Kang", "Smoke", "Kitana", "Jade",
         "Mileena", "Scorpion", "Reptile", "Ermac", "Classic Sub-Zero", "Human Smoke"]
NCHAR = {"mk3": 15, "umk3": 23}
SLOTS = ["Fatality 1", "Fatality 2", "Stage Fatality", "Animality", "Friendship", "Babality", "Mercy"]
MERCY = 6
# The order the OSD page and the Move List list a fighter's moves in (Build 56,
# the T-Unit core's by type): the Fatalities (1, 2), the Stage Fatality,
# Friendship, Babality, the Mercy, and last the Animality (it needs a Mercy
# in the same round first). Slot numbers as SLOTS.
TYPE_ORDER = [0, 1, 2, 4, 5, MERCY, 3]
TABLES = {1: "UMK3, MK3 2.x", 2: "MK3 1.x", 3: "UMK3 Plus's own moves"}
HOLDW = 66                      # frames a released button is held before its sequence
BLOCK_HELD = ("HP", "LP", "HK", "LK")   # a direct release of these is held with Block (Build 85)

CODE = {0: "HP", 1: "LP", 2: "BL", 3: "HK", 4: "LK", 5: "RN", 6: "U", 7: "D", 8: "L", 9: "R"}
EVENT = ["HP", "LP", "BL", "HK", "LK", "RN", "U", "D", "L", "R"]
MASK = {"HP": 0x10, "BL": 0x20, "HK": 0x40, "LP": 0x10000, "LK": 0x20000, "RN": 0x40000}
DIR = {"L": "B", "R": "F"}      # facing right
JOY = ("U", "D", "L", "R")

# the step encoding (rtl/wunit_finish.sv): [15:13] op, [9:0] U D F B HP LP HK LK BL RN
INPUT_BIT = {"U": 9, "D": 8, "F": 7, "B": 6, "HP": 5, "LP": 4, "HK": 3, "LK": 2, "BL": 1, "RN": 0}
OP_TAP, OP_HOLD, OP_REL, OP_WAIT, OP_TIME, OP_DIRECT, OP_READY = 1, 2, 3, 4, 5, 6, 7
READY = "rdy"                   # the READY step (Build 89; see direct_program())
PROG_ROM = 2048                 # the player's step ROM (11-bit program counter)
PRE = 16                        # frames a direct move waits before its firing input
TAPS = 3                        # times a direct press is tapped (it stops at the first the game takes)
LIM_WORD = 9                    # the entry's frame limit, in words from its start


class NoMatch(Exception):
    pass


class Rom:
    def __init__(self, rom):
        self.w = struct.unpack("<%dH" % (len(rom) // 2), rom[:len(rom) // 2 * 2])
        hits = []
        w = self.w
        # MOVI press,A4 ; MOVE A3,A3 ; JRNE +3 ; MOVI release,A4 -- or, where a
        # hack moved the loads (UMK3 Plus), a JA to code that does the MOVI
        # and jumps back
        for i in range(len(w) - 8):
            if w[i] in (0x09E4, 0xC080) and w[i + 3] == 0x4C63 and w[i + 4] == 0xCB03 and w[i + 5] in (0x09E4, 0xC080):
                a, b = self.a4_load(i), self.a4_load(i + 5)
                if a and b:
                    hits.append((a, b))
        if len(hits) != 1:
            raise NoMatch(f"move dispatch: {len(hits)} matches")
        self.press, self.release = hits[0]
        # the matcher: where most of the stubs (MOVI table,A14 ; JR) go
        from collections import Counter
        c = Counter()
        for i in range(len(w) - 5):
            if w[i] == 0x09EE and w[i + 3] == 0xC000:
                c[self.jump_target(i + 3)] += 1
        self.matcher = c.most_common(1)[0][0] if c else None

    def jump_target(self, i):
        """where the JR / JA at word i goes"""
        w = self.w
        if w[i] == 0xC000:
            d = w[i + 1] - (0x10000 if w[i + 1] & 0x8000 else 0)
            return (ROM_BIT + i * 16 + 32 + d * 16) & 0xFFFFFFFF
        if w[i] == 0xC080:
            return w[i + 1] | (w[i + 2] << 16)
        return None

    def a4_load(self, i):
        """the value the MOVI at word i puts in A4; behind a JA, the first
        MOVI ...,A4 of the code it goes to"""
        w = self.w
        if w[i] == 0x09E4:
            return w[i + 1] | (w[i + 2] << 16)
        j = ((w[i + 1] | (w[i + 2] << 16)) - ROM_BIT) // 16
        if not 0 <= j < len(w) - 16:
            return None
        for k in range(j, j + 14):
            if w[k] == 0x09E4:
                return w[k + 1] | (w[k + 2] << 16)
        return None

    def i(self, bit):
        return (bit - ROM_BIT) // 16

    def ok(self, bit, n=1):
        return 0 <= self.i(bit) and self.i(bit) + n < len(self.w) and bit % 16 == 0

    def d32(self, bit):
        i = self.i(bit)
        return self.w[i] | (self.w[i + 1] << 16)

    def table_of(self, stub):
        """the move table a character's stub loads into A14, and whether the
        stub then joins the matcher everybody else does (0, False: none)"""
        if not self.ok(stub, 16):
            return None, False
        i = self.i(stub)
        for k in range(12):
            if self.w[i + k] == 0x09EE:
                return (self.w[i + k + 1] | (self.w[i + k + 2] << 16),
                        self.jump_target(i + k + 3) == self.matcher)
        return None, False

    def entries(self):
        out = []
        for kind, disp, events in (("press", self.press, 10), ("release", self.release, 6)):
            for ev in range(events):
                lst = self.d32(disp + 32 * ev)
                for c in range(len(CHARS)):
                    if not self.ok(lst + 32 * c, 2):
                        continue
                    stub = self.d32(lst + 32 * c)
                    t, std = self.table_of(stub) if stub else (None, False)
                    n = 0
                    while t is not None and self.ok(t, 22) and self.d32(t) != 0 and n < 40:
                        e = self.w[self.i(t):self.i(t) + 22]
                        out.append(dict(kind=kind, event=ev, char=c, addr=t, std=std, m0=e[0] | (e[1] << 16), type=e[4],
                                        cond=e[5] | (e[6] << 16), hnd=e[7] | (e[8] << 16), lim=e[9],
                                        seq=e[10:16], seq_left=e[16:22]))
                        t += 0x160
                        n += 1
        return out

    def is_stage_cond(self, c):
        if not self.ok(c, 5):
            return False
        i = self.i(c)
        # MOVE @stage,A0 (UMK3 Plus: a JA to its own check that does the same
        # and comes back) ; JREQ ; CMPI
        return self.w[i] in (0x05A0, 0xC080) and (self.w[i + 3] >> 8) == 0xCA and self.w[i + 4] == 0x0B40

    def call_target(self, at):
        """target of the CALLR / JR (long) / CALLA / JA at `at`, else None"""
        i = self.i(at)
        op = self.w[i]
        if op in (0x0D3F, 0xC000):
            d = self.w[i + 1] - (0x10000 if self.w[i + 1] & 0x8000 else 0)
            return (at + 0x20 + d * 16) & 0xFFFFFFFF
        if op in (0x0D5F, 0xC080):
            return self.w[i + 1] | (self.w[i + 2] << 16)
        return None

    def never(self, c):
        """the condition can never pass: no path from it reaches SETC (it
        follows the few instructions condition routines use; anything else
        counts as a pass)"""
        seen = set()
        todo = [c]
        while todo:
            a = todo.pop()
            while True:
                if a in seen or not self.ok(a, 3):
                    break
                seen.add(a)
                w = self.w[self.i(a)]
                nxt = []
                if w == 0x0DE0:                                   # SETC
                    return False
                if w in (0x0960, 0x0320):                         # RETS, CLRC
                    if w == 0x0960:
                        break
                    size = 1
                elif w in (0x0D5F, 0x0D3F):                       # CALLA, CALLR
                    size = 3 if w == 0x0D5F else 2
                elif (w & 0xFFF0) in (0x09E0, 0x05A0, 0x07A0, 0x0B60) or (w & 0xFFE0) == 0x0B80:
                    size = 3                                      # MOVI L, MOVE @, CMPI L, ANDI
                elif (w & 0xFFF0) in (0x09C0, 0x0B40) or (w & 0xFE00) == 0xB400 or (w & 0xFE00) == 0xB600:
                    size = 2                                      # MOVI W, CMPI W, MOVE *Rs(d)
                elif (w & 0xF000) == 0xC000:                      # jumps
                    cond = (w >> 8) & 15
                    lo = w & 0xFF
                    if lo == 0x00:
                        d = self.w[self.i(a) + 1]
                        t, size = (a + 0x20 + (d - (0x10000 if d & 0x8000 else 0)) * 16) & 0xFFFFFFFF, 2
                    elif lo == 0x80:
                        t, size = self.d32(a + 16), 3
                    else:
                        t, size = (a + 0x10 + (lo - (0x100 if lo & 0x80 else 0)) * 16) & 0xFFFFFFFF, 1
                    if cond == 0:
                        a = t
                        continue
                    nxt.append(t)
                elif (w & 0xFC00) in (0x1C00, 0x4800, 0x4C00, 0x1800, 0x1000, 0x1400) or w in (0x01E0, 0x01C0):
                    size = 1                                      # BTST K, CMP, MOVE Rs,Rd, MOVK, ADDK, SUBK, PUSHST, POPST
                else:
                    return False
                todo += nxt
                a += size * 16
        return True

    def held_exact(self, c):
        """buttons the condition wants held (exactly) as the move fires"""
        if not self.ok(c, 8):
            return 0
        i = self.i(c)
        w = self.w
        if w[i] != 0x09E0 or w[i + 3] != 0x09E1:
            return 0
        t = self.call_target(c + 0x60)
        # the check: MOVE @p1obj,A4,1 ; CMP A4,A8 ; JREQ +1 ; MOVE A1,A0 ;
        # CALLR buttons ; CMP A2,A0 ; JRNE
        if t is None or not self.ok(t, 8):
            return 0
        j = self.i(t)
        if w[j + 3:j + 7] != (0x4888, 0xCA01, 0x4C20, 0x0D3F) or w[j + 8] != 0x4840:
            return 0
        return (w[i + 1] | (w[i + 2] << 16)) & 0x00070070

    def timed(self, c):
        """the condition first checks how long the button was held (Build 89):
        MOVI stamp,A0 ; CALLA elapsed ; CMPI n,A1 (the game's press time of the
        button, the frames since)"""
        if not self.ok(c, 8):
            return True
        i = self.i(c)
        w = self.w
        return w[i] == 0x09E0 and w[i + 3] == 0x0D5F and w[i + 6] == 0x0B41

    def held_dir(self, c):
        """a direction the condition wants held as the move fires"""
        if not self.ok(c, 3) or self.w[self.i(c)] != 0x0D5F:
            return None
        t = self.call_target(c)
        if t is None or not self.ok(t, 4):
            return None
        j = self.i(t)
        b = self.w[j + 2]
        # CALLR joystick bits ; BTST n,A0 ; JRNE
        if self.w[j] != 0x0D3F or (b & 0xFC1F) != 0x1C00 or (self.w[j + 3] >> 8) != 0xCB:
            return None
        return {0: "U", 1: "D", 2: "B", 3: "F"}.get(31 - ((b >> 5) & 31))


def classify(rom, ents):
    """{handler: slot} for the finishing moves"""
    from collections import Counter
    hm = {}
    def top(es, n=1):
        c = Counter(e["hnd"] for e in es if e["hnd"] not in hm)
        return [h for h, k in c.most_common(n) if k >= 3]
    for h in top([e for e in ents if e["type"] == 3]):
        hm[h] = MERCY
    for h in top([e for e in ents if rom.is_stage_cond(e["cond"])]):
        hm[h] = 2
    for t, slot in ((6, 4), (7, 5)):
        for h in top([e for e in ents if e["type"] == t]):
            hm[h] = slot
    for h in top([e for e in ents if e["type"] in (4, 5)]):
        hm[h] = 3
    for k, h in enumerate(sorted(top([e for e in ents if e["type"] == 2], 2))):
        hm[h] = k
    return hm


def codes(ws):
    s = []
    for x in ws:
        if x == 0:
            break
        s.append(CODE.get(x, "?"))
    return list(reversed(s))


PERIOD = 8                      # frames from one tap to the next
FAST = {6: "t:3/3", 4: "t:2/2"} # shorter taps, for sequences that need them


def before(e):
    """the sequence's inputs before the firing one"""
    s = codes(e["seq"])
    trig = EVENT[e["event"]]
    joy = bool(s) and s[0] in JOY
    if e["kind"] == "press" and s and (joy == (trig in JOY)) and s[-1] == trig:
        s = s[:-1]
    return s


def period(e):
    """the tap period the entry's time limit allows: the frames from its
    first input to the firing one (a release fires at the end of the last
    gap)"""
    for p in (PERIOD, 6, 4):
        if p * len(before(e)) <= e["lim"]:
            return p
    return None


def slack(e):
    """frames the entry's time limit leaves over its sequence"""
    p = period(e)
    return -1 if p is None else e["lim"] - p * len(before(e))


def delay(e, earlier):
    """frames to wait before the firing input so that no earlier entry of
    the same table (checked first) takes the sequence's tail as its own:
    an earlier entry whose sequence is a tail of this one's fires only if
    the input comes within its time limit"""
    s = codes(e["seq"])
    p = period(e)
    d = 0
    for x in earlier:
        t = codes(x["seq"])
        if not t or len(t) > len(s) or s[len(s) - len(t):] != t or (x["m0"] & e["m0"] & 0x00070070) == 0:
            continue
        # x's first matched input is tapped p * len(before(x)) before the firing one
        d = max(d, x["lim"] - p * len(before(x)) + 3)
    return d


def program(rom, e, wait=0):
    """the player's program for a move table entry (facing right)"""
    fast = [FAST[period(e)]] if period(e) != PERIOD else []
    s = codes(e["seq"])
    trig = EVENT[e["event"]]
    if e["kind"] == "release":
        return " ".join([READY] + fast + [f"hold:{trig}", f"w:{HOLDW}"] + [DIR.get(x, x) for x in s] + [f"rel:{trig}"])
    joy = bool(s) and s[0] in JOY
    # the history the sequence is in ends with the firing input itself
    if s and (joy == (trig in JOY)) and s[-1] == trig:
        s = s[:-1]
    S = [DIR.get(x, x) for x in s]
    T = DIR.get(trig, trig)
    exact = rom.held_exact(e["cond"])
    need = [b for b in MASK if exact & MASK[b] and b != T]
    allow = (e["m0"] | exact) & 0x00070070
    dheld = rom.held_dir(e["cond"])
    out = []
    if joy:
        hs = list(need)
        if "U" in S and "BL" not in hs:
            hs.append("BL")
        if hs:
            out.append("hold:" + "+".join(hs))
        body = S[:]
        if dheld:
            k = len(body) - 1 - body[::-1].index(dheld)
            body[k] = "hold:" + dheld
        out += body
        letgo = [b for b in hs if not allow & MASK[b] or b == T]
        if letgo:
            out.append("rel:" + "+".join(letgo))
        out.append(T)
        rest = [b for b in hs if b not in letgo] + ([dheld] if dheld else [])
        if rest:
            out.append("rel:" + "+".join(rest))
    else:
        body = S[:]
        for b in need:
            if body and body[-1] == b:
                body[-1] = "hold:" + b
            else:
                body.append("hold:" + b)
        out = body + [T]
        if need:
            out.append("rel:" + "+".join(need))
    if wait:
        k = out.index(T)
        out[k:k] = [f"w:{wait}"]
    return " ".join([READY] + fast + out)


def choose(rom_bytes, family):
    """(rom, entries, {(char, slot): index of its entry}) of a program
    image: of the entries for a move, the one with the most frames to
    spare"""
    rom = Rom(rom_bytes)
    ents = rom.entries()
    hm = classify(rom, ents)
    best = {}
    for k, e in enumerate(ents):
        slot = hm.get(e["hnd"])
        if slot is None or e["char"] >= NCHAR[family] or rom.never(e["cond"]):
            continue
        if e["kind"] == "release" and EVENT[e["event"]] == "LK":
            continue
        key = (e["char"], slot)
        # the sequence for facing left must be the mirror of the one for
        # facing right (one of Stryker's Friendships has none)
        mirror = [{8: 9, 9: 8}.get(x, x) for x in e["seq"]]
        if mirror != list(e["seq_left"]):
            continue
        if period(e) is not None and (key not in best or slack(e) > slack(ents[best[key]])):
            best[key] = k
    return rom, ents, best


def rom_moves(rom_bytes, family):
    """{(char, slot): program} of a program image"""
    rom, ents, best = choose(rom_bytes, family)
    out = {}
    for key, k in best.items():
        e = ents[k]
        same = [x for x in ents[:k] if (x["char"], x["kind"], x["event"]) == (e["char"], e["kind"], e["event"])]
        d = delay(e, same) if e["kind"] == "press" else 0
        if d and d > slack(e):
            raise NoMatch(f"{CHARS[e['char']]} {SLOTS[key[1]]}: an earlier move takes its tail")
        out[key] = program(rom, e, d)
    # an Animality needs a Mercy first (MK3 1.x's Cyrax has none)
    for c, slot in list(out):
        if slot == 3 and (c, MERCY) not in out:
            del out[(c, slot)]
    return out


def direct_program(rom, e):
    """the player's program for a move whose entry has its frame limit read
    as 0 (see the header): the inputs the game's own conditions want, no
    sequence. A press waits PRE frames (the legacy sequence took longer
    than that), taps the firing input TAPS times and lets go of what it
    held; a release holds its button as the sequence's would and lets go.
    A release of an attack button (BLOCK_HELD) is held with Block (Build 85,
    as the T Unit core's Mortal Kombat II): Block first, the button with it,
    Block let go, then the button. A bare press is an attack, and at Close
    range it hits the loser and ends the FINISH HIM before the release (Kano's
    Fatality 2 and Animality, Sonya's, Jax's and Kabal's Animality, Sheeva's
    Fatality 2, Shang Tsung's Fatality 1 and 2); with Block it is not, and the
    game still counts the hold (the button held as long as before, 70 frames:
    the game wants the long hold, 30 frames is refused).

    Build 89, READY (rdy): the player waits there until the loser stands
    dizzy and the winner is at the move's distance, holds the winner's
    controls off, waits for the winner to stand and goes on SETTLE frames
    later (rtl/wunit_finish.sv; tools/finish_ready.py). A press has it first.
    A release charges first: it holds its button from the winner's first
    stance in the FINISH HIM (Block with an attack button, let go after 4
    frames, so the attack does not go in and the player can still walk; only
    the buttons are held off), and READY comes before the release, so the
    long hold is done while the loser is still knocked back. Block's own
    release does not charge (the winner cannot walk while blocking): its one
    move does not time the hold, so a short hold does"""
    trig = EVENT[e["event"]]
    T = DIR.get(trig, trig)
    if e["kind"] == "release":
        if T in BLOCK_HELD:
            # the button held 70 frames (4 + 4 + 4 + 56 + SETTLE), as before
            return f"hold:BL hold:{T} w:4 rel:BL w:{HOLDW - 10} {READY} rel:{T}"
        if T == "BL":
            # Block's release (Jax's Fatality 1, every table): the winner cannot walk while
            # blocking, so no charge; its condition does not time the hold (timed()), and a
            # short one does (MAME, Build 89: 8 frames), which leaves room after an uppercut
            if rom.timed(e["cond"]):
                raise NoMatch(f"{CHARS[e['char']]}: a timed Block release")
            return f"{READY} hold:{T} w:4 rel:{T}"
        return f"hold:{T} w:{HOLDW - 2} {READY} rel:{T}"          # 4 + 64 + SETTLE
    exact = rom.held_exact(e["cond"])
    need = [b for b in MASK if exact & MASK[b] and b != T]
    dheld = rom.held_dir(e["cond"])
    hs = need + ([dheld] if dheld else [])
    out = [READY] + (["hold:" + "+".join(hs)] if hs else []) + [f"w:{PRE}"] + [T] * TAPS
    if hs:
        out.append("rel:" + "+".join(hs))
    return " ".join(out)


def rom_directs(rom_bytes, family):
    """{(char, slot): (direct program, word of the entry's frame limit,
    counted in 16-bit words from the start of the program ROM)} for the
    moves rom_moves() has"""
    rom, ents, best = choose(rom_bytes, family)
    keys = set(rom_moves(rom_bytes, family))
    return {key: (direct_program(rom, ents[k]), (ents[k]["addr"] - ROM_BIT) // 16 + LIM_WORD)
            for key, k in best.items() if key in keys and ents[k]["std"]}


def rom_extras(rom_bytes):
    """{(char, slot): (direct program, word of the entry's frame limit, the
    entry's condition routine)} of UMK3 Plus's own 8 moves (PLUS_EXTRAS) in its program image: the game's
    entry for the move (the handler of its kind, one entry, joining the
    standard matcher), which needs no typed sequence: Plus has direct
    finishers only. NoMatch if one is missing or ambiguous"""
    rom = Rom(rom_bytes)
    ents = rom.entries()
    hm = classify(rom, ents)
    out = {}
    for e in ents:
        key = (e["char"], hm.get(e["hnd"]))
        if key not in PLUS_EXTRAS or rom.never(e["cond"]):
            continue
        if not e["std"] or not 0 < e["lim"] < 256:
            raise NoMatch(f"{CHARS[key[0]]} {SLOTS[key[1]]}: its entry does not join the standard matcher or has a frame limit of {e['lim']}")
        if key in out:
            raise NoMatch(f"{CHARS[key[0]]} {SLOTS[key[1]]}: two entries")
        out[key] = (direct_program(rom, e), (e["addr"] - ROM_BIT) // 16 + LIM_WORD, e["cond"])
    missing = [f"{CHARS[c]} {SLOTS[x]}" for c, x in PLUS_EXTRAS if (c, x) not in out]
    if missing:
        raise NoMatch("UMK3 Plus's own moves not found: " + ", ".join(missing))
    return out


# ----------------------------------------------------------------------------
# The core: programs, OSD page
# ----------------------------------------------------------------------------

# the OSD's character lists (alphabetical), as game numbers
OPT_ORDER = {
    "mk3": sorted(range(15), key=lambda c: CHARS[c]),
    "umk3": sorted(range(23), key=lambda c: CHARS[c]),
}
OPT_BITS = "O[72:68]"           # the character option
FIRST_BIT = 57                  # status bits of the slots, 57-63: triggers rP-rV
GROUP = "-789A"                 # menu mask bits: the character's group (one-hot; Build 105: group 0
                                # has no bit of its own: it is the one with 7-A all set, h7h8h9hA) ...
INDEX = "BCD-E"                 # ... and its index in the group (Build 113: index 3 has no bit of its
                                # own either, it is the one with B-E all set, hBhChDhE); set = hide
GROUP0 = [("h", "7"), ("h", "8"), ("h", "9"), ("h", "A")]
INDEX3 = [("h", "B"), ("h", "C"), ("h", "D"), ("h", "E")]
# Build 113: each character's (group, index), by game number. Until Build
# 112 a character was its number / 5 and number mod 5, on bits 7-A and B-F;
# the places below were searched (swaps, each kept when osd_lines() got
# shorter) with index 3 implicit too, which frees bit F (the top level's:
# the hacks without cheats or an Ultimate Kombat Kode screen) and makes the
# page's lines 289 bytes shorter (3,481 bytes; were 3,770).
# rtl/wunit_finish.sv has the same table (check_core() compares them).
PLACE = [(3, 2), (0, 3), (1, 3), (1, 2), (0, 1), (0, 0), (2, 1), (0, 4), (1, 0), (0, 2), (2, 0), (1, 1), (2, 2), (2, 3), (1, 4), (3, 0), (3, 3), (3, 4), (3, 1), (4, 4), (4, 0), (4, 1), (4, 2), (4, 3), (2, 4)]
FREE_BIT = "F"                  # Build 113: not the page's (the top level: UMK3 Juggernauts,
                                # Tournament Edition, WaveNet: no Cheats, no Ultimate Kombat Kodes)
NOEXT_BIT = "0"                 # Build 105: set on a set the core has none of these extras for
                                # (Mortal Kombat Trilogy): its Extras lines hide (H0; Build 110:
                                # not the Move List, which that set has)
OLD_TABLE = "3"                 # set unless the MK3 1.x table (MK3 / UMK3 only)
PLUS_BIT = "4"                  # set on UMK3 Plus (the top level's cfg_plus)
MOVE_LIST_BITS = "O[117]"       # the Move List window: Off, On
CLEAR_BIT = "R[91]"             # the Clear line: drops the set move (status bit 91)


def trigger(s):
    """a slot's trigger: r and status bit - 32 in MiSTer's one-character
    form (0-9, A-V), the short way to write bits 32-63"""
    return "r" + "0123456789ABCDEFGHIJKLMNOPQRSTUV"[FIRST_BIT - 32 + s]

# Where the winner must stand for each move (the distance between the
# fighters' X positions in pixels when it is picked), as tools/lua/
# finishing_moves.lua measured it in MAME 0.289 in steps of 10 (30: as close
# as the fighters get, 310: as far; `--windows` writes them from a sweep), with
# the direct finishers: UMK3 1.2 for table 1, MK3 1.0 for table 2; MK3 2.1 has
# the same windows as UMK3 (all 104 moves). The first and the last distance a
# move worked at: the true edge lies below the first and above the last, by
# less than a step. Since Build 50 the winner is put down once the loser has
# come to rest. Until Build 49 both were put down at once, the loser slid on
# about 10 px and the game checked the move at the requested distance + 10:
# every window above was that much too near (Build 48's re-measurement with the
# direct finishers had the same bias, Build 47's typed sequences that and a
# little walking). The Close moves that hold a punch or a kick (8 in table 1:
# Kano's Fatality 2 and Animality, Sonya's, Jax's and Kabal's Animality,
# Sheeva's Fatality 2, Shang Tsung's Fatalities 1 and 2) never fire with the
# loser at rest in this harness, typed or direct (in the runs looked at FINISH
# HIM was over about 40 frames after it began, or the loser was knocked away
# by the held button; the cause was not found): they have the window the older
# harness measured them at (30-80 in true distance). The OSD labels and the
# Move List come from these. Slots as SLOTS; None: no such move.
WHERE = {
    1: {
        'Kano': ((130, 170), (30, 80), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Sonya': ((30, 310), (210, 310), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Jax': ((30, 80), (210, 310), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Nightwolf': ((30, 80), (160, 220), (30, 80), (30, 80), (160, 310), (30, 310)),
        'Sub-Zero': ((130, 170), (30, 80), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Stryker': ((260, 310), (30, 80), (30, 80), (90, 120), (30, 310), (30, 310)),
        'Sindel': ((30, 80), (80, 140), (30, 80), (30, 310), (30, 310), (30, 310)),
        'Sektor': ((100, 140), (200, 250), (30, 80), (30, 80), (200, 310), (30, 310)),
        'Cyrax': ((30, 80), (30, 310), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Kung Lao': ((30, 310), (30, 110), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Kabal': ((100, 220), (30, 80), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Sheeva': ((30, 80), (30, 80), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Shang Tsung': ((30, 80), (30, 80), (30, 80), (120, 160), (30, 310), (30, 310)),
        'Liu Kang': ((30, 310), (30, 310), (30, 80), (90, 140), (30, 310), (30, 310)),
        'Smoke': ((210, 310), (120, 160), (30, 80), None, (210, 310), (30, 310)),
        'Kitana': ((30, 80), (30, 80), (30, 80), (80, 110), (30, 310), (30, 310)),
        'Jade': ((30, 80), (30, 80), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Mileena': ((240, 310), (30, 80), (30, 80), (30, 80), (30, 310), (30, 310)),
        'Scorpion': ((30, 80), (160, 220), (30, 80), (30, 80), (30, 110), (30, 310)),
        'Reptile': ((160, 220), (100, 120), (30, 80), (30, 80), (30, 110), (30, 310)),
        'Ermac': ((100, 190), (30, 80), (30, 80), None, None, None),
        'Classic Sub-Zero': ((30, 80), None, (30, 80), None, None, None),
        'Human Smoke': (None, (30, 80), (30, 80), None, None, (30, 310)),
    },
    2: {
        'Kano': ((130, 170), (30, 80), (30, 80), (30, 80), None, (30, 310)),
        'Sonya': ((30, 310), None, (30, 80), (30, 80), None, None),
        'Jax': ((30, 80), (210, 310), (30, 80), (30, 80), None, None),
        'Nightwolf': ((30, 80), (160, 220), (30, 80), (30, 80), None, None),
        'Sub-Zero': ((130, 170), (30, 80), (30, 80), (30, 80), None, None),
        'Stryker': ((260, 310), (30, 80), (30, 80), (90, 120), None, None),
        'Sindel': ((30, 80), (80, 140), (30, 80), (30, 310), None, None),
        'Sektor': ((100, 140), (200, 250), (30, 80), (30, 80), None, None),
        'Cyrax': ((30, 80), (30, 310), (30, 80), None, None, None),
        'Kung Lao': ((30, 310), (30, 110), (30, 80), (30, 80), None, None),
        'Kabal': ((100, 220), (30, 310), (30, 80), None, None, None),
        'Sheeva': ((30, 80), (30, 80), (30, 80), (30, 80), None, None),
        'Shang Tsung': ((30, 80), (30, 80), (30, 80), (120, 160), None, None),
        'Liu Kang': ((30, 310), (30, 310), (30, 80), (90, 140), None, None),
        'Smoke': (None, None, None, (160, 310), None, None),
    },
}
MERCY_WHERE = {1: (160, 310), 2: (130, 310)}


# the words for a distance (the OSD's labels; docs/Mortal-Kombat-3.md, docs/Ultimate-Mortal-Kombat-3.md "Auto Finishing Moves")
CLOSE, SWEEP, OUTSIDE, HALF = 90, 130, 165, 260


def words(lo, hi):
    """lo is the first distance it worked at (the edge lies just below), hi
    the last (the edge lies just above)"""
    def cat(x, near):
        e = [CLOSE, SWEEP, OUTSIDE, HALF]
        return sum(1 for t in e if (x >= t if near else x > t))
    if hi >= 290:
        return ["Anywhere", "Not close", "Past sweep", "Half or full", "Full screen"][cat(lo, True)]
    a, b = cat(lo, True), cat(hi, False)
    if a == b:
        return ["Close", "Sweep", "Outside sweep", "Half screen", "Full screen"][a]
    return ["Close", "Sweep", "Outside", "Half", "Full"][a] + "-" + ["close", "sweep", "outside", "half", "full"][b]


def steps(prog):
    """a program as step words"""
    out = []
    for tok in prog.split():
        if tok.startswith("t:"):
            h, g = map(int, tok[2:].split("/"))
            out.append((OP_TIME << 13) | (h << 4) | g)
            continue
        if tok.startswith("w:"):
            n = int(tok[2:])
            if not 0 < n < 256:
                raise NoMatch(f"wait {n}")
            out.append((OP_WAIT << 13) | n)
            continue
        if tok == READY:
            out.append(OP_READY << 13)
            continue
        op = OP_TAP
        for pre, o in (("hold:", OP_HOLD), ("rel:", OP_REL)):
            if tok.startswith(pre):
                op, tok = o, tok[len(pre):]
        bits = 0
        for k in tok.split("+"):
            bits |= 1 << INPUT_BIT[k]
        out.append((op << 13) | bits)
    return out + [0]


def where(table, c, s):
    """(nearest, farthest) the winner stands for a move, or None. Table 3 is
    UMK3 Plus's: its own 8 moves (PLUS_WHERE), else table 1's"""
    if s == MERCY:
        return MERCY_WHERE[1 if table == 3 else table]
    if table == 3:
        w = PLUS_WHERE.get(CHARS[c], {}).get(s)
        if w:
            return w
        table = 1
    row = WHERE[table].get(CHARS[c])
    return row[s] if row else None


def distance(table, c, s):
    w = where(table, c, s)
    return words(*w) if w else "?"


# The window the core lets a direct move start in. Build 50 took WHERE (measured
# in steps of 10) and widened it by 9 pixels on each side, so that the true edge
# was always inside: but then the core also started moves up to 9 pixels outside
# the game's window, where the game refuses them and the firing button goes in as
# an ordinary attack that ends the FINISH HIM (Gm0rk, Build 84: Human Smoke's
# Fatality 2 started at 89 pixels, the game takes it to 80). Build 84 uses the
# game's own windows, exactly (EXACT): (lowest, highest) in pixels between the
# fighters, None no limit. Most come from the move's condition routine, its
# MOVI lo,A5 ; MOVI hi,A6 (cond_windows(); `--check-edges` reads them out of the
# program images again and compares), the rest were measured in MAME one pixel at
# a time (MEASURED). Measured in MAME 0.289 for both winners, UMK3 1.2 and MK3 1.0
# (HBMAME for UMK3 Plus): every window is exactly its code's, inclusive at both
# ends (a move fires at lo and hi and not at lo - 1 or hi + 1), the same for
# player 1 and player 2. A far edge beyond 310 is no limit (the fighters are never
# more than about 304 apart), a near edge of 32 or 48 never matters (they are
# never nearer than about 62). The core starts a move only inside its window and
# holds the winner's own controls off while it plays (Build 84), so the fighter
# stands where it started: no margin is needed. The Mercy (slot 6): 160 pixels in
# UMK3 and MK3 2.x, 128 in MK3 1.x, measured (its condition has no window).
GATE_NONE = 511
EXACT = {
    1: {
        "Kano": {0: (128, 176), 1: (32, 80), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Sonya": {0: (None, None), 1: (208, None), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Jax": {0: (32, 80), 1: (208, None), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Nightwolf": {0: (32, 80), 1: (160, 224), 2: (32, 80), 3: (32, 80), 4: (160, None), 5: (None, None), 6: (160, None)},
        "Sub-Zero": {0: (128, 176), 1: (32, 80), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Stryker": {0: (256, 304), 1: (32, 80), 2: (32, 80), 3: (88, 120), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Sindel": {0: (32, 80), 1: (80, 144), 2: (32, 80), 3: (None, None), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Sektor": {0: (96, 144), 1: (192, 256), 2: (32, 80), 3: (32, 80), 4: (192, None), 5: (None, None), 6: (160, None)},
        "Cyrax": {0: (32, 80), 1: (None, None), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Kung Lao": {0: (None, None), 1: (32, 112), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Kabal": {0: (96, 224), 1: (32, 80), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Sheeva": {0: (32, 80), 1: (32, 80), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Shang Tsung": {0: (32, 80), 1: (32, 80), 2: (32, 80), 3: (112, 160), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Liu Kang": {0: (None, None), 1: (None, None), 2: (32, 80), 3: (88, 144), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Smoke": {0: (208, None), 1: (112, 160), 2: (32, 80), 4: (208, None), 5: (None, None), 6: (160, None)},
        "Kitana": {0: (32, 80), 1: (32, 80), 2: (32, 80), 3: (72, 112), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Jade": {0: (32, 80), 1: (32, 80), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Mileena": {0: (240, None), 1: (32, 80), 2: (32, 80), 3: (32, 80), 4: (None, None), 5: (None, None), 6: (160, None)},
        "Scorpion": {0: (32, 80), 1: (160, 224), 2: (32, 80), 3: (32, 80), 4: (None, 112), 5: (None, None), 6: (160, None)},
        "Reptile": {0: (160, 224), 1: (96, 128), 2: (32, 80), 3: (32, 80), 4: (None, 112), 5: (None, None), 6: (160, None)},
        "Ermac": {0: (96, 192), 1: (48, 80), 2: (32, 80), 6: (160, None)},
        "Classic Sub-Zero": {0: (32, 80), 2: (32, 80), 6: (160, None)},
        "Human Smoke": {1: (48, 80), 2: (32, 80), 5: (None, None), 6: (160, None)},
    },
    2: {
        "Kano": {0: (128, 176), 1: (32, 80), 2: (32, 80), 3: (32, 80), 5: (None, None), 6: (128, None)},
        "Sonya": {0: (None, None), 2: (32, 80), 3: (32, 80), 6: (128, None)},
        "Jax": {0: (32, 80), 1: (208, None), 2: (32, 80), 3: (32, 80), 6: (128, None)},
        "Nightwolf": {0: (32, 80), 1: (160, 224), 2: (32, 80), 3: (32, 80), 6: (128, None)},
        "Sub-Zero": {0: (128, 176), 1: (32, 80), 2: (32, 80), 3: (32, 80), 6: (128, None)},
        "Stryker": {0: (256, 304), 1: (32, 80), 2: (32, 80), 3: (88, 120), 6: (128, None)},
        "Sindel": {0: (32, 80), 1: (80, 144), 2: (32, 80), 3: (None, None), 6: (128, None)},
        "Sektor": {0: (96, 144), 1: (192, 256), 2: (32, 80), 3: (32, 80), 6: (128, None)},
        "Cyrax": {0: (32, 80), 1: (None, None), 2: (32, 80)},
        "Kung Lao": {0: (None, None), 1: (32, 112), 2: (32, 80), 3: (32, 80), 6: (128, None)},
        "Kabal": {0: (96, 224), 1: (None, None), 2: (32, 80), 6: (128, None)},
        "Sheeva": {0: (32, 80), 1: (32, 80), 2: (32, 80), 3: (32, 80), 6: (128, None)},
        "Shang Tsung": {0: (32, 80), 1: (32, 80), 2: (32, 80), 3: (112, 160), 6: (128, None)},
        "Liu Kang": {0: (None, None), 1: (None, None), 2: (32, 80), 3: (88, 144), 6: (128, None)},
        "Smoke": {3: (160, None), 6: (128, None)},
    },
    3: {"Ermac": {3: (32, 68), 4: (160, None), 5: (None, None)},
        "Classic Sub-Zero": {1: (32, 80), 4: (None, 112), 5: (None, None)},
        "Human Smoke": {0: (160, 224), 4: (None, None)}},
}
# the windows that are not a condition routine's MOVI lo,A5 / MOVI hi,A6 (none
# there): measured one pixel at a time in MAME (Build 84), both winners. Kabal's
# Animality, a held-button move, first fired in the harness in Build 85 (the
# button held with Block, direct_program()): 80 and nearer, not 81
MEASURED = {
    1: {("Nightwolf", 4), ("Sektor", 4), ("Smoke", 4), ("Scorpion", 4), ("Reptile", 4), ("Kabal", 3)},
    2: set(),
    3: {("Ermac", 4), ("Classic Sub-Zero", 4)},
}


def exact(table, c, s):
    """(lowest, highest) pixels the game takes the move at (None: no limit)"""
    if table == 3 and s in EXACT[3].get(CHARS[c], {}):
        return EXACT[3][CHARS[c]][s]
    return EXACT[1 if table == 3 else table][CHARS[c]][s]


def gate(table, c, s):
    """(lowest, highest) distance in pixels the core lets the move start at: the
    game's own window (EXACT); 0 no lower limit, GATE_NONE no upper limit"""
    lo, hi = exact(table, c, s)
    return (lo or 0, GATE_NONE if hi is None else hi)


# UMK3 Plus (Builds 72-73). Its move conditions are UMK3's code: each of its 149
# moves has the same condition routine at the same address (`--check-plus` reads
# both programs and says so), with one change in the distance windows: the
# moves whose condition ends in the Close window (`MOVI 20h,A5 ; MOVI 50h,A6`:
# 32 to 80 pixels in UMK3) end it at 44h, 68 pixels, in Plus. Those 55 moves
# are listed here by fighter and slot; every other window is UMK3's WHERE.
# HBMAME runs Plus (stock MAME does not), and Build 73 measured it there
# (`--mame` with the set umk3plus20220307; see SETS): a Close move is taken out
# to 68 pixels and not at 69 (14 moves one pixel at a time, the rest in steps
# of 10), and every other move at every distance of WHERE and not outside it
# (within the steps of 10). WHERE is the first and last distance of a window
# that worked. Build 84: Plus's windows are the exact ones (EXACT) as for every
# set, with PLUS_FAR for the Close moves (`fd_plus` and `plus_close_q` in
# rtl/wunit_finish.sv), which HBMAME confirmed one pixel at a time.
PLUS_FAR = 68
PLUS_CLOSE = {
    "Kano": (1, 2, 3), "Sonya": (2, 3), "Jax": (0, 2, 3), "Nightwolf": (0, 2, 3),
    "Sub-Zero": (1, 2, 3), "Stryker": (1, 2), "Sindel": (0, 2), "Sektor": (2, 3),
    "Cyrax": (0, 2, 3), "Kung Lao": (2, 3), "Kabal": (1, 2), "Sheeva": (0, 1, 2, 3),
    "Shang Tsung": (0, 1, 2), "Liu Kang": (2,), "Smoke": (2,), "Kitana": (0, 1, 2),
    "Jade": (0, 1, 2, 3), "Mileena": (1, 2, 3), "Scorpion": (0, 2, 3), "Reptile": (2, 3),
    "Ermac": (2, 3), "Classic Sub-Zero": (0, 2), "Human Smoke": (2,),
}

# UMK3 Plus's own moves (Build 74): its move tables have 8 that UMK3's lack. The
# core has them as a table of their own, 3, which only UMK3 Plus uses (the MRA's
# flag FLAG_PLUS: `plus_only_q` in rtl/wunit_finish.sv), with no typed sequence
# (Plus plays direct finishers only) and a window of its own: WHERE as HBMAME
# measured it with the audit (`finishing_audit.py --mame ... --sets umk3p
# --driver umk3plus20220307`: each move at 30 to 310 pixels by 10, with the
# entry's frame limit read as 0 and the input its condition wants) in the same
# form as WHERE's, the first and last distance that worked. Ermac's Animality
# is a Close move (its condition's window is 32 to 68, as Plus's other Close
# moves': PLUS_CLOSE). Slots as SLOTS.
PLUS_WHERE = {
    "Ermac": {3: (30, 60), 4: (160, 310), 5: (30, 310)},
    "Classic Sub-Zero": {1: (30, 80), 4: (30, 110), 5: (30, 310)},
    "Human Smoke": {0: (160, 220), 4: (30, 310)},
}
PLUS_EXTRAS = sorted((CHARS.index(n), s) for n, d in PLUS_WHERE.items() for s in d)


def plus_close(table, c, s):
    """True for a move of UMK3 Plus whose condition ends in the Close window"""
    return table in (1, 3) and s in PLUS_CLOSE.get(CHARS[c], ())


def gate_plus(table, c, s):
    """(lowest, highest) distance in pixels the core lets a move of UMK3 Plus
    start at: the exact window (gate()), and the far edge of Plus's Close moves
    at PLUS_FAR"""
    lo, hi = gate(table, c, s)
    return (lo, PLUS_FAR if plus_close(table, c, s) else hi)


# the moves' names on the OSD and the Move List window. The game does not
# name its fatalities: these say what each one shows (the same animation in
# both tables). Slots 2-5 go by the kind of move.
FAT_NAMES = {
    "Kano": ("Eye Laser", "Skeleton Rip"), "Sonya": ("Kiss of Death", "Bubble Crush"),
    "Jax": ("Arm Blades", "Giant Stomp"), "Nightwolf": ("Spirit Light", "Axe Lightning"),
    "Sub-Zero": ("Ice Breath", "Freeze Shatter"), "Stryker": ("Taser", "Time Bomb"),
    "Sindel": ("Scream", "Hair Spin"), "Sektor": ("Compactor", "Flamethrower"),
    "Cyrax": ("Self-Destruct", "Helicopter"), "Kung Lao": ("Tornado", "Hat Slice"),
    "Kabal": ("Head Inflation", "Scary Face"), "Sheeva": ("Ground Pound", "Skin Rip"),
    "Shang Tsung": ("Spike Bed", "Soul Steal"), "Liu Kang": ("Inferno", "Arcade Drop"),
    "Smoke": ("Earth Bomb", "Bomb Swallow"), "Kitana": ("Fan Decap", "Kiss of Death"),
    "Jade": ("Staff Shake", "Staff Impale"), "Mileena": ("Nail Spit", "Bone Spit"),
    "Scorpion": ("Hell Clones", "Toasty"), "Reptile": ("Head Snack", "Acid Spit"),
    "Ermac": ("TK Slam", "Head Punch"), "Classic Sub-Zero": ("Head Rip", None),
    "Human Smoke": (None, "Head Punch"),
}
ANIMALS = {
    "Kano": "Spider", "Sonya": "Hawk", "Jax": "Lion", "Nightwolf": "Wolf", "Sub-Zero": "Polar Bear",
    "Stryker": "T-Rex", "Sindel": "Wasp", "Sektor": "Bat", "Cyrax": "Shark", "Kung Lao": "Leopard",
    "Kabal": "Rhino", "Sheeva": "Scorpion", "Shang Tsung": "Cobra", "Liu Kang": "Dragon",
    "Smoke": "Bull", "Kitana": "Rabbit", "Jade": "Cat", "Mileena": "Skunk", "Scorpion": "Penguin",
    "Reptile": "Monkey",
}
KINDS = {2: "Stage Fatality", 3: "Animality", 4: "Friendship", 5: "Babality", 6: "Mercy"}


def notation(prog):
    """a program as the player would enter it: taps in order; (X) holds X
    through what follows, let go at the end; a comma lets go before the
    rest, and +X after a tap there is what stays held; X+Y alone presses Y
    with X held"""
    toks = [t for t in prog.split() if not t.startswith(("w:", "t:")) and t != READY]
    out, held, i = [], [], 0
    while i < len(toks):
        t = toks[i]
        if t.startswith("hold:"):
            ks = t[5:].split("+")
            # held for just one tap: D+RN
            if len(ks) == 1 and i + 2 < len(toks) and toks[i + 2] == "rel:" + ks[0] and ":" not in toks[i + 1]:
                out.append(ks[0] + "+" + toks[i + 1])
                i += 3
                continue
            held += ks
            out.append("(" + "+".join(ks) + ")")
        elif t.startswith("rel:"):
            ks = t[4:].split("+")
            held = [k for k in held if k not in ks]
            if i + 1 < len(toks):
                out[-1] += ","
        else:
            # a tap after a comma with something still held: show it held
            out.append(t + ("+" + "+".join(held) if held and out and out[-1].endswith(",") else ""))
        i += 1
    return " ".join(out)


def move_name(programs, table, c, s):
    if s in (0, 1):
        n = FAT_NAMES[CHARS[c]][s]
        if n:
            return n
        return "Fatality"
    return KINDS[s]


# Main_MiSTer prints a line as a space and the text, and an option's value
# ends at column 28 (menu.cpp pads "Name:" and the value to 28): a move's
# line is the name at the left and the distance at the right, the text padded
# with spaces to the 27 characters that put the distance at that edge, as the
# Character line's name is (Build 58)
OSD_TEXT = 27
OSD_ROWS = 16                   # the OSD's rows: the last is the back line
NOTE = ["Select a finishing move", "and move to the", "required distance"]


def label(programs, table, c, s):
    """a move's line on the OSD: its name at the left and where the winner
    must stand (the Move List's words; the core makes the game take the
    move, so the joystick sequence is not what the player needs) at the
    right edge"""
    name, where = move_name(programs, table, c, s), distance(table, c, s)
    gap = OSD_TEXT - len(name) - len(where)
    if gap < 1:
        raise NoMatch(f"'{name}' and '{where}' do not fit a line")
    return name + " " * gap + where


# the rows above the moves (a blank, Character, a blank) and below them (a
# blank, Clear, the note and the back line) take 9 of the OSD's 16 rows, and
# a blank above the note takes one more: a fighter has that blank when its
# moves leave the row (up to 6; half the pages have 7), else the page would
# scroll
BLANK_ABOVE_NOTE = OSD_ROWS - 9 - 1


def charges(direct):
    """the direct program holds its button before its READY (a release:
    direct_program())"""
    toks = direct.split()
    return READY in toks and toks[0] != READY


def full_steps(legacy, direct, watch):
    """a move's steps in the core: DIRECT n (n: the direct steps and their
    END; bit 8 asks the player to watch for the game taking the move),
    the direct steps, END, the sequence, END. Build 89: where both start
    with READY (not a charge) the one READY goes before DIRECT, for both"""
    lt, dt = legacy.split(), direct.split()
    if lt[:1] == [READY] and dt[:1] == [READY]:
        d = steps(" ".join(dt[1:]))
        return [OP_READY << 13, (OP_DIRECT << 13) | (watch << 8) | len(d)] + d + steps(" ".join(lt[1:]))
    d = steps(direct)
    return [(OP_DIRECT << 13) | (watch << 8) | len(d)] + d + steps(legacy)


def vh(programs, directs):
    """rtl/wunit_finish_moves.vh for {table: {(char, slot): program}} and the
    direct programs {table: {(char, slot): program}}. Table 3 (UMK3 Plus's own
    moves) shares table 1's index space: it has the moves table 1 lacks"""
    words = [0]
    start = {}
    seen = {}
    for t in sorted(programs):
        for key in sorted(programs[t]):
            p = (programs[t][key], directs[t][key], key[1] != MERCY)
            if p not in seen:
                seen[p] = len(words)
                words += full_steps(*p)
            start[(t, key)] = seen[p]
    if len(words) > PROG_ROM:
        raise NoMatch(f"{len(words)} steps, the player has room for {PROG_ROM}")
    L = ["//============================================================================",
         "//  The finishing move programs of rtl/wunit_finish.sv",
         "//",
         "//  Written by tools/finishing_moves.py --write from the games' move tables",
         "//  (see there); do not edit. Table 1: UMK3, MK3 rev 2.0 / 2.1; table 2: MK3",
         "//  rev 1.0, p4.0; idx_a = {table 2, character, slot}. UMK3 Plus's own 8 moves",
         "//  (table 3, \"plus only\") are at the places table 1 has no move at.",
         "//",
         "//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later",
         "//============================================================================",
         "",
         "// the OSD's character lists (alphabetical) to the game's numbers",
         "function automatic [4:0] opt_char(input u, input [4:0] o);",
         "\tcase ({u, o})"]
    for g, u in (("mk3", 0), ("umk3", 1)):
        for k, c in enumerate(OPT_ORDER[g]):
            L.append(f"\t\t6'h{u * 32 + k:02X}: opt_char = 5'd{c};{' ' * (3 - len(str(c)))}// {CHARS[c]}")
    L += ["\t\tdefault: opt_char = 5'd0;", "\tendcase", "endfunction", "",
          "always @(posedge clk) begin",
          "\tcase (idx_a)"]
    for (t, (c, s)), a in sorted(start.items(), key=lambda x: ((x[0][0] == 2) * 256 + x[0][1][0] * 8 + x[0][1][1])):
        idx = (t == 2) * 256 + c * 8 + s
        L.append(f"\t\t9'h{idx:03X}: idx_q <= 11'd{a};{' ' * (5 - len(str(a)))}// {CHARS[c]}, {SLOTS[s]}: "
                 f"{programs[t][(c, s)]} | direct: {directs[t][(c, s)]}" + (" | plus only" if t == 3 else ""))
    L += ["\t\tdefault: idx_q <= 11'd0;", "\tendcase", "end", "",
          "// the distance window a direct move may start in, {lowest, highest} in pixels (GATE_NONE: no limit)",
          "always @(posedge clk) begin",
          "\tcase (idx_a)"]
    for (t, (c, s)), a in sorted(start.items(), key=lambda x: ((x[0][0] == 2) * 256 + x[0][1][0] * 8 + x[0][1][1])):
        idx = (t == 2) * 256 + c * 8 + s
        lo, hi = gate(t, c, s)
        L.append(f"\t\t9'h{idx:03X}: win_q <= {{9'd{lo}, 9'd{hi}}};{' ' * (8 - len(str(lo)) - len(str(hi)))}// {CHARS[c]}, {SLOTS[s]}: {distance(t, c, s)}")
    L += ["\t\tdefault: win_q <= {9'd0, 9'd511};", "\tendcase", "end", "",
          "// UMK3 Plus (fd_plus): its Close moves end the window at PLUS_FAR instead of the Close window's 80 pixels",
          "// (tools/finishing_moves.py PLUS_CLOSE); 1 marks those moves",
          "always @(posedge clk) begin",
          "\tcase (idx_a)"]
    for (t, (c, s)), a in sorted(start.items(), key=lambda x: ((x[0][0] == 2) * 256 + x[0][1][0] * 8 + x[0][1][1])):
        if plus_close(t, c, s):
            idx = (t == 2) * 256 + c * 8 + s
            L.append(f"\t\t9'h{idx:03X}: plus_close_q <= 1'b1;  // {CHARS[c]}, {SLOTS[s]}")
    L += ["\t\tdefault: plus_close_q <= 1'b0;", "\tendcase", "end", "",
          "// UMK3 Plus's own moves (tools/finishing_moves.py PLUS_WHERE): the other sets have no such move",
          "always @(posedge clk) begin",
          "\tcase (idx_a)"]
    for (t, (c, s)), a in sorted(start.items(), key=lambda x: ((x[0][0] == 2) * 256 + x[0][1][0] * 8 + x[0][1][1])):
        if t == 3:
            idx = c * 8 + s
            L.append(f"\t\t9'h{idx:03X}: plus_only_q <= 1'b1;  // {CHARS[c]}, {SLOTS[s]}")
    L += ["\t\tdefault: plus_only_q <= 1'b0;", "\tendcase", "end", "",
          "// Build 89: the direct program charges (holds its button before its READY: tools/finishing_moves.py",
          "// direct_program()); the player starts it once the winner has stood, not when the loser is dizzy",
          "always @(posedge clk) begin",
          "\tcase (idx_a)"]
    for (t, (c, s)), a in sorted(start.items(), key=lambda x: ((x[0][0] == 2) * 256 + x[0][1][0] * 8 + x[0][1][1])):
        if charges(directs[t][(c, s)]):
            idx = (t == 2) * 256 + c * 8 + s
            L.append(f"\t\t9'h{idx:03X}: chg_q <= 1'b1;  // {CHARS[c]}, {SLOTS[s]}")
    L += ["\t\tdefault: chg_q <= 1'b0;", "\tendcase", "end", ""]
    # the steps as a ROM in block RAM (step <= prog_rom[pc]): read straight
    # from the program counter, not through a case statement's logic
    depth = 1 << max(1, (len(words) - 1).bit_length())
    L += [f"// the steps: a ROM of {depth} words (pc beyond the last step reads 0, the end)",
          f"reg [15:0] prog_rom [0:{depth - 1}];",
          "initial begin"]
    for i in range(depth):
        w = words[i] if i < len(words) else 0
        L.append(f"\tprog_rom[{i}] = 16'h{w:04X};")
    L += ["end", "",
          "always @(posedge clk)",
          f"\tstep <= prog_rom[pc[{(depth - 1).bit_length() - 1}:0]];",
          ""]
    return "\n".join(L)


# Build 69: the Extras page (P8) holds the link to the Auto Finishing Moves
# page and the Move List option, among the Extras of every game. Build 113:
# mask bit 0 is set on Mortal Kombat Trilogy (no finishing moves) and on UMK3
# WaveNet (no EJB menu code: its Open EJB Menu lines carry H0 too), bit F
# (FREE_BIT) on the hacks without cheats or Ultimate Kombat Kode screen,
# WaveNet among them: a second link line shows on WaveNet (bits 0 and F set)
LINK_LINES = ['"H0H2P8P9,Auto Finishing Moves;",', '"H2h0hFP8P9,Auto Finishing Moves;",']


def move_list_lines():
    """the Extras page's Move List option (CONF_STR strings): Off or On. With
    the window up the controllers' left and right step through the fighters
    (rtl/wunit_mlnav.sv) in the OSD's order (tools/move_list.py lays out
    the pages in it). Build 110: shown on Mortal Kombat Trilogy too (no
    H0): the set has a list of its own (tools/move_list_trilogy.txt)"""
    return ['"H2P8%s,Move List,Off,On;",' % MOVE_LIST_BITS]


def visible_set(masks):
    """the characters (0-24) a line with these masks is shown for: masks
    (kind, bit), kind H (hidden while the bit is set: the character is in
    that group / has that index) or h (the opposite)"""
    out = set()
    for c in range(25):
        g, i = PLACE[c]
        bits = {}
        if INDEX[i] != "-":
            bits[INDEX[i]] = 0                              # cleared for the picked one (index 3: B-E all set)
        if g:
            bits[GROUP[g]] = 0                              # (group 0: 7-A all set)
        ok = True
        for kind, b in masks:
            v = bits.get(b, 1)
            if (kind == "H" and v) or (kind == "h" and not v):
                ok = False
        if ok:
            out.add(c)
    return out


def mask_options():
    """the character masks a shared line can carry (at most two a side),
    cheapest first: [(masks, characters)]"""
    side = lambda bits: [[]] + [[("H", b)] for b in bits] + [[("h", b)] for b in bits] + \
        [[("h", a), ("h", b)] for k, a in enumerate(bits) for b in bits[k + 1:]]
    opts = []
    for g in side(GROUP[1:]) + [GROUP0]:
        for x in side(INDEX.replace("-", "")) + [INDEX3]:
            opts.append((g + x, visible_set(g + x)))
    return sorted(opts, key=lambda o: len(o[0]))


def cover(chars, relevant):
    """mask sets whose lines show for exactly the characters in chars among
    the relevant ones (others: do not care), few and cheap"""
    left, out = set(chars), []
    while left:
        # lines that show for none but the characters still to cover
        opts = [(m, v) for m, v in mask_options() if not (v & relevant) - left]
        m, v = max(opts, key=lambda o: (len(o[1] & left), -len(o[0])))
        out.append(m)
        left -= v
    return out


def has(programs, table, c, s):
    """whether a fighter has the move with the table: table 3 (UMK3 Plus) has
    table 1's moves and its own"""
    return (c, s) in programs[table] or (table == 3 and (c, s) in programs[1])


def order(programs, table, c):
    """the slots a fighter has with a table, in the order the OSD and the
    Move List list them: by type, TYPE_ORDER (the Mercy among them)"""
    return sorted((s for s in range(MERCY + 1) if has(programs, table, c, s)),
                  key=TYPE_ORDER.index)


def split_tables(value):
    """{(table mask, value): characters in order} for value(table, c), a
    character's line with a table (false: it has none). One line is enough
    for the characters with the same value in the tables (MK3 1.x has the
    first 15), else a line for each table. UMK3 Plus (table 3, mask bit 4
    set only there) has table 1's moves and 8 of its own: a fighter that
    differs there has a line of its own for Plus (h4) and one for the
    other sets (H4)"""
    groups = {}
    for c in range(len(CHARS)):
        a = value(1, c)
        b = c < 15 and value(2, c)
        p = value(3, c)
        if a != p:
            assert c >= 15, "UMK3 Plus's own moves are of the Plus fighters"
            if a:
                groups.setdefault(("H" + PLUS_BIT, a), []).append(c)
            if p:
                groups.setdefault(("h" + PLUS_BIT, p), []).append(c)
            continue
        if a and a == b:
            groups.setdefault(("", a), []).append(c)
            continue
        if a:
            groups.setdefault(("h" + OLD_TABLE if c < 15 else "", a), []).append(c)
        if b:
            groups.setdefault(("H" + OLD_TABLE, b), []).append(c)
    return groups


def char_lines(tm, chars, body):
    """the CONF_STR strings that show a line for the characters, with the
    table mask tm: one for each set of masks (a character's group and index,
    or a cover for several)"""
    # the characters a line can be seen with: all with table 1 (UMK3 has
    # 23), the first 15 with table 2 (MK3 1.x)
    relevant = set(range(15)) if tm == "H" + OLD_TABLE else set(range(len(CHARS)))
    if len(chars) == 1:
        g, i = PLACE[chars[0]]
        masks = [(GROUP0 if g == 0 else [("H", GROUP[g])]) + (INDEX3 if INDEX[i] == "-" else [("H", INDEX[i])])]
    else:
        masks = cover(chars, relevant)
    return [f'"{"".join(k + b for k, b in m)}{tm}P9{body};",' for m in masks]


def osd_lines(programs):
    """the OSD page's lines (CONF_STR strings). Below Character, a block of
    lines for each type of move in TYPE_ORDER; a line shows for the
    characters that have that move: one line a character (its group and
    index masks) for the fatalities, which have a name of their own, or one
    line for several with the same move and distance. The lines of a fighter
    are therefore its moves by type, and a line's trigger is its slot's as
    ever. A move's line is its name and the distance at the right edge
    (label()). MK3 1.x's Cyrax has no Mercy (the player enters the winner's
    own)"""
    L = ['"P9-;",',
         '"h6P9%s,Character,%s;",' % (OPT_BITS, ",".join(CHARS[c] for c in OPT_ORDER["mk3"])),
         '"H6P9%s,Character,%s;",' % (OPT_BITS, ",".join(CHARS[c] for c in OPT_ORDER["umk3"])),
         '"P9-;",']
    for s in TYPE_ORDER:
        for (tm, text), chars in split_tables(
                lambda t, c: has(programs, t, c, s) and label(programs, t, c, s)).items():
            L += char_lines(tm, chars, f"{trigger(s)},{text}")
    # Build 54: a pick sets the move, the core plays it at the winner's FINISH HIM
    L += ['"P9-;",', f'"P9{CLEAR_BIT},Clear the set move;",']
    # Build 58: a blank above the note for the fighters with room for it
    for (tm, _), chars in split_tables(
            lambda t, c: len(order(programs, t, c)) <= BLANK_ABOVE_NOTE).items():
        L += char_lines(tm, chars, "-")
    L += [f'"P9-,{t};",' for t in NOTE]
    return L


def mask_bits(c, table):
    """the OSD's menu mask for character c and the table (1: UMK3 / MK3 2.x,
    2: MK3 1.x, 3: UMK3 Plus): bit set means set (a line with H hides, with h shows)"""
    bits = {b: 1 for b in "0123456789ABCDEF"}
    g, i = PLACE[c]
    if g:
        bits[GROUP[g]] = 0
    bits[NOEXT_BIT] = 0
    bits[FREE_BIT] = 0
    if INDEX[i] != "-":
        bits[INDEX[i]] = 0
    bits[OLD_TABLE] = 0 if table == 2 else 1
    bits[PLUS_BIT] = 1 if table == 3 else 0
    return bits


def page_items(lines, c, table, mk3_list):
    """the items the OSD shows on the page for character c with the MRA's
    table, by Main_MiSTer's mask rules (H hides when the bit is set, h when
    it is clear; bit 6 is set for the MK3 character list): [(item, text)],
    the item "-" for a blank or note, "O" for the character option, else
    the trigger (rP-rV, R[91])"""
    bits = mask_bits(c, table)
    bits["6"] = 1 if mk3_list else 0
    out = []
    for l in lines:
        m = re.match(r'"((?:[Hh][0-9A-F])*)P9([^,;]*)(?:,(.*))?;",$', l)
        if not m or not m.group(2):             # not the page's, or the link to it
            continue
        masks = re.findall(r"([Hh])([0-9A-F])", m.group(1))
        if any((k == "H" and bits[b]) or (k == "h" and not bits[b]) for k, b in masks):
            continue
        out.append((m.group(2)[0] if m.group(2)[0] in "-O" else m.group(2), m.group(3) or ""))
    return out


def page_for(lines, c, table):
    """the move lines the OSD shows for character c with the MRA's table:
    [(slot, label)]"""
    return [("0123456789ABCDEFGHIJKLMNOPQRSTUV".index(i[1]) + 32 - FIRST_BIT, text)
            for i, text in page_items(lines, c, table, False) if i[0] == "r"]


def page_rows(lines, c, table, mk3_list):
    """the rows Main_MiSTer draws for the page: a space and the text, the
    character option as menu.cpp lays it out (name, colon, the value ending
    at column 28)"""
    rows = []
    for i, text in page_items(lines, c, table, mk3_list):
        if i == "O":
            name, value = text.split(",")[0], text.split(",")[1]
            rows.append(" " + name + ":" + " " * (28 - len(name) - 2 - len(value)) + value)
        else:
            rows.append(" " + text)
    return rows


def check_pages(programs):
    """every character's page, with each table, against its moves and its
    layout: Character, the moves by type each with its distance at the right
    edge, Clear, the note, and no more rows than the OSD has (the page would
    scroll)"""
    lines = osd_lines(programs)
    err = []
    for table, n in ((1, len(CHARS)), (2, 15), (3, len(CHARS))):
        for c in range(n):
            slots = order(programs, table, c)
            want = [(s, label(programs, table, c, s)) for s in slots]
            have = page_for(lines, c, table)
            if have != want:
                err.append(f"table {table} {CHARS[c]}: page {have}, moves {want}")
                continue
            for mk3_list in (False, True):
                rows = page_rows(lines, c, table, mk3_list)
                if sum(r.startswith(" Character:") for r in rows) != 1:
                    err.append(f"table {table} {CHARS[c]}: not one Character row")
                    continue
                lay = ([" ", rows[1], " "] + [" " + t for _, t in want] + [" ", " Clear the set move"]
                       + ([" "] if len(want) <= BLANK_ABOVE_NOTE else []) + [" " + t for t in NOTE])
                if rows != lay or not rows[1].startswith(" Character:") or len(rows[1]) != 28:
                    err.append(f"table {table} {CHARS[c]}: rows {rows}, expected {lay}")
                elif len(rows) > OSD_ROWS - 1:
                    err.append(f"table {table} {CHARS[c]}: {len(rows)} rows, the page scrolls")
                elif any(len(r) != 28 for r in lay[3:3 + len(want)]):
                    err.append(f"table {table} {CHARS[c]}: a move line is not 28 wide")
    return err


def core_moves():
    """({table: {(char, slot): program}}, {table: {(char, slot): direct
    program}}) from rtl/wunit_finish_moves.vh. Table 3 is UMK3 Plus's own
    moves (marked "plus only"): they have no typed program (empty)"""
    out = ({1: {}, 2: {}, 3: {}}, {1: {}, 2: {}, 3: {}})
    for m in re.finditer(r"9'h([0-9A-F]{3}): idx_q <= 11'd\d+;\s*// ([^,]+), ([^:]+): (.*?) \| direct: (.*?)( \| plus only)?$",
                         open(VH).read(), re.M):
        i = int(m.group(1), 16)
        t = 3 if m.group(6) else 2 if i & 0x100 else 1
        out[0][t][((i >> 3) & 31, i & 7)] = m.group(4).strip()
        out[1][t][((i >> 3) & 31, i & 7)] = m.group(5).strip()
    return out


def _by_table(found):
    """{(char, slot): x} read from the .vh by index -> {table: {...}}: the
    keys of UMK3 Plus's own moves (table 3) are table 1's index space"""
    extra = set(core_moves()[0][3])
    out = {1: {}, 2: {}, 3: {}}
    for (t, k), v in found.items():
        out[3 if t == 1 and k in extra else t][k] = v
    return out


def core_windows():
    """{table: {(char, slot): (lowest, highest)}} from rtl/wunit_finish_moves.vh"""
    found = {}
    for m in re.finditer(r"9'h([0-9A-F]{3}): win_q <= \{9'd(\d+), 9'd(\d+)\};", open(VH).read()):
        i = int(m.group(1), 16)
        found[(2 if i & 0x100 else 1, ((i >> 3) & 31, i & 7))] = (int(m.group(2)), int(m.group(3)))
    return _by_table(found)


def core_plus_close():
    """{table: {(char, slot)}} of the moves rtl/wunit_finish_moves.vh marks plus_close_q"""
    found = {}
    for m in re.finditer(r"9'h([0-9A-F]{3}): plus_close_q <= 1'b1;", open(VH).read()):
        i = int(m.group(1), 16)
        found[(2 if i & 0x100 else 1, ((i >> 3) & 31, i & 7))] = True
    return {t: set(d) for t, d in _by_table(found).items()}


def core_plus_only():
    """{(char, slot)} the .vh marks plus_only_q"""
    return {((int(m.group(1), 16) >> 3) & 31, int(m.group(1), 16) & 7)
            for m in re.finditer(r"9'h([0-9A-F]{3}): plus_only_q <= 1'b1;", open(VH).read())}


def core_programs():
    """{table: {(char, slot): program}} from rtl/wunit_finish_moves.vh"""
    return core_moves()[0]


def core_directs():
    """{table: {(char, slot): direct program}} from rtl/wunit_finish_moves.vh"""
    return core_moves()[1]


def closest(rom_bytes, family):
    """the core's table closest to a program image's moves, and the
    differences to it"""
    mine = rom_moves(rom_bytes, family)
    core = core_programs()
    best, diff = 0, None
    for t in (1, 2):
        ref = {k: v for k, v in core[t].items() if k[0] < NCHAR[family]}
        d = sorted(set(ref.items()) ^ set(mine.items()))
        if diff is None or len(d) < len(diff):
            best, diff = t, d
    return best, diff


def which(rom_bytes, family):
    """the core's table for a program image (0: none), and the differences
    to the closest one"""
    best, diff = closest(rom_bytes, family)
    return (best if not diff else 0), diff


def config(family, rom_bytes):
    """Config byte 14 for a set (mra_gen.py): the core's table for its
    finishing moves, 0 when the family has none or no table matches."""
    if family not in NCHAR:
        return 0
    try:
        t, diff = which(rom_bytes, family)
    except NoMatch as e:
        print(f"finishing_moves: {family}: {e}", file=sys.stderr)
        return 0
    if not t:
        print(f"finishing_moves: {family}: no table matches ({len(diff)} differences)", file=sys.stderr)
    return t


# config byte 15: the table of sites follows; direct finishers only; the
# distance windows (WHERE) hold for the set, the core refuses a move outside
# them (the sets whose windows were measured in MAME, and from Build 72 UMK3
# Plus, whose windows are UMK3's by its code: PLUS_CLOSE; not the other
# hacks). FLAG_PLUS (bit 3) says the set is UMK3 Plus: the Move List
# window shows its own pages (tools/move_list.py, move_list_plus.txt), the
# Kombat Kodes page offers its own three Ultimate Kombat Kodes (Build 64) and
# the OSD has no Cheats item (Build 64: its MRA has no cheats); the MRA of the
# Plus hack sets it (mra_gen.py), with or without sites. FLAG_NOCHEAT (bit 4,
# Build 69) says the set's MRA has no <cheats> (UMK3 Plus, WWF proto 2.01):
# the OSD leaves the Cheats item out of the Extras page (the framework would
# show it greyed); mra_gen.py sets it from the cheat tables. Build 98, the
# HBMAME hacks (mra_gen.py): FLAG_TE (bit 5) says the set's VS kode table is
# UMK3 Tournament Edition 2.0.042's (kombat_kodes.te_kodes: six kodes at its
# own numbers; the core enters those and shows their lines), FLAG_NOUKK (bit
# 6) that the game never shows the Ultimate Kombat Kode screen (Juggernauts,
# Tournament Edition, WaveNet: seen in HBMAME; the core refuses those kodes),
# FLAG_NOEJB (bit 7) that the program has no EJB menu code
# (cut_content.ejb_code; UMK3 WaveNet: Open EJB Menu says so)
FLAG_SITES, FLAG_ONLY, FLAG_GATE, FLAG_PLUS, FLAG_NOCHEAT = 1, 2, 4, 8, 16
FLAG_TE, FLAG_NOUKK, FLAG_NOEJB = 32, 64, 128
def direct_bytes(sites, only, gate=True):
    """config bytes 15 on: the flags, 16 zero bytes (so the table starts on
    config byte 32), then 256 sites by character * 8 + slot, each two 16-bit
    little endian words: the low 16 bits of the frame limit's word address
    (counted in words from the start of the program ROM) and, in bits 2-0
    of the next, the rest; bit 15 of that one says there is a site"""
    if not sites:
        return b""
    tab = [(0, 0)] * 256
    for (c, s), w in sites.items():
        tab[c * 8 + s] = (w & 0xFFFF, 0x8000 | (w >> 16))
    flags = FLAG_SITES | (FLAG_ONLY if only else 0) | (FLAG_GATE if gate else 0)
    return bytes([flags] + [0] * 16) + b"".join(struct.pack("<HH", *x) for x in tab)


def parse_direct(b):
    """({(char, slot): word}, only) from config bytes 15 on; None without sites"""
    if not b or not b[0] & FLAG_SITES:
        return None
    sites = {}
    for i in range(256):
        lo, hi = struct.unpack_from("<HH", b, 17 + 4 * i)
        if hi & 0x8000:
            sites[(i // 8, i % 8)] = ((hi & 7) << 16) | lo
    return sites, bool(b[0] & FLAG_ONLY)


def setup(family, rom_bytes, gate=True):
    """(table, config bytes 15 on) for a set: the core's table for its
    finishing moves (0: none) and its direct finishing move sites (with
    the distance gate unless gate is False: the hacks that are not UMK3
    Plus). A set
    whose moves are the table's but for a few (UMK3 Plus adds some and
    changes one) gets the closest table and direct finishers only: its
    sequences are not the table's."""
    if family not in NCHAR:
        return 0, b""
    try:
        t, diff = which(rom_bytes, family)
        only = False
        if not t:
            best, diff = closest(rom_bytes, family)
            mine = rom_moves(rom_bytes, family)
            core = core_programs()[best]
            keys = {k for k in core if k[0] < NCHAR[family]}
            common = keys & set(mine)
            if best and len(common) >= 0.9 * len(keys) and all(core[k] == mine[k] for k in common):
                t, only = best, True
        if not t:
            print(f"finishing_moves: {family}: no table matches ({len(diff)} differences)", file=sys.stderr)
            return 0, b""
        core = core_directs()[t]
        legacy = rom_moves(rom_bytes, family)
        sites = {k: w for k, (p, w) in rom_directs(rom_bytes, family).items() if core.get(k) == p and k in legacy}
        if only:
            # UMK3 Plus: its own moves (table 3), if the image has them as the core plays them
            try:
                own = core_directs()[3]
                sites.update({k: w for k, (p, w, _) in rom_extras(rom_bytes).items() if own.get(k) == p})
            except NoMatch:
                pass
        if only and len(sites) < 0.9 * len(core):
            print(f"finishing_moves: {family}: {len(sites)} direct sites of {len(core)}: no finishing moves", file=sys.stderr)
            return 0, b""
        return t, direct_bytes(sites, only, gate)
    except NoMatch as e:
        print(f"finishing_moves: {family}: {e}", file=sys.stderr)
        return 0, b""


def cond_windows(img, start):
    """the distance windows of a move's condition routine as the disassembly
    reads them: the (A5, A6) immediates (`MOVI lo,A5 ; MOVI hi,A6`) of each run
    of code reachable from START by jumps and conditional jumps, sorted"""
    import tms34010_dis as dis
    seen, todo, out = set(), [start], set()
    while todo:
        pc = todo.pop()
        run = {}
        while pc not in seen and img.inside(pc):
            seen.add(pc)
            t, n, info = dis.dis(img, pc)
            if t.startswith("MOVI") and ",A5" in t:
                run["A5"] = info["imm"]
            if t.startswith("MOVI") and ",A6" in t:
                run["A6"] = info["imm"]
            tg = info.get("target")
            if info.get("kind") in ("jump", "cond") and tg is not None and img.inside(tg) and tg not in seen:
                todo.append(tg)
            if info.get("kind") in ("jump", "ret"):
                break
            pc += 16 * n
        if run:
            out.add((run.get("A5"), run.get("A6")))
    return sorted(out, key=lambda x: (x[0] or 0, x[1] or 0))


def cond_code(img, start):
    """the code of a move's condition routine as the disassembly reads it:
    the instructions reachable from START by jumps and conditional jumps
    (calls not followed), in the order found, with jump targets inside it as
    their place in that order and other program addresses as ADDR, so that
    the same routine elsewhere in a program reads the same (Build 113)"""
    import tms34010_dis as dis
    seen, todo, order = set(), [start], []
    while todo:
        pc = todo.pop(0)
        while pc not in seen and img.inside(pc):
            seen.add(pc)
            t, n, info = dis.dis(img, pc)
            order.append((pc, t, info))
            tg = info.get("target")
            if info.get("kind") in ("jump", "cond") and tg is not None and img.inside(tg) and tg not in seen:
                todo.append(tg)
            if info.get("kind") in ("jump", "ret"):
                break
            pc += 16 * n
    at = {pc: i for i, (pc, _, _) in enumerate(order)}
    out = []
    for pc, t, info in order:
        tg = info.get("target")
        if tg is not None and tg in at:
            t = t.replace(f"{tg:08X}", f"@{at[tg]}").replace(f"{tg:X}", f"@{at[tg]}")
        out.append(re.sub(r"\bFF[0-9A-F]{6}h?\b", "ADDR", t))
    return out


def same_conditions(base_rom, rom, family="umk3"):
    """Build 113: [] if every move the core has a direct site for in ROM has,
    in ROM, the condition routine BASE_ROM has for it, instruction for
    instruction (cond_code()); else the moves that differ. The windows
    (EXACT, MEASURED) come from the stock sets' conditions, so a hack's hold
    when its conditions are the stock set's: Juggernauts, Tournament Edition
    2.0.042 and WaveNet against UMK3 rev 1.2 (150 of 150 each; WaveNet's are
    at other addresses), mra_gen.py then sets their distance gate"""
    import tms34010_dis as dis
    rb, eb, bb = choose(base_rom, family)
    r, e, by = choose(rom, family)
    ib, img = dis.Image(base_rom[:0x100000]), dis.Image(rom[:0x100000])
    core = core_directs()[1]
    sites = sorted(k for k, (p, w) in rom_directs(rom, family).items() if core.get(k) == p)
    if not sites:
        return ["no direct sites"]
    return [f"{CHARS[k[0]]} {SLOTS[k[1]]}" for k in sites
            if k not in bb or k not in by or cond_code(ib, eb[bb[k]]["cond"]) != cond_code(img, e[by[k]]["cond"])]


def check_edges(roms, chars=None):
    """EXACT against the program images' own conditions: [] if every move whose
    condition routine has one window (cond_windows(): MOVI lo,A5 ; MOVI hi,A6)
    has exactly that one in EXACT (a far edge of 310 or more as no limit, a near
    edge of 30 or less as none), and every move whose condition has none is
    either a no-limit move or one of MEASURED (or the Mercy). roms: {table:
    image bytes}, table 1 a UMK3 or MK3 2.x image, 2 an MK3 1.x one, 3 UMK3
    Plus's (its own moves; its others are table 1's with PLUS_FAR for the Close
    moves, which check_plus() looks at). chars: the characters to look at (an
    MK3 2.x image as table 1: its 15)"""
    import tms34010_dis as dis
    err = []
    progs = core_programs()
    for t, rom in sorted(roms.items()):
        family = "mk3" if t == 2 else "umk3"
        r, ents, by = choose(rom, family)
        img = dis.Image(rom[:0x100000])
        keys = sorted(progs[t]) if t != 3 else PLUS_EXTRAS
        for (c, s) in keys:
            if chars is not None and c not in chars:
                continue
            want = exact(t, c, s)
            if (c, s) not in by:
                if t != 3:
                    err.append(f"table {t} {CHARS[c]} {SLOTS[s]}: no entry in the image")
                elif want != (None, None):
                    err.append(f"table 3 {CHARS[c]} {SLOTS[s]}: no condition to read, but a window {want}")
                continue
            w = cond_windows(img, ents[by[(c, s)]]["cond"])
            if len(w) == 1:
                lo, hi = w[0]
                got = (lo or None, hi if hi is not None and hi < 310 else None)
                if want != got:
                    err.append(f"table {t} {CHARS[c]} {SLOTS[s]}: the condition's window {w[0]}, EXACT {want}")
                if (CHARS[c], s) in MEASURED.get(t, set()):
                    err.append(f"table {t} {CHARS[c]} {SLOTS[s]}: in MEASURED, but its condition has a window {w[0]}")
            elif not w:
                if s != MERCY and want != (None, None) and (CHARS[c], s) not in MEASURED.get(t, set()):
                    err.append(f"table {t} {CHARS[c]} {SLOTS[s]}: no window in its condition, EXACT {want}, not in MEASURED")
            else:
                err.append(f"table {t} {CHARS[c]} {SLOTS[s]}: several windows {w}")
    return err


def check_plus(umk3_rom, plus_rom):
    """UMK3 Plus's distance windows against the core's: [] if every direct
    move of Plus has UMK3's condition routine (same address) with UMK3's
    windows, but for the moves in PLUS_CLOSE, whose far edge (the A6 immediate
    50h of the Close window) is PLUS_FAR in Plus (Build 72; see PLUS_CLOSE)"""
    import tms34010_dis as dis
    ru, eu, bu = choose(umk3_rom, "umk3")
    rp, ep, bp = choose(plus_rom, "umk3")
    iu, ip = dis.Image(umk3_rom[:0x100000]), dis.Image(plus_rom[:0x100000])
    core = core_directs()[1]
    keys = sorted(k for k, (p, w) in rom_directs(plus_rom, "umk3").items() if core.get(k) == p and k in bu and k in bp)
    err = []
    close = set()
    for k in keys:
        a, b = eu[bu[k]]["cond"], ep[bp[k]]["cond"]
        if a != b:
            err.append(f"{CHARS[k[0]]} {SLOTS[k[1]]}: condition routine at {a:08X} in UMK3, {b:08X} in Plus")
            continue
        wu, wp = cond_windows(iu, a), cond_windows(ip, b)
        if wu == wp:
            continue
        close.add(k)
        if [(x, 0x50 if y == PLUS_FAR else y) for x, y in wp] != wu or not any(y == PLUS_FAR for x, y in wp):
            err.append(f"{CHARS[k[0]]} {SLOTS[k[1]]}: windows {wu} in UMK3, {wp} in Plus: not a Close far edge of {PLUS_FAR}")
    want = {(CHARS.index(n), s) for n, ss in PLUS_CLOSE.items() for s in ss}
    want &= set(keys)
    for k in sorted(close ^ want):
        err.append(f"{CHARS[k[0]]} {SLOTS[k[1]]}: " + ("differs in Plus, not in PLUS_CLOSE" if k in close else "in PLUS_CLOSE, but its window is UMK3's"))
    err += check_extras(plus_rom)
    return err, len(keys), len(close)


def check_extras(plus_rom):
    """UMK3 Plus's own moves (PLUS_WHERE) in its program image: [] if each is
    there with the direct program the core plays and, where its condition
    routine has its distance window in the code (`MOVI lo,A5 ; MOVI hi,A6`),
    a window that matches PLUS_WHERE (the first and last of the 10-pixel
    steps inside it: 30 for a near edge up to 40, the Close edge at PLUS_FAR)"""
    import tms34010_dis as dis
    try:
        found = rom_extras(plus_rom)
    except NoMatch as e:
        return [str(e)]
    img = dis.Image(plus_rom[:0x100000])
    own = core_directs()[3]
    err = []
    for k, (prog, _, cond) in sorted(found.items()):
        name = f"{CHARS[k[0]]} {SLOTS[k[1]]}"
        if own.get(k) != prog:
            err.append(f"{name}: the entry wants {prog!r}, the core plays {own.get(k)!r}")
        w = cond_windows(img, cond)
        if len(w) != 1 or None in w[0]:
            continue
        lo, hi = w[0]
        got = where(3, *k)
        want = (30 if lo <= 40 else -(-lo // 10) * 10, min(310, hi // 10 * 10))
        if got != want:
            err.append(f"{name}: its condition's window is {lo}-{hi}, WHERE has {got}, expected {want}")
        if hi == PLUS_FAR and not plus_close(3, *k):
            err.append(f"{name}: a Close window ending at {PLUS_FAR}, not in PLUS_CLOSE")
        if plus_close(3, *k) and hi != PLUS_FAR:
            err.append(f"{name}: in PLUS_CLOSE, but its window ends at {hi}")
    return err


def check_matcher(rom_bytes):
    """the matcher as the disassembly reads it: [] if it is the routine this
    file's idea of a direct finisher needs, else what is not"""
    import tms34010_dis as dis
    img = dis.Image(rom_bytes[:0x100000])
    err = []
    # the stubs' common JR target is the matcher
    from collections import Counter
    n = len(rom_bytes[:0x100000]) // 2
    w = struct.unpack("<%dH" % n, rom_bytes[:n * 2])
    c = Counter()
    for i in range(n - 5):
        if w[i] == 0x09EE and w[i + 3] == 0xC000:
            d = w[i + 4] - (0x10000 if w[i + 4] & 0x8000 else 0)
            c[(ROM_BIT + i * 16 + 48 + 32 + d * 16) & 0xFFFFFFFF] += 1
    if not c:
        return ["no stub of the move tables"]
    m = c.most_common(1)[0][0]
    pc, ins = m, []
    for _ in range(14):
        t, nw, info = dis.dis(img, pc)
        ins.append((pc, t, info))
        pc += 16 * nw
    texts = [t for _, t, _ in ins]
    if not texts[0].startswith("MOVE   *A14,A0,1"):
        err.append("the matcher does not start by reading the entry")
    if not any(t.startswith("ADDI   90h,A11") for t in texts):
        err.append(f"no ADDI {LIM_WORD * 16:X}h,A11 (the frame limit's offset)")
    call = [(a, i) for a, t, i in ins if t.startswith("CALLR")]
    if not call:
        return err + ["no call of the sequence check"]
    sub = call[0][1]["target"]
    seq, pc = [], sub
    for _ in range(12):
        t, nw, info = dis.dis(img, pc)
        seq.append((pc, t, info))
        pc += 16 * nw
    k = [j for j, (_, t, _) in enumerate(seq) if t.startswith("MOVE   *A11+,A9,0")]
    if not k or not seq[k[0] + 1][1].startswith("JREQ"):
        return err + ["the frame limit is not read and tested for 0 first"]
    ok = seq[k[0] + 1][2]["target"]
    tail = [dis.dis(img, ok)]
    a = ok + 16 * tail[0][1]
    tail.append(dis.dis(img, a))
    a += 16 * tail[1][1]
    tail.append(dis.dis(img, a))
    if [x[0] for x in tail] != ["MMFM   SP,A8", "SETC", "RETS"]:
        err.append(f"a zero frame limit does not end in SETC / RETS ({[x[0] for x in tail]})")
    return err


def check_direct(rom_bytes, family, table, b):
    """the sites in config bytes 15 on, re-derived: the matcher is the
    routine the idea needs, and each site is the frame limit word of an
    entry whose handler is the move's"""
    err = check_matcher(rom_bytes)
    got = parse_direct(b)
    if got is None:
        return err + ["no sites"]
    sites, only = got
    rom = Rom(rom_bytes)
    all_ents = rom.entries()
    ents = {}
    for e in all_ents:
        ents.setdefault(e["addr"], []).append(e)
    hm = classify(rom, all_ents)
    core = dict(core_directs()[table])
    if only:
        core.update(core_directs()[3])
    for (c, s), word in sorted(sites.items()):
        name = f"{CHARS[c]} {SLOTS[s]}"
        a = ROM_BIT + (word - LIM_WORD) * 16
        mine = [x for x in ents.get(a, []) if x["char"] == c and hm.get(x["hnd"]) == s and x["std"]]
        if not mine:
            err.append(f"{name}: no entry of that move at {a:08X} that joins the matcher")
            continue
        e = mine[0]
        if not 0 < e["lim"] < 256:
            err.append(f"{name}: the frame limit is {e['lim']}")
        if (c, s) not in core:
            err.append(f"{name}: not a move of the core's table {table}")
        elif direct_program(rom, e) != core[(c, s)]:
            err.append(f"{name}: the entry wants {direct_program(rom, e)!r}, the core plays {core[(c, s)]!r}")
    return err


def write_top(programs):
    """the top level's OSD lines (the Auto Finishing Moves page and the Move List
    option) as osd_lines() and move_list_lines() have them; returns whether
    the file changed"""
    text = open(TOP, encoding="utf-8", newline="").read()
    eol = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(eol)
    def block(pat, new):
        idx = [i for i, l in enumerate(lines) if re.match(pat, l)]
        if not idx or idx != list(range(idx[0], idx[-1] + 1)):
            raise NoMatch(f"the top level's lines for {pat} are not one block")
        lines[idx[0]:idx[-1] + 1] = ["\t" + l for l in new]
    block(r'^\s*"[^"\n]*,Move List,[^"\n]*",\s*$', move_list_lines())
    block(r'^\s*"[^"\n]*,Auto Finishing Moves;",\s*$', LINK_LINES)
    block(r'^\s*"(?:[HhDd][0-9A-V])*P9[^"\n]*",\s*$', osd_lines(programs))
    new = eol.join(lines)
    if new != text:
        open(TOP, "w", encoding="utf-8", newline="").write(new)
    return new != text


def check_core():
    """the OSD page and the Move List option in the top level against the
    programs and WHERE"""
    programs = core_programs()
    want = [re.sub(r'^"|",$', "", l) for l in osd_lines(programs)]
    top = open(TOP, encoding="utf-8").read()
    have = re.findall(r'^\s*"((?:[HhDd][0-9A-V])*P9[^"\n]*)",\s*$', top, re.M)
    link_have = re.findall(r'^\s*"([^"\n]*,Auto Finishing Moves;)",\s*$', top, re.M)
    if link_have != [l[1:-2] for l in LINK_LINES]:
        err_link = f"Auto Finishing Moves link lines {link_have!r}, expected {[l[1:-2] for l in LINK_LINES]!r}"
    else:
        err_link = None
    err = []
    err += check_pages(programs)
    wins = core_windows()
    if sorted(programs[3]) != PLUS_EXTRAS:
        err.append(f"table 3 has {[(CHARS[c], SLOTS[s]) for c, s in sorted(programs[3])]}, expected UMK3 Plus's own moves {[(CHARS[c], SLOTS[s]) for c, s in PLUS_EXTRAS]}")
    if core_plus_only() != set(programs[3]):
        err.append(f"the core marks {sorted(core_plus_only() ^ set(programs[3]))} differently as moves of UMK3 Plus only")
    if any(programs[3].values()):
        err.append("table 3 has a typed program: UMK3 Plus's own moves are direct only")
    for t in (1, 2, 3):
        for (c, s) in programs[t]:
            if wins[t].get((c, s)) != gate(t, c, s):
                err.append(f"table {t} {CHARS[c]} {SLOTS[s]}: the core's window {wins[t].get((c, s))}, expected {gate(t, c, s)}")
        for k in set(wins[t]) - set(programs[t]):
            err.append(f"table {t}: a window for {CHARS[k[0]]} {SLOTS[k[1]]}, which has no move")
    pcl = core_plus_close()
    for t in (1, 2, 3):
        pwant = {k for k in programs[t] if plus_close(t, *k)}
        if pcl[t] != pwant:
            err.append(f"table {t}: the core marks {sorted(pcl[t] ^ pwant)} differently for Plus (Close moves ending at {PLUS_FAR} pixels)")
    src = open(FIN, encoding="utf-8").read()
    for lp_name, lp_want in (("PLUS_HI", PLUS_FAR),):
        m = re.search(r"localparam\s+\[8:0\]\s+" + lp_name + r"\s*=\s*9'd(\d+);", src)
        if not m or int(m.group(1)) != lp_want:
            err.append(f"rtl/wunit_finish.sv: {lp_name} is {m and m.group(1)}, expected {lp_want}")
    # Build 113: the characters' places on the menu mask
    rtl_place = {int(c): (int(g), int(i)) for c, g, i in
                 re.findall(r"5'd(\d+)\s*:\s*place = \{3'd(\d), 3'd(\d)\};", src)}
    if rtl_place != dict(enumerate(PLACE)):
        err.append("rtl/wunit_finish.sv: the place table is not PLACE")
    if re.search(r"localparam\s+\[8:0\]\s+MARGIN\b", src):
        err.append("rtl/wunit_finish.sv: MARGIN is back (Build 84: the windows are exact)")
    for t in (1, 2, 3):
        for (c, s) in programs[t]:
            try:
                exact(t, c, s)
            except KeyError:
                err.append(f"table {t} {CHARS[c]} {SLOTS[s]}: no exact window (EXACT)")
    if err_link:
        err.append(err_link)
    ml_want = [re.sub(r'^"|",$', "", l) for l in move_list_lines()]
    ml_have = re.findall(r'^\s*"([^"\n]*,Move List,[^"\n]*)",\s*$', top, re.M)
    if ml_have != ml_want:
        err.append(f"Move List option lines {ml_have!r}, expected {ml_want!r}")
    if have != want:
        for a, b in zip(have + [""] * len(want), want + [""] * len(have)):
            if a != b:
                err.append(f"OSD has {a!r}, expected {b!r}")
                break
        err.append(f"{len(have)} OSD lines, expected {len(want)}")
    return err


# ----------------------------------------------------------------------------
# MAME (tools/lua/finishing_moves.lua)
# ----------------------------------------------------------------------------

# the sets: family, state variable word, the core's table
SETS = {
    "umk3": ("umk3", 0x6096, 1), "umk3r11": ("umk3", 0x6096, 1), "umk3r10": ("umk3", 0x6096, 1),
    "mk3": ("mk3", 0x6096, 1), "mk3r20": ("mk3", 0x6096, 1), "mk3r10": ("mk3", 0x601E, 2), "mk3p40": ("mk3", 0x601E, 2),
    "umk3plus20220307": ("umk3", 0x6096, 1),       # HBMAME's UMK3 Plus Beta II
    # Build 97: HBMAME's Juggernauts v1.0, Tournament Edition 2.0.042, WaveNet
    "umk3j": ("umk3", 0x6096, 1), "umk3te42": ("umk3", 0x6096, 1), "umk3wn": ("umk3", 0x6096, 1),
}
DISTS = list(range(30, 320, 10))
MERCY_DISTS = list(range(100, 320, 20))



class Refused(Exception):
    """the core's player will not start the move at this distance (message 10 too close, 11 too far)"""


def rtl_frames(sim, family, kst, table, winner, c, slot, cfg=None, dist=None, arm=False, wtable=None):
    """what the core's player holds a frame, as sim/finish prints it, with
    the fighters dist pixels apart (default: the middle of the move's window,
    where the core's player starts it; at another distance a direct move may
    be refused: Refused). With cfg (an MRA's configuration bytes in a file)
    the player has the MRA's direct finisher sites: the tokens then also say
    when its read patch goes on (p:WWWWW:F, F 1 when the game starting the
    move stops the player) and off (p:off); the player ends with message 9
    when the game, as the bench plays it, never takes the move. With arm the
    move is picked first and FINISH HIM starts 3 frames later (Build 54: the
    player looks at the FINISH HIM on its first frame, so the tokens start with
    a frame of nothing)"""
    import subprocess
    if dist is None:
        lo, hi = gate(wtable or table, c, slot)      # wtable 3: one of UMK3 Plus's own 8 moves (the player's table is 1)
        dist = (max(lo, 30) + min(hi, 310)) // 2
    args = [sim, "-table", str(table), "-winner", str(winner), "-opt", str(OPT_ORDER[family].index(c)),
            "-char", str(c), "-slot", str(slot), "-kstate", f"{kst:x}", "-dist", str(dist)] + \
           (["-umk3"] if family == "umk3" else []) + (["-left"] if winner == 2 else []) + (["-cfg", cfg] if cfg else []) + \
           (["-fhat", "3", "-wait", "3"] if arm else [])
    lines = subprocess.run(args, capture_output=True, text=True, check=True).stdout.split("\n")
    info = [l for l in lines if l.startswith("info") and not (arm and l == "info 12")]
    if info in (["info 10"], ["info 11"]):
        raise Refused(int(info[0].split()[1]))
    # UMK3 Plus's player (FLAG_PLUS in the MRA's byte 15) keeps trying a refused
    # move in the window until the game takes it or FINISH HIM is over: with no
    # game in the bench it ends with no message at all
    plus = bool(cfg) and bool(open(cfg, "rb").read(16)[15] & 8)
    if info not in (["info 6"], ["info 9"] if cfg else [], *([[]] if plus else [])):
        raise NoMatch(f"{CHARS[c]} {SLOTS[slot]}: the player says {lines[:3]}")
    toks = []
    for l in lines:
        t = l.split()
        if l.startswith("patch on"):
            toks.append("p:%s:%d" % (t[2], slot != MERCY))
        elif l.startswith("patch off"):
            toks.append("p:off")
        elif len(t) == 2 and not l.startswith("info"):
            toks.append("r:%s.%s" % tuple(t))
    return " ".join(toks)


def mame(args):
    """--mame WTUNIT ROMDIR SET OUTDIR [--rtl SIM [--cfg MRA_CONFIG_FILE]]
    [--winner 2] [--chars N,..] [--slots N,..] [--dists D,..|label] [--mercy D,..]
    [--lead FRAMES] [--gate on] [--arm on]: every move of the set's characters in MAME. --arm on
    (with --rtl): the player has the move set before FINISH HIM, as the OSD sets it (Build 54).
    --cfg (with --rtl)
    plays the direct finishers the MRA's configuration has (sim/finish -cfg;
    the harness reads the move's frame limit ROM word as 0 while the player's
    patch is on and stops the player when the game starts the move). The
    distances are those between the fighters when the move is entered (the
    loser has come to rest). --gate on asks the core's player at each
    distance (sim/finish -dist): where it refuses (message 10 / 11) nothing
    is played, the rest is; without it every distance is played with the
    tokens the player has in the middle of the move's window. --gate probe
    plays every distance too and also asks the player, then says where it
    would have refused a move the game takes (a false refusal: the summary
    line says FALSE REFUSAL). --dists edges: the grid distances around each
    end of the core's window (two out, two in) and its middle"""
    import subprocess
    import tempfile
    wtunit, romdir, sset, outdir = args[:4]
    opt = dict(zip(args[4::2], args[5::2]))
    family, kst, table = SETS[sset]
    winner = int(opt.get("--winner", "1"))
    chars = [int(x) for x in opt["--chars"].split(",")] if "--chars" in opt else range(NCHAR[family])
    slots = [int(x) for x in opt["--slots"].split(",")] if "--slots" in opt else range(len(SLOTS))
    dists = [int(x) for x in opt["--dists"].split(",")] if opt.get("--dists", "label") not in ("label", "edges") else DISTS
    mercy_dists = [int(x) for x in opt["--mercy"].split(",")] if "--mercy" in opt else MERCY_DISTS
    lua = os.path.join(REPO, "tools", "lua", "finishing_moves.lua")
    plus = "--cfg" in opt and bool(open(opt["--cfg"], "rb").read(16)[15] & FLAG_PLUS)     # UMK3 Plus's MRA
    programs = dict(core_programs()[table])
    if plus:
        programs.update(core_programs()[3])               # UMK3 Plus's own 8 moves (direct finishers, no typed program)
    for c in chars:
        d = os.path.join(outdir, f"{sset}_{c}")
        os.makedirs(d, exist_ok=True)
        lines = []
        refused = {}                                    # {slot: {distance: message}}
        for (cc, s), p in sorted(programs.items()):
            if cc != c or s not in slots:
                continue
            kind = {3: "a", MERCY: "m"}.get(s, "f")
            # label: each end of the window (5 in) and the middle
            t = 3 if plus and (c, s) in PLUS_EXTRAS else table      # 3: one of UMK3 Plus's own 8 moves
            w = where(t, c, s)
            if opt.get("--dists") == "edges":
                g_lo, g_hi = (gate_plus if plus else gate)(t, c, s)
                ds = sorted({d for d in DISTS if (g_lo > 0 and g_lo - 25 <= d <= g_lo + 15) or (g_hi != GATE_NONE and g_hi - 15 <= d <= g_hi + 25)}
                            | {(max(g_lo, 30) + min(g_hi, 310)) // 20 * 10})
                if plus:
                    # UMK3 Plus's gate has no margin: the pixel each side of each of its ends too
                    ds = sorted(set(ds) | {g + k for g in (g_lo, g_hi) if 30 < g < 310 for k in (-1, 0, 1)})
            else:
                ds = sorted({w[0] + (5 if w[0] > 30 else 0), (w[0] + w[1]) // 2, w[1] - (5 if w[1] < 310 else 0)}) \
                    if opt.get("--dists") == "label" else mercy_dists if s == MERCY else dists
            if "--rtl" in opt:
                try:
                    if opt.get("--gate") in ("on", "probe"):
                        want, ds, p = sorted(set(ds)), [], None
                        for dd in want:
                            try:
                                p = rtl_frames(opt["--rtl"], family, kst, table, winner, c, s, opt.get("--cfg"), dd, arm=opt.get("--arm") == "on", wtable=t)
                                ds.append(dd)
                            except Refused as e:
                                refused.setdefault(s, {})[dd] = e.args[0]
                        if opt["--gate"] == "probe":
                            ds = want                       # play what it would refuse too
                        if not ds:
                            continue
                        if p is None:
                            # refused everywhere: the tokens of the middle of its window
                            p = rtl_frames(opt["--rtl"], family, kst, table, winner, c, s, opt.get("--cfg"), arm=opt.get("--arm") == "on", wtable=t)
                    else:
                        p = rtl_frames(opt["--rtl"], family, kst, table, winner, c, s, opt.get("--cfg"), arm=opt.get("--arm") == "on", wtable=t)
                except NoMatch as e:
                    print(f"{sset} skipped: {e}")      # the player has no such move (a set of direct finishers only)
                    continue
            lines.append(f"c{c}s{s} {kind} {','.join(map(str, ds))} {p}")
        open(os.path.join(d, "tests.txt"), "w").write("\n".join(lines) + "\n")
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, FM_TESTS=os.path.join(d, "tests.txt"), FM_OUT=d, FM_KSTATE=f"{kst:x}",
                       FM_UMK3="1" if family == "umk3" else "0", FM_P1=str(c if winner == 1 else 0),
                       FM_P2=str(c if winner == 2 else 0), FM_STAGE="a", FM_WINNER=str(winner),
                       FM_LEAD=opt.get("--lead", "0" if "--rtl" in opt else "10"),
                       FM_MERCY=programs.get((c, MERCY), "rdy hold:RN w:66 D D rel:RN"))
            if "--cfg" in opt:
                # Build 89: the MRA's dizzy and stance loops (bytes 1056-1061) for the harness's READY
                cb = open(opt["--cfg"], "rb").read()
                if len(cb) >= 1062 and any(cb[1056:1062]):
                    env["FM_DIZZY"] = f"{ROM_BIT + ((cb[1056] | cb[1057] << 8 | (cb[1058] & 7) << 16) << 4):08X}"
                    env["FM_STANCE"] = f"{ROM_BIT + ((cb[1059] | cb[1060] << 8 | (cb[1061] & 7) << 16) << 4):08X}"
            subprocess.run([wtunit, sset, "-rompath", romdir, "-state_directory", tmp, "-nvram_directory", tmp,
                            "-cfg_directory", tmp, "-video", "none", "-sound", "none", "-nothrottle",
                            "-skip_gameinfo", "-autoboot_script", lua], env=env, capture_output=True)
        res = {}
        for line in open(os.path.join(d, "results.txt")):
            t = line.split()
            if len(t) == 4 and t[0].startswith("c"):
                slot = int(t[0].split("s")[1])
                ok = t[3] == ("revived" if slot == MERCY else f"type{EXPECT[slot]}")
                res.setdefault(slot, []).append((int(t[1]), ok))
            elif t and t[0] != "done":
                print(f"{CHARS[c]}: {line.strip()}")
        for slot in refused:
            res.setdefault(slot, [])
        # what the core's player refused is not played: "c0s0 140 gate10" a line
        with open(os.path.join(d, "gate.txt"), "w") as f:
            for slot, r in sorted(refused.items()):
                for dd, msg in sorted(r.items()):
                    f.write(f"c{c}s{slot} {dd} gate{msg}\n")
        for slot, r in sorted(res.items()):
            good = [m for m, ok in r if ok]
            bad = [m for m, ok in r if not ok]
            ref = sorted(refused.get(slot, {}))
            false = [m for m in good if m in ref]
            print(f"{sset} {CHARS[c]:17s} {SLOTS[slot]:15s} {distance(3 if plus and (c, slot) in PLUS_EXTRAS else table, c, slot):14s} "
                  + (f"{min(good)}-{max(good)}" if good else "NONE") + (f", not at {bad}" if bad else "")
                  + (f", the core refuses {ref}" if ref else "")
                  + (f", FALSE REFUSAL at {false}" if opt.get("--gate") == "probe" and false else ""), flush=True)


EXPECT = {0: 1, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5}


def sweep_windows(root, sset):
    """{(char, slot): {distance: fired}} from a sweep's results (--mame with
    --dists: root/<sset>_<char>/results.txt)"""
    import glob
    out = {}
    for p in glob.glob(os.path.join(root, f"{sset}_*", "results.txt")):
        for line in open(p):
            t = line.split()
            m = re.match(r"c(\d+)s(\d+)$", t[0]) if len(t) == 4 else None
            if m:
                c, sl = int(m.group(1)), int(m.group(2))
                out.setdefault((c, sl), {})[int(t[1])] = t[3] == ("revived" if sl == MERCY else f"type{EXPECT[sl]}")
    return out


def sweep_measured(root, sset):
    """{(char, slot): [(distance measured when the move's last input went in, fired)]}
    from a sweep's results; for the sweeps of Builds 47-49, where the loser slid
    on after it was put down, the measured distance is the true one and the
    requested one is about 10 px short"""
    import glob
    out = {}
    for p in glob.glob(os.path.join(root, f"{sset}_*", "results.txt")):
        for line in open(p):
            t = line.split()
            m = re.match(r"c(\d+)s(\d+)$", t[0]) if len(t) == 4 else None
            if m:
                c, sl = int(m.group(1)), int(m.group(2))
                out.setdefault((c, sl), []).append((int(t[2]), t[3] == ("revived" if sl == MERCY else f"type{EXPECT[sl]}")))
    return out


def where_text(table_rows):
    """the source of WHERE for {table: {character: (window or None) * 6}}"""
    L = ["WHERE = {"]
    for t in sorted(table_rows):
        L.append(f"    {t}: {{")
        for name, row in table_rows[t].items():
            L.append(f"        {name!r}: ({', '.join(repr(w) for w in row)}),")
        L.append("    },")
    L.append("}")
    return "\n".join(L)


def windows(root, sset, table, old=None, write=False):
    """what a sweep (settled loser, Build 50) says WHERE should be for table:
    each move's first and last distance it fired at (the Mercy is not here: its
    sweep is a coarser one, see MERCY_WHERE); prints the moves whose window
    differs from WHERE's and what is odd (a gap in the window; a move that never
    fires). With old (a sweep from before Build 50: the loser slid, a held attack
    button did not end the move, the move's distance is the measured column) a
    move that never fires in this sweep takes its window from the old sweep's
    measured distances (the move is a Close one that holds a punch or a kick).
    With write the rows go into WHERE in this file"""
    res = sweep_windows(root, sset)
    oldm = sweep_measured(old, sset) if old else {}
    rows, odd, diff, taken = {}, [], [], []
    for (c, sl), r in sorted(res.items()):
        if sl == MERCY:
            continue
        fired = [d for d in sorted(r) if r[d]]
        name = f"{CHARS[c]} {SLOTS[sl]}"
        if not fired:
            f = sorted(m for m, ok in oldm.get((c, sl), []) if ok)
            if not f:
                odd.append(f"{name}: never fires")
                continue
            # measured distances: below 70 the fighters are in contact, no nearer limit
            lo, hi = (30 if f[0] < 70 else f[0] // 10 * 10), (f[-1] + 9) // 10 * 10
            taken.append(f"{name}: never fires, the old sweep's {f[0]}-{f[-1]} gives {(lo, hi)}")
        else:
            lo, hi = fired[0], fired[-1]
            if any(not r[d] for d in r if lo <= d <= hi):
                odd.append(f"{name}: fires at {fired} but not between")
        rows[(c, sl)] = (lo, hi)
        w = where(table, c, sl)
        if w != (lo, hi):
            diff.append(f"{name}: WHERE {w}, sweep {(lo, hi)}")
    print(f"{sset}: {len(res)} moves, {sum(len(r) for r in res.values())} points; {len(diff)} differ from WHERE; "
          f"{len(taken)} from the old sweep; {len(odd)} odd")
    for d in odd + taken + diff:
        print("  " + d)
    if write:
        new = {t: {n: list(row) for n, row in WHERE[t].items()} for t in WHERE}
        for (c, sl), w in rows.items():
            new[table].setdefault(CHARS[c], [None] * 6)[sl] = w
        text = open(__file__, encoding="utf-8").read()
        text2 = re.sub(r"^WHERE = \{.*?^\}\n", lambda m: where_text(new) + "\n", text, count=1, flags=re.S | re.M)
        assert text2 != text or not diff
        open(__file__, "w", encoding="utf-8").write(text2)
        print(f"WHERE written: table {table}, {len(rows)} moves")
    return rows


def ready_test(args):
    """--ready WTUNIT ROMDIR SET OUTDIR --cfg MRA_CONFIG_FILE [--last punch|upper|sweep]
    [--winner 2] [--chars N,..] [--slots N,..] [--target mid|far]: Build 89's READY played in
    MAME with a player who walks (tools/lua/finishing_moves.lua FM_SCENARIO=r): the last
    round's one hit is --last, and from the FINISH HIM on the player walks to the move's
    distance (the middle of its window; far: its far edge less 5, or 300) while the core's
    player lets it. The direct programs with the MRA's sites; not the Animality (it needs a
    Mercy first). Prints a line a move: what the game did, the distance, the frames from the
    FINISH HIM to the end of the program"""
    import subprocess
    import tempfile
    wtunit, romdir, sset, outdir = args[:4]
    opt = dict(zip(args[4::2], args[5::2]))
    family, kst, table = SETS[sset]
    winner = int(opt.get("--winner", "1"))
    cb = open(opt["--cfg"], "rb").read()
    plus = bool(cb[15] & FLAG_PLUS)
    sites, _ = parse_direct(cb[15:]) or ({}, False)
    dirs = {k: (p, table) for k, p in core_directs()[table].items()}
    if plus:
        dirs.update({k: (p, 3) for k, p in core_directs()[3].items()})     # UMK3 Plus's own 8 moves (table 3)
    chars = [int(x) for x in opt["--chars"].split(",")] if "--chars" in opt else range(NCHAR[family])
    slots = [int(x) for x in opt["--slots"].split(",")] if "--slots" in opt else [0, 1, 2, 4, 5, MERCY]
    last = opt.get("--last", "punch")
    lua = os.environ.get("FM_LUA") or os.path.join(REPO, "tools", "lua", "finishing_moves.lua")
    diz = ROM_BIT + ((cb[1056] | cb[1057] << 8 | (cb[1058] & 7) << 16) << 4)
    stn = ROM_BIT + ((cb[1059] | cb[1060] << 8 | (cb[1061] & 7) << 16) << 4)
    bad = 0
    for c in chars:
        d = os.path.join(outdir, f"{sset}_{last}_{c}")
        os.makedirs(d, exist_ok=True)
        lines = []
        for (cc, s), (p, tt) in sorted(dirs.items()):
            if cc != c or s not in slots or (c, s) not in sites:
                continue
            lo, hi = gate_plus(tt, c, s) if plus else gate(tt, c, s)
            if opt.get("--target") == "far":
                tgt = min(hi - 5, 300) if hi != 511 else 300
            else:
                tgt = (max(lo, 30) + min(hi, 310)) // 2
            lines.append(f"c{c}s{s} {'m' if s == MERCY else 'f'} {tgt},{lo},{hi},{sites[(c, s)]} {p}")
        if not lines:
            continue
        open(os.path.join(d, "tests.txt"), "w").write("\n".join(lines) + "\n")
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, FM_TESTS=os.path.join(d, "tests.txt"), FM_OUT=d, FM_KSTATE=f"{kst:x}",
                       FM_UMK3="1" if family == "umk3" else "0", FM_P1=str(c if winner == 1 else 0),
                       FM_P2=str(c if winner == 2 else 0), FM_STAGE="a", FM_WINNER=str(winner),
                       FM_READY="1", FM_LAST=last, FM_DIZZY=f"{diz:08X}", FM_STANCE=f"{stn:08X}")
            subprocess.run([wtunit, sset, "-rompath", romdir, "-state_directory", tmp, "-nvram_directory", tmp,
                            "-cfg_directory", tmp, "-video", "none", "-sound", "none", "-nothrottle",
                            "-skip_gameinfo", "-autoboot_script", lua], env=env, capture_output=True)
        res = open(os.path.join(d, "results.txt")).read().split("\n") if os.path.exists(os.path.join(d, "results.txt")) else []
        for r in res:
            v = r.split()
            if len(v) == 6 and v[0].startswith("c"):
                cs = re.match(r"c(\d+)s(\d+)", v[0])
                c2, s2 = int(cs.group(1)), int(cs.group(2))
                ok = v[3] == "revived" if s2 == MERCY else v[3].startswith("type")
                bad += not ok
                print(f"{sset} {last:5s} {CHARS[c2]:16s} {SLOTS[s2]:15s} target {v[2]:>3s}: {v[3]:8s} at {v[4]:>3s}, "
                      f"{v[5]:>3s} frames" + ("" if ok else "  <- NOT TAKEN"))
            elif r and r != "done":
                print(f"{sset} {last} {CHARS[c]}: {r}")
                bad += 1
    print(f"{sset} {last}: {bad} moves not taken")
    return bad


def main():
    a = sys.argv[1:]
    if a[:1] == ["--mame"] and len(a) >= 5:
        mame(a[1:])
        return
    if a[:1] == ["--ready"] and len(a) >= 5:
        sys.exit(1 if ready_test(a[1:]) else 0)
    if a[:1] == ["--write"] and len(a) == 4:
        roms = {1: (open(a[1], "rb").read(), "umk3"), 2: (open(a[2], "rb").read(), "mk3")}
        programs = {t: rom_moves(*roms[t]) for t in roms}
        directs = {t: {k: v[0] for k, v in rom_directs(*roms[t]).items()} for t in roms}
        extras = rom_extras(open(a[3], "rb").read())          # UMK3 Plus's own moves: direct only
        programs[3] = {k: "" for k in extras}
        directs[3] = {k: v[0] for k, v in extras.items()}
        text = vh(programs, directs)                         # (the file is only opened once this has worked)
        open(VH, "w").write(text)
        changed = write_top(programs)
        print(f"{os.path.relpath(VH, REPO)} written; the top level's OSD lines " + ("changed" if changed else "are as they were"))
        return
    if a[:1] == ["--windows"] and len(a) >= 4:
        opt = a[4:]
        windows(a[1], a[2], int(a[3]), old=opt[opt.index("--old") + 1] if "--old" in opt else None, write="--write" in opt)
        return
    if a == ["--check"]:
        err = check_core()
        print("core: " + ("OK" if not err else "; ".join(err)))
        sys.exit(1 if err else 0)
    if len(a) == 4 and a[0] == "--check-edges":
        roms = {1: open(a[1], "rb").read(), 2: open(a[2], "rb").read(), 3: open(a[3], "rb").read()}
        err = check_edges(roms)
        print(f"exact windows: {sum(len(progs) for t, progs in core_programs().items() if t in (1, 2)) + len(PLUS_EXTRAS)} moves, " + ("OK" if not err else "; ".join(err)))
        sys.exit(1 if err else 0)
    if len(a) == 3 and a[0] == "--check-hack":
        # Build 113: a hack's move conditions against UMK3 rev 1.2's (program images)
        bad = same_conditions(open(a[1], "rb").read(), open(a[2], "rb").read())
        print("the conditions match" if not bad else "differ: " + ", ".join(bad))
        sys.exit(1 if bad else 0)
    if len(a) == 3 and a[0] == "--check-plus":
        err, n, c = check_plus(open(a[1], "rb").read(), open(a[2], "rb").read())
        print(f"Plus: {n} moves, {c} with a nearer Close window, {len(PLUS_EXTRAS)} of its own, " + ("OK" if not err else "; ".join(err)))
        sys.exit(1 if err else 0)
    if len(a) == 3 and a[0] in ("--sites", "--check-direct") and a[2] in NCHAR:
        rom = open(a[1], "rb").read()
        t, b = setup(a[2], rom)
        got = parse_direct(b)
        if got is None:
            print("no direct finishers")
            sys.exit(1)
        sites, only = got
        if a[0] == "--sites":
            print(f"table {t}, {len(sites)} sites" + (", direct finishers only" if only else ""))
            for (c, s), w in sorted(sites.items()):
                print(f"  {CHARS[c]:17s} {SLOTS[s]:15s} word {w:05X} (address {ROM_BIT + w * 16:08X})  {({**core_directs()[t], **core_directs()[3]})[(c, s)]}")
            return
        err = check_direct(rom, a[2], t, b)
        print(f"direct sites: {len(sites)}, " + ("OK" if not err else "; ".join(err)))
        sys.exit(1 if err else 0)
    if a == ["--list"]:
        programs = core_programs()
        for t in (1, 2):
            print(f"table {t} ({TABLES[t]}):")
            for (c, s), p in sorted(programs[t].items()):
                print(f"  {CHARS[c]:17s} {SLOTS[s]:15s} {distance(t, c, s):14s} {p}")
        return
    if len(a) == 2 and a[1] in NCHAR:
        rom = open(a[0], "rb").read()
        for (c, s), p in sorted(rom_moves(rom, a[1]).items()):
            print(f"{CHARS[c]:17s} {SLOTS[s]:15s} {p}")
        t, diff = which(rom, a[1])
        print(f"core table: {t} ({TABLES.get(t, 'none')})" + ("" if t else f", {len(diff)} differences: {diff[:6]}"))
        sys.exit(0 if t else 1)
    print("usage: see the header of " + sys.argv[0], file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
