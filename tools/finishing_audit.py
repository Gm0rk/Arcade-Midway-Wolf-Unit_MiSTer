#!/usr/bin/env python3
# ============================================================================
#  finishing_audit.py - does every finishing move a game has have a direct
#  finisher (a site in the MRA)?
#
#  The core enters a finishing move for the winner by reading the move's
#  entry in the game's own move table with its frame limit as 0 (see
#  finishing_moves.py). The sites are found in each program ROM by
#  finishing_moves.setup(); this audit goes the other way round: it lists
#  every finishing move the game's tables have (every entry whose handler is
#  one of the finishing moves' shared handlers, any condition, any
#  character) and says, for each (character, slot) without a site, why:
#
#    never      the entry's condition cannot pass: the game switched the move
#               off (MK3 1.0 and p4.0 have Friendship entries nobody can use)
#    no mercy   an Animality is only reachable after the Mercy and the
#               character has no Mercy (MK3 1.x Cyrax)
#    release LK a release of Low Kick: finishing_moves.choose() does not take
#               those entries (MK3 1.x's Jax Babality; Kano's second
#               Animality entry has the site of its release of High Punch)
#    mirror     the sequence facing left is not the mirror of the one facing
#               right: no typed sequence, but the direct finisher needs none
#    other      anything else: the game has the move, the core has no site
#
#  The first two are moves the game cannot do (or that nothing in the core
#  could start), the others are gaps. The exit status is 1 when a gap is left.
#
#  What is left (Build 74): MK3 1.0's and p4.0's Jax Babality. MAME cannot
#  say whether the game takes it: a button held for it is a held kick, and no
#  move that holds a punch or a kick fires in the harness (finishing_moves.py,
#  WHERE). UMK3 Plus's tables have 157 moves and, since Build 74, all 157 have
#  a site: the 149 UMK3 has too and 8 of its own (Ermac's Animality,
#  Friendship and Babality, Classic Sub-Zero's Fatality 2, Friendship and
#  Babality, Human Smoke's Fatality 1 and Friendship; finishing_moves.py,
#  PLUS_WHERE). Plus does not run in stock MAME (it reboots, with or without
#  its own graphics chips) but does in HBMAME (--mame with --driver
#  umk3plus20220307). Run there before the 8 had a site (Build 74), the audit
#  showed the game takes each of the 8, at the distances PLUS_WHERE has; with
#  all 157 sites the run has nothing left to play.
#
#  Usage:
#    finishing_audit.py PROGDIR [--sets a,b]
#        PROGDIR holds SET.bin, the 1 MB program images (tools/wunit_roms.py),
#        for the eight MK3 / UMK3 sets: umk3 umk3r11 umk3r10 umk3p mk3
#        mk3r20 mk3r10 mk3p40
#    finishing_audit.py PROGDIR --mra MRADIR
#        also reads the sites out of the MRAs in MRADIR (config bytes 15 on,
#        every MK3 / UMK3 MRA) and checks each has exactly the sites of the
#        set the audit derives for it (the MRA files, not the tool's own
#        derivation, are what the core reads)
#    finishing_audit.py --mame WTUNIT ROMPATH PROGDIR OUTDIR --sets SET
#                       [--driver NAME]
#        plays each entry without a site in MAME (tools/lua/
#        finishing_moves.lua) with its frame limit read as 0 and the input
#        the game's condition wants (finishing_moves.direct_program: tapped,
#        or held and released), at 29 distances (30 to 310 by 10), as the
#        core would; with a control of each kind of entry that has a site (a
#        press, a release, a move after a Mercy), of the same fighter if it
#        has one, so a "never taken" means something. Says which entries
#        the game takes. --driver: MAME's driver name when it is not the
#        set's (umk3p is umk3's driver's; Plus needs HBMAME)
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import glob
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import finishing_moves as fm

# set -> family, state variable word
SETS = {
    "umk3": ("umk3", 0x6096), "umk3r11": ("umk3", 0x6096), "umk3r10": ("umk3", 0x6096),
    "umk3p": ("umk3", 0x6096),
    "mk3": ("mk3", 0x6096), "mk3r20": ("mk3", 0x6096),
    "mk3r10": ("mk3", 0x601E), "mk3p40": ("mk3", 0x601E),
}
IMPOSSIBLE = ("never", "no mercy")      # the game cannot do these
SETTLE = 40                     # frames the patch stays on after the program (the core's stays until the game starts the move)
DISTS = tuple(range(30, 320, 10))          # the sweeps' own steps: the narrowest window is 20 wide


