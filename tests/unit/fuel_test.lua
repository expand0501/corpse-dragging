-- Offline tests for cdr_fuel: the can in the hand and the stream follow the pour motion's times
-- (tools\\lua-test.ps1 -Mod corpse-dragging).
local T = require("harness")

local V = {}
V.__index = V
function V:set(x, y, z) self.x, self.y, self.z = x, y, z return self end
local function vec(x, y, z) return setmetatable({ x = x or 0, y = y or 0, z = z or 0 }, V) end

local function world(no_file)
	local w = { now = 1000, cb = {}, streams = 0, warned = 0 }
	local npc = { live = true }
	w.npc = npc
	function npc:id() return 1 end
	function npc:alive() return self.live end
	function npc:add_attachment() -- the can lies level, pointing along x, scaled 0.75
		self.att = {
			set_parent_bone = function(_, b) w.bone = b end, set_scale = function(_, v) w.scale = v end, set_position = function() end, set_rotation = function() end,
			get_transform = function() return { c = vec(10, 1, 0), i = vec(0, 0, 0.75), j = vec(0.75, 0, 0), k = vec(0, 0.75, 0) } end,
		}
		return self.att
	end
	function npc:get_attachment() return self.att end
	function npc:remove_attachment() self.att = nil end
	w.online = npc
	w.fuel = T.load_script("cdr_fuel", {
		vector = vec, time_global = function() return w.now end,
		level = { object_by_id = function() return w.online end },
		getFS = function() return { exist = function() return not no_file and {} or nil end } end,
		cdr_burn = { fire_point = function() return w.target end },
		cdr_settings = { bone_id = function() return 7 end, log = function() end, warn = function() w.warned = w.warned + 1 end },
		cdr_sound = { begin = function(_, kind) w.snd = { kind = kind, stop = function(s) s.cut = true end } return w.snd end },
		particles_object = function()
			w.streams = w.streams + 1
			return {
				play_at_pos = function() w.flows = true end, stop_deffered = function() w.flows = false end,
				move_to = function(_, p, v) w.p, w.v = vec(p.x, p.y, p.z), vec(v.x, v.y, v.z) end,
			}
		end,
		RegisterScriptCallback = function(n, f) w.cb[n] = f end,
		UnregisterScriptCallback = function(n) w.cb[n] = nil end,
	})
	w.fuel.on_game_start()
	function w.at(ms) w.now = 1000 + ms if w.cb.actor_on_update then w.cb.actor_on_update() end end
	return w
end

local function near(a, b) T.ok(math.abs(a - b) < 0.001, a .. " is not " .. b) end

T.test("can and stream come and go with the motion; nothing runs per frame after it", function()
	local w = world()
	w.fuel.start(w.npc)
	w.at(400)
	T.eq(w.npc.att, nil)
	w.at(470)
	T.ok(w.npc.att)
	T.eq(w.bone, 7)
	T.eq(w.streams, 0)
	w.at(1010)
	w.at(1030)
	T.eq(w.streams, 1)
	T.eq(w.flows, true)
	near(w.p.x, 10.4125) near(w.p.y, 0.88) near(w.p.z, 0.03) near(w.v.x, 0.9) near(w.v.z, 0)
	T.eq(w.snd.kind, "fuel")
	w.at(3810)
	T.eq(w.flows, false)
	T.ok(w.npc.att)
	w.at(4140)
	T.ok(w.npc.att) -- the put-away motion goes on
	T.eq(w.scale, 0.75)
	w.at(5183)
	T.ok(w.scale < 0.75 and w.scale > 0.05) -- shrinking behind the hip
	w.at(5340)
	T.eq(w.npc.att, nil)
	T.eq(w.cb.actor_on_update, nil)
end)

T.test("with a body the stream is aimed at it: level, speed from the fall time, limits", function()
	local fall = math.sqrt(2 * 0.88 / 9.8) -- spout at y 0.88, body point on the ground
	for _, c in ipairs({ { 0.6, 0.6 / fall }, { 2.0, 4.0 }, { 0.06, 0.2 } }) do
		local w = world()
		w.target = vec(10.4125, 0, 0.03 + c[1]) -- beside the can's own axis (x): the stream turns to z
		w.fuel.start(w.npc, 55)
		w.at(500)
		w.at(1010)
		near(w.v.x, 0) near(w.v.y, 0) near(w.v.z, c[2])
	end
	local w = world()
	w.target = vec(10.4125, 0, 0.03) -- right above the spout: the can's own direction
	w.fuel.start(w.npc, 55)
	w.at(500)
	w.at(1010)
	near(w.v.x, 0.9)
end)

T.test("interrupted, dead or gone while pouring: can and stream removed", function()
	for _, how in ipairs({ "stop", "dead", "gone" }) do
		local w = world()
		w.fuel.start(w.npc)
		w.at(500)
		w.at(1500)
		T.eq(w.flows, true)
		if how == "stop" then w.fuel.stop(1) elseif how == "dead" then w.npc.live = false w.at(1520) else w.online = nil w.at(1520) end
		T.eq(w.flows, false)
		if how ~= "gone" then T.eq(w.npc.att, nil) end
		T.eq(w.cb.actor_on_update, nil)
	end
end)

T.test("no particle file: the can without a stream, one warning", function()
	local w = world(true)
	w.fuel.start(w.npc)
	w.at(500)
	w.at(1500)
	T.ok(w.npc.att)
	T.eq(w.streams, 0)
	T.eq(w.warned, 1)
end)

T.test("the pouring sound: cut when interrupted, runs out by itself otherwise; none before the stream", function()
	local w = world()
	w.fuel.start(w.npc)
	w.at(900)
	T.eq(w.snd, nil)
	w.at(1010) w.at(2000)
	w.fuel.stop(1)
	T.eq(w.snd.cut, true)
	w = world()
	w.fuel.start(w.npc)
	w.at(470) w.at(1010) w.at(3810) w.at(5340)
	T.eq(w.snd.kind, "fuel")
	T.eq(w.snd.cut, nil)
end)

return T.run()
