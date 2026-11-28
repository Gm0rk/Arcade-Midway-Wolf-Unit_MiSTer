-- ai_state.lua - Fixed AI Difficulty and the attract mode in MAME 0.289
-- (WWF WrestleMania, NBA Hangtime, Maximum Hangtime; Build 94)
--
-- The games read their difficulty adjustment in the attract mode's demo
-- matches too. Each keeps its state in one word of main RAM, 1 the whole
-- attract mode (tools/ai_level.py state_word()), and the core's board gives
-- the game the chosen level at the difficulty's call sites only while the
-- last value written to that word is not 1 (Arcade-Midway-Wolf-Unit.sv,
-- dif_on). This script plays the attract mode from power-on (the "CMOS
-- invalid" screen is passed with a button at frames 400 and 900), puts in
-- four coins at A_END, starts a 1-player game and presses a button and
-- Start every 40 frames until A_END + PLAY, then lets the game run out and
-- go back to attract mode, to B_END.
--
-- Environment:
--   OUT     folder for log.txt (and snapshots with SNAP: one every SNAP frames)
--   SITES   the difficulty's call sites (bit addresses of the CALLAs, hex;
--           tools/ai_level.py sites())
--   STATE   the state word (main RAM word index, hex)
--   STUB    a free stretch of the program ROM (bit address, hex; log mode)
--   BUTTON  the P1 button's port field name ("P1 Punch", "P1 Shoot / Block")
--   MODE    log     the stock game; each CALLA goes to a stub in STUB instead,
--                   MOVE A0,@MARK,0 / JAUC reader (the game is unchanged but
--                   for that write, to the program ROM, where it is dropped),
--                   and each call is logged with the state word:
--                   "call FRAME idx INDEX state STATE ret RETURN"
--           rule    the board's rule: the sites return MOVI LEVEL,A0 / NOP
--                   while the last state written is not 1 (on at power-on,
--                   as the board's latch is 0)
--           always  Build 93's rule: the sites always return the level
--           off     the stock game
--   LEVEL   the level (rule, always)
--   A_END, PLAY, B_END   frames (25000, 3000, 60000)
-- Log lines: "site ...", "state FRAME VALUE", "patch FRAME on|off",
-- "call ...", "reset FRAME".
-- Driver: tools/ai_level.py --state.
--
-- Copyright (C) 2026 Gm0rk - GPL-3.0-or-later

local machine = manager.machine
local env = os.getenv
local cpu = machine.devices[":maincpu"]
local sp = cpu.spaces["program"]
local rgn = machine.memory.regions[":maincpu"]
local out = assert(io.open(env("OUT") .. "/log.txt", "w"))
local mode = env("MODE") or "log"
local level = tonumber(env("LEVEL") or "1")
local state_a = 0x01000000 + 16 * tonumber(env("STATE"), 16)
local A_END = tonumber(env("A_END") or "25000")
local B_END = tonumber(env("B_END") or "60000")
local PLAY = tonumber(env("PLAY") or "3000")
local SNAP = tonumber(env("SNAP") or "0")
local frame = 0
local function widx(bit) return (bit - 0xFF800000) >> 4 end
local function rw(i) return rgn:read_u16(2 * i) end
local function ww(i, v) rgn:write_u16(2 * i, v) end
local sites, orig = {}, {}
for s in (env("SITES") or ""):gmatch("%x+") do
	local i = widx(tonumber(s, 16))
	sites[#sites + 1] = i
	orig[i] = {rw(i), rw(i + 1), rw(i + 2)}
	out:write(string.format("site %08X %04X %04X %04X\n", tonumber(s, 16), rw(i), rw(i + 1), rw(i + 2)))
end
local patched = nil
local function patch(on)
	if patched == on then return end
	patched = on
	for _, i in ipairs(sites) do
		if on then ww(i, 0x09C0) ww(i + 1, level) ww(i + 2, 0x0300)
		else ww(i, orig[i][1]) ww(i + 1, orig[i][2]) ww(i + 2, orig[i][3]) end
	end
	out:write(string.format("patch %d %s\n", frame, on and "on" or "off"))
end
taps = {}
if mode == "log" then
	-- each CALLA goes to a stub instead: MOVE A0,@MARK,0 / JAUC reader (the game is unchanged but for the write)
	local stub = tonumber(env("STUB"), 16)
	-- (the stub: 8 words per site; MARK, 32 words on, is where the stubs write)
	local si = widx(stub)
	local mark = stub + 0x200
	for k, i in ipairs(sites) do
		local reader = orig[i][2] | (orig[i][3] << 16)
		local s0 = si + 8 * (k - 1)
		ww(s0, 0x0580) ww(s0 + 1, mark & 0xFFFF) ww(s0 + 2, mark >> 16)
		ww(s0 + 3, 0xC080) ww(s0 + 4, reader & 0xFFFF) ww(s0 + 5, reader >> 16)
		local sb = stub + 16 * 8 * (k - 1)
		ww(i + 1, sb & 0xFFFF) ww(i + 2, sb >> 16)
	end
	taps[#taps + 1] = sp:install_write_tap(mark, mark + 15, "mark", function(offset, data, mask)
		out:write(string.format("call %d idx %d state %d ret %08X\n", frame, data, sp:read_u16(state_a),
			sp:read_u32(cpu.state["SP"].value)))
	end)
elseif mode == "rule" then
	patch(true)                          -- the board's latch starts at 0
	taps[#taps + 1] = sp:install_write_tap(state_a, state_a + 15, "state", function(offset, data, mask)
		patch(data ~= 1)
	end)
elseif mode == "always" then
	patch(true)
end
taps[#taps + 1] = sp:install_write_tap(state_a, state_a + 15, "statelog", function(offset, data, mask)
	out:write(string.format("state %d %d\n", frame, data))
end)
taps[#taps + 1] = sp:install_read_tap(0xFFFFFFE0, 0xFFFFFFFF, "reset", function(offset, data, mask)
	out:write(string.format("reset %d\n", frame))
end)
local function field(port, name)
	for n, f in pairs(machine.ioport.ports[port].fields) do if n == name then return f end end
end
local b1 = field(":IN0", env("BUTTON"))
local coin = field(":IN2", "Coin 1")
local start = field(":IN2", "1 Player Start")
emu.register_frame_done(function()
	frame = frame + 1
	if frame == 400 or frame == 900 then b1:set_value(1) end
	if frame == 410 or frame == 910 then b1:set_value(0) end
	for c = 0, 3 do
		if frame == A_END + 1 + 40 * c then coin:set_value(1) end
		if frame == A_END + 12 + 40 * c then coin:set_value(0) end
	end
	if frame > A_END + 200 and frame < A_END + PLAY then
		local k = (frame - A_END) % 40
		if k == 0 then b1:set_value(1) start:set_value(1) end
		if k == 10 then b1:set_value(0) start:set_value(0) end
	end
	if frame == A_END + PLAY then b1:set_value(0) start:set_value(0) end
	if SNAP > 0 and frame % SNAP == 0 then machine.video:snapshot() end
	if frame % 1000 == 0 then out:flush() end
	if frame >= B_END then out:close() machine:exit() end
end)
