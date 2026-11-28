-- ai_level.lua - the CPU opponent's level in MAME 0.289 (MK3, UMK3)
--
-- The game keeps the CPU opponent's level, 0 (easiest) to 9, in one word of
-- main RAM (tools/ai_level.py finds it). This script plays a 1-player game
-- from power-on, match after match (the player wins every round, or loses
-- every one: AI_PLAY), and writes what the word does; with AI_LEVEL it also
-- does what the core's board does (rtl/midway_wunit.sv): every write to the
-- word of a value under 10 stores the chosen level instead, but in attract
-- mode (the state variable 1: the demo fights set their own level, and
-- UMK3's Rain against Shao Kahn freezes at another; Build 93).
--
-- Environment:
--   AI_OUT     results file
--   AI_WORD    the level word's main RAM word address (hex)
--   AI_LEVEL   0-9: hold the level there; unset or -1: the game's own
--   AI_FROM    (with AI_LEVEL) the frame the hold starts at (default 0), and
--   AI_TO      the frame it ends at (default: never): the option switched on
--              or off in the middle of a game
--   AI_PLAY    win (default): the player wins every round; lose: the CPU does
--   AI_FRAMES  frames to run (default 14000)
--   AI_UMK3    1 (default): UMK3's RAM layout, 0: MK3's
--   FM_KSTATE  the state variable's word (hex, default 6096)
--   AI_HIT     N: no match is played: the player stands still in the first
--              fight for N frames (from the 90th after it begins; refilled
--              when low) and the file ends with a "hit" line, then MAME exits
--
-- Each line of AI_OUT: "frame event ...":
--   w FRAME DATA PC   a CPU write to the word (DATA is what the game wrote)
--   fight FRAME LEVEL a fight starts: the word's value
--   hit FRAME LEVEL T N D (AI_HIT) the first fight's behaviour: frames to the
--                        first hit on the player (T, -1 if none), the hits
--                        taken (N) and the energy they took (D)
--
-- Run: wtunit <set> -rompath ROMS -video none -sound none -nothrottle
--      -autoboot_script ai_level.lua

local machine = manager.machine
local ram = machine.memory.shares[":mainram"]
local env = os.getenv
local out = assert(io.open(env("AI_OUT"), "w"))
local word = tonumber(env("AI_WORD"), 16)
local pin = tonumber(env("AI_LEVEL") or "-1")
local pin_from = tonumber(env("AI_FROM") or "0")
local pin_to = tonumber(env("AI_TO") or "0")
local lose = env("AI_PLAY") == "lose"
local last_frame = tonumber(env("AI_FRAMES") or "14000")
local umk3 = env("AI_UMK3") ~= "0"
local kst = tonumber(env("FM_KSTATE") or "6096", 16)
local hit_frames = tonumber(env("AI_HIT") or "0")
local cpu = machine.devices[":maincpu"]
local space = cpu.spaces["program"]

local function rd(w) return ram:read_u16(w * 2) end
local function wr(w, v) ram:write_u16(w * 2, v & 0xFFFF) end
local pb = { kst + (umk3 and 7 or 5) }
pb[2] = pb[1] + 0xBB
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

local frame = 0
-- the board: a CPU write of a value under 10 to the word stores the level
local a0 = 0x01000000 + word * 16
tap = space:install_write_tap(a0, a0 + 15, "level", function(offset, data, mask)
	out:write(string.format("w %d %d %x\n", frame, data & 0xFFFF, cpu.state["PC"].value))
	if pin >= 0 and (data & 0xFFFF) < 10 and rd(kst) ~= 1 and frame >= pin_from and (pin_to == 0 or frame < pin_to) then return pin end
end)

local fields = {}
for _, f in pairs(machine.ioport.ports[":IN0"].fields) do fields[f.mask] = f end
local coin = {}
for _, f in pairs(machine.ioport.ports[":IN2"].fields) do coin[f.mask] = f end
local HP, R, L = fields[0x10], fields[0x08], fields[0x04]
local function push(f, field)
	if frame == f then field:set_value(1) end
	if frame == f + 5 then field:set_value(0) end
end

local prevk, step, nfight = -1, 0, 0
local fstart, hurt, e0, dmg, hits = 0, -1, 0, 0, 0
local first = true
sub = emu.add_machine_frame_notifier(function()
	frame = frame + 1
	local k = rd(kst)
	if k == 2 and prevk ~= 2 then
		nfight = nfight + 1
		fstart = frame
		out:write(string.format("fight %d %d\n", frame, rd(word)))
		out:flush()
	end
	prevk = k
	push(150, HP)
	for _, f in ipairs({ 400, 430 }) do push(f, coin[0x0001]) end
	push(550, coin[0x0004])
	if lose and frame > 1000 and k ~= 2 and frame % 200 == 0 then coin[0x0001]:set_value(1) end
	if lose and frame > 1000 and k ~= 2 and frame % 200 == 5 then coin[0x0001]:set_value(0) coin[0x0004]:set_value(1) end
	if lose and frame > 1000 and k ~= 2 and frame % 200 == 10 then coin[0x0004]:set_value(0) end
	if frame >= 850 and k ~= 2 then
		-- fighter select and the screens between matches: HP now and then
		if frame % 40 == 0 then HP:set_value(1) elseif frame % 40 == 5 then HP:set_value(0) end
	end
	if k == 2 then
		step = step + 1
		if hit_frames > 0 then
			-- behaviour: the player stands still and is topped up when low; the
			-- damage the CPU does in AI_HIT frames is counted
			if frame == fstart + 90 then e0 = energy(1) hurt = -1 dmg = 0 hits = 0 end
			if frame > fstart + 90 then
				local e = energy(1)
				if e < e0 and e < 0x100 then
					if hurt < 0 then hurt = frame - (fstart + 90) end
					dmg = dmg + (e0 - e)
					hits = hits + 1
				end
				if e < 0x50 then wr(pb[1] + 9, 0xA0) e = 0xA0 end
				e0 = e < 0x100 and e or e0
			end
			R:set_value(0) L:set_value(0) HP:set_value(0)
			if frame == fstart + 90 + hit_frames then
				out:write(string.format("hit %d %d %d %d %d\n", frame, rd(word), hurt, hits, dmg))
				out:close()
				machine:exit()
			end
		elseif lose then
			-- the player stands still with one point of energy: the CPU finishes it
			R:set_value(0) L:set_value(0) HP:set_value(0)
			if energy(1) > 1 and energy(1) < 0x100 then wr(pb[1] + 9, 1) end
		else
			-- the CPU's energy is cut to 1 and the player walks in and punches
			if energy(2) > 1 and energy(2) < 0x100 then wr(pb[2] + 9, 1) end
			local dx = xpos(2) - xpos(1)
			R:set_value(0) L:set_value(0)
			if math.abs(dx) > 60 then
				(dx > 0 and R or L):set_value(1)
			elseif step % 8 == 0 then HP:set_value(1)
			elseif step % 8 == 4 then HP:set_value(0) end
			if energy(1) < 5 then wr(pb[1] + 9, 0xA0) end       -- keep the player alive
		end
	end
	if frame >= last_frame then
		out:close()
		machine:exit()
	end
end)
