// ============================================================================
//  tb_yc.cpp - the core's analog stream through the framework's Y/C encoder
//
//  Drives yc_tb.sv (wunit_crt + arcade_video + csync + yc_out, see there) with
//  the Wolf Unit raster (MAME's set_raw(8000000, 506, 101, 501, 289, 20, 274):
//  506 dots a line, 289 lines, the picture on dots 101-500 of lines 20-273,
//  a dot every 12 clocks of 96 MHz) and eight colour bars of 50 dots each
//  (75 % white, yellow, cyan, green, magenta, red, blue, black), and writes
//  what the encoder sends out, clock by clock, for check_yc.py.
//
//  The encoder's parameters are what Main_MiSTer writes for vga_mode=svideo:
//  the NTSC subcarrier as a 40-bit phase increment of the 96 MHz clock and the
//  colour burst window in clocks after the end of HSync (start, end).
//
//  Usage: Vyc_tb [-off] [-frames n] [-warm n] [-out file] [-cstart n] [-cend n]
//                [-hsize n] [-hpos n] [-vshift n] [-vsize n] [-fx n] [-ppm n]
//    -off      CRT Adjust off (the native path through arcade_video)
//    -frames   board frames to run in all (default 9)
//    -warm     frames to run before recording (default 6: the stage measures
//              the raster first); the rest are recorded
//    -out      capture file, 8 bytes a clock: Y C flags 0 R G B 0
//              (flags: bit0 HS, bit1 VS, bit2 CS, bit3 DE of the encoder's
//              output, bit4 the RGB stream's DE)
//    -cstart/-cend  colour burst window in clocks after HSync (default 86, 327:
//              0.9 us and 9 cycles later)
//    -fx n     Scandoubler Fx (status[5:3]); 0 = None
//    -ppm n    the subcarrier n parts per million off NTSC (to see the checks fail)
//
//  Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
// ============================================================================

#include "Vyc_tb.h"
#include "verilated.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <vector>

static const int HTOT = 506, H0 = 101, H1 = 501, HSW = 43;
static const int VNAT = 289, V0 = 20, V1 = 274, VSW = 3;

int main(int argc, char **argv)
{
	Verilated::commandArgs(argc, argv);
	bool off = false;
	int frames = 9, warm = 6, hsize = 0, hpos = 0, vshift = 0, vsize = 0, fx = 0;
	int cstart = 86, cend = 327;
	double ppm = 0;
	const char *outname = nullptr;
	for (int i = 1; i < argc; i++) {
		if (!strcmp(argv[i], "-off")) off = true;
		else if (!strcmp(argv[i], "-frames") && i + 1 < argc) frames = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-warm") && i + 1 < argc) warm = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-out") && i + 1 < argc) outname = argv[++i];
		else if (!strcmp(argv[i], "-cstart") && i + 1 < argc) cstart = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-cend") && i + 1 < argc) cend = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-hsize") && i + 1 < argc) hsize = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-hpos") && i + 1 < argc) hpos = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-vshift") && i + 1 < argc) vshift = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-vsize") && i + 1 < argc) vsize = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-fx") && i + 1 < argc) fx = atoi(argv[++i]);
		else if (!strcmp(argv[i], "-ppm") && i + 1 < argc) ppm = atof(argv[++i]);
		else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
	}
	FILE *out = outname ? fopen(outname, "wb") : nullptr;

	// 75 % bars: white yellow cyan green magenta red blue black
	static const uint8_t bar[8][3] = {
		{191,191,191}, {191,191,0}, {0,191,191}, {0,191,0},
		{191,0,191},   {191,0,0},   {0,0,191},   {0,0,0}
	};

	Vyc_tb *top = new Vyc_tb;
	top->crt_en = off ? 0 : 1;
	top->hsize_osd = hsize & 31;
	top->hpos_osd = hpos >= 0 ? hpos : 97 + hpos;
	top->vshift_osd = vshift & 31;
	top->vsize_osd = vsize >= 0 ? vsize : 15 + vsize;
	top->vsize_mode = 0;
	top->vt57 = 0;
	top->nat_lines = VNAT;
	top->fx = fx;
	// NTSC 3.579545.. MHz on the 96 MHz clock, as a 40-bit phase increment
	const double f_ntsc = 315e6 / 88.0;
	top->phase_inc = (uint64_t)llround(f_ntsc * (1.0 + ppm * 1e-6) * 1099511627776.0 / 96e6);
	top->burst_range = ((uint32_t)cstart << 10) | (uint32_t)cend;
	top->pal_en = 0;
	top->cvbs = 0;

	int ph = 0, h = 0, v = 0, in_frames = 0;
	uint64_t clk = 0, rec = 0;
	while (in_frames < frames) {
		bool ce = (ph == 0);
		if (ce) {
			bool act = h >= H0 && h < H1 && v >= V0 && v < V1;
			int col = h - H0;
			const uint8_t *c = bar[act ? (col / 50) & 7 : 7];
			top->hs_in = h < HSW;
			top->vs_in = v < VSW;
			top->hb_in = !(h >= H0 && h < H1);
			top->vb_in = !(v >= V0 && v < V1);
			top->r_in = act ? c[0] : 0;
			top->g_in = act ? c[1] : 0;
			top->b_in = act ? c[2] : 0;
		}
		top->ce_pix = ce;
		top->clk = 0; top->eval();
		top->clk = 1; top->eval();
		clk++;

		if (out && in_frames >= warm) {
			uint8_t rec8[8];
			rec8[0] = top->y_o;
			rec8[1] = top->c_o;
			rec8[2] = (top->yc_hs ? 1 : 0) | (top->yc_vs ? 2 : 0) | (top->yc_cs ? 4 : 0)
			        | (top->yc_de ? 8 : 0) | (top->rgb_de ? 16 : 0);
			rec8[3] = 0;
			rec8[4] = top->rgb_r; rec8[5] = top->rgb_g; rec8[6] = top->rgb_b; rec8[7] = 0;
			fwrite(rec8, 1, 8, out);
			rec++;
		}

		if (ce && ++h == HTOT) {
			h = 0;
			if (++v == VNAT) { v = 0; in_frames++; }
		}
		ph = (ph + 1) % 12;
	}
	top->final();
	if (out) fclose(out);
	printf("ran %llu clocks, recorded %llu (CRT Adjust %s, crt_on=%d)\n",
	       (unsigned long long)clk, (unsigned long long)rec, off ? "off" : "on", (int)top->crt_on_o);
	return 0;
}
