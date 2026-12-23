#!/usr/bin/env python3
# ============================================================================
#  trilogy.py - the MRAs for Mortal Kombat Trilogy (Arcade Backport), a hack:
#  RC1 (Build 102) and RC2 (Build 117), named as HBMAME names them (Build
#  122, Gm0rk: "lets update the mra names based on hbmame's naming
#  convention"): "Mortal Kombat Trilogy (Backport, 2026-12-15)" is RC1,
#  "Mortal Kombat Trilogy (Backport, 2026-12-20)" RC2
#
#  A hack of Ultimate Mortal Kombat 3 that brings the console game Mortal
#  Kombat Trilogy to the Wolf Unit. Arcade backport by Steve Gordon (the
#  game's own credits: "ARCADE BACKPORT - STEVE GORDON"; its boot screen
#  reads "REVISION 1.0 RC1"). Build 102, from the hack's own mk3trlgy.zip.
#
#  Two releases, an MRA each, told by U54's CRC in the zip (Build 121, Gm0rk:
#  "if the user wants to use RC1, the should user the umk3 rom from hbmame. if
#  they watn to use rc2, then mk3trlgy.zip is the rom they want to use."):
#    - RC1 reads HBMAME's merged umk3.zip in games/hbmame (Build 119), as the
#      other HBMAME hacks' MRAs do: HBMAME has the set as mk3trlgy, a clone
#      of umk3. 35 files are in the zip's mk3trlgy folder, the 8 it shares
#      with UMK3 (U3-U5, U130-U133, the PIC) in the root
#    - RC2 (Build 117) reads the hack's own mk3trlgy.zip: the same chips
#      under the same names, 33 of the 42 ROMs with other contents, and all
#      that is said below holds for it; the program moved, so it has a cheat
#      table of its own. The hack's kit makes three mk3trlgy.zip, in its
#      output's mister, hbmame and fbneo folders, with the same 42 ROMs; the
#      last two have UMK3's security PIC as well. The MRA is for the mister
#      one (Build 123, Gm0rk: "to make things less confusing for everyone
#      else, lets switch it to the mister version. when people build their
#      own they'll probably take it from the mister folder"), so:
#        - it does not ask for the PIC: its place in the image is zeros. The
#          core never reads it (rtl/wunit_pic.sv works out the PIC's
#          answers); any of the three zips does
#        - games/mame comes first, where the kit's mister folder puts the
#          zip (mister/games/mame), then games/hbmame, then HBMAME's merged
#          umk3.zip, for the day it has RC2
#  Main_MiSTer looks for each part in an MRA's zips in their order, in each
#  by CRC, then by name. RC1's names are those of its zip. RC2's have the
#  folder of a merged set (mk3trlgy/), which no mk3trlgy.zip has: parts are
#  found there by CRC alone, so an RC1 mk3trlgy.zip left in games/mame does
#  not give its files of the same names in place of RC2's in games/hbmame.
#
#  What the set needs, found by running it in a local HBMAME build with the
#  ROM definition below (tools/lua/trilogy_ref.lua measures it):
#    - a 2 MB program (U54 and U63 are 1 MB chips): the CPU runs it from
#      FF000000. The top MB is where every Wolf Unit program is
#      (FF800000-FFFFFFFF, the vectors), the lower MB (FF000000-FF7FFFFF)
#      holds code and data too (30 million reads of it in a 12,000-frame
#      run, from frame 5 on)
#    - eight DCS sound ROMs: U2-U5 (UMK3's U2, MK3's U3-U5 are the same
#      files as UMK3 rev 1.2's) and U6-U9 of its own. The DCS bank register
#      has 11 bits (2048 banks of 4 KB, 8 MB); the game selects banks up to
#      1618 (U8). U9 is all FF
#    - all eight 4 MB graphics slots of the video region (32 MB): U102-U109
#      and U114-U117 of its own, and other contents under UMK3's names in
#      U110-U113, U118-U129
#    - UMK3's security PIC (463), the same main RAM layout as UMK3 at its
#      palette ring (0106A060-0106A0FF), the same inputs and DIP switches
#  42 MB of data does not fit the 32 MB SDRAM under main RAM (0x1F80000),
#  so the core (Build 102) uses a 64 MB or 128 MB SDRAM module's second
#  32 MB for what does not: rtl/sdram.sv sends byte address bit 25 as
#  column bit 9.
#
#  ROM image (MRA rom index 0, byte addresses = SDRAM addresses):
#    0x0000000  program, top MB (CPU FF800000-FFFFFFFF), as every set's
#    0x0100000  DCS U2-U5
#    0x0500000  security PIC (RC2: zeros, Build 123)
#    0x0502000  graphics slots 0-5 (packed 0-5), as UMK3 Plus's six
#    0x1D02000  program, lower MB (CPU FF000000-FF7FFFFF): config bytes
#               1064-1065
#    0x1E02000  program, top MB again, with the Spear Voice Fix patch (MRA
#               <patch>, tools/cut_content.py): config bytes 10-11; the OSD
#               option ran it in place of the first (Build 108); the core
#               always runs it (Build 112)
#    0x1F02000  zeros up to 32 MB (main RAM, 0x1F80000, is cleared after
#               the download)
#    0x2000000  graphics slots 6 and 7 (packed indexes 8 and 9: the second
#               32 MB)
#    0x2800000  DCS U6-U9: config bytes 1066-1067
#    0x2C00000  end (44 MB)
#  The two program MBs come from the two halves of each chip, through MRA
#  <part offset= length=> slices.
#
#  Configuration (rom index 1): UMK3's game id, the slot bytes, the patched
#  copy's place (bytes 10-11, 8 KB units; Build 108: the Spear Voice Fix,
#  Gm0rk: "lets add the scorpion human smoke get over her here fix for mk
#  trilogy"; the voice patch only, the EJB menu stays out), the state
#  variable (bytes 12-13), no finishing move table, flags 0
#  (byte 15), the CPU level word (16-17: OSD Fixed AI Difficulty) and the
#  attract units (18-27: OSD Sound Options, Attract Sound), each found in the
#  program's top MB as in UMK3's (tools/kombat_kodes.py, ai_level.py,
#  attract_sound.py; Build 104, Gm0rk: "Let's start with the easy extras.
#  Leave EJB menu out."); zeros
#  up to byte 1064, then the program's lower MB and U6-U9 (8 KB units, low
#  byte first), byte 1068 bit 0 (the core's other MK3 / UMK3 extras are not
#  on the set yet: Build 105 hides their OSD lines) and bit 1 (Build 110:
#  the set's own Move List, Mortal Kombat Trilogy's pages, Gm0rk: "is there
#  enough room to add the move list screens? Using [MKKomplete's MKT page]
#  for the move lists. Use the MK Trilogy title screen as the background")
#  and a 0: 1070 bytes.
#
#  Usage:
#    trilogy.py --zip ZIP [--out mra] [--regions DIR] [--bench DIR]
#  --zip: HBMAME's merged umk3.zip (RC1) or the hack's mk3trlgy.zip (RC2).
#  The MRA goes in OUT/_alternatives/_Ultimate Mortal Kombat 3 (Build 103).
#  --regions: region dumps of the set from a MAME build that has it
#  (tools/lua/dump_regions.lua), compared with the image as the core sees it.
#  --bench: also writes DIR/mk3trlgy.rom and .cfg for sim/board (RC2:
#  mk3trlgy_rc2.rom and .cfg).
#
#  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
# ============================================================================

