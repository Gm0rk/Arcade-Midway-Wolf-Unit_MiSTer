// ============================================================================
//  tb_mlnav.cpp - the Move List's fighter stepping (rtl/wunit_mlnav.sv) on
//  its own, with a tick of 8 clocks, the first repeat 5 ticks after the
//  press and then one every 2 (the Makefile's parameters)
//
//  Directed checks (each prints PASS / FAIL):
//    a press steps once; right then left come back; the ends wrap (23 and 15
//    fighters); left and right together do nothing; swapping the direction
//    while held steps at once; nothing moves with the window down; a window
//    that comes up on a held direction steps at once; the fighter is kept
//    while the window is down; a shorter list (another game) starts over;
//    a held direction repeats after 5 ticks and then every 2 (steps counted
//    over a long hold); the Secret Code List's lists (Build 70): two pages
//    (Hangtimes) and five (Open Ice), the ends wrapping, a list that changes
//    length starting over; Mortal Kombat Trilogy's 35 (Build 110: 6-bit
//    index), the ends wrapping, the last page reached by rights.
//  Then 2 million clocks of random presses against a second model of the
//  same rules, written here, the fighter compared on every clock.
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
// ============================================================================

#include "Vwunit_mlnav.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>

static Vwunit_mlnav *t;
static long fails = 0;

static void clk(int n = 1)
{
	while (n--) {
		t->clk = 0; t->eval();
		t->clk = 1; t->eval();
	}
}

static void check(const char *what, int got, int want)
{
	if (got != want) {
		printf("FAIL %s: got %d, want %d\n", what, got, want);
		fails++;
	}
}

// one press of left (-1) or right (+1): down for a few clocks, then up
static void press(int dir)
{
	t->left = dir < 0; t->right = dir > 0;
	clk(3);
	t->left = 0; t->right = 0;
	clk(3);
}

