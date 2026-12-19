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
	local w = { now = 1000, gsec = 0, objects = {}, cb = {}, next_id = 100, released = {}, hold = {}, particles = {}, warned = {} }
	w.settings = { burning = true, fire_radius = 2, burn_s = 60, ash_s = 120, merge_radius = 3, max_fires = 4, fire_shadow = true,
		fire_light_range = 3, fire_light_brightness = 1, debug = false }
	w.lights, w.known, w.online, w.open, w.kept, w.npcs = {}, {}, {}, {}, {}, {}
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
			BODY_TYPES = { { key = "stalker" }, { key = "dog", cls = { "dog_s" }, ash = "cdr_ash_dog" }, { key = "burer", cls = { "burer_s" } } },
		},
		cdr_bodies = {
			is_open = function(id) return w.open[id] or false end,
			is_tiny = function(b) return b:clsid() == 12 end,
			may_burn = function(b) return not w.kept[b:id()] end,
			each_known = function(f) for id in pairs(w.known) do f(id) end end,
			hold_burning = function(id) w.hold[id] = (w.hold[id] or 0) + 1 end,
		},
		game = { get_game_time = function() return setmetatable({ s = w.gsec }, CT) end },
		utils_data = {
			CTime_to_table = function(ct) return { s = ct.s } end,
			CTime_from_table = function(t) return setmetatable({ s = t.s }, CT) end,
		},
		level = { object_by_id = function(id) return w.online[id] end, vertex_id = function() return w.vid or 7 end, get_time_factor = function() return o.tf or 1 end,
			vertex_position = function() return vec(1, 0.5, 3) end,
			iterate_nearest = function(pos, r, f)
				for _, o in ipairs(w.npcs) do
					if (o.pos.x - pos.x) ^ 2 + (o.pos.y - pos.y) ^ 2 + (o.pos.z - pos.z) ^ 2 <= r * r and f(o) then break end
				end
			end },
		vector = vec,
		-- the static ground: w.ground(x, z) = its height, nil = nothing there (default: level with the AI map)
		ray_pick = function()
			local ray = {}
			function ray:set_position(p) self.p = p end
			function ray:set_direction() end
			function ray:set_flags(f) self.flags = f end
			function ray:set_range(d) self.range = d end
			function ray:query()
				local g = 0.5
				if w.ground then g = w.ground(self.p.x, self.p.z) end
				self.d = g and self.p.y - g
				return self.d ~= nil and self.d >= 0 and self.d <= self.range
			end
			function ray:get_distance() return self.d end
			return ray
		end,
		clsid = { script_stalker = 1, script_actor = 2, dog_s = 10, burer_s = 11 },
		time_global = function() return w.now end,
		alife_object = function(id) return w.objects[id] end,
		alife_create = function(sec, pos, lv) local se = new_se(sec) se.pos, se.lv = pos, lv return se end,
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

local function body(w, monster, x)
	local se = w.new_se(monster and "dog_weak" or "stl_test")
	local b = { stalker = not monster, monster = monster, dead = true }
	function b:id() return se.id end
	function b:alive() return not self.dead end
	function b:section() return se.sec end
	function b:position() return vec(x or 1, 2, 3) end
	w.online[se.id], w.known[se.id] = b, true
	function b:level_vertex_id() return 5 end
	function b:clsid() return b.cls or 10 end
	b.parts, b.set, b.sets = { { shader = "models\\model_pn", texture = "act\\some_jacket" } }, {}, 0
	function b:get_default_shaders() return self.parts end
	function b:set_shader(i, sh, tex) self.set[i] = { sh, tex } self.sets = self.sets + 1 end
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

T.test("a burning body is held against looters: at the start and every check while it burns, not after the ash", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b)
	T.eq(w.hold[id], 1)
	tick(w, 1)
	tick(w, 1)
	T.eq(w.hold[id], 3)
	tick(w, 60)
	T.eq(w.burn.get_fire(n).stage, 2)
	local after = w.hold[id]
	tick(w, 5)
	T.eq(w.hold[id], after)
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

