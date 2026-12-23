-- finishing_moves.lua - the core's finishing moves played in MAME 0.289 (MK3, UMK3)
-- and in HBMAME 0.289 (UMK3 Plus: stock MAME does not run it)
--
-- tools/finishing_moves.py --mame runs this once per character. From
-- power-on it inserts coins, starts a two-player game, picks the fighters
-- (FM_P1, FM_P2: the game's character numbers, written into the player
-- blocks until the first fight starts; the stage, FM_STAGE, all along), wins the
-- rounds for the winner (FM_WINNER) by setting the loser's energy to 1 and
-- walking in to punch, and saves a state at the FINISH HIM. Each test then
-- loads that state, waits for the FINISH HIM state (3), puts the winner the
-- given distance from the loser (the loser first moved FM_EDGE pixels off
-- the stage edge it was knocked to: some moves want room behind the loser),
-- enters the move and watches the game's finishing move type (1 Fatality,
-- 2 Stage Fatality, 3 Animality, 4 Friendship, 5 Babality) or, for the
-- Mercy, the loser's energy coming back.
--
-- FM_TESTS: one test a line, "id kind distances program":
--   kind f   at the FINISH HIM of a 2-0 match
--        m   at the FINISH HIM of round 3 (both players won a round)
--        a   after a Mercy (FM_MERCY at FM_MDIST) in round 3, at the
--            second FINISH HIM
--   distances  comma list, pixels between the fighters' X positions
--   program    as rtl/wunit_finish_moves.vh lists them (U D F B HP LP HK LK
--              BL RN, a+b together, hold:x, rel:x, w:frames, t:on/off, rdy (Build
--              89: waits for the loser dizzy and the winner standing when
--              FM_DIZZY and FM_STANCE give the loops, then 2 frames); tapped
--              4 frames, 4 apart), or one token a frame, r:IN0.IN1 in hex, as
--              sim/finish prints what the core's player holds. For direct
--              finishers (the core's read patch) sim/finish -cfg also says
--              when the patch goes on and off: p:WWWWW:F reads program ROM
--              word WWWWW (hex) as 0 from then on (F 1: the player stops
--              when the game starts the move, as the core's does), p:off
-- FM_OUT/results.txt: "id distance measured outcome" a line, "done" at the
-- end; measured is the distance when the move's last input went in.
--
-- FM_TRACE: a file that gets a line each frame while a move is played
-- (frame, FINISH HIM state, finishing move type, both energies, both X, IN0, IN1).
--
-- FM_DUMP=file with FM_SCENARIO=f|m: no tests; one game from the fighter
-- select on, played straight through (no state loads): f the winner wins two
-- rounds, the move FM_PROG (tokens as above) is entered at FM_DIST at the
-- FINISH HIM, the game runs on 900 frames; m the winner wins round 1, the
-- other round 2, the winner round 3 and enters FM_PROG at the FINISH HIM.
-- FILE gets "frame word value" (hex words) for every main RAM word the
-- finishing move player watches, in the frame it changes (sim/finish/
-- check_replay.py feeds that to the player; the line "frame fffff 0" marks
-- the frame the move is entered at).
--
-- Other settings: FM_UMK3 (1: UMK3's RAM layout, else MK3's), FM_KSTATE (the
-- state variable's main RAM word, hex), FM_LEAD (frames before a move,
-- default 10). Build 98, for UMK3 WaveNet: FM_WAITSEL=1 starts player 2 and
-- picks once the fighter select is up (its network screen comes first),
-- FM_HSMOKE=1 makes Human Smoke (22) with the game's own code (Smoke picked,
-- Back + HP + HK + Run + Block held from the VS screen to the fight), as WaveNet's select
-- hangs on 22 written into the player block.
--
-- Run: wtunit <set> -rompath ROMS -state_directory DIR -video none
--      -sound none -nothrottle -autoboot_script finishing_moves.lua

local machine = manager.machine
local ram = machine.memory.shares[":mainram"]
local env = os.getenv
local out = env("FM_OUT") or "."
local kst = tonumber(env("FM_KSTATE") or "6096", 16)
local umk3 = env("FM_UMK3") == "1"
-- offsets from the state variable: player 1's block (player 2's BBh on),
-- finishing move type, stage, FINISH HIM state
local pb = { kst + (umk3 and 7 or 5) }
pb[2] = pb[1] + 0xBB
local ftv = kst + (umk3 and 0x17D or 0x17B)
local stv = kst + (umk3 and 0x190 or 0x18B)
local fhv = kst + (umk3 and 0x194 or 0x18F)
local pc = { tonumber(env("FM_P1") or "-1"), tonumber(env("FM_P2") or "0") }
local stage = env("FM_STAGE") and tonumber(env("FM_STAGE"), 16)
local winner = tonumber(env("FM_WINNER") or "1")
local edge = tonumber(env("FM_EDGE") or "160")
local lead = tonumber(env("FM_LEAD") or "10")
local tag = env("FM_TAG") or "fm"
local hsmoke = env("FM_HSMOKE") == "1"

