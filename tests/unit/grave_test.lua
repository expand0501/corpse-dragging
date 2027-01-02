-- Offline tests for the grave's window (cdr_grave): what is read off the body, which lines the epitaph takes, the tip on the cross
-- (tools\lua-test.ps1 -Mod corpse-dragging).
local T = require("harness")

local function load()
	local w = { obj = {}, cb = {} }
	w.obj.section = function() return w.section or "cdr_grave_cross" end
	w.obj.set_tip_text = function(_, s) w.tip = s end
	w.obj.set_callback = function(_, _, f) w.use = f end
	local s = {
		ranks = { get_obj_rank_name = function() return "veteran" end },
		utils_data = { CTime_to_table = function(t) return t end },
		level = { object_by_id = function(id) return id == 7 and w.obj or nil end },
		callback = { use_object = 1 },
		game = { get_game_time = function() return { D = 9 } end },
		RegisterScriptCallback = function(name, f) w.cb[name] = f end,
	}
	return T.load_script("cdr_grave", s), w
end

T.test("time of death: noted at the death and kept over a save, else the engine's, else the burial", function()
	local m, w = load()
	m.on_game_start()
	local function body(engine) return { id = function() return 4 end, character_name = function() return "V" end,
		character_community = function() return "dolg" end, game_death_time = engine } end
	local info = m.describe(body())
	T.eq(info.died.D, 9)
	T.eq(info.buried, true)
	w.cb.npc_on_death_callback({ id = function() return 4 end })
	local saved = {}
	w.cb.save_state(saved)
	w.cb.load_state(saved)
	info = m.describe(body(function() return { Y = 2012, D = 3 } end))
	T.eq(info.died.D, 9)
	T.eq(info.buried, nil)
	w.cb.server_entity_on_unregister({ id = 4 })
	info = m.describe(body(function() return { Y = 1, D = 1 } end)) -- spawned dead
	T.eq(info.buried, true)
	w.cb.save_state(saved)
	T.eq(saved.cdr_grave, nil)
end)

T.test("the facts come from the body", function()
	local m = load()
	local info = m.describe({ id = function() return 1 end, character_name = function() return "Vasya" end, character_community = function() return "dolg" end,
		game_death_time = function() return { Y = 2012, D = 3 } end })
	T.eq(info.name, "Vasya")
	T.eq(info.comm, "dolg")
	T.eq(info.rank, "veteran")
	T.eq(info.died.D, 3)
end)

T.test("every faction, rank and body id has its three lines in both languages", function()
	local m = load()
	local have = {}
	for _, lang in ipairs({ "eng", "rus" }) do
		local f = assert(io.open(os.getenv("LUA_TEST_SRC") .. "/../configs/text/" .. lang .. "/st_cdr_grave.xml", "rb"))
		have[lang] = f:read("*a")
		f:close()
	end
	for _, comm in ipairs({ "stalker", "bandit", "dolg", "freedom", "csky", "ecolog", "killer", "army", "monolith", "renegade", "greh", "isg" }) do
		for _, rank in ipairs({ "novice", "trainee", "experienced", "professional", "veteran", "expert", "master", "legend" }) do
			for id = 0, 71 do
				local lines = m.epitaph({ comm = comm, rank = rank }, id)
				T.eq(#lines, 3)
				for _, key in ipairs(lines) do
					for lang, xml in pairs(have) do assert(xml:find('id="' .. key .. '"', 1, true), lang .. " lacks " .. key) end
				end
			end
		end
	end
	T.eq(#m.epitaph({ comm = "zombied", rank = "?" }, 5), 1)
end)

T.test("the cross gets the tip and the callback, loses them when switched off, and another object is left alone", function()
	local m, w = load()
	m.wire({ cross = 7, info = {} }, true)
	T.eq(w.tip, "st_cdr_grave_use")
	assert(w.use)
	m.wire({ cross = 7, info = {} }, false)
	T.eq(w.tip, "")
	T.eq(w.use, nil)
	m.wire({ cross = 7 }, true) -- a grave dug before this version
	T.eq(w.tip, "")
	w.tip, w.section = nil, "wpn_ak74"
	m.wire({ cross = 7, info = {} }, true)
	T.eq(w.tip, nil)
end)

return T.run()