T.test("ash pile by body type: own pile, human-like without one, tiny, karlik, stalkers one of three", function()
	local w = world()
	local function sec_of(cls, sec)
		local b = body(w, true)
		b.cls = cls
		if sec then b.section = function() return sec end end
		return w.burn.ash_section(b)
	end
	T.eq(sec_of(10), "cdr_ash_dog")
	T.eq(sec_of(11), "cdr_ash")
	T.eq(sec_of(99), "cdr_ash")
	T.eq(sec_of(12, "tushkano_normal"), "cdr_ash_tiny")
	T.eq(sec_of(12, "karlik_normal"), "cdr_ash")
	local got = {}
	for _ = 1, 200 do got[w.burn.ash_section(body(w))] = true end
	local n = 0
	for sec in pairs(got) do n = n + 1 T.ok(sec:find("^cdr_ash_st[123]$")) end
	T.eq(n, 3)
end)

T.test("ash pile spawned and released", function()
	local w = world()
	local b = body(w, true)
	local n = w.burn.start(b)
	tick(w, 60)
	local ash = w.burn.get_fire(n).ash
	T.ok(ash and w.objects[ash] and w.objects[ash].sec == "cdr_ash_dog")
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
	T.eq(m.cdr_burn.v, 2)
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

T.test("a drop: lit by the dragger, or not: switch off, roof, limit; near a fire it catches fire after 5 s", function()
	local w = world()
	local b = body(w)
	T.eq(w.burn.on_drop(b), true)
	T.eq(w.burn.on_drop(b, true), false)
	w.settings.burning = false
	T.eq(w.burn.on_drop(b), false)
	w.settings.burning, w.settings.max_fires = true, 1
	w.burn.start(b)
	T.eq(w.burn.on_drop(b), false)
	T.eq(w.burn.on_drop((body(w, nil, 20))), false, "limit")
	w.settings.max_fires = 4
	T.eq(w.burn.on_drop((body(w, nil, 20))), true)
	local near, near_id = body(w, nil, 3.5)
	w.known = {}
	T.eq(w.burn.on_drop(near), false)
	for _ = 1, 4 do tick(w, 1) end
	T.eq(w.burn.is_burning(near_id), false)
	tick(w, 1)
	T.eq(w.burn.is_burning(near_id), true)
end)

T.test("spreading: bodies already lying near, one after another; not the far one, not a protected one", function()
	local w = world()
	local _, a = body(w, nil, 3)
	local _, chain = body(w, nil, 5.5)
	local _, far = body(w, nil, 30)
	local _, kept = body(w, nil, 2)
	w.kept[kept] = true
	w.burn.start(body(w))
	for _ = 1, 5 do tick(w, 1) end
	T.eq(w.burn.is_burning(a), true)
	T.eq(w.burn.is_burning(chain), false)
	for _ = 1, 6 do tick(w, 1) end
	T.eq(w.burn.is_burning(chain), true)
	T.eq(w.burn.is_burning(far), false)
	T.eq(w.burn.is_burning(kept), false)
end)

T.test("limit: a near body waits for a free slot while a fire burns near it, and is forgotten when none does, unless the fire that ended freed the slot for it", function()
	local w = world()
	w.settings.max_fires = 2
	w.burn.start(body(w, nil, 40))
	tick(w, 30)
	local _, id = body(w, nil, 2)
	w.burn.start(body(w))
	for _ = 1, 20 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), false)
	for _ = 1, 10 do tick(w, 1) end -- the first fire is ash now
	T.eq(w.burn.is_burning(id), true)

	-- the fire beside the waiting body ends and frees its slot: the body is lit then (Expand 2026-12-19)
	w = world()
	w.settings.max_fires = 1
	_, id = body(w, nil, 2)
	w.burn.start(body(w))
	for _ = 1, 70 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), true)
