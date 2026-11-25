// ============================================================================
//  tb_kodesel.cpp - which Kombat Kode the OSD picked (rtl/wunit_kodesel.sv)
//
//  The bench is the top level: it sets and clears status bits the way the
//  OSD's triggers do and reads the kode number the module gives. Checks
//  (each prints PASS / FAIL):
//    every stock kode's bit (status 18-56, 103-108, 11, 64-67, 73) gives its
//    number, 0-50, on a Plus set and on any other, except status 73, which is
//    MK3's Smoke kode (50) on the other sets and a VS kode's (66) on Plus;
//    each of UMK3 Plus's 16 VS kode bits (15, 109-112, 119-126, 93, 17, 73)
//    gives 51-66 on a Plus set;
//    those bits on any other set (DIP options 119-126, the Scorpion fix 17,
//    the Hangtimes' and Open Ice's bits 109-112, 93, 15) give nothing: only 73,
//    as Smoke's kode;
//    a trigger is one pick: nothing on the bit staying set, nothing on its
//    falling edge, and a new pick the next time it rises;
//    two bits rising on one clock give the lower kode;
//    a bit that is set when `plus` rises counts once, then not again (the top
//    level holds the player in reset while a set loads).
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
// ============================================================================

#include "Vwunit_kodesel.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <vector>

static Vwunit_kodesel *t;
static long fails = 0, checks = 0;
static int picks, last_idx;

static void clk()
{
	t->clk = 0; t->eval();
	t->clk = 1; t->eval();
	if (t->sel) { picks++; last_idx = t->idx; }
}

static void settle(int n = 4) { for (int i = 0; i < n; i++) clk(); }

static void setbit(int b, int v)
{
	if (v) t->status[b / 32] |= (1u << (b % 32));
	else   t->status[b / 32] &= ~(1u << (b % 32));
}

static void clear_status() { for (int i = 0; i < 4; i++) t->status[i] = 0; }

static void check(bool ok, const char *what, int a = 0, int b = 0)
{
	checks++;
	if (!ok) { fails++; printf("FAIL %s (%d, %d)\n", what, a, b); }
}

// press a bit: one pick or none; returns the picks and leaves idx in last_idx
static int press(int bit, int plus)
{
	clear_status(); t->plus = plus; settle();
	picks = 0; last_idx = -1;
	setbit(bit, 1); settle();
	int p = picks;
	settle(8);                                  // staying set: no more
	check(picks == p, "a bit staying set picks once", bit, picks);
	setbit(bit, 0); settle();
	check(picks == p, "the falling edge picks nothing", bit, picks);
	return p;
}

int main(int argc, char **argv)
{
	Verilated::commandArgs(argc, argv);
	t = new Vwunit_kodesel;
	clear_status(); t->plus = 0; settle();

	std::vector<int> stock;
	for (int b = 18; b <= 56; b++) stock.push_back(b);
	for (int b = 103; b <= 108; b++) stock.push_back(b);
	stock.push_back(11);
	for (int b = 64; b <= 67; b++) stock.push_back(b);
	stock.push_back(73);
	check(stock.size() == 51, "51 stock bits", (int)stock.size());
	const int vs[16] = {15, 109, 110, 111, 112, 119, 120, 121, 122, 123, 124, 125, 126, 93, 17, 73};

	for (int plus = 0; plus <= 1; plus++) {
		for (int i = 0; i < 51; i++) {
			int b = stock[i];
			int p = press(b, plus);
			if (b == 73 && plus) {
				check(p == 1 && last_idx == 66, "Plus: status 73 is VS kode 66", last_idx, p);
			} else {
				check(p == 1 && last_idx == i, "stock kode bit", b, last_idx);
			}
		}
	}
	for (int i = 0; i < 16; i++) {
		int p = press(vs[i], 1);
		check(p == 1 && last_idx == 51 + i, "Plus VS kode bit", vs[i], last_idx);
	}
	// the same bits on the other sets: DIP options, the Scorpion fix, other games' options
	for (int i = 0; i < 16; i++) {
		if (vs[i] == 73) continue;
		int p = press(vs[i], 0);
		check(p == 0, "VS bit on a non-Plus set picks nothing", vs[i], p);
	}
	// a pick again after the bit fell
	{
		clear_status(); t->plus = 1; settle();
		picks = 0;
		setbit(119, 1); settle(); setbit(119, 0); settle(); setbit(119, 1); settle();
		check(picks == 2, "a trigger picks again on its next rise", picks);
	}
	// two at once: the lower wins
	{
		clear_status(); t->plus = 1; settle();
		picks = 0; last_idx = -1;
		setbit(120, 1); setbit(15, 1); settle();
		check(picks == 1 && last_idx == 51, "two bits at once: the lower kode", last_idx, picks);
		clear_status(); settle();
		picks = 0; last_idx = -1;
		setbit(30, 1); setbit(126, 1); settle();
		check(picks == 1 && last_idx == 12, "a stock and a VS bit at once: the stock kode", last_idx, picks);
	}
	// a stale bit when plus rises: counted once (the player is in reset), nothing after
	{
		clear_status(); t->plus = 0; settle();
		setbit(121, 1); setbit(125, 1); settle();
		picks = 0;
		t->plus = 1; settle();
		check(picks == 1, "stale bits when plus rises: one pick (the player is in reset)", picks);
		int before = picks;
		settle(20);
		check(picks == before, "and no more", picks);
		setbit(121, 0); setbit(125, 0); settle();
		check(picks == before, "stale bits falling: nothing", picks);
		setbit(121, 1); settle();
		check(picks == before + 1 && last_idx == 51 + 7, "then a real press works", last_idx, picks);
	}
	printf(fails ? "FAIL: %ld of %ld checks\n" : "PASS: %ld checks\n", fails ? fails : checks, checks);
	delete t;
	return fails ? 1 : 0;
}
