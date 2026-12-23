#!/usr/bin/env python3
# ============================================================================
#  cut_content.py - program ROM patches: content a game left unreachable, and
#  a sound priority the game got wrong
#
#  The MRA of a set with patches loads a second copy of the program ROM after
#  the graphics, with these patches applied to it (MRA <patch> elements); the
#  core runs that copy instead of the original (an OSD option until Build
#  111; see "Hidden menus and cut content" in Arcade-Midway-Wolf-Unit.sv). The patches are found in the
#  ROM itself by pattern, so every revision gets the same result, and each
#  search must match exactly once or the set gets no patches.
#
#  Ultimate Mortal Kombat 3 (1.0, 1.1, 1.2): CHARACTER ENDINGS in the EJB menu
#
#    MK3's EJB menu (the developers' test menu, opened by a Block button
#    code in attract mode) has a CHARACTER ENDINGS item. UMK3's menu does
#    not, but the item's string, its handler and the whole submenu (Kano to
#    Smoke) are still in the ROM, unreferenced. The submenu's common routine
#    also lost the call that shows the ending's story: it clears the screen
#    twice in a row and goes straight to the cast roll. The patches:
#      1. a copy of the EJB menu table in free ROM space with CHARACTER
#         ENDINGS inserted after ENTER INITIALS, as in MK3, and lines 11
#         pixels apart instead of 12 so the 13 items fit on the screen
#      2. the MOVI that loads the menu table pointed at the copy
#      3. in the submenu's routine, the first of the two clears replaced by
#         a call of the game's own ending-story process (the one attract
#         mode uses, character in A0), the clear kept after it:
#           GETPC A7 / ADDI 60h,A7 / MOVE A7,-*A12,1 / JA story
#           CALLA clear / NOP
#         (11 words, the size of what they replace)
#
#  Ultimate Mortal Kombat 3 (1.0, 1.1, 1.2): SCORPION'S "GET OVER HERE!"
#
#    The game plays its sounds through five channels of its own (the table
#    at 10B9080h, 40h bytes a channel: priority, and 10h further the frames
#    left). A call is {priority << 8 | frames, DCS command}; it takes the
#    channel with the lowest priority, if its own is higher, and the DCS
#    command sent is the call's plus the channel number. Scorpion's spear
#    (two calls, "Get over here!" and "Come here!", both 5Fh / 6Fh frames
#    long) has priority 41h, the lowest in the game, and the blood of the hit
#    sends a dozen sounds of priority 50h in the next 18 frames: the second of
#    them takes the voice's channel, and the DCS, told the channel has a new
#    sound, stops the voice after 12 frames, "Get ov...". The program is the
#    same in the three revisions and the board does exactly this (MAME's
#    sound board plays what the game sends; with Blood off, the DIP switch,
#    there is no burst).
#    The patch gives the two calls priority 71h, above the blood and the
#    other sounds of the move, so the voice keeps its channel and plays out.
#    Nothing else changes: the same commands go to the sound board, the
#    blood sounds take the other channels.
#
#  Build 98, the HBMAME hacks: UMK3 Tournament Edition 2.0.042 already gives
#  the two voices priority 71h and UMK3 WaveNet 50h (neither is cut off in
#  HBMAME): no voice patch, and Tournament Edition's copy has the Character
#  Endings only. WaveNet's attract mode cannot take the EJB menu's code
#  (ejb_code()): no Character Endings, no copy.
#
#  Build 108, Mortal Kombat Trilogy (Arcade Backport, RC1, Hack): the voice
#  patch only (trilogy_patches(); Gm0rk: "lets add the scorpion human smoke
#  get over her here fix for mk trilogy"; the EJB menu stays out on that set,
#  as Build 104 left it). The hack keeps UMK3's sound code and channel table,
#  and the two calls, priority 41h, are in its program's top MB (the one the
#  copy replaces; tools/trilogy.py builds the copy). Its table of the
#  fighters' sound lists (top MB 6F066h, a long word per character number)
#  points Scorpion, Reptile, Ermac, Classic Sub-Zero, Human Smoke, Rain and
#  Chameleon (18-22, 26, 27) at that list; Noob Saibot's entry (23) points
#  at an identical copy of it in the lower MB, left as it is (with
#  Scorpion's spear input he plays other sounds and reads nothing of it).
#  In the hack in HBMAME (tools/lua/fight_sound.lua) the hit takes the
#  voice's channel 11 frames in for Scorpion and 7 for Human Smoke; with the
#  patch the channel keeps priority 71h and counts the voice's frames down
#  with nothing taking it (81 and 82 of its 111 frames played when the runs
#  end, the blood long over). Build 117: RC2 has the same calls, sound code
#  and table shape at other addresses; the same runs give the same result.
#
#  Usage (check a program image, 1 MB, 16-bit little endian):
#    cut_content.py umk3 PROGRAM.BIN
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import struct
import sys

