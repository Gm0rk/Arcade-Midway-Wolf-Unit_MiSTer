# yc_vmode on its own: make && ./obj_dir/Vyc_vmode   (see ../README.md)

RTL = ../../rtl

obj_dir/Vyc_vmode: tb_vmode.cpp $(RTL)/video/yc_vmode.sv
	verilator --cc --exe --build -O3 --noassert -Wno-fatal \
		--top-module yc_vmode $(RTL)/video/yc_vmode.sv tb_vmode.cpp \
		-CFLAGS "-O2 -std=c++17" -o Vyc_vmode

clean:
	rm -rf obj_dir
