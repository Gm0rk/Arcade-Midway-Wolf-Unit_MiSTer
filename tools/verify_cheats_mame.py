#!/usr/bin/env python3
"""Do the units of the core's cheat tables (wolf_cheat_data.py) do what MAME's own cheats do?

For each set, the cheats are switched on in a MAME whose cheat engine has the change of
mame_wu_cheat.patch (WU_CHEAT: switch the named cheats on at a frame, as the Cheats menu
does, item k of a cheat with options), and the program (tools/lua/cheat_units.lua) checks every unit
of the table: a main RAM unit's masked bits must come out as the table's data (the script first
writes the opposite into them, so a cheat that does nothing fails), a program ROM unit's word
must be the original the table says before and carry the table's data afterwards. Cheats that
write the same bits or are the same MAME cheat run in separate batches.

  verify_cheats_mame.py --mame MAME --roms ROMDIR --cheats CHEATDIR [--frame N] [set ...]

MAME is the patched binary (the W-Unit driver is enough), ROMDIR the merged zips, CHEATDIR the
folder with <set>.xml (the files of the MAME cheat collection, mamecheat.co.uk). No set given:
all 24. Prints one line per batch and the number of unit failures; exit status 1 when there are any.
The core's own cheats (MAME_NAMES gives None: UMK3's four of Build 82) have no MAME cheat to
compare with and are left out; wolf_cheat_data.py says how they were checked.
"""
import argparse, concurrent.futures as cf, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wolf_cheat_data as D  # noqa: E402

LUA = os.path.join(HERE, 'lua', 'cheat_units.lua')


def batches(s):
	"""Groups of entries that are different MAME cheats and write different bits."""
	groups = []
	for name, units in D.CHEATS[s]:
		desc = D.MAME_NAMES[D.GAME_OF[s]][name][0]
		if desc is None:
			continue                # the core's own cheat: no MAME cheat to compare with
		for g in groups:
			if desc in g['descs']:
				continue
			if any(u[0] == v[0] and (u[2] & v[2]) for _, uu in g['ents'] for u in units for v in uu):
				continue
			g['ents'].append((name, units))
			g['descs'].add(desc)
			break
		else:
			groups.append(dict(ents=[(name, units)], descs={desc}))
	return groups


def run(job):
	a, s, g = job
	tmp = tempfile.mkdtemp(prefix='wolfcheat_')
	try:
		uf = os.path.join(tmp, 'units.txt')
		with open(uf, 'w') as f:
			for ei, (name, units) in enumerate(g['ents']):
				for ui, (wa, data, mask, poke, orig) in enumerate(units):
					f.write('%d.%d %X %X %X %d %s\n' % (ei, ui, wa, data, mask, poke, '-' if orig is None else '%X' % orig))
		names = D.MAME_NAMES[D.GAME_OF[s]]
		env = dict(os.environ, VU_UNITS=uf, VU_OUT=os.path.join(tmp, 'out.txt'), VU_FRAME=str(a.frame),
		           VU_END=str(a.frame + 12), WU_CHEAT_FRAME=str(a.frame),
		           WU_CHEAT=';'.join('%s|%d' % (names[n][0], names[n][1] or 0) for n, _ in g['ents']))
		r = subprocess.run([a.mame, s, '-rompath', a.roms, '-cheat', '-cheatpath', a.cheats, '-state_directory', tmp,
		                    '-nvram_directory', tmp, '-cfg_directory', tmp, '-video', 'none', '-sound', 'none',
		                    '-nothrottle', '-skip_gameinfo', '-autoboot_script', LUA],
		                   env=env, capture_output=True, text=True, timeout=900)
		applied = [l for l in r.stderr.splitlines() if l.startswith('WU_CHEAT')]
		res = {}
		out = os.path.join(tmp, 'out.txt')
		if os.path.exists(out):
			for l in open(out):
				p = l.split()
				res[p[0]] = p[1:]
		return s, g, applied, res, r.returncode
	finally:
		shutil.rmtree(tmp, ignore_errors=True)


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('--mame', required=True)
	ap.add_argument('--roms', required=True)
	ap.add_argument('--cheats', required=True)
	ap.add_argument('--frame', type=int, default=400, help='the frame the cheats are switched on (default 400)')
	ap.add_argument('sets', nargs='*')
	a = ap.parse_args()
	sets = a.sets or sorted(D.CHEATS)
	jobs = [(a, s, g) for s in sets for g in batches(s)]
	print(len(jobs), 'runs', flush=True)
	bad = tot = 0
	with cf.ThreadPoolExecutor(2) as ex:
		for gi, (s, g, applied, res, rc) in enumerate(ex.map(run, jobs)):
			nf = [x for x in applied if 'NOT FOUND' in x]
			fails = []
			for ei, (name, units) in enumerate(g['ents']):
				tot += 1
				for ui, u in enumerate(units):
					r = res.get('%d.%d' % (ei, ui))
					if r is None or r[0] != 'ok' or r[1] == 'ROMDIFF':
						fails.append('%s unit %d %07X %r' % (name, ui, u[0], r))
			bad += len(fails) + len(nf)
			print('%s: %d cheats, rc=%d' % (s, len(g['ents']), rc), 'OK' if not fails and not nf else 'FAILS: ' + ' '.join(nf + fails), flush=True)
	print('entries checked', tot, 'unit failures', bad)
	sys.exit(1 if bad else 0)


if __name__ == '__main__':
	main()