end)

T.test("switched off: fires burn on, they do not spread", function()
	local w = world()
	local _, id = body(w, nil, 2)
	local n = w.burn.start(body(w))
	w.settings.burning = false
	for _ = 1, 10 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), false)
	T.eq(w.burn.get_fire(n).stage, 1)
end)

T.test("the player has the body open: it burns on, ash when the window closes, the whole ash time after that", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b)
	w.open[id] = true
	tick(w, 60)
	tick(w, 40)
	T.ok(w.objects[id] ~= nil)
	T.eq(w.burn.get_fire(n).stage, 1)
	w.open[id] = nil
	tick(w, 1)
	T.eq(w.objects[id], nil)
	tick(w, 119)
	T.ok(w.burn.get_fire(n) ~= nil)
	tick(w, 1)
	T.eq(w.burn.get_fire(n), nil)
end)

T.test("edge of a fire: its radius + margin, only while it burns", function()
	local w = world()
	w.burn.start(body(w))
	T.eq(w.burn.at_edge(vec(3.4, 2, 3), 0.5), true)
	T.eq(w.burn.at_edge(vec(3.6, 2, 3), 0.5), false)
	tick(w, 60)
	T.eq(w.burn.at_edge(vec(1, 2, 3), 0.5), false)
end)

T.test("charred skin: once, 10 s after the start; own skin, generic one, fur gone", function()
	local w = world()
	local b = body(w, true)
	b.parts = {
		{ shader = "models\\model_pn", texture = "act\\NormalBloodsucker" },
		{ shader = "models\\model_fur", texture = "act\\NormalBloodsuckerFur" },
		{ shader = "models\\selflight", texture = "act\\unknown" },
	}
	w.burn.start(b)
	tick(w, 9)
	T.eq(b.sets, 0)
	tick(w, 1)
	T.eq(b.set[1][1], "models\\model")
	T.eq(b.set[1][2], "cdr\\cdr_char_bloodsucker")
	T.eq(b.set[2][1], "models\\model_fur")
	T.eq(b.set[2][2], "cdr\\cdr_char_none")
	T.eq(b.set[3][2], "cdr\\cdr_char")
	tick(w, 1)
	T.eq(b.sets, 3)
end)

T.test("charred skin: game seconds; a model of fur parts only stays visible; no model is no error", function()
	local w = world({ tf = 6 })
	local b = body(w)
	b.parts = { { shader = "models\\model_fur", texture = "act\\x" } }
	local c = body(w, false, 50)
	c.parts = { error = true }
	w.burn.start(b)
	w.burn.start(c)
	tick(w, 59)
	T.eq(b.sets, 0)
	tick(w, 1)
	T.eq(b.set[1][2], "cdr\\cdr_char")
	T.eq(c.sets, 0)
end)

T.test("charred skin: put on again after the body was offline and after a load; not on a reused id", function()
	local w = world()
	local b, id = body(w)
	w.burn.start(b)
	tick(w, 10)
	T.eq(b.sets, 1)
	w.online[id] = nil
	tick(w, 1)
	w.online[id] = b
	tick(w, 1)
	T.eq(b.sets, 2)
	local m = {}
	w.cb.save_state(m)
	w.cb.load_state(m)
	w.cb.actor_on_first_update()
	tick(w, 1)
	T.eq(b.sets, 3)
	w.online[id] = nil
	tick(w, 1)
	local other = body(w)
	w.online[id] = other
	other.section = function() return "another" end
	tick(w, 1)
	T.eq(other.sets, 0)
end)