import argparse
import os
import re
import sys
import zipfile
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mra_gen  # noqa: E402
import test_mras  # noqa: E402
import finishing_moves  # noqa: E402
import ai_level  # noqa: E402
import attract_sound  # noqa: E402
import kombat_kodes  # noqa: E402
import wolf_cheats  # noqa: E402
import cut_content  # noqa: E402

SET = "mk3trlgy"
PARENT_TITLE = "Ultimate Mortal Kombat 3"      # its _alternatives folder (Build 103)
MERGED = mra_gen.HBMAME_DIR + "umk3.zip"       # HBMAME's merged set, in games/hbmame
OWN = "mk3trlgy.zip"                           # the hack's own zip, in games/mame ...
OWN_HB = mra_gen.HBMAME_DIR + OWN              # ... or in games/hbmame
PIC = "serial_security:pic"
FAMILY = "umk3"

# The set in MAME's terms (the ROM definition of the local HBMAME build it
# was measured in): 2 MB program region, 16 MB DCS region (eight chips),
# 32 MB video region. The CRCs are RC1's; RC2_CRC has RC2's
ROM_DEF = """
ROM_START( mk3trlgy )
	ROM_REGION16_LE( 0x1000000, "dcs", ROMREGION_ERASEFF )
	ROM_LOAD16_BYTE( "l2.0_mortal_kombat_3_u2_ultimate.u2", 0x0000000, 0x100000, CRC(0785c589) SHA1(658790b503019cec03e9b308527b2abc884eabda) )
	ROM_LOAD16_BYTE( "l1_mortal_kombat_3_u3_music_spch.u3", 0x0200000, 0x100000, CRC(856fe411) SHA1(6165ebecfce7500e948d84492ffa19eed7f47091) )
	ROM_LOAD16_BYTE( "l1_mortal_kombat_3_u4_music_spch.u4", 0x0400000, 0x100000, CRC(428a406f) SHA1(e70ec83cd054de0da1e178720ed0035b8887f797) )
	ROM_LOAD16_BYTE( "l1_mortal_kombat_3_u5_music_spch.u5", 0x0600000, 0x100000, CRC(3b98a09f) SHA1(edf1d02a56dcf3349e6b4bb4097acfe7592305f4) )
	ROM_LOAD16_BYTE( "mk3trlgy.u6", 0x0800000, 0x100000, CRC(3fae9bf2) SHA1(de67532436e446f327ee73ecf37de5abf61dfad1) )
	ROM_LOAD16_BYTE( "mk3trlgy.u7", 0x0a00000, 0x100000, CRC(df1e314d) SHA1(1fd5d37e5633f404aba88d6094f90580607bd641) )
	ROM_LOAD16_BYTE( "mk3trlgy.u8", 0x0c00000, 0x100000, CRC(b2df249d) SHA1(0) )
	ROM_LOAD16_BYTE( "mk3trlgy.u9", 0x0e00000, 0x100000, CRC(956bac74) SHA1(0) )

	ROM_REGION16_LE( 0x200000, "maincpu", 0 )
	ROM_LOAD16_BYTE( "mk3trlgy.u54", 0x000000, 0x100000, CRC(e9d50273) SHA1(0) )
	ROM_LOAD16_BYTE( "mk3trlgy.u63", 0x000001, 0x100000, CRC(881ed5db) SHA1(0) )

	ROM_REGION( 0x1009, "serial_security:pic", 0 )
	ROM_LOAD( "463_mk3_ultimate.u64", 0x0000, 0x1009, CRC(4f425218) SHA1(7f26045ed2c9ca94fadcb673ce10f28208aa720e) )

	ROM_REGION( 0x2000000, "video", 0 )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u133_game_rom.u133", 0x0000000, 0x100000, CRC(79b94667) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u132_game_rom.u132", 0x0000001, 0x100000, CRC(13e95228) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u131_game_rom.u131", 0x0000002, 0x100000, CRC(41001e30) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u130_game_rom.u130", 0x0000003, 0x100000, CRC(49379dd7) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u129_game_rom.u129", 0x0400000, 0x100000, CRC(ccce19cf) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u128_game_rom.u128", 0x0400001, 0x100000, CRC(7ea44cdf) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u127_game_rom.u127", 0x0400002, 0x100000, CRC(b152aefc) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u126_game_rom.u126", 0x0400003, 0x100000, CRC(a524170f) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u125_game_rom.u125", 0x0800000, 0x100000, CRC(2eafc5ed) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u124_game_rom.u124", 0x0800001, 0x100000, CRC(7d81d3ee) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u123_game_rom.u123", 0x0800002, 0x100000, CRC(4d99019e) SHA1(0) )
	ROM_LOAD32_BYTE( "l1_mortal_kombat_3_u122_game_rom.u122", 0x0800003, 0x100000, CRC(3c9a55c8) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u121.bin", 0x0c00000, 0x100000, CRC(6aa9e6a2) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u120.bin", 0x0c00001, 0x100000, CRC(ddacb697) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u119.bin", 0x0c00002, 0x100000, CRC(19d63c9b) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u118.bin", 0x0c00003, 0x100000, CRC(26091470) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u117", 0x1000000, 0x100000, CRC(cf2963f1) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u116", 0x1000001, 0x100000, CRC(df05537e) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u115", 0x1000002, 0x100000, CRC(cf593896) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u114", 0x1000003, 0x100000, CRC(7c928441) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u113.bin", 0x1400000, 0x100000, CRC(a375fff3) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u112.bin", 0x1400001, 0x100000, CRC(a9181612) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u111.bin", 0x1400002, 0x100000, CRC(cb0fa37d) SHA1(0) )
	ROM_LOAD32_BYTE( "umk-u110.bin", 0x1400003, 0x100000, CRC(6d9beb26) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u109", 0x1800000, 0x100000, CRC(3c4143f2) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u108", 0x1800001, 0x100000, CRC(a15c6cc6) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u107", 0x1800002, 0x100000, CRC(badcb45e) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u106", 0x1800003, 0x100000, CRC(eca04917) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u105", 0x1c00000, 0x100000, CRC(8fb7bf4e) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u104", 0x1c00001, 0x100000, CRC(a1604083) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u103", 0x1c00002, 0x100000, CRC(e114be49) SHA1(0) )
	ROM_LOAD32_BYTE( "mk3trlgy.u102", 0x1c00003, 0x100000, CRC(77fc3f35) SHA1(0) )
ROM_END
"""

