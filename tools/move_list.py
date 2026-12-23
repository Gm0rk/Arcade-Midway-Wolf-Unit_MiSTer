#!/usr/bin/env python3
# ============================================================================
#  move_list.py - the pages of the Move List window (MK3, UMK3) and the
#  Secret Code List window (NBA Hangtime, NBA Maximum Hangtime, 2 On 2 Open Ice
#  Challenge)
#
#  The OSD's "Move List" option (Off or On) has rtl/wunit_movelist.sv draw a
#  window over the game's logo (tools/movelist_logo.py) with a fighter's
#  moves: the special moves (tools/move_list.txt, from MAME's command.dat),
#  Shang Tsung's morphs, and the finishing moves by type
#  (finishing_moves.TYPE_ORDER), each with its input (the sequence the player
#  enters, finishing_moves.notation() of the core's program for the move) and
#  where to stand (tools/finishing_moves.py: the distances it measured). The
#  controllers' left and right step through the fighters (rtl/wunit_mlnav.sv).
#
#  One page per fighter and game: UMK3 (pages 0-22), MK3 rev 2.x (23-37),
#  MK3 rev 1.x / p4.0 (38-52), each in the OSD's order (alphabetical,
#  finishing_moves.OPT_ORDER), so fighter n (0-based) is page first + n.
#  UMK3 Plus has pages of its own, 67-91 (tools/move_list_plus.txt: its 25
#  fighters, Noob Saibot and Rain too, in alphabetical order; "+" marks a
#  move Plus added; Brutalities, the Mercy). The
#  Hangtimes' Secret Code List window (tools/hangtime_secrets.py: the secret
#  players and match-up codes the program ROMs hold, with who each player
#  is) has two pages per variant from 53 on (variant v: 51 + 2v the secret
#  players and match-up codes, 52 + 2v the hidden NBA players) and page 61,
#  shown when the MRA names no variant; Open Ice's (tools/openice_secrets.py)
#  pages 62-64 the secret players with who they are, 65 the Tonight's Game
#  codes, 66 the face-off codes. Long full names that do not fit two to a
#  row lose their first name to an initial. A page
#  is 30 rows of 56 characters; a row is a list of segments, runs of text in
#  one colour (the blanks between them are not stored). This writes four
#  ROM images for $readmemh:
#
#    rtl/wunit_movelist_row.hex   4096 x 12 bits, address {page, row}: the
#                                 row's first segment (0: empty row)
#    rtl/wunit_movelist_seg.hex   4096 x 29 bits, a segment: [13:0] its
#                                 first character in the text ROM, [19:14]
#                                 its length, [25:20] its column, [27:26]
#                                 its colour (0 white, 1 yellow, 2 cyan,
#                                 3 gray), [28] the row's last segment
#    rtl/wunit_movelist_text.hex  16384 x 7 bits: the character codes - 32
#                                 (segments with the same text share it)
#    rtl/wunit_movelist_font.hex  96 x 8 rows of 8 bits (bit x: column x,
#                                 the left one bit 0), characters 32-127
#
#  The font is the MiSTer OSD's (Main_MiSTer charrom.cpp, GPL-3.0), so the
#  window reads like the OSD.
#
#  Usage:
#    move_list.py --write          write the four ROM images
#    move_list.py --check          the ROM images against the sources
#    move_list.py --show [PAGE|all|LABEL]
#                                  print pages as text
#    move_list.py --plus-audit UMK3P.bin
#                                  Plus's inputs (move_list_plus.txt, taken
#                                  from the fan page) against the move
#                                  tables of its program image
#                                  (wunit_roms.py), fighter by fighter: the
#                                  moves the game's tables hold for the 23
#                                  fighters UMK3 has
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finishing_moves as fm  # noqa: E402
import hangtime_secrets as hs  # noqa: E402
import openice_secrets as oi  # noqa: E402

REPO = fm.REPO
TXT = os.path.join(REPO, "tools", "move_list.txt")
PLUS_TXT = os.path.join(REPO, "tools", "move_list_plus.txt")
TRILOGY_TXT = os.path.join(REPO, "tools", "move_list_trilogy.txt")
OUT = {k: os.path.join(REPO, "rtl", f"wunit_movelist_{k}.hex") for k in ("row", "seg", "text", "font")}

COLS, ROWS = 56, 30
LEFT, RIGHT = 1, 54                 # the columns text uses
PAGES = 128                         # row ROM pages (127 used)
HANGTIME_PAGE = 53                  # the Secret Code List window's first page (Hangtimes)
OPENICE_PAGE = 62                   # Open Ice's first
PLUS_PAGE = 67                      # UMK3 Plus's first (rtl: ml_page; 25 fighters)
PLUS_LOGO = 2                       # drawn over UMK3's logo
TRILOGY_PAGE = 92                   # Mortal Kombat Trilogy's first (Build 110; rtl: ml_page; 35 pages)
TRILOGY_LOGO = 6                    # drawn over its own title screen
SEG_SIZE = 4096                     # segment ROM entries
TEXT_SIZE = 16384                   # text ROM characters
WHITE, YELLOW, CYAN, GRAY = range(4)

# the games: (set in move_list.txt, the finishing moves table, family, logo, title)
GAMES = [
    ("umk3", 1, "umk3", 2, "Ultimate Mortal Kombat 3"),
    ("mk3", 1, "mk3", 1, "Mortal Kombat 3 rev 2"),
    ("mk3r10", 2, "mk3", 1, "Mortal Kombat 3 rev 1"),
]