-- a living stalker: its position and the anomaly-avoidance flag
local function npc(w, x, flag)
	local se = w.new_se("stalker")
	local o = { stalker = true, pos = vec(x, 2, 3), flag = flag or false, sets = 0, dead = false }
	function o:id() return se.id end
	function o:clsid() return 1 end
	function o:alive() return not self.dead end
	function o:position() return self.pos end
	function o:get_enable_anomalies_pathfinding() return self.flag end
	function o:set_enable_anomalies_pathfinding(v) self.flag = v self.sets = self.sets + 1 end
	w.online[se.id], w.npcs[#w.npcs + 1] = o, o
	return o
end

-- v1.1.0 (run 20261218-235158): IsStalker also matches the actor, and the flag call on it made the engine log an error at every check
T.test("avoidance: the actor near a fire is not asked for the flag", function()
	local w = world()
	w.burn.start(body(w))
	local actor = { pos = vec(4, 2, 3) }
	function actor:clsid() return 2 end
	function actor:alive() return true end
	function actor:get_enable_anomalies_pathfinding() error("the actor has no such flag") end
	w.npcs[#w.npcs + 1] = actor
	tick(w, 1) -- no error: the check leaves the actor alone
end)

T.test("avoidance: stalkers near a fire get the engine flag, it goes back when they are 11 m from the edge; one already on is left alone", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1, radius 2
	local near, far, on, out = npc(w, 5), npc(w, 30), npc(w, 6, true), npc(w, 20)
	tick(w, 1)
	T.eq(near.flag, true)
	T.eq(far.flag, false)
	T.eq(on.flag, true)
	T.eq(on.sets, 0)
	T.eq(out.flag, false) -- 19 m from the fire: past the 8 m reach
	near.pos = vec(12, 2, 3) -- 11 m from the fire centre, 9 m from its edge: kept
	tick(w, 1)
	T.eq(near.flag, true)
	near.pos = vec(15, 2, 3) -- 12 m from the edge: given back
	tick(w, 1)
	T.eq(near.flag, false)
	T.eq(on.flag, true)
	T.eq(near.sets, 2)
end)

T.test("avoidance: the flag is given back when the fire becomes ash; a dead or gone stalker is forgotten", function()
	local w = world()
	w.burn.start(body(w))
	local a, b, c = npc(w, 4), npc(w, 3), npc(w, 2)
	tick(w, 1)
	T.eq(a.flag and b.flag and c.flag, true)
	b.dead = true
	w.online[c:id()] = nil
	tick(w, 60) -- burn time over: ash
	T.eq(a.flag, false)
	T.eq(b.flag, true) -- dead: left as it is
	T.eq(c.sets, 1)
end)

-- a ragdoll with parts of the given masses; forces are recorded
local function shell(b, masses)
	b.forces = {}
	local parts = {}
	for i, m in ipairs(masses) do
		parts[i - 1] = { get_mass = function() return m end, get_linear_vel = function(_, o) o:set(b.speed or vec()) end,
			apply_force = function(_, x, y, z) b.forces[#b.forces + 1] = { m = m, x = x, y = y, z = z } end }
	end
	function b:get_physics_shell()
		return { get_elements_number = function() return #masses end, get_element_by_order = function(_, i) return parts[i] end }
	end
end

T.test("throw: nearest burning fire within reach of the edge; none on another level", function()
	local w = world()
	local n = w.burn.start(body(w)) -- fire at x 1, radius 2
	local f, got = w.burn.fire_near(vec(10, 2, 3), 8)
	T.eq(got, n)
	T.eq(f.r, 2)
	T.eq(w.burn.fire_near(vec(10, 2, 3), 6), nil) -- 9 m from the centre, 7 from the edge
	tick(w, 60) -- ash
	T.eq(w.burn.fire_near(vec(2, 2, 3), 8), nil)
	local w2 = world({ actor_level = 2 })
	w2.burn.start(body(w2))
	T.eq(w2.burn.fire_near(vec(2, 2, 3), 8), nil)
end)

T.test("throw: one impulse per part, mass x speed / step, aimed at the fire; a body without physics is refused", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1
	local f = w.burn.fire_near(vec(4, 2, 3), 5)
	local b = body(w, nil, 4)
	function b:get_physics_shell() return nil end
	T.eq(w.burn.throw_body(b, f), false)
	shell(b, { 10, 30 })
	local ok, speed = w.burn.throw_body(b, f)
	T.eq(ok, true)
	T.ok(speed <= 11 + 1e-6)
	T.eq(#b.forces, 2)
	T.ok(b.forces[1].x < 0, "towards the fire")
	T.ok(b.forces[1].y > 0, "up")
	T.near(b.forces[2].x / b.forces[1].x, 3, 1e-6) -- 30 kg gets three times the force of 10 kg
	-- let go out of a swing: the speed it has already is not added to the speed asked
	local still = b.forces[1].x
	b.speed = vec(-2, 0, 0)
	w.burn.throw_body(b, f)
	T.near(b.forces[3].x, still + 2 * 10 / 0.01, 1e-6)
end)

T.test("throw: a thrown body catches fire from the fire without being lit by anyone; a far one is forgotten", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1
	local near, near_id = body(w, nil, 3)
	local far, far_id = body(w, nil, 20)
	w.known[near_id], w.known[far_id] = nil, nil -- the spreading scan must not find them
	w.burn.thrown(near)
	w.burn.thrown(far)
	for _ = 1, 4 do tick(w, 1) end
	T.eq(w.burn.is_burning(near_id), false)
	tick(w, 1)
	tick(w, 1)
	T.eq(w.burn.is_burning(near_id), true)
	T.eq(w.burn.is_burning(far_id), false)
end)

T.test("review 10-2: a thrown body is lit even when its fire turns to ash while it flies", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1, burns 60 s
	local near, near_id = body(w, nil, 3)
	w.known[near_id] = nil
	for _ = 1, 58 do tick(w, 1) end
	w.burn.thrown(near)
	for _ = 1, 8 do tick(w, 1) end
	T.eq(w.burn.is_burning(near_id), true)
end)

T.test("review 11-1: a body let go beside a fire, farther than the merge radius from its centre, still burns", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1, radius 2, merge radius 3
	local lost, id = body(w, nil, 4.2) -- 3.2 m from the centre, 1.2 m from the edge
	w.known[id] = nil
	w.burn.let_go(lost)
	for _ = 1, 4 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), false)
	for _ = 1, 3 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), true)
end)

T.test("review 11-1: a body let go with no fire near is not put on the waiting list", function()
	local w = world()
	w.burn.start(body(w))
	local far, id = body(w, nil, 20)
	w.known[id] = nil
	w.burn.let_go(far)
	for _ = 1, 8 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), false)
end)

