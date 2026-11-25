# The Kombat Kode player on its own: make && ./obj_dir/Vwunit_kodes
# and which kode the OSD picked: make sel && ./obj_dir_sel/Vwunit_kodesel
# (see ../README.md)

RTL  = ../../rtl
SRCS = $(RTL)/wunit_kodes.sv

obj_dir/Vwunit_kodes: tb_kodes.cpp $(SRCS)
	verilator --cc --exe --build -O3 --noassert -Wall -Wno-fatal \
		--top-module wunit_kodes $(SRCS) tb_kodes.cpp \
		-CFLAGS "-O2 -std=c++17" -o Vwunit_kodes

sel: obj_dir_sel/Vwunit_kodesel

obj_dir_sel/Vwunit_kodesel: tb_kodesel.cpp $(RTL)/wunit_kodesel.sv
	verilator --cc --exe --build -O3 --noassert -Wall -Wno-fatal --Mdir obj_dir_sel \
		--top-module wunit_kodesel $(RTL)/wunit_kodesel.sv tb_kodesel.cpp \
		-CFLAGS "-O2 -std=c++17" -o Vwunit_kodesel

clean:
	rm -rf obj_dir obj_dir_sel
