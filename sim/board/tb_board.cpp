// tb_board.cpp - full Wolf Unit board simulation (Verilator)
//
// Runs sim_top (board, DCS sound board, SDRAM controller) with:
//   - an SDRAM chip model on the controller's pins (CAS latency 3, bursts of
//     4 reads, single-word writes with DQM byte masks), loaded with the ROM
//     image tools/wunit_roms.py builds; main RAM (the top 512 KB) starts at 0
//   - a DDR3 bridge model on the Avalon port (fixed read latency, one beat a
//     clock, byte enables)
//   - video capture: the active picture of every frame, written as 32-bit
//     xRGB like MAME's screen:pixels() (tools/lua/ref_trace.lua) so the two
//     compare byte for byte
//
// Usage:
//   tb_board <rom dir> <set> <out dir> <frames to dump, comma list> [options]
//     -exit N         stop after frame N (default: the last dumped frame)
//     -press F:P:M:L  hold port P (in0/in1/in2) bits M (hex) from frame F for
//                     L frames (like WU_PRESS in ref_trace.lua)
//     -dsw HEX        DIP switches instead of the set's default
//     -buslog FILE A B   log CPU writes to the palette, blitter registers,
//                     sound latch and UMK3 palette ring (its pointer words:
//                     the .cfg's `ring`, Build 114) in frames A-B, and
//                     the blitter's interrupt and draw-done moments
//                     (tools/lua/bus_log.lua writes the same writes from MAME)
//     -nopalring      UMK3 without MAME's palette-ring penalty (compare with
//                     a MAME run under WU_NO_UMK3_HACK)
//     -ringlog W      Build 114: -buslog logs the ring's pointer words at main
//                     RAM word W (hex, e.g. 10869A) instead of the .cfg's `ring`
//     -v57            Build 114: the OSD's 57 Hz frame (277 lines; the CPU and
//                     blitter scaled to keep the game's speed)
//     -code F         at frame F, enter the game's hidden menu code (OSD "Open
//                     EJB Menu" / "Open Secret Midway Menu")
//     -alt            run the patched program copy (OSD "EJB Character
//                     Endings"; the set's .cfg must have one)
//     -kode N@F       at frame F, pick Kombat Kode N (OSD "Kombat Kodes",
//                     the player's index: tools/kombat_kodes.py --core lists
//                     them); the player's OSD messages are printed
//     -kode-clear F   at frame F, pick Clear Kombat Kode (drops the kode that is
//                     waiting or being entered; the player says which)
//     -plus           the kode player's UMK3 Plus kodes (the Ultimate Kombat Kodes,
//                     47-49, are Plus's own three, and its VS kodes 51-66, the OSD's
//                     Plus VS Kodes page: pass it for the umk3p set)
//     -level N        Fixed AI Difficulty on, level N (0-9): the board holds the
//                     game's CPU level word (the set's .cfg lvl_word, MK3 and
//                     UMK3) at N
//     -aidiff N       Fixed AI Difficulty on, level N (1-10), on Open Ice, WWF and the Hangtimes:
//                     the board gives the game N where it reads its difficulty adjustment, at
//                     the set's .cfg level_site0-3 (the index in the program ROM of the
//                     CALLA's first word; hex); -rdlog on those words shows the fetches
//     -lvlfile FILE   every write to the CPU level word as the SDRAM takes it:
//                     "fFRAME VALUE" (the level word's value as stored, after
//                     the board's replacement)
//     -pctrace FILE   write every retired instruction's PC
//     -pcframes A B   only in frames A-B (each line: frame, PC)
//     -wav FILE       the sound board's DAC words as a WAV file (16-bit mono,
//                     31250 Hz)
//     -cheat F:FILE   at frame F (0: right after reset) send the cheat units in FILE
//                     (one MRA hex string per line, e.g. "511A 1380 0000 FF00"; an
//                     empty file is an empty transfer) the way Main_MiSTer does (ROM
//                     index 255); repeatable. The engine's unit count and overflow
//                     flag are printed when a transfer ends. Every one-shot write
//                     the board makes is checked: the SDRAM word and the cache line
//                     must end up as (word & ~mask) | data unless the CPU wrote the
//                     word meanwhile (tools: tools/wolf_cheats.py writes the units)
//     -cheatmenu A:B  the cheats are off (a test menu is selected) in frames A-B
//     -attract F[:A0:W0[:A1:W1]]
//                     Sound Options, Attract Sound Always On, from frame F on (at_en);
//                     the units are the set's .cfg attract_a0 / w0 / a1 / w1 (word index in
//                     the program ROM, the word it becomes, hex) unless given here
//     -stage F:A:K:R:U
//                     Stage Order: Random from frame F on (st_en): the stage site at
//                     program ROM word index A (hex), kind K (0 MOVE @stage,Rd, 1 a one-word
//                     load), register R (hex), U 1 for UMK3's stage list (MK3's otherwise)
//     -rdlog FILE LO HI [F0 F1]
//                     log every CPU read of the words LO-HI (hex word addresses, e.g.
//                     FF93A57 or 106222) in frames F0-F1: frame, word, PC, data, and
//                     for main RAM the word the SDRAM holds at that moment
//     -rdnofetch      -rdlog leaves out the program ROM's instruction fetches (the word
//                     read is the PC's or one or two words after it)
//
// Frame numbers count the board's vertical blanks from reset; the first
// complete picture is frame 1.