T.test("review 11-2: a thrown body is lit by where it lands, not where it left the hands (fire already ash)", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1, burns 60 s
	local b, id = body(w, nil, 4.3) -- released 3.3 m from the centre
	w.known[id] = nil
	for _ = 1, 59 do tick(w, 1) end
	w.burn.thrown(b)
	function b:position() return vec(1.5, 2, 3) end -- it lands in the fire
	for _ = 1, 8 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), true)
end)

T.test("review 11-2: a thrown body that fell far from the fire stays unlit", function()
	local w = world()
	w.burn.start(body(w))
	local b, id = body(w, nil, 2)
	w.known[id] = nil
	w.burn.thrown(b)
	function b:position() return vec(30, 2, 3) end
	for _ = 1, 8 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), false)
end)

T.test("review 11-3: a small merge radius never excludes a body lying in the flames", function()
	local w = world()
	w.settings.merge_radius = 1
	w.burn.start(body(w)) -- fire at x 1, radius 2
	local b, id = body(w, nil, 2.8) -- 1.8 m from the centre: inside the flames
	w.known[id] = nil
	w.burn.thrown(b)
	for _ = 1, 8 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), true)
end)

T.test("review 11-4: a living stalker where the fire would burn blocks the spread; the actor, the dead and far ones do not", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1, radius 2: looks within 3 m
	local b, id = body(w, nil, 3)
	T.eq(w.burn.bystander(b), false)
	local actor = { pos = vec(2, 2, 3) }
	function actor:clsid() return 2 end
	function actor:alive() return true end
	w.npcs[#w.npcs + 1] = actor
	local dead, far = npc(w, 2), npc(w, 30)
	dead.dead = true
	T.eq(w.burn.bystander(b), false)
	local near = npc(w, 3.5)
	T.eq(w.burn.bystander(b), true)
	T.eq(w.burn.bystander(b, near:id()), false, "the dragger itself is skipped")
	-- the spread waits while he stands there, and lights the body when he has gone
	w.known[id] = nil
	w.burn.thrown(b)
	for _ = 1, 20 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), false)
	near.dead = true
	for _ = 1, 12 do tick(w, 1) end
	T.eq(w.burn.is_burning(id), true)