# Build 117: the chips whose contents are others in RC2
RC2_CRC = {
    "mk3trlgy.u54": "b4af27b0",
    "mk3trlgy.u63": "f8bc5fda",
    "l1_mortal_kombat_3_u129_game_rom.u129": "a8b41803",
    "l1_mortal_kombat_3_u128_game_rom.u128": "b410d72f",
    "l1_mortal_kombat_3_u127_game_rom.u127": "bd985be7",
    "l1_mortal_kombat_3_u126_game_rom.u126": "e7c32cf4",
    "l1_mortal_kombat_3_u125_game_rom.u125": "9a52227e",
    "l1_mortal_kombat_3_u124_game_rom.u124": "5c750ebc",
    "l1_mortal_kombat_3_u123_game_rom.u123": "f0ab88a8",
    "l1_mortal_kombat_3_u122_game_rom.u122": "9b87cdac",
    "umk-u121.bin": "cc4b95db",
    "umk-u120.bin": "1c8144cd",
    "umk-u119.bin": "5f10c543",
    "umk-u118.bin": "de0c4488",
    "mk3trlgy.u117": "685f439b",
    "mk3trlgy.u116": "c01ad967",
    "mk3trlgy.u115": "690c7ee9",
    "mk3trlgy.u114": "03833589",
    "umk-u113.bin": "99d74a1e",
    "umk-u112.bin": "b5a46488",
    "umk-u111.bin": "a87523c8",
    "umk-u110.bin": "0038f205",
    "mk3trlgy.u109": "cba21901",
    "mk3trlgy.u108": "3865b501",
    "mk3trlgy.u107": "ce026271",
    "mk3trlgy.u106": "61b0e9da",
    "mk3trlgy.u105": "bd7b9467",
    "mk3trlgy.u104": "5160673f",
    "mk3trlgy.u103": "16b519a5",
    "mk3trlgy.u102": "389e6c48",
    "l2.0_mortal_kombat_3_u2_ultimate.u2": "4bcc5351",
    "mk3trlgy.u6": "74450131",
    "mk3trlgy.u7": "4636f7e8",
}


