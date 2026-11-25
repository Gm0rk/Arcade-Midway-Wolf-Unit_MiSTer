#!/usr/bin/env python3
# ============================================================================
#  ai_level.py - the CPU opponent's level of every game that has the OSD's
#  Fixed AI Difficulty: the level word of MK3 and UMK3, and the difficulty
#  adjustment's call sites of Open Ice, WWF WrestleMania and the Hangtimes
#
#  MK3 and UMK3:
#
#  The game keeps the CPU opponent's level, 0 (easiest) to 9, in one word of
#  main RAM, and its AI reads it (a jump table on the level, and the CPU's
#  tables indexed by it). The word is written
#    - by the power-on RAM clear,
#    - when a game starts (UMK3: through the adjust function below with the
#      start level; the MK3 sets have a store of their own, 0 on the Medium
#      difficulty in MK3 2.x and UMK3, 3 in MK3 1.x),
#    - by the level adjust function after a match: level + A1 clamped to 0-9
#      (a match the player won raises it by 1 on the default difficulty).
#  The adjust function is the same instructions in every MK3 and UMK3 set:
#
#      MOVE @L,A0,0 / ADD A1,A0 / [MOVE A0,A0] / JRNN +1 / CLR A0 /
#      CMPI 9,A0 / JRLS +1 / MOVK 9,A0 / MOVE A0,@L,0 / RETS
#
#  (the MOVE A0,A0 is UMK3's), the Y Unit's Mortal Kombat has it too
#  (tools/yunit_fmoves.py in that core); L is the word's bit address (a
#  main RAM word is at 01000000h + 16 * word). scan() finds it in a program
#  ROM; mra_gen.py puts it in the MRA's configuration bytes 16-17 (the main
#  RAM word, low byte first, 0: none) and the board replaces the data of
#  every CPU write of a value under 10 to that word with the chosen level
#  (rtl/midway_wunit.sv).
#
#  Open Ice, WWF WrestleMania, NBA Hangtime and Maximum Hangtime keep no
#  level in RAM: their difficulty is an operator adjustment in the CMOS (the
#  adjustment menu's COMPUTER DIFFICULTY in Open Ice and Rampage World Tour,
#  GAME DIFFICULTY in WWF, DRONE DIFFICULTY in the Hangtimes; the menu's
#  table gives its index and range) that the game reads when it needs it,
#  through one function (A0 = the adjustment's index in, its value back in A0
#  and nothing else; each call also checks the adjustments' checksum). The
#  games call it as  MOVK / MOVI index,A0 / CALLA reader. sites() finds the
#  menu's entry, the reader (by its code, READERS) and the CALLAs of it that
#  load the difficulty's index; mra_gen.py puts up to four of them in the
#  MRA's configuration bytes 28-39 (3 bytes each, the word index of the CALLA
#  in the program ROM, low byte first) and, while the OSD option is on, the
#  board returns MOVI level,A0 and a NOP for the CALLA's three words
#  (rtl/wunit_cheat.sv, instruction fetches only, as the Cheats menu's ROM
#  units and the attract units). The games' own dynamic parts still act on
#  the level (Open Ice moves it with the score, WWF adds the opponent's
#  tier, the Hangtimes rate the computer's players with it each quarter).
#  Rampage World Tour has the menu entry and the reader, but nothing calls
#  the reader with the difficulty's index: no sites, no option.
#
#  Usage:
#    ai_level.py PROGRAM.BIN [...]        the level word of each program ROM
#                                         (1 MB images, as tools/wunit_roms.py
#                                         builds them)
#    ai_level.py --sites PROGRAM.BIN [...]
#                                         the difficulty adjustment's index,
#                                         range and call sites of each
#    ai_level.py --mame WTUNIT ROMDIR PROGDIR OUTDIR [--sets a,b] [--jobs N]
#                                         plays the sets in MAME (tools/lua/
#                                         ai_level.lua): PROGDIR holds the sets'
#                                         program ROM images, SET.bin
#
#  What --mame checks, per set, 1-player games from power-on (the harness
#  wins every round, or loses every one):
#    own      the game's own levels at each fight (the word is written when
#             a game starts and after each match), as the first thing to see
#    pin 7    won matches with the level held at 7: every fight is at 7
#    pin 4    lost matches with the level held at 4: every fight is at 4
#    CPU      the first fight with the player standing still and topped up
#             when low: the hits the CPU lands in 1500 frames at level 0 and
#             at level 9 (they differ: the AI follows the word)
#  The hack set (UMK3 Plus Beta II) has the same function at the same
#  address; it reboots in MAME and is not checked there. (UMK3 TAG, parked in
#  Build 63, played in MAME's umk3 driver and was checked as --sets umk3tag
#  with PROGDIR/umk3tag.bin; its SETS entry is gone with its MRA.)
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