end)

-- the pile's own axes in the world, as the engine builds them from the angle (setXYZ -> setHPB, _matrix.h)
local function axes(a)
	local sh, ch, sp, cp, sb, cb = math.sin(a.y), math.cos(a.y), math.sin(a.x), math.cos(a.x), math.sin(a.z), math.cos(a.z)
	return vec(ch * cb - sp * sh * sb, -cp * sb, sp * ch * sb + sh * cb), vec(-cp * sh, sp, cp * ch)
end

T.test("ash pile lies along the ground: both axes follow a slope, level on flat ground", function()
	local w = world()
	local function pile()
		local f = w.burn.get_fire(w.burn.start((body(w))))
		for _ = 1, 2 do tick(w, 61) end
		return f, w.objects[f.ash] and w.objects[f.ash].angle
	end
	local _, a = pile()
	T.near(a.x, 0) T.near(a.z, 0) T.near(a.y, 0.3 + math.pi / 2)
	w = world()
	w.ground = function(x, z) return 0.5 + (x - 1) * 0.3 - (z - 3) * 0.2 end
	local f, t = pile()
	local i, k = axes(t)
	T.near(i.y, i.x * 0.3 - i.z * 0.2, 1e-6)
	T.near(k.y, k.x * 0.3 - k.z * 0.2, 1e-6)
	T.near(f.gy, 0.5, 1e-6)
end)

T.test("ash pile: a wall or a hole on one side does not tilt it, a steep slope tilts it 31 deg at most", function()
	local w = world()
	w.ground = function(x) if x > 1.2 then return 1.4 elseif x < 0.8 then return nil end return 0.5 end
	local f = w.burn.get_fire(w.burn.start((body(w))))
	T.near(f.pitch, 0) T.near(f.roll, 0)
	w = world()
	w.ground = function(x) return 0.5 + (x - 1) * 0.9 end
	f = w.burn.get_fire(w.burn.start((body(w))))
	T.ok(math.abs(f.pitch) <= 0.541 and math.abs(f.roll) <= 0.541)
	T.ok(math.max(math.abs(f.pitch), math.abs(f.roll)) > 0.4)
end)

T.test("review 6: the end of the fire does not release a living creature that got the body's id", function()
	local w = world()
	local b, id = body(w, true)
	w.burn.start(b)
	w.objects[id].alive = function() return true end -- the id was freed and given to a new stalker
	tick(w, 60)
	T.ok(w.objects[id] ~= nil)
end)

T.test("review 7: the ash pile gets the fire's own vertex, not one read with the coordinates on the player's level", function()
	local w = world()
	local b = body(w, true)
	local n = w.burn.start(b)
	local lv = w.burn.get_fire(n).lv
	w.vid = 99 -- what level.vertex_id would say now
	tick(w, 60)
	T.eq(w.objects[w.burn.get_fire(n).ash].lv, lv)
end)

return T.run()