FOOTER = [
    [("F", YELLOW), (" toward the opponent  ", GRAY), ("A+B", YELLOW), (" at once  ", GRAY),
     ("(air)", YELLOW), (" also in air", GRAY)],
    [("(X)", YELLOW), (" hold X through the moves after it   ", GRAY), (",", YELLOW), (" let go of it", GRAY)],
    [("LEFT / RIGHT", YELLOW), (" another fighter   ", GRAY), ("Move List Off to play", GRAY)],
]

# Main_MiSTer charrom.cpp, characters 32-127: 8 bytes each, byte i column i,
# bit b row b (the top row bit 0)
FONT = [
    "0000000000000000 00006F6F00000000 0503000005030000 147F7F147F140000",  #  !"#
    "48DC745C76240000 4C2A166854320000 20744A5E34605000 0000050300000000",  # $%&'
    "00001C3E63410000 41633E1C00000000 082A1C1C2A080000 08083E3E08080000",  # ()*+
    "0000A06000000000 0808080808080000 0000606000000000 6030180C06030000",  # ,-./
    "3E7F415D7F3E0000 00017F7F00000000 717949494F460000 414949497F360000",  # 0123
    "1C1E137F7F100000 4F4F494979310000 3E7F494979310000 0101797D07030000",  # 4567
    "367F49497F360000 464F49497F3E0000 00006C6C00000000 0000AC6C00000000",  # 89:;
    "081C366341000000 0014141414000000 004163361C080000 060751590F060000",  # <=>?
    "3E7F415D5F4E0000 7E7F09097F7E0000 7F7F49497F360000 3E7F414141410000",  # @ABC
    "7F7F41417F3E0000 3E7F494941410000 7E7F090901010000 3E7F41497B7B0000",  # DEFG
    "7F7F08087F7F0000 00007F7F00000000 606040407F3F0000 7F7F081C77630000",  # HIJK
    "3F7F404040400000 7F7F060C067F7F00 7F7F0C187F7F0000 7E7F41417F3F0000",  # LMNO
    "7F7F09090F060000 7E7F41F1FF3F0000 7F7F09097F760000 464F494979310000",  # PQRS
    "01017F7F01010000 3F7F40407F7F0000 1F3F60603F1F0000 7F7F3018307F7F00",  # TUVW
    "63771C1C77630000 070F78780F070000 6171594D47430000 00007F7F41410000",  # XYZ[
    "03060C1830600000 41417F7F00000000 080C0603060C0800 8080808080808000",  # \]^_
    "0000030500000000 387C44447C7C0000 3F7F44447C380000 387C444444440000",  # `abc
    "387C44447F3F0000 387C54545C580000 00087E7F09010000 98BCA4A4FC780000",  # defg
    "7F7F04047C780000 00007D7D00000000 8080FD7D00000000 7F7F10107C6C0000",  # hijk
    "00007F7F40000000 7C7C0C180C7C7800 7C7C04047C780000 387C44447C380000",  # lmno
    "F8FC44447C380000 387C4444FCF80000 7C7C080404040000 485C545474240000",  # pqrs
    "00043F7F44400000 3C7C40407C7C0000 1C3C60603C1C0000 3C7C6030607C3C00",  # tuvw
    "6C6C10106C6C0000 9CBCA0A0FC7C0000 646454544C4C0000 08083E7741410000",  # xyz{
    "0000777700000000 4141773E08080000 1008081810100800 7F7F7F7F7F7F7F00",  # |}~.
]


def font_rows():
    """96 x 8 row bytes (bit x: column x)"""
    cols = [bytes.fromhex(w) for line in FONT for w in line.split()]
    assert len(cols) == 96, len(cols)
    return [[sum(((c[x] >> y) & 1) << x for x in range(8)) for y in range(8)] for c in cols]


# ----------------------------------------------------------------------------
# the moves
# ----------------------------------------------------------------------------