ROM_BIT = 0xFF800000            # 34010 bit address of the program ROM's byte 0


def _bit(o):
    return ROM_BIT + o * 8


class NoMatch(Exception):
    pass


def _find_all(rom, pat):
    out = []
    i = rom.find(pat)
    while i >= 0:
        out.append(i)
        i = rom.find(pat, i + 1)
    return out


def _one(lst, what):
    if len(lst) != 1:
        raise NoMatch(f"{what}: {len(lst)} matches")
    return lst[0]


def ejb_code(rom):
    """True when the attract mode's check for the EJB menu's button code
    (Build 98) reads a table of 29 player numbers, 0 or 1: MOVI code,A10 /
    MOVI x,A11 / MOVE A1,A1 / SLL ... / MOVI 13h,A0 (MK3 and UMK3, every
    revision). UMK3 WaveNet (HBMAME umk3wn) points that MOVI at other data:
    the code cannot be entered and the menu does not open (MRA config byte
    15 bit 7; tools/mra_gen.py). False also when the check is not found."""
    wd = struct.unpack("<%dH" % (len(rom) // 2), rom[:len(rom) // 2 * 2])
    chk = [i for i in range(len(wd) - 9)
           if wd[i] == 0x09EA and wd[i + 3] == 0x09EB and wd[i + 6] == 0x5621
           and wd[i + 7] == 0x03E1 and wd[i + 8] == 0x09C0]
    if len(chk) != 1:
        return False
    i = chk[0]
    code = ((wd[i + 1] | (wd[i + 2] << 16)) - ROM_BIT) // 8
    return 0 <= code < len(rom) - 29 and all(x in (0, 1) for x in rom[code:code + 29])


def umk3_endings(rom):
    """Word patches {offset: value} restoring CHARACTER ENDINGS in UMK3's
    EJB menu. Raises NoMatch when the ROM does not look as expected."""
    W = lambda o: struct.unpack_from("<H", rom, o)[0]
    D = lambda o: struct.unpack_from("<I", rom, o)[0]
    ptr_refs = lambda o: _find_all(rom, struct.pack("<I", _bit(o)))

    # the EJB menu table: 3 pointers (title at +8), 10 layout words, then
    # entries of {string, handler, preview} ending with a 0 string
    title = _one(_find_all(rom, b"ULTIMATE EJB MENU\0"), "menu title")
    ini = _one(_find_all(rom, b"ENTER INITIALS\0"), "ENTER INITIALS")
    tabs = []
    for r in ptr_refs(title):
        t = r - 8
        if any(D(t + 0x20 + 12 * i) == _bit(ini) for i in range(16)):
            tabs.append(t)
    tab = _one(tabs, "EJB menu table")
    e = tab + 0x20
    entries = []
    while D(e) != 0:
        entries.append(e)
        e += 12
    end = e + 4
    ini_e = _one([x for x in entries if D(x) == _bit(ini)], "ENTER INITIALS entry")
    movi = _one([r for r in ptr_refs(tab) if W(r - 2) == 0x09E8], "MOVI table,A8")

    # the menu's button code (Build 98): without it the menu cannot be
    # opened, and there is nothing to add the item to
    if not ejb_code(rom):
        raise NoMatch("EJB code: its table is not there, the menu cannot be opened")

    # the cut item: its string, and its handler right after it (MOVI submenu,A8)
    s = _one(_find_all(rom, b"CHARACTER ENDINGS\0"), "CHARACTER ENDINGS")
    h = (s + 18 + 1) & ~1
    if W(h) != 0x09E8:
        raise NoMatch("CHARACTER ENDINGS handler")

    # the submenu's common routine: MMFM SP,A0 ; CALLA clear ; CALLA x ;
    # MOVI 8h,A0 ; CALLA sleep
    pats = [m for m in _find_all(rom, struct.pack("<HH", 0x09AF, 0x0001))
            if h < m < h + 0x800 and W(m + 4) == 0x0D5F and W(m + 10) == 0x0D5F
            and W(m + 16) == 0x09C0 and W(m + 18) == 8 and W(m + 20) == 0x0D5F]
    pat = _one(pats, "endings routine")
    clear = D(pat + 6)

    # the ending story process: MOVI text_table,A1 ; MOVE A1,*A13(250h),1
    story = _bit(_one([m - 6 for m in _find_all(rom, struct.pack("<HH", 0xB22D, 0x0250))
                       if W(m - 6) == 0x09E1], "ending story"))

    # free space for the table copy: the longest run of FF
    best, i = (0, 0), 0
    while i < len(rom):
        if rom[i] == 0xFF:
            j = i
            while j < len(rom) and rom[j] == 0xFF:
                j += 1
            if j - i > best[1]:
                best = (i, j - i)
            i = j
        else:
            i += 1
    new = (best[0] + 0x10) & ~0xF
    hdr = bytearray(rom[tab:tab + 0x20])
    if struct.unpack_from("<H", hdr, 0x12)[0] != 0x000C:
        raise NoMatch("menu line spacing")
    struct.pack_into("<H", hdr, 0x12, 0x000B)
    table = (bytes(hdr) + rom[tab + 0x20:ini_e + 12]
             + struct.pack("<III", _bit(s), _bit(h), 0) + rom[ini_e + 12:end])
    if new + len(table) > best[0] + best[1]:
        raise NoMatch("free space")

    p = {}
    for k in range(0, len(table), 2):
        p[new + k] = struct.unpack_from("<H", table, k)[0]
    for k, w in enumerate(struct.unpack("<HH", struct.pack("<I", _bit(new)))):
        p[movi + 2 * k] = w
    code = [0x0147, 0x0B07, 0x0060, 0xA2EC,
            0xC080, story & 0xFFFF, story >> 16,
            0x0D5F, clear & 0xFFFF, clear >> 16, 0x0300]
    for k, w in enumerate(code):
        p[pat + 4 + 2 * k] = w
    return {o: w for o, w in p.items() if W(o) != w}


BLOOD = 0x50                    # the priority of the hit's blood sounds


def umk3_scorpion_voice(rom):
    """Word patches {offset: value} for Scorpion's two spear voices (see the
    header): {} when the program already gives them a priority the blood
    cannot take (Build 98: the HBMAME hacks Tournament Edition 2.0.042, 71h,
    as this patch does, and WaveNet, 50h; a sound takes a channel only from
    a lower priority, and in HBMAME both voices play out). Raises NoMatch
    when the ROM does not look as expected."""
    # the calls {priority << 8 | frames, DCS command}: "Get over here!"
    # (5Fh frames, command 528Fh) and "Come here!" (6Fh, 5294h) one after the
    # other, the first pointed at by the game's move tables
    hits = [o for o in _find_all(rom, struct.pack("<H", 0x528F))
            if o % 2 == 0 and o >= 2 and rom[o - 2] == 0x5F
            and struct.unpack_from("<HH", rom, o + 2) == ((rom[o - 1] << 8) | 0x6F, 0x5294)]
    a = _one(hits, "voice calls") - 2
    b = a + 4
    if not _find_all(rom, struct.pack("<I", _bit(a))):
        raise NoMatch("voice calls: no table points at them")
    if rom[a + 1] >= BLOOD:
        return {}
    return {a: 0x715F, b: 0x716F}


def umk3_voice_priority(rom):
    """The spear voices' priority in this program (None: not found)."""
    try:
        hits = [o for o in _find_all(rom, struct.pack("<H", 0x528F))
                if o % 2 == 0 and o >= 2 and rom[o - 2] == 0x5F
                and struct.unpack_from("<HH", rom, o + 2) == ((rom[o - 1] << 8) | 0x6F, 0x5294)]
        return rom[_one(hits, "voice calls") - 1]
    except NoMatch:
        return None


def umk3_patches(rom):
    """All of UMK3's patches (EJB Character Endings, Scorpion's voice)."""
    p = umk3_endings(rom)
    p.update(umk3_scorpion_voice(rom))
    return p


def trilogy_patches(rom):
    """Mortal Kombat Trilogy (Build 108): the voice patch only, for its
    program's top MB (no EJB menu on that set). Raises NoMatch as
    umk3_scorpion_voice() does, and when the program already gives the
    voices a priority the blood cannot take (the set would need no copy)."""
    p = umk3_scorpion_voice(rom)
    if not p:
        raise NoMatch("voice calls: already above the blood")
    return p


def runs(words):
    """{offset: word} as a list of (offset, bytes), contiguous words merged."""
    out = []
    for o in sorted(words):
        b = struct.pack("<H", words[o])
        if out and out[-1][0] + len(out[-1][1]) == o:
            out[-1] = (out[-1][0], out[-1][1] + b)
        else:
            out.append((o, b))
    return out


# game family -> patch builder
BUILDERS = {"umk3": umk3_patches}


def patches(family, prog):
    """(offset, bytes) runs for this program image, [] when the family has
    none or the ROM does not match."""
    b = BUILDERS.get(family)
    if b is None:
        return []
    try:
        return runs(b(bytes(prog)))
    except NoMatch as e:
        print(f"cut_content: {family}: {e}, no patches", file=sys.stderr)
        return []


if __name__ == "__main__":
    fam, path = sys.argv[1], sys.argv[2]
    rs = patches(fam, open(path, "rb").read())
    for o, b in rs:
        print(f"{o:06x} {b.hex(' ')}")
    print(f"{sum(len(b) for _, b in rs) // 2} words in {len(rs)} runs")
