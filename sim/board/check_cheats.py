#!/usr/bin/env python3
"""The cheat engine on the whole board (Verilator, sim/board/obj_dir/Vsim_top).

  check_cheats.py ROMDIR [--tb sim/board/obj_dir/Vsim_top] [--keep DIR]

ROMDIR holds the sets' simulation images (tools/wunit_roms.py: mk3, rmpgwt).
Five runs, each checked against what rtl/wunit_cheat.sv says:

  poke    Rampage, real cheats (tools/wolf_cheats.py): four one-shot cheats go in,
          then the same four with two held ones (nothing fires again), then two of
          them (nothing), then all four again (the two that were left out fire),
          an empty transfer, all four again (all fire): 10 writes. The testbench
          checks every write's word in the SDRAM and in the RAM cache.
  held    MK3: from frame 115 the game loops on four words of main RAM
          (0x10BA5A-0x10BA5D) until the last one, 0x10BA5D, is not 0. A held unit
          on it (mask 0x0300, data 0x0100) goes in at frame 120 with the cheats
          switched off until frame 130 (as with a test menu selected): the loop
          goes on with the game's own words; when they come back, the first read
          of the word has the cheat's bits (and the rest the game's) and the loop
          ends.
  rom     MK3: units on a program ROM word that is only fetched (0xFF81947) and one
          that is only read as data (0xFF81A17, a table): fetches get the changed
          word, the data reads the ROM's own.
  attract MK3: the attract units (the MRA's config bytes 18-27; OSD Sound Options,
          Attract Sound Always On) on the same two words, switched on at frame 2:
          before it every read is the ROM's own; from it a fetch of the first word
          gets the new word whole, a fetch of the second (a table, only read as
          data) and its data reads the ROM's own; the other words are the ROM's.
          The units come from the set's .cfg (tools/wunit_roms.py) for the real
          site (MK3's DSJ, word 0x1673F; checked to be the one the cfg has).
  stage   MK3: Stage Order: Random (Build 87) on a word the boot's RAM clear fetches
          over and over (0xFF81947, MOVE A0,*A1+ in a DSJS loop), as a one-word site
          (kind 1, A0) from frame 2: before it every fetch is the ROM's own; from it
          every fetch is MOVK stage,A0 or CLR A0 for a stage of MK3's list, never the
          one before, and most stages come up; data reads and the other words are the
          ROM's own. Then the three words of the loop's MOVI 18000h,A2 (0xFF81944) as
          a kind 0 site from frame 0: MOVI stage,A2 / the stage / NOP.
"""
import argparse, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import wolf_cheats  # noqa: E402

fails = 0


def check(cond, msg):
    global fails
    if not cond:
        fails += 1
        if fails <= 30:
            print('FAIL:', msg)


def run(tb, romdir, setname, out, frames, args):
    os.makedirs(out, exist_ok=True)
    p = subprocess.run([tb, romdir, setname, out, str(frames)] + args, capture_output=True, text=True)
    return p.returncode, p.stderr


def write(path, units):
    with open(path, 'w') as f:
        f.write('\n'.join(units) + ('\n' if units else ''))


def rom_word(romdir, setname, wa):
    with open(os.path.join(romdir, setname + '.rom'), 'rb') as f:
        f.seek((wa - 0xFF80000) * 2)
        b = f.read(2)
    return b[0] | b[1] << 8


def reads(path):
    for line in open(path):
        p = line.split()
        yield int(p[0][1:]), int(p[1], 16), int(p[3], 16), int(p[4], 16), (int(p[6], 16) if len(p) > 6 else None)


