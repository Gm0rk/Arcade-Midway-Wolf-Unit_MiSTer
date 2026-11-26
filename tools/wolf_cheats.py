#!/usr/bin/env python3
"""Cheats of the Wolf Unit core: the <cheats> section of the MRA files.

The MRA's <cheats size="8" max="16"> section holds one hex string per cheat
and Main_MiSTer sends the units of every cheat that is switched on to the core
(ROM index 255, see rtl/wunit_cheat.sv). One unit is 8 bytes, four 16-bit
words, each written low byte first (the Y Unit core's format):

	word address [15:0]            (the CPU's bit address >> 4)
	bit 15: one-shot write; bits 11:0: word address [27:16]
	data
	mask                           (the bits of the word the cheat controls)

While a cheat is on, the CPU reading that word gets (game word & ~mask) | data.
Words of the program ROM (0xFF800000 and up) are changed for instruction
fetches only. A unit with the one-shot flag writes its data to main RAM once
(the bits of the mask; the rest of the word stays), when the cheat is switched
on. Main RAM is 512 KB at the CPU bit address 0x01000000 (word addresses
0x100000 to 0x13FFFF here); the program ROM is 1 MB (0xFF80000 to 0xFFFFFFF).

The tables are in wolf_cheat_data.py: per MAME set, the cheat's name (25
characters at most, what the Cheats menu line shows) and its units as (word
address, data, mask, one-shot, original ROM word). The menu lists them in the
order of the file, which is alphabetical.
"""
import os, sys
from xml.sax.saxutils import quoteattr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wolf_cheat_data import CHEATS, MAME_NAMES, GAME_OF

UNIT_SIZE = 8
MAX_ACTIVE = 16            # units the engine takes at once (rtl/wunit_cheat.sv: N)
MAX_POKES = 4              # one-shot writes it takes at once (NP)
ROM_BASE_WA = 0xFF800000 >> 4
ROM_WORDS = 0x80000        # the 1 MB program ROM
RAM_WA = range(0x100000, 0x140000)
NAME_MAX = 25              # the Cheats menu line shows 25 characters of a name


def unit_hex(wa, data, mask, poke):
	words = (wa & 0xFFFF, ((wa >> 16) & 0x0FFF) | (0x8000 if poke else 0), data & mask, mask)
	return ' '.join('%02X%02X' % (w & 0xFF, w >> 8) for w in words)


def check(setname, prog):
	"""Raises ValueError when a table does not fit the set: a name too long or out of
	alphabetical order, a unit outside RAM and the program ROM, a ROM unit whose
	original word is not what the program ROM holds (or that changes nothing), a
	one-shot write into ROM, a cheat with more units than the engine takes."""
	names = set()
	prev = None
	for name, units in CHEATS.get(setname, []):
		if len(name) > NAME_MAX:
			raise ValueError(f'{setname}: cheat name "{name}" is longer than {NAME_MAX} characters')
		if name in names:
			raise ValueError(f'{setname}: cheat name "{name}" appears twice')
		names.add(name)
		if prev is not None and name.casefold() < prev.casefold():
			raise ValueError(f'{setname}: cheat "{name}" is not in alphabetical order (after "{prev}")')
		prev = name
		if not units or sum(1 for u in units if not u[3]) > MAX_ACTIVE or sum(1 for u in units if u[3]) > MAX_POKES:
			raise ValueError(f'{setname}: "{name}" has too many units')
		for wa, data, mask, poke, orig in units:
			if data & ~mask:
				raise ValueError(f'{setname}: "{name}": data {data:04X} has bits outside the mask {mask:04X}')
			rom = wa >= ROM_BASE_WA
			if rom and wa >= ROM_BASE_WA + ROM_WORDS:
				raise ValueError(f'{setname}: "{name}": word address {wa:07X} is past the program ROM')
			if not rom and wa not in RAM_WA:
				raise ValueError(f'{setname}: "{name}": word address {wa:07X} is neither main RAM nor program ROM')
			if rom and poke:
				raise ValueError(f'{setname}: "{name}": one-shot write into ROM')
			if rom:
				off = ((wa << 4) - 0xFF800000) // 8
				if orig is None:
					raise ValueError(f'{setname}: "{name}": ROM unit without its original word')
				if prog is not None:
					w = prog[off] | prog[off + 1] << 8
					if w != orig:
						raise ValueError(f'{setname}: "{name}": ROM word {wa:07X} is {w:04X}, the table expects {orig:04X}')
					if (w & ~mask) | data == w:
						raise ValueError(f'{setname}: "{name}": ROM word {wa:07X} already holds {w:04X}')


def mra_lines(setname, prog=None):
	"""The <cheats> section of a set (a list of lines, empty when it has none)."""
	cheats = CHEATS.get(setname)
	if not cheats:
		return []
	check(setname, prog)
	out = [f'\t<cheats size="{UNIT_SIZE}" max="{MAX_ACTIVE}">']
	for name, units in cheats:
		out.append(f'\t\t<cheat name={quoteattr(name)}>')
		for wa, data, mask, poke, orig in units:
			out.append('\t\t\t' + unit_hex(wa, data, mask, poke))
		out.append('\t\t</cheat>')
	out.append('\t</cheats>')
	return out


