-- kodes_menu.lua - UMK3's Kombat Kodes, Ultimate Kombat Kodes, EJB menu and
-- attract sound played in MAME 0.289 / HBMAME 0.289 as the core plays them
-- (Build 98: written to check the HBMAME hacks' MRAs)
--
-- KM_MODE
--   vs      From power-on: coins, a two-player game, both pick at the
--           fighter select; a state is saved in the frame the VS screen
--           (state 9) starts. Each kode of KM_KODES (6 digits) is then
--           entered from that state as rtl/wunit_kodes.sv enters it (from
--           24 frames after the state was written: in round n every button
--           whose digit is n or more, P1 Low Punch / Block / Low Kick for
--           digits 1-3, P2 the same for 4-6, 4 frames down and 4 up). The
--           34010's reads of the kode tables (KM_TABS "bitaddr:entries,...",
--           4 bytes an entry) are watched until the screen ends: the game
--           reads its table from the top and stops at the kode that
--           matches, so the last entry read is the kode it took ("end": it
--           read the whole table, no kode; "-": that table was not read).
--           KM_SNAPKODE: a snapshot after that kode's screen.
--   ukk     From power-on: coins, a one-player game; player 1's energy is
--           kept at 1 so the CPU wins both rounds, the continue runs out,
--           and a state is saved in the frame the Ultimate Kombat Kode
--           screen (state 13h) starts (none: "no ukk screen"). Each kode of
--           KM_KODES (10 digits) is entered as the core enters it (P1 HP LP
--           BL LK HK for digits 1-5, P2 for 6-10); the result: the
--           CMOS words that changed by 600 frames later (byte offset:
--           before>after; the game stores an unlock there, EDB0h) and
--           snapshots. KM_TRACE: each state from the fight on, with a
--           snapshot (where a game goes instead of the screen).
--   ejb     From power-on: the EJB menu's code (rtl/wunit_macro.sv) from
--           frame KM_EJB (default 1500; the game takes it on screens that
--           are not a demo fight or a bio: UMK3 at 700 and 2600, not at
--           1100, 1600, 3200, 4000), then the presses KM_KEYS
--           ("frame:player:key[:frames],...", frames from power-on) and
--           snapshots at KM_SNAP (comma list of frames); exits at KM_EXIT.
--   attract From power-on, KM_EXIT frames of attract mode: logs each change
--           of the sound off flag (KM_FLAG, main RAM word) and counts the
--           sound commands each 600 frames.
--
-- Every mode first presses High Punch at frame 150: a new CMOS stops the
-- game at its "factory settings restored" message until a button.
-- KM_PATCH: a file of "offset:hexbytes" lines (tools/cut_content.py's runs;
-- or attract_sound.py's word: offset of the word in the program image)
-- written into the program ROM region before the game runs. KM_KSTATE: the
-- state variable (hex, default 6096). KM_OUT: results.txt and snapshots.
--
-- Run: hbwunit <set> -rompath ROMS -state_directory DIR -snapshot_directory DIR
--      -video none -sound none -nothrottle -autoboot_script kodes_menu.lua

local machine = manager.machine
local env = os.getenv
local ram = machine.memory.shares[":mainram"]
local nv = machine.memory.shares[":nvram"]
local space = machine.devices[":maincpu"].spaces["program"]
local screen = machine.screens[":screen"]
local out = env("KM_OUT") or "."
local mode = env("KM_MODE") or "vs"
local kst = tonumber(env("KM_KSTATE") or "6096", 16)
local pb = { kst + 7, kst + 7 + 0xBB }

local res = assert(io.open(out .. "/results.txt", "a"))
local function say(s) res:write(s .. "\n") res:flush() end
local function rd(w) return ram:read_u16(w * 2) end
local function wr(w, v) ram:write_u16(w * 2, v & 0xFFFF) end

if env("KM_PATCH") then
	local rgn = machine.memory.regions[":maincpu"]
	for line in io.lines(env("KM_PATCH")) do
		local o, b = line:match("(%x+):(%x+)")
		if o then
			o = tonumber(o, 16)
			for k = 0, #b / 2 - 1 do rgn:write_u8(o + k, tonumber(b:sub(2 * k + 1, 2 * k + 2), 16)) end
		end
	end
end

-- MAME's midwunit.cpp ports (as finishing_moves.lua)
local map = {
	{ U = {"IN0", 0x0001}, D = {"IN0", 0x0002}, L = {"IN0", 0x0004}, R = {"IN0", 0x0008}, HP = {"IN0", 0x0010},
	  BL = {"IN0", 0x0020}, HK = {"IN0", 0x0040}, LP = {"IN1", 0x0001}, LK = {"IN1", 0x0002}, RN = {"IN1", 0x0004} },
	{ U = {"IN0", 0x0100}, D = {"IN0", 0x0200}, L = {"IN0", 0x0400}, R = {"IN0", 0x0800}, HP = {"IN0", 0x1000},
	  BL = {"IN0", 0x2000}, HK = {"IN0", 0x4000}, LP = {"IN1", 0x0010}, LK = {"IN1", 0x0020}, RN = {"IN1", 0x0040} } }
local fields = {}
for p = 1, 2 do
	fields[p] = {}
	for k, m in pairs(map[p]) do
		for _, f in pairs(machine.ioport.ports[":" .. m[1]].fields) do
			if (f.mask & m[2]) ~= 0 then fields[p][k] = f end
		end
	end
end
local coin = {}
for _, f in pairs(machine.ioport.ports[":IN2"].fields) do coin[f.mask] = f end
local function release_all() for p = 1, 2 do for _, f in pairs(fields[p]) do f:set_value(0) end end end

local frame = 0
local function wait(n) for i = 1, n do coroutine.yield() end end
local function upto(f) while frame < f do coroutine.yield() end end
local function push(f, field) upto(f) field:set_value(1) upto(f + 5) field:set_value(0) end
local function snap(name) screen:snapshot(name .. ".png") end

-- the kode tables' reads: the last entry read since `reads` was cleared
local tabs = {}
for a, n in (env("KM_TABS") or ""):gmatch("(%x+):(%d+)") do
	tabs[#tabs + 1] = { lo = tonumber(a, 16), n = tonumber(n) }
end
local last = {}
taps = {}
for i, t in ipairs(tabs) do
	taps[i] = space:install_read_tap(t.lo, t.lo + 32 * (t.n + 1) - 1, "kt" .. i, function(offset, data, mask)
		last[i] = math.max(last[i] or -1, (offset - t.lo) // 32)
	end)
end

local function wait_state(v, limit)
	local n = 0
	while rd(kst) ~= v do
		wait(1) n = n + 1
		if n > limit then return false end
	end
	return true
end

-- start a game: n players, both pick what the cursor is on. Player 2 comes
-- in once the fighter select (state 4) is up: WaveNet shows its network
-- screen (state 14h) for some 800 frames first and takes no start there
local function start(n)
	push(150, fields[1].HP)
	for _, f in ipairs({ 400, 430, 460, 490 }) do push(f, coin[0x0001]) end
	push(550, coin[0x0004])
	if not wait_state(4, 3000) then say("no fighter select") return end
	local f0 = frame
	if n == 2 then push(f0 + 30, coin[0x0020]) end
	upto(f0 + 150) fields[1].HP:set_value(1) if n == 2 then fields[2].HP:set_value(1) end
	upto(f0 + 155) release_all()
end

-- a kode's presses: round r presses every button whose digit is r or more
local function enter(digits, keys)
	local top = 0
	for k = 1, #digits do top = math.max(top, tonumber(digits:sub(k, k))) end
	for r = 1, top do
		for k = 1, #digits do
			if tonumber(digits:sub(k, k)) >= r then keys[k]:set_value(1) end
		end
		wait(4)
		release_all()
		wait(4)
	end
end

local function vs_mode()
	start(2)
	if not wait_state(9, 6000) then say("no VS screen") return end
	machine:save("vs") wait(2)
	local keys = { fields[1].LP, fields[1].BL, fields[1].LK, fields[2].LP, fields[2].BL, fields[2].LK }
	for kode in (env("KM_KODES") or ""):gmatch("%d+") do
		machine:load("vs") wait(2)
		last = {}
		wait(22)
		enter(kode, keys)
		local n = 0
		while rd(kst) == 9 and n < 600 do wait(1) n = n + 1 end
		wait(30)
		local s = {}
		for i, t in ipairs(tabs) do
			s[#s + 1] = last[i] == nil and "-" or (last[i] >= t.n and "end" or tostring(last[i]))
		end
		say(string.format("vs %s %s", kode, table.concat(s, " ")))
		if env("KM_SNAPKODE") == kode then snap(out .. "/vs_" .. kode) end
	end
end

local function ukk_mode()
	start(1)
	if not wait_state(2, 6000) then say("no fight") return end
	-- player 1 at 1 energy until the CPU has won; then the continue runs out
	local n, sv = 0, rd(kst)
	while rd(kst) ~= 0x13 and n < 20000 do
		local e = rd(pb[1] + 9)
		if rd(kst) == 2 and e > 1 and e < 0x100 then wr(pb[1] + 9, 1) end
		wait(1) n = n + 1
		if rd(kst) ~= sv then
			sv = rd(kst)
			-- KM_TRACE: each state the game goes through, with a snapshot
			if env("KM_TRACE") then say(string.format("frame %d state %X", frame, sv)) snap(out .. string.format("/st_%06d_%X", frame, sv)) end
			if sv == 1 then break end
		end
	end
	if rd(kst) ~= 0x13 then say(string.format("no ukk screen (state %X at frame %d)", rd(kst), frame)) snap(out .. "/ukk_none") return end
	machine:save("ukk") wait(2)
	local keys = { fields[1].HP, fields[1].LP, fields[1].BL, fields[1].LK, fields[1].HK,
	               fields[2].HP, fields[2].LP, fields[2].BL, fields[2].LK, fields[2].HK }
	for kode in (env("KM_KODES") or ""):gmatch("%d+") do
		machine:load("ukk") wait(2)
		local before = {}
		for a = 0, nv.size - 1, 2 do before[a] = nv:read_u16(a) end
		wait(22)
		enter(kode, keys)
		wait(240)
		snap(out .. "/ukk_" .. kode)
		wait(360)
		snap(out .. "/ukk_" .. kode .. "_after")
		local changed = {}
		for a = 0, nv.size - 1, 2 do
			if nv:read_u16(a) ~= before[a] then changed[#changed + 1] = string.format("%X:%X>%X", a, before[a], nv:read_u16(a)) end
		end
		say(string.format("ukk %s state %X cmos %s", kode, rd(kst), table.concat(changed, " ")))
	end
end

local function ejb_mode()
	local f0 = tonumber(env("KM_EJB") or "1500")
	local seq = { {1,5}, {2,10}, {1,3}, {2,1}, {1,2}, {2,2}, {1,3}, {2,3} }
	push(150, fields[1].HP)         -- past the power-on CMOS message (a new CMOS)
	upto(f0)
	for _, s in ipairs(seq) do
		for k = 1, s[2] do
			fields[s[1]].BL:set_value(1) wait(4) fields[s[1]].BL:set_value(0) wait(4)
		end
	end
	say(string.format("ejb code done at frame %d, state %X", frame, rd(kst)))
	local ev = {}
	for f, p, k, n in (env("KM_KEYS") or ""):gmatch("(%d+):(%d):(%a+):?(%d*)") do
		ev[#ev + 1] = { f = tonumber(f), p = tonumber(p), k = k, n = tonumber(n) or 4 }
	end
	for f in (env("KM_SNAP") or ""):gmatch("%d+") do ev[#ev + 1] = { f = tonumber(f), snap = true } end
	table.sort(ev, function(a, b) return a.f < b.f end)
	for _, e in ipairs(ev) do
		upto(e.f)
		if e.snap then
			snap(out .. string.format("/ejb_%06d", e.f))
		else
			fields[e.p][e.k]:set_value(1) wait(e.n) fields[e.p][e.k]:set_value(0)
		end
	end
	upto(tonumber(env("KM_EXIT") or "0"))
end

snd = 0
tap_snd = space:install_write_tap(0x01680000, 0x0168001f, "snd_w", function(offset, data, mask) snd = snd + 1 end)
local function attract_mode()
	local flag = tonumber(env("KM_FLAG") or "6210", 16)
	local v = rd(flag)
	say(string.format("frame 0 flag %X", v))
	local stop = tonumber(env("KM_EXIT") or "60000")
	push(150, fields[1].HP)
	while frame < stop do
		wait(1)
		if rd(flag) ~= v then v = rd(flag) say(string.format("frame %d flag %X", frame, v)) end
		if frame % 600 == 0 then say(string.format("frame %d sound writes %d", frame, snd)) snd = 0 end
	end
end

local function main()
	if mode == "vs" then vs_mode()
	elseif mode == "ukk" then ukk_mode()
	elseif mode == "ejb" then ejb_mode()
	elseif mode == "attract" then attract_mode() end
	say("done")
end

local co = coroutine.create(main)
sub = emu.add_machine_frame_notifier(function()
	frame = frame + 1
	if coroutine.status(co) ~= "dead" then
		local ok, err = coroutine.resume(co)
		if not ok then say("error: " .. tostring(err)) end
	end
	if coroutine.status(co) == "dead" then machine:exit() end
end)
