// yc_vmode on its own: new_vmode toggles when the frame length of the video
// output goes from one side of 55 Hz to the other (1,745,455 clocks or more
// is PAL, shorter NTSC), and only then, with either VSync polarity.
//
//   make -C sim/vmode && sim/vmode/obj_dir/Vyc_vmode
#include "Vyc_vmode.h"
#include <cstdio>

struct Step { int len; int toggles; const char *what; };

// A frame is measured at the VSync edge that starts the next one, so the
// toggle for a step shows in the step after it; `toggles` is the number of
// changes of new_vmode that frame causes.
static const Step steps[] = {
	{1754808, 0, "native 54.7 Hz (the first edge only starts the count)"},
	{1754808, 0, "native (the first frame, the side to compare with)"},
	{1754808, 0, "native"},
	{1742664, 1, "55.1 Hz (287 lines): PAL -> NTSC"},
	{1742664, 0, "55.1 Hz"},
	{1681944, 0, "57.1 Hz (277 lines): still NTSC"},
	{1681944, 0, "57.1 Hz"},
	{1754808, 1, "native again: NTSC -> PAL"},
	{1745454, 1, "1,745,454 clocks: NTSC"},
	{1745455, 1, "1,745,455 clocks, below 55 Hz: PAL"},
	{1745455, 0, "PAL"},
	{1681944, 1, "57.1 Hz: PAL -> NTSC"},
	{1754808, 1, "native: NTSC -> PAL"},
};

int main()
{
	const int ns = sizeof(steps) / sizeof(steps[0]);
	int bad = 0;
	for (int inv = 0; inv < 2; inv++) {
		Vyc_vmode *top = new Vyc_vmode;
		top->vs = inv ? 1 : 0;
		top->clk = 0; top->eval();
		int seen[ns + 1];
		unsigned char last = top->tog;
		for (int k = 0; k <= ns; k++) {
			int len = k < ns ? steps[k].len : 1754808;   // one more frame closes the last
			int t = 0;
			for (int i = 0; i < len; i++) {
				bool pulse = i < 3 * 6072;               // VSync: 3 lines
				top->vs = inv ? !pulse : pulse;
				top->clk = 0; top->eval();
				top->clk = 1; top->eval();
				if (top->tog != last) { t++; last = top->tog; }
			}
			seen[k] = t;
		}
		printf("VSync %s:\n", inv ? "active low" : "active high");
		for (int k = 0; k < ns; k++) {
			bool ok = seen[k + 1] == steps[k].toggles;
			if (!ok) bad++;
			printf("  %8d  %-58s toggles %d (want %d) %s\n", steps[k].len, steps[k].what, seen[k + 1], steps[k].toggles, ok ? "ok" : "FAIL");
		}
		if (seen[0] != 0) { bad++; printf("  FAIL: toggled in the first frame\n"); }
		delete top;
	}
	printf(bad ? "%d checks failed\n" : "checks: OK\n", bad);
	return bad ? 1 : 0;
}