ROM_BIT = 0xFF800000
RAM_BIT = 0x01000000

# set -> (state variable word, UMK3's RAM layout): finishing_moves.py's table
SETS = {
    "umk3": (0x6096, True), "umk3r11": (0x6096, True), "umk3r10": (0x6096, True),
    "mk3": (0x6096, False), "mk3r20": (0x6096, False), "mk3r10": (0x601E, False), "mk3p40": (0x601E, False),
}

NO = 0x10000                            # a wildcard in a pattern


def _match(w, i, pat):
    for k, p in enumerate(pat):
        if p != NO and w[i + k] != p:
            return False
    return True


def scan(prog):
    """The main RAM word of the CPU level in a program ROM (bytes, 1 MB from
    FF800000h), or None when the adjust function is not found exactly once."""
    n = len(prog) // 2
    w = struct.unpack("<%dH" % n, prog[:n * 2])
    found = set()
    #            JRNN+1  CLR A0  CMPI 9,A0     JRLS+1  MOVK 9,A0  MOVE A0,@L,0  RETS
    tail = [0xCF01, 0x5600, 0x0B40, 0xFFF6, 0xC201, 0x1920, 0x0580, NO, NO, 0x0960]
    for i in range(n - 15):
        if w[i] != 0x05A0 or w[i + 3] != 0x4020:
            continue
        j = i + 4
        if w[j] == 0x4C00:                  # UMK3: MOVE A0,A0 (sets the flags)
            j += 1
        if not _match(w, j, tail):
            continue
        if w[i + 1] != w[j + 7] or w[i + 2] != w[j + 8]:
            continue                        # the store is to another word
        found.add(w[i + 1] | (w[i + 2] << 16))
    if len(found) != 1:
        return None
    bit = found.pop()
    if bit < RAM_BIT or bit >= RAM_BIT + 0x80000 * 8 or (bit - RAM_BIT) % 16:
        return None
    return (bit - RAM_BIT) >> 4


def config(prog):
    """The word for the MRA's configuration bytes 16-17 (0: none)."""
    return scan(prog) or 0


# ----------------------------------------------------------------------------
# The other games' difficulty: the call sites of the operator adjustment
# ----------------------------------------------------------------------------

DIFF_TITLES = ("COMPUTER DIFFICULTY", "GAME DIFFICULTY", "DRONE DIFFICULTY")   # the adjustment menus' titles
SITE_FAMILIES = ("openice", "wwfmania", "nbahangt")   # mra_gen.py's families with the option
MAX_SITES = 4                       # config bytes 28-39: four sites of three bytes
SITE_BYTES = 3
CALLA = 0x0D5F                      # CALLA addr32 (three words)
MOVI_A0 = 0x09C0                    # MOVI IW,A0 (two words)


def _string(prog, p):
    """The ASCII string a ROM bit address points to ('' if none)."""
    if not 0xFF800000 <= p <= 0xFFFFFFFF or p % 8:
        return ""
    o = (p - ROM_BIT) // 8
    s = prog[o:o + 40].split(b"\0")[0]
    return s.decode("ascii") if len(s) >= 4 and all(32 <= c < 127 for c in s) else ""


def _menu(prog, w):
    """{title: (index, min, max)} of the adjustment menu's table entries, each
    [title ptr32][help ptr32][index16][min16][0 16][max16][0 16]"""
    out = {}
    for i in range(len(w) - 10):
        if (w[i + 4] < 64 and w[i + 6] == 0 and w[i + 7] <= 0x7FFF and w[i + 5] <= w[i + 7] and w[i + 8] == 0
                and w[i + 2] | (w[i + 3] << 16) >= 0xFF800000):
            t = _string(prog, w[i] | (w[i + 1] << 16))
            if t in DIFF_TITLES:
                out.setdefault(t, set()).add((w[i + 4], w[i + 5], w[i + 7]))
    return {t: next(iter(v)) for t, v in out.items() if len(v) == 1}


