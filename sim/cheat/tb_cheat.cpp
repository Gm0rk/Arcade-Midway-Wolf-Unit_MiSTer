// tb_cheat.cpp - the Wolf Unit cheat engine (rtl/wunit_cheat.sv) on its own
//
// Part 1, directed: the units come in as the MRA's hex strings do (tools/wolf_cheats.py
// writes them), through the ioctl port the way Main_MiSTer sends them, and the
// engine's answers are compared with what the file's comment says:
//   - a RAM unit changes every read of its word, a ROM unit only instruction fetches,
//     only the bits of the mask, units on the same word are ORed
//   - a unit outside main RAM and the program ROM is not taken
//   - a new transfer replaces the table; en low switches reads and pokes off
//   - a one-shot unit fires once: a transfer that sends it again (with the other
//     enabled cheats) does not fire it again, one that left it out and a later one
//     that has it again does
//   - the table holds 16 read units and 4 pokes, `ovf` says more arrived
//   - the two attract units (the MRA's, not the table's: Sound Options): while
//     at_en and en are high an instruction fetch of their program ROM word returns
//     the new word (all 16 bits), data reads, the neighbours and a unit whose word
//     is 0 do not; they come with the table's units and need no transfer
//   - the four level sites (the MRA's, Fixed AI Difficulty): while dif_en and en are high
//     an instruction fetch of the three words of a site's CALLA returns MOVI level,A0 (09C0,
//     the level, 0300 NOP) and data reads, the neighbours and a site whose index is 0 do not
//   - the stage site (the MRA's, Stage Order: Random; Build 87): while st_en and en are
//     high a fetch of the site gives a stage of the family's list (UMK3 16, MK3 13): kind 0
//     as MOVI stage,Rd / the stage / NOP over three words, kind 1 as MOVK stage,Rd (CLR Rd
//     for stage 0) over one; a new stage when a fetch of the first word begins, held while
//     the address stays and for the other words, never the stage given last; every stage
//     of the list comes up; data reads, neighbours, en / st_en low and index 0 give nothing
// Part 2, random: random transfers against a reference model written from the
// same rules (reads for random addresses, the pokes fired, `units`, `ovf`), with
// random attract units and level sites (the stage site off: its stages are random).
//
// Usage: tb_cheat [seed [rounds]]

#include "Vwunit_cheat.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include <random>
#include <string>
#include <vector>

static Vwunit_cheat *top;
static int checks = 0, fails = 0;

#define CHECK(cond, ...) do { checks++; if (!(cond)) { fails++; if (fails <= 40) { printf("FAIL: "); printf(__VA_ARGS__); printf("\n"); } } } while (0)

struct Poke { uint32_t wa; uint16_t mask, data; bool operator==(const Poke &o) const { return wa == o.wa && mask == o.mask && data == o.data; } };
static std::vector<Poke> fired;                    // what the board side saw, in order
static int pk_delay = 0, pk_wait = -1;             // the board's model: a poke takes a few clocks
static std::mt19937 rng(1);
static bool pk_slow = false;                       // random delays (random part), else 2 clocks
static bool pk_stable_fail = false;
static Poke pk_cur;
static Poke P(uint32_t wa, uint16_t mask, uint16_t data) { return Poke{wa, mask, data}; }

static void tick()
{
	// the board side: pk_req seen -> pk_done some clocks later, one clock
	top->pk_done = 0;
	if (top->pk_req) {
		if (pk_wait < 0) {
			pk_wait = pk_slow ? 1 + rng() % 6 : 2;
			pk_cur = {top->pk_wa, top->pk_mask, top->pk_data};
		}
		else {
			Poke now = {top->pk_wa, top->pk_mask, top->pk_data};
			if (!(now == pk_cur)) pk_stable_fail = true;
		}
		if (pk_wait-- == 0) {
			top->pk_done = 1;
			fired.push_back(pk_cur);
			pk_wait = -1;
		}
	}
	else
		pk_wait = -1;
	top->clk = 1; top->eval();
	top->clk = 0; top->eval();
}

static void ticks(int n) { while (n--) tick(); }

// one MRA unit string -> four 16-bit words, low byte first
static std::vector<uint16_t> words_of(const std::string &s)
{
	std::vector<uint16_t> w;
	unsigned a, b;
	const char *p = s.c_str();
	int n;
	while (sscanf(p, " %2x%2x%n", &a, &b, &n) == 2) { w.push_back(a | b << 8); p += n; }
	return w;
}

static std::string hex(uint32_t wa, uint16_t data, uint16_t mask, bool poke)
{
	uint16_t w[4] = {(uint16_t)(wa & 0xFFFF), (uint16_t)(((wa >> 16) & 0xFFF) | (poke ? 0x8000 : 0)), data, mask};
	char buf[64];
	snprintf(buf, sizeof buf, "%02X%02X %02X%02X %02X%02X %02X%02X", w[0] & 255, w[0] >> 8, w[1] & 255, w[1] >> 8,
	         w[2] & 255, w[2] >> 8, w[3] & 255, w[3] >> 8);
	return buf;
}