local function rd(w) return ram:read_u16(w * 2) end
local function wr(w, v) ram:write_u16(w * 2, v & 0xFFFF) end
local function obj(p)
	local v = rd(pb[p]) | (rd(pb[p] + 1) << 16)
	if v < 0x01000000 or v >= 0x01400000 then return nil end
	return (v - 0x01000000) >> 4
end
local function xpos(p)
	local o = obj(p)
	if not o then return 0 end
	local v = rd(o + 9)
	return v >= 0x8000 and v - 0x10000 or v
end
local function energy(p) return rd(pb[p] + 9) end

-- the core's one-word ROM read patch (direct finishers): the word's real
-- value is kept while it reads 0
local rom = machine.memory.regions[":maincpu"]
local patched, saved = nil, 0
local watching, aborted = false, false
local function patch_off()
	if patched then rom:write_u16(patched * 2, saved) patched = nil end
end
local function patch_on(w)
	patch_off()
	saved = rom:read_u16(w * 2)
	patched = w
	rom:write_u16(w * 2, 0)
end

local res = assert(io.open(out .. "/results.txt", "w"))
local function say(s) res:write(s .. "\n") res:flush() end

-- MAME's midwunit.cpp MK3 ports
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

local dump = env("FM_DUMP") and io.open(env("FM_DUMP"), "w")
local dprev = {}
local function dump_frame(frame)
	local words = { kst, fhv, ftv, pb[1], pb[1] + 1, pb[1] + 4, pb[1] + 5, pb[1] + 6, pb[1] + 9, pb[1] + 12,
		pb[2], pb[2] + 1, pb[2] + 4, pb[2] + 5, pb[2] + 6, pb[2] + 9, pb[2] + 12 }
	-- Build 89: the fighters' processes' resume addresses (process words 0Eh-0Fh)
	for p = 1, 2 do
		local q = rd(pb[p] + 4) | (rd(pb[p] + 5) << 16)
		if q >= 0x01000000 and q < 0x01400000 then
			q = (q - 0x01000000) >> 4
			words[#words + 1] = q + 0x0E
			words[#words + 1] = q + 0x0F
		end
	end
	for _, w in ipairs(words) do
		local v = rd(w)
		if dprev[w] ~= v then
			dprev[w] = v
			dump:write(string.format("%d %x %x\n", frame, w, v))
		end
	end
	-- the fighters' X positions: the game writes them every frame
	for p = 1, 2 do
		local o = obj(p)
		if o then dump:write(string.format("%d %x %x\n", frame, o + 9, rd(o + 9))) end
	end
	dump:flush()
end

local frame = 0
local function set(p, k, on) fields[p][k]:set_value(on and 1 or 0) end
local function release_all() for p = 1, 2 do for _, f in pairs(fields[p]) do f:set_value(0) end end end
-- FM_TRACE=file: a line a frame while a move is played, "frame fh type e1 e2 x1 x2"
local trace = env("FM_TRACE") and io.open(env("FM_TRACE"), "w")
local tracing = false
local each_frame = nil          -- FM_SCENARIO=r: the player walking, called every frame
local function wait(n)
	for _ = 1, n do
		coroutine.yield()
		if each_frame then each_frame() end
		if trace and tracing then
			trace:write(string.format("%d %d %d %d %d %d %d %04X %04X\n", frame, rd(fhv), rd(ftv), energy(1), energy(2), xpos(1), xpos(2),
				machine.ioport.ports[":IN0"]:read(), machine.ioport.ports[":IN1"]:read()))
			trace:flush()
		end
		-- the game has started the move (the core's player stops there)
		if watching and not aborted and rd(ftv) ~= 0 then aborted = true end
		if aborted then return end
	end
end
local t_on, t_off = 4, 4
local function tap(p, keys)
	for _, k in ipairs(keys) do set(p, k, true) end
	wait(t_on)
	for _, k in ipairs(keys) do set(p, k, false) end
	wait(t_off)
end
local function upto(f) while frame < f do coroutine.yield() end end
-- a fighter's process's resume address (process words 0Eh-0Fh; the process: player block words 4-5)
local diz_a = env("FM_DIZZY") and tonumber(env("FM_DIZZY"), 16)
local stn_a = env("FM_STANCE") and tonumber(env("FM_STANCE"), 16)
local function resume(p)
	local q = rd(pb[p] + 4) | (rd(pb[p] + 5) << 16)
	if q < 0x01000000 or q >= 0x01400000 then return nil end
	q = (q - 0x01000000) >> 4
	return rd(q + 0x0E) | (rd(q + 0x0F) << 16)
end

-- a program, for player p (F and B by the side the opponent is on)
local function do_move(p, prog)
	local fwd = xpos(3 - p) > xpos(p) and "R" or "L"
	local function key(k)
		if k == "F" then return fwd end
		if k == "B" then return fwd == "R" and "L" or "R" end
		return k
	end
	local toks = {}
	for t in prog:gmatch("%S+") do toks[#toks + 1] = t end
	local dist
	t_on, t_off = 4, 4
	watching, aborted = false, false
	for i, tok in ipairs(toks) do
		if aborted then
			dist = math.abs(xpos(1) - xpos(2))
			break
		end
		if i == #toks then dist = math.abs(xpos(1) - xpos(2)) end
		local r0, r1 = tok:match("^r:(%x+)%.(%x+)$")
		local pw, pf = tok:match("^p:(%x+):(%d)$")
		local h, r, w = tok:match("^hold:(.+)$"), tok:match("^rel:(.+)$"), tok:match("^w:(%d+)$")
		local tn, tf = tok:match("^t:(%d+)/(%d+)$")
		if tok == "rdy" then
			-- Build 89, READY: the loser dizzy and the winner standing (FM_DIZZY, FM_STANCE: the two
			-- loops' resume addresses, hex, tools/finish_ready.py; without them only the 2 frames)
			local n = 0
			while (diz_a and resume(3 - p) ~= diz_a or stn_a and resume(p) ~= stn_a) and n < 300 do wait(1) n = n + 1 end
			wait(2)
		elseif tok == "p:off" then
			patch_off()
		elseif pw then
			patch_on(tonumber(pw, 16))
			watching = pf == "1"
		elseif tn then
			t_on, t_off = tonumber(tn), tonumber(tf)
			wait(1)
		elseif r0 then
			local v = { IN0 = tonumber(r0, 16), IN1 = tonumber(r1, 16) }
			for pp = 1, 2 do
				for k, m in pairs(map[pp]) do set(pp, k, (v[m[1]] & m[2]) ~= 0) end
			end
			wait(1)
		elseif w then
			wait(tonumber(w))
		elseif h or r then
			for k in (h or r):gmatch("[^+]+") do set(p, key(k), h ~= nil) end
			wait(t_off)
		else
			local keys = {}
			for k in tok:gmatch("[^+]+") do keys[#keys + 1] = key(k) end
			tap(p, keys)
		end
	end
	if aborted then dist = dist or math.abs(xpos(1) - xpos(2)) end
	patch_off()
	watching, aborted = false, false
	return dist
end

-- the winner d from the loser, the loser moved off the stage edge first. The
-- loser keeps the speed it was knocked down with and slides on about 10
-- pixels after it is put down: the winner goes d from where it comes to rest
-- (up to Build 49 both were put down at once and the move was checked d + 10
-- apart, which is what the Move List's distances were measured at)
local function place(d)
	local l = 3 - winner
	local s = xpos(l) > xpos(winner) and 1 or -1
	wr(obj(l) + 9, xpos(l) - s * edge)
	if env("FM_SETTLE") == "0" then wr(obj(winner) + 9, xpos(l) - s * d) return end
	local still, last = 0, nil
	for _ = 1, 40 do
		wait(1)
		local x = xpos(l)
		still = (x == last) and still + 1 or 0
		last = x
		if still >= 3 then break end
	end
	wr(obj(winner) + 9, xpos(l) - s * d)
end

local function win_round(w, last)
	local l = 3 - w
	while rd(kst) ~= 2 do wait(1) end
	wait(10)
	wr(pb[l] + 9, 1)
	local n = 0
	while energy(l) > 0 and n < 900 do
		local dx = xpos(l) - xpos(w)
		if math.abs(dx) > (last and 72 or 60) then
			local k = dx > 0 and "R" or "L"
			set(w, k, true) wait(1) set(w, k, false)
		elseif last == "upper" then
			-- FM_SCENARIO=r: the round's one hit an uppercut (D + HP) or a sweep (B + HK)
			set(w, "D", true) wait(3) tap(w, {"HP"}) wait(2) set(w, "D", false)
		elseif last == "sweep" then
			local b = dx > 0 and "L" or "R"
			set(w, b, true) wait(1) tap(w, {"HK"}) set(w, b, false)
		else
			tap(w, {"HP"})
		end
		if energy(l) > 1 and energy(l) < 0x100 then wr(pb[l] + 9, 1) end
		n = n + 1
	end
	release_all()
	return energy(l) == 0
end

local function wait_finish()
	local n = 0
	while rd(fhv) ~= 3 and n < 300 do wait(1) n = n + 1 end
end

-- the finishing move type, or the loser's energy back (Mercy)
local function outcome(l)
	for i = 1, 300 do
		if rd(ftv) == 6 then
			-- UMK3 Plus's Mercy sets the finish type to 6 as well as giving the loser
			-- his energy back (stock UMK3's leaves it 0): the energy tells which it was
			for j = 1, 120 do
				if energy(l) > 0 and energy(l) < 0x100 then return "revived" end
				wait(1)
			end
			return "type6"
		end
		if rd(ftv) ~= 0 then return "type" .. rd(ftv) end
		if energy(l) > 0 and energy(l) < 0x100 then return "revived" end
		if rd(kst) ~= 2 and i > 30 then return "none" end
		wait(1)
	end
	return "none"
end

local fought = true             -- until the fighter select: nothing forced
local function setup(plan, name)
	machine:load("sel") wait(2)
	fought = false
	for i = 1, #plan do
		if not win_round(tonumber(plan:sub(i, i))) then say("setup failed " .. plan) return false end
	end
	wait(3)
	machine:save(name) wait(2)
	return true
end

local tests = {}
for line in (env("FM_TESTS") and io.lines(env("FM_TESTS")) or function() end) do
	local id, kind, dists, prog = line:match("^(%S+)%s+(%S+)%s+(%S+)%s+(.+)$")
	if id then
		local ds = {}
		for d in dists:gmatch("%d+") do ds[#ds + 1] = tonumber(d) end
		tests[#tests + 1] = { id = id, kind = kind, dists = ds, prog = prog }
	end
end

local function run(t, st)
	for _, d in ipairs(t.dists) do
		patch_off()
		machine:load(st) wait(2)
		-- UMK3 Plus's Mercy leaves the finish type at 6, and the state after it is
		-- saved with that: the game would look as if it had taken the move already
		wr(ftv, 0)
		release_all()
		wait_finish()
		place(d)
		wait(lead)
		tracing = trace ~= nil
		if trace then trace:write(string.format("# %s %d\n", t.id, d)) end
		local dist = do_move(winner, t.prog)
		local o = outcome(3 - winner)
		if trace then release_all() wait(90) end       -- what the game does next
		tracing = false
		-- let the game see the buttons let go before the next run loads its
		-- state: a move the game took stops the program with a button down,
		-- and the next run would start with that button held
		release_all()
		wait(3)
		say(string.format("%s %d %d %s", t.id, d, dist or -1, o))
	end
end

-- FM_SCENARIO=r (Build 89): the core's player as it goes from the FINISH HIM on, with a
-- player who walks. FM_TESTS lines "id kind target,lo,hi,site program" (site: the move's
-- frame limit word, decimal, 0 none; program: a direct program as the vh lists it); kind f
-- or m as for the other tests, the last round's one hit FM_LAST (punch, upper, sweep).
-- From the FINISH HIM the player (this script) walks to the target distance while the core
-- lets it; the core's player starts a move that is not a charge once the loser stands dizzy
-- (FM_DIZZY) and the winner is in the window lo-hi (it holds the controls from then on), a
-- charge once the winner has stood (FM_STANCE); 10 frames later the program, with READY as
-- the core has it (the loser dizzy and the winner in the window, the controls held, the winner
-- standing or holding Block, 2 frames). Results: "id last target outcome distance frames"
-- (frames: from the FINISH HIM to the program's end).
local function run_ready(t, st)
	local target, lo, hi, site = t.dists[1], t.dists[2], t.dists[3], t.dists[4]
	local l = 3 - winner
	patch_off()
	machine:load(st) wait(2)
	wr(ftv, 0)
	release_all()
	local f0 = frame
	local toks = {}
	for x in t.prog:gmatch("%S+") do toks[#toks + 1] = x end
	local chg = toks[1] ~= "rdy"
	local take, seen, held_bl = false, false, false
	local function dist() return math.abs(xpos(1) - xpos(2)) end
	local function inwin() local d = dist() return d >= lo and (hi == 511 or d <= hi) end
	each_frame = function()
		if resume(winner) == stn_a then seen = true end
		if take then set(winner, "L", false) set(winner, "R", false) return end
		local fwd = xpos(l) > xpos(winner) and "R" or "L"
		local back = fwd == "R" and "L" or "R"
		local d = dist()
		set(winner, fwd, d > target + 3)
		set(winner, back, d < target - 3)
	end
	local n = 0
	while rd(fhv) == 3 and n < 400 and not ((chg and seen) or (not chg and resume(l) == diz_a and inwin())) do
		wait(1) n = n + 1
	end
	if rd(fhv) ~= 3 or n >= 400 then
		each_frame = nil
		release_all()
		say(string.format("%s %s %d never %d %d", t.id, env("FM_LAST") or "punch", target, dist(), frame - f0))
		return
	end
	if not chg then take = true end
	wait(10)
	if site > 0 then patch_on(site) watching = t.kind ~= "m" end
	aborted = false
	t_on, t_off = 4, 4
	for _, tok in ipairs(toks) do
		if aborted then break end
		local fwd = xpos(l) > xpos(winner) and "R" or "L"
		local function key(k)
			if k == "F" then return fwd end
			if k == "B" then return fwd == "R" and "L" or "R" end
			return k
		end
		local h, r, w = tok:match("^hold:(.+)$"), tok:match("^rel:(.+)$"), tok:match("^w:(%d+)$")
		if tok == "rdy" then
			n = 0
			while rd(fhv) == 3 and n < 400 and not (resume(l) == diz_a and inwin()) do wait(1) n = n + 1 end
			take = true
			n = 0
			while rd(fhv) == 3 and n < 100 and not (resume(winner) == stn_a or held_bl) do wait(1) n = n + 1 end
			wait(2)
		elseif w then
			wait(tonumber(w))
		elseif h or r then
			for k in (h or r):gmatch("[^+]+") do
				set(winner, key(k), h ~= nil)
				if k == "BL" then held_bl = h ~= nil end
			end
			wait(t_off)
		else
			local keys = {}
			for k in tok:gmatch("[^+]+") do keys[#keys + 1] = key(k) end
			tap(winner, keys)
		end
	end
	local d = dist()
	local fr = frame - f0
	each_frame = nil
	release_all()
	patch_off()
	watching, aborted = false, false
	say(string.format("%s %s %d %s %d %d", t.id, env("FM_LAST") or "punch", target, outcome(l), d, fr))
end

local function setup_last(plan, name, last)
	machine:load("sel") wait(2)
	fought = false
	for i = 1, #plan do
		if not win_round(tonumber(plan:sub(i, i)), i == #plan and last or nil) then
			say(string.format("setup failed %s round %d: energies %X %X, X %d %d, state %X", plan, i, energy(1), energy(2), xpos(1), xpos(2), rd(kst)))
			return false
		end
	end
	release_all()
	wait_finish()
	machine:save(name) wait(2)
	return true
end

local function main()
	-- power-on to the fighter select (frames as MAME's frame notifier
	-- counts them): two credits each, both players in, both pick
	local function push(f, field)
		upto(f) field:set_value(1) upto(f + 5) field:set_value(0)
	end
	push(150, fields[1].HP)
	for _, f in ipairs({ 400, 430, 460, 490 }) do push(f, coin[0x0001]) end
	push(550, coin[0x0004])
	if env("FM_WAITSEL") == "1" then
		-- Build 98, UMK3 WaveNet: its network screen (state 14h) holds the
		-- fighter select back some 800 frames; player 2 comes in once the
		-- select (state 4) is up
		while rd(kst) ~= 4 do wait(1) end
		local f0 = frame
		push(f0 + 30, coin[0x0020])
		upto(f0 + 150) set(1, "HP", true) set(2, "HP", true)
		upto(f0 + 152) machine:save("sel")
		upto(f0 + 155) release_all()
	else
		push(700, coin[0x0020])
		push(760, coin[0x0020])
		upto(850) set(1, "HP", true) set(2, "HP", true)
		upto(852) machine:save("sel")
		upto(855) release_all()
	end
	local scen = env("FM_SCENARIO")
	if scen then
		fought = false                  -- the fighters as FM_P1 / FM_P2 say, until the fight starts
		local w = winner
		local plan = scen == "f" and (w == 1 and "11" or "22") or (w == 1 and "121" or "212")
		for i = 1, #plan do
			if not win_round(tonumber(plan:sub(i, i))) then say("scenario failed " .. plan) say("done") return end
		end
		wait_finish()
		if env("FM_RELOAD") then machine:save("rl") wait(2) machine:load("rl") wait(2) release_all() wait_finish() end
		place(tonumber(env("FM_DIST") or "140"))
		wait(lead)
		tracing = trace ~= nil
		-- the move is picked here: the frame after the one the fighters were put down in
		-- (the dump holds a frame's words as they were when it began)
		if dump then dump:write(string.format("%d fffff 0\n", frame + 1)) end
		say(string.format("winner's character %d", rd(pb[w] + 6)))
		local dist = do_move(w, env("FM_PROG") or "")
		say("scenario " .. scen .. " " .. (dist or -1) .. " " .. outcome(3 - w))
		tracing = false
		release_all()
		wait(900)
		say("done")
		return
	end
	local need = {}
	for _, t in ipairs(tests) do need[t.kind] = true end
	local w = winner
	if env("FM_READY") == "1" then
		local last = env("FM_LAST") or "punch"
		if need.f and setup_last(w == 1 and "11" or "22", tag .. "rf", last) then
			for _, t in ipairs(tests) do if t.kind == "f" then run_ready(t, tag .. "rf") end end
		end
		if need.m and setup_last(w == 1 and "121" or "212", tag .. "rm", last) then
			for _, t in ipairs(tests) do if t.kind == "m" then run_ready(t, tag .. "rm") end end
		end
		say("done")
		return
	end
	if need.f and setup(w == 1 and "11" or "22", tag .. "f") then
		for _, t in ipairs(tests) do if t.kind == "f" then run(t, tag .. "f") end end
	end
	if (need.m or need.a) and setup(w == 1 and "121" or "212", tag .. "m") then
		for _, t in ipairs(tests) do if t.kind == "m" then run(t, tag .. "m") end end
		if need.a then
			machine:load(tag .. "m") wait(2)
			wait_finish()
			place(tonumber(env("FM_MDIST") or "220"))
			wait(lead)
			do_move(w, env("FM_MERCY") or "hold:RN w:66 D D rel:RN")
			local o = outcome(3 - w)
			if o ~= "revived" then
				say("mercy " .. o)
			else
				wait(60)
				if win_round(w) then
					wait(3) machine:save(tag .. "a") wait(2)
					for _, t in ipairs(tests) do if t.kind == "a" then run(t, tag .. "a") end end
				else
					say("animality setup failed")
				end
			end
		end
	end
	say("done")
end

local co = coroutine.create(main)
sub = emu.add_machine_frame_notifier(function()
	frame = frame + 1
	if dump then dump_frame(frame) end
	if not fought then
		local st = rd(kst)
		for p = 1, 2 do
			if hsmoke and pc[p] == 22 then
				-- Build 98, FM_HSMOKE=1 (UMK3 WaveNet: its fighter select hangs
				-- on 22 written there): Smoke (14) until the VS screen, where
				-- the game's own code makes him Human Smoke, Back + HP + HK +
				-- Run + Block held from the VS screen (state 9) until the fight
				-- (2): the game looks at them as the fight is set up (6, 7)
				local vs = st == 9 or st == 6 or st == 7
				if not vs and st ~= 2 then wr(pb[p] + 6, 14) end
				local back = p == 1 and "L" or "R"
				for _, k in ipairs({ back, "HP", "HK", "RN", "BL" }) do set(p, k, vs) end
			elseif pc[p] >= 0 then
				wr(pb[p] + 6, pc[p])
			end
		end
		if st == 2 then fought = true end
	end
	-- the stage all along (MK3 sets its own stage for Smoke)
	if stage and frame > 855 then wr(stv, stage) end
	if coroutine.status(co) ~= "dead" then
		local ok, err = coroutine.resume(co)
		if not ok then say("error " .. tostring(err)) end
	end
	if coroutine.status(co) == "dead" then res:close() machine:exit() end
end)
