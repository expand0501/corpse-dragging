-- Offline tests for cdr_burn (1.1.0 draft, MVP step 1): fire start, stages in game time, release, save and load
-- (tools\lua-test.ps1 -Mod corpse-dragging). Fake alife: ids, sections, a game clock in seconds.
local T = require("harness")

local V = {}
V.__index = V
function V:getH() return self.h or 0 end
function V:set(x, y, z) if type(x) == "table" then x, y, z = x.x, x.y, x.z end self.x, self.y, self.z = x, y, z return self end
local function vec(x, y, z) return setmetatable({ x = x or 0, y = y or 0, z = z or 0 }, V) end

local function world(o)
	o = o or {}
	local w = { now = 1000, gsec = 0, objects = {}, cb = {}, next_id = 100, released = {}, particles = {}, warned = {} }
	w.settings = { burning = true, fire_radius = 2, burn_s = 60, ash_s = 120, fire_shadow = true,
		fire_light_range = 3, fire_light_brightness = 1, debug = false }
	w.lights = {}
	w.actor_level = o.actor_level or 1
	local function new_se(sec)
		local id = w.next_id
		w.next_id = id + 1
		local se = { id = id, sec = sec, section_name = function(self) return self.sec end }
		w.objects[id] = se
		return se
	end
	w.new_se = new_se
	local CT = {}
	CT.__index = CT
	function CT:diffSec(other) return self.s - other.s end
	local s = {
		cdr_settings = {
			get = function() return w.settings end,
			log = function() end,
			warn = function(fmt, ...) w.warned[#w.warned + 1] = string.format(fmt, ...) end,
			bone_id = function() return nil end,
		},
		ini_sys = { section_exist = function(_, sec) return o.ash and sec == "cdr_ash" end },
		game = { get_game_time = function() return setmetatable({ s = w.gsec }, CT) end },
		utils_data = {
			CTime_to_table = function(ct) return { s = ct.s } end,
			CTime_from_table = function(t) return setmetatable({ s = t.s }, CT) end,
		},
		level = { vertex_id = function() return 7 end, get_time_factor = function() return o.tf or 1 end,
			vertex_position = function() return vec(1, 0.5, 3) end },
		vector = vec,
		time_global = function() return w.now end,
		alife_object = function(id) return w.objects[id] end,
		alife_create = function(sec, pos) local se = new_se(sec) se.pos = pos return se end,
		alife_release = function(se) w.objects[se.id] = nil w.released[#w.released + 1] = se.sec return true end,
		alife = function() return { release = function() end } end,
		utils_stpk = {
			get_anom_zone_data = function(se) return { shapes = { {}, {} }, se = se } end,
			set_anom_zone_data = function(data, se) se.shapes = data.shapes end,
		},
		particles_object = function(name)
			local p = { name = name, on = false }
			function p:play_at_pos() self.on = true end
			function p:playing() return self.on end
			function p:stop() self.on = false end
			w.particles[#w.particles + 1] = p
			return p
		end,
		script_light = function()
			local lt = { enabled = false }
			function lt:set_position(p) self.pos = p end
			function lt:update() end
			w.lights[#w.lights + 1] = lt
			return lt
		end,
		-- game vertex 9 (bodies) is on level 1; the actor stands on w.actor_level
		db = { actor = { game_vertex_id = function() return w.actor_level == 1 and 9 or 20 end } },
		game_graph = function()
			return {
				valid_vertex_id = function() return true end,
				vertex = function(_, gv) return { level_id = function() return gv == 9 and 1 or 2 end } end,
			}
		end,
		IsStalker = function(b) return b.stalker end,
		IsMonster = function(b) return b.monster end,
		RegisterScriptCallback = function(name, f) w.cb[name] = f end,
		UnregisterScriptCallback = function(name, f) if w.cb[name] == f then w.cb[name] = nil end end,
	}
	w.burn = T.load_script("cdr_burn", s)
	w.burn.on_game_start()
	return w
end

local function body(w, monster)
	local se = w.new_se(monster and "dog_weak" or "stl_test")
	local b = { stalker = not monster, monster = monster, dead = true }
	function b:id() return se.id end
	function b:alive() return not self.dead end
	function b:section() return se.sec end
	function b:position() return vec(1, 2, 3) end
	function b:level_vertex_id() return 5 end
	function b:game_vertex_id() return 9 end
	function b:direction() local d = vec(0, 0, 1) d.h = 0.3 return d end
	return b, se.id
end

-- one tick of the 1 s check, gsec game seconds later
local function tick(w, gsec)
	w.gsec = w.gsec + gsec
	w.now = w.now + 1000
	local f = w.cb.actor_on_update
	if f then f() end
end

T.test("a fire starts on a dead body: zone with the MCM radius, smoke plays, the check runs", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b)
	T.eq(n, 1)
	local f, smoke = w.burn.get_fire(n)
	T.eq(f.zone_sec, "cdr_fire")
	T.eq(#w.objects[f.zone].shapes, 1)
	T.eq(w.objects[f.zone].shapes[1].radius, 2)
	T.eq(smoke, true)
	T.eq(w.burn.is_burning(id), true)
	T.ok(w.cb.actor_on_update ~= nil)
end)

T.test("no fire: switch off, living body, second start on the same body", function()
	local w = world()
	local b = body(w)
	w.settings.burning = false
	T.eq(w.burn.start(b), nil)
	w.settings.burning = true
	b.dead = false
	T.eq(w.burn.start(b), nil)
	b.dead = true
	T.eq(w.burn.start(b), 1)
	T.eq(w.burn.start(b), nil)
end)

T.test("stages: burns until burn time, then body and zone are released; ash time later the fire record ends", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b)
	local zone = w.burn.get_fire(n).zone
	tick(w, 59)
	T.ok(w.objects[id] ~= nil and w.objects[zone] ~= nil)
	tick(w, 1)
	T.eq(w.objects[id], nil)
	T.eq(w.objects[zone], nil)
	T.eq(w.burn.is_burning(id), false)
	T.eq(w.particles[1].on, false)
	T.eq(w.burn.get_fire(n).stage, 2)
	tick(w, 119)
	T.ok(w.burn.get_fire(n) ~= nil)
	tick(w, 1)
	T.eq(w.burn.get_fire(n), nil)
	T.eq(w.cb.actor_on_update, nil) -- nothing left: the check is unregistered
end)

T.test("times scale with the time factor (game seconds)", function()
	local w = world({ tf = 10 })
	local b, id = body(w)
	w.burn.start(b)
	tick(w, 599)
	T.ok(w.objects[id] ~= nil)
	tick(w, 1)
	T.eq(w.objects[id], nil)
end)

T.test("ash pile spawned and released when its section exists", function()
	local w = world({ ash = true })
	local b = body(w)
	local n = w.burn.start(b)
	tick(w, 60)
	local ash = w.burn.get_fire(n).ash
	T.ok(ash and w.objects[ash] and w.objects[ash].sec == "cdr_ash")
	-- on the AI-map ground under the body, long axis along the body (direction heading 0.3 + pi/2)
	T.eq(w.objects[ash].pos.y, 0.5)
	T.ok(math.abs(w.objects[ash].angle.y - (0.3 + math.pi / 2)) < 1e-9)
	tick(w, 120)
	T.eq(w.objects[ash], nil)
end)

T.test("zone removed by someone else: the body goes to ash at once", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b)
	w.objects[w.burn.get_fire(n).zone] = nil
	tick(w, 1)
	T.eq(w.objects[id], nil)
	T.eq(w.burn.get_fire(n).stage, 2)
end)

T.test("an id reused by another object is never released", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b)
	w.objects[id] = { id = id, sec = "other", section_name = function(self) return self.sec end }
	tick(w, 60)
	T.ok(w.objects[id] ~= nil)
	T.eq(w.burn.get_fire(n).stage, 2)
end)

T.test("save and load: fires come back, timers go on, a bad or old record is dropped", function()
	local w = world()
	local b, id = body(w)
	w.burn.start(b)
	tick(w, 30)
	local m = {}
	w.cb.save_state(m)
	T.eq(m.cdr_burn.v, 1)
	-- a new session: module state reset, the same world objects
	local w2 = world()
	w2.objects, w2.next_id, w2.gsec = w.objects, w.next_id, w.gsec
	w2.cb.load_state(m)
	T.eq(m.cdr_burn, nil)
	T.eq(w2.burn.is_burning(id), true)
	w2.cb.actor_on_first_update()
	tick(w2, 29)
	T.ok(w2.objects[id] ~= nil)
	tick(w2, 1)
	T.eq(w2.objects[id], nil)
	-- the next fire gets a new number
	local b2 = body(w2)
	T.eq(w2.burn.start(b2), 2)

	local w3 = world()
	w3.cb.load_state({ cdr_burn = { v = 99, fires = { { t0 = { s = 0 }, x = 0, y = 0, z = 0 } } } })
	w3.cb.actor_on_first_update()
	T.eq(w3.burn.get_fire(1), nil)
	T.eq(w3.cb.actor_on_update, nil)
	local m3 = {}
	w3.cb.save_state(m3)
	T.eq(m3.cdr_burn, nil)
end)

T.test("light: made with the MCM size, brightness and shadows; MCM Apply changes it; off at the ash stage", function()
	local w = world()
	local n = w.burn.start(body(w))
	T.eq(#w.lights, 1)
	local lt = w.lights[1]
	T.eq(lt.enabled, true)
	T.eq(lt.range, 3)
	T.eq(lt.shadow, true)
	T.eq(lt.lanim, "koster_00")
	T.ok(math.abs(lt.lanim_brightness - 1 / 255) < 1e-9)
	T.eq(lt.pos.y, 2.5)
	w.settings.fire_light_range, w.settings.fire_light_brightness, w.settings.fire_shadow = 5, 0.5, false
	w.burn.apply_settings()
	T.eq(lt.range, 5)
	T.eq(lt.shadow, false)
	T.ok(math.abs(lt.lanim_brightness - 0.5 / 255) < 1e-9)
	tick(w, 61)
	T.eq(w.burn.get_fire(n).stage, 2)
	T.eq(lt.enabled, false)
	T.eq(#w.lights, 1)
end)

T.test("a fire on another level: timers run, no smoke and no light at its coordinates here", function()
	local w = world({ actor_level = 2 })
	local n = w.burn.start(body(w))
	local _, smoke = w.burn.get_fire(n)
	T.eq(smoke, false)
	T.eq(#w.lights, 0)
	tick(w, 61)
	T.eq(w.burn.get_fire(n).stage, 2)
end)

return T.run()