class Release:
    def __init__(self, name, date_, crc, cheats, bench, zips, note, pic=True, folder=""):
        self.title = f"Mortal Kombat Trilogy (Backport, {date_})"      # HBMAME's title
        self.name = name
        self.crc = crc              # {chip: CRC} where it is not ROM_DEF's
        self.cheats = cheats        # its table in wolf_cheat_data.py
        self.bench = bench          # --bench file name
        self.zips = zips            # the MRA's zips, in the order they are tried
        self.note = note            # the MRA's comment on them
        self.pic = pic              # the MRA has the security PIC's file (Build 123: not RC2's)
        self.folder = folder        # put before the MRA's part names ("": the zip's names)

    def rom_def(self):
        def sub(m):
            crc = self.crc.get(m.group(1))
            return f'"{m.group(1)}"{m.group(2)}CRC({crc}) SHA1(0)' if crc else m.group(0)
        return re.sub(r'"([^"]+)"([^"\n]*?)CRC\([0-9a-f]{8}\) SHA1\([0-9a-f]+\)', sub, ROM_DEF)


RELEASES = [Release("RC1", "2026-12-15", {}, "mk3trlgy", "mk3trlgy", MERGED,
                    "HBMAME set: the zip goes in games/hbmame, not games/mame"),
            Release("RC2", "2026-12-20", RC2_CRC, "mk3trlgy_rc2", "mk3trlgy_rc2", "|".join((OWN, OWN_HB, MERGED)),
                    "the mk3trlgy.zip the hack's kit makes (the one in its mister folder): games/mame or games/hbmame",
                    pic=False, folder="mk3trlgy/")]