// a transfer: ioctl index 255, words with a gap now and then like the HPS gives them
static void transfer(const std::vector<std::string> &units)
{
	std::vector<uint16_t> all;
	for (auto &u : units) for (auto w : words_of(u)) all.push_back(w);
	top->dl = 1;
	tick();
	for (size_t i = 0; i < all.size(); i++) {
		top->dl_wr = 1; top->dl_wi = i; top->dl_data = all[i];
		tick();
		top->dl_wr = 0;
		if (i % 4 == 3) ticks(1 + (pk_slow ? rng() % 3 : 0));
	}
	top->dl = 0;
	tick();
}

struct Rd { uint16_t mask, data; };
static Rd read(uint32_t wa, bool fetch)
{
	top->wa = wa; top->fetch = fetch;
	ticks(2);
	return {top->ch_mask, top->ch_data};
}

static void drain() { ticks(60); }

static void set_attract(bool en, uint32_t a0, uint16_t w0, uint32_t a1, uint16_t w1)
{
	top->at_en = en; top->at_a0 = a0 & 0x7FFFF; top->at_w0 = w0; top->at_a1 = a1 & 0x7FFFF; top->at_w1 = w1;
}

static void set_diff(bool en, uint32_t level, const uint32_t a[4])
{
	top->dif_en = en; top->dif_val = level & 15;
	for (int k = 0; k < 4; k++) {
		// dif_a is a 76-bit input: three 32-bit words, site k at bit 19 * k
		for (int b = 0; b < 19; b++) {
			int bit = 19 * k + b;
			uint32_t m = 1u << (bit & 31);
			if ((a[k] >> b) & 1) top->dif_a[bit >> 5] |= m; else top->dif_a[bit >> 5] &= ~m;
		}
	}
}
static void no_diff() { const uint32_t z[4] = {0, 0, 0, 0}; set_diff(false, 0, z); }

static void set_stage(bool en, bool umk3, uint32_t a, bool kind, unsigned reg)
{
	top->st_en = en; top->st_umk3 = umk3; top->st_a = a & 0x7FFFF; top->st_kind = kind; top->st_reg = reg & 31;
}
static void no_stage() { set_stage(false, false, 0, false, 0); }
static const uint8_t UMK3_ST[16] = {0x00, 0x01, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x10, 0x18};
static const uint8_t MK3_ST[13] = {0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x12};
static int st_index(bool umk3, int stage)
{
	const uint8_t *l = umk3 ? UMK3_ST : MK3_ST; int n = umk3 ? 16 : 13;
	for (int i = 0; i < n; i++) if (l[i] == stage) return i;
	return -1;
}
// a kind 1 word back to its stage (-1: not MOVK stage,Rd or CLR Rd for that register)
static int st_decode(uint16_t w, unsigned reg)
{
	if (w == (uint16_t)(0x5600 | (reg & 15) << 5 | reg)) return 0;
	if ((w & 0xFC1F) == (0x1800 | reg) && ((w >> 5) & 31) != 0) return (w >> 5) & 31;
	return -1;
}

static void reset_all()
{
	set_attract(false, 0, 0, 0, 0);
	no_diff();
	no_stage();
	top->en = 1; top->reset = 0; top->dl = 0; top->dl_wr = 0; top->pk_done = 0; top->fetch = 0; top->wa = 0;
	top->clr = 1; ticks(3); top->clr = 0; ticks(3);
	fired.clear(); pk_wait = -1;
}

static const uint32_t RAM0 = 0x100000, RAM1 = 0x13FFFF;
static const uint32_t ROM0 = 0xFF80000, ROM1 = 0xFFFFFFF;

//------------------------------------------------------------------ reference
struct RUnit { uint32_t wa; uint16_t data, mask; bool poke; };
struct Model {
	bool at_en = false;                 // the attract units (ROM word addresses, 0xFF80000 and up)
	uint32_t at_a[2] = {0, 0};
	uint16_t at_w[2] = {0, 0};
	bool dif_en = false;                // the level sites
	uint32_t dif_val = 0;
	uint32_t dif_a[4] = {0, 0, 0, 0};
	bool en = true;
	std::vector<RUnit> reads;           // taken read units (max 16)
	std::vector<RUnit> pokes;           // this transfer's pokes (max 4)
	std::vector<RUnit> prev;            // the previous transfer's pokes
	bool ovf = false;
	void clear() { reads.clear(); pokes.clear(); prev.clear(); ovf = false; }
	// returns the pokes that are new
	std::vector<Poke> load(const std::vector<RUnit> &us)
	{
		prev = pokes;
		reads.clear(); pokes.clear(); ovf = false;
		for (auto &u : us) {
			bool ram = u.wa >= RAM0 && u.wa <= RAM1;
			bool rom = u.wa >= ROM0 && u.wa <= ROM1;
			uint16_t d = u.data & u.mask;
			if (u.poke) {
				if (!ram) continue;
				if (pokes.size() < 4) pokes.push_back({u.wa, d, u.mask, true}); else ovf = true;
			}
			else if (ram || rom) {
				if (reads.size() < 16) reads.push_back({u.wa, d, u.mask, false}); else ovf = true;
			}
		}
		std::vector<Poke> fresh;
		for (auto &p : pokes) {
			bool same = false;
			for (auto &q : prev) if (q.wa == p.wa && q.data == p.data && q.mask == p.mask) same = true;
			if (!same) fresh.push_back({p.wa & 0x3FFFF, p.mask, p.data});
		}
		return fresh;
	}
	Rd read(uint32_t wa, bool fetch) const
	{
		wa &= 0xFFFFFFF;                  // the engine's address is 28 bits
		Rd r = {0, 0};
		for (auto &u : reads) {
			bool rom = u.wa >= ROM0;
			if (u.wa == wa && (!rom || fetch)) { r.mask |= u.mask; r.data |= u.data; }
		}
		for (int k = 0; k < 2; k++)
			if (en && at_en && at_w[k] != 0 && fetch && wa >= ROM0 && wa <= ROM1 && (wa & 0x7FFFF) == at_a[k])
				r = {0xFFFF, at_w[k]};
		for (int o = 0; o < 3; o++)
			for (int k = 0; k < 4; k++)
				if (en && dif_en && dif_a[k] != 0 && fetch && wa >= ROM0 && wa <= ROM1 && (wa & 0x7FFFF) == ((dif_a[k] + o) & 0x7FFFF))
					r = {0xFFFF, (uint16_t)(o == 0 ? 0x09C0 : o == 1 ? (dif_val & 15) : 0x0300)};
		return r;
	}
	int units() const { return (int)(reads.size() + pokes.size()); }
};