int main(int argc, char **argv)
{
	Verilated::commandArgs(argc, argv);
	t = new Vwunit_mlnav;
	t->active = 1; t->count = 23; t->left = 0; t->right = 0;
	clk(4);
	check("start", t->idx, 0);

	// steps, order, wrap
	press(+1); check("right", t->idx, 1);
	press(+1); check("right", t->idx, 2);
	press(-1); check("left", t->idx, 1);
	press(-1); check("left", t->idx, 0);
	press(-1); check("left wraps to the last of 23", t->idx, 22);
	press(+1); check("right wraps to the first", t->idx, 0);
	for (int i = 0; i < 23; i++) press(+1);
	check("23 rights round", t->idx, 0);
	for (int i = 0; i < 22; i++) press(+1);
	check("22 rights", t->idx, 22);
	t->count = 15; clk(2);
	check("a shorter list starts over", t->idx, 0);
	press(-1); check("left wraps to the last of 15", t->idx, 14);
	press(+1); check("right wraps (15)", t->idx, 0);

	// both together: nothing; then one released: a step
	t->left = 1; t->right = 1; clk(40);
	check("left and right together", t->idx, 0);
	t->left = 0; clk(2);
	check("right after both", t->idx, 1);
	t->right = 0; clk(4);

	// the other way while held: at once
	t->right = 1; clk(3);
	check("hold right", t->idx, 2);
	t->right = 0; t->left = 1; clk(3);
	check("swap to left at once", t->idx, 1);
	t->left = 0; clk(4);

	// window down: nothing moves, the fighter is kept
	t->active = 0;
	press(+1); press(+1); press(-1);
	check("window down", t->idx, 1);
	t->right = 1; clk(3);
	t->active = 1; clk(3);
	check("window up on a held direction steps at once", t->idx, 2);
	t->right = 0; clk(4);

	// a long hold: the steps counted. 8 clocks a tick; a step at the press,
	// then at ticks 5, 7, 9 ...: the repeats up to tick N are (N - 5) / 2 + 1.
	// The press falls anywhere in a tick, so the run stops 4 clocks before
	// tick N + 1 could have come, and N is even (not a step tick)
	t->count = 23; clk(2);
	int start = t->idx;
	int N = 44;                                  // ticks
	t->right = 1;
	clk(N * 8 - 4);
	int want = (start + 1 + (N - 5) / 2 + 1) % 23;
	check("steps over a long hold", t->idx, want);
	t->right = 0; clk(4);

	// the Secret Code List: two pages on the Hangtimes, five on Open Ice
	t->count = 1; clk(2);                        // any index of a longer list starts over
	check("one page: start", t->idx, 0);
	t->count = 2; clk(2);
	press(+1); check("two pages: right", t->idx, 1);
	press(+1); check("two pages: right wraps", t->idx, 0);
	press(-1); check("two pages: left wraps", t->idx, 1);
	press(-1); check("two pages: left", t->idx, 0);
	t->count = 5; clk(2);
	press(-1); check("five pages: left wraps to the last", t->idx, 4);
	for (int i = 0; i < 4; i++) press(-1);
	check("five pages: 4 lefts", t->idx, 0);
	for (int i = 0; i < 5; i++) press(+1);
	check("five pages: 5 rights round", t->idx, 0);
	for (int i = 0; i < 4; i++) press(+1);
	check("five pages: 4 rights", t->idx, 4);
	t->count = 2; clk(2);
	check("five pages to two starts over", t->idx, 0);
	t->right = 1; t->left = 1; clk(4); t->right = 0; t->left = 0; clk(4);
	t->count = 5; clk(2);
	t->active = 0;
	press(+1); press(+1);
	check("window down on a Secret Code List: nothing moves", t->idx, 0);
	t->active = 1; clk(2);

	// Build 110: Mortal Kombat Trilogy, 35 pages (a 6-bit index)
	t->count = 35; clk(2);
	check("35: start", t->idx, 0);
	press(-1); check("35: left wraps to the last", t->idx, 34);
	press(+1); check("35: right wraps to the first", t->idx, 0);
	for (int i = 0; i < 34; i++) press(+1);
	check("35: 34 rights", t->idx, 34);
	t->count = 23; clk(2);
	check("35 to 23 starts over", t->idx, 0);

	// 2 million clocks of random presses against a model
	srand(51);
	int idx = t->idx, last = 0, wait = 0;
	unsigned pre = 0;
	// resync the model: the free-running counter's phase
	// (found by stepping until the DUT's first repeat falls where the model's does)
	// instead the model is run from reset-like state: build a fresh DUT
	delete t;
	t = new Vwunit_mlnav;
	t->active = 1; t->count = 23; t->left = 0; t->right = 0;
	idx = 0; last = 0; wait = 0; pre = 0;
	long bad = 0, steps = 0;
	int cnt = 23, act = 1, L = 0, R = 0;
	for (long i = 0; i < 2000000; i++) {
		if (rand() % 61 == 0) L = rand() & 1;
		if (rand() % 67 == 0) R = rand() & 1;
		if (rand() % 997 == 0) act = rand() % 5 != 0;
		if (rand() % 5003 == 0) { static const int lens[] = {23, 15, 25, 5, 2, 35}; cnt = lens[rand() % 6]; }
		t->left = L; t->right = R; t->active = act; t->count = cnt;
		// the model's clock edge (the values the DUT sees at this edge)
		int dir = (R && !L) ? 1 : (L && !R) ? 2 : 0;
		bool tick = (pre == 7);
		pre = (pre + 1) & 7;
		int old = idx;
		if (idx >= cnt) { idx = 0; last = 0; }
		else if (!act || dir == 0) last = 0;
		else if (dir != last) {
			last = dir; wait = 5;
			idx = dir == 1 ? (idx + 1 >= cnt ? 0 : idx + 1) : (idx == 0 ? cnt - 1 : idx - 1);
		}
		else if (tick) {
			if (wait <= 1) {
				wait = 2;
				idx = dir == 1 ? (idx + 1 >= cnt ? 0 : idx + 1) : (idx == 0 ? cnt - 1 : idx - 1);
			}
			else wait--;
		}
		if (idx != old) steps++;
		clk();
		if (t->idx != idx) {
			if (bad < 5) printf("FAIL random clock %ld: idx %d, model %d\n", i, t->idx, idx);
			bad++;
			idx = t->idx;                        // go on from the DUT's
		}
	}
	printf("random: %ld steps, %ld mismatches\n", steps, bad);
	fails += bad;

	printf(fails ? "FAIL (%ld)\n" : "PASS (%ld failures)\n", fails);
	delete t;
	return fails ? 1 : 0;
}
