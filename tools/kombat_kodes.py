#!/usr/bin/env python3
# ============================================================================
#  kombat_kodes.py - Kombat Kodes in the MK3 / UMK3 program ROMs
#
#  The core's Kombat Kode player (rtl/wunit_kodes.sv) needs one value from
#  each set: the main RAM word of the game's state variable, which it
#  watches for the VS screen (state 9) and the Ultimate Kombat Kode screen
#  (13h). mra_gen.py writes it to the MRA's config bytes 12-13. It is found
#  by the game's own state setter, which leaves attract mode (1) alone:
#      MOVE @state,A1,0 ; CMPI 1h,A1 ; JREQ +n ; MOVE A0,@state,0
#  (exactly one match in every revision: 0x1060960, MK3 1.0 and p4.0
#  0x10601E0).
#
#  The kodes themselves are fixed in the core. This script checks them:
#    - the OSD pages (Arcade-Midway-Wolf-Unit.sv: "Kombat Kodes" (P3, opened
#      from the Extras page, P8) links to "Fight and Messages" (P4: the Fight kodes, then the Round 1
#      Winner Battles and the Messages, each under a text line), "Kombat Zone"
#      (P6) and, on UMK3 Plus, "Plus VS Kodes" (P7: its 16 VS kodes, a button
#      each), lists the Ultimate Kombat Kodes itself under a heading, and
#      has Clear Kombat Kode (R[92]: one more trigger, which the top level
#      takes to the player's clr input, for MK3 / UMK3 sets only); each kode is
#      on its page (kode_page()), on status bits KODE_BITS, in order) and
#      the player's table (rtl/wunit_kodes.sv) list the same digits in the
#      same order, the UMK3-only lines (H6) are the ones MK3 lacks and the
#      MK3-only line (h6, its Smoke kode) the one UMK3 lacks. UMK3 Plus has
#      three Ultimate Kombat Kodes of its own in the same three slots (its
#      tables are at the same ROM addresses as UMK3's): their lines (h4H6)
#      share the stock lines' status bits, which carry H4 (hidden on Plus),
#      and the player picks the digits with its `plus` input. Plus also has
#      15 VS screen kodes of its own: the OSD has them on the Plus VS Kodes
#      page (P7), one trigger each, then 444-444, on the bits PLUS_BITS (the
#      player's kodes 51-66; rtl/wunit_kodesel.sv turns them into numbers, on a
#      Plus set only, as most are DIP options or the Scorpion fix on the other
#      sets). Their order is the ROM table's from its 49th entry on, then
#      UMK3's second Randper Kombat kode, 444-444, which on Plus is the
#      original one (Plus's 460-460 adds Noob Saibot and Rain)
#    - the game's original VS screen kodes are all still there: a set's table
#      starts with the same entries in the same order as the stock game's
#      (MK3's 20 in all four revisions, UMK3's 48 in every UMK3 revision,
#      the TAG hack and UMK3 Plus), because the game runs the handler at the
#      entry's position. UMK3 Plus's table goes on with the 15 enterable
#      kodes of its own, in the OSD's order, then 00CCCC (JUST FOR TONY:
#      digits the icons do not have, so it cannot be entered)
#    - every VS screen kode the core offers for the game is in the game's
#      kode table, found by its lookup loop:
#          MOVI table,A0 ; MOVE *A0+,A1,1 ; JREQ ; CMP A1,A5
#      (six BCD digits a long; MK3 pairs each with a handler, UMK3 indexes
#      a jump table by position). The game takes the first match: MK3
#      lists 688422 twice, so its FAST UPPERCUT RECOVERY entry is never
#      reached (UMK3 moved it to 788322)
#    - the Ultimate Kombat Kodes. UMK3 has three, their tables hidden: the
#      game over code pushes a key, then adds it to each table's address
#          MOVI key,A0 ; MOVE A0,-*A12,1 ; MOVI 13h,A0 (the screen's state)
#          ... MOVI x,A7 ; ADD A0,A7 ; CALLR compare
#      and the compare takes word i of a table as digit + i. MK3 (1.0 on,
#      p4.0 included) has one, Smoke's, in plain digits: the compare walks
#      the ten icons from the screen's process data
#          MOVI table,A5 ; MOVE A13,A6 ; ADDI 230h,A6
#
#  Usage:
#    kombat_kodes.py PROGRAM.BIN mk3|umk3 [--plus]
#                                           the image's kodes, state variable
#                                           and the check against the core
#                                           (--plus: UMK3 Plus's image)
#    kombat_kodes.py --core                 the OSD page against the table
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import os
import re
import struct
import sys