def audit(prog, family):
    """(moves, sites, gaps): moves {(char, slot): [entry indexes]} the game's
    tables have; sites {(char, slot): word}; why {(char, slot): reasons} of
    the moves without a site; plus the Rom and its entries"""
    rom = fm.Rom(prog)
    ents = rom.entries()
    hm = fm.classify(rom, ents)
    n = fm.NCHAR[family]
    moves = {}
    for k, e in enumerate(ents):
        slot = hm.get(e["hnd"])
        if slot is not None and e["char"] < n:
            moves.setdefault((e["char"], slot), []).append(k)
    _, cfg = fm.setup(family, prog)
    par = fm.parse_direct(cfg)
    sites = par[0] if par else {}
    _, _, best = fm.choose(prog, family)
    legacy = fm.rom_moves(prog, family)
    why = {}
    for key, ks in moves.items():
        if key in sites:
            continue
        r = set()
        for k in ks:
            e = ents[k]
            if rom.never(e["cond"]):
                r.add("never")
            elif e["kind"] == "release" and fm.EVENT[e["event"]] == "LK":
                r.add("release LK")
            elif [{8: 9, 9: 8}.get(x, x) for x in e["seq"]] != list(e["seq_left"]):
                r.add("mirror")
            elif key in best and key not in legacy and key[1] == 3 and (key[0], fm.MERCY) not in legacy:
                r.add("no mercy")
            else:
                r.add("other")
        why[key] = sorted(r)
    return rom, ents, moves, sites, why


def gaps(why):
    """the moves a reason other than the impossible ones is given for"""
    return {k: r for k, r in why.items() if not all(x in IMPOSSIBLE for x in r)}


def report(sset, prog):
    family, _ = SETS[sset]
    _, _, moves, sites, why = audit(prog, family)
    g = gaps(why)
    lines = [f"{sset:8s} {len(moves):3d} moves in the tables, {len(sites):3d} with a site, "
             f"{len(why) - len(g):2d} the game cannot do, {len(g):2d} gaps"]
    for (c, s), r in sorted(why.items()):
        lines.append(f"           {fm.CHARS[c]:17s} {fm.SLOTS[s]:15s} {', '.join(r)}" + ("   <- gap" if (c, s) in g else ""))
    return lines, bool(g)


def mame(args):
    """--mame WTUNIT ROMPATH PROGDIR OUTDIR --sets SET [--driver NAME]"""
    wtunit, rompath, progdir, outdir = args[:4]
    opt = dict(zip(args[4::2], args[5::2]))
    sset = opt["--sets"]
    driver = opt.get("--driver", {"umk3p": "umk3"}.get(sset, sset))
    family, kst = SETS[sset]
    prog = open(os.path.join(progdir, sset + ".bin"), "rb").read()
    rom, ents, moves, sites, why = audit(prog, family)
    lua = os.path.join(HERE, "lua", "finishing_moves.lua")
    table = 2 if kst == 0x601E else 1           # the core's move table (windows: finishing_moves.WHERE)

    def test(key, k, tid, label):
        """(id, label, harness kind, program, expected outcome) of an entry:
        f at the FINISH HIM of a 2-0 match, m the Mercy at the FINISH HIM of
        round 3, a an Animality after a Mercy"""
        e = ents[k]
        word = (e["addr"] - fm.ROM_BIT) // 16 + fm.LIM_WORD
        kind = "m" if key[1] == fm.MERCY else "a" if key[1] == 3 else "f"
        want = "revived" if key[1] == fm.MERCY else f"type{fm.EXPECT[key[1]]}"
        w = fm.where(table, key[0], key[1])
        close_hold = e["kind"] == "release" and fm.EVENT[e["event"]] in ("HP", "LP", "HK", "LK") and bool(w) and w[1] <= 80
        return (tid, label, kind, f"p:{word:05x}:1 {fm.direct_program(rom, e)} w:{SETTLE} p:off", want, e["kind"], close_hold)

    todo = {}                                   # {character: [test]}
    need = {}                                   # {character: {(harness kind, press / release)}}
    for key, ks in sorted(moves.items()):
        if key in sites:
            continue
        for n, k in enumerate(ks):
            e = ents[k]
            t = test(key, k, f"c{key[0]}s{key[1]}x{n}", f'{fm.CHARS[key[0]]} {fm.SLOTS[key[1]]} ({e["kind"]} {fm.EVENT[e["event"]]})')
            todo.setdefault(key[0], []).append(t)
            need.setdefault(key[0], set()).add((t[2], t[5]))
    # a control for each kind of entry played: a move with a site that is played the same way,
    # of the same fighter if it has one, else of another. The widest windows first: the moves
    # that hold a punch or a kick and are close (30-80) never fire in this harness (see WHERE)
    cands = {}
    for key, ks in moves.items():
        if key not in sites:
            continue
        w = fm.where(table, key[0], key[1])
        for k in ks:
            if (ents[k]["addr"] - fm.ROM_BIT) // 16 + fm.LIM_WORD == sites[key]:
                t = test(key, k, f"c{key[0]}s{key[1]}x9", f"control: {fm.CHARS[key[0]]} {fm.SLOTS[key[1]]} ({ents[k]['kind']} {fm.EVENT[ents[k]['event']]})")
                cands.setdefault((t[2], t[5]), []).append(((w[1] - w[0]) if w else 0, key[0], t))
    for cat in cands:
        cands[cat].sort(key=lambda x: (-x[0], x[1]))
    for c in sorted(need):                      # the fighter's own, if it has one
        for cat in sorted(need[c]):
            mine = [x for x in cands.get(cat, []) if x[1] == c]
            if mine:
                todo[c].append(mine[0][2])
    for cat in sorted(set().union(*need.values()) if need else ()):   # and the widest of the set
        x = cands[cat][0] if cands.get(cat) else None
        if x and not any(t[0] == x[2][0] for t in todo.get(x[1], [])):
            todo.setdefault(x[1], []).append(x[2])
    for c, tests in sorted(todo.items()):
        d = os.path.join(outdir, f"{sset}_{c}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "tests.txt"), "w") as f:
            for tid, _, kind, prg, _, _, _ in tests:
                f.write(f"{tid} {kind} {','.join(map(str, DISTS))} {prg}\n")
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, FM_TESTS=os.path.join(d, "tests.txt"), FM_OUT=d, FM_KSTATE=f"{kst:x}",
                       FM_UMK3="1" if family == "umk3" else "0", FM_P1=str(c), FM_P2="0", FM_STAGE="a",
                       FM_WINNER="1", FM_LEAD="10", FM_MERCY="hold:RN w:66 D D rel:RN")
            subprocess.run([wtunit, driver, "-rompath", rompath, "-state_directory", tmp, "-nvram_directory", tmp,
                            "-cfg_directory", tmp, "-video", "none", "-sound", "none", "-nothrottle",
                            "-skip_gameinfo", "-autoboot_script", lua], env=env, capture_output=True)
        res, notes = {}, []
        for line in open(os.path.join(d, "results.txt")):
            t = line.split()
            if len(t) == 4 and t[0].startswith("c"):
                res.setdefault(t[0], []).append((int(t[1]), t[3]))
            elif t and t[0] in ("mercy", "animality", "setup"):
                notes.append(line.strip())
        for tid, label, kind, _, want, _, close_hold in tests:
            fired = [x for x, o in res.get(tid, []) if o == want]
            if fired:
                out = f"the game takes it at {min(fired)}-{max(fired)}"
            elif tid in res:
                out = "never taken" + (" (a Close move that holds a punch or a kick: none fires in this harness, see WHERE)"
                                       if close_hold and label.startswith("control") else "")
            else:
                out = "not reachable in the harness (" + "; ".join(notes) + ")"
            print(f"{sset} {label:46s} {out}", flush=True)