def _index_sites(w):
    """[(word index of a CALLA, its target, the A0 index set right before it)]:
    the calls that load an index (MOVI k,A0 or MOVK k,A0) and call"""
    out = []
    for i in range(2, len(w) - 2):
        if w[i] != CALLA:
            continue
        if w[i - 2] == MOVI_A0 and w[i - 1] < 64:
            k = w[i - 1]
        elif (w[i - 1] & 0xFC1F) == 0x1800:         # MOVK k,A0 (k = 0 is 32)
            k = (w[i - 1] >> 5) & 31 or 32
        else:
            continue
        out.append((i, w[i + 1] | (w[i + 2] << 16), k))
    return out


# the adjustment reader (get_adj: A0 = the adjustment's index in, its value out in A0), by its code in
# the games' revisions: WWF and the Hangtimes push A1 and A7, work out the CMOS address, read the word
# and check the block (CALLR, CALLA, CALLR); Open Ice's has a table behind it as well
READERS = (
    (0xA22F, 0xA2EF, 0x0D3F, NO, 0x0D5F, NO, NO, 0x0D3F, NO, 0x97E7, 0x97E1, 0x4C00, 0x0960),
    (0x098F, 0x4100, 0xA20F, 0x0D3F, NO, 0x09AF, 0x0001, NO, 0x24A0, 0x0B20, NO, NO, 0x8600, NO, 0x0D3F, NO,
     0x0D5F, NO, NO, 0x4C00, 0x09AF, 0x0082, 0x0960),
)


def sites(prog):
    """(index, min, max, [word index of each CALLA]) of the difficulty
    adjustment in a program ROM (1 MB image), or None: the adjustment menu has
    no such entry or the reader is not found exactly once. The sites are the
    CALLAs of the reader that follow a load of the difficulty's index into A0
    (none: the game never reads it, Rampage World Tour)."""
    n = len(prog) // 2
    w = struct.unpack("<%dH" % n, prog[:n * 2])
    menu = _menu(prog, w)
    if len(menu) != 1:
        return None
    idx, lo, hi = next(iter(menu.values()))
    readers = {ROM_BIT + 16 * i for i in range(n - 25) for pat in READERS if _match(w, i, pat)}
    if len(readers) != 1:
        return None
    reader = readers.pop()
    return idx, lo, hi, [i for i, t, k in _index_sites(w) if t == reader and k == idx]


def site_config(prog):
    """The MRA's configuration bytes 28-39 (bytes, 12): four sites of three
    bytes, the word index in the program ROM of the CALLA's first word, low
    byte first (all zero: none found, or more than the board takes)"""
    s = sites(prog)
    if not s or not s[3] or len(s[3]) > MAX_SITES:
        return bytes(MAX_SITES * SITE_BYTES)
    b = bytearray()
    for wi in s[3]:
        b += bytes([wi & 0xFF, (wi >> 8) & 0xFF, wi >> 16])
    return bytes(b.ljust(MAX_SITES * SITE_BYTES, b"\0"))


# ----------------------------------------------------------------------------
# MAME (tools/lua/ai_level.lua)
# ----------------------------------------------------------------------------

LUA = os.path.join(HERE, "lua", "ai_level.lua")


def run(wtunit, romdir, sset, word, outfile, level, play="win", frames=14000, hit=0, hbmame=None):
    """One game in MAME: the lines of the harness's output file."""
    import tempfile
    kst, umk3 = SETS[sset]
    base = sset
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, AI_OUT=outfile, AI_WORD=f"{word:x}", AI_LEVEL=str(level), AI_PLAY=play,
                   AI_FRAMES=str(frames), AI_UMK3="1" if umk3 else "0", FM_KSTATE=f"{kst:x}", AI_HIT=str(hit))
        subprocess.run([wtunit, base, "-rompath", romdir, "-state_directory", tmp, "-nvram_directory", tmp,
                        "-cfg_directory", tmp, "-video", "none", "-sound", "none", "-nothrottle",
                        "-skip_gameinfo", "-autoboot_script", LUA], env=env, capture_output=True)
    return [l.split() for l in open(outfile)]