MB = 0x100000
PROG_LO = 0x1D02000          # the program's lower MB
ALT = 0x1E02000              # Build 108: the top MB again, patched (Spear Voice Fix)
HIGH = 0x2000000             # the SDRAM's second 32 MB
SND_HI = 0x2800000           # DCS U6-U9
IMAGE_END = 0x2C00000
LOW_SLOTS = 6                # graphics slots under main RAM; the rest go to HIGH
CFG_LEN = 1070


def zip_names(zpath):
    with zipfile.ZipFile(zpath) as z:
        return {"%08x" % i.CRC: i.filename for i in z.infolist()}


def romset(rel, zpath=None):
    """The set's regions; with a zip, each file under its name there (a
    merged set has the clone's own files in a folder)"""
    rs = mra_gen.parse_roms(mra_gen.strip_comments(rel.rom_def()))[SET]
    if not rel.pic:
        del rs.regions[PIC]
        rs.order.remove(PIC)
    if zpath:
        names = zip_names(zpath)
        for reg in rs.regions.values():
            for ld in reg.loads:
                ld.name = names.get(ld.crc, ld.name)
    return rs


def release_of(zpath):
    """The release a zip holds, by its U54 (half of the program)"""
    crcs = zip_names(zpath)
    for rel in RELEASES:
        if romset(rel).regions["maincpu"].loads[0].crc in crcs:
            return rel
    raise SystemExit(f"{zpath}: not a release this tool knows (" + ", ".join(r.name for r in RELEASES) + ")")


def spear_patches(top):
    """Build 108: the Spear Voice Fix's (offset, bytes) runs for the
    program's top MB (tools/cut_content.py), checked to be found"""
    try:
        return cut_content.runs(cut_content.trilogy_patches(bytes(top)))
    except cut_content.NoMatch as e:
        raise SystemExit(f"{SET}: Spear Voice Fix: {e}")


