-- trilogy_ref.lua - what Mortal Kombat Trilogy (Arcade Backport) uses, in a MAME
-- build that has the set (Build 102: neither MAME nor HBMAME has it; it was
-- added to a local HBMAME build with the ROM definition in tools/trilogy.py,
-- its program region mapped from FF000000)
--
-- Writes <T_OUT>/run.log at frame T_EXIT: per 4 MB graphics slot the blits
-- from it (DMA starts, both register windows) and the CPU's reads of it, the
-- data reads of the program's lower MB (FF000000-FF7FFFFF), and the DCS bank
-- selects (the largest bank, and per sound ROM U2-U9 how many and the first
-- frame). T_FRAMES: frames to dump as <T_OUT>/fNNNNN_WxH.rgb (MAME's 32-bit
-- pixels). WU_PRESS: held inputs, "frame:PORT:mask:frames,...", as
-- ref_trace.lua.
--
-- Run: mame mk3trlgy -video none -sound none -nothrottle -autoboot_script trilogy_ref.lua
--
-- Copyright (C) 2026 Gm0rk - GPL-3.0-or-later
local out = os.getenv("T_OUT") or "out"
local frames, last = {}, 0
for f in (os.getenv("T_FRAMES") or ""):gmatch("%d+") do frames[tonumber(f)] = true; last = math.max(last, tonumber(f)) end
local exit_at = tonumber(os.getenv("T_EXIT") or (last + 1))
local presses = {}
for fr, port, mask, len in (os.getenv("WU_PRESS") or ""):gmatch("(%d+):([%w_]+):(%x+):(%d+)") do
	presses[#presses + 1] = { frame = tonumber(fr), port = port, mask = tonumber(mask, 16), len = tonumber(len) }
end
os.execute("mkdir -p " .. out)
local log = assert(io.open(out .. "/run.log", "w"))
local machine = manager.machine
local space = machine.devices[":maincpu"].spaces["program"]
local screen = machine.screens[":screen"]
local frame = 0
-- DMA: both register windows (01A00000 and its mirror 01A80000)
local dma = {}
for i = 0, 15 do dma[i] = 0 end
local slot_n, slot_first, slot_lastf = {}, {}, {}
for i = 0, 7 do slot_n[i] = 0 end
local function dma_w(base)
	return function(offset, data, mask)
		local i = ((offset - base) >> 4) & 15
		if i == 1 or i == 2 or i == 3 then dma[i] = data end
		if i == 1 and (data & 0x8000) ~= 0 and (data & 0x0f) ~= 0x0c then
			local bit = (dma[3] << 16) | dma[2]
			local s = (bit >> 25) & 7
			slot_n[s] = slot_n[s] + 1
			if not slot_first[s] then slot_first[s] = frame end
			slot_lastf[s] = frame
		end
	end
end
tap_dma1 = space:install_write_tap(0x01a00000, 0x01a000ff, "dma1", dma_w(0x01a00000))
tap_dma2 = space:install_write_tap(0x01a80000, 0x01a800ff, "dma2", dma_w(0x01a80000))
-- CPU reads of the graphics ROM (read-back window 02000000-06FFFFFF), by slot
local rb = {}
for i = 0, 7 do rb[i] = 0 end
tap_gfx = space:install_read_tap(0x02000000, 0x06ffffff, "gfxrb", function(offset, data, mask)
	local s = (((offset - 0x02000000) >> 3) >> 22) & 7
	rb[s] = rb[s] + 1
end)
-- program data reads in the lower MB (FF000000-FF7FFFFF)
local lo_reads, lo_first = 0, nil
tap_lo = space:install_read_tap(0xff000000, 0xff7fffff, "proglo", function(offset, data, mask)
	lo_reads = lo_reads + 1
	if not lo_first then lo_first = frame end
end)
-- DCS ROM bank selects
local dcs = machine.devices[":dcs:dcs"]
local bank_n, bank_hi, bank_max, chip, chipf = 0, 0, 0, {}, {}
for i = 0, 7 do chip[i] = 0 end
tap_bank = dcs.spaces["data"]:install_write_tap(0x3000, 0x33ff, "bank", function(offset, data, mask)
	local b = data & 0x7ff
	bank_n = bank_n + 1
	if b > bank_max then bank_max = b end
	if b >= 1024 then bank_hi = bank_hi + 1 end
	chip[b >> 8] = chip[b >> 8] + 1
	if not chipf[b >> 8] then chipf[b >> 8] = frame end
end)
local held = {}
frame_sub = emu.add_machine_frame_notifier(function()
	frame = frame + 1
	for _, p in ipairs(presses) do
		if frame == p.frame then
			for _, field in pairs(machine.ioport.ports[":" .. p.port].fields) do
				if (field.mask & p.mask) ~= 0 then field:set_value(1); held[#held + 1] = { field = field, u = frame + p.len } end
			end
		end
	end
	for i = #held, 1, -1 do if frame >= held[i].u then held[i].field:set_value(0); table.remove(held, i) end end
	if frames[frame] then
		local px, w, h = screen:pixels()
		local f = assert(io.open(string.format("%s/f%05d_%dx%d.rgb", out, frame, w, h), "wb")); f:write(px); f:close()
	end
	if frame >= exit_at then
		for i = 0, 7 do log:write(string.format("slot %d blits %d first %s last %s readback %d\n", i, slot_n[i], tostring(slot_first[i]), tostring(slot_lastf[i]), rb[i])) end
		log:write(string.format("program lower MB data reads %d first frame %s\n", lo_reads, tostring(lo_first)))
		log:write(string.format("dcs bank selects %d, max bank %d, >= 1024: %d\n", bank_n, bank_max, bank_hi))
		for i = 0, 7 do log:write(string.format("  dcs chip u%d selects %d first %s\n", i + 2, chip[i], tostring(chipf[i]))) end
		log:close(); machine:exit()
	end
end)
