// ============================================================================
//  tb_finish.cpp - the finishing move player (rtl/wunit_finish.sv) on its own
//
//  Plays a FINISH HIM to the player through main RAM writes as the game
//  makes them (state variable, player blocks, the fighters' objects and
//  positions, the FINISH HIM state), picks a move, and writes what the
//  player holds on the controls, one line per running frame from the pick
//  until it is done:
//      IN0 IN1          (hex, active high)
//  then its OSD messages as "info N". tools/lua/finishing_moves.lua plays
//  such lines in MAME (tools/finishing_moves.py --mame ... --rtl).
//
//  Build 54: a pick arms the move (it plays at the winner's FINISH HIM). By
//  default the pick comes with FINISH HIM already running, and the lines end
//  as soon as the player is idle (a move set for a winner who is not at the
//  distance, or who is not the picked fighter, stays set: -wait N keeps the
//  frames going for N idle frames, to see it start); -fhat F picks first
//  and has FINISH HIM start F frames later.
//
//  Usage: Vwunit_finish [-umk3] [-table T] [-winner 1|2] [-left] [-opt N]
//                       [-char C] [-slot S] [-kstate W] [-nofinish]
//                       [-cfg FILE [-take F] [-only] [-nosite]]
//                       [-fhat F] [-wait N] [-clear F] [-again F] [-maxf N]
//                       [-wins N]
//    -umk3      UMK3's RAM layout (default MK3's)
//    -table T   MRA config byte 14 (default 1)
//    -winner P  the player who won (default 1)
//    -left      the winner stands right of the loser (faces left)
//    -opt N     the OSD's character option (default 0)
//    -char C    the winner's character as the game numbers it (default 0)
//    -slot S    the move (0-5, 6 the Mercy)
//    -kstate W  the state variable's main RAM word (default 6096)
//    -dist D    the fighters stand D pixels apart (default 100)
//    -nofinish  FINISH HIM is not running
//    -fhat F    the move is picked first and FINISH HIM starts F frames later
//               (default: it is running at the pick)
//    -wait N    go on while the player is idle for up to N frames (a line a
//               frame, 0000 0000): a move set waits for its FINISH HIM, the
//               winner's distance, a retry (default 0: stop when idle)
//    -clear F   F frames after the pick the OSD's Clear line is used
//    -again F   with -ends: FINISH HIM runs again F frames after it ended (the
//               next FINISH HIM, with the same fighters)
//    -maxf N    at most N frames (default 1000)
//    -wins N    the loser has won N rounds (default 1: round 3 of a 1-1 match,
//               where the game's Mercy works; with 0 the Mercy waits, message 14)
//    -ends F    FINISH HIM ends F frames after the player starts (the
//               state word goes to 1, as the game does when it runs out)
//    -walk F D  F frames after the player starts the winner has walked to
//               D pixels from the loser
//    -replay F  no fight is made up: the main RAM writes in file F (tools/
//               lua/finishing_moves.lua's FM_DUMP: "frame word value", hex
//               words) are written to the player frame by frame and it
//               prints what it keeps of them, a line a frame:
//                   T frame fh e1 e2 c1 c2 x1 x2 w1 w2    (hex; w: has won a round)
//               (sim/finish/check_replay.py compares that with the game's).
//               A line "frame fffff 0" in F is the frame the move was picked
//               at: the player then picks it (-slot -opt -cfg -table as
//               usual) in the game as it was, and prints "P frame", its
//               messages ("info N") and, while it plays, "R frame IN0 IN1 patch"
//    -cfg FILE  the MRA's configuration bytes (1056 of them): the direct
//               finisher flags (byte 15) and sites (bytes 32 on), and the
//               table (byte 14) unless -table is given. The lines then also
//               say "patch on WWWWW" / "patch off" when the player turns the
//               board's one-word ROM read patch on (word WWWWW, hex) and off
//    -take F    the game starts the move F frames after the patch went on:
//               it writes the finishing move type (1 Fatality ... 5 Babality)
//    -noise F   F frames after the patch went on the game writes other words
//               (the next one after the finishing move type, and a 0 to it):
//               none of that is the game starting the move
//    -reset F   the core is reset F frames after the patch went on
//    -only      direct finishers only (config flag bit 1)
//    -nogate    the distance gate is off (config flag bit 2 not set)
//    (the config flag bit 3, UMK3 Plus, also sets fd_plus: its Close moves'
//    windows end nearer, a refused move is tried again, the Mercy is entered
//    whether or not the loser has won a round)
//    -nosite    the picked move has no site
//    (a 1064-byte -cfg, Build 89: bytes 1056-1061 are the fighters' dizzy and
//    stance loops, tools/finish_ready.py; the player then follows the fighters'
//    processes, which the bench keeps in the player blocks' words 4-5 and
//    writes the resume addresses of, process words 0Eh-0Fh)
//    -noready   leave the two loops out (as an MRA from before Build 89)
//    -dizzy F   the loser stands dizzy from F frames after the player starts
//               (before: knocked back); default 0, from the start
//    -stance F  the winner stands from F frames after the player starts
//               (before: getting over the last hit); default 0
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
// ============================================================================