def poke(tb, romdir, tmp):
    names = ['Finish this Round Now!', 'P1 Become V.E.R.N. Now!', 'P2 Become V.E.R.N. Now!', 'P3 Become V.E.R.N. Now!']
    four = wolf_cheats.units_of('rmpgwt', names)
    held = wolf_cheats.units_of('rmpgwt', names + ['P1 Infinite Lives', 'P2 Infinite Lives'])
    two = wolf_cheats.units_of('rmpgwt', [names[1], names[3]])
    files = {}
    for n, u in (('four', four), ('held', held), ('two', two), ('empty', [])):
        files[n] = os.path.join(tmp, n + '.txt')
        write(files[n], u)
    rc, err = run(tb, romdir, 'rmpgwt', os.path.join(tmp, 'poke'), 30,
                  ['-cheat', '8:' + files['four'], '-cheat', '12:' + files['held'], '-cheat', '16:' + files['two'],
                   '-cheat', '20:' + files['four'], '-cheat', '24:' + files['empty'], '-cheat', '26:' + files['four']])
    got = [l for l in err.splitlines() if ': poke word' in l]
    frames = [int(l.split(':')[0].split()[1]) for l in got]
    check(rc == 0, f'poke: the testbench reported a wrong write (exit {rc})')
    check(frames == [8] * 4 + [20] * 2 + [26] * 4, f'poke: writes in frames {frames}, wanted 4 at 8, 2 at 20, 4 at 26')
    check('pokes: 10 written, SDRAM right 10,' in err, 'poke: summary ' + [l for l in err.splitlines() if l.startswith('pokes:')][0:1].__str__())
    check('cache wrong 0' in err, 'poke: cache line wrong')
    print('poke: ' + ([l for l in err.splitlines() if l.startswith('pokes:')] or ['no summary'])[0])


def held(tb, romdir, tmp):
    # From frame 115 MK3 sits in a loop that reads four words of main RAM (0x10BA5A-0x10BA5D,
    # 13440 reads a frame, the same values every time) until the fourth, 0x10BA5D (0), is
    # not 0. The unit sets two of its bits, so the loop ends on the first read that has
    # the cheat. It goes in at frame 120 with the cheats switched off (as with a test menu
    # selected) until frame 130: the loop must go on with the game's own words; when
    # they come back on (frame 131) the loop's next read of the word has the cheat's bits.
    u = os.path.join(tmp, 'held_unit.txt')
    write(u, [wolf_cheats.unit_hex(0x10BA5D, 0x0100, 0x0300, False)])
    log = os.path.join(tmp, 'held.log')
    rc, err = run(tb, romdir, 'mk3', os.path.join(tmp, 'held'), 133,
                  ['-cheat', '120:' + u, '-cheatmenu', '120:130', '-rdlog', log, '10BA5A', '10BA5D', '118', '133'])
    check('1 units: engine holds 1' in err, 'held: the engine did not take the unit')
    off = on = 0
    per_frame = {}
    for f, wa, pc, d, ram in reads(log):
        per_frame[f] = per_frame.get(f, 0) + 1
        if f <= 130:
            off += 1
            check(d == ram, f'held: cheats off, frame {f}: word {wa:06X} read {d:04X}, the game has {ram:04X}')
        elif wa == 0x10BA5D:
            on += 1
            check((d & 0x0300) == 0x0100 and (d & ~0x0300) == (ram & ~0x0300), f'held: frame {f}: read {d:04X}, game {ram:04X}')
        else:
            check(d == ram, f'held: word {wa:06X} read {d:04X}, the game has {ram:04X}')
    full = [f for f in range(118, 131) if per_frame.get(f, 0) > 13000]
    check(len(full) == 13, f'held: the loop did not run through frames 118-130 with the cheats off ({per_frame})')
    check(on >= 1, 'held: no read with the cheats back on')
    check(sum(n for f, n in per_frame.items() if f >= 132) == 0, f'held: the loop went on after the cheat came back ({per_frame})')
    print(f'held: {off} reads with the cheats off (all the game\'s own), {on} read of the word with them on (the loop ended: {per_frame.get(131, 0)} reads in frame 131)')