#include "Vsim_top.h"
#include "Vsim_top___024root.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <map>
#include <set>
#include <string>
#include <vector>

static Vsim_top *top;
static uint64_t cyc = 0;

// ---------------------------------------------------------------- SDRAM ----
// Build 102: a 64 MB chip (512 Mbit: 4 banks, 8192 rows, 10 column bits),
// as the 64 MB and 128 MB modules have; the controller sends byte address
// bit 25 as column bit 9 (rtl/sdram.sv). sd_idx() is the chip's word index
// of a byte address, for the image and the bench's own looks into it.
static std::vector<uint16_t> sdram(32 * 1024 * 1024);      // 64 MB
static inline uint32_t sd_idx(uint32_t byte)
{
	uint32_t w = byte >> 1;                                   // [24:0]: bank [23:22], row [21:9], column [8:0]; bit 24 column 9
	return (((w >> 22) & 3) << 23) | (((w >> 9) & 0x1FFF) << 10) | (((w >> 24) & 1) << 9) | (w & 0x1FF);
}
static FILE *lvlf = nullptr;                               // -lvlfile: the CPU level word's writes
static uint32_t lvl_sd = 0;                                // its SDRAM word index (main RAM is at 0x1F80000 bytes)
static void lvl_log(uint16_t v);                           // (below, with the frame counter)
static int sd_row[4];
static std::map<uint64_t, uint16_t> sd_sched;              // cycle -> DQ value

static void sdram_after_edge()
{
	int cmd = (top->SDRAM_nRAS << 2) | (top->SDRAM_nCAS << 1) | top->SDRAM_nWE;
	int ba = top->SDRAM_BA;
	int a = top->SDRAM_A;
	if (!top->SDRAM_nCS) {
		if (cmd == 3) sd_row[ba] = a;                         // ACTIVE
		else if (cmd == 5) {                                  // READ, burst of 4
			uint32_t base = ((uint32_t)ba << 23) | ((uint32_t)sd_row[ba] << 10) | (a & 0x3FF);
			for (int k = 0; k < 4; k++)
				sd_sched[cyc + 3 + k] = sdram[(base & ~3u) | ((base + k) & 3)];
		}
		else if (cmd == 4) {                                  // WRITE, one word
			uint32_t w = ((uint32_t)ba << 23) | ((uint32_t)sd_row[ba] << 10) | (a & 0x3FF);
			uint16_t d = top->SDRAM_DQ_O;
			uint16_t &m = sdram[w];
			if (!top->SDRAM_DQML) m = (m & 0xFF00) | (d & 0x00FF);
			if (!top->SDRAM_DQMH) m = (m & 0x00FF) | (d & 0xFF00);
			if (lvlf && w == lvl_sd) lvl_log(m);
		}
	}
	auto it = sd_sched.find(cyc);
	if (it != sd_sched.end()) {
		top->SDRAM_DQ_I = it->second;
		sd_sched.erase(it);
	}
}

// ----------------------------------------------------------------- DDR3 ----
static const uint32_t DDR_BASE = 0x06000000;               // beat address of the frame store
static std::vector<uint64_t> ddr(0x20000);                  // 1 MB
static int ddr_wr_left = 0;
static uint32_t ddr_wr_addr = 0;
struct DdrRead { uint64_t at; uint32_t addr; int left; };
static std::deque<DdrRead> ddr_rq;
static const int DDR_LATENCY = 18;

static uint64_t &ddr_at(uint32_t beat)
{
	static uint64_t dummy;
	uint32_t i = beat - DDR_BASE;
	if (i >= ddr.size()) { dummy = 0; return dummy; }
	return ddr[i];
}

