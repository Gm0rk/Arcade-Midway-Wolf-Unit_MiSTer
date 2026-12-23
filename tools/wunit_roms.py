#!/usr/bin/env python3
# ============================================================================
#  wunit_roms.py - ROM image and configuration of one set, for simulation
#
#  Builds exactly what Main_MiSTer would send the core for a set's MRA (rom
#  index 0, assembled by the same code mra_gen.py uses) and writes:
#    <out>/<set>.rom   the ROM image (SDRAM from address 0)
#    <out>/<set>.cfg   one "key value" per line: game id, the 8 graphics slot
#                      bytes, the DIP switch default, the year, I/O remap,
#                      where the patched program copy starts (alt, 0: none)
#                      and the Kombat Kode player's state variable
#                      (kode_state, a main RAM word; 0: none) and the CPU
#                      opponent's level word (lvl_word, a main RAM word;
#                      0: none; tools/ai_level.py) and the attract sound's
#                      two units (attract_a0 / attract_w0, attract_a1 /
#                      attract_w1: the word's index in the program ROM and
#                      the word it becomes, hex; 0 0: none; tools/attract_sound.py)
#                      and the Fixed AI Difficulty's call sites (level_site0 to
#                      level_site3: the word's index in the program ROM, hex;
#                      0: none; tools/ai_level.py sites()) and (Build 114, UMK3
#                      family) the palette ring's pointer words (ring, a main
#                      RAM word, hex: where the board charges MAME's penalty;
#                      tools/pal_ring.py, MRA config bytes 1070-1072)
#
#  Usage: wunit_roms.py --mame MAME_SRC --roms ROMDIR [--hbmame DIR] --out DIR set [set...]
#  (--hbmame: the folder with the HBMAME hacks' zips, for umk3p)
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mra_gen  # noqa: E402
import pal_ring  # noqa: E402

YEARS = {"mk3": 1994, "umk3": 1994, "wwfmania": 1995, "openice": 1995, "nbahangt": 1996, "rmpgwt": 1997}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mame", required=True)
    ap.add_argument("--roms", required=True)
    ap.add_argument("--hbmame", help="the hacks' zips (games/hbmame)")
    ap.add_argument("--out", required=True)
    ap.add_argument("sets", nargs="+")
    args = ap.parse_args()

    src = mra_gen.strip_comments(open(os.path.join(args.mame, mra_gen.DRIVER), encoding="utf-8").read())
    romsets = mra_gen.parse_roms(src)
    gamelist = mra_gen.parse_games(src)
    mra_gen.add_hacks(romsets, gamelist)
    games = {g.name: g for g in gamelist}
    files = mra_gen.RomFiles(args.roms, *([args.hbmame] if args.hbmame else []))
    os.makedirs(args.out, exist_ok=True)

    for name in args.sets:
        g = games[name]
        family = g.name if g.parent == "0" else g.parent
        entries, slotmap = mra_gen.rom_layout(romsets[name])
        alt = mra_gen.add_cut_content(entries, slotmap, family, files)
        kst = mra_gen.kode_state(entries, family, files)
        lvl = mra_gen.level_word(entries, family, files)
        img, md5 = mra_gen.assemble(entries, files)
        if img is None:
            raise SystemExit(f"{name}: ROM files missing")
        att = mra_gen.attract_sound.config(bytes(img[mra_gen.PROG_BASE:mra_gen.PROG_BASE + mra_gen.PROG_SIZE])) \
            if family in mra_gen.attract_sound.FAMILIES else bytes(10)
        att_u = [(att[5 * i] | att[5 * i + 1] << 8 | att[5 * i + 2] << 16, att[5 * i + 3] | att[5 * i + 4] << 8)
                 for i in range(2)]
        sit = mra_gen.ai_level.site_config(bytes(img[mra_gen.PROG_BASE:mra_gen.PROG_BASE + mra_gen.PROG_SIZE])) \
            if family in mra_gen.ai_level.SITE_FAMILIES else bytes(12)
        _, dsw, _ = mra_gen.parse_dsw(src, g.input)
        with open(os.path.join(args.out, name + ".rom"), "wb") as f:
            f.write(img)
        with open(os.path.join(args.out, name + ".cfg"), "w") as f:
            f.write(f"game {mra_gen.GAME_IDS[family]}\n")
            f.write("slots " + " ".join(f"{s:02x}" for s in slotmap) + "\n")
            f.write(f"dsw {dsw:04x}\n")
            f.write(f"year {YEARS[family]}\n")
            f.write(f"io_remap {1 if family == 'wwfmania' else 0}\n")
            f.write(f"alt {alt:x}\n")
            f.write(f"kode_state {kst:x}\n")
            f.write(f"lvl_word {lvl:x}\n")
            for i, (a, w) in enumerate(att_u):
                f.write(f"attract_a{i} {a:x}\nattract_w{i} {w:x}\n")
            for i in range(mra_gen.ai_level.MAX_SITES):
                f.write(f"level_site{i} {sit[3 * i] | sit[3 * i + 1] << 8 | sit[3 * i + 2] << 16:x}\n")
            if family == "umk3":
                f.write(f"ring {pal_ring.word(bytes(img[mra_gen.PROG_BASE:mra_gen.PROG_BASE + mra_gen.PROG_SIZE])) | 0x100000:x}\n")
            f.write(f"md5 {md5}\n")
        print(f"{name}: {len(img):#x} bytes, md5 {md5}")


if __name__ == "__main__":
    main()
