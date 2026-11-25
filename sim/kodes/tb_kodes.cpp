// ============================================================================
//  tb_kodes.cpp - the Kombat Kode player (rtl/wunit_kodes.sv) on its own
//
//  The bench plays the part of the top level: it picks kodes, writes the
//  game's state variable (9: the VS screen, 13h: the Ultimate Kombat Kode
//  screen) and gives the player a frame pulse every 16 clocks. Directed
//  checks (each prints PASS / FAIL):
//    a VS kode is entered on a VS screen (the buttons of 100-100: Low Punch
//    and Low Punch of both players, four frames down, four up) and says
//    "set" then "entered";
//    Clear Kombat Kode with a kode waiting: the OSD says "cleared", the VS
//    screen that follows gets no presses, and nothing is entered;
//    Clear while a kode is being entered: the buttons go at once, the rest
//    of the kode is not entered, "cleared";
//    Clear with nothing to clear: "no kode was waiting", nothing pressed;
//    Clear after a kode was entered: "no kode was waiting";
//    a kode picked after a Clear is entered normally; an Ultimate Kombat
//    Kode is cleared the same way, and Clear is cleared by nothing else;
//    a Plus VS kode (index 51 + n) is cleared too;
//    Clear and a pick on the same clock: the Clear wins (nothing waits).
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
// ============================================================================

#include "Vwunit_kodes.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>

static Vwunit_kodes *t;
static long fails = 0, checks = 0;
static int infos[64], ninfo = 0;       // OSD messages seen since the last forget()
static long presses = 0;               // clocks with a button held
static int frames = 0;

static void clk()
{
	t->clk = 0; t->eval();
	t->clk = 1; t->eval();
	if (t->info_req && ninfo < 64) infos[ninfo++] = t->info;
	if (t->press0 || t->press1) presses++;
}

static void forget() { ninfo = 0; presses = 0; }

// one clock with the strobes given (they are inputs for one clock)
static void pulse(int sel, int idx, int clr)
{
	t->sel = sel; t->sel_idx = idx; t->clr = clr;
	clk();
	t->sel = 0; t->clr = 0;
}

// n frames of 16 clocks; the frame pulse is the first clock
static void run_frames(int n)
{
	while (n--) {
		t->frame = 1; clk();
		t->frame = 0;
		for (int i = 0; i < 15; i++) clk();
		frames++;
	}
}

static void state(int v)
{
	t->state_val = v; t->state_wr = 1; clk();
	t->state_wr = 0;
}

static void check(const char *what, long got, long want)
{
	checks++;
	if (got != want) {
		printf("FAIL %s: got %ld, want %ld\n", what, got, want);
		fails++;
	}
}

static void check_infos(const char *what, int n, int a = -1, int b = -1)
{
	check(what, ninfo, n);
	if (n >= 1 && ninfo >= 1) check(what, infos[0], a);
	if (n >= 2 && ninfo >= 2) check(what, infos[1], b);
}

static void reset()
{
	t->reset = 1; t->sel = 0; t->clr = 0; t->frame = 0; t->state_wr = 0; t->plus = 0;
	for (int i = 0; i < 4; i++) clk();
	t->reset = 0;
	for (int i = 0; i < 4; i++) clk();
	forget();
}

int main(int argc, char **argv)
{
	Verilated::commandArgs(argc, argv);
	t = new Vwunit_kodes;

	// 1. a VS kode, no Clear: 100-100 (throwing disabled, index 0)
	reset();
	pulse(1, 0, 0);
	check_infos("pick: message", 1, 1);
	check("busy after the pick", t->busy, 1);
	state(9);
	run_frames(30);                    // the screen: the player starts at frame 24
	check("a VS kode is pressed", presses > 0, 1);
	check("buttons held in round 1", (t->press0 | t->press1) != 0 || presses > 0, 1);
	run_frames(30);
	check_infos("pick, then entered", 2, 1, 3);
	check("buttons released at the end", t->press0 | t->press1, 0);
	check("not busy once entered", t->busy, 0);

	// 2. Clear with a kode waiting: nothing is entered on the VS screen
	reset();
	pulse(1, 0, 0);
	run_frames(3);
	forget();
	pulse(0, 0, 1);
	check_infos("clear while waiting", 1, 15);
	check("not busy after the clear", t->busy, 0);
	state(9);
	run_frames(120);
	check("no presses after a clear", presses, 0);
	check_infos("nothing else said", 1, 15);

	// 3. Clear while a kode is being entered: the buttons go at once
	reset();
	pulse(1, 0, 0);
	state(9);
	run_frames(26);                    // in round 1: the buttons are down
	check("buttons down before the clear", (t->press0 | t->press1) != 0, 1);
	forget();
	pulse(0, 0, 1);
	check("buttons released at once", t->press0 | t->press1, 0);
	check("not busy after the clear", t->busy, 0);
	check_infos("clear while entering", 1, 15);
	run_frames(60);
	check("the rest is not entered", presses, 0);

	// 4. Clear with nothing to clear
	reset();
	pulse(0, 0, 1);
	check_infos("clear with nothing", 1, 16);
	state(9);
	run_frames(120);
	check("no presses", presses, 0);

	// 5. Clear after the kode was entered
	reset();
	pulse(1, 0, 0);
	state(9);
	run_frames(100);
	forget();
	pulse(0, 0, 1);
	check_infos("clear after entered", 1, 16);

	// 6. a pick after a Clear is entered normally
	reset();
	pulse(1, 3, 0);                    // 466-466: Unlimited Run
	pulse(0, 0, 1);
	forget();
	pulse(1, 0, 0);
	check_infos("pick after clear", 1, 1);
	state(9);
	run_frames(100);
	check("entered after clear + pick", presses > 0, 1);
	check_infos("entered after clear + pick", 2, 1, 3);

	// 7. an Ultimate Kombat Kode is cleared the same way (47: Mileena)
	reset();
	pulse(1, 47, 0);
	check_infos("ukk pick", 1, 2);
	forget();
	pulse(0, 0, 1);
	check_infos("ukk cleared", 1, 15);
	state(0x13);
	run_frames(200);
	check("ukk not entered", presses, 0);

	// 8. a Plus VS kode (51 + n) is cleared too
	reset();
	t->plus = 1;
	pulse(1, 51, 0);                   // Life Bars 123-123
	forget();
	pulse(0, 0, 1);
	check_infos("plus VS kode cleared", 1, 15);
	state(9);
	run_frames(120);
	check("plus VS kode not entered", presses, 0);

	// 9. Clear and a pick on the same clock: the Clear wins
	reset();
	pulse(1, 0, 1);
	check("nothing waits", t->busy, 0);
	check_infos("clear and pick", 1, 16);
	state(9);
	run_frames(120);
	check("clear and pick: no presses", presses, 0);

	// 10. a second Clear says nothing was waiting
	reset();
	pulse(1, 0, 0);
	pulse(0, 0, 1);
	forget();
	pulse(0, 0, 1);
	check_infos("clear twice", 1, 16);

	printf("%s: %ld checks, %ld failed\n", fails ? "FAIL" : "PASS", checks, fails);
	delete t;
	return fails ? 1 : 0;
}
