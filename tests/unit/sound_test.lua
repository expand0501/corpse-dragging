-- Offline tests for cdr_sound: the scrape of a dragged body, the thud of a thrown one, delayed sounds, the MCM switch
-- (tools\lua-test.ps1 -Mod corpse-dragging).
local T = require("harness")

local V = {}
V.__index = V
function V:set(x, y, z) self.x, self.y, self.z = x, y, z return self end
local function vec(x, y, z) return setmetatable({ x = x or 0, y = y or 0, z = z or 0 }, V) end

local function world(o)
	o = o or {}
	local w = { now = 1000, cb = {}, warned = 0, loud = {}, settings = { sounds = true, sound_volume = 0.5 }, vy = 0 }
	local body = { pos = vec() }
	w.body, w.online = body, body
	function body:id() return 5 end
	function body:section() return self.sec or "stalker" end
	function body:position() return vec(self.pos.x, self.pos.y, self.pos.z) end
	function body:get_physics_shell()
		return { get_elements_number = function() return 1 end, get_element_by_order = function() return { get_linear_vel = function(_, v) v:set(0, w.vy, 0) end } end }
	end
	w.sound = T.load_script("cdr_sound", {
		vector = vec, time_global = function() return w.now end,
		level = { object_by_id = function() return w.online end },
		getFS = function() return { exist = function() return not o.no_file and {} or nil end } end,
		cdr_settings = { get = function() return w.settings end, log = function() end, warn = function() w.warned = w.warned + 1 end },
		sound_object = setmetatable({ s3d = 0, looped = 1 }, { __call = function(_, name)
			local s = { name = name }
			function s:play_at_pos(_, p, delay, flags) self.on, self.pos, self.delay, self.flags, self.plays = true, p, delay, flags, (self.plays or 0) + 1 end
			function s:play_no_feedback(_, _, _, p, vol) w.loud[#w.loud + 1] = { name = name, vol = vol, at = w.now } end
			function s:set_position(p) self.pos = p end
			function s:stop() self.on = false end
			function s:playing() return self.on == true end
			function s:stop_deffered() self.on = false end
			if name:find("drag") then w.scrape = s end
			return s
		end }),
		RegisterScriptCallback = function(n, f) w.cb[n] = f end,
		UnregisterScriptCallback = function(n) w.cb[n] = nil end,
	})
	w.sound.on_game_start()
	function w.pull(speed, ms) -- frames of 10 ms
		for _ = 1, ms / 10 do
			w.now = w.now + 10
			body.pos.x = body.pos.x + speed * 0.01
			w.sound.drag(5, w.now)
		end
	end
	return w
end

T.test("scrape: loops while the body moves, louder when faster, rests with it, ends with the drag", function()
	local w = world()
	w.pull(0, 1000)
	T.ok(not (w.scrape and w.scrape.on))
	w.pull(0.5, 1500)
	T.eq(w.scrape.on, true)
	T.eq(w.scrape.flags, 1)
	T.near(w.scrape.volume, 0.5 * 0.4, 0.01)
	T.near(w.scrape.pos.x, w.body.pos.x, 0.06)
	w.pull(2, 1500)
	T.near(w.scrape.volume, 0.5, 1e-6) -- never above the setting
	w.pull(0, 1500)
	T.eq(w.scrape.on, false)
	w.pull(1, 1000)
	T.eq(w.scrape.on, true)
	T.eq(w.scrape.plays, 2)
	w.settings.sounds = false -- MCM Apply during a drag
	w.pull(1, 200)
	T.eq(w.scrape.on, false)
	w.settings.sounds = true
	w.pull(1, 200)
	w.sound.drag_end(5)
	T.eq(w.scrape.on, false)
	w.sound.drag_end(5)
end)

T.test("scrape: ends on a level change; a missing file warns once and stays silent", function()
	local w = world()
	w.pull(1, 1000)
	w.cb.actor_on_net_destroy()
	T.eq(w.scrape.on, false)
	w = world({ no_file = true })
	w.pull(1, 2000)
	T.eq(w.scrape, nil)
	T.eq(w.warned, 1)
end)

local function fly(w, vys)
	for i = 1, #vys do
		w.now, w.vy = w.now + 16, vys[i]
		if w.cb.actor_on_update then w.cb.actor_on_update() end
	end
end

T.test("thud: when the fall is braked, once, quieter for a light body; then nothing runs per frame", function()
	local w = world()
	w.sound.fall(w.body, 80)
	fly(w, { 0, 4, 2, 0, -1, -0.4, -3, -5, -4.5 })
	T.eq(#w.loud, 0)
	fly(w, { -1, 0.3, 0, 0 })
	T.eq(#w.loud, 1)
	T.eq(w.loud[1].name, "cdr\\cdr_fall_1")
	T.near(w.loud[1].vol, 0.5, 1e-6)
	T.eq(w.cb.actor_on_update, nil)
	w.sound.fall(w.body, 20)
	fly(w, { 4, -5, 0 })
	T.near(w.loud[2].vol, 0.25, 1e-6)
end)

T.test("thud: a body that is gone, replaced or never lands ends the check without a sound", function()
	for _, how in ipairs({ "gone", "other", "never" }) do
		local w = world()
		w.sound.fall(w.body, 80)
		fly(w, { 4, -5 })
		if how == "gone" then w.online = nil elseif how == "other" then w.body.sec = "dog" else w.now = w.now + 3000 end
		fly(w, { -6 })
		T.eq(#w.loud, 0)
		T.eq(w.cb.actor_on_update, nil)
	end
end)

T.test("begin: delay, volume, one object each; switched off: nothing anywhere", function()
	local w = world()
	local a, b = w.sound.begin(nil, "strike", vec(1, 2, 3), 0.6), w.sound.begin(nil, "strike", vec(), 0.6)
	T.eq(a.delay, 0.6)
	T.eq(a.volume, 0.5)
	T.eq(a.pos.y, 2)
	T.ok(a ~= b)
	w.settings.sounds = false
	T.eq(w.sound.begin(nil, "strike", vec()), nil)
	w.sound.play(nil, "catch", vec())
	w.sound.fall(w.body, 80)
	T.eq(#w.loud, 0)
	T.eq(w.cb.actor_on_update, nil)
end)

return T.run()