static void ddr_before_edge()
{
	top->ddr_busy = 0;
	if (top->ddr_we) {
		if (ddr_wr_left == 0) {
			ddr_wr_addr = top->ddr_addr;
			ddr_wr_left = top->ddr_burstcnt;
		}
		uint64_t &m = ddr_at(ddr_wr_addr);
		uint64_t d = top->ddr_din;
		for (int b = 0; b < 8; b++)
			if ((top->ddr_be >> b) & 1)
				m = (m & ~(0xFFull << (8 * b))) | (d & (0xFFull << (8 * b)));
		ddr_wr_addr++;
		ddr_wr_left--;
	}
	if (top->ddr_rd)
		ddr_rq.push_back({cyc + DDR_LATENCY, (uint32_t)top->ddr_addr, (int)top->ddr_burstcnt});

	top->ddr_dout_ready = 0;
	if (!ddr_rq.empty() && ddr_rq.front().at <= cyc) {
		DdrRead &r = ddr_rq.front();
		top->ddr_dout = ddr_at(r.addr);
		top->ddr_dout_ready = 1;
		r.addr++;
		if (--r.left == 0) ddr_rq.pop_front();
	}
}

static void apply_inputs();

// ---------------------------------------------------------------- video ----
static std::vector<uint32_t> frame_px, line_px;
static bool prev_hb = true, prev_vb = true;
static int frame_no = 0;
static void lvl_log(uint16_t v) { fprintf(lvlf, "f%05d %04x\n", frame_no, v); fflush(lvlf); }
static uint64_t frame_cyc = 0;           // clock of the last frame start (bus log stamps)
static std::set<int> dump_frames;
static std::string out_dir, set_name;
static unsigned ring_lo = 0x106A06;      // Build 114: the palette ring's pointer words (-buslog)

static void video_sample()
{
	bool hb = top->vid_hb, vb = top->vid_vb;
	if (!hb && !vb)
		line_px.push_back(0xFF000000u | (top->vid_r << 16) | (top->vid_g << 8) | top->vid_b);
	if (hb && !prev_hb && !line_px.empty()) {
		frame_px.insert(frame_px.end(), line_px.begin(), line_px.end());
		static size_t width = 0;
		if (width && line_px.size() != width)
			fprintf(stderr, "frame %d: line of %zu pixels (expected %zu)\n", frame_no + 1, line_px.size(), width);
		width = line_px.size();
		line_px.clear();
	}
	if (vb && !prev_vb) {
		frame_no++;
		frame_cyc = cyc;
		apply_inputs();          // at the start of vertical blank, as MAME's frame notifier
		if (dump_frames.count(frame_no)) {
			char name[512];
			snprintf(name, sizeof name, "%s/frame_%05d.rgb", out_dir.c_str(), frame_no);
			FILE *f = fopen(name, "wb");
			fwrite(frame_px.data(), 4, frame_px.size(), f);
			fclose(f);
			fprintf(stderr, "frame %d dumped (%zu pixels) at cycle %llu\n", frame_no, frame_px.size(),
			        (unsigned long long)cyc);
		}
		frame_px.clear();
	}
	prev_hb = hb;
	prev_vb = vb;
}

// ------------------------------------------------------------- cheats ----
struct CheatSend { int frame; std::vector<uint16_t> words; bool done = false; };
static std::vector<CheatSend> cheat_sends;
static CheatSend *cheat_cur = nullptr;
static size_t cheat_pos = 0;
static int cheat_gap = 0;
static size_t cheat_units_sent = 0;
static uint64_t cheat_report_at = 0;
static int cheat_en_from = -1, cheat_en_to = -1;          // -cheatmenu: cheats off in these frames
static int attract_from = -1;                             // -attract: at_en from this frame
static int stage_from = -1;                               // -stage: st_en from this frame
static unsigned st_a = 0, st_kind = 0, st_reg = 0, st_umk3 = 0;
static bool at_over = false;                              // ... with units of its own
static unsigned at_a[2], at_w[2];
static FILE *rdlog = nullptr;
static bool rd_nofetch = false;
static uint64_t rom_dist[5];                              // ROM reads by words from the PC: 0, 1, 2, 3-15, further
static uint32_t rd_lo = 0, rd_hi = 0;
static int rd_f0 = 0, rd_f1 = 1 << 30;
static int pk_total = 0, pk_ok = 0, pk_over = 0, pk_bad = 0, pk_cache_bad = 0, pk_cache_skip = 0;

struct PokeWatch { uint64_t at; int frame; uint32_t wa; uint16_t mask, data, before; bool overwritten; bool done1, done2; };
static std::vector<PokeWatch> pkw;
static inline uint32_t sd_ram(uint32_t wa) { return sd_idx(0x1F80000 + 2 * wa); }   // main RAM word wa in the SDRAM model

