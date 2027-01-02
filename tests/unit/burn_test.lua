-- Offline tests for cdr_burn (1.1.0 draft, MVP step 1): fire start, stages in game time, release, save and load
-- (tools\lua-test.ps1 -Mod corpse-dragging). Fake alife: ids, sections, a game clock in seconds.
local T = require("harness")

local V = {}
V.__index = V
function V:getH() return self.h or 0 end
function V:sub(o) self.x, self.y, self.z = self.x - o.x, self.y - o.y, self.z - o.z return self end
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
			bone_id = function(b, name) return b.bones and b.bones[name] and 1 or nil end,
			body_type = function(b) return ({ [10] = { ash = "cdr_ash_dog" }, [11] = {}, [13] = { ash = "cdr_ash_hoof" } })[b:clsid()] end,
		},
		cdr_sound = { play = function(_, kind, p) w.played = w.played or {} w.played[#w.played + 1] = kind w.play_at = p end, fall = function(b, m) w.fell = m end },
		cdr_bodies = {
			is_open = function(id) w.open_calls = (w.open_calls or 0) + 1 return w.open[id] or false end,
			search_pending = function(id) return w.search and w.search[id] or false end,
			is_tiny = function(b) return b:clsid() == 12 end,
			may_burn = function(b) return not w.kept[b:id()] end,
			each_known = function(f) for id in pairs(w.known) do f(id) end end,
			hold_burning = function(id) w.hold[id] = (w.hold[id] or 0) + 1 end,
		},
		cdr_warm = { warming = function(id) return w.warming and w.warming[id] or false end, edge = function() return 0.1 end },
		cdr_bury = { is_spared = function(b, comm) return w.spared ~= nil and w.spared(b, comm) or false end },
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
		shader_bus = o.bus or false,
		quark_lua = o.quark or false,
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
		clsid = { script_stalker = 1, script_actor = 2, dog_s = 10, burer_s = 11, boar_s = 13 },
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
			function p:play_at_pos(at) self.on, self.at, self.ends, self.plays = true, at, nil, (self.plays or 0) + 1 end
			function p:move_to(at) self.at, self.moves = at, (self.moves or 0) + 1 end
			function p:set_direction(d) self.up, self.dir = d.y, d end
			function p:playing()
				if self.ends and w.now >= self.ends then self.on, self.ends = false, nil end
				return self.on
			end
			function p:stop()
				if self.on and not self.ends then self.cut = (self.cut or 0) + 1 end
				self.on, self.ends = false, nil
			end
			function p:stop_deffered() self.ends = w.now + (w.burn_out or 1500) end -- its last particles burn out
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
		db = { actor = { game_vertex_id = function() return w.actor_level == 1 and 9 or 20 end, position = function() return w.actor_pos or vec(500, 2, 3) end } },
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
	b.x = x or 1
	function b:position() return vec(b.x, b.y or 2, 3) end
	-- b.bones: bone name -> offset along x from the body
	function b:bone_position(name) return vec(b.x + (b.bones and b.bones[name] or 0), b.y or 2, 3) end
	w.online[se.id], w.known[se.id] = b, true
	function b:level_vertex_id() return 5 end
	function b:clsid() return b.cls or 10 end
	b.hidden = {} -- bones that are not visible
	function b:bone_visible(bone) return not self.hidden[bone] end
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
	T.eq(table.concat(w.played), "catch")
	T.eq(w.play_at.x, f.x)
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

T.test("the player's fire (Gasoline Trails): burns with the NPCs' burning off, not with the mod off", function()
	local w = world()
	local b = body(w)
	w.settings.burning, w.settings.enabled = false, false
	T.eq(w.burn.start(b, nil, true), nil)
	w.settings.enabled = true
	T.eq(w.burn.start(b), nil)
	T.eq(w.burn.start(b, nil, true), 1)
end)

T.test("the place of a body without bip01 bones (burer, chimera, big pseudogiant) is read from the bones it has", function()
	local w = world()
	local b = body(w, true)
	b.bones = { spine = 0.3, hip = 0.1 }
	T.eq(w.burn.fire_point(b).x, 1.3)
	b.bones = { hip = 0.1 }
	T.eq(w.burn.fire_point(b).x, 1.1)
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

T.test("time left: real seconds until the fire turns to ash, 0 without a fire here", function()
	local w = world({ tf = 10 })
	local b, id = body(w)
	T.eq(w.burn.time_left(id), 0)
	w.burn.start(b)
	T.eq(w.burn.time_left(id), 60)
	w.gsec = w.gsec + 200
	T.eq(w.burn.time_left(id), 40)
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

T.test("review 14-1: the window is asked about on every check of a burning body, not only when its time is over", function()
	local w = world()
	w.burn.start(body(w))
	w.open_calls = 0
	for _ = 1, 3 do tick(w, 1) end
	T.ok(w.open_calls >= 3, "asked every check")
end)

T.test("review 14-2: a body beside the player is not lit; lit after he is gone; a body carried out of reach is not lit", function()
	local w = world()
	local _, a = body(w, nil, 3)
	w.actor_pos = vec(3.5, 2, 3)
	w.burn.start(body(w))
	for _ = 1, 12 do tick(w, 1) end
	T.eq(w.burn.is_burning(a), false, "the player stands beside it")
	w.actor_pos = vec(500, 2, 3)
	for _ = 1, 6 do tick(w, 1) end
	T.eq(w.burn.is_burning(a), true, "the player is gone")
	local w2 = world()
	local b2, c = body(w2, nil, 3)
	w2.actor_pos = vec(3.5, 2, 3)
	w2.burn.start(body(w2))
	for _ = 1, 5 do tick(w2, 1) end
	b2.position = function() return vec(60, 2, 3) end -- carried out of the fire's reach
	for _ = 1, 12 do tick(w2, 1) end
	T.eq(w2.burn.is_burning(c), false, "carried away")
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

T.test("charred skin: one skin for the whole fire (Expand 2026-12-25: no red cracks); put on again when the body comes online later", function()
	local w = world()
	w.settings.burn_s = 40
	local b, id = body(w)
	w.burn.start(b)
	tick(w, 19)
	T.eq(b.set[1][2], "cdr\\cdr_char")
	tick(w, 2)
	T.eq(b.set[1][2], "cdr\\cdr_char")
	T.eq(b.sets, 1)
	w.online[id] = nil
	tick(w, 1)
	w.online[id] = b
	tick(w, 1)
	T.eq(b.sets, 2)
	T.eq(b.set[1][2], "cdr\\cdr_char")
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

-- a living stalker: its position and the zones it may not enter (o.zones: name -> true, o.sets: changes made to it)
local function npc(w, x)
	local se = w.new_se("stalker")
	local o = { stalker = true, pos = vec(x, 2, 3), zones = {}, sets = 0, dead = false }
	function o:id() return se.id end
	function o:clsid() return 1 end
	function o:alive() return not self.dead end
	function o:position() return self.pos end
	function o:in_restrictions()
		local t = {}
		for name in pairs(self.zones) do t[#t + 1] = name end
		return table.concat(t, ",")
	end
	function o:add_restrictions(out, name) T.eq(out, "") self.zones[name] = true self.sets = self.sets + 1 end
	function o:remove_restrictions(out, name) T.eq(out, "") self.zones[name] = nil self.sets = self.sets + 1 end
	w.online[se.id], w.npcs[#w.npcs + 1] = o, o
	return o
end

-- the fire zone comes online; returns its name
local function zone_online(w, n)
	local id = w.burn.get_fire(n).zone
	local name = "cdr_fire" .. id
	w.online[id] = { name = function() return name end }
	return name
end

-- v1.1.0 (run 20261218-235158): IsStalker also matches the actor
T.test("avoidance: the actor near a fire is left alone", function()
	local w = world()
	zone_online(w, w.burn.start(body(w)))
	local actor = { pos = vec(4, 2, 3) }
	function actor:clsid() return 2 end
	function actor:alive() return true end
	function actor:in_restrictions() error("the actor has no restrictions") end
	w.npcs[#w.npcs + 1] = actor
	tick(w, 1) -- no error: the check leaves the actor alone
end)

T.test("avoidance: stalkers near a fire may not enter its zone, until they are 11 m from the edge; other restrictions stay", function()
	local w = world()
	local n = w.burn.start(body(w)) -- fire at x 1, radius 2
	local near, far, out = npc(w, 5), npc(w, 30), npc(w, 20)
	near.zones.other = true
	tick(w, 1)
	T.eq(near.sets, 0) -- the zone is not online yet
	local z = zone_online(w, n)
	tick(w, 1)
	T.eq(near.zones[z], true)
	T.eq(w.burn.is_guarded(near:id()), true)
	T.eq(next(far.zones), nil)
	T.eq(next(out.zones), nil) -- 19 m from the fire: past the 8 m reach
	near.pos = vec(12, 2, 3) -- 11 m from the fire centre, 9 m from its edge: kept
	tick(w, 1)
	T.eq(near.zones[z], true)
	near.pos = vec(15, 2, 3) -- 12 m from the edge: let go
	tick(w, 1)
	T.eq(near.zones[z], nil)
	T.eq(near.zones.other, true)
	T.eq(near.sets, 2)
	T.eq(w.burn.is_guarded(near:id()), false)
end)

T.test("avoidance: one of two fires goes out, only its zone is taken off", function()
	local w = world()
	w.settings.merge_radius = 0
	local z1 = zone_online(w, w.burn.start(body(w)))
	tick(w, 30)
	local z2 = zone_online(w, w.burn.start(body(w, false, 8)))
	local a = npc(w, 4.5)
	tick(w, 1)
	T.eq(a.zones[z1] and a.zones[z2], true)
	tick(w, 30)
	T.eq(a.zones[z1], nil)
	T.eq(a.zones[z2], true)
end)

T.test("avoidance: the zone is taken off when the fire becomes ash; a dead or gone stalker is forgotten", function()
	local w = world()
	local z = zone_online(w, w.burn.start(body(w)))
	local a, b, c = npc(w, 4), npc(w, 3), npc(w, 2)
	tick(w, 1)
	T.eq(a.zones[z] and b.zones[z] and c.zones[z], true)
	b.dead = true
	w.online[c:id()] = nil
	tick(w, 60) -- burn time over: ash
	T.eq(a.zones[z], nil)
	T.eq(b.sets, 1) -- dead: left as it is
	T.eq(c.sets, 1)
end)

-- test notes 2026-12-19, no. 2: the look for bodies in the same check found the body turned to ash (released, its object still there) and lit it again
T.test("a body turned to ash is never lit again while its object is still there", function()
	local w = world()
	w.settings.burn_s = 5
	local b, id = body(w)
	local n = w.burn.start(b)
	for _ = 1, 12 do tick(w, 1) end
	T.eq(w.burn.get_fire(n).stage, 2)
	T.eq(w.burn.is_burning(id), false)
	T.eq(w.burn.start(b), nil)
	w.online[id] = nil -- gone now: its id may be used again
	tick(w, 1)
	local b2 = body(w)
	b2.id = function() return id end
	w.objects[id], w.online[id] = { id = id, section_name = function() return "stl_test" end }, b2
	T.ok(w.burn.start(b2) ~= nil)
end)

-- 1.5.1, Expand's picture of a boar, 2026-12-25: mutants burned from inside, the near half of the body hid the flames
T.test("flames of a mutant: one more each check, around the body, farther out and lower on a thick one, the next bone when spine2 is missing", function()
	local w = world()
	local function seen_on(cls, at, hidden)
		local b = body(w, true)
		b.cls, b.bones, b.hidden = cls, at, hidden or { bip01_head = true }
		b.bone_position = function(_, name)
			local p, v = at[name] or { 0, 0 }, vec(0, 2, 0)
			v.x, v.z, v.h = p[1], p[2], 0
			return v
		end
		local from = #w.particles
		local n = w.burn.start(b)
		T.eq(select(4, w.burn.get_fire(n)), 1)
		tick(w, 1)
		T.eq(select(4, w.burn.get_fire(n)), 2)
		for _ = 1, 8 do tick(w, 1) end
		local seen = {}
		for i = from + 1, #w.particles do
			local p = w.particles[i]
			if p.name:find("cdr_body_fire", 1, true) and p.on then seen[#seen + 1] = string.format("%s %.2f/%.2f/%.2f", p.name:match("fire(.*)$"), p.at.x, p.at.y, p.at.z) end
		end
		table.sort(seen)
		return table.concat(seen, " ")
	end
	T.eq(seen_on(13, { bip01_pelvis = { 0, 0 }, bip01_head = { 0, 0.7 }, bip01_spine = { 0, 0.1 }, bip01_spine1 = { 0, 0.4 } }),
		"_l -0.52/1.84/0.00 _l -0.52/1.84/0.40 _l 0.00/2.00/0.10 _l 0.52/1.84/0.00 _l 0.52/1.84/0.40")
	-- 1.5.1, run 20261225-211602: the shoulder and head of a boar stayed nearly bare; the flesh has neither spine1 nor spine2
	T.eq(seen_on(13, { bip01_pelvis = { 0, 0 }, bip01_head = { 0, 0.7 }, snout = { 0, 1.1 } }, {}),
		"_l -0.52/1.84/0.00 _l -0.52/1.84/0.70 _l 0.00/2.00/0.70 _l 0.00/2.00/1.10 _l 0.52/1.84/0.00 _l 0.52/1.84/0.70")
	-- a thin body gets no more of them
	T.eq(seen_on(11, { hip = { 0, 0 }, head = { 0, 0.7 } }, {}), " -0.32/2.00/0.00  0.00/2.00/0.70  0.32/2.00/0.00")
	-- a skeleton of its own (hip to head_boss is its length, here along z)
	T.eq(seen_on(11, { hip = { 0, 0 }, spine = { 0, 0.2 }, spine_1 = { 0, 0.4 }, head_boss = { 0, 0.9 } }),
		" -0.32/2.00/0.00  -0.32/2.00/0.40  0.00/2.00/0.20  0.00/2.00/0.90  0.32/2.00/0.00  0.32/2.00/0.40")
end)

-- 1.5.0, run 20261225-120151: stalker models have no [particle_bones], the engine put all flames on the hips as one
T.test("flames of a stalker: own effects on every body part, moved with it, out when it is offline or ash", function()
	local w = world()
	local b, id = body(w)
	b.bones = { bip01_spine = 0, bip01_head = -0.5, bip01_l_foot = 0.9, bip01_r_foot = 0.95 }
	b.hidden = { bip01_r_foot = true }
	w.burn.start(b)
	local function lit()
		local n, at = 0, {}
		for _, p in ipairs(w.particles) do
			if p.name == "cdr\\cdr_body_fire" and p.on then
				n = n + 1
				at[#at + 1] = p.at.x
				T.eq(p.up, 1)
			end
		end
		table.sort(at)
		return n, at
	end
	T.eq(lit(), 1)
	for _ = 1, 10 do tick(w, 1) end
	local n, at = lit()
	T.eq(n, 3)
	T.near(at[1], 0.5, 1e-6)
	T.near(at[3], 1.9, 1e-6)
	local all = #w.particles
	b.x = 1.2
	tick(w, 1)
	n, at = lit()
	T.eq(n, 3)
	T.near(at[1], 0.7, 1e-6)
	T.eq(#w.particles, all) -- moved, not made anew
	w.online[id] = nil
	tick(w, 1)
	T.eq(lit(), 0)
	w.online[id] = b
	tick(w, 1)
	T.eq(lit(), 3)
	tick(w, 60)
	T.eq(lit(), 0)
end)

-- 1.5.1, Expand's picture 2026-12-25: the flames stood in the body, which hid them from the side of the player
T.test("flames of a stalker stand on both sides of the body, a limb's flame away from the other limb", function()
	local w = world()
	local b = body(w)
	local at = { bip01_pelvis = { 0, 0 }, bip01_head = { 0, 0.7 }, bip01_spine2 = { 0, 0.4 }, bip01_l_calf = { -0.1, -0.5 }, bip01_r_calf = { 0.1, -0.5 } }
	b.bones = at
	b.bone_position = function(_, name)
		local p, v = at[name] or { 0, 0 }, vec(0, 2, 0)
		v.x, v.z, v.h = p[1], p[2], 0 -- lies along z
		return v
	end
	w.burn.start(b)
	for _ = 1, 14 do tick(w, 1) end
	local seen = {}
	for _, p in ipairs(w.particles) do
		if p.name == "cdr\\cdr_body_fire" and p.on then seen[#seen + 1] = string.format("%.2f/%.2f", p.at.x, p.at.z) end
	end
	table.sort(seen)
	T.eq(table.concat(seen, " "), "-0.32/0.00 -0.32/0.40 -0.42/-0.50 0.00/0.70 0.32/0.00 0.32/0.40 0.42/-0.50")
end)

T.test("flames: none on a living creature that got the body's id", function()
	local w = world()
	local b, id = body(w)
	b.bones = { bip01_spine = 0 }
	w.burn.start(b)
	local other = body(w)
	other.bones, other.dead = { bip01_spine = 0 }, false
	local lit = #w.particles
	w.online[id] = other
	tick(w, 1)
	T.eq(#w.particles, lit)
	for _, p in ipairs(w.particles) do T.ok(p.name ~= "cdr\\cdr_body_fire" or not p.on, "a flame burns on it") end
end)

T.test("the fire follows a body that moved more than 0.5 m once it lies still, not with a stalker there; the old zone goes", function()
	local w = world()
	local b = body(w)
	local n = w.burn.start(b)
	local old, z = w.burn.get_fire(n).zone, zone_online(w, n)
	local a = npc(w, 7)
	tick(w, 1)
	T.eq(a.zones[z], true)
	b.x = 3
	tick(w, 1)
	T.eq(w.burn.get_fire(n).zone, old) -- still moving
	a.pos = vec(3.5, 2, 3)
	tick(w, 1)
	T.eq(w.burn.get_fire(n).zone, old) -- somebody stands there
	a.pos = vec(7, 2, 3)
	tick(w, 1)
	local f = w.burn.get_fire(n)
	T.ok(f.zone ~= old)
	T.eq(w.objects[old], nil)
	T.eq(w.objects[f.zone].shapes[1].radius, 2)
	T.near(f.x, 3)
	T.eq(a.zones[z], nil)
	local z2 = zone_online(w, n)
	tick(w, 1)
	T.eq(a.zones[z2], true)
	for _, p in ipairs(w.particles) do if p:playing() and not p.ends then T.near(p.at.x, 3) end end
	T.near(w.lights[1].pos.x, 3)
	tick(w, 60)
	T.near(w.objects[w.burn.get_fire(n).ash].pos.x, 3)
end)

T.test("review 15-2: the fire of a body the player dragged is placed anew only after he stepped away", function()
	local w = world()
	local b = body(w)
	local n = w.burn.start(b)
	local old = w.burn.get_fire(n).zone
	tick(w, 1)
	b.x = 3
	w.actor_pos = vec(4, 2, 3)
	for _ = 1, 5 do tick(w, 1) end
	T.eq(w.burn.get_fire(n).zone, old, "the player stands there")
	w.actor_pos = vec(500, 2, 3)
	tick(w, 1)
	T.ok(w.burn.get_fire(n).zone ~= old)
	T.near(w.burn.get_fire(n).x, 3)
end)

-- review 16-2: the zone waits for the player (15-2), the pile does not: it lay where the body had caught fire, metres away
T.test("review 16-2: the ash pile lies where the body burned, also while the player keeps the zone at the old place", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b) -- at x 1
	tick(w, 1)
	b.x, w.vid = 5, 8
	w.actor_pos = vec(5.5, 2, 3)
	for _ = 1, 5 do tick(w, 1) end
	T.near(w.burn.get_fire(n).x, 1, nil, "the zone waits")
	tick(w, 60)
	local f = w.burn.get_fire(n)
	T.eq(f.stage, 2)
	T.eq(w.objects[id], nil)
	T.near(w.objects[f.ash].pos.x, 5)
	T.eq(w.objects[f.ash].lv, 8)
	T.near(f.x, 5)
end)

T.test("review 16-2: no body, or another object with its id: the ash pile stays at the fire", function()
	for _, case in ipairs({ "gone", "alive", "other", "away" }) do
		local w = world(case == "away" and { actor_level = 2 } or nil)
		local b, id = body(w)
		local n = w.burn.start(b)
		b.x = 5
		w.actor_pos = vec(5.5, 2, 3)
		if case == "gone" then w.online[id] = nil
		elseif case == "alive" then b.dead = false
		elseif case == "other" then b.section = function() return "stl_other" end end
		tick(w, 61)
		T.near(w.objects[w.burn.get_fire(n).ash].pos.x, 1, nil, case)
	end
end)

T.test("review 16-1: near_player: the player within fire radius + 1 m of the body", function()
	local w = world()
	local b = body(w) -- x 1, radius 2
	w.actor_pos = vec(3.9, 2, 3)
	T.eq(w.burn.near_player(b), true)
	w.actor_pos = vec(4.1, 2, 3)
	T.eq(w.burn.near_player(b), false)
end)

-- a ragdoll with parts of the given masses; forces are recorded
local function shell(b, masses)
	b.forces = {}
	local parts = {}
	for i, m in ipairs(masses) do
		parts[i - 1] = { get_mass = function() return m end, global_transform = function() return { c = vec(3 + i * 0.4, 2, 3) } end,
			get_linear_vel = function(_, o) o:set(b.speed or vec()) end,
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
	T.eq(w.fell, 40)
	T.ok(speed <= 11 + 1e-6)
	T.eq(#b.forces, 2)
	T.ok(b.forces[1].x < 0, "towards the fire")
	T.ok(b.forces[1].y > 0, "up")
	-- the parts fly at their own speeds (roll, lag, jitter), the centre of mass at the speed asked: total force = total mass x speed / step
	local sx, sy, sz = 0, 0, 0
	for i = 1, 2 do sx, sy, sz = sx + b.forces[i].x, sy + b.forces[i].y, sz + b.forces[i].z end
	T.near(math.sqrt(sx * sx + sy * sy + sz * sz), 40 * speed / 0.01, 1e-3)
	T.ok(sx < 0 and sy > 0, "the whole body goes towards the fire and up")
	T.ok(b.forces[1].x / 10 ~= b.forces[2].x / 30, "the parts do not get one speed")
	-- let go out of a swing: the speed it has already is not added to the speed asked (the total moves by mass x its speed / step)
	b.speed = vec(-2, 0, 0)
	w.burn.throw_body(b, f)
	local tx = b.forces[3].x + b.forces[4].x
	T.near(tx, sx + 2 * 40 / 0.01, 1e-3)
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

T.test("burying review 3: a thrown body's fire has the faction of the fire it went onto, so it spares the same ones", function()
	local w = world()
	w.burn.start(body(w), "stalker") -- fire at x 1
	local near, near_id = body(w, nil, 3)
	w.known[near_id] = nil
	w.burn.thrown(near)
	for _ = 1, 6 do tick(w, 1) end
	local f = w.burn.fire_of(near_id)
	T.eq(f.comm, "stalker")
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
	w.ground = function(x) if x > 1.2 then return 1.8 elseif x < 0.8 then return nil end return 0.5 end -- steeper than 45 deg seen from the pile's middle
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

T.test("review 12-1: an NPC warming its hands blocks only inside the fire radius + 0.1 m, others within + 1 m", function()
	local w = world()
	w.burn.start(body(w)) -- fire at x 1, radius 2
	local b = body(w, nil, 3.6) -- 2.6 m from the centre
	local n = npc(w, 3.4) -- 0.2 m from the body: inside radius 2 + 0.1
	T.eq(w.burn.bystander(b), true)
	n.pos = vec(5.9, 2, 3) -- 2.3 m from the body
	T.eq(w.burn.bystander(b), true, "a sitting NPC counts within radius + 1 m")
	w.warming = { [n:id()] = true }
	T.eq(w.burn.bystander(b), false, "a warming NPC outside radius + 0.1 m does not")
	n.pos = vec(5.0, 2, 3) -- 1.4 m from the body: inside
	T.eq(w.burn.bystander(b), true)
end)

T.test("review 12-2: a burning body is not released while a search animation waits for the window", function()
	local w = world()
	local b, id = body(w)
	local n = w.burn.start(b)
	w.search = { [id] = true }
	tick(w, 70)
	T.eq(w.burn.get_fire(n).stage ~= nil and w.burn.is_burning(id), true)
	w.search = nil
	tick(w, 2)
	T.eq(w.burn.is_burning(id), false)
end)

T.test("review 13-2: a body that comes to lie beside a burning fire later catches fire; none after the fire is ash", function()
	local w = world()
	w.burn.start(body(w))
	for _ = 1, 8 do tick(w, 1) end
	local _, late = body(w, nil, 2) -- comes to lie there 8 s after the start
	for _ = 1, 8 do tick(w, 1) end
	T.eq(w.burn.is_burning(late), true)
	tick(w, 100) -- the first fire is ash
	local _, after = body(w, nil, 2)
	for _ = 1, 8 do tick(w, 1) end
	T.eq(w.burn.is_burning(after), false)
end)

-- the layers of burnt ground that lie there now: the numbers of their effects, in the order they were laid; the effects themselves
local function ground_layers(w)
	local nums, ps = {}, {}
	for _, p in ipairs(w.particles) do
		local file = p.on and p.name:match("^cdr\\cdr_ground_(%d%d)$")
		if file then nums[#nums + 1], ps[#ps + 1] = tonumber(file), p end
	end
	return nums, ps
end

T.test("burnt ground: 12 layers, small to large, all by 60 % of the burning time; they go in reverse order in the last quarter of the ash time", function()
	local w = world({ tf = 10 }) -- burns 600 game s, ash 1200
	local f = w.burn.get_fire(w.burn.start(body(w)))
	tick(w, 29)
	T.eq(#ground_layers(w), 0)
	tick(w, 1) -- 30 of 360 s: the first of 12
	local nums, ps = ground_layers(w)
	T.eq(#nums, 1)
	T.near(0.186 * 1.16 ^ (nums[1] - 1), 0.7, 0.06) -- radius 2 x 0.35
	T.near(ps[1].at.x, f.x, 1e-6)
	T.near(ps[1].at.y, 0.52, 1e-6) -- ground at 0.5
	T.near(ps[1].dir.y, 1, 1e-6)
	tick(w, 329)
	T.eq(#ground_layers(w), 11)
	tick(w, 1)
	nums = ground_layers(w)
	T.eq(#nums, 12)
	for i = 2, 12 do T.ok(nums[i] >= nums[i - 1]) end
	T.near(0.186 * 1.16 ^ (nums[12] - 1), 2.4, 0.18) -- radius 2 x 1.2
	tick(w, 240) -- ash
	T.eq(f.stage, 2)
	T.eq(#ground_layers(w), 12)
	tick(w, 900) -- the last 300 s begin
	T.eq(#ground_layers(w), 12)
	tick(w, 150)
	local left = ground_layers(w)
	T.eq(#left, 6)
	T.eq(left[6], nums[6], "the largest go first")
	tick(w, 149)
	T.eq(#ground_layers(w), 1)
	tick(w, 1)
	T.eq(#ground_layers(w), 0)
end)

T.test("burnt ground after a load: all due layers at once, no doubles; none on another level or after leaving", function()
	local w = world()
	w.burn.start(body(w))
	tick(w, 40)
	T.eq(#ground_layers(w), 12)
	local data = {}
	w.cb.save_state(data)
	w.cb.actor_on_net_destroy()
	T.eq(#ground_layers(w), 0)
	w.cb.load_state(data)
	w.cb.actor_on_first_update()
	tick(w, 1)
	T.eq(#ground_layers(w), 12)
	tick(w, 1)
	T.eq(#ground_layers(w), 12)
	w.cb.save_state(data)
	w.cb.actor_on_net_destroy()
	w.cb.load_state(data)
	w.actor_level = 2
	w.cb.actor_on_first_update()
	tick(w, 1)
	T.eq(#ground_layers(w), 0)
end)

T.test("burnt ground on a hillside: the layers lie along the slope, whichever way the body lies", function()
	for _, slope in ipairs({ { 0.5, 0 }, { 0, -0.4 }, { 0.3, 0.3 } }) do
		local w = world()
		w.ground = function(x, z) return 0.5 + (x - 1) * slope[1] + (z - 3) * slope[2] end
		w.burn.start(body(w))
		tick(w, 40)
		local _, ps = ground_layers(w)
		T.eq(#ps, 12)
		local len = math.sqrt(slope[1] ^ 2 + slope[2] ^ 2 + 1)
		for _, p in ipairs(ps) do
			T.near(p.dir.x, -slope[1] / len, 1e-3)
			T.near(p.dir.y, 1 / len, 1e-3)
			T.near(p.dir.z, -slope[2] / len, 1e-3)
		end
	end
end)

T.test("burnt ground of a fire that is placed anew goes with it", function()
	local w = world()
	local b = body(w)
	local f = w.burn.get_fire(w.burn.start(b))
	for _ = 1, 20 do tick(w, 1) end
	T.ok(#ground_layers(w) > 3)
	b.x = 4
	for _ = 1, 3 do tick(w, 1) end
	T.eq(f.x, 4)
	local nums, ps = ground_layers(w)
	T.eq(#nums, 7) -- 23 of 36 s
	for _, p in ipairs(ps) do T.near(p.at.x, 4, 1e-6) end
end)

T.test("burnt ground: every fire radius of the MCM option finds its effect files", function()
	for r = 0.5, 3, 0.25 do
		local w = world()
		w.settings.fire_radius = r
		w.burn.start(body(w))
		tick(w, 40)
		local nums = ground_layers(w)
		T.eq(#nums, 12)
		for i, num in ipairs(nums) do
			T.ok(num >= 1 and num <= 21)
			local want = r * (0.35 + 0.85 * (i - 1) / 11)
			T.ok(math.abs(0.186 * 1.16 ^ (num - 1) / want - 1) < 0.09, "radius " .. r .. " layer " .. i)
		end
	end
end)

T.test("hidden grass: a harmless zone 3.1 m over the ground (1.5.0: on the ground it threw the roots up as streaks) until the ash is gone, its shape under the ground", function()
	local w = world()
	local b = body(w)
	local n = w.burn.start(b)
	local id = w.burn.get_fire(n).grass
	local se = w.objects[id]
	T.eq(se.sec, "cdr_grass")
	T.near(se.pos.y, 3.6, 1e-6)
	T.eq(#se.shapes, 1)
	T.near(se.pos.y + se.shapes[1].center.y, 0.5 - 3, 1e-6)
	tick(w, 60)
	T.eq(w.burn.get_fire(n).stage, 2)
	T.ok(w.objects[id] ~= nil)
	tick(w, 120)
	T.eq(w.objects[id], nil)
end)

-- 1.5.0, run 20261225-105910: a lit body vanished, its flames, smoke and light with it (the fire followed it under the ground)
T.test("a burning body that sinks into the ground: fire, grass and ash stay where they were", function()
	local w = world()
	local b = body(w)
	local n = w.burn.start(b)
	local f = w.burn.get_fire(n)
	local zone, grass, y = f.zone, f.grass, f.y
	b.y = -4
	for _ = 1, 5 do tick(w, 1) end
	T.eq(f.zone, zone)
	T.eq(f.grass, grass)
	T.eq(f.y, y)
	tick(w, 60)
	T.eq(f.stage, 2)
	T.eq(f.y, y)
	T.eq(f.grass, grass)
	T.near(w.objects[f.ash].pos.y, 0.5, 1e-6)
end)

T.test("a burning body that falls onto lower ground still takes its fire along", function()
	local w = world()
	local b = body(w)
	local n = w.burn.start(b)
	local f = w.burn.get_fire(n)
	b.y = 0.7 -- just over the ground (0.5)
	for _ = 1, 3 do tick(w, 1) end
	T.near(f.y, 0.7, 1e-6)
end)

T.test("hidden grass follows a fire that is placed anew", function()
	local w = world()
	local b = body(w)
	local n = w.burn.start(b)
	local old = w.burn.get_fire(n).grass
	b.x = 4
	tick(w, 1)
	tick(w, 1)
	local f = w.burn.get_fire(n)
	T.eq(f.x, 4)
	T.ok(f.grass ~= old)
	T.eq(w.objects[old], nil)
	T.eq(w.objects[f.grass].pos.x, 4)
end)

-- a Shader Bus that notes what is written
local function bus(version)
	local b = { set_on = {}, lanes = {}, n = 0 }
	b.version = function() return version end
	b.try_register = function(id) b.lanes[#b.lanes + 1] = id return id end
	b.set = function(token, x) b[token] = x end
	b.set_object = function(token, obj, x) b.n = b.n + 1 b.set_on[#b.set_on + 1] = { token, obj, x } end
	return b
end

T.test("no soot on the charred body and the ash pile: a trace of heat, once each, again when the pile comes back online", function()
	local b5 = bus(7)
	local w = world({ bus = b5 })
	w.cb.actor_on_first_update()
	T.eq(b5.cdr_heat, 1)
	local b = body(w)
	local n = w.burn.start(b)
	tick(w, 9)
	T.eq(b5.n, 0)
	tick(w, 1)
	tick(w, 1)
	T.eq(b5.n, 1)
	T.eq(b5.set_on[1][1], "obj_hotness")
	T.eq(b5.set_on[1][2], b)
	T.eq(b5.set_on[1][3], 0.02)
	tick(w, w.settings.burn_s)
	local f = w.burn.get_fire(n)
	local pile = { section = function() return f.ash_sec end }
	tick(w, 1)
	T.eq(b5.n, 1) -- not online yet
	w.online[f.ash] = pile
	tick(w, 1)
	tick(w, 1)
	T.eq(b5.n, 2)
	T.eq(b5.set_on[2][2], pile)
	w.online[f.ash] = nil
	tick(w, 1)
	w.online[f.ash] = pile
	tick(w, 1)
	T.eq(b5.n, 3)
end)

T.test("no Shader Bus, one older than 5, or Quark (its old heat picture left holes in the soot, 2026-12-25): nothing is written, the fire burns to ash", function()
	for i, b in ipairs({ false, bus(4), bus(7) }) do
		local w = world({ bus = b or nil, quark = i == 3 and {} or nil })
		local n = w.burn.start((body(w)))
		tick(w, 10)
		tick(w, w.settings.burn_s)
		local f = w.burn.get_fire(n)
		w.online[f.ash] = { section = function() return f.ash_sec end }
		w.cb.actor_on_first_update()
		tick(w, 1)
		T.eq(f.stage, 2)
		if b then T.eq(b.n + #b.lanes, 0) T.eq(b.cdr_heat, nil) end
	end
end)

return T.run()