def layout(rs, patches=()):
    """(entries, slotmap): the image above, as MRA entries. patches: the
    Spear Voice Fix's runs (Build 108; none: no patched copy, as the first
    pass that reads the top MB to find them)"""
    regs = rs.regions
    entries = []
    prog = regs["maincpu"]
    lo = [l for l in prog.loads if l.offset == 0][0]
    hi = [l for l in prog.loads if l.offset == 1][0]
    half = lo.length // 2                        # 512 KB of each chip per program MB
    entries.append(("comment", "program, top MB (CPU FF800000-FFFFFFFF): the upper half of each chip"))
    entries.append(("interleave", 16, [(lo, 0, half, half), (hi, 1, half, half)]))

    dcs = regs["dcs"]
    chip = {l.offset // (2 * MB): l for l in dcs.loads}
    entries.append(("comment", "DCS sound ROMs U2-U5"))
    for n in range(4):
        entries.append(("file", chip[n], None))

    if PIC in regs:
        entries.append(("comment", "security PIC"))
        pic = regs[PIC].loads[0]
        entries.append(("file", pic, None))
        entries.append(("fill", 0x00, mra_gen.PIC_SIZE - pic.length))
    else:                                        # Build 123: RC2
        entries.append(("comment", "the security PIC's place: zeros, the core does not read it"))
        entries.append(("fill", 0x00, mra_gen.PIC_SIZE))

    gfx = regs["video"]
    slotmap = [0xFF] * 8

    def slot_entries(s):
        base = s * mra_gen.GFX_SLOT
        quad = sorted([l for l in gfx.loads if base <= l.offset < base + mra_gen.GFX_SLOT], key=lambda l: l.offset)
        assert len(quad) == 4 and all(l.length == MB and l.offset == base + k for k, l in enumerate(quad))
        return [("interleave", 32, [(l, k) for k, l in enumerate(quad)])]

    entries.append(("comment", f"graphics slots 0-{LOW_SLOTS - 1}"))
    for s in range(LOW_SLOTS):
        slotmap[s] = s
        entries += slot_entries(s)
    end = mra_gen.GFX_BASE + LOW_SLOTS * mra_gen.GFX_SLOT
    assert end == PROG_LO
    entries.append(("comment", "program, lower MB (CPU FF000000-FF7FFFFF): the lower half of each chip"))
    entries.append(("interleave", 16, [(lo, 0, 0, half), (hi, 1, 0, half)]))
    zeros = PROG_LO + MB
    if patches:
        assert zeros == ALT
        entries.append(("comment", "program, top MB again, patched below: the core runs it (Spear Voice Fix)"))
        entries.append(("interleave", 16, [(lo, 0, half, half), (hi, 1, half, half)]))
        for off, data in patches:
            entries.append(("patch", ALT + off, data))
        zeros = ALT + MB
    entries.append(("comment", "zeros up to 32 MB (main RAM is at 0x1F80000)"))
    entries.append(("fill", 0x00, HIGH - zeros))
    entries.append(("comment", "graphics slots 6 and 7, in the SDRAM's second 32 MB (64 MB or 128 MB module)"))
    for s in range(LOW_SLOTS, 8):
        slotmap[s] = 8 + (s - LOW_SLOTS)
        entries += slot_entries(s)
    entries.append(("comment", "DCS sound ROMs U6-U9"))
    for n in range(4, 8):
        entries.append(("file", chip[n], None))
    return entries, slotmap


def extras(top):
    """Build 104: the state variable, the CPU level word and the attract units
    of the program's top MB (the code is UMK3's there), each checked to be
    found"""
    kst = kombat_kodes.state_var(top)
    lvl = ai_level.scan(top)
    att = attract_sound.config(top)
    if not kst or not lvl or not any(att):
        raise SystemExit(f"{SET}: state {kst}, level word {lvl}, attract units {att.hex()}: not all found")
    return kst, lvl, att


def config(rel, slotmap, top, alt):
    kst, lvl, att = extras(top)
    cfg = [mra_gen.GAME_IDS[FAMILY]] + slotmap + [0xFF]
    cfg += [(alt >> 13) & 0xFF, alt >> 21]       # 10-11 the patched copy (Build 108; 0: none)
    cfg += [kst & 0xFF, kst >> 8]                # 12-13 the state variable (Fixed AI Difficulty: off in attract mode)
    cfg += [0]                                   # 14 no finishing move table
    cfg += [0 if wolf_cheats.CHEATS.get(rel.cheats) else finishing_moves.FLAG_NOCHEAT]   # 15
    cfg += [lvl & 0xFF, lvl >> 8]                # 16-17 the CPU level word
    cfg += list(att)                             # 18-27 the attract units
    cfg += [0] * (1064 - len(cfg))
    # 1068: bit 0 the core's other extras are not on the set, bit 1 (Build
    # 110) its own Move List (tools/move_list.py, pages 92-126)
    cfg += [(PROG_LO >> 13) & 0xFF, PROG_LO >> 21, (SND_HI >> 13) & 0xFF, SND_HI >> 21, 0x03, 0]
    assert len(cfg) == CFG_LEN
    return cfg


def gfx_addr(packed):
    return mra_gen.GFX_BASE + packed * mra_gen.GFX_SLOT if packed < 8 else HIGH + (packed - 8) * mra_gen.GFX_SLOT


def check_image(img, slotmap, regions, entries=()):
    """The image as the core reads it against MAME's regions; with patch
    entries (Build 108), the copy at ALT must be the top MB with exactly
    those written over it"""
    err = []
    if len(img) != IMAGE_END:
        err.append(f"image is {len(img):#x} bytes, not {IMAGE_END:#x}")
    prog = regions["maincpu"]
    if img[0:MB] != prog[MB:2 * MB]:
        err.append("program top MB differs")
    if img[PROG_LO:PROG_LO + MB] != prog[0:MB]:
        err.append("program lower MB differs")
    pats = [e for e in entries if e[0] == "patch"]
    zeros = PROG_LO + MB
    if pats:
        want = bytearray(prog[MB:2 * MB])
        for e in pats:
            if not ALT <= e[1] < e[1] + len(e[2]) <= ALT + MB:
                err.append(f"patch at {e[1]:#x} outside the copy")
                continue
            want[e[1] - ALT:e[1] - ALT + len(e[2])] = e[2]
        if img[ALT:ALT + MB] != want:
            err.append("patched program copy differs")
        if want == prog[MB:2 * MB]:
            err.append("patched program copy has no change")
        zeros = ALT + MB
    if any(img[zeros:0x1F80000]):
        err.append("data between the program and main RAM")
    dcs = regions["dcs"]
    for n in range(8):
        a = mra_gen.DCS_BASE + n * MB if n < 4 else SND_HI + (n - 4) * MB
        if bytes(img[a:a + MB]) != bytes(dcs[n * 2 * MB:(n + 1) * 2 * MB:2]):
            err.append(f"DCS U{n + 2} differs")
    pic = regions.get(PIC, bytes(mra_gen.PIC_SIZE))      # none (RC2): zeros
    if img[mra_gen.PIC_BASE:mra_gen.PIC_BASE + len(pic)] != pic:
        err.append("PIC differs")
    gfx = regions["video"]
    for s in range(8):
        a = gfx_addr(slotmap[s])
        if img[a:a + mra_gen.GFX_SLOT] != gfx[s * mra_gen.GFX_SLOT:(s + 1) * mra_gen.GFX_SLOT]:
            err.append(f"graphics slot {s} differs")
    if any(img[0x1F80000:HIGH]):
        err.append("data where main RAM is")
    return err


def write_mra(rel, path, entries, slotmap, md5, top, alt):
    names, pad, players = mra_gen.LAYOUTS["mk3"]
    L = ["<misterromdescription>"]
    L.append(f"\t<name>{mra_gen.xml_escape(rel.title)}</name>")
    L.append(f"\t<mratimestamp>{date.today():%Y%m%d}</mratimestamp>")
    L.append(f"\t<setname>{SET}</setname>")
    L.append("\t<year>1996</year>")
    L.append("\t<manufacturer>Midway</manufacturer>")
    L.append(f"\t<category>{mra_gen.CATEGORIES[FAMILY]}</category>")
    L.append(f"\t<rbf>{mra_gen.RBF}</rbf>")
    L.append(f"\t<remark>{players} players</remark>")
    L.append(f"\t<!-- Arcade backport of Mortal Kombat Trilogy to the Wolf Unit, {rel.name}: Steve Gordon (the game's credits). -->")
    L.append("\t<!-- Needs a 64 MB or 128 MB SDRAM module: the set is 44 MB in the core. -->")
    bnames = names + ["Start", "Coin", "Test", "Pause"]
    bdef = pad.split(",") + ["Start", "Select", "-", "-"]
    L.append(f'\t<buttons names="{",".join(bnames)}" default="{",".join(bdef)}"/>')
    L.append("\t<romstruct>")
    L.append("0x0000000 program, top MB (CPU FF800000-FFFFFFFF)")
    L.append("0x0100000 DCS sound ROMs U2-U5 (MAME region bytes 0, 2, 4, ...)")
    L.append("0x0500000 security PIC (8 KB)" if rel.pic else "0x0500000 zeros (the security PIC's place, 8 KB)")
    L.append("0x0502000 graphics slots 0-5 (4 MB each)")
    L.append(f"0x{PROG_LO:07X} program, lower MB (CPU FF000000-FF7FFFFF)")
    if alt:
        L.append(f"0x{alt:07X} program, top MB again, with the Spear Voice Fix patch (the core runs it)")
    L.append(f"0x{(alt or PROG_LO) + MB:07X} zeros up to 32 MB (main RAM)")
    L.append(f"0x{HIGH:07X} graphics slots 6 and 7 (the SDRAM's second 32 MB)")
    L.append(f"0x{SND_HI:07X} DCS sound ROMs U6-U9")
    L.append("\t</romstruct>")
    cfg = config(rel, slotmap, top, alt)
    L.append('\t<rom index="1">')
    L.append("\t\t<part>" + " ".join(f"{b:02X}" for b in cfg[:28]) + "</part>")
    L.append(f'\t\t<part repeat="0x{1064 - 28:X}">00</part>')
    L.append("\t\t<part>" + " ".join(f"{b:02X}" for b in cfg[1064:]) + "</part>")
    L.append("\t</rom>")
    L.append(f"\t<!-- {rel.note} -->")
    L.append(f'\t<rom index="0" zip="{rel.zips}" md5="{md5}">')
    for e in entries:
        L += mra_gen.entry_xml(e)
    L.append("\t</rom>")
    L.append(f'\t<nvram index="2" size="{mra_gen.NVRAM_SIZE}"/>')
    # Build 104: UMK3 rev 1.2's cheats that fit the set (tools/wolf_cheat_data.py)
    L += wolf_cheats.mra_lines(rel.cheats, top)
    L.append("</misterromdescription>")
    text = "\n".join(L) + "\n"
    if test_mras.this_copy_is_test():
        text = test_mras.to_test(text.encode("utf-8")).decode("utf-8")
        path = test_mras.file_to_test(path)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="\r\n") as f:
        f.write(text)
    return path