static std::vector<uint16_t> load_cheat_words(const char *path)
{
	std::vector<uint16_t> w;
	FILE *f = fopen(path, "r");
	if (!f) { perror(path); exit(1); }
	char line[256];
	while (fgets(line, sizeof line, f)) {
		const char *p = line;
		while (*p == ' ' || *p == '\t') p++;
		if (*p == '#' || *p == '\n' || *p == '\r' || !*p) continue;
		unsigned a, b;
		int n;
		int got = 0;
		while (sscanf(p, " %2x%2x%n", &a, &b, &n) == 2) { w.push_back(a | b << 8); p += n; got++; }
		if (got != 4) { fprintf(stderr, "%s: a unit has 4 words: %s", path, line); exit(1); }
	}
	fclose(f);
	return w;
}

// one clock of the HPS side: the words of a transfer, one every other clock
static void cheat_step()
{
	top->ch_wr = 0;
	if (!cheat_cur) {
		for (auto &c : cheat_sends)
			if (!c.done && frame_no >= c.frame) { cheat_cur = &c; cheat_pos = 0; cheat_gap = 3; break; }
		top->ch_dl = 0;
		return;
	}
	top->ch_dl = 1;
	if (cheat_gap > 0) { cheat_gap--; return; }
	if (cheat_pos < cheat_cur->words.size()) {
		top->ch_wr = 1;
		top->ch_wi = cheat_pos;
		top->ch_wd = cheat_cur->words[cheat_pos++];
		cheat_gap = 1;
	}
	else if (cheat_gap == 0) {
		cheat_units_sent = cheat_cur->words.size() / 4;
		cheat_cur->done = true;
		cheat_cur = nullptr;
		top->ch_dl = 0;
		cheat_report_at = cyc + 200;
	}
}

// --------------------------------------------------------------- inputs ----
struct Press { int frame, port; uint16_t mask; int len; };
static std::vector<Press> presses;

static void apply_inputs()
{
	uint16_t in[3] = {0xFFFF, 0xFFFF, 0xFFFF};
	for (auto &p : presses)
		if (frame_no >= p.frame && frame_no < p.frame + p.len)
			in[p.port] &= ~p.mask;
	top->in0 = in[0];
	top->in1 = in[1];
	top->in2 = in[2];
}

