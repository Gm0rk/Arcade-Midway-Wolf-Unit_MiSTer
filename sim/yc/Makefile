# The core's analog video through the framework's Y/C encoder:
#   make && ./obj_dir/Vyc_tb -out cap.bin && python3 check_yc.py cap.bin
# (see ../README.md)

RTL = ../../rtl
SYS = ../../sys

SRCS = yc_tb.sv fw_sync.sv \
       $(RTL)/video/wunit_crt.sv $(RTL)/video/sync_center.sv \
       $(RTL)/crt_adjust/crt_adjust.sv $(RTL)/crt_adjust/crt_vsize.sv \
       $(SYS)/arcade_video.v video_mixer_sim.sv $(SYS)/video_freezer.sv \
       $(SYS)/scandoubler.v $(SYS)/hq2x.sv $(SYS)/scanlines.v gamma_stub.sv \
       $(SYS)/yc_out.sv

obj_dir/Vyc_tb: tb_yc.cpp $(SRCS)
	verilator --cc --exe --build -O3 --x-assign fast --x-initial fast --noassert \
		-Wno-fatal -Wno-WIDTH -Wno-PINCONNECTEMPTY -Wno-MULTIDRIVEN -Wno-PROCASSWIRE \
		--top-module yc_tb -I$(SYS) $(SRCS) ../altsyncram.sv tb_yc.cpp \
		-CFLAGS "-O2 -std=c++17" -o Vyc_tb

video_mixer_sim.sv: $(SYS)/video_mixer.sv mkmixer.py
	python3 mkmixer.py $(SYS)/video_mixer.sv $@

# sync_fix and csync are modules of sys/sys_top.v; taken from there, not copied
fw_sync.sv: $(SYS)/sys_top.v
	sed -n '/^module sync_fix/,/^endmodule/p;/^module csync/,/^endmodule/p' $(SYS)/sys_top.v > $@

clean:
	rm -rf obj_dir fw_sync.sv video_mixer_sim.sv cap*.bin