static std::vector<RUnit> parse_units(const std::vector<std::string> &s)
{
	std::vector<RUnit> out;
	for (auto &u : s) {
		auto w = words_of(u);
		out.push_back({(uint32_t)(w[0] | (w[1] & 0xFFF) << 16), w[2], w[3], (bool)(w[1] & 0x8000)});
	}
	return out;
}

//------------------------------------------------------------------ main
int main(int argc, char **argv)
{
	unsigned seed = argc > 1 ? atoi(argv[1]) : 1;
	int rounds = argc > 2 ? atoi(argv[2]) : 3000;
	Verilated::commandArgs(argc, argv);
	top = new Vwunit_cheat;
	top->clk = 0; top->eval();
	reset_all();

	// ---- directed ----
	{
		// an empty table changes nothing
		Rd r = read(0x106222, false);
		CHECK(r.mask == 0 && r.data == 0, "empty table: mask %04x data %04x", r.mask, r.data);
		CHECK(top->units == 0 && !top->ovf, "empty: units %d ovf %d", top->units, top->ovf);
	}
	{
		// a RAM unit: any read of the word, only the mask's bits; data is cut to the mask
		transfer({hex(0x106222, 0x00F3, 0x000F, false)});
		Rd r = read(0x106222, false);
		CHECK(r.mask == 0x000F && r.data == 0x0003, "RAM unit: mask %04x data %04x", r.mask, r.data);
		r = read(0x106222, true);
		CHECK(r.mask == 0x000F && r.data == 0x0003, "RAM unit, fetch flag: mask %04x data %04x", r.mask, r.data);
		r = read(0x106223, false);
		CHECK(r.mask == 0, "next word: mask %04x", r.mask);
		r = read(0x126222, false);
		CHECK(r.mask == 0, "same low bits, other 64K: mask %04x", r.mask);
		CHECK(top->units == 1, "units %d", top->units);
		// the first and last RAM words
		transfer({hex(RAM0, 0x1234, 0xFFFF, false), hex(RAM1, 0x4321, 0xFF00, false)});
		r = read(RAM0, false); CHECK(r.mask == 0xFFFF && r.data == 0x1234, "RAM first word");
		r = read(RAM1, false); CHECK(r.mask == 0xFF00 && r.data == 0x4300, "RAM last word: %04x %04x", r.mask, r.data);
		r = read(0x106222, false); CHECK(r.mask == 0, "old unit gone after the new transfer");
		CHECK(top->units == 2, "units %d", top->units);
	}
	{
		// a ROM unit: instruction fetches only
		uint32_t wa = 0xFF93A57;
		transfer({hex(wa, 0x4000, 0xFF00, false)});
		Rd r = read(wa, false);
		CHECK(r.mask == 0, "ROM unit read as data: mask %04x", r.mask);
		r = read(wa, true);
		CHECK(r.mask == 0xFF00 && r.data == 0x4000, "ROM unit fetched: mask %04x data %04x", r.mask, r.data);
		r = read(wa + 1, true); CHECK(r.mask == 0, "ROM unit, next word fetched");
		// first and last ROM words
		transfer({hex(ROM0, 0x0001, 0x0001, false), hex(ROM1, 0x8000, 0x8000, false)});
		r = read(ROM0, true); CHECK(r.mask == 1 && r.data == 1, "ROM first word");
		r = read(ROM1, true); CHECK(r.mask == 0x8000 && r.data == 0x8000, "ROM last word");
		r = read(ROM1, false); CHECK(r.mask == 0, "ROM last word as data");
		CHECK(top->units == 2, "units %d", top->units);
	}
	{
		// words outside the two regions are not taken (reads and pokes)
		transfer({hex(RAM0 - 1, 1, 1, false), hex(RAM1 + 1, 1, 1, false), hex(ROM0 - 1, 1, 1, false),
		          hex(0x0000010, 1, 1, false), hex(0xFFFFFFF + 0, 0, 0, true), hex(0x0000000, 1, 1, true),
		          hex(ROM0, 1, 1, true), hex(RAM0 - 1, 1, 1, true), hex(RAM1 + 1, 1, 1, true)});
		CHECK(top->units == 0 && !top->ovf, "outside units: units %d ovf %d", top->units, top->ovf);
		Rd r;
		r = read(RAM0 - 1, false); CHECK(r.mask == 0, "below RAM");
		r = read(RAM1 + 1, false); CHECK(r.mask == 0, "above RAM");
		r = read(ROM0 - 1, true); CHECK(r.mask == 0, "below ROM");
		drain();
		CHECK(fired.empty(), "a poke outside RAM fired (%zu)", fired.size());
	}
	{
		// two units on one word are ORed
		transfer({hex(0x101000, 0x00A0, 0x00F0, false), hex(0x101000, 0x0005, 0x000F, false)});
		Rd r = read(0x101000, false);
		CHECK(r.mask == 0x00FF && r.data == 0x00A5, "ORed: mask %04x data %04x", r.mask, r.data);
	}
	{
		// en low: no reads, no pokes; the table is kept
		transfer({hex(0x101000, 0x00A0, 0x00F0, false)});
		top->en = 0;
		Rd r = read(0x101000, false);
		CHECK(r.mask == 0, "en low: mask %04x", r.mask);
		top->en = 1;
		r = read(0x101000, false);
		CHECK(r.mask == 0x00F0 && r.data == 0x00A0, "en back: mask %04x data %04x", r.mask, r.data);
	}
	{
		// capacity: 16 read units fit, the 17th is dropped and ovf is set; same for the pokes
		std::vector<std::string> us;
		for (int i = 0; i < 17; i++) us.push_back(hex(0x110000 + i, 0x00FF, 0x00FF, false));
		transfer(us);
		CHECK(top->ovf, "17 read units: ovf low");
		CHECK(top->units == 16, "17 read units: units %d", top->units);
		Rd r = read(0x110000 + 15, false); CHECK(r.mask == 0xFF, "16th read unit missing");
		r = read(0x110000 + 16, false); CHECK(r.mask == 0, "17th read unit taken");
		transfer({hex(0x110000, 1, 1, false)});
		CHECK(!top->ovf, "ovf stays set after a smaller transfer");
		fired.clear();
		us.clear();
		for (int i = 0; i < 5; i++) us.push_back(hex(0x120000 + i, 0x0001, 0x00FF, true));
		transfer(us);
		CHECK(top->ovf, "5 pokes: ovf low");
		drain();
		CHECK(fired.size() == 4, "5 pokes: %zu fired", fired.size());
		CHECK(top->units == 4, "5 pokes: units %d", top->units);
	}
	{
		// pokes: new ones fire once, re-sent ones do not, one left out fires again when it returns
		reset_all();
		fired.clear();
		std::string A = hex(0x131A51, 0x0000, 0xFF00, true), B = hex(0x131A52, 0x1234, 0xFFFF, true);
		transfer({A});
		drain();
		CHECK(fired.size() == 1 && fired[0] == P(0x31A51, 0xFF00, 0x0000), "poke A: %zu fired", fired.size());
		transfer({A, B});                         // another cheat switched on: A is re-sent
		drain();
		CHECK(fired.size() == 2 && fired[1] == P(0x31A52, 0xFFFF, 0x1234), "poke B after A: %zu fired", fired.size());
		transfer({B});                            // A switched off
		drain();
		CHECK(fired.size() == 2, "B re-sent: %zu fired", fired.size());
		transfer({A, B});                         // A on again
		drain();
		CHECK(fired.size() == 3 && fired[2].wa == 0x31A51, "A again: %zu fired", fired.size());
		// same address, other data = another poke
		transfer({A, hex(0x131A52, 0x1235, 0xFFFF, true)});
		drain();
		CHECK(fired.size() == 4 && fired[3].data == 0x1235, "B with other data: %zu fired", fired.size());
		// with no pokes at all in between, the next one is new
		transfer({});
		transfer({A});
		drain();
		CHECK(fired.size() == 5, "A after an empty transfer: %zu fired", fired.size());
		// two new at once fire in table order
		fired.clear();
		transfer({hex(0x130001, 1, 0xFF, true), hex(0x130002, 2, 0xFF, true), hex(0x130003, 3, 0xFF, true)});
		drain();
		CHECK(fired.size() == 3 && fired[0].wa == 0x30001 && fired[1].wa == 0x30002 && fired[2].wa == 0x30003, "three at once: %zu", fired.size());
		CHECK(!pk_stable_fail, "poke fields changed while pk_req was up");
		// poke data is cut to the mask
		fired.clear();
		transfer({hex(0x130010, 0xABCD, 0x0F0F, true)});
		drain();
		CHECK(fired.size() == 1 && fired[0].data == 0x0B0D && fired[0].mask == 0x0F0F, "poke data/mask: %04x/%04x", fired.empty() ? 0 : fired[0].data, fired.empty() ? 0 : fired[0].mask);
	}
	{
		// en low: a poke waits (and is not lost) until en returns
		reset_all();
		top->en = 0;
		transfer({hex(0x130020, 5, 0xFF, true)});
		drain();
		CHECK(fired.empty() && !top->pk_req, "en low: poke went out");
		top->en = 1;
		drain();
		CHECK(fired.size() == 1, "en back: %zu fired", fired.size());
		// board reset: no poke while it is up
		fired.clear();
		top->reset = 1;
		transfer({hex(0x130021, 5, 0xFF, true)});
		drain();
		CHECK(fired.empty() && !top->pk_req, "reset: poke went out");
		top->reset = 0;
		drain();
		CHECK(fired.size() == 1, "reset over: %zu fired", fired.size());
	}
	{
		// a ROM download forgets everything, pokes too: the same poke is new again
		reset_all();
		std::string A = hex(0x130030, 7, 0xFF, true);
		transfer({A, hex(0x101000, 1, 1, false)});
		drain();
		CHECK(fired.size() == 1, "before clr: %zu", fired.size());
		top->clr = 1; ticks(2); top->clr = 0; ticks(2);
		CHECK(top->units == 0, "clr: units %d", top->units);
		Rd r = read(0x101000, false); CHECK(r.mask == 0, "clr: unit survived");
		transfer({A});
		drain();
		CHECK(fired.size() == 2, "after clr: %zu fired", fired.size());
	}
	{
		// the attract units: the MRA's two words, switched by at_en (and en), fetches only
		reset_all();
		const uint32_t A0 = 0xFF80000 + 0x1673F, A1 = 0xFF80000 + 0x67E72;     // MK3 2.1's DSJ, a second site
		set_attract(false, 0x1673F, 0xC000, 0x67E72, 0xC001);
		Rd r = read(A0, true);
		CHECK(r.mask == 0, "attract off: mask %04x", r.mask);
		set_attract(true, 0x1673F, 0xC000, 0x67E72, 0xC001);
		r = read(A0, true);
		CHECK(r.mask == 0xFFFF && r.data == 0xC000, "attract unit 0 fetched: %04x/%04x", r.mask, r.data);
		r = read(A1, true);
		CHECK(r.mask == 0xFFFF && r.data == 0xC001, "attract unit 1 fetched: %04x/%04x", r.mask, r.data);
		r = read(A0, false); CHECK(r.mask == 0, "attract unit read as data: %04x", r.mask);
		r = read(A1, false); CHECK(r.mask == 0, "attract unit 1 read as data: %04x", r.mask);
		r = read(A0 + 1, true); CHECK(r.mask == 0, "attract: next word fetched");
		r = read(A0 - 1, true); CHECK(r.mask == 0, "attract: previous word fetched");
		r = read(0x100000 + 0x1673F, true); CHECK(r.mask == 0, "attract: the RAM word with the same low bits");
		r = read(0x1673F, true); CHECK(r.mask == 0, "attract: below the ROM, same low bits");
		r = read(A0 ^ (1 << 19), true); CHECK(r.mask == 0, "attract: other 512K word, same low bits");
		// en low switches them off, at_en low too
		top->en = 0; r = read(A0, true); CHECK(r.mask == 0, "attract: en low gave a hit"); top->en = 1;
		r = read(A0, true); CHECK(r.mask == 0xFFFF, "attract: en back");
		set_attract(false, 0x1673F, 0xC000, 0x67E72, 0xC001);
		r = read(A0, true); CHECK(r.mask == 0, "attract: at_en low gave a hit");
		// a unit whose word is 0 is not used, the other one still is
		set_attract(true, 0x1673F, 0x0000, 0x67E72, 0xC001);
		r = read(A0, true); CHECK(r.mask == 0, "attract: a unit with word 0 gave a hit");
		r = read(A1, true); CHECK(r.mask == 0xFFFF && r.data == 0xC001, "attract: unit 1 with unit 0 unused");
		// the first and the last word of the ROM
		set_attract(true, 0x00000, 0x1234, 0x7FFFF, 0x4321);
		r = read(ROM0, true); CHECK(r.mask == 0xFFFF && r.data == 0x1234, "attract: first ROM word");
		r = read(ROM1, true); CHECK(r.mask == 0xFFFF && r.data == 0x4321, "attract: last ROM word");
		// a cheat unit on another word works with them; on the same word the attract word wins
		set_attract(true, 0x1673F, 0xC000, 0x67E72, 0xC001);
		transfer({hex(0x101000, 0x00A0, 0x00F0, false), hex(A0, 0x0001, 0x00FF, false)});
		r = read(0x101000, false); CHECK(r.mask == 0x00F0 && r.data == 0x00A0, "attract with a RAM cheat: %04x/%04x", r.mask, r.data);
		r = read(A0, true); CHECK(r.mask == 0xFFFF && r.data == 0xC000, "attract over a ROM cheat unit: %04x/%04x", r.mask, r.data);
		CHECK(top->units == 2, "attract units counted: %d", top->units);
		// a ROM download forgets the cheats, not the attract units (the board's registers)
		top->clr = 1; ticks(2); top->clr = 0; ticks(2);
		r = read(A0, true); CHECK(r.mask == 0xFFFF && r.data == 0xC000, "attract after clr: %04x/%04x", r.mask, r.data);
		set_attract(false, 0, 0, 0, 0);
	}
	{
		// the level sites: the three words of a CALLA, fetches only, while dif_en and en are high
		reset_all();
		const uint32_t S0 = 0x36D5E, S1 = 0xC5BB, S2 = 0x171A6;                // Open Ice's site, WWF's two
		const uint32_t sites[4] = {S0, S1, S2, 0};
		set_diff(false, 7, sites);
		Rd r = read(ROM0 + S0, true);
		CHECK(r.mask == 0, "level off: mask %04x", r.mask);
		set_diff(true, 7, sites);
		for (int k = 0; k < 3; k++) {
			static const uint16_t want[3] = {0x09C0, 0x0007, 0x0300};
			r = read(ROM0 + S0 + k, true);
			CHECK(r.mask == 0xFFFF && r.data == want[k], "level site 0 word %d: %04x/%04x", k, r.mask, r.data);
			r = read(ROM0 + S2 + k, true);
			CHECK(r.mask == 0xFFFF && r.data == want[k], "level site 2 word %d: %04x/%04x", k, r.mask, r.data);
			r = read(ROM0 + S0 + k, false); CHECK(r.mask == 0, "level site word %d read as data: %04x", k, r.mask);
			r = read(0x100000 + S0 + k, true); CHECK(r.mask == 0, "level: the RAM word with the same low bits (%d)", k);
			r = read(S0 + k, true); CHECK(r.mask == 0, "level: below the ROM, same low bits (%d)", k);
			r = read((ROM0 + S0 + k) ^ (1 << 19), true); CHECK(r.mask == 0, "level: other 512K word, same low bits (%d)", k);
		}
		r = read(ROM0 + S0 - 1, true); CHECK(r.mask == 0, "level: the word before the site");
		r = read(ROM0 + S0 + 3, true); CHECK(r.mask == 0, "level: the word after the site");
		r = read(ROM0 + S2 + 3, true); CHECK(r.mask == 0, "level: the word after site 2");
		// the level, 1 to 10, and a fourth site with index 0 that is not used (and not ROM word 0)
		set_diff(true, 10, sites);
		r = read(ROM0 + S1 + 1, true); CHECK(r.mask == 0xFFFF && r.data == 0x000A, "level 10: %04x/%04x", r.mask, r.data);
		set_diff(true, 1, sites);
		r = read(ROM0 + S1 + 1, true); CHECK(r.mask == 0xFFFF && r.data == 0x0001, "level 1: %04x/%04x", r.mask, r.data);
		r = read(ROM0 + 0, true); CHECK(r.mask == 0, "level: a site with index 0 gave a hit on ROM word 0");
		r = read(ROM0 + 1, true); CHECK(r.mask == 0, "level: a site with index 0 gave a hit on ROM word 1");
		// en low and dif_en low switch them off
		top->en = 0; r = read(ROM0 + S0, true); CHECK(r.mask == 0, "level: en low gave a hit"); top->en = 1;
		r = read(ROM0 + S0, true); CHECK(r.mask == 0xFFFF && r.data == 0x09C0, "level: en back");
		set_diff(false, 1, sites);
		r = read(ROM0 + S0, true); CHECK(r.mask == 0, "level: dif_en low gave a hit");
		// the last words of the ROM
		const uint32_t last[4] = {0x7FFFD, 0, 0, 0};
		set_diff(true, 5, last);
		r = read(ROM1 - 2, true); CHECK(r.mask == 0xFFFF && r.data == 0x09C0, "level: site at the end, word 0");
		r = read(ROM1 - 1, true); CHECK(r.mask == 0xFFFF && r.data == 0x0005, "level: site at the end, word 1");
		r = read(ROM1, true);     CHECK(r.mask == 0xFFFF && r.data == 0x0300, "level: site at the end, word 2");
		// a cheat unit on another word works with them; on the same word the level word wins
		set_diff(true, 7, sites);
		transfer({hex(0x101000, 0x00A0, 0x00F0, false), hex(ROM0 + S0 + 1, 0x0001, 0x00FF, false)});
		r = read(0x101000, false); CHECK(r.mask == 0x00F0 && r.data == 0x00A0, "level with a RAM cheat: %04x/%04x", r.mask, r.data);
		r = read(ROM0 + S0 + 1, true); CHECK(r.mask == 0xFFFF && r.data == 0x0007, "level over a ROM cheat unit: %04x/%04x", r.mask, r.data);
		CHECK(top->units == 2, "level sites counted as units: %d", top->units);
		// a ROM download forgets the cheats, not the sites (the board's registers)
		top->clr = 1; ticks(2); top->clr = 0; ticks(2);
		r = read(ROM0 + S0, true); CHECK(r.mask == 0xFFFF && r.data == 0x09C0, "level after clr: %04x/%04x", r.mask, r.data);
		no_diff();
	}
	{
		// the stage site, both kinds, both lists
		for (int kind = 0; kind < 2; kind++)
			for (int umk3 = 0; umk3 < 2; umk3++) {
				reset_all();
				const uint32_t S = kind ? 0x1101 : 0xA8F;          // UMK3's turn load, MK3 2.1's per-fight read
				const unsigned reg = kind ? 0x00 : 0x0B;           // A0, A11
				const int n = umk3 ? 16 : 13;
				set_stage(false, umk3, S, kind, reg);
				Rd r = read(ROM0 + S, true); CHECK(r.mask == 0, "stage off: mask %04x", r.mask);
				set_stage(true, umk3, S, kind, reg);
				std::vector<int> seen(n, 0);
				int last = -1, repeats = 0, bad = 0;
				for (int t = 0; t < 3000; t++) {
					read(ROM0 + S + 7, true);                       // the CPU elsewhere between two fights
					ticks(rng() % 37);                              // ... for a while
					Rd w0 = read(ROM0 + S, true);
					int st;
					if (kind) {
						CHECK(w0.mask == 0xFFFF, "stage kind 1: mask %04x", w0.mask);
						st = st_decode(w0.data, reg);
					}
					else {
						CHECK(w0.mask == 0xFFFF && w0.data == (0x09C0 | reg), "stage kind 0 word 0: %04x/%04x", w0.mask, w0.data);
						Rd w1 = read(ROM0 + S + 1, true), w2 = read(ROM0 + S + 2, true);
						CHECK(w1.mask == 0xFFFF && w2.mask == 0xFFFF && w2.data == 0x0300, "stage kind 0 words 1-2: %04x/%04x %04x/%04x", w1.mask, w1.data, w2.mask, w2.data);
						st = w1.data;
						// the address held on word 0 (a fetch that waits): the same stage
						Rd again = read(ROM0 + S + 1, true);
						CHECK(again.data == w1.data, "stage word 1 again: %04x then %04x", w1.data, again.data);
					}
					if (kind) {
						top->wa = ROM0 + S; ticks(9);              // held: the same word
						CHECK(top->ch_data == w0.data, "stage kind 1 held: %04x then %04x", w0.data, top->ch_data);
					}
					int i = st_index(umk3, st);
					if (i < 0) bad++; else seen[i]++;
					if (st == last) repeats++;
					last = st;
				}
				CHECK(bad == 0, "stage kind %d %s: %d stages not in the list", kind, umk3 ? "UMK3" : "MK3", bad);
				CHECK(repeats == 0, "stage kind %d %s: %d repeats", kind, umk3 ? "UMK3" : "MK3", repeats);
				int lo = 1 << 30, hi = 0;
				for (int i = 0; i < n; i++) { lo = std::min(lo, seen[i]); hi = std::max(hi, seen[i]); }
				CHECK(lo > 3000 / n / 3, "stage kind %d %s: a stage came up only %d times of 3000 (most %d)", kind, umk3 ? "UMK3" : "MK3", lo, hi);
				printf("stage kind %d %s: every stage %d to %d times in 3000, no repeat\n", kind, umk3 ? "UMK3" : "MK3", lo, hi);
				// nothing for data reads, neighbours, other areas, en low, st_en low, index 0
				r = read(ROM0 + S, false); CHECK(r.mask == 0, "stage: data read of the site: %04x", r.mask);
				r = read(ROM0 + S - 1, true); CHECK(r.mask == 0, "stage: the word before the site");
				r = read(ROM0 + S + (kind ? 1 : 3), true); CHECK(r.mask == 0, "stage: the word after the site: %04x/%04x", r.mask, r.data);
				r = read(0x100000 + S, true); CHECK(r.mask == 0, "stage: the RAM word with the same low bits");
				r = read((ROM0 + S) ^ (1 << 19), true); CHECK(r.mask == 0, "stage: other 512K word, same low bits");
				top->en = 0; r = read(ROM0 + S, true); CHECK(r.mask == 0, "stage: en low gave a hit"); top->en = 1;
				set_stage(false, umk3, S, kind, reg); r = read(ROM0 + S, true); CHECK(r.mask == 0, "stage: st_en low gave a hit");
				set_stage(true, umk3, 0, kind, reg); r = read(ROM0 + 0, true); CHECK(r.mask == 0, "stage: index 0 gave a hit on ROM word 0");
				// over a cheat unit on the same word: the site's word
				set_stage(true, umk3, S, kind, reg);
				transfer({hex(ROM0 + S, 0x0001, 0x00FF, false)});
				r = read(ROM0 + S, true); CHECK(r.mask == 0xFFFF && (kind ? st_decode(r.data, reg) >= 0 : r.data == (0x09C0 | reg)), "stage over a ROM cheat unit: %04x/%04x", r.mask, r.data);
			}
		// other registers (A and B files): the word carries the site's register
		static const unsigned regs[] = {0x00, 0x0B, 0x0F, 0x10, 0x15, 0x1F};
		for (unsigned reg : regs)
			for (int kind = 0; kind < 2; kind++) {
				reset_all();
				set_stage(true, true, 0x2345, kind, reg);
				for (int t = 0; t < 200; t++) {
					read(ROM0 + 0x2345 + 5, true);
					Rd w0 = read(ROM0 + 0x2345, true);
					if (kind) CHECK(st_index(true, st_decode(w0.data, reg)) >= 0, "stage kind 1 reg %02x: %04x", reg, w0.data);
					else CHECK(w0.data == (0x09C0 | reg), "stage kind 0 reg %02x: %04x", reg, w0.data);
				}
			}
		no_stage();
	}
	printf("directed: %d checks, %d failures\n", checks, fails);

	// ---- random against the model ----
	rng.seed(seed);
	pk_slow = true;
	reset_all();
	Model m;
	int dfails = fails;
	for (int round = 0; round < rounds && fails < 40; round++) {
		std::vector<RUnit> us;
		int n = rng() % 22;
		// a pool of words so that the same word comes back across transfers and pokes repeat
		static const uint32_t pool[] = {0x100000, 0x101000, 0x106222, 0x13FFFF, 0x120000, 0x120001, 0x130001, 0xFF80000, 0xFF93A57, 0xFFFFFFF, 0xFFA0000};
		for (int i = 0; i < n; i++) {
			RUnit u;
			int k = rng() % 14;
			if (k < 11) u.wa = pool[k];
			else if (k == 11) u.wa = 0x100000 + rng() % 0x40000;
			else if (k == 12) u.wa = rng() % 0x1000000;                 // anywhere, mostly outside
			else u.wa = 0xFF80000 + rng() % 0x80000;
			u.poke = (rng() % 4) == 0;
			u.mask = (rng() % 3 == 0) ? 0xFFFF : (uint16_t)rng();
			u.data = (rng() % 3 == 0) ? 0 : (uint16_t)rng();
			us.push_back(u);
		}
		std::vector<std::string> strs;
		for (auto &u : us) strs.push_back(hex(u.wa, u.data, u.mask, u.poke));
		std::vector<Poke> want = m.load(us);
		if (rng() % 3 == 0) {
			// random attract units: ROM pool words, the neighbours and any word; some 0, at_en mostly high
			static const uint32_t rp[] = {0x00000, 0x13A57, 0x7FFFF, 0x20000, 0x1673F};
			for (int k = 0; k < 2; k++) {
				m.at_a[k] = (rng() % 3) ? rp[rng() % 5] : (rng() & 0x7FFFF);
				m.at_w[k] = (rng() % 4 == 0) ? 0 : (uint16_t)rng();
			}
			m.at_en = (rng() % 5) != 0;
			set_attract(m.at_en, m.at_a[0], m.at_w[0], m.at_a[1], m.at_w[1]);
		}
		if (rng() % 3 == 0) {
			// random level sites: ROM pool words and any word (some 0), the level 0 to 15, dif_en mostly high
			static const uint32_t rp[] = {0x00000, 0x13A57, 0x7FFFF, 0x7FFFE, 0x20000, 0x1673F, 0x36D5E};
			for (int k = 0; k < 4; k++)
				m.dif_a[k] = (rng() % 3 == 0) ? 0 : (rng() % 3) ? rp[rng() % 7] : (rng() & 0x7FFFF);
			m.dif_val = rng() & 15;
			m.dif_en = (rng() % 5) != 0;
			set_diff(m.dif_en, m.dif_val, m.dif_a);
		}
		fired.clear();
		transfer(strs);
		drain();
		CHECK(fired.size() == want.size(), "round %d: %zu pokes fired, %zu wanted", round, fired.size(), want.size());
		for (size_t i = 0; i < fired.size() && i < want.size(); i++)
			CHECK(fired[i] == want[i], "round %d poke %zu: %05x %04x %04x, wanted %05x %04x %04x", round, i,
			      fired[i].wa, fired[i].mask, fired[i].data, want[i].wa, want[i].mask, want[i].data);
		CHECK((bool)top->ovf == m.ovf, "round %d: ovf %d, wanted %d", round, top->ovf, m.ovf);
		CHECK((int)top->units == m.units(), "round %d: units %d, wanted %d", round, (int)top->units, m.units());
		for (int q = 0; q < 24; q++) {
			uint32_t wa;
			if (!m.reads.empty() && rng() % 2) wa = m.reads[rng() % m.reads.size()].wa;
			else if (rng() % 4 == 0) wa = ROM0 + m.at_a[rng() % 2] + (rng() % 5 == 0 ? (rng() % 3) - 1 : 0);   // an attract word or its neighbour
			else if (rng() % 3 == 0) wa = ROM0 + m.dif_a[rng() % 4] + (rng() % 5) - 1;                       // a level site's word or its neighbour
			else wa = pool[rng() % 11];
			bool f = rng() & 1;
			if (q % 3 == 2) wa ^= 1u << (rng() % 28);                // a neighbour or an alias of the word
			Rd w = m.read(wa, f), g = read(wa, f);
			CHECK(g.mask == w.mask && g.data == w.data, "round %d: read %07x fetch %d: %04x/%04x, wanted %04x/%04x", round, wa, f, g.mask, g.data, w.mask, w.data);
		}
		if (rng() % 16 == 0) {
			top->en = 0; m.en = false;
			Rd g = read(m.reads.empty() ? 0x100000 : m.reads[0].wa, true); CHECK(g.mask == 0, "round %d: en low gave a hit", round);
			g = read(ROM0 + m.at_a[0], true); CHECK(g.mask == 0, "round %d: en low gave an attract hit", round);
			g = read(ROM0 + m.dif_a[0], true); CHECK(g.mask == 0, "round %d: en low gave a level site hit", round);
			top->en = 1; m.en = true;
		}
	}
	CHECK(!pk_stable_fail, "a poke's fields changed while pk_req was up");
	printf("random (seed %u, %d rounds): %d checks, %d failures\n", seed, rounds, checks, fails - dfails);
	printf("%s: %d checks, %d failures\n", fails ? "FAIL" : "PASS", checks, fails);
	delete top;
	return fails ? 1 : 0;
}