def main():
    ap = argparse.ArgumentParser(description="the Mortal Kombat Trilogy (Backport) MRAs")
    ap.add_argument("--zip", required=True, help="HBMAME's merged umk3.zip (RC1) or the hack's mk3trlgy.zip (RC2)")
    ap.add_argument("--out", default="mra", help="MRA folder")
    ap.add_argument("--regions", metavar="DIR", help="region dumps from a MAME build that has the set")
    ap.add_argument("--bench", metavar="DIR", help="write mk3trlgy.rom / .cfg for sim/board")
    args = ap.parse_args()

    rel = release_of(args.zip)
    rs = romset(rel, args.zip)
    files = mra_gen.RomFiles(os.path.dirname(os.path.abspath(args.zip)))
    # Build 108: the top MB first, for the Spear Voice Fix's patches, then
    # the image with the patched copy
    entries, slotmap = layout(rs)
    img, md5 = mra_gen.assemble(entries, files)
    if img is None:
        raise SystemExit("ROM files missing from " + args.zip)
    entries, slotmap = layout(rs, spear_patches(img[0:MB]))
    img, md5 = mra_gen.assemble(entries, files)
    errs = check_image(img, slotmap, mra_gen.build_regions(rs, files), entries)
    errs += mra_gen.check_zip(entries, args.zip)
    if args.regions:
        dumps = mra_gen.load_region_dumps(args.regions, SET)
        if dumps is None:
            errs.append("no MAME region dump")
        else:
            if not rel.pic:
                dumps.pop(PIC, None)
            errs += ["MAME dump: " + e for e in check_image(img, slotmap, dumps, entries)]
    for reg in rs.regions.values():              # checked under the zip's names; the MRA's from here
        for ld in reg.loads:
            ld.name = rel.folder + ld.name
    # Build 103: with the UMK3 alternatives (Gm0rk: "move the MK Trilogy mra
    # into _alternatives/_Ultimate Mortal Kombat 3")
    path = write_mra(rel, os.path.join(args.out, "_alternatives", mra_gen.folder_name(PARENT_TITLE),
                                       mra_gen.file_name(rel.title) + ".mra"), entries, slotmap, md5, bytes(img[0:MB]), ALT)
    if args.bench:
        os.makedirs(args.bench, exist_ok=True)
        with open(os.path.join(args.bench, rel.bench + ".rom"), "wb") as f:
            f.write(img)
        with open(os.path.join(args.bench, rel.bench + ".cfg"), "w") as f:
            f.write(f"game {mra_gen.GAME_IDS[FAMILY]}\n")
            f.write("slots " + " ".join(f"{s:02x}" for s in slotmap) + "\n")
            kst, lvl, att = extras(bytes(img[0:MB]))
            f.write(f"dsw fd7d\nyear 1994\nio_remap 0\nalt {ALT:x}\nkode_state {kst:x}\nlvl_word {lvl:x}\n")
            units = [att[k:k + 5] for k in (0, 5)]
            for k, u in enumerate(units):
                f.write(f"attract_a{k} {u[0] | u[1] << 8 | u[2] << 16:x}\nattract_w{k} {u[3] | u[4] << 8:x}\n")
            f.write(f"prog_lo {PROG_LO:x}\nsnd_hi {SND_HI:x}\nmd5 {md5}\n")
    print(f"{SET} {rel.name} slots " + " ".join(f"{s:02x}" for s in slotmap) + f" {md5} "
          + ("OK" if not errs else "FAIL: " + "; ".join(errs)) + f"  {path}")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