def rom(tb, romdir, tmp):
    fetched, table = 0xFF81947, 0xFF81A17
    of, ot = rom_word(romdir, 'mk3', fetched), rom_word(romdir, 'mk3', table)
    wf, wt = (of ^ 0x0001) & 0x0001, (ot ^ 0x00FF) & 0x00FF
    u = os.path.join(tmp, 'rom_units.txt')
    write(u, [wolf_cheats.unit_hex(fetched, wf, 0x0001, False), wolf_cheats.unit_hex(table, wt, 0x00FF, False)])
    log = os.path.join(tmp, 'rom.log')
    rc, err = run(tb, romdir, 'mk3', os.path.join(tmp, 'rom'), 4,
                  ['-cheat', '0:' + u, '-rdlog', log, 'FF81940', 'FF81A20', '1', '4'])
    nf = nd = 0
    for f, wa, pc, d, _ in reads(log):
        fetch = ((wa - (pc >> 4)) & 0x7FFFF) < 3
        orig = {fetched: of, table: ot}.get(wa)
        if orig is None:
            continue
        if fetch:
            nf += 1
            want = (orig & ~1) | wf if wa == fetched else (orig & ~0xFF) | wt
            check(d == want, f'rom: fetch of {wa:07X}: read {d:04X}, wanted {want:04X}')
        else:
            nd += 1
            check(d == orig, f'rom: data read of {wa:07X} (PC {pc:08X}): read {d:04X}, ROM has {orig:04X}')
    check(nf > 100, f'rom: only {nf} fetches of the patched word')
    check(nd > 0, 'rom: no data read of the table word')
    print(f'rom: {nf} fetches, {nd} data reads of the two words')


def attract(tb, romdir, tmp):
    fetched, table = 0xFF81947, 0xFF81A17
    of, ot = rom_word(romdir, 'mk3', fetched), rom_word(romdir, 'mk3', table)
    wf, wt = of ^ 0x0001, ot ^ 0x00FF
    log = os.path.join(tmp, 'attract.log')
    arg = f'2:{fetched - 0xFF80000:X}:{wf:X}:{table - 0xFF80000:X}:{wt:X}'
    rc, err = run(tb, romdir, 'mk3', os.path.join(tmp, 'attract'), 4,
                  ['-attract', arg, '-rdlog', log, 'FF81940', 'FF81A20', '1', '4'])
    check(rc == 0, f'attract: the testbench failed (exit {rc})')
    nf = nd = nb = 0
    for f, wa, pc, d, _ in reads(log):
        fetch = ((wa - (pc >> 4)) & 0x7FFFF) < 3
        orig = rom_word(romdir, 'mk3', wa)
        if wa == fetched and fetch and f >= 2:
            nf += 1
            check(d == wf, f'attract: frame {f}, fetch of {wa:07X}: read {d:04X}, wanted {wf:04X}')
        elif f < 2 and wa == fetched and fetch:
            nb += 1
            check(d == orig, f'attract: frame {f} (before): fetch of {wa:07X} read {d:04X}, the ROM has {orig:04X}')
        else:
            nd += 1
            check(d == orig, f'attract: frame {f}, read of {wa:07X} (PC {pc:08X}): {d:04X}, the ROM has {orig:04X}')
    check(nf > 100, f'attract: only {nf} fetches of the first word after frame 2')
    check(nb > 0, 'attract: no fetch of the first word before frame 2')
    check(nd > 0, 'attract: no other reads')
    # the cfg's own unit is MK3 2.1's DSJ: 0D80 becomes C000 (tools/attract_sound.py)
    cfg = dict(l.split() for l in open(os.path.join(romdir, 'mk3.cfg')) if len(l.split()) == 2)
    check(int(cfg['attract_a0'], 16) == 0x1673F and int(cfg['attract_w0'], 16) == 0xC000
          and rom_word(romdir, 'mk3', 0xFF80000 + 0x1673F) == 0x0D80, 'attract: the set\'s cfg unit is not the DSJ')
    print(f'attract: {nb} fetches before frame 2 and {nf} after (the new word), {nd} other reads (the ROM\'s own)')


MK3_STAGES = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0xA, 0xB, 0x12]