#include "Vwunit_finish.h"
#include "Vwunit_finish___024root.h"
#include "verilated.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <vector>

static Vwunit_finish *top;

// the MRA's table of direct finisher sites, as the top level keeps it (a
// RAM read a clock after the address)
static unsigned fd_lo[256], fd_hi[256];
static bool patch_log = false, last_en = false;

static bool log_info = false;        // -replay: every message the player gives, whenever

// Build 84: the winner's own controls are held off while a program plays, and
// only then (mask0 / mask1 follow run and the winner's side by one clock, as
// press0 / press1 do); every clock is looked at, a wrong one fails the run
static unsigned mask_err = 0;
static bool mask_run = false, mask_p2 = false, mask_take = false, mask_held = false;

static void tick()
{
	unsigned a = top->fd_a;
	top->clk = 0; top->eval();
	top->clk = 1; top->eval();
	{
		// Build 89: all of them once the player has taken the controls (take), only
		// the buttons while a charge holds its button before its READY
		unsigned w0 = !mask_run ? 0 : mask_take ? (mask_p2 ? 0x7F00 : 0x007F) : mask_held ? (mask_p2 ? 0x7000 : 0x0070) : 0;
		unsigned w1 = !mask_run ? 0 : (mask_take || mask_held) ? (mask_p2 ? 0x0070 : 0x0007) : 0;
		if (top->mask0 != w0 || top->mask1 != w1) mask_err++;
		mask_run  = top->rootp->wunit_finish__DOT__run;
		mask_p2   = top->rootp->wunit_finish__DOT__p2;
		mask_take = top->rootp->wunit_finish__DOT__take;
		mask_held = top->rootp->wunit_finish__DOT__held != 0;
	}
	if (log_info && top->info_req) printf("info %d\n", top->info);
	top->fd_ql = fd_lo[a & 255];
	top->fd_qh = fd_hi[a & 255];
	if (patch_log && top->fp_en != last_en) {
		last_en = top->fp_en;
		if (last_en) printf("patch on %05X\n", top->fp_wa);
		else printf("patch off\n");
	}
}

static void ram_write(unsigned word, unsigned data)
{
	top->ram_wr = 1;
	top->ram_wa = word;
	top->ram_wd = data;
	tick();
	top->ram_wr = 0;
	for (int i = 0; i < 4; i++) tick();
}