ROM_BIT = 0xFF800000            # 34010 bit address of the program ROM's byte 0
RAM_BIT = 0x01000000            # and of main RAM
RAM_WORDS = 0x40000             # 512 KB
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = os.path.join(REPO, "Arcade-Midway-Wolf-Unit.sv")
PLAYER = os.path.join(REPO, "rtl", "wunit_kodes.sv")
SELECT = os.path.join(REPO, "rtl", "wunit_kodesel.sv")
# status bits of the kodes, in order (57-63 went to the finishing moves,
# whose triggers are shorter there: their kodes moved to 103-109; Skunky's,
# the last of those, moved on to 11)
KODE_BITS = list(range(18, 57)) + list(range(103, 109)) + [11] + list(range(64, 68)) + [73]
# UMK3 Plus's VS kodes' triggers, in the player's order from PLUS_FIRST: the bits nothing else on
# Plus uses (15, Open Ice's Secret Code List's 110 is another game's; 119-126 are the DIP lines Plus
# does not have; 17 is stock UMK3's Scorpion fix, 73 MK3's Smoke kode)
PLUS_BITS = [15, 109, 110, 111, 112, 119, 120, 121, 122, 123, 124, 125, 126, 93, 17, 73]
CLEAR_BIT = 92                  # Clear Kombat Kode, R[92] (every MK3 / UMK3 set)
PLUS_FIRST = 51                 # the player's index of the first Plus VS kode
PLUS_ALIAS = ["444444"]         # the Plus VS list's entries after Plus's own: stock table entries


def kode_page(i):
    """The OSD page of kode i (the player's index): the Kombat Zone's 22-37 are
    on P6, Plus's VS kodes (51-66) on P7, the Ultimate Kombat Kodes' 47-50 on
    the Kombat Kodes page itself, P3, the rest (the fight kodes, the Round 1
    Winner Battles and the Messages) on the Fight page, P4."""
    return 6 if 22 <= i <= 37 else 7 if i >= PLUS_FIRST else 3 if i >= 47 else 4


# the stock games' VS screen kode tables (the entries the core's OSD lines
# have, in the ROM's order): every revision's table starts with them
STOCK_VS = {
    "mk3": "100100 020020 033000 000033 688422 460460 987666 707000 000707 642468 "
           "969141 033564 769342 282282 987123 688422 466466 985125 123926 205205".split(),
    "umk3": "100100 020020 033000 000033 688422 460460 987666 707000 000707 642468 "
            "969141 033564 769342 282282 987123 788322 466466 985125 123926 205205 "
            "044440 300300 444444 880088 079035 343343 880220 077022 123901 091190 "
            "600040 666333 820028 002003 666444 004700 330033 933933 050050 999999 "
            "010010 227227 022220 550550 717313 448844 122221 004400".split(),
}
PLUS_END = "00cccc"             # UMK3 Plus's last table entry: not a kode that can be typed


class NoMatch(Exception):
    pass


