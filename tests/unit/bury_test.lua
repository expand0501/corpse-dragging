-- Offline tests for cdr_bury (1.4.0 prototype): who is buried, the digging, the mound stages, interruption, lifetime, save and load
-- (tools\lua-test.ps1 -Mod corpse-dragging). Flat ground, a clock in ms, game seconds apart.
local T = require("harness")

local V = {}
V.__index = V
function V:set(x, y, z) if type(x) == "table" then x, y, z = x.x, x.y, x.z end self.x, self.y, self.z = x, y, z return self end
function V:distance_to_sqr(o) return (self.x - o.x) ^ 2 + (self.y - o.y) ^ 2 + (self.z - o.z) ^ 2 end
local function vec(x, y, z) return setmetatable({ x = x or 0, y = y or 0, z = z or 0 }, V) end

local function world()
	local w = { now = 1000, gsec = 0, se = {}, online = {}, cb = {}, next_id = 100, released = {}, made = {}, verts = {}, motions = {}, files = true, there = true, played = {} }
	w.settings = { burying = true, burning = true, dig_ms = 40000, grave_s = 1800, drop_distance = { base = 50 } }
	local CT = {}
	CT.__index = CT
	function CT:diffSec(o) return self.s - o.s end
	local function release(id, sec)
		local se = id and w.se[id]
		if se and se.sec == sec then w.se[id], w.online[id] = nil, nil w.released[#w.released + 1] = sec end
	end
	local s
	s = {
		math = setmetatable({ random = function(n) return math.min(w.pick or 1, n) end }, { __index = math }),
		vector = vec, time_global = function() return w.now end,
		cdr_settings = { get = function() return w.settings end, log = function(f, ...) w.log = (w.log or "") .. string.format(f, ...) .. "\n" end, warn = function(f, ...) error("warned: " .. string.format(f, ...)) end,
			bone_id = function(_, name) return name end },
		cdr_bodies = {
			camp_of = function() return { id = w.camp or 5 } end, claim = function() end, hold_burning = function() end,
			camp_radius = function() return 50 end, camp_kind = function() return "base" end,
			set_homing = function(id, on) w.homing = w.homing or {} w.homing[id] = on or nil end,
			unhold_burning = function(id) w.unheld = id end,
			is_open = function() return w.open or false end, search_pending = function() return false end, is_quest = function() return w.quest or false end,
			is_road = function() return w.road or false end, is_roofed = function() return false end,
		},
		cdr_burn = { release = release, on_this_level = function(g) return g.gv ~= w.other_gv end, fire_point = function(b) return b:position() end, body_yaw = function() return 0 end, at_edge = function() return w.fire or false end },
		cdr_scheme = {
			to_spot = function(npc, job, sp) job.spot_set, w.spot, w.first_spot, w.cross_spot = true, sp, w.first_spot or sp, job.act == "carry" and sp or w.cross_spot if job.act == "carry" and w.no_way then return false end if job.act == "carry" then npc.x, npc.z = sp.x, sp.z end if job.act == "away" then w.away = true if w.jam then return false end npc.x, npc.z = sp.x, sp.z end w.not_level = w.not_level or not sp.level return w.there end,
			sight_ahead = function() w.level_at = w.level_at or #w.motions end,
			burn_motion = function(_, job, name) if w.no_motion then return false end job.motion = name w.motions[#w.motions + 1] = name return true end,
		},
		xr_sound = { sound_table = {}, set_sound_play = function(id, theme) if not w.mute then s.xr_sound.sound_table[id] = s.sound_theme.theme[theme] end w.said = (w.said or "") .. theme .. " " w.said_at = w.now end },
		sound_theme = { theme = { tolls = {} } },
		game_relations = { is_factions_enemies = function(a, b) return a == "bandit" and b == "stalker" or a == "stalker" and b == "bandit" end },
		game = { get_game_time = function() return setmetatable({ s = w.gsec }, CT) end },
		utils_data = { CTime_to_table = function(c) return { s = c.s } end, CTime_from_table = function(t) return setmetatable({ s = t.s }, CT) end },
		level = {
			object_by_id = function(id) return w.online[id] end, get_time_factor = function() return 1 end,
			vertex_id = function(p) w.verts[#w.verts + 1] = vec(p.x, w.ground and w.ground(p.x, p.z) or 0, p.z) return #w.verts end,
			vertex_position = function(v) return w.verts[v] end,
		},
		alife_create = function(sec, pos)
			local id = w.next_id
			w.next_id = id + 1
			w.se[id] = { id = id, sec = sec, pos = pos }
			w.online[id] = w.se[id]
			w.made[#w.made + 1] = sec
			return w.se[id]
		end,
		getFS = function() return { exist = function(_, _, name) return w.files and not (w.missing and name:find(w.missing)) and 1 or nil end } end,
		particles_object = function() return { play_at_pos = function() end, move_to = function() end, stop_deffered = function() end } end,
		sound_object = setmetatable({ s3d = 0 }, { __call = function(_, name) return { play_at_pos = function(_, _, _, delay) w.played[#w.played + 1] = { name = name, delay = delay } end, length = function() return 1000 end, stop = function() w.hushed = (w.hushed or 0) + 1 end } end }),
		IsStalker = function(b) return b.comm ~= nil end,
		RegisterScriptCallback = function(n, f) w.cb[n] = f end,
		UnregisterScriptCallback = function(n) w.cb[n] = nil end,
	}
	w.bury = T.load_script("cdr_bury", s)
	w.bury.on_game_start()
	return w
end

local function person(w, comm, x, sec)
	local id = w.next_id
	w.next_id = id + 1
	local o = { comm = comm, x = x, att = {} }
	w.se[id], w.online[id] = { id = id, sec = sec or "stl" }, o
	function o:id() return id end
	function o:name() return "npc" .. id end
	function o:sound_prefix() return w.voice end
	function o:section() return sec or "stl" end
	function o:alive() return sec == nil end
	function o:character_community() return self.comm end
	function o:position() return vec(self.x, 0, self.z or 0) end
	function o:bone_position() return vec(self.x, 0, 0) end
	function o:level_vertex_id() return 1 end
	function o:game_vertex_id() return 9 end
	function o:accessible() return not self.kept end
	function o:direction() return vec(0, 0, -1) end
	function o:clear_animations() end
	function o:add_attachment(n)
		local a = {}
		self.att[n] = a
		function a:set_parent_bone(b) self.bone = b end
		function a:set_scale(k) self.k = k end
		function a:set_position(x) self.x = x end
		function a:set_rotation() end
		function a:get_transform() return { c = vec(0, 0, 0) } end -- the engine: identity until the NPC is drawn
		return a
	end
	function o:get_attachment(n) return self.att[n] end
	function o:remove_attachment(n) self.att[n] = nil end
	return o
end

-- runs the action and the 1 s check until the job is over or `ms` have passed; returns why
local function run(w, npc, job, ms)
	local t_end = w.now + ms
	while w.now < t_end do
		w.now = w.now + 50
		local over, why = w.bury.step(npc, job, w.now)
		if w.cb.actor_on_update then w.cb.actor_on_update() end
		if over then w.bury.leave(npc, job) return why end
	end
end

local function start(w)
	local npc, body = person(w, "stalker", 5), person(w, "stalker", 0, "victim")
	T.eq(w.bury.verdict(npc, body), "bury")
	local job = { body_id = body:id() }
	w.bury.begin(npc, job, body, w.now)
	return npc, body, job
end

T.test("who is buried, burned or left, for every switch", function()
	local w = world()
	local npc = person(w, "stalker", 5)
	local friend, enemy, zombie, dog = person(w, "stalker", 0, "a"), person(w, "bandit", 0, "b"), person(w, "zombied", 0, "c"), person(w, nil, 0, "d")
	local function all() local r = {} for i, b in ipairs({ friend, enemy, zombie, dog }) do r[i] = w.bury.verdict(npc, b) end return table.concat(r, " ") end
	T.eq(all(), "bury burn burn burn")
	w.settings.burning = false
	T.eq(all(), "bury leave leave leave")
	w.settings.burying = false
	T.eq(all(), "leave leave leave leave")
	w.settings.burning = true
	T.eq(all(), "burn burn burn burn")
	-- the faction of the NPC counts, not the player's
	w.settings.burying = true
	T.eq(w.bury.verdict(person(w, "bandit", 5), enemy), "bury")
end)

T.test("no fire takes a body that is buried or friendly to whoever lit the fire", function()
	local w = world()
	local friend, enemy = person(w, "stalker", 0, "a"), person(w, "bandit", 0, "b")
	T.ok(w.bury.is_spared(friend, "stalker"))
	T.ok(not w.bury.is_spared(enemy, "stalker"))
	T.ok(not w.bury.is_spared(friend, nil))
	w.bury.verdict(person(w, "stalker", 5), friend)
	T.ok(w.bury.is_spared(friend, nil), "its dragger chose the grave")
	w.settings.burying = false
	T.ok(not w.bury.is_spared(friend, "stalker"))
end)

T.test("a whole burial: three mounds, one after the other, the body goes under the last, a cross", function()
	local w = world()
	local npc, body, job = start(w)
	local t0 = w.now
	T.eq(run(w, npc, job, 120000), "done")
	local took = w.now - t0
	T.ok(took > 40000 and took < 65000, "took " .. took)
	T.eq(table.concat(w.made, " "), "cdr_mound1 cdr_mound2 cdr_mound3 cdr_grave_cross")
	T.eq(table.concat(w.released, " "), "cdr_mound1 cdr_mound2 victim")
	T.eq(w.motions[#w.motions - 1] .. w.motions[#w.motions], "cdr_pat_0cdr_cross_0")
	T.eq(w.level_at, 0, "the sight is level before the first stroke (1.5.0: the digger was bent back by 40 degrees)")
	T.eq(next(npc.att), nil, "shovel and cross are out of its hands")
	T.eq(w.said, "tolls ", "one line at the grave")
	T.eq(w.bury.grave_of(body:id()), nil)
	local g, worker = w.bury.get_grave(1)
	T.ok(g.over and worker == nil)
	-- the NPC stands on its own side of the body and faces it
	T.near(math.sqrt(w.first_spot.x ^ 2 + w.first_spot.z ^ 2), 1.4, 0.01)
	T.ok(w.first_spot.x > 0 and w.first_spot.fx < 0)
	-- for the cross it stands beyond the head end (yaw 0: +z) and faces the mound; the cross stays where its hands had it
	T.near(w.cross_spot.z, 1.74, 0.01)
	T.ok(w.cross_spot.fz < 0)
	-- run 20261223-002044: it looked at the sky before the digging and before the cross, then walked into the cross for good
	T.ok(not w.not_level, "every walk of the burial ends with a level sight")
	T.ok(w.away, "it steps away from the cross")
	T.near(npc.z - 1.2, 2.2, 0.01)
	T.near(npc.x, 0, 0.01)
	T.ok(w.spot.fz > 0, "turned away from the grave")
	T.ok(w.log:find("grave: yes", 1, true))
	local cross = w.online[g.cross]
	-- 1.5.0 review: its place came from the attachment, which is at the map's origin while nobody looks at the NPC
	T.near(cross.pos.x, -0.12, 0.001)
	T.near(cross.pos.y, -0.4, 0.001)
	T.near(cross.pos.z, 1.2, 0.001)
	T.near(math.sin(cross.angle.y), 0, 0.001)
	T.near(math.cos(cross.angle.y), 1, 0.001)
	T.eq(g.cross_due, nil)
	-- lifetime
	w.gsec = w.gsec + 1801
	w.now = w.now + 1000
	w.cb.actor_on_update()
	T.eq(w.bury.get_grave(1), nil)
	T.eq(w.cb.actor_on_update, nil, "nothing runs any more")
	T.eq(w.released[#w.released], "cdr_grave_cross")
end)

T.test("the shovel hangs on the hand that holds still: four changes in each stroke and in the pats, back in the right hand at the end", function()
	local w = world()
	local npc, _, job = start(w)
	local seq, bone, x, t0 = {}, nil, nil, nil
	local act
	for _ = 1, 2400 do
		w.now = w.now + 50
		if w.bury.step(npc, job, w.now) then break end
		if w.cb.actor_on_update then w.cb.actor_on_update() end
		local a = npc.att.cdr_shovel
		if a and job.t0 and (job.t0 ~= t0 or a.x ~= x) then
			if job.t0 ~= t0 then seq[#seq + 1] = job.act end
			T.ok(job.t0 ~= t0 or a.bone ~= bone, "every change goes to the other hand")
			seq[#seq + 1] = a.bone == "bip01_l_hand" and "L" or "R"
			t0, bone, x = job.t0, a.bone, a.x
		end
	end
	T.eq(table.concat(seq, " "), "dig R L R L R " .. ("dig R L R L R "):rep(4) .. "pat R L R L R")
	-- one very late update: straight to the last hand, no error
	w = world()
	npc, _, job = start(w)
	while not (job.t0 and npc.att.cdr_shovel) do w.now = w.now + 50 w.bury.step(npc, job, w.now) end
	w.now = job.t0 + 7500
	w.bury.step(npc, job, w.now)
	T.eq(npc.att.cdr_shovel.bone, "bip01_r_hand")
	T.eq(npc.att.cdr_shovel.x, 0.5169)
	T.eq(job.swap, 4)
end)

T.test("earth lies on the blade from the lever to the throw, and goes when the digger is interrupted", function()
	local w = world()
	local npc, _, job = start(w)
	local from, to, loads = nil, nil, 0
	while job.act ~= "pat" do
		w.now = w.now + 50
		T.ok(not w.bury.step(npc, job, w.now))
		if w.cb.actor_on_update then w.cb.actor_on_update() end
		local t = job.t0 and w.now - job.t0
		if npc.att.cdr_soil then
			if not from then from, loads = t, loads + 1 end
			T.eq(npc.att.cdr_soil.bone, npc.att.cdr_shovel.bone, "on the hand that holds the shovel")
			T.eq(npc.att.cdr_soil.x, npc.att.cdr_shovel.x)
		elseif from then
			T.near(from, 3933, 60)
			T.near(t, 5933, 60)
			from = nil
		end
	end
	T.eq(loads, 5, "once per stroke")
	w = world()
	npc, _, job = start(w)
	while not npc.att.cdr_soil do w.now = w.now + 50 w.bury.step(npc, job, w.now) end
	w.bury.leave(npc, job)
	T.eq(next(npc.att), nil)
	w = world()
	npc, _, job = start(w)
	while not npc.att.cdr_soil do w.now = w.now + 50 w.bury.step(npc, job, w.now) end
	w.cb.npc_on_death_callback(npc)
	T.eq(next(npc.att), nil, "killed with a full blade: nothing stays on the corpse")
end)

T.test("interrupted after the last mound, or no way to the head of the grave: the cross stands there all the same, once", function()
	local w = world()
	local npc, _, job = start(w)
	while not npc.att.cdr_cross do run(w, npc, job, 50) end
	run(w, npc, job, 1500)
	local g = w.bury.get_grave(1)
	T.ok(g.cross_due and not g.cross and next(npc.att), "it holds the cross")
	local m = {}
	w.cb.save_state(m)
	T.ok(m.cdr_bury.graves[1].cross_due)
	w.bury.leave(npc, job)
	T.eq(next(npc.att), nil)
	for _ = 1, 3 do w.now = w.now + 1000 w.cb.actor_on_update() end
	T.eq(table.concat(w.made, " "), "cdr_mound1 cdr_mound2 cdr_mound3 cdr_grave_cross")
	T.near(w.online[g.cross].pos.z, 1.2, 0.001)
	w = world()
	w.no_way = true
	npc, _, job = start(w)
	T.eq(run(w, npc, job, 120000), "it did not reach the head of the grave")
	for _ = 1, 3 do w.now = w.now + 1000 w.cb.actor_on_update() end
	T.eq(table.concat(w.made, " "), "cdr_mound1 cdr_mound2 cdr_mound3 cdr_grave_cross")
end)

T.test("it cannot get away from the cross: the job ends all the same; a line that was refused is logged as such", function()
	local w = world()
	w.jam, w.mute = true, true
	local npc, _, job = start(w)
	while job.act ~= "away" do run(w, npc, job, 50) end
	T.eq(next(npc.att), nil, "its hands are empty")
	local t0 = w.now
	T.eq(run(w, npc, job, 20000), "done")
	T.ok(w.now - t0 <= 6200, "took " .. w.now - t0)
	T.ok(not w.log:find("grave: yes", 1, true))
end)

T.test("1.5.0 review: the digger is killed with the cross in its hands: nothing stays on the corpse, the cross stands", function()
	local w = world()
	local npc, _, job = start(w)
	while not npc.att.cdr_cross do run(w, npc, job, 50) end
	run(w, npc, job, 500)
	T.ok(next(npc.att))
	w.cb.npc_on_death_callback(npc)
	T.eq(next(npc.att), nil)
	w.now = w.now + 1000
	w.cb.actor_on_update()
	T.eq(w.made[#w.made], "cdr_grave_cross")
	w.cb.npc_on_death_callback(person(w, "stalker", 9)) -- somebody else
end)

T.test("no soft ground, a fire near: refused at once, no grave is left", function()
	for _, key in ipairs({ "road", "fire" }) do
		local w = world()
		w[key] = true
		local npc, body, job = start(w)
		T.ok(run(w, npc, job, 10000) ~= nil)
		T.eq(w.bury.grave_of(body:id()), nil)
		T.eq(w.bury.get_grave(1), nil)
		T.eq(#w.made, 0)
	end
end)

T.test("interrupted: the mound stays, another NPC of the camp finishes it", function()
	local w = world()
	local npc, body, job = start(w)
	T.eq(run(w, npc, job, 30000), nil)
	w.bury.leave(npc, job)
	T.eq(next(npc.att), nil)
	local g = w.bury.get_grave(1)
	local done = g.done
	T.ok(done >= 2 and g.stage >= 1)
	local other = person(w, "stalker", -4)
	T.eq(w.bury.open_job(other, w.now), nil, "not at once")
	w.now = w.now + 21000
	w.camp = 6
	T.eq(w.bury.open_job(other, w.now), nil, "another camp")
	w.camp = nil
	T.eq(w.bury.open_job(person(w, "bandit", -4), w.now), nil, "an enemy of the dead")
	local job2 = w.bury.open_job(other, w.now)
	T.ok(job2 and job2.phase == "bury" and job2.vertex)
	T.eq(w.bury.open_job(npc, w.now), nil, "one at a time")
	T.eq(run(w, other, job2, 120000), "done")
	T.eq(w.online[body:id()], nil)
end)

T.test("the player has the body open or a quest wants it: it is not covered", function()
	local w = world()
	w.quest = true
	local npc, body, job = start(w)
	T.eq(run(w, npc, job, 120000), "the body cannot be covered now")
	T.ok(w.online[body:id()] ~= nil)
	T.eq(w.bury.get_grave(1).stage, 2)
	w = world()
	npc, body, job = start(w)
	run(w, npc, job, 10000)
	w.open = true
	T.eq(run(w, npc, job, 1000), "player opened the body")
	T.ok(w.online[body:id()] ~= nil)
end)

T.test("the body is dragged off its mound: the digger stops, nobody goes on", function()
	local w = world()
	local npc, body, job = start(w)
	run(w, npc, job, 25000)
	body.x = 3
	T.eq(run(w, npc, job, 5000), "the body moved")
	T.eq(w.bury.grave_of(body:id()), nil)
	w.now = w.now + 30000
	T.eq(w.bury.open_job(npc, w.now), nil)
end)

T.test("the mound is tilted with the ground", function()
	local w = world()
	w.ground = function(_, z) return z * 0.2 end -- rises along the body (yaw 0: +z)
	local npc, _, job = start(w)
	run(w, npc, job, 3000)
	local g = w.bury.get_grave(1)
	T.near(math.abs(g.roll), math.atan(0.2), 0.001)
	T.near(g.pitch, 0, 0.001)
end)

T.test("save and load in the middle: the grave goes on; an old save without graves loads", function()
	local w = world()
	local npc, body, job = start(w)
	run(w, npc, job, 25000)
	local m = {}
	w.cb.save_state(m)
	w.cb.actor_on_net_destroy()
	w.cb.load_state(m)
	w.cb.actor_on_first_update()
	T.eq(w.bury.grave_of(body:id()), 1)
	npc.att = {}
	local job2 = w.bury.open_job(npc, w.now)
	T.eq(run(w, npc, job2, 120000), "done")
	w.cb.load_state({})
	T.eq(w.bury.get_grave(1), nil)
end)

T.test("a model without the motion: the job ends, the grave waits", function()
	local w = world()
	w.no_motion = true
	local npc, body, job = start(w)
	T.eq(run(w, npc, job, 10000), "its model has no digging motion")
	T.eq(w.bury.grave_of(body:id()), 1)
end)

T.test("a stalker_2 digger says a picked line in its own voice, three short ones in a row", function()
	local w = world()
	w.voice, w.pick = "characters_voice\\human\\stalker_2\\", 4
	local npc, _, job = start(w)
	T.eq(run(w, npc, job, 120000), "done")
	local said = {}
	for _, s in ipairs(w.played) do
		local file = s.name:match("stalker_2\\states\\idle\\(.+)$")
		if file then said[#said + 1] = file .. "@" .. s.delay end
	end
	T.eq(table.concat(said, " "), "idle_24@0 idle_28@1.4 idle_29@2.8")
	T.eq(w.said, nil, "no squad-death line on top")
	w.cb.npc_on_death_callback(npc)
	T.eq(w.hushed, 3, "a dead one stops talking")
end)

T.test("another voice says only the picks it has files for", function()
	local w = world()
	w.voice, w.pick, w.missing = "characters_voice\\human\\dolg_1\\", 3, "thanx_4" -- the third pick is gone: the next takes its place
	local npc, _, job = start(w)
	T.eq(run(w, npc, job, 120000), "done")
	local said = {}
	for _, s in ipairs(w.played) do said[#said + 1] = s.name:match("dolg_1\\states\\idle\\(.+)$") end
	T.eq(table.concat(said, " "), "idle_24 idle_28 idle_29")
end)

local function tick(w, n)
	for _ = 1, n or 1 do w.now = w.now + 1000 if w.cb.actor_on_update then w.cb.actor_on_update() end end
end

T.test("review 1: opened after the last mound was made: the body stays until the window is closed", function()
	local w = world()
	local npc, body, job = start(w)
	while w.bury.get_grave(1).stage < 3 do
		w.now = w.now + 50
		w.bury.step(npc, job, w.now)
		if w.cb.actor_on_update then w.cb.actor_on_update() end
	end
	w.open = true
	tick(w, 8)
	T.ok(w.online[body:id()] ~= nil)
	w.open = false
	tick(w, 8)
	T.eq(w.online[body:id()], nil)
	T.ok(w.bury.get_grave(1).over)
end)

T.test("review 2: the digger is busy from the start, also after the body is gone", function()
	local w = world()
	local npc, _, job = start(w)
	while job.act ~= "pat" do run(w, npc, job, 50) end
	T.ok(w.homing[npc:id()])
end)

T.test("review 4: a grave given up lets the body be looted", function()
	local w = world()
	w.road = true
	local npc, body, job = start(w)
	run(w, npc, job, 10000)
	T.eq(w.unheld, body:id(), "refused")
	w = world()
	npc, body, job = start(w)
	run(w, npc, job, 25000)
	body.x = 3
	run(w, npc, job, 5000)
	T.eq(w.unheld, body:id(), "moved")
end)

T.test("review 5: a body the game removes leaves nothing behind for a new one with its id", function()
	local w = world()
	local npc, body, job = start(w)
	w.online[body:id()] = nil
	w.cb.server_entity_on_unregister({ id = body:id() })
	T.eq(w.bury.grave_of(body:id()), nil)
	T.ok(not w.bury.is_spared(person(w, "bandit", 0, "new"), nil))
	T.eq(run(w, npc, job, 1000), "body gone")
end)

T.test("review 6: a grave of another level is not near", function()
	local w = world()
	local npc, _, job = start(w)
	run(w, npc, job, 3000)
	T.ok(w.bury.near_grave(vec(0, 0, 0)))
	w.other_gv = 9
	T.ok(not w.bury.near_grave(vec(0, 0, 0)))
end)

T.test("review 8 and 9: who may not go there is not asked; one from the middle of the camp is", function()
	local w = world()
	local npc, _, job = start(w)
	run(w, npc, job, 20000)
	w.bury.leave(npc, job)
	w.now = w.now + 21000
	local other = person(w, "stalker", 100)
	other.kept = true
	T.eq(w.bury.open_job(other, w.now), nil)
	other.kept = nil
	T.ok(w.bury.open_job(other, w.now))
	-- kept off the place beside the body: the grave is not refused
	w = world()
	npc, _, job = start(w)
	npc.kept = true
	T.eq(run(w, npc, job, 10000), "it may not go beside the body")
	T.ok(w.bury.get_grave(1))
end)

T.test("review 10: one that could not get on with a grave is not sent back for 2 minutes; a far one has longer to walk", function()
	local w = world()
	w.no_motion = true
	local npc, _, job = start(w)
	run(w, npc, job, 10000)
	w.now = w.now + 21000
	T.eq(w.bury.open_job(npc, w.now), nil)
	local far = person(w, "stalker", 100)
	local job2 = w.bury.open_job(far, w.now)
	T.ok(job2.walk_until - w.now > 70000)
	w.bury.leave(far, job2)
	w.now = w.now + 100000
	T.ok(w.bury.open_job(npc, w.now))
end)

T.test("the cross comes from behind the hip: not there at first, small, then full size around the hand; gone once the grave has its own", function()
	local w = world()
	local npc, _, job = start(w)
	local seen = {}
	local step = w.bury.step
	w.bury.step = function(...)
		local a, b = step(...)
		local att = npc:get_attachment("cdr_cross")
		if job.act == "set" and job.t0 then seen[#seen + 1] = { t = w.now - job.t0, k = att and att.k, x = att and att.x } end
		return a, b
	end
	T.eq(run(w, npc, job, 200000), "done")
	local first, last
	for i = 1, #seen do
		local e = seen[i]
		if e.k then
			first, last = first or e, e
			T.ok(e.t >= 733)
			if e.t >= 1167 then T.eq(e.k, 1) end
		end
	end
	T.ok(first and first.k < 1)
	T.ok(last.t >= 6700 and last.t < 12000)
	T.eq(npc:get_attachment("cdr_cross"), nil)
end)

return T.run()