def mra_sites(path):
    """({(char, slot): word}, only, table) of an MRA's config bytes, None without a config"""
    text = open(path, "rb").read().decode()
    m = re.search(r'<rom index="1">(.*?)</rom>', text, re.S)
    if not m:
        return None
    b = bytes.fromhex("".join("".join(re.findall(r"<part>([0-9A-Fa-f\s]+)</part>", m.group(1))).split()))
    if len(b) < 1056:
        return None                             # another game's config
    par = fm.parse_direct(b[15:])
    return (par[0], par[1], b[14]) if par else ({}, False, b[14])


def check_mras(progdir, mradir):
    """each MK3 / UMK3 MRA's sites against the audit's for the set it is for
    (the set whose sites they are); returns the number of MRAs that match none"""
    derived = {}
    for sset, (family, _) in SETS.items():
        _, _, _, sites, _ = audit(open(os.path.join(progdir, sset + ".bin"), "rb").read(), family)
        derived[sset] = sites
    bad = 0
    for path in sorted(glob.glob(os.path.join(mradir, "**", "*.mra"), recursive=True)):
        r = mra_sites(path)
        name = os.path.basename(path)
        if r is None or not r[0]:
            continue                            # no config (Wavenet) or another game
        match = [s for s, d in derived.items() if d == r[0]]
        print(f"{name[:64]:64s} {len(r[0]):3d} sites, " + (f"the audit's for {', '.join(match)}" if match else "NOT any set's"))
        bad += not match
    return bad


def main():
    a = sys.argv[1:]
    if a[:1] == ["--mame"] and len(a) >= 5:
        mame(a[1:])
        return
    if not a or a[0].startswith("-"):
        text = open(os.path.abspath(__file__)).read()           # the usage is in the header comment
        print(text.split("#  Usage:")[1].split("#  Copyright")[0].replace("#", " "), file=sys.stderr)
        sys.exit(2)
    if "--mra" in a:
        sys.exit(1 if check_mras(a[0], a[a.index("--mra") + 1]) else 0)
    sets = a[a.index("--sets") + 1].split(",") if "--sets" in a else list(SETS)
    bad = 0
    for s in sets:
        lines, g = report(s, open(os.path.join(a[0], s + ".bin"), "rb").read())
        print("\n".join(lines))
        bad += g
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