def specials():
    """{(set, character): [(name, input, morph)]} from move_list.txt"""
    out, cur = {}, None
    for line in open(TXT, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("["):
            g, c = line[1:-1].split(" ", 1)
            cur = out.setdefault((g, c), [])
            continue
        morph = line.startswith("- ")
        if morph:
            line = line[2:]
        name, inp = line.split("  ", 1)
        cur.append((name.strip(), inp.strip(), morph))
    return out


def finishing(programs, table, c):
    """[(name, input, stand)] by type, as the OSD page lists them
    (finishing_moves.TYPE_ORDER: the Fatalities, the Stage Fatality,
    Friendship, Babality, the Mercy, the Animality; MK3 1.x's Cyrax has no
    Mercy). The input is the core's own program for the move in the window's
    notation (finishing_moves.notation: (X) hold X through what follows, a
    comma let go of it, X+Y press Y with X held)"""
    out = []
    for s in fm.order(programs, table, c):
        name = fm.move_name(programs, table, c, s)
        if s == 3 and fm.CHARS[c] in fm.ANIMALS:
            name = "Animality: " + fm.ANIMALS[fm.CHARS[c]]
        out.append((name, fm.notation(programs[table][(c, s)]), fm.distance(table, c, s)))
    return out


# ----------------------------------------------------------------------------
# the pages: a row is (column, [(text, colour)]) or None
# ----------------------------------------------------------------------------

def row(*segs, col=LEFT):
    return (col, [s for s in segs if s[0]])


def width(r):
    return sum(len(t) for t, _ in r[1]) if r else 0


def pad(segs, n):
    """segments padded with spaces to n characters"""
    w = sum(len(t) for t, _ in segs)
    return segs + [(" " * (n - w), WHITE)] if n > w else segs


def morph_rows(morphs):
    """Shang Tsung's morphs, two columns; the long ones a row each"""
    LW, RW = 27, RIGHT - 28            # left: columns 1-27, right: 29-54
    short = [m for m in morphs if len(m[0]) + 1 + len(m[1]) <= RW]
    long_ = [m for m in morphs if m not in short]
    half = (len(short) + 1) // 2
    left, right = short[:half], short[half:]
    nl = max(len(n) for n, _, _ in left)
    nr = max(len(n) for n, _, _ in right) if right else 0
    if any(nl + 1 + len(i) > LW for _, i, _ in left):
        nl = 0
    if any(nr + 1 + len(i) > RW for _, i, _ in right):
        nr = 0
    out = []
    for k in range(half):
        n, i, _ = left[k]
        segs = pad([(n, WHITE), (" " * max(1, nl - len(n) + 1), WHITE), (i, YELLOW)], 28)
        if k < len(right):
            n2, i2, _ = right[k]
            segs += [(n2, WHITE), (" " * max(1, nr - len(n2) + 1), WHITE), (i2, YELLOW)]
        out.append(row(*segs))
    for n, i, _ in long_:
        out.append(row((n, WHITE), (" ", WHITE), (i, YELLOW)))
    return out


def page(game, table, c, programs, sp):
    name = fm.CHARS[c]
    title = GAMES[[g[0] for g in GAMES].index(game)][4]
    moves = sp[(game, name)]
    fin = finishing(programs, table, c)
    body = [row((name.upper(), CYAN), (" " * (RIGHT - LEFT + 1 - len(name) - len(title)), WHITE), (title, GRAY)),
            None,
            row(("SPECIAL MOVES", CYAN))]
    nw = max(len(n) for n, _, m in moves if not m) + 2
    nw = max(nw, 26)
    for n, i, m in moves:
        if not m:
            body.append(row((n.ljust(nw), WHITE), (i, YELLOW)))
    morphs = [m for m in moves if m[2]]
    if morphs:
        body.append(row(("MORPHS", CYAN)))
        body += morph_rows(morphs)
    body.append(None)
    # three columns: the move, its input (yellow, as the special moves'), and
    # where to stand; two spaces between them, one where the widest page needs it
    fn = max(15, max(len(n) for n, _, _ in fin))            # 15: the heading
    si = max(len(i) for _, i, _ in fin)
    sw = max(8, max(len(s) for _, _, s in fin))             # 8: the heading
    avail = RIGHT - LEFT + 1
    gap = 2 if fn + si + sw + 4 <= avail else 1
    if fn + si + sw + 2 * gap > avail:
        raise SystemExit(f"{game} {name}: the finishing moves need {fn + si + sw + 2 * gap} columns")
    nw3, iw3 = fn + gap, si + gap
    body.append(row(("FINISHING MOVES", CYAN), (" " * (nw3 - 15), WHITE), ("INPUT", CYAN),
                    (" " * (iw3 - 5), WHITE), ("DISTANCE", CYAN)))
    for n, i, s in fin:
        body.append(row((n, WHITE), (" " * (nw3 - len(n)), WHITE), (i, YELLOW),
                        (" " * (iw3 - len(i)), WHITE), (s, WHITE)))
    foot = [row(*f) for f in FOOTER]
    rows = body + [None] * (ROWS - len(body) - len(foot)) + foot
    if len(rows) > ROWS:
        # no room: drop the blank lines, the first ones first (the one above
        # the finishing moves last), then the footer's key lines
        blanks = [k for k, r in enumerate(body) if r is None]
        while len(body) + len(foot) > ROWS and blanks:
            body.pop(blanks.pop(0))
            blanks = [k - 1 if k > 0 else k for k in blanks]
        rows = body + [None] * (ROWS - len(body) - len(foot)) + foot
        if len(rows) > ROWS:
            rows = body + [None] * (ROWS - len(body) - 2) + foot[1:]
    if len(rows) > ROWS:
        raise SystemExit(f"{game} {name}: {len(rows)} rows")
    for r in rows:
        if r and r[0] + width(r) - 1 > RIGHT:
            raise SystemExit(f"{game} {name}: too wide: {''.join(t for t, _ in r[1])!r}")
    return rows


def fit(rows, label):
    """the page's rows, checked"""
    if len(rows) > ROWS:
        raise SystemExit(f"{label}: {len(rows)} rows")
    for r in rows:
        if r and r[0] + width(r) - 1 > RIGHT:
            raise SystemExit(f"{label}: too wide: {''.join(t for t, _ in r[1])!r}")
    return rows + [None] * (ROWS - len(rows))


def columns(items, ncol, nrows):
    """items laid out down ncol columns: [[item or None] * ncol] * nrows"""
    return [[items[c * nrows + r] if c * nrows + r < len(items) else None for c in range(ncol)]
            for r in range(nrows)]


def title_row(left, right):
    return row((left, CYAN), (" " * (RIGHT - LEFT + 1 - len(left) - len(right)), WHITE), (right, GRAY))


def shorten(name):
    """a full name with its first name cut to an initial"""
    first, _, rest = name.partition(" ")
    return f"{first[0]}. {rest}" if rest and len(first) > 2 else name


def two_columns(cells, label):
    """cells (code segments of one width, full name) down two columns: the
    rows. The names are gray; a name too long for the page loses its first
    name to an initial"""
    cells = [(segs, name) for segs, name in cells]
    nrows = -(-len(cells) // 2)
    w0 = sum(len(t) for t, _ in cells[0][0])
    avail = RIGHT - LEFT + 1
    while True:
        lw = max(w0 + len(n) for _, n in cells[:nrows])
        rw = max(w0 + len(n) for _, n in cells[nrows:]) if len(cells) > nrows else 0
        if lw + 2 + rw <= avail:
            gap = 2
            break
        if lw + 1 + rw <= avail:
            gap = 1
            break
        # shorten the longest name of the wider column
        side = range(nrows) if lw >= rw else range(nrows, len(cells))
        k = max(side, key=lambda k: len(cells[k][1]))
        short = shorten(cells[k][1])
        if short == cells[k][1]:
            raise SystemExit(f"{label}: {cells[k][1]!r} does not fit")
        cells[k] = (cells[k][0], short)
    out = []
    for r in range(nrows):
        segs, name = cells[r]
        line = segs + [(name, GRAY)]
        if r + nrows < len(cells):
            segs2, name2 = cells[r + nrows]
            line = pad(line, lw + gap) + segs2 + [(name2, GRAY)]
        out.append(row(*line))
    return out


def head_row(left, right, hint=None):
    """a page's first row: the list's name (cyan), a hint (gray), the game (gray, right)"""
    segs = [(left, CYAN)] + ([("  " + hint, GRAY)] if hint else [])
    w = sum(len(t) for t, _ in segs)
    return row(*segs, (" " * (RIGHT - LEFT + 1 - w - len(right)), WHITE), (right, GRAY))


def hangtime_pages(v, players, codes):
    """the two pages of a variant: the secret players (name, PIN, who) and
    the match-up codes; the hidden NBA players (name, who)"""
    game, rev, _ = hs.VARIANTS[v]
    nba = [n for n, _ in players].index("PIPPEN")
    staff = sorted(players[:nba])
    stars = sorted(n for n, _ in players[nba:])
    shown = lambda n: n.replace(" ", "_")
    title = game if v == 1 else f"{game.replace('NBA ', '')} {rev}"

    p1 = [head_row("SECRET PLAYERS", title, "_ is SPC")]
    p1 += two_columns([([(shown(n).ljust(7), WHITE), (shown(pin) + " ", YELLOW)], hs.full_name(n))
                       for n, pin in staff], f"{title} 1")
    p1 += [None, head_row("MATCH-UP CODES", "", "Turbo, Shoot, Pass: the digits")]
    for cells in columns(codes, 2, -(-len(codes) // 2)):
        segs = []
        for k, cell in enumerate(cells):
            if cell:
                segs += [(" " * (27 * k - sum(len(t) for t, _ in segs)), WHITE),
                         (cell[0] + " ", YELLOW), (cell[1], WHITE)]
        p1.append(row(*segs))

    p2 = [head_row("HIDDEN NBA PLAYERS", title)]
    p2 += two_columns([([(shown(n).ljust(7), WHITE)], hs.full_name(n)) for n in stars], f"{title} 2")
    foot = [row(("Enter Name", YELLOW), (": the name (", GRAY), ("END", YELLOW), (" if shorter), ", GRAY),
                ("PIN 0000", YELLOW))]
    p2 = p2 + [None] * (ROWS - len(p2) - len(foot)) + foot
    return fit(p1, f"{title} 1"), fit(p2, f"{title} 2")


def hangtime_missing():
    """the page shown when the MRA names no variant"""
    return fit([title_row("SECRET CODES", "NBA Hangtime"), None,
                row(("This list needs the MRA files of this release of", WHITE)),
                row(("the core: they tell it which version of the game", WHITE)),
                row(("this is.", WHITE))], "Hangtime: no variant")


OI_PLAYER_PAGES = 3
OI_FOOT_PLAYERS = [
    [("Enter initials for record keeping?", YELLOW), (" YES, then the", GRAY)],
    [("initials (", GRAY), ("_", YELLOW), (" is ", GRAY), ("SP", YELLOW), ("), the birth month and the day.", GRAY)],
]
OI_FOOT_CODES = [
    [("A+B", YELLOW), (" at once   ", GRAY), ("(X)", YELLOW), (" hold X through the moves after it", GRAY)],
    [("Each step within a quarter second   ", GRAY), ("L R", YELLOW), (": as on screen", GRAY)],
]
OI_WHERE = {
    "game": ("ON THE TONIGHT'S GAME SCREEN",
             [[("Head codes: your own player, or your team's goalie.", GRAY)]]),
    "faceoff": ("BEFORE THE FIRST FACE-OFF",
                [[("After Tonight's Game, before the help windows show.", GRAY)],
                 [("Speed Up to Fast Turbo Recovery: your player, one", GRAY)],
                 [("of them at a time. Tournament Mode, Unlimited", GRAY)],
                 [("Turbo: humans on both teams. Turbo Checks Off is in", GRAY)],
                 [("the program but in no published list.", GRAY)]]),
}


def openice_pages():
    """Open Ice's Secret Code List pages: the secret players (initials, birthday,
    who; three pages), the codes (Tonight's Game, before the first
    face-off)"""
    players, codes = oi.load()
    players = sorted(players)
    head = title_row("2 ON 2 OPEN ICE CHALLENGE", "")
    out = []
    per = -(-len(players) // OI_PLAYER_PAGES)
    for k in range(OI_PLAYER_PAGES):
        part = players[k * per:(k + 1) * per]
        span = f"{part[0][0].replace(' ', '_')} - {part[-1][0].replace(' ', '_')}"
        rows = [head_row("SECRET PLAYERS", "2 On 2 Open Ice Challenge", span)]
        rows += two_columns([([(i.replace(" ", "_") + " ", WHITE), (f"{m} {d}".ljust(7), YELLOW)],
                              oi.full_name(i, m, d)) for i, m, d in part], f"Open Ice players {k + 1}")
        foot = [row(*f) for f in OI_FOOT_PLAYERS]
        rows = rows + [None] * (ROWS - len(rows) - len(foot)) + foot
        out.append((f"openice players {k + 1}", fit(rows, f"Open Ice players {k + 1}")))
    for where in ("game", "faceoff"):
        title, notes = OI_WHERE[where]
        mine = [(n, s) for w, n, s in codes if w == where]
        nw = max(len(n) for n, _ in mine) + 2
        rows = [head, None, row((title, CYAN))]
        for n, s in mine:
            # the inputs, wrapped at the right edge under their column
            words, line, first = s.split(), "", True
            for w in words + [None]:
                if w is not None and len(line) + len(w) + (1 if line else 0) <= RIGHT - LEFT + 1 - nw:
                    line += (" " if line else "") + w
                    continue
                rows.append(row((n.ljust(nw) if first else " " * nw, WHITE), (line, YELLOW)))
                first, line = False, w or ""
        rows.append(None)
        rows += [row(*f) for f in notes]
        foot = [row(*f) for f in OI_FOOT_CODES]
        rows = rows + [None] * (ROWS - len(rows) - len(foot)) + foot
        out.append((f"openice codes {where}", fit(rows, f"Open Ice codes {where}")))
    return out


# ----------------------------------------------------------------------------
# UMK3 Plus: its own list (tools/move_list_plus.txt)
# ----------------------------------------------------------------------------

PLUS_TITLE = "Ultimate Mortal Kombat 3 Plus"
# the Mercy is the same for every fighter (the page's input and distance; the
# game's own table for it is (RN) D D, and a third D does no harm)
PLUS_MERCY = ("Mercy", "(RN) D D D", "Outside sweep")
PLUS_KIND = {"ST": "Stage Fatality", "FR": "Friendship", "BA": "Babality"}
PLUS_ORDER = ["F1", "F2", "F3", "F4", "F5", "ST", "FR", "BA", "MERCY", "AN"]
SHORT_WHERE = {"Half screen": "Half", "Full screen": "Full", "Outside sweep": "Outside", "Half or full": "Half/full"}
PLUS_NOTE_BR = [("End holding ", GRAY), ("D+HP", YELLOW), (" or ", GRAY), ("D+HP+HK", YELLOW),
                (" for more brutal effects", GRAY)]
PLUS_NOTE_NEW = [("+", YELLOW), (" new in Plus: CMOS Extra Moves on, mode Balanced", GRAY)]
PLUS_FOOTER = FOOTER


def plus_data():
    """[(fighter, [(name, input, morph)], [(kind, name, input, where)])] from
    move_list_plus.txt, in its order"""
    out = []
    for line in open(PLUS_TXT, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("["):
            out.append((line[1:-1], [], []))
        elif line.startswith("> "):
            kind, name, inp, where = [x.strip() for x in line[2:].split("|")]
            if kind not in PLUS_ORDER + ["BR"]:
                raise SystemExit(f"{PLUS_TXT}: {out[-1][0]}: kind {kind!r}")
            out[-1][2].append((kind, name, inp, where))
        else:
            morph = line.startswith("- ")
            name, inp = (line[2:] if morph else line).split("  ", 1)
            out[-1][1].append((name.strip(), inp.strip(), morph))
    return out


def plus_fin(fins):
    """a Plus fighter's finishing moves as [(name, input, where)] in the
    window's order: the Fatalities, Stage Fatality, Friendship, Babality, the
    Mercy, the Animality; and the Brutality's input or None"""
    by = {}
    for kind, name, inp, where in fins:
        by.setdefault(kind, []).append((name, inp, where))
    out = []
    for kind in PLUS_ORDER:
        if kind == "MERCY":
            out.append(PLUS_MERCY)
        elif kind == "AN":
            out += [("Animality: " + n, i, w) for n, i, w in by.get(kind, [])]
        elif kind in PLUS_KIND:
            out += [(PLUS_KIND[kind], i, w) for _, i, w in by.get(kind, [])]
        else:
            out += by.get(kind, [])
    return out, (by["BR"][0] if "BR" in by else None)


def plus_columns(fin, label):
    """the finishing moves in three columns, as the other pages': the move,
    its input, where to stand; two spaces between them, one where the widest
    needs it, and the long distances short ("Half screen": "Half") where it
    still does not fit. Returns (heading row, move rows)"""
    avail = RIGHT - LEFT + 1
    for short in (False, True):
        rows = [(n, i, SHORT_WHERE.get(w, w) if short else w) for n, i, w in fin]
        fn = max(15, max(len(n) for n, _, _ in rows))           # 15: the heading
        si = max(5, max(len(i) for _, i, _ in rows))            # 5: INPUT
        sw = max(8, max(len(w) for _, _, w in rows))            # 8: DISTANCE
        for gap in (2, 1):
            if fn + si + sw + 2 * gap <= avail:
                nw, iw = fn + gap, si + gap
                head = row(("FINISHING MOVES", CYAN), (" " * (nw - 15), WHITE), ("INPUT", CYAN),
                           (" " * (iw - 5), WHITE), ("DISTANCE", CYAN))
                return head, [row((n, WHITE), (" " * (nw - len(n)), WHITE), (i, YELLOW),
                                  (" " * (iw - len(i)), WHITE), (w, WHITE)) for n, i, w in rows]
    raise SystemExit(f"{label}: the finishing moves need {fn + si + sw + 4} columns")


def plus_page(fighter):
    name, moves, fins = fighter
    fin, br = plus_fin(fins)
    body = [(row((name.upper(), CYAN), (" " * (RIGHT - LEFT + 1 - len(name) - len(PLUS_TITLE)), WHITE),
                 (PLUS_TITLE, GRAY)), None),
            (None, "blank1"),
            (row(("SPECIAL MOVES", CYAN)), None)]
    nw = max(26, max(len(n) for n, _, m in moves if not m) + 2)
    for n, i, m in moves:
        if not m:
            body.append((row((n.ljust(nw), WHITE), (i, YELLOW)), None))
    morphs = [m for m in moves if m[2]]
    if morphs:
        body.append((row(("MORPHS", CYAN)), None))
        body += [(r, None) for r in morph_rows(morphs)]
    body.append((None, "blank2"))
    head, mine = plus_columns(fin, f"Plus {name}")
    body += [(head, None)] + [(r, None) for r in mine]
    if br:
        # the 11 buttons are too wide for the input column: a row of its own
        body.append((row((br[0] + " ", WHITE), (br[1], YELLOW), ("  " + br[2], WHITE)), None))
        body.append((row(*PLUS_NOTE_BR), "brnote"))
    if any(n.endswith(" +") for _, n, _, _ in fins):
        body.append((row(*PLUS_NOTE_NEW), "plusnote"))
    foot = [(row(*f), t) for f, t in zip(PLUS_FOOTER, ("foot0", "foot1", None))]
    # room: the "+" note, the blank lines, the Brutality's note, then the
    # footer's two key lines go, in that order
    for tag in ("plusnote", "blank1", "blank2", "brnote", "foot0", "foot1"):
        if len(body) + len(foot) <= ROWS:
            break
        body = [it for it in body if it[1] != tag]
        foot = [it for it in foot if it[1] != tag]
    if len(body) + len(foot) > ROWS:
        raise SystemExit(f"Plus {name}: {len(body) + len(foot)} rows")
    return fit([r for r, _ in body] + [None] * (ROWS - len(body) - len(foot)) + [r for r, _ in foot],
               f"Plus {name}")


def plus_pages():
    """[(label, rows)] for UMK3 Plus's pages"""
    return [(f"plus {f[0]}", plus_page(f)) for f in plus_data()]


PLUS_ROM_NAME = {"Sub-Zero (Unmasked)": "Sub-Zero", "Sub-Zero (Classic)": "Classic Sub-Zero",
                 "Smoke (Cyborg)": "Smoke", "Smoke (Human)": "Human Smoke"}
PLUS_SLOT = {"F1": 0, "F2": 1, "ST": 2, "FR": 4, "BA": 5, "AN": 3}


def plus_audit(path):
    """Plus's inputs against its program image's move tables (the 23 fighters
    UMK3 has: Noob Saibot and Rain are not in the tools' tables). The
    Fatalities as a set (the page and the game number them differently);
    each other kind by itself"""
    mv = fm.rom_moves(open(path, "rb").read(), "umk3")
    same = total = 0
    for name, _, fins in plus_data():
        rn = PLUS_ROM_NAME.get(name, name)
        if rn not in fm.CHARS:
            print(f"{name}: not in the program tables' 23 fighters")
            continue
        c = fm.CHARS.index(rn)
        rom = {s: fm.notation(p) for (cc, s), p in mv.items() if cc == c}
        page_ = {}
        for kind, _, inp, _ in fins:
            page_.setdefault(kind, []).append(inp)
        fats = set(page_.get("F1", []) + page_.get("F2", []))
        game = {rom[s] for s in (0, 1) if s in rom}
        checks = [("Fatalities", sorted(fats), sorted(game), fats == game)]
        for kind in ("ST", "FR", "BA", "AN"):
            p, g = page_.get(kind, [None])[0], rom.get(PLUS_SLOT[kind])
            if p is not None or g is not None:
                checks.append((kind, p, g, p == g))
        for what, p, g, ok in checks:
            total += 1
            same += ok
            if not ok:
                print(f"{name:20s} {what:10s} page {p!r}  game {g!r}")
    print(f"{same} of {total} inputs are the game's own, as written")


# ----------------------------------------------------------------------------
# Mortal Kombat Trilogy (Arcade Backport): its own list
# (tools/move_list_trilogy.txt, Build 110)
# ----------------------------------------------------------------------------

TRILOGY_TITLE = "Mortal Kombat Trilogy"
# the Mercy is the same for every fighter: (Hold RN), D, D, D, (Release RN),
# outside sweep, at the end of the third round (the page's rules)
TRILOGY_MERCY = ("Mercy", "(RN) D D D", "Outside sweep")


def trilogy_data():
    """[(page name, [item])] from move_list_trilogy.txt, in its order. An
    item: ("move", name, input), ("morph", name, input), ("fin", kind, name,
    input, where), ("head", text) or ("note", text)"""
    out = []
    for line in open(TRILOGY_TXT, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("["):
            out.append((line[1:-1], []))
            continue
        items = out[-1][1]
        if line.startswith("> "):
            kind, name, inp, where = [x.strip() for x in line[2:].split("|")]
            if kind not in PLUS_ORDER + ["BR"]:
                raise SystemExit(f"{TRILOGY_TXT}: {out[-1][0]}: kind {kind!r}")
            items.append(("fin", kind, name, inp, where))
        elif line.startswith("! "):
            items.append(("note", line[2:]))
        elif line.startswith("= "):
            items.append(("head", line[2:]))
        else:
            morph = line.startswith("- ")
            name, inp = (line[2:] if morph else line).split("  ", 1)
            items.append(("morph" if morph else "move", name.strip(), inp.strip()))
        if any(ord(ch) < 32 or ord(ch) > 126 for ch in line):
            raise SystemExit(f"{TRILOGY_TXT}: {out[-1][0]}: not ASCII: {line!r}")
    return out


def aligned_rows(items):
    """(name, input) pairs down two columns, each column's inputs lined up;
    the widest pairs a row each after them while the columns do not fit"""
    avail = RIGHT - LEFT + 1
    items, singles = list(items), []
    out = []
    while items:
        half = (len(items) + 1) // 2
        cols = [items[:half], items[half:]]
        nl = max(len(n) for n, _ in cols[0])
        wl = nl + 1 + max(len(i) for _, i in cols[0])
        nr = max([len(n) for n, _ in cols[1]] or [0])
        wr = nr + 1 + max([len(i) for _, i in cols[1]] or [0]) if cols[1] else 0
        gap = 2 if wl + 2 + wr <= avail else 1 if wl + 1 + wr <= avail else None
        if gap is not None:
            for k in range(half):
                n, i = cols[0][k]
                segs = [(n.ljust(nl + 1), WHITE), (i, YELLOW)]
                if k < len(cols[1]):
                    n2, i2 = cols[1][k]
                    segs = pad(segs, wl + gap) + [(n2.ljust(nr + 1), WHITE), (i2, YELLOW)]
                out.append(row(*segs))
            break
        widest = max(items, key=lambda m: len(m[0]) + len(m[1]))
        items.remove(widest)
        singles.append(widest)
    if singles:
        ns = max(len(n) for n, _ in singles)
        out += [row((n.ljust(ns + 1), WHITE), (i, YELLOW)) for n, i in singles]
    return out


def trilogy_page(fighter):
    """one page: the name and the game; the special moves (or, on the bosses'
    page, each boss's under his name; on Shang Tsung's second page his
    morphs); the finishing moves with the Mercy, the Brutality on a row of
    its own; the notes; the key. Short of rows, the blank lines go first,
    then the key's two notation lines"""
    name, items = fighter
    body = [(head_row(name.upper(), TRILOGY_TITLE), None), (None, "blank1")]
    moves = [it for it in items if it[0] == "move"]
    if moves and items[0][0] == "move":
        body.append((row(("SPECIAL MOVES", CYAN)), None))
    nw = max([26] + [len(it[1]) + 2 for it in moves])
    run = []                                      # morphs, laid out a run at a time
    for it in items + [("end",)]:
        if it[0] == "morph":
            run.append((it[1], it[2]))
            continue
        if run:
            body += [(r, None) for r in aligned_rows(run)]
            run = []
        if it[0] == "move":
            body.append((row((it[1].ljust(nw), WHITE), (it[2], YELLOW)), None))
        elif it[0] == "head":
            body.append((row((it[1], CYAN)), None))
        elif it[0] == "note" and not any(x[0] in ("move", "fin", "morph") for x in items):
            body.append((row((it[1], WHITE)), None))
    fins = [it[1:] for it in items if it[0] == "fin"]
    if fins:
        fin, br = plus_fin(fins)
        fin = [TRILOGY_MERCY if f == PLUS_MERCY else f for f in fin]
        body.append((None, "blank2"))
        head, mine = plus_columns(fin, f"Trilogy {name}")
        body += [(head, None)] + [(r, None) for r in mine]
        if br:
            body.append((row((br[0] + " ", WHITE), (br[1], YELLOW), ("  " + br[2], WHITE)), None))
    if any(x[0] in ("move", "fin", "morph") for x in items):
        notes = [it[1] for it in items if it[0] == "note"]
        if notes:
            body.append((None, "blank3"))
            body += [(row((n, GRAY)), None) for n in notes]
    foot = [(row(*f), t) for f, t in zip(FOOTER, ("foot0", "foot1", None))]
    for tag in ("blank1", "blank2", "blank3", "foot0", "foot1"):
        if len(body) + len(foot) <= ROWS:
            break
        body = [it for it in body if it[1] != tag]
        foot = [it for it in foot if it[1] != tag]
    if len(body) + len(foot) > ROWS:
        raise SystemExit(f"Trilogy {name}: {len(body) + len(foot)} rows")
    return fit([r for r, _ in body] + [None] * (ROWS - len(body) - len(foot)) + [r for r, _ in foot],
               f"Trilogy {name}")


def trilogy_pages():
    """[(label, rows)] for Mortal Kombat Trilogy's pages"""
    return [(f"trilogy {f[0]}", trilogy_page(f)) for f in trilogy_data()]


def page_logo(k):
    """what page k is drawn over: 0 the dimmed game, else the logo
    (movelist_logo.py: 1 MK3, 2 UMK3, 3 Open Ice, 4 NBA Hangtime, 5 NBA
    Maximum Hangtime)"""
    first = 0
    for _, _, family, logo, _ in GAMES:
        n = len(fm.OPT_ORDER[family])
        if k < first + n:
            return logo
        first += n
    if HANGTIME_PAGE <= k < HANGTIME_PAGE + 2 * len(hs.VARIANTS):
        return 4 if k < HANGTIME_PAGE + 2 else 5
    if OPENICE_PAGE <= k < OPENICE_PAGE + OI_PLAYER_PAGES + 2:
        return 3
    if PLUS_PAGE <= k < PLUS_PAGE + len(plus_data()):
        return PLUS_LOGO
    if TRILOGY_PAGE <= k < TRILOGY_PAGE + len(trilogy_data()):
        return TRILOGY_LOGO
    return 0


def pages():
    """[(label, rows)] in page order"""
    programs = fm.core_programs()
    sp = specials()
    out = []
    for game, table, family, _, _ in GAMES:
        for c in fm.OPT_ORDER[family]:
            out.append((f"{game} {fm.CHARS[c]}", page(game, table, c, programs, sp)))
    if len(out) != HANGTIME_PAGE:
        raise SystemExit(f"{len(out)} Move List pages, the Secret Code List window starts at {HANGTIME_PAGE}")
    var, codes = hs.load()
    for v in sorted(var):
        p1, p2 = hangtime_pages(v, var[v], codes)
        out += [(f"hangtime {v} players", p1), (f"hangtime {v} nba", p2)]
    out.append(("hangtime none", hangtime_missing()))
    if len(out) != OPENICE_PAGE:
        raise SystemExit(f"Open Ice's pages start at {len(out)}, not {OPENICE_PAGE}")
    out += openice_pages()
    if len(out) != PLUS_PAGE:
        raise SystemExit(f"UMK3 Plus's pages start at {len(out)}, not {PLUS_PAGE}")
    out += plus_pages()
    if len(out) != TRILOGY_PAGE:
        raise SystemExit(f"Mortal Kombat Trilogy's pages start at {len(out)}, not {TRILOGY_PAGE}")
    out += trilogy_pages()
    if len(out) > PAGES:
        raise SystemExit(f"{len(out)} pages, the row ROM has {PAGES}")
    return out


# ----------------------------------------------------------------------------
# the ROM images
# ----------------------------------------------------------------------------

def segments(r):
    """a row's runs of text: [(column, text, colour)]"""
    out, k = [], r[0]
    for t, colour in r[1]:
        lead = len(t) - len(t.lstrip(" "))
        if t.strip():
            out.append((k + lead, t.strip(), colour))
        k += len(t)
    return out


def images():
    text, seg, rows, lists = "", [0], [], {}
    for _, page_rows in pages():
        for r in page_rows + [None] * (32 - ROWS):
            sg = tuple(segments(r)) if r else ()
            if not sg:
                rows.append(0)
                continue
            if sg not in lists:
                lists[sg] = len(seg)
                for n, (col, t, colour) in enumerate(sg):
                    at = text.find(t)
                    if at < 0:
                        at = len(text)
                        text += t
                    seg.append(at | (len(t) << 14) | (col << 20) | (colour << 26) | ((n == len(sg) - 1) << 28))
            rows.append(lists[sg])
    rows += [0] * (PAGES * 32 - len(rows))
    if len(seg) > SEG_SIZE or len(text) > TEXT_SIZE:
        raise SystemExit(f"{len(seg)} segments (room for {SEG_SIZE}), {len(text)} characters (room for {TEXT_SIZE})")
    used = (len(seg) - 1, len(text))
    seg += [0] * (SEG_SIZE - len(seg))
    codes = [ord(ch) - 32 for ch in text] + [0] * (TEXT_SIZE - len(text))
    font = [b for ch in font_rows() for b in ch]
    return {"row": [f"{w:03X}" for w in rows],
            "seg": [f"{w:08X}" for w in seg],
            "text": [f"{w:02X}" for w in codes],
            "font": [f"{w:02X}" for w in font], "used": used}


def show(rows):
    print("+" + "-" * COLS + "+")
    for r in rows:
        line = [" "] * COLS
        if r:
            k = r[0]
            for t, _ in r[1]:
                for ch in t:
                    line[k] = ch
                    k += 1
        print("|" + "".join(line) + "|")
    print("+" + "-" * COLS + "+")


def main():
    a = sys.argv[1:]
    if a == ["--write"] or a == ["--check"]:
        img = images()
        used = img.pop("used")
        bad = []
        for k, lines in img.items():
            body = "\n".join(lines) + "\n"
            if a == ["--write"]:
                open(OUT[k], "w").write(body)
            elif not os.path.exists(OUT[k]) or open(OUT[k]).read() != body:
                bad.append(os.path.relpath(OUT[k], REPO))
        print(f"{used[0]} of {SEG_SIZE - 1} segments, {used[1]} of {TEXT_SIZE} characters")
        if a == ["--check"]:
            print("ROM images: " + ("OK" if not bad else "differ: " + ", ".join(bad)))
            sys.exit(1 if bad else 0)
        return
    if a[:1] == ["--plus-audit"] and len(a) == 2:
        plus_audit(a[1])
        return
    if a[:1] == ["--show"]:
        ps = pages()
        which = a[1] if len(a) > 1 else "0"
        for k, (label, rows) in enumerate(ps):
            if which == "all" or which == str(k) or which.lower() in label.lower():
                print(f"page {k}: {label}")
                show(rows)
        return
    print("usage: see the header of " + sys.argv[0], file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
