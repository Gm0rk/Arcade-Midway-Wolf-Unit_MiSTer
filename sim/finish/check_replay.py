#!/usr/bin/env python3
"""
Checks what the finishing move player keeps of the game's state (FINISH HIM,
both fighters' characters and energies, their X positions) against the game's
own, over a whole game played in MAME.

tools/lua/finishing_moves.lua (FM_SCENARIO) plays one game straight through:
from the fighter select, the winner wins two rounds (scenario f) or the
winner, the other player and the winner again win a round each (m), enters a
move at the FINISH HIM and the game runs on for 900 frames. It dumps every
main RAM word the player watches, a line when it changes in a frame (the
fighters' X positions every frame, as the game writes them). Vwunit_finish
-replay writes those words to the player frame by frame, as RAM writes, and
prints what the player keeps of them; this compares that with the words
themselves, every frame: FINISH HIM state, characters, energies, X positions.

  The player also picks the move at that frame, in the game as the replay goes on
  (without its inputs reaching the game), and must not stop a move the game took.
  With --arm on (Build 54) it picks the move at the first frame instead, long
  before the fight, and must start it on the first frame at which the game's
  own state allows it: FINISH HIM (state 3) with one fighter's energy 0, the
  winner the picked fighter (any, for the Mercy) and, for a direct move in a set
  whose windows hold, the fighters' X distance inside the move's window.

  check_replay.py WTUNIT ROMDIR SET [BENCH] [--winner N] [--char C]
                  [--scenario f|m] [--slot S] [--dist D] [--typed on] [--arm on] [--keep DIR]
  (defaults: sim/finish/obj_dir/Vwunit_finish, winner 1, Kano, f, 140)

Needs the set's ROMs and a MAME built from midwunit.cpp (tools/README.md).
"""

import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import finishing_moves as fm  # noqa: E402


def mra_config(sset):
    """the configuration bytes (1056, 1064 from Build 89) of the set's Test MRA"""
    for root, _, files in os.walk(os.path.join(ROOT, "mra")):
        for f in sorted(files):
            if not f.endswith(".mra"):
                continue
            d = open(os.path.join(root, f), "rb").read().decode("utf-8")
            m = re.search(r"<setname>([^<]*)</setname>", d)
            if m and m.group(1) == sset + "_test":
                c = re.search(r'<rom index="1">\s*<part>([0-9A-F ]+)</part>', d)
                return bytes.fromhex(c.group(1).replace(" ", ""))
    raise SystemExit(f"no MRA for {sset}")


def resumes(dump, family, kst):
    """{frame: (r1, r2)}: the fighters' processes' resume addresses (process words 0Eh-0Fh, the
    process in player block words 4-5; None: none), Build 89"""
    umk3 = family == "umk3"
    pb = [kst + (7 if umk3 else 5)]
    pb.append(pb[0] + 0xBB)
    ram, out, by_frame = {}, {}, {}
    for line in open(dump):
        f, w, v = line.split()
        by_frame.setdefault(int(f), []).append((int(w, 16), int(v, 16)))
    for f in range(1, max(by_frame) + 1):
        for w, v in by_frame.get(f, []):
            ram[w] = v
        r = []
        for b in pb:
            q = ram.get(b + 4, 0) | (ram.get(b + 5, 0) << 16)
            if 0x01000000 <= q < 0x01400000:
                q = (q - 0x01000000) >> 4
                r.append(ram.get(q + 0x0E, 0) | (ram.get(q + 0x0F, 0) << 16))
            else:
                r.append(None)
        out[f] = tuple(r)
    return out


def truth(dump, family, kst):
    """{frame: (fh, e1, e2, c1, c2, x1, x2, w1, w2)} (x None: no object; w: 1 when the
    fighter has won a round, the word 0Ch of its block is not 0) from the dump"""
    umk3 = family == "umk3"
    pb1 = kst + (7 if umk3 else 5)
    pb2 = pb1 + 0xBB
    fhv = kst + (0x194 if umk3 else 0x18F)
    ram, out = {}, {}
    by_frame = {}
    for line in open(dump):
        f, w, v = line.split()
        by_frame.setdefault(int(f), []).append((int(w, 16), int(v, 16)))
    for f in range(1, max(by_frame) + 1):
        for w, v in by_frame.get(f, []):
            ram[w] = v

        def obj(pb):
            v = ram.get(pb, 0) | (ram.get(pb + 1, 0) << 16)
            return (v - 0x01000000) >> 4 if 0x01000000 <= v < 0x01400000 else None

        def x(pb):
            o = obj(pb)
            return ram.get(o + 9) if o is not None and o + 9 in ram else None
        out[f] = (ram.get(fhv, 0), ram.get(pb1 + 9, 0), ram.get(pb2 + 9, 0), ram.get(pb1 + 6, 0) & 31,
                  ram.get(pb2 + 6, 0) & 31, x(pb1), x(pb2), int(ram.get(pb1 + 12, 0) != 0), int(ram.get(pb2 + 12, 0) != 0))
    return out


