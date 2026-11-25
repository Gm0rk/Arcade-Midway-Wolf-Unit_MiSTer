# The Move List's fighter stepping on its own: make && ./obj_dir/Vwunit_mlnav
# (see ../README.md). A tick is 2**3 = 8 clocks here, the first repeat 5
# ticks after the press, then one every 2.

RTL  = ../../rtl
SRCS = $(RTL)/wunit_mlnav.sv

obj_dir/Vwunit_mlnav: tb_mlnav.cpp $(SRCS)
	verilator --cc --exe --build -O3 --noassert -Wall -Wno-fatal \
		-GPRE=3 -GFIRST=5 -GREPEAT=2 \
		--top-module wunit_mlnav $(SRCS) tb_mlnav.cpp \
		-CFLAGS "-O2 -std=c++17" -o Vwunit_mlnav

clean:
	rm -rf obj_dir
