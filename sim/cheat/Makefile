# Cheat engine on its own: make && ./obj_dir/Vwunit_cheat [seed] [rounds]
# (see ../README.md)

RTL  = ../../rtl
SRCS = $(RTL)/wunit_cheat.sv

obj_dir/Vwunit_cheat: tb_cheat.cpp $(SRCS)
	verilator --cc --exe --build -O2 --x-assign fast --x-initial fast --noassert \
		-Wno-fatal -Wno-WIDTH -Wno-TIMESCALEMOD -I$(RTL) \
		--top-module wunit_cheat $(SRCS) tb_cheat.cpp \
		-CFLAGS "-O2 -std=c++17" -o Vwunit_cheat

clean:
	rm -rf obj_dir