def main():
    a = sys.argv[1:]
    opt = {}
    pos = []
    i = 0
    while i < len(a):
        if a[i].startswith("--"):
            opt[a[i]] = a[i + 1]
            i += 2
        else:
            pos.append(a[i])
            i += 1
    wtunit, romdir, sset = pos[:3]
    bench = pos[3] if len(pos) > 3 else os.path.join(HERE, "obj_dir", "Vwunit_finish")
    winner = int(opt.get("--winner", "1"))
    char = int(opt.get("--char", "0"))
    scen = opt.get("--scenario", "f")
    dist = int(opt.get("--dist", "140"))
    family, kst, table = fm.SETS[sset]
    lua = os.path.join(ROOT, "tools", "lua", "finishing_moves.lua")
    with tempfile.TemporaryDirectory() as tmp:
        cfg = os.path.join(tmp, "cfg.bin")
        open(cfg, "wb").write(mra_config(sset))
        # the move entered at the FINISH HIM: Fatality 1, in the middle of its window
        slot = int(opt.get("--slot", "0"))
        if fm.where(table, char, slot) is None:
            print(f"no such move: {sset} fighter {char} slot {slot} has none (the core answers message 8)")
            return
        lo, hi = fm.gate(table, char, slot)
        dist = int(opt.get("--dist", (max(lo, 30) + min(hi, 310)) // 2))
        prog = fm.rtl_frames(bench, family, kst, table, winner, char, slot, None if opt.get("--typed") else cfg, dist)
        keep = opt.get("--keep", tmp)
        os.makedirs(keep, exist_ok=True)
        dump = os.path.join(keep, "dump.txt")
        env = dict(os.environ, FM_DUMP=dump, FM_SCENARIO=scen, FM_PROG=prog, FM_DIST=str(dist), FM_OUT=keep,
                   FM_KSTATE=f"{kst:x}", FM_UMK3="1" if family == "umk3" else "0", FM_P1=str(char if winner == 1 else 0),
                   FM_P2=str(char if winner == 2 else 0), FM_STAGE="a", FM_WINNER=str(winner), FM_LEAD="0")
        subprocess.run([wtunit, sset, "-rompath", romdir, "-state_directory", tmp, "-nvram_directory", tmp,
                        "-cfg_directory", tmp, "-video", "none", "-sound", "none", "-nothrottle",
                        "-skip_gameinfo", "-autoboot_script", lua], env=env, capture_output=True)
        res = open(os.path.join(keep, "results.txt")).read()
        print("MAME:", " / ".join(l for l in res.split("\n") if l))
        t = truth(dump, family, kst)
        rs = resumes(dump, family, kst)           # Build 89: the fighters' processes, frame by frame
        if opt.get("--arm") == "on":
            # the move is picked on the first frame: the marker line "N fffff 0" moves there
            lines = open(dump).read().split("\n")
            dump = os.path.join(keep, "dump_arm.txt")
            open(dump, "w").write("\n".join(("1 fffff 0" if l.endswith(" fffff 0") else l) for l in lines))
        out = subprocess.run([bench, "-replay", dump, "-kstate", f"{kst:x}", "-table", str(table), "-opt",
                              str(fm.OPT_ORDER[family].index(char)), "-slot", str(slot)] + (["-umk3"] if family == "umk3" else []) +
                             ([] if opt.get("--typed") else ["-cfg", cfg]), capture_output=True, text=True, check=True).stdout
    core = {}
    for line in out.split("\n"):
        v = line.split()
        if v and v[0] == "T":
            core[int(v[1])] = tuple(int(x, 16) for x in v[2:])
    # the player's own run in that game: it picks the move where the harness did and
    # must not stop a move the game takes (FINISH HIM over, out of range: messages 4,
    # 10, 11), and says the game took it (6) when it was a move that the game starts
    infos = [int(l.split()[1]) for l in out.split("\n") if l.startswith("info")]
    ran = sum(1 for l in out.split("\n") if l.startswith("R "))
    took = re.search(r"scenario \S+ \S+ (type\d|revived)", res)
    wrong = []
    if opt.get("--arm") == "on":
        # the first frame the move may play: the game's own state, frame by frame
        sites, _ = fm.parse_direct(mra_config(sset)[15:]) or ({}, False)
        cfgb = mra_config(sset)
        gated = bool(cfgb[15] & fm.FLAG_GATE) and (char, slot) in sites
        lo, hi = fm.gate(table, char, slot)
        # Build 89: the fighters' loops (MRA bytes 1056-1061): a move that is not a charge waits
        # for the loser to stand dizzy, a charge for the winner to have stood in the FINISH HIM
        rd = len(cfgb) >= 1062 and any(cfgb[1056:1062]) and not opt.get("--typed")    # (typed: the bench has no -cfg)
        a_diz = fm.ROM_BIT + ((cfgb[1056] | cfgb[1057] << 8 | (cfgb[1058] & 7) << 16) << 4) if rd else None
        a_stn = fm.ROM_BIT + ((cfgb[1059] | cfgb[1060] << 8 | (cfgb[1061] & 7) << 16) << 4) if rd else None
        chg = fm.charges(fm.core_directs()[table].get((char, slot), ""))
        seen = [False, False]
        want = None
        for f in sorted(t):
            fh, e1, e2, c1, c2, x1, x2, w1, w2 = t[f]
            if fh != 3:
                seen = [False, False]
            elif rd:
                for k in (0, 1):
                    seen[k] = seen[k] or rs[f][k] == a_stn
            if fh != 3 or (e1 == 0) == (e2 == 0):
                continue
            if rd:
                win, los = (1, 0) if e1 == 0 else (0, 1)
                if chg and not seen[win]:
                    continue
                if not chg and rs[f][los] != a_diz:
                    continue
            if slot != fm.MERCY and (c2 if e1 == 0 else c1) != char:
                continue
            if slot == fm.MERCY and not (w1 if e1 == 0 else w2):
                continue                      # Build 61: the game's Mercy needs the loser to have won a round
            if gated and not chg:
                if x1 is None or x2 is None:
                    continue
                s16 = lambda v: v - 65536 if v & 0x8000 else v
                gap = abs(s16(x1) - s16(x2))
                if gap < lo or (hi != 511 and gap > hi):
                    continue
            want = f
            break
        got = next((int(l.split()[1]) for l in out.split("\n") if l.startswith("R ")), None)
        if want != got:
            wrong.append(f"the player started at frame {got}, the game's state allows frame {want}")
        print(f"arm: the move starts at frame {got} (expected {want}); messages {infos}")
    elif took:
        wrong = [m for m in infos if m in (4, 10, 11)]
        if slot != fm.MERCY and 6 not in infos:
            wrong.append("no message 6")
    print(f"player: messages {infos}, {ran} frames played; the game: {took.group(1) if took else 'did not take the move'}"
          + (f"  <- WRONG {wrong}" if wrong else ""))
    names = ("FINISH HIM", "energy 1", "energy 2", "character 1", "character 2", "X 1", "X 2", "rounds won 1", "rounds won 2")
    bad = [0] * 9
    first = {}
    n = 0
    for f in sorted(t):
        for k in range(9):
            if k in (5, 6) and t[f][k] is None:
                continue                      # no object yet
            if core[f][k] != t[f][k]:
                bad[k] += 1
                first.setdefault(k, (f, core[f][k], t[f][k]))
        n += 1
    fh3 = sum(1 for f in t if t[f][0] == 3)
    print(f"{n} frames; FINISH HIM (state 3) for {fh3} of them; the game's energies at the end {t[max(t)][1]:X} {t[max(t)][2]:X}")
    for k in range(9):
        print(f"  {names[k]:12s}: {bad[k]} frames differ" + (f" (first: frame {first[k][0]}, core {first[k][1]:X}, game {first[k][2]:X})" if k in first else ""))
    sys.exit(1 if any(bad) or wrong else 0)


if __name__ == "__main__":
    main()