def check_set(wtunit, romdir, progdir, outdir, sset):
    """The lines of the report for a set; the first word is OK or FAIL."""
    prog = open(os.path.join(progdir, sset + ".bin"), "rb").read()
    word = scan(prog)
    if word is None:
        return [f"FAIL {sset}: no level word in the program"]
    out = lambda tag: os.path.join(outdir, f"{sset}_{tag}.txt")
    errs, notes = [], []

    def fights(lines):
        return [int(l[2]) for l in lines if l[0] == "fight"]

    own = fights(run(wtunit, romdir, sset, word, out("own"), -1))
    if len(own) < 4:
        errs.append(f"the game's own play reached {len(own)} fights")
    for tag, level, play in (("pin7", 7, "win"), ("pin4", 4, "lose")):
        f = fights(run(wtunit, romdir, sset, word, out(tag), level, play))
        notes.append(f"pin {level} {play}: {len(f)} fights")
        if len(f) < 4:
            errs.append(f"pin {level}: only {len(f)} fights")
        if any(x != level for x in f):
            errs.append(f"pin {level}: the fights are at {sorted(set(f))}")
    hits = {}
    for level in (0, 9):
        r = run(wtunit, romdir, sset, word, out(f"cpu{level}"), level, hit=1500, frames=4500)
        h = [l for l in r if l[0] == "hit"]
        if not h:
            errs.append(f"CPU at {level}: no result")
        else:
            hits[level] = (int(h[0][4]), int(h[0][5]))
    if len(hits) == 2:
        if hits[0] == hits[9]:
            errs.append(f"the CPU plays alike at 0 and 9 ({hits[0][0]} hits, {hits[0][1]} energy)")
        notes.append(f"CPU hits/energy at 0: {hits[0][0]}/{hits[0][1]}, at 9: {hits[9][0]}/{hits[9][1]}")
    head = f"{sset:8s} word {word:04X}  own {' '.join(map(str, own[:10]))}  " + "; ".join(notes)
    return [("FAIL " if errs else "OK   ") + head] + ["     " + e for e in errs]


def mame(args):
    from concurrent.futures import ThreadPoolExecutor
    wtunit, romdir, progdir, outdir = args[:4]
    opt = dict(zip(args[4::2], args[5::2]))
    sets = opt["--sets"].split(",") if "--sets" in opt else list(SETS)
    jobs = int(opt.get("--jobs", "2"))
    os.makedirs(outdir, exist_ok=True)
    bad = 0
    with ThreadPoolExecutor(jobs) as ex:
        futs = [(s, ex.submit(check_set, wtunit, romdir, progdir, outdir, s)) for s in sets]
        for s, fu in futs:
            lines = fu.result()
            print("\n".join(lines), flush=True)
            bad += lines[0].startswith("FAIL")
    print("ai_level: %d sets, %d failed" % (len(sets), bad))
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    if a[:1] == ["--mame"] and len(a) >= 5:
        sys.exit(mame(a[1:]))
    if a[:1] == ["--sites"] and len(a) >= 2:
        rc = 0
        for p in a[1:]:
            r = sites(open(p, "rb").read()[:0x100000])
            print(f"{os.path.basename(p)}: " + (
                f"adjustment {r[0]} ({r[1]} to {r[2]}), " + (", ".join(f"{ROM_BIT + 16 * i:08X}" for i in r[3]) or "no sites")
                if r else "no difficulty adjustment found"))
            rc |= r is None
        sys.exit(rc)
    if not a or a[0].startswith("-"):
        print("usage: ai_level.py PROGRAM.BIN [...]\n       ai_level.py --sites PROGRAM.BIN [...]\n       ai_level.py --mame WTUNIT ROMDIR PROGDIR OUTDIR [--sets a,b] [--jobs N]", file=sys.stderr)
        sys.exit(2)
    rc = 0
    for p in a:
        word = scan(open(p, "rb").read())
        print(f"{os.path.basename(p)}: " + (f"level word {word:04X} (bit address {RAM_BIT + word * 16:08X})" if word is not None
                                              else "no level word"))
        rc |= word is None
    sys.exit(rc)


if __name__ == "__main__":
    main()
