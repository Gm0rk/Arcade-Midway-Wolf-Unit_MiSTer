-- cheat_units.lua: do the units of the core's cheat tables match what MAME's own cheat engine does?
-- (run by tools/verify_cheats_mame.py, with the MAME that tools/mame_wu_cheat.patch changes)
-- Environment: VU_UNITS (lines "id wa data mask poke orig|-"), VU_OUT, VU_FRAME (the frame the cheats are
-- switched on: WU_CHEAT_FRAME of the patched MAME), VU_END (last frame checked).
local machine = manager.machine
local env = os.getenv
local ram = machine.memory.shares[":mainram"]
local rgn = machine.memory.regions[":maincpu"]
local frame_on = tonumber(env("VU_FRAME"))
local frame_end = tonumber(env("VU_END"))
local units = {}
for line in io.lines(env("VU_UNITS")) do
	local id, wa, data, mask, poke, orig = line:match("^(%S+) (%x+) (%x+) (%x+) (%d) (%S+)$")
	units[#units + 1] = { id = id, wa = tonumber(wa, 16), data = tonumber(data, 16), mask = tonumber(mask, 16),
		poke = tonumber(poke), orig = orig ~= "-" and tonumber(orig, 16) or nil, rom = tonumber(wa, 16) >= 0xFF80000 }
end
local function rd(u)
	if u.rom then return rgn:read_u16((u.wa - 0xFF80000) * 2) end
	return ram:read_u16((u.wa - 0x100000) * 2)
end
local function wr(u, v) ram:write_u16((u.wa - 0x100000) * 2, v & 0xFFFF) end
local f = 0
sub = emu.add_machine_frame_notifier(function()
	f = f + 1
	if f == frame_on - 5 then
		for _, u in ipairs(units) do
			local cur = rd(u)
			u.pre = cur
			if u.rom then u.pre_ok = (u.orig == cur)
			else
				-- a sentinel the cheat has to overwrite: the masked bits hold the opposite of the cheat's data
				wr(u, (cur & ~u.mask) | ((~u.data) & u.mask))
			end
		end
	elseif f > frame_on and f <= frame_end then
		for _, u in ipairs(units) do
			if (rd(u) & u.mask) == (u.data & u.mask) and not u.hit then u.hit = f end
		end
	end
	if f == frame_end then
		local out = assert(io.open(env("VU_OUT"), "w"))
		for _, u in ipairs(units) do
			out:write(string.format("%s %s %s %04X %04X\n", u.id, u.hit and "ok" or "FAIL",
				(u.rom and (u.pre_ok and "romok" or "ROMDIFF")) or "ram", u.pre or 0, rd(u)))
		end
		out:close()
		machine:exit()
	end
end)