int main(int argc, char **argv)
{
	bool umk3 = false, left = false, finish = true, only = false, nosite = false, have_table = false, nogate = false;
	int table = 1, winner = 1, opt = 0, chr = 0, slot = 0, take = -1, rst = -1, noise = -1, dist = 100, ends = -1, walkf = -1, walkd = 0;
	int fhat = -1, wait = 0, clearf = -1, maxf = 1000, again = -1, wins = 1, dizf = 0, stnf = 0;
	bool noready = false;
	unsigned kst = 0x6096;
	const char *cfgfile = nullptr, *replay = nullptr;
	for (int i = 1; i < argc; i++) {
		if (!strcmp(argv[i], "-umk3")) umk3 = true;
		else if (!strcmp(argv[i], "-left")) left = true;
		else if (!strcmp(argv[i], "-nofinish")) finish = false;
		else if (!strcmp(argv[i], "-only")) only = true;
		else if (!strcmp(argv[i], "-nogate")) nogate = true;
		else if (!strcmp(argv[i], "-nosite")) nosite = true;
		else if (!strcmp(argv[i], "-noready")) noready = true;
		else if (!strcmp(argv[i], "-dizzy") && i + 1 < argc) dizf = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-stance") && i + 1 < argc) stnf = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-cfg") && i + 1 < argc) cfgfile = argv[++i];
		else if (!strcmp(argv[i], "-take") && i + 1 < argc) take = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-reset") && i + 1 < argc) rst = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-noise") && i + 1 < argc) noise = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-replay") && i + 1 < argc) replay = argv[++i];
		else if (!strcmp(argv[i], "-dist") && i + 1 < argc) dist = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-ends") && i + 1 < argc) ends = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-walk") && i + 2 < argc) { walkf = atoi(argv[++i]); walkd = atoi(argv[++i]); }
		else if (!strcmp(argv[i], "-fhat") && i + 1 < argc) fhat = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-wait") && i + 1 < argc) wait = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-clear") && i + 1 < argc) clearf = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-again") && i + 1 < argc) again = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-maxf") && i + 1 < argc) maxf = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-wins") && i + 1 < argc) wins = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-table") && i + 1 < argc) { table = atoi(argv[++i]); have_table = true; }
		else if (!strcmp(argv[i], "-winner") && i + 1 < argc) winner = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-opt") && i + 1 < argc) opt = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-char") && i + 1 < argc) chr = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-slot") && i + 1 < argc) slot = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-kstate") && i + 1 < argc) kst = strtoul(argv[++i], nullptr, 16);
	}
	Verilated::commandArgs(argc, argv);
	top = new Vwunit_finish;
	top->fd_on = 0;
	top->fd_gate = 0;
	top->fd_plus = 0;
	top->fd_only = only;
	top->rd_diz = 0;
	top->rd_stn = 0;
	if (cfgfile) {
		unsigned char cfg[1064] = {0};
		FILE *f = fopen(cfgfile, "rb");
		size_t got = f ? fread(cfg, 1, sizeof cfg, f) : 0;
		if (!f || (got != 1056 && got != 1064)) { fprintf(stderr, "-cfg: need 1056 or 1064 bytes\n"); return 1; }
		fclose(f);
		if (got == 1064 && !noready) {
			top->rd_diz = cfg[1056] | cfg[1057] << 8 | (cfg[1058] & 7) << 16;
			top->rd_stn = cfg[1059] | cfg[1060] << 8 | (cfg[1061] & 7) << 16;
		}
		if (!have_table) table = cfg[14];
		top->fd_on = cfg[15] & 1;
		top->fd_only = (cfg[15] & 2) || only;
		top->fd_gate = (cfg[15] & 4) && !nogate;
		top->fd_plus = (cfg[15] & 8) != 0;
		for (int i = 0; i < 256; i++) {
			fd_lo[i] = cfg[32 + 4 * i] | cfg[33 + 4 * i] << 8;
			unsigned hi = cfg[34 + 4 * i] | cfg[35 + 4 * i] << 8;
			fd_hi[i] = (hi >> 15 & 1) << 3 | (hi & 7);     // as the top level stores it
		}
		if (nosite) {
			// the fighter whose move is picked (the Mercy: the winner's, set below)
			fd_hi[chr * 8 + slot] = 0;
		}
		patch_log = true;
	}
	top->reset = 1;
	top->umk3 = umk3;
	top->table_id = table;
	top->kstate = kst;
	top->opt = opt;
	top->sel = 0;
	top->clr = 0;
	top->frame = 0;
	top->ram_wr = 0;
	for (int i = 0; i < 10; i++) tick();
	top->reset = 0;
	for (int i = 0; i < 10; i++) tick();

	if (replay) {
		log_info = true;
		std::map<int, std::vector<std::pair<unsigned, unsigned>>> writes;
		FILE *f = fopen(replay, "r");
		if (!f) { fprintf(stderr, "-replay: no %s\n", replay); return 1; }
		unsigned fr, w, v;
		int last = 0, pickf = -1;
		while (fscanf(f, "%u %x %x", &fr, &w, &v) == 3) {
			if (w == 0xFFFFF) { pickf = fr; continue; }      // the frame the move was entered at
			writes[fr].push_back({w, v});
			if ((int)fr > last) last = fr;
		}
		fclose(f);
		for (int fr2 = 1; fr2 <= last; fr2++) {
			for (auto &wv : writes[fr2]) ram_write(wv.first, wv.second);
			if (fr2 == pickf) {
				// the player picks the move in the game as it was (-slot, -opt): what
				// it does, a frame at a time, as the game goes on without it
				top->sel_slot = slot;
				top->sel = 1;
				tick();
				top->sel = 0;
				for (int i = 0; i < 10; i++) tick();
				printf("P %d\n", fr2);
			}
			top->frame = 1;
			tick();
			top->frame = 0;
			for (int i = 0; i < 4; i++) tick();
			auto *r = top->rootp;
			printf("T %d %x %x %x %x %x %x %x %x %x\n", fr2, r->wunit_finish__DOT__fh, r->wunit_finish__DOT__e1, r->wunit_finish__DOT__e2,
			       r->wunit_finish__DOT__c1, r->wunit_finish__DOT__c2, r->wunit_finish__DOT__x1, r->wunit_finish__DOT__x2,
			       r->wunit_finish__DOT__won1, r->wunit_finish__DOT__won2);
			if (pickf >= 0 && fr2 >= pickf && top->busy) printf("R %d %04X %04X %d\n", fr2, top->press0, top->press1, top->fp_en);
		}
		if (mask_err) {
			fprintf(stderr, "the winner's controls were not held off while the program played (or were otherwise): %u clocks\n", mask_err);
			return 3;
		}
		return 0;
	}

	// the fighters as the game keeps them
	unsigned b1 = kst + (umk3 ? 7 : 5), b2 = b1 + 0xBB;
	unsigned fh = kst + (umk3 ? 0x194 : 0x18F);
	unsigned o1 = 0x3045, o2 = 0x3066;            // their objects (words)
	unsigned q1 = 0x4000, q2 = 0x4040;            // their processes (words)
	// a resume address as the game's sleep writes it (process words 0Eh-0Fh)
	auto resume = [&](int p, unsigned a) {
		unsigned q = p == 1 ? q1 : q2;
		ram_write(q + 0x0E, a & 0xFFFF);
		ram_write(q + 0x0F, a >> 16);
	};
	unsigned a_diz = 0xFF800000u + ((unsigned)top->rd_diz << 4), a_stn = 0xFF800000u + ((unsigned)top->rd_stn << 4);
	const unsigned a_flying = 0xFF9B4540u, a_getup = 0xFFAC3D20u;   // knocked back, getting over the hit (UMK3 1.2)
	int loser = winner == 1 ? 2 : 1;
	ram_write(kst, 2);
	ram_write(b1, (0x01000000u + o1 * 16) & 0xFFFF);
	ram_write(b1 + 1, (0x01000000u + o1 * 16) >> 16);
	ram_write(b2, (0x01000000u + o2 * 16) & 0xFFFF);
	ram_write(b2 + 1, (0x01000000u + o2 * 16) >> 16);
	ram_write(b1 + 4, (0x01000000u + q1 * 16) & 0xFFFF);
	ram_write(b1 + 5, (0x01000000u + q1 * 16) >> 16);
	ram_write(b2 + 4, (0x01000000u + q2 * 16) & 0xFFFF);
	ram_write(b2 + 5, (0x01000000u + q2 * 16) >> 16);
	resume(loser, dizf <= 0 ? a_diz : a_flying);
	resume(winner, stnf <= 0 ? a_stn : a_getup);
	int xl = 600, xw = left ? xl + dist : xl - dist;
	ram_write(o1 + 9, winner == 1 ? xw : xl);
	ram_write(o2 + 9, winner == 1 ? xl : xw);
	ram_write(b1 + 9, winner == 1 ? 0xA6 : 0);
	ram_write(b2 + 9, winner == 1 ? 0 : 0xA6);
	ram_write(winner == 1 ? b2 + 12 : b1 + 12, wins);          // the loser's rounds won
	if (finish && fhat < 0) ram_write(fh, 3);

	ram_write(b1 + 6, winner == 1 ? chr : 0);
	ram_write(b2 + 6, winner == 1 ? 0 : chr);

	top->sel_slot = slot;
	top->sel = 1;
	tick();
	top->sel = 0;
	if (top->info_req) printf("info %d\n", top->info);
	for (int i = 0; i < 10; i++) {
		tick();
		if (top->info_req) printf("info %d\n", top->info);
	}
	if (fhat >= 0) {
		// the move is set, and FINISH HIM starts fhat frames later: the frames
		// before it print no controls, only the player's messages
		for (int f = 0; f < fhat; f++) {
			top->frame = 1;
			tick();
			top->frame = 0;
			if (top->info_req) printf("info %d\n", top->info);
			for (int i = 0; i < 20; i++) {
				tick();
				if (top->info_req) printf("info %d\n", top->info);
			}
		}
		if (finish) ram_write(fh, 3);
		for (int i = 0; i < 4; i++) {
			tick();
			if (top->info_req) printf("info %d\n", top->info);
		}
	}
	int frames = 0, armed = -1, idle = 0;
	bool taken = false, noised = false;
	while ((top->busy || idle < wait) && frames < maxf) {
		top->frame = 1;
		tick();
		top->frame = 0;
		if (top->info_req) printf("info %d\n", top->info);
		for (int i = 0; i < 20; i++) {
			tick();
			if (top->info_req) printf("info %d\n", top->info);
		}
		printf("%04X %04X\n", top->press0, top->press1);
		frames++;
		idle = top->busy ? 0 : idle + 1;
		if (clearf >= 0 && frames == clearf) {
			top->clr = 1;
			tick();
			top->clr = 0;
			if (top->info_req) printf("info %d\n", top->info);
			for (int i = 0; i < 4; i++) {
				tick();
				if (top->info_req) printf("info %d\n", top->info);
			}
		}
		if (ends >= 0 && frames == ends) ram_write(fh, 1);
		if (ends >= 0 && again >= 0 && frames == ends + again) ram_write(fh, 3);
		if (walkf >= 0 && frames == walkf) ram_write(winner == 1 ? o1 + 9 : o2 + 9, left ? xl + walkd : xl - walkd);
		if (dizf > 0 && frames == dizf) resume(loser, a_diz);
		if (stnf > 0 && frames == stnf) resume(winner, a_stn);
		if (top->fp_en && armed < 0) armed = 0;
		else if (armed >= 0 && top->fp_en) armed++;
		if (noise >= 0 && armed == noise && !noised) {
			unsigned ft = kst + (umk3 ? 0x17D : 0x17B);
			noised = true;
			ram_write(ft + 1, 5);
			ram_write(ft - 1, 5);
			ram_write(ft, 0);
		}
		if (rst >= 0 && armed == rst && !taken) {
			taken = true;
			top->reset = 1;
			for (int i = 0; i < 3; i++) tick();
			top->reset = 0;
			for (int i = 0; i < 3; i++) tick();
			printf("reset\n");
		}
		if (take >= 0 && armed == take && !taken) {
			// the game starts the move: the finishing move type
			unsigned ft = kst + (umk3 ? 0x17D : 0x17B);
			top->ram_wr = 1;
			top->ram_wa = ft;
			top->ram_wd = 1;
			tick();
			top->ram_wr = 0;
			printf("take\n");
			for (int i = 0; i < 8; i++) {
				tick();
				if (top->info_req) printf("info %d\n", top->info);
			}
			taken = true;
		}
	}
	if (patch_log) printf("end busy=%d press %04X %04X patch %d armed %d\n", top->busy, top->press0, top->press1, top->fp_en, top->rootp->wunit_finish__DOT__armed);
	delete top;
	if (mask_err) {
		fprintf(stderr, "the winner's controls were not held off while the program played (or were otherwise): %u clocks\n", mask_err);
		return 3;
	}
	return 0;
}
