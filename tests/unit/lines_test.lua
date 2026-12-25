-- Offline tests of cdr_lines.script: which words an NPC says at a grave (1.5.1).
-- 1.5.0 bug (Expand, 2026-12-25): the picks were file numbers of voice stalker_2; stalker_1 said idle_24 = other words. The words: docs\\grave-lines.md.
local T = require("harness")
local ROOT = "characters_voice\\human\\"

-- files: name below the voice folder -> length in ms
local function world(voice, files, pick)
	local w = { now = 1000, said = {}, known = {}, online = {}, log = "" }
	local prefix = ROOT .. voice .. "\\"
	local s = {
		math = setmetatable({ random = function(n) return math.min(pick or 1, n) end }, { __index = math }),
		time_global = function() return w.now end,
		snd_type = { talk = 7 },
		getFS = function() return { exist = function(_, root, name)
			T.eq(root, "$game_sounds$")
			return files[name:sub(#prefix + 1, -5)] and 1 or nil
		end } end,
		sound_object = function(name) return { length = function() return files[name:sub(#prefix + 1)] end } end,
		cdr_settings = { log = function(f, ...) w.log = w.log .. string.format(f, ...) .. "\n" end },
		level = { object_by_id = function(id) return w.online[id] end },
	}
	w.lines = T.load_script("cdr_lines", s)
	local npc = { id = function() return 5 end, name = function() return "digger" end, sound_prefix = function() return prefix end,
		alive = function() return not w.dead end, best_enemy = function() return w.enemy end }
	-- as CSoundPlayer (sound_player.cpp): the files that exist in number order, played by their place from 0; remove of an unknown key crashes
	function npc:add_sound(base, max, _, prio, mask, key)
		if w.known[key] then return 0 end
		local list = {}
		if files[base] then list[1] = base end
		for i = 0, max - 1 do if files[base .. i] then list[#list + 1] = base .. i end end
		if w.odd then list[#list + 1] = "?" end
		w.known[key] = list
		T.eq(prio .. " " .. mask, "2 1", "1.5.1 review: priority 1 kept cries of pain out")
		return #list
	end
	function npc:set_sound_mask(m) w.mask = m if m == -1 then w.idle = nil end end
	function npc:play_sound(key, _, _, _, _, id)
		T.ok(w.known[key][id + 1], "engine: no such sound")
		T.eq(w.mask, 0)
		if w.idle then return end -- the engine refuses it beside a playing one of the same mask and priority
		w.said[#w.said + 1] = w.known[key][id + 1]
	end
	function npc:remove_sound(key)
		T.ok(w.known[key], "engine crash: not there")
		w.known[key] = nil
	end
	w.npc, w.online[5] = npc, npc
	return w
end
local IDLE, LOOT = "states\\idle\\idle_", "states\\loot\\loot_"

T.test("a voice says its own pick, by the file and not by its place among the numbers", function()
	local w = world("stalker_1", { [IDLE .. "1"] = 5374, [IDLE .. "3"] = 11518, [IDLE .. "12"] = 3378, [IDLE .. "24"] = 9000 })
	w.idle = true
	T.eq(w.lines.say(w.npc), true)
	T.eq(table.concat(w.said, " "), IDLE .. "12")
	T.eq(next(w.known), nil)
end)

T.test("1.5.0: stalker_1 never says idle_24 (other words than in stalker_2)", function()
	local w = world("stalker_1", { [IDLE .. "24"] = 2642 })
	T.eq(w.lines.say(w.npc), false)
	T.eq(#w.said, 0)
end)

T.test("a recording of another length is another line: not said", function()
	local w = world("killer_3", { [IDLE .. "11"] = 1900, [LOOT .. "bad_1"] = 2600 })
	T.eq(w.lines.say(w.npc), true)
	T.eq(w.said[1], LOOT .. "bad_1")
	w = world("killer_3", { [IDLE .. "11"] = 1900 })
	T.eq(w.lines.say(w.npc), false)
end)

T.test("three recordings in a row, one after another; none after an enemy shows up, death or forget", function()
	local files = { [IDLE .. "24"] = 2642, [IDLE .. "28"] = 2703, [IDLE .. "29"] = 1321 }
	local function go(w, n) for _ = 1, n do w.now = w.now + 1000 w.lines.step(w.now) end end
	local w = world("stalker_2", files)
	w.lines.say(w.npc)
	go(w, 3)
	T.eq(#w.said, 1)
	go(w, 1)
	T.eq(#w.said, 2)
	go(w, 20)
	T.eq(table.concat(w.said, " "), IDLE .. "24 " .. IDLE .. "28 " .. IDLE .. "29")
	for _, stop in ipairs({ function(x) x.enemy = {} end, function(x) x.dead = true end, function(x) x.online[5] = nil end, function(x) x.lines.forget(5) end }) do
		w = world("stalker_2", files)
		w.lines.say(w.npc)
		stop(w)
		go(w, 20)
		T.eq(#w.said, 1)
	end
end)

T.test("unknown voice, no voice, or a count that differs from the engine's: silence", function()
	local w = world("isg_custom", { [IDLE .. "1"] = 900 })
	T.eq(w.lines.say(w.npc), false)
	w.npc.sound_prefix = function() return nil end
	T.eq(w.lines.say(w.npc), false)
	w = world("stalker_1", { [IDLE .. "12"] = 3378 })
	w.odd = true
	T.eq(w.lines.say(w.npc), false)
	T.eq(#w.said, 0)
	T.eq(next(w.known), nil)
end)

return T.run()