# the sets of each game in the docs' order, with how the docs name them
GAME_SETS = {
	'mk3': [('mk3', 'rev 2.1'), ('mk3r20', 'rev 2.0'), ('mk3r10', 'rev 1.0'), ('mk3p40', 'p4.0')],
	'umk3': [('umk3', 'rev 1.2'), ('umk3r11', 'rev 1.1'), ('umk3r10', 'rev 1.0')],
	'wwfmania': [('wwfmania', 'rev 1.30'), ('wwfmaniab', 'rev 1.20'), ('wwfmaniac', 'rev 1.1')],
	'nbahangt': [('nbahangt', 'Hangtime L1.3'), ('nbahangtm13', 'Hangtime M1.3'), ('nbahangtl12', 'Hangtime L1.2'),
	             ('nbahangtm12', 'Hangtime M1.2'), ('nbahangtl11', 'Hangtime L1.1'), ('nbahangtm11', 'Hangtime M1.1'),
	             ('nbamht', 'Maximum Hangtime L1.03'), ('nbamhtl10', 'Maximum Hangtime L1.0'),
	             ('nbamhtm10', 'Maximum Hangtime M1.0'), ('nbamhtp', 'Maximum Hangtime L0.9')],
	'openice': [('openice', 'rev 1.21'), ('openicea', 'rev 1.2A')],
	'rmpgwt': [('rmpgwt', 'rev 1.3'), ('rmpgwt11', 'rev 1.1')],
}
# where a game's sets lack a cheat, one phrase for the usual groups
NOT_IN = {
	frozenset(['Hangtime M1.3', 'Hangtime M1.2', 'Hangtime M1.1', 'Maximum Hangtime M1.0']):
		'M versions',
	frozenset(['rev 2.0', 'rev 1.0', 'p4.0']): 'Rev 2.0, rev 1.0 and p4.0',
	frozenset(['rev 1.20', 'rev 1.1']): 'Rev 1.20 and rev 1.1',
	frozenset(['rev 1.1', 'rev 1.0']): 'Rev 1.1 and rev 1.0',
}


def doc_table(game):
	"""The Cheats table of a game's page (docs/*.md) as Markdown lines: the menu name, the
	MAME cheat it comes from ("none (the core's own)" for a cheat that has no MAME cheat), the kind (On: works while it is on; Once: acts once when it
	is switched on) and the sets that do not have it."""
	sets = GAME_SETS[game]
	label = dict(sets)
	names = []
	for s, _ in sets:
		for n, _u in CHEATS[s]:
			if n not in names:
				names.append(n)
	names.sort(key=str.casefold)
	rows = ['| Menu name | MAME cheat | Kind | Not in |', '|---|---|---|---|']
	for n in names:
		have = [s for s, _ in sets if any(c[0] == n for c in CHEATS[s])]
		kinds = {('Once' if u[3] else 'On') for s in have for c in CHEATS[s] if c[0] == n for u in c[1]}
		if len(kinds) != 1:
			raise ValueError(f'{n}: both kinds of unit')
		desc, opt = MAME_NAMES[game][n]
		if desc is None:
			mame = "none (the core's own)"
		else:
			mame = 'same' if desc == n and opt is None else desc if opt is None else f'{desc}: ' + (n.split(': ', 1)[1] if ': ' in n else 'Enabled')
		lack = frozenset(label[s] for s, _ in sets if s not in have)
		notin = '-' if not lack else NOT_IN.get(lack) or ', '.join(sorted(lack))
		rows.append(f'| {n} | {mame} | {kinds.pop()} | {notin} |')
	return rows


def units_of(setname, names=None):
	"""The unit strings of some of a set's cheats (all of them when names is None), in
	the order of the table; what Main_MiSTer sends when those cheats are switched on."""
	out = []
	for name, units in CHEATS[setname]:
		if names is None or name in names:
			out += [unit_hex(wa, data, mask, poke) for wa, data, mask, poke, _ in units]
	return out


if __name__ == '__main__':
	# wolf_cheats.py                      the number of cheats and units of every set
	# wolf_cheats.py --table GAME         the docs' Cheats table of a game (mk3, umk3, openice, wwfmania, nbahangt, rmpgwt)
	# wolf_cheats.py SET [NAME ...]       the unit strings of those cheats (all when no
	#                                     name is given), one per line: the input of
	#                                     sim/board's -cheat option
	if len(sys.argv) == 3 and sys.argv[1] == '--table':
		print('\n'.join(doc_table(sys.argv[2])))
	elif len(sys.argv) > 1:
		if sys.argv[1] not in CHEATS:
			raise SystemExit(f'no cheats for {sys.argv[1]}; sets: ' + ' '.join(sorted(CHEATS)))
		want = sys.argv[2:] or None
		have = {n for n, _ in CHEATS[sys.argv[1]]}
		for n in want or ():
			if n not in have:
				raise SystemExit(f'{sys.argv[1]} has no cheat "{n}"')
		print('\n'.join(units_of(sys.argv[1], want)))
	else:
		for s in sorted(CHEATS):
			print(f'{s:12s} {len(CHEATS[s]):3d} cheats, {sum(len(u) for _, u in CHEATS[s]):3d} units')