def _words(rom):
    return struct.unpack("<%dH" % (len(rom) // 2), rom[:len(rom) // 2 * 2])


def _off(bit):
    return (bit - ROM_BIT) // 8


def state_var(rom):
    """Main RAM word (0-0x3FFFF) of the game's state variable."""
    w = _words(rom)
    hits = set()
    for i in range(len(w) - 8):
        if (w[i] == 0x05A1 and w[i + 3] == 0x0B41 and w[i + 4] == 0xFFFE and (w[i + 5] >> 8) == 0xCA
                and w[i + 6] == 0x0580 and w[i + 7] == w[i + 1] and w[i + 8] == w[i + 2]):
            hits.add(w[i + 1] | (w[i + 2] << 16))
    if len(hits) != 1:
        raise NoMatch(f"state setter: {len(hits)} matches")
    bit = hits.pop()
    word = (bit - RAM_BIT) >> 4
    if bit & 15 or not 0 < word < 0x10000:
        raise NoMatch(f"state variable at {bit:#x}, not a main RAM word the config can give")
    return word


def vs_kodes(rom):
    """The VS screen kode table, in order, as 6-digit strings."""
    w = _words(rom)
    tabs = []
    for i in range(len(w) - 8):
        if w[i] == 0x09E0 and w[i + 3] == 0x9601 and (w[i + 4] >> 8) == 0xCA and w[i + 5] == 0x4825:
            tab = _off(w[i + 1] | (w[i + 2] << 16))
            # MK3 steps over the handler: ADDI 20h,A0 after the compare
            pair = (0x0B00, 0x0020) in ((w[i + 6], w[i + 7]), (w[i + 7], w[i + 8]))
            tabs.append((tab, 8 if pair else 4))
        # Build 97, UMK3 WaveNet (HBMAME umk3wn): two tables, the stock one
        # and, when a word of its own is 1, one with some kodes switched off
        # (FFxxxxxx, skipped by a JRN before the compare):
        #   MOVI tab,A0 / MOVE @x,A14,1 / CMPI 1h,A14 / JRNE l /
        #   MOVI tab2,A0 / l: MOVE *A0+,A1,1 / JREQ / JRN / CMP A1,A5
        # The stock table is the one the game reads unless it is switched.
        if (w[i] == 0x09E0 and w[i + 3] == 0x07AE and w[i + 6] == 0x0B4E and w[i + 7] == 0xFFFE
                and (w[i + 8] >> 8) == 0xCB and w[i + 9] == 0x09E0 and w[i + 12] == 0x9601
                and (w[i + 13] >> 8) == 0xCA and (w[i + 14] >> 8) == 0xCE and w[i + 15] == 0x4825):
            tabs.append((_off(w[i + 1] | (w[i + 2] << 16)), 4))
    if len(tabs) != 1:
        raise NoMatch(f"kode lookup: {len(tabs)} matches")
    o, stride = tabs[0]
    out = []
    while struct.unpack_from("<I", rom, o)[0] != 0:
        out.append("%06x" % struct.unpack_from("<I", rom, o)[0])
        o += stride
    return out


def ukk_kodes(rom, family="umk3"):
    """The Ultimate Kombat Kodes, as 10-digit strings."""
    w = _words(rom)
    out = []
    if family == "mk3":
        for i in range(len(w) - 5):
            if w[i] == 0x09E5 and w[i + 3] == 0x4DA6 and w[i + 4] == 0x0B06 and w[i + 5] == 0x0230:
                d = struct.unpack_from("<10H", rom, _off(w[i + 1] | (w[i + 2] << 16)))
                if any(x > 9 for x in d):
                    raise NoMatch("Ultimate Kombat Kode table")
                out.append("".join(map(str, d)))
        return out
    for i in range(len(w) - 6):
        if w[i] == 0x09E0 and w[i + 3] == 0xA20C and w[i + 4] == 0x09C0 and w[i + 5] == 0x0013:
            key = w[i + 1] | (w[i + 2] << 16)
            for j in range(i, min(i + 0x800, len(w) - 4)):
                if w[j] == 0x09E7 and w[j + 3] == 0x4007 and w[j + 4] == 0x0D3F:
                    o = _off(((w[j + 1] | (w[j + 2] << 16)) + key) & 0xFFFFFFFF)
                    t = struct.unpack_from("<10H", rom, o)
                    d = [(t[k] - k) & 0xFFFF for k in range(10)]
                    if any(x > 9 for x in d):
                        raise NoMatch("Ultimate Kombat Kode table")
                    out.append("".join(map(str, d)))
    return out


def _bits_of(line):
    """The status bits an OSD line sets or reads: [(kind, lo, hi)] for O / R / T."""
    p = line
    while len(p) >= 2:
        if p[0] in "hHdD" and p[1] in "0123456789ABCDEFGHIJKLMNOPQRSTUV":
            p = p[2:]
        elif p[0] == "P" and p[1].isdigit() and len(p) > 2 and p[2] != ",":
            p = p[2:]
        else:
            break
    ch = "0123456789ABCDEFGHIJKLMNOPQRSTUV"
    m = re.match(r"([ORTort])\[(\d+)(?::(\d+))?\]", p)
    if m:
        hi = int(m.group(2))
        return (m.group(1).upper(), int(m.group(3) or hi), hi)
    m = re.match(r"([ORTort])([0-9A-V])([0-9A-V])?", p)
    if m:
        off = 32 if m.group(1) in "ort" else 0
        lo = ch.index(m.group(2)) + off
        hi = ch.index(m.group(3)) + off if (m.group(3) and m.group(1) in "Oo") else lo
        return (m.group(1).upper(), lo, hi)
    return None


def osd_bit_users(top):
    """{status bit: [OSD lines (text)]} over every O / R / T line of CONF_STR."""
    body = re.search(r"localparam\s+CONF_STR\s*=\s*\{(.*?)\n\};", top, re.S).group(1)
    users = {}
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', body):
        b = _bits_of(m.group(1))
        if b:
            for bit in range(b[1], b[2] + 1):
                users.setdefault(bit, []).append(m.group(1))
    return users


def core_kodes(plus=False, te=False):
    """The core's kodes: [(index, only, label, digits)] from the OSD page
    (only: "umk3" for an H6 line, "mk3" for an h6 line, else None), checked
    against the player's table. UMK3 Plus's own Ultimate Kombat Kodes are
    separate lines on the stock lines' status bits (h4: shown on Plus only,
    H4: not on Plus): with plus=True those are returned in place of the
    stock lines (only: "plus"; the stock lines come back as "umk3"), then
    Plus's 16 VS kodes (15 of its own and 444-444), indices 51-66 (only: "plus").
    Build 98: UMK3 Tournament Edition 2.0.042's six kodes are lines of their
    own on the stock lines' bits too (h5: shown with the MRA's TE flag, the
    stock line H5); with te=True their digits are returned in place of the
    stock ones."""
    top = open(TOP, encoding="utf-8").read()
    osd, bits = [], []
    posd, tosd = {}, {}
    # a trigger is R[n], or Rx / rx (MiSTer's one-character form: x is
    # 0-9 A-V, bit x or 32 + x)
    page_of = {}                              # the OSD page of each line, by the label
    for m in re.finditer(r'"((?:[Hh][0-9A-V])*)P([3-6])(R\[\d+\]|[Rr][0-9A-V]), ?([^;]*?) (\d{3}-\d{3}|\d{5}-\d{5});"', top):
        pre_, page, t, label, dig = m.groups()
        bit = (int(t[2:-1]) if t[1] == "[" else
               "0123456789ABCDEFGHIJKLMNOPQRSTUV".index(t[1]) + (32 if t[0] == "r" else 0))
        pre = re.findall(r"[Hh][0-9A-V]", pre_)
        page_of[(bit, "h4" in pre, label)] = int(page)
        if "h4" in pre:                       # shown on UMK3 Plus only
            posd[bit] = (label, dig.replace("-", ""))
            continue
        if "h5" in pre:                       # shown on UMK3 Tournament Edition only
            tosd[bit] = (label, dig.replace("-", ""), int(page))
            continue
        bits.append(bit)
        only = "umk3" if "H6" in pre else "mk3" if "h6" in pre else None
        osd.append((len(osd), only, label, dig.replace("-", "")))
    table, ptable, ttable = {}, {}, {}
    for m in re.finditer(r"7'd(\d+):\s+kode = (?:is_(plus|te) \? )?(vs|ukk)\((?:24|40)'h([0-9_]+)\)(?: : (?:vs|ukk)\((?:24|40)'h([0-9_]+)\)| : 41'd0)?;",
                         open(PLAYER, encoding="utf-8").read()):
        n, first = int(m.group(1)), m.group(4).replace("_", "")
        if m.group(2) == "plus":
            if m.group(5):                    # Plus's digits | the stock game's
                ptable[n], table[n] = first, m.group(5).replace("_", "")
            else:                             # Plus only
                ptable[n] = first
        elif m.group(2) == "te":              # Tournament Edition's digits | the stock game's
            ttable[n], table[n] = first, m.group(5).replace("_", "")
        else:
            table[n] = first
    err = []
    if bits != KODE_BITS[:len(bits)]:
        err.append("OSD kode lines are not on status bits %s in order" % KODE_BITS)
    for idx, _, label, digits in osd:
        if table.get(idx) != digits:
            err.append(f"{label}: OSD {digits}, player table {table.get(idx)}")
    if sorted(n for n in table) != list(range(len(osd))):
        err.append(f"player table has kodes {sorted(table)}, the OSD {len(osd)}")
    # the pages: the Kombat Kodes page (P3) links to the Fight and Messages
    # page (P4), the Kombat Zone (P6) and, on Plus, the Plus VS Kodes (P7); the
    # Ultimate Kombat Kodes are on P3 itself under their heading (Build 113:
    # HF, hidden on the hacks whose game never shows their screen); each kode
    # is on its own page
    for link in ('"H0H2P8P3,Kombat Kodes;"', '"P3P4,Fight and Messages;"', '"H6P3P6,Kombat Zone;"',
                 '"h4H6P3P7,Plus VS Kodes;"', '"HFP3-,Ultimate Kombat Kodes;"'):
        if top.count(link) != 1:
            err.append(f"the Kombat Kodes page has no {link} line")
    for i, (_, _, label, _) in enumerate(osd):
        pg = page_of.get((bits[i], False, label))
        if pg != kode_page(i):
            err.append(f"{label}: OSD page P{pg}, not P{kode_page(i)}")
    # Plus's own lines: each on a stock line's status bit, with the digits the
    # player picks for Plus there
    pidx = {}
    for bit, (label, digits) in posd.items():
        if bit not in KODE_BITS or KODE_BITS.index(bit) >= len(osd):
            err.append(f"{label}: Plus line on status bit {bit}, which is no kode's")
            continue
        i = KODE_BITS.index(bit)
        pidx[i] = (label, digits)
        if page_of.get((bit, True, label)) != kode_page(i):
            err.append(f"{label}: OSD page P{page_of.get((bit, True, label))}, not P{kode_page(i)}")
        if ptable.get(i) != digits:
            err.append(f"{label}: OSD {digits}, player table (Plus) {ptable.get(i)}")
    # Build 98: Tournament Edition's lines, each on a stock line's bit (that
    # line H5) and page, with the digits the player enters for it there
    for bit, (label, digits, page) in tosd.items():
        if bit not in bits:
            err.append(f"{label}: TE line on status bit {bit}, which is no stock kode's")
            continue
        i = bits.index(bit)
        if osd[i][2] != label or page != kode_page(i):
            err.append(f"{label}: TE line is not next to its stock line ({osd[i][2]}, P{kode_page(i)})")
        if ttable.get(i) != digits:
            err.append(f"{label}: OSD {digits}, player table (TE) {ttable.get(i)}")
    if set(ttable) != {bits.index(b) for b in tosd if b in bits}:
        err.append(f"the player has TE kodes {sorted(ttable)}, the OSD lines {sorted(bits.index(b) for b in tosd if b in bits)}")
    if te:
        osd = [(i, o, lab, ttable.get(i, d)) for i, o, lab, d in osd]

    # Plus's VS kodes: one trigger each on the Plus VS Kodes page (P7), in the
    # player's order, on the bits PLUS_BITS
    vsl = re.findall(r'"h4H6P7R\[(\d+)\],([^;]*?) (\d{3}-\d{3});"', top)
    if len(re.findall(r'"[^"]*P7R\[', top)) != len(vsl):
        err.append("a Plus VS Kodes line is not h4H6P7R[bit],Label ddd-ddd")
    if [int(x[0]) for x in vsl] != PLUS_BITS:
        err.append(f"the Plus VS Kodes lines are on bits {[int(x[0]) for x in vsl]}, not {PLUS_BITS}")
    pick = [(lab, dig.replace("-", "")) for _, lab, dig in vsl]
    for i, (label, digits) in enumerate(pick):
        if ptable.get(PLUS_FIRST + i) != digits:
            err.append(f"{label}: OSD {digits}, player table (Plus) {ptable.get(PLUS_FIRST + i)}")
    want = set(pidx) | set(range(PLUS_FIRST, PLUS_FIRST + len(pick)))
    if set(ptable) != want:
        err.append(f"the player has Plus kodes {sorted(ptable)}, the OSD {sorted(want)}")
    # the status bits are shared only as designed: a kode's trigger is one
    # line (a Plus UKK line shares its stock line's); Plus's VS kodes' bits
    # are shared with lines Plus does not show (DIP options, the Scorpion fix,
    # MK3's Smoke kode, Open Ice's Secret Code List), which carry a hide
    # prefix for it (H4: not on Plus, h2: not an MK set, h6: MK3 only), and
    # with nothing else
    users = {b: [u for u in v if "P7R[" not in u] for b, v in osd_bit_users(top).items()}
    allusers = osd_bit_users(top)
    def pre_of(u):
        return re.findall(r"[Hh][0-9A-V]", re.match(r"((?:[Hh][0-9A-V])*)", u).group(1))
    for bit in KODE_BITS:
        mine = [u for u in users.get(bit, []) if "Secret Code List" not in u]
        n = len(mine)
        if bit in tosd:
            # Build 98: a TE kode's bit has its stock line (H5) and the TE line (h5)
            if n != 2 or sorted("H5" in pre_of(u) for u in mine) != [False, True] \
                    or sorted("h5" in pre_of(u) for u in mine) != [False, True]:
                err.append(f"status bit {bit} has OSD lines {mine}, not a stock line (H5) and a TE line (h5)")
            continue
        if n != (2 if 65 <= bit <= 67 else 1):
            err.append(f"status bit {bit} has {n} OSD lines: {users.get(bit)}")
    for bit in PLUS_BITS:
        mine = [u for u in allusers.get(bit, []) if "P7R[" in u]
        if len(mine) != 1:
            err.append(f"status bit {bit} has {len(mine)} Plus VS Kodes lines")
        for u in users.get(bit, []):
            pre = re.findall(r"[Hh][0-9A-V]", re.match(r"((?:[Hh][0-9A-V])*)", u).group(1))
            if not {"H4", "h2", "h6"} & set(pre):
                err.append(f"status bit {bit}: line {u!r} is not hidden on Plus")
    for bit in set(PLUS_BITS) - {15, 109, 110, 111, 112, 93, 73, 17} - set(range(119, 127)):
        err.append(f"status bit {bit} is not one the design expected")
    # Clear Kombat Kode: one line on the Kombat Kodes page, on a bit no other
    # MK3 / UMK3 line has (the Hangtimes' Secret Code List uses 92 on its own)
    u = [x for x in users.get(CLEAR_BIT, []) if "Secret Code List" not in x]
    if u != ['P3R[%d],Clear Kombat Kode;' % CLEAR_BIT]:
        err.append(f"status bit {CLEAR_BIT} has OSD lines {u}, not the Kombat Kodes page's Clear Kombat Kode")
    if not re.search(r"kode_clr\s*<=\s*status\[%d\]\s*&\s*~kode_clr_d" % CLEAR_BIT, top) or \
       not re.search(r"kode_clr_d\s*<=\s*status\[%d\]" % CLEAR_BIT, top):
        err.append(f"kode_clr is not the rising edge of status[{CLEAR_BIT}]")
    if not re.search(r"\.clr\s*\(kode_clr & is_mk\)", top):
        err.append("the kode player's clr input is not kode_clr & is_mk")
    # the selector (rtl/wunit_kodesel.sv) wires the bits to the player's numbers: the
    # kodes' triggers in KODE_BITS order, status 73 only off Plus, then Plus's VS
    # kodes in PLUS_BITS order, on a Plus set only
    sel = open(SELECT, encoding="utf-8").read()

    def wired_bits(name, width):
        m = re.search(r"wire\s+\[(\d+):0\]\s+%s\s*=\s*\{([^}]*)\}([^;]*);" % name, sel)
        if not m or int(m.group(1)) != width - 1:
            err.append(f"no {width}-bit {name} wire in wunit_kodesel.sv")
            return None, ""
        out = []
        for item in reversed(re.findall(r"status\[(\d+)(?::(\d+))?\]", m.group(2))):
            hi, lo = int(item[0]), int(item[1] or item[0])
            out += range(lo, hi + 1)
        return out, m.group(2) + m.group(3)
    wired, text = wired_bits("stock", len(KODE_BITS))
    if wired is not None and wired != KODE_BITS:
        err.append(f"wunit_kodesel's stock kodes are on status bits {wired}, not {KODE_BITS}")
    if "status[73] & ~plus" not in text:
        err.append("wunit_kodesel: status 73 counts as Smoke's kode on a Plus set")
    wired, text = wired_bits("vs", len(PLUS_BITS))
    if wired is not None and wired != PLUS_BITS:
        err.append(f"wunit_kodesel's Plus VS kodes are on status bits {wired}, not {PLUS_BITS}")
    if "{16{plus}}" not in text:
        err.append("wunit_kodesel: Plus's VS kodes count on sets other than Plus")
    if not re.search(r"wire\s+\[66:0\]\s+bits\s*=\s*\{vs,\s*stock\}", sel):
        err.append("wunit_kodesel: bits is not {vs, stock}")
    if not re.search(r"wunit_kodesel\s+\w+\s*\(\s*\.clk\s*\(clk_sys\),\s*\.status\s*\(status\),\s*\.plus\s*\(cfg_plus\),"
                     r"\s*\.sel\s*\(kode_sel\),\s*\.idx\s*\(kode_idx\)", top):
        err.append("the top level's wunit_kodesel is not wired status / cfg_plus / kode_sel / kode_idx")
    # (Build 102: and not on a set the core has no extras for yet, ~cfg_noext)
    if not re.search(r"\.sel\s*\(kode_sel & is_mk(?: & ~cfg_noext)?\)", top) or not re.search(r"\.sel_idx\s*\(kode_idx\)", top):
        err.append("the kode player's sel / sel_idx are not kode_sel & is_mk (& ~cfg_noext) / kode_idx")
    # the dead settings an older build saved on those bits are cleared once when a Plus
    # set loads, the DIP word has MAME's defaults there, and nothing else reads bit 17 (Build 112)
    m = re.search(r"PLUS_VS_MASK\s*=\s*([^;]*);", top)
    if not m:
        err.append("no PLUS_VS_MASK")
    else:
        expr = re.sub(r"128'd(\d+)", r"\1", re.sub(r"128'h([0-9A-Fa-f]+)", r"0x\1", " ".join(m.group(1).split())))
        if not re.fullmatch(r"[0-9xA-Fa-f<|() ]+", expr):
            err.append(f"PLUS_VS_MASK is not an OR of shifts: {expr}")
            expr = "0"
        mask = eval(expr)
        if [b for b in range(128) if mask >> b & 1] != sorted(PLUS_BITS):
            err.append(f"PLUS_VS_MASK is bits {[b for b in range(128) if mask >> b & 1]}, not {sorted(PLUS_BITS)}")
    if not re.search(r"\.status_in\s*\(status & ~PLUS_VS_MASK\)", top) or not re.search(r"\.status_set\s*\(plus_clr\)", top):
        err.append("hps_io's status_in / status_set are not status & ~PLUS_VS_MASK / plus_clr")
    if not re.search(r"plus_clr\s*<=\s*cfg_plus\s*&\s*~cfg_plus_d", top) or not re.search(r"cfg_plus_d\s*<=\s*cfg_plus;", top):
        err.append("plus_clr is not the rising edge of cfg_plus")
    for want in ("mk_cnt  = ~cfg_plus & status[119]", "mk_cn   = cfg_plus ? 5'd31 : mk_coin", "mk_src  = ~cfg_plus & status[125]",
                 "mk_bill = ~cfg_plus & status[126]"):
        if want not in top:
            err.append(f"the DIP word is missing {want!r}")
    # Build 112: the Spear Voice Fix has no option any more (it was bit 17,
    # st_alt = status[17] & ~cfg_plus); nothing but the Plus VS kodes reads
    # the bit, and they read it through PLUS_VS_MASK and the kode select
    if "status[17]" in top or re.search(r"\bst_alt\b", top) or "O[17]" in top:
        err.append("status bit 17 is read outside the Plus VS kodes")
    if err:
        raise NoMatch("; ".join(err))
    if plus:
        return ([(i, "plus", pidx[i][0], pidx[i][1]) if i in pidx else (i, o, l, d) for i, o, l, d in osd] +
                [(PLUS_FIRST + i, "plus", l, d) for i, (l, d) in enumerate(pick)])
    return osd


def te_stock():
    """UMK3's VS kode table as UMK3 Tournament Edition 2.0.042 has it (Build
    98): the six kodes it moved (the core's TE lines) at their new numbers,
    in the same entries"""
    stock = list(STOCK_VS["umk3"])
    std = {i: d for i, _, _, d in core_kodes()}
    for i, _, _, d in core_kodes(te=True):
        if d != std[i]:
            stock[stock.index(std[i])] = d
    return stock


def te_kodes(rom):
    """True when the program's VS kode table is Tournament Edition's (the
    MRA's config byte 15 bit 5: the core enters those six kodes' numbers and
    shows their lines)"""
    try:
        return vs_kodes(rom) == te_stock()
    except NoMatch:
        return False


def check(family, rom, plus=False, te=None):
    """Problems with the core's kodes on this program image ([] when none).
    plus: the image is UMK3 Plus's (family umk3), which shows its own
    Ultimate Kombat Kodes in place of UMK3's. te: UMK3 Tournament Edition's
    six kode numbers (None: as the table says)."""
    err = []
    if te is None:
        te = family == "umk3" and te_kodes(rom)
    try:
        kodes = core_kodes(plus, te)
    except NoMatch as e:
        return [str(e)]
    try:
        table = vs_kodes(rom)
    except NoMatch as e:
        return [str(e)]
    ukk = []
    try:
        ukk = ukk_kodes(rom, family)
    except NoMatch as e:
        err.append(str(e))
    # the original kodes are all still there, where the game's jump table
    # expects them
    stock = te_stock() if te else STOCK_VS.get(family, [])
    if table[:len(stock)] != stock:
        err.append(f"the original {family} VS screen kodes are not the table's first {len(stock)} entries")
    extra = table[len(stock):]
    pick = [d for i, o, _, d in kodes if i >= PLUS_FIRST]
    own = [d for d in pick if d not in PLUS_ALIAS]
    if plus:
        if pick[len(own):] != PLUS_ALIAS or any(d not in stock for d in PLUS_ALIAS):
            err.append(f"the Plus VS list's last entries are {pick[len(own):]}, not {PLUS_ALIAS} (stock kodes)")
        if extra != own + [PLUS_END]:
            err.append(f"the Plus table's entries after the stock {len(stock)} are {extra}, "
                       f"the OSD's Plus VS list {own} (+ {PLUS_END})")
    elif extra:
        err.append(f"{len(extra)} VS screen kodes after the stock {len(stock)}: {extra}")
    for _, only, label, digits in kodes:
        if only == "plus":
            if len(digits) == 6:
                if digits not in table:
                    err.append(f"{label}: not in the kode table")
                elif digits not in PLUS_ALIAS and table.index(digits) < len(stock):
                    err.append(f"{label}: a stock kode, not one of Plus's own")
            elif digits not in ukk:
                err.append(f"{label}: not an Ultimate Kombat Kode")
            continue
        if only and only != family:
            if digits in table or digits in ukk:
                err.append(f"{label}: in the {family} tables but hidden for it")
            continue
        if len(digits) == 6 and digits not in table:
            err.append(f"{label}: not in the kode table")
        if len(digits) == 10 and digits not in ukk:
            err.append(f"{label}: not an Ultimate Kombat Kode")
    return err


def config(family, rom, plus=False):
    """Config bytes 12-13 for a set: the state variable's main RAM word, or
    0 when the family has no kodes or the ROM does not match."""
    if family not in ("mk3", "umk3"):
        return 0
    try:
        word = state_var(rom)
    except NoMatch as e:
        print(f"kombat_kodes: {family}: {e}, no kodes", file=sys.stderr)
        return 0
    for e in check(family, rom, plus):
        print(f"kombat_kodes: {family}{' (Plus)' if plus else ''}: {e}", file=sys.stderr)
    return word


def main():
    if sys.argv[1:] == ["--core"]:
        for idx, only, label, digits in core_kodes():
            print(f"{idx:3d} bit {KODE_BITS[idx]:3d} {(only or '').upper():4s} {digits:10s} {label}")
        for idx, only, label, digits in core_kodes(True):
            if only == "plus":
                where = f"bit {KODE_BITS[idx]:3d}" if idx < PLUS_FIRST else f"bit {PLUS_BITS[idx - PLUS_FIRST]:3d}"
                print(f"{idx:3d} {where} {'PLUS':4s} {digits:10s} {label}")
        std = {i: d for i, _, _, d in core_kodes()}
        for idx, only, label, digits in core_kodes(te=True):
            if digits != std[idx]:
                print(f"{idx:3d} bit {KODE_BITS[idx]:3d} {'TE':4s} {digits:10s} {label}")
        return
    plus = "--plus" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--plus"]
    path, family = args[0], args[1]
    rom = open(path, "rb").read()
    if family == "umk3" and te_kodes(rom):
        print("UMK3 Tournament Edition's kode numbers (Build 98: the MRA's byte 15 bit 5)")
    print(f"state variable: main RAM word {state_var(rom):#x} "
          f"(bit address {RAM_BIT + (state_var(rom) << 4):#x})")
    table = vs_kodes(rom)
    print(f"{len(table)} VS screen kodes: " + " ".join(table))
    print("Ultimate Kombat Kodes: " + (" ".join(ukk_kodes(rom, family)) or "none"))
    err = check(family, rom, plus)
    print("core kodes: " + ("OK" if not err else "; ".join(err)))
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