def stage(tb, romdir, tmp):
    site = 0xFF81947
    log = os.path.join(tmp, 'stage.log')
    rc, err = run(tb, romdir, 'mk3', os.path.join(tmp, 'stage'), 4,
                  ['-stage', f'2:{site - 0xFF80000:X}:1:0:0', '-rdlog', log, 'FF81940', 'FF81A20', '0', '4'])
    check(rc == 0, f'stage: the testbench failed (exit {rc})')
    nb = nf = nd = 0
    last, repeats, seen = None, 0, set()
    for f, wa, pc, d, _ in reads(log):
        fetch = ((wa - (pc >> 4)) & 0x7FFFF) < 3
        orig = rom_word(romdir, 'mk3', wa)
        if wa == site and fetch and f >= 2:
            nf += 1
            st = 0 if d == 0x5600 else ((d >> 5) & 31) if (d & 0xFC1F) == 0x1800 else None
            check(st in MK3_STAGES, f'stage: frame {f}, fetch of {wa:07X}: {d:04X} is not MOVK stage,A0 / CLR A0 of a stage')
            repeats += st == last
            last = st
            seen.add(st)
        elif wa == site and fetch:
            nb += 1
            check(d == orig, f'stage: frame {f} (before): fetch of {wa:07X} read {d:04X}, the ROM has {orig:04X}')
        else:
            nd += 1
            check(d == orig, f'stage: frame {f}, read of {wa:07X} (PC {pc:08X}): {d:04X}, the ROM has {orig:04X}')
    check(nf > 100, f'stage: only {nf} fetches of the site after frame 2')
    check(nb > 0, 'stage: no fetch of the site before frame 2')
    check(repeats == 0, f'stage: {repeats} fetches gave the stage of the one before')
    check(len(seen) >= 12, f'stage: only {len(seen)} of the 13 stages came up')
    # kind 0 on the MOVI 18000h,A2 (09E2 8000 0001): MOVI stage,A2 / stage / NOP
    movi = 0xFF81944
    check([rom_word(romdir, 'mk3', movi + k) for k in range(3)] == [0x09E2, 0x8000, 0x0001], 'stage: the MOVI is not where it was')
    log0 = os.path.join(tmp, 'stage0.log')
    rc, err = run(tb, romdir, 'mk3', os.path.join(tmp, 'stage0'), 2,
                  ['-stage', f'0:{movi - 0xFF80000:X}:0:2:0', '-rdlog', log0, 'FF81940', 'FF81946', '0', '2'])
    check(rc == 0, f'stage kind 0: the testbench failed (exit {rc})')
    words = {}
    for f, wa, pc, d, _ in reads(log0):
        if ((wa - (pc >> 4)) & 0x7FFFF) < 3 and movi <= wa <= movi + 2:
            words.setdefault(wa - movi, []).append(d)
    w0, w1, w2 = words.get(0, []), words.get(1, []), words.get(2, [])
    check(w0 and all(d == 0x09C2 for d in w0), f'stage kind 0: word 0 fetched as {[hex(d) for d in w0]}')
    check(w1 and all(d in MK3_STAGES for d in w1), f'stage kind 0: word 1 fetched as {[hex(d) for d in w1]}')
    check(w2 and all(d == 0x0300 for d in w2), f'stage kind 0: word 2 fetched as {[hex(d) for d in w2]}')
    print(f'stage: {nb} fetches before frame 2 (the ROM\'s), {nf} after: {len(seen)} stages, no repeat; '
          f'{nd} other reads (the ROM\'s own); kind 0: MOVI {w1[:1]},A2 / NOP')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('romdir')
    ap.add_argument('--tb', default=os.path.join(HERE, 'obj_dir', 'Vsim_top'))
    ap.add_argument('--keep', help='keep the run files in this folder')
    ap.add_argument('only', nargs='*', choices=['poke', 'held', 'rom', 'attract', 'stage', []], help='which runs (default: all)')
    a = ap.parse_args()
    tmp = a.keep or tempfile.mkdtemp(prefix='wolfcheat')
    os.makedirs(tmp, exist_ok=True)
    for name, fn in (('rom', rom), ('attract', attract), ('stage', stage), ('poke', poke), ('held', held)):
        if not a.only or name in a.only:
            fn(a.tb, a.romdir, tmp)
    print('PASS' if not fails else f'FAIL: {fails} failures')
    sys.exit(1 if fails else 0)