// ----------------------------------------------------------------- main ----
int main(int argc, char **argv)
{
	if (argc < 5) {
		fprintf(stderr, "usage: tb_board <rom dir> <set> <out dir> <frames> [options]\n");
		return 1;
	}
	std::string romdir = argv[1];
	set_name = argv[2];
	out_dir = argv[3];
	int last = 0;
	for (char *t = strtok(argv[4], ","); t; t = strtok(nullptr, ",")) {
		dump_frames.insert(atoi(t));
		last = std::max(last, atoi(t));
	}
	int exit_at = last;
	FILE *pct = nullptr;
	int pc_from = 0, pc_to = 1 << 30;
	int dsw_override = -1;
	bool no_pal_ring = false;
	bool v57 = false;              // Build 114: -v57, the 57 Hz frame
	unsigned ring_log = 0;         // Build 114: -ringlog W, log the ring at W (main RAM word) instead of the .cfg's
	int code_frame = -1;
	int kode_n = -1, kode_frame = -1, kode_clear_frame = -1;
	bool kode_plus = false;
	int level = -1;
	int dif_level = -1;
	bool use_alt = false;
	FILE *wav = nullptr;
	FILE *bl = nullptr;
	int bl_from = 0, bl_to = 0;
	for (int i = 5; i < argc; i++) {
		if (!strcmp(argv[i], "-exit")) exit_at = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-dsw")) dsw_override = strtol(argv[++i], nullptr, 16);
		else if (!strcmp(argv[i], "-nopalring")) no_pal_ring = true;
		else if (!strcmp(argv[i], "-v57")) v57 = true;
		else if (!strcmp(argv[i], "-ringlog") && i + 1 < argc) ring_log = strtoul(argv[++i], nullptr, 16);
		else if (!strcmp(argv[i], "-code")) code_frame = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-alt")) use_alt = true;
		else if (!strcmp(argv[i], "-level")) level = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-aidiff")) dif_level = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-lvlfile")) lvlf = fopen(argv[++i], "w");
		else if (!strcmp(argv[i], "-kode")) sscanf(argv[++i], "%d@%d", &kode_n, &kode_frame);
		else if (!strcmp(argv[i], "-kode-clear")) kode_clear_frame = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-plus")) kode_plus = true;       // the kode player's Plus kodes (UMK3 Plus)
		else if (!strcmp(argv[i], "-buslog")) {
			bl = fopen(argv[++i], "w");
			bl_from = atoi(argv[++i]);
			bl_to = atoi(argv[++i]);
		}
		else if (!strcmp(argv[i], "-pctrace")) pct = fopen(argv[++i], "w");
		else if (!strcmp(argv[i], "-pcframes")) { pc_from = atoi(argv[++i]); pc_to = atoi(argv[++i]); }
		else if (!strcmp(argv[i], "-wav")) {
			wav = fopen(argv[++i], "wb");
			if (!wav) { perror(argv[i]); return 1; }
			fwrite(std::string(44, '\0').data(), 1, 44, wav);    // header at the end
		}
		else if (!strcmp(argv[i], "-cheat")) {
			int fr; char path[400];
			if (sscanf(argv[++i], "%d:%399s", &fr, path) != 2) { fprintf(stderr, "-cheat F:FILE\n"); return 1; }
			CheatSend c; c.frame = fr; c.words = load_cheat_words(path);
			cheat_sends.push_back(c);
		}
		else if (!strcmp(argv[i], "-cheatmenu")) sscanf(argv[++i], "%d:%d", &cheat_en_from, &cheat_en_to);
		else if (!strcmp(argv[i], "-attract")) {
			unsigned a0, w0, a1, w1;
			int n = sscanf(argv[++i], "%d:%x:%x:%x:%x", &attract_from, &a0, &w0, &a1, &w1);
			if (n >= 3) { at_over = true; at_a[0] = a0; at_w[0] = w0; at_a[1] = n >= 5 ? a1 : 0; at_w[1] = n >= 5 ? w1 : 0; }
		}
		else if (!strcmp(argv[i], "-stage"))
			sscanf(argv[++i], "%d:%x:%u:%x:%u", &stage_from, &st_a, &st_kind, &st_reg, &st_umk3);
		else if (!strcmp(argv[i], "-rdlog")) {
			rdlog = fopen(argv[++i], "w");
			rd_lo = strtoul(argv[++i], nullptr, 16);
			rd_hi = strtoul(argv[++i], nullptr, 16);
			if (i + 2 < argc && argv[i + 1][0] != '-' && argv[i + 2][0] != '-') { rd_f0 = atoi(argv[++i]); rd_f1 = atoi(argv[++i]); }
		}
		else if (!strcmp(argv[i], "-rdnofetch")) rd_nofetch = true;
		else if (!strcmp(argv[i], "-press")) {
			Press p; char port[8];
			sscanf(argv[++i], "%d:%7[^:]:%hx:%d", &p.frame, port, &p.mask, &p.len);
			p.port = port[2] - '0';
			presses.push_back(p);
		}
	}
	Verilated::commandArgs(argc, argv);
	top = new Vsim_top;

	// ROM image and configuration
	std::string base = romdir + "/" + set_name;
	FILE *f = fopen((base + ".rom").c_str(), "rb");
	if (!f) { perror("rom"); return 1; }
	std::vector<uint8_t> img;
	uint8_t buf[65536];
	size_t n;
	while ((n = fread(buf, 1, sizeof buf, f)) > 0) img.insert(img.end(), buf, buf + n);
	fclose(f);
	for (size_t i = 0; i + 1 < img.size(); i += 2) sdram[sd_idx(i)] = img[i] | (img[i + 1] << 8);

	std::map<std::string, std::string> cfg;
	f = fopen((base + ".cfg").c_str(), "r");
	char line[256];
	while (fgets(line, sizeof line, f)) {
		char k[64], v[192];
		if (sscanf(line, "%63s %191[^\n]", k, v) == 2) cfg[k] = v;
	}
	fclose(f);
	uint64_t slots = 0;
	{
		unsigned s[8];
		sscanf(cfg["slots"].c_str(), "%x %x %x %x %x %x %x %x", &s[0], &s[1], &s[2], &s[3], &s[4], &s[5], &s[6], &s[7]);
		for (int i = 0; i < 8; i++) slots |= (uint64_t)s[i] << (8 * i);
	}
	int game = atoi(cfg["game"].c_str());
	top->gfx_slots = slots;
	top->year = atoi(cfg["year"].c_str());
	top->io_remap = atoi(cfg["io_remap"].c_str());
	top->pal_ring = (game == 1) && !no_pal_ring;      // UMK3 (all three sets in MAME)
	// Build 114: the ring's pointer words (the .cfg's `ring`, a main RAM word
	// address such as 10869A; absent: MAME's 106A06), as config bytes 1070-1072
	unsigned ring_w = cfg.count("ring") ? strtoul(cfg["ring"].c_str(), nullptr, 16) : 0x106A06;
	top->ring_wa = ring_w & 0x3FFFF;
	ring_lo = ring_log ? ring_log : ring_w;
	top->vtiming = v57;
	unsigned alt = strtoul(cfg["alt"].c_str(), nullptr, 16);
	if (use_alt && !alt) { fprintf(stderr, "-alt: %s has no patched program copy\n", argv[2]); return 1; }
	top->prog_base = use_alt ? (alt >> 13) : 0;
	top->prog_lo = strtoul(cfg["prog_lo"].c_str(), nullptr, 16) >> 13;   // Build 102 (Mortal Kombat Trilogy); absent: 0
	top->snd_hi  = strtoul(cfg["snd_hi"].c_str(), nullptr, 16) >> 13;
	top->code_sel = (game == 0 || game == 1) ? 1 : (game == 4) ? 2 : 0;
	top->code_start = 0;
	top->kode_sel = 0;
	top->kode_clr = 0;
	top->kode_idx = kode_n >= 0 ? kode_n : 0;
	top->kode_plus = kode_plus;
	top->kode_state = strtoul(cfg["kode_state"].c_str(), nullptr, 16);
	unsigned lvl_word = strtoul(cfg["lvl_word"].c_str(), nullptr, 16);
	top->lvl_wa = lvl_word;
	top->lvl_val = level >= 0 ? level : 0;
	top->lvl_on = level >= 0 && lvl_word != 0;
	lvl_sd = sd_ram(lvl_word);
	if (level >= 0 && !lvl_word) { fprintf(stderr, "-level: %s has no CPU level word\n", argv[2]); return 1; }
	{
		// Fixed AI Difficulty on Open Ice, WWF, the Hangtimes: the MRA's four call sites, 19 bits each in dif_a
		char key[16];
		bool any = false;
		for (int w = 0; w < 3; w++) top->dif_a[w] = 0;
		for (int k = 0; k < 4; k++) {
			snprintf(key, sizeof key, "level_site%d", k);
			uint32_t a = strtoul(cfg[key].c_str(), nullptr, 16) & 0x7FFFF;
			any |= a != 0;
			for (int b = 0; b < 19; b++)
				if ((a >> b) & 1) top->dif_a[(19 * k + b) >> 5] |= 1u << ((19 * k + b) & 31);
		}
		if (dif_level >= 0 && !any) { fprintf(stderr, "-aidiff: %s has no difficulty sites\n", argv[2]); return 1; }
		top->dif_val = dif_level >= 0 ? dif_level : 0;
		top->dif_en = dif_level >= 0 && any;
	}
	top->dsw = dsw_override >= 0 ? dsw_override : strtol(cfg["dsw"].c_str(), nullptr, 16);
	apply_inputs();
	if (!at_over) {
		at_a[0] = strtoul(cfg["attract_a0"].c_str(), nullptr, 16); at_w[0] = strtoul(cfg["attract_w0"].c_str(), nullptr, 16);
		at_a[1] = strtoul(cfg["attract_a1"].c_str(), nullptr, 16); at_w[1] = strtoul(cfg["attract_w1"].c_str(), nullptr, 16);
	}
	top->at_a0 = at_a[0]; top->at_w0 = at_w[0]; top->at_a1 = at_a[1]; top->at_w1 = at_w[1];
	top->st_a = st_a & 0x7FFFF; top->st_kind = st_kind & 1; top->st_reg = st_reg & 31; top->st_umk3 = st_umk3 & 1; top->st_en = 0;
	top->at_en = 0;
	top->ch_en = 1;
	top->ch_clr = 0;
	top->ch_dl = 0;
	top->ch_wr = 0;
	top->ch_wi = 0;
	top->ch_wd = 0;

	// reset: the SDRAM controller initialises first
	top->reset = 1;
	top->sdram_init = 1;
	top->clk = 0;
	top->eval();
	for (int i = 0; i < 20000; i++) {
		if (i == 100) top->sdram_init = 0;
		top->ch_clr = (i >= 10 && i < 14);                  // the download that precedes the reset
		ddr_before_edge();
		top->clk = 1; top->eval();
		sdram_after_edge();
		top->clk = 0; top->eval();
		cyc++;
	}
	top->reset = 0;

	bool code_done = false, kode_done = false;
	static const char *kode_msg[17] = {"", "Kode set for next VS screen", "Kode set for next game over", "Kombat Kode entered",
	                                   "", "", "", "", "", "", "", "", "", "", "",
	                                   "Kombat Kode cleared", "No Kombat Kode was waiting"};
	bool clear_done = false;
	while (frame_no < exit_at) {
		// the OSD trigger: one clock
		top->code_start = !code_done && code_frame >= 0 && frame_no >= code_frame;
		if (top->code_start) code_done = true;
		top->kode_sel = !kode_done && kode_n >= 0 && frame_no >= kode_frame;
		if (top->kode_sel) kode_done = true;
		top->kode_clr = !clear_done && kode_clear_frame >= 0 && frame_no >= kode_clear_frame;
		if (top->kode_clr) clear_done = true;
		cheat_step();
		top->ch_en = !(cheat_en_from >= 0 && frame_no >= cheat_en_from && frame_no <= cheat_en_to);
		top->at_en = attract_from >= 0 && frame_no >= attract_from;
		top->st_en = stage_from >= 0 && frame_no >= stage_from;
		ddr_before_edge();
		bool ce = top->ce_pix;
		top->clk = 1; top->eval();
		sdram_after_edge();
		if (cheat_report_at && cyc >= cheat_report_at) {
			fprintf(stderr, "frame %d: cheat transfer of %zu units: engine holds %d, overflow %d\n", frame_no,
			        cheat_units_sent, (int)top->ch_units, (int)top->ch_ovf);
			cheat_report_at = 0;
		}
		if (rdlog && top->dbg_rd && (top->dbg_raddr >> 19) == 0x1FF) {
			uint32_t dl = (top->dbg_raddr - (top->dbg_rpc >> 4)) & 0x7FFFF;
			rom_dist[dl < 3 ? dl : dl < 16 ? 3 : 4]++;
		}
		if (rdlog && top->dbg_rd && frame_no >= rd_f0 && frame_no <= rd_f1 && top->dbg_raddr >= rd_lo && top->dbg_raddr <= rd_hi) {
			uint32_t ra = top->dbg_raddr, rpc = top->dbg_rpc;
			bool fetch = (rpc >> 23) == 0x1FF && ((ra - (rpc >> 4)) & 0x7FFFF) < 3 && (ra >> 19) == 0x1FF;
			if (!(rd_nofetch && fetch)) {
				if ((ra >> 18) == 4)
					fprintf(rdlog, "f%05d %07x pc %08x %04x ram %04x\n", frame_no, ra, rpc, (unsigned)top->dbg_rdata, sdram[sd_ram(ra & 0x3FFFF)]);
				else
					fprintf(rdlog, "f%05d %07x pc %08x %04x\n", frame_no, ra, rpc, (unsigned)top->dbg_rdata);
			}
		}
		// one-shot writes: what the board did must be (word & ~mask) | data in the SDRAM and the cache
		if (top->dbg_wr)
			for (auto &w : pkw)
				if (!w.done1 && (top->dbg_waddr == 0x100000u + w.wa)) w.overwritten = true;
		if (top->dbg_pk_done) {
			PokeWatch w = {cyc, frame_no, (uint32_t)top->dbg_pk_wa, (uint16_t)top->dbg_pk_mask, (uint16_t)top->dbg_pk_data,
			               sdram[sd_ram(top->dbg_pk_wa)], false, false, false};
			pkw.push_back(w);
			pk_total++;
			fprintf(stderr, "frame %d: poke word %06x mask %04x data %04x (the word was %04x)\n", frame_no, 0x100000 + w.wa, w.mask, w.data, w.before);
		}
		for (auto &w : pkw) {
			uint16_t want = (w.before & ~w.mask) | w.data;
			if (!w.done2 && cyc >= w.at + 40) {
				// the cache line holds the merged word when it is still the line
				uint32_t idx = (w.wa >> 2) & 0x7FF;
				auto *r = top->rootp;
				uint8_t tag = r->sim_top__DOT__board__DOT__mc_tag[idx];
				uint16_t cw = (w.wa & 3) == 0 ? r->sim_top__DOT__board__DOT__mc_d0[idx] :
				              (w.wa & 3) == 1 ? r->sim_top__DOT__board__DOT__mc_d1[idx] :
				              (w.wa & 3) == 2 ? r->sim_top__DOT__board__DOT__mc_d2[idx] : r->sim_top__DOT__board__DOT__mc_d3[idx];
				if (w.overwritten) pk_cache_skip++;
				else if (tag != (uint8_t)(0x20 | (w.wa >> 13))) pk_cache_skip++;     // the line was replaced
				else if (cw != want) {
					pk_cache_bad++;
					fprintf(stderr, "POKE CACHE WRONG: word %06x cache %04x, wanted %04x\n", 0x100000 + w.wa, cw, want);
				}
				w.done2 = true;
			}
			if (!w.done1 && cyc >= w.at + 300) {
				uint16_t got = sdram[sd_ram(w.wa)];
				if (w.overwritten) pk_over++;
				else if (got == want) pk_ok++;
				else {
					pk_bad++;
					fprintf(stderr, "POKE SDRAM WRONG: word %06x holds %04x, wanted %04x (was %04x, mask %04x, data %04x)\n",
					        0x100000 + w.wa, got, want, w.before, w.mask, w.data);
				}
				w.done1 = true;
			}
		}
		if (ce) video_sample();
		if (wav && top->snd_strobe) {
			uint8_t w[2] = { (uint8_t)top->snd_sample, (uint8_t)(top->snd_sample >> 8) };
			fwrite(w, 1, 2, wav);
		}
		if (top->kode_info_req)
			fprintf(stderr, "frame %d: OSD info %d: %s\n", frame_no, top->kode_info,
			        top->kode_info < 17 && *kode_msg[top->kode_info] ? kode_msg[top->kode_info] : "?");
		if (pct && top->dbg_retire && frame_no >= pc_from && frame_no <= pc_to)
			fprintf(pct, "%05d %08x\n", frame_no, top->dbg_pc);
		static bool irq_d = false, drawn_d = false;
		if (bl && frame_no >= bl_from && frame_no <= bl_to) {
			if (top->dbg_dma_irq != irq_d) {
				int debt = ((int)(top->rootp->sim_top__DOT__board__DOT__cpu__DOT__debt << 8)) >> 8;
				fprintf(bl, "f%05d %8.2f %08x irq %d debt %d\n", frame_no, (cyc - frame_cyc) / 96.0, top->dbg_pc, top->dbg_dma_irq, debt);
			}
			if (top->dbg_dma_drawn && !drawn_d)
				fprintf(bl, "f%05d %8.2f %08x drawn\n", frame_no, (cyc - frame_cyc) / 96.0, top->dbg_pc);
		}
		irq_d = top->dbg_dma_irq; drawn_d = top->dbg_dma_drawn;
		if (bl && top->dbg_wr && frame_no >= bl_from && frame_no <= bl_to) {
			unsigned a = top->dbg_waddr, d = top->dbg_wdata;
			if (a >= 0x188000 && a <= 0x18FFFF)
				fprintf(bl, "f%05d %8.2f %08x pal %04x %04x\n", frame_no, (cyc - frame_cyc) / 96.0, top->dbg_pc, a - 0x188000, d);
			else if ((a >> 16) == 0x1A && ((a >> 4) & 0x7FF) == 0)     // + mirror
				fprintf(bl, "f%05d %8.2f %08x dma %x %04x\n", frame_no, (cyc - frame_cyc) / 96.0, top->dbg_pc, a & 15, d);
			else if (a >= ring_lo && a <= ring_lo + 3)
				fprintf(bl, "f%05d %8.2f %08x ring %x %04x\n", frame_no, (cyc - frame_cyc) / 96.0, top->dbg_pc, a - ring_lo, d);
			else if ((a >> 1) == (0x168000 >> 1))
				fprintf(bl, "f%05d %8.2f %08x snd %04x\n", frame_no, (cyc - frame_cyc) / 96.0, top->dbg_pc, d);
		}
		top->clk = 0; top->eval();
		cyc++;
	}
	if (pct) fclose(pct);
	if (bl) fclose(bl);
	if (rdlog) {
		fclose(rdlog);
		fprintf(stderr, "program ROM reads by distance in words from the PC: 0 %llu, 1 %llu, 2 %llu, 3-15 %llu, further %llu\n",
		        (unsigned long long)rom_dist[0], (unsigned long long)rom_dist[1], (unsigned long long)rom_dist[2],
		        (unsigned long long)rom_dist[3], (unsigned long long)rom_dist[4]);
	}
	if (pk_total || !cheat_sends.empty())
		fprintf(stderr, "pokes: %d written, SDRAM right %d, overwritten by the game %d, wrong %d; cache wrong %d (%d lines gone or overwritten)\n",
		        pk_total, pk_ok, pk_over, pk_bad, pk_cache_bad, pk_cache_skip);
	int rc = (pk_bad || pk_cache_bad) ? 2 : 0;
	if (wav) {
		// RIFF header: PCM, mono, 31250 Hz, 16 bits
		uint32_t data = ftell(wav) - 44;
		auto u32 = [&](uint32_t v) { fputc(v, wav); fputc(v >> 8, wav); fputc(v >> 16, wav); fputc(v >> 24, wav); };
		auto u16 = [&](uint16_t v) { fputc(v, wav); fputc(v >> 8, wav); };
		fseek(wav, 0, SEEK_SET);
		fputs("RIFF", wav); u32(36 + data); fputs("WAVEfmt ", wav);
		u32(16); u16(1); u16(1); u32(31250); u32(62500); u16(2); u16(16);
		fputs("data", wav); u32(data);
		fclose(wav);
	}
	delete top;
	return rc;
}
