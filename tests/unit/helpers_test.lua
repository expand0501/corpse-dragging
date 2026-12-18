-- Offline tests: who is called for a body, NPCs that may not leave the camp, the loot window, a drag out of time
-- (tools\lua-test.ps1 -Mod corpse-dragging). Fake world: flat ground, one camp at 0 0 (radius 50), drop ring at 80 m.
local T = require("harness")

local V = {}
V.__index = V
function V:set(x, y, z) if type(x) == "table" then x, y, z = x.x, x.y, x.z end self.x, self.y, self.z = x, y, z return self end
function V:distance_to_sqr(o) return (self.x - o.x) ^ 2 + (self.y - o.y) ^ 2 + (self.z - o.z) ^ 2 end
function V:distance_to(o) return math.sqrt(self:distance_to_sqr(o)) end
local function vec(x, y, z) return setmetatable({ x = x or 0, y = y or 0, z = z or 0 }, V) end

local CLSID = { gigant_s = 9, stalker = 1 }

local function world()
	local w = { now = 100000, objects = {}, cb = {}, verts = {}, saved = {} }
	local smart = { position = vec(), npc_info = {}, props = { base = 1 }, name = function() return "camp" end }
	w.smart = smart
	local storage = {}
	w.storage = storage
	local function object(id, x, o)
		o = o or {}
		o.pos = vec(x)
		o.id = function() return id end
		o.name = function() return "obj" .. id end
		o.section = function() return o.sec or "stalker" end
		o.clsid = function() return o.cls or CLSID.stalker end
		o.position = function() return o.pos end
		o.alive = function() return not o.dead end
		o.level_vertex_id = function() return w.vertex(o.pos) end
		o.has_info = function() return false end
		o.best_enemy = function() return nil end
		o.out_restrictions = function() return o.limit and "zone" or "" end
		o.accessible = function(_, v) return not o.limit or w.verts[v]:distance_to(vec()) <= o.limit end
		o.get_physics_shell = function() return {} end
		o.iterate_inventory = function(_, f) if o.loot then f() end end
		o.clear_animations = function() end
		o.get_visual_name = function() return "actors\\stalker_without_motion" end
		w.objects[id], storage[id] = o, { active_scheme = o.scheme }
		return o
	end
	function w.vertex(p)
		w.verts[#w.verts + 1] = vec(p.x, p.y, p.z)
		return #w.verts
	end
	function w.helper(id, x, o) smart.npc_info[id] = {} return object(id, x, o) end
	function w.body(id, x, o)
		o = o or {}
		o.dead = true
		local b = object(id, x, o)
		w.cb.npc_on_death_callback(b)
		return b
	end
	local no = function() return false end
	w.settings = { enabled = true, delay_ms = 60000, drop_distance = 30, max_drags = 2, off_road = false, animation = true, team_giant = true, carry_tiny = true }
	local s = {
		clsid = CLSID, vector = vec, time_global = function() return w.now end,
		db = { actor = object(0, 500), storage = storage },
		level = { object_by_id = function(id) return w.objects[id] end, vertex_id = w.vertex, vertex_position = function(v) return w.verts[v] end },
		IsStalker = function(o) return o.cls ~= CLSID.gigant_s end, IsMonster = function(o) return o.cls == CLSID.gigant_s end,
		IsWounded = no, IsTrader = no, get_object_story_id = no, character_community = function() return "stalker" end,
		xr_danger = { has_danger = no }, xr_conditions = { surge_started = no }, utils_item = { has_quest_item = no },
		se_load_var = function() return true end, axr_task_manager = {}, ui_mutant_loot = {},
		xr_gulag = { get_npc_smart = function() return smart end },
		release_body_manager = { get_release_body_manager = function() return { release_objects_table = {} } end },
		RegisterScriptCallback = function(n, f) w.cb[n] = f end,
		cdr_settings = { get = function() return w.settings end, log = function() end, warn = function() end },
		ini_sys = { r_string_ex = function() end },
		cdr_pull = { stop = function() end, feet_of = function() end, collar_of = function(b) return b:position() end },
		cdr_carry = { stop = function() end }, cdr_route = { cancel = function() end },
		cdr_burn = { is_burning = function() return false end },
	}
	w.bodies = T.load_script("cdr_bodies", s)
	w.bodies.on_game_start()
	s.cdr_bodies = w.bodies
	s.class = function(name) s[name] = {} return function() end end
	s.state_lib = { states = {} }
	w.scheme = T.load_script("cdr_scheme", s)
	-- one check of this NPC's evaluator
	function w.check(npc)
		npc.st = npc.st or { next_check = 0 }
		npc.st.next_check = 0
		return w.scheme.eva_cdr.evaluate({ object = npc, st = npc.st })
	end
	return w
end

T.test("a free NPC takes the body although a zone-limited one is nearer", function()
	local w = world()
	local limited, free = w.helper(1, 5, { limit = 45 }), w.helper(2, 20)
	w.body(10, 0)
	w.now = w.now + 10000
	T.eq(w.check(limited), false)
	T.eq(limited.st.job, nil)
	T.eq(w.check(free), true)
	T.eq(free.st.job.body_id, 10)
end)

T.test("a called zone-limited NPC gives the body back at once", function()
	local w = world()
	local limited, free = w.helper(1, 5, { limit = 45 }), w.helper(2, 20)
	w.body(10, 0)
	w.now = w.now + 10000
	T.eq(w.check(free), false, "the nearer one is called first")
	T.eq(w.check(limited), false)
	T.eq(w.check(free), true)
end)

T.test("every NPC zone-limited: nobody takes the body, each one is asked once in two minutes", function()
	local w = world()
	local a, b = w.helper(1, 5, { limit = 45 }), w.helper(2, 20, { limit = 45 })
	w.body(10, 0)
	w.now = w.now + 10000
	local asked, drops = 0, w.bodies.drop_vertices
	w.bodies.drop_vertices = function(...) asked = asked + 1 return drops(...) end
	for _ = 1, 100 do
		T.eq(w.check(a), false)
		T.eq(w.check(b), false)
		w.now = w.now + 1000
	end
	T.eq(asked, 2)
end)

T.test("drop points of a pair: only where both may go", function()
	local w = world()
	local a, b, limited = w.helper(1, 5), w.helper(2, 8), w.helper(3, 9, { limit = 45 })
	T.eq(#w.bodies.drop_vertices(a, w.smart, vec(), 10, b), 16)
	T.eq(#w.bodies.drop_vertices(a, w.smart, vec(), 10, limited), 0)
end)

T.test("giant: the limited member is kept off, the next pair is formed without it", function()
	local w = world()
	local a, limited, c = w.helper(1, 5), w.helper(2, 8, { limit = 45 }), w.helper(3, 20)
	w.body(10, 0, { cls = CLSID.gigant_s, sec = "gigant" })
	w.now = w.now + 70000
	T.eq(w.check(a), false, "first pair: 1 and 2, no common drop point")
	local pos = vec()
	local vertex, smart = w.vertex(pos), w.smart
	T.ok(vertex)
	local body, _, team = w.bodies.pick(a, smart, w.now)
	T.ok(body and team, "the body is not blocked")
	T.ok(team.member[1] and team.member[3] and not team.member[2])
	T.ok(limited and c)
end)

T.test("giant: a pair with drop points of its own but none in common, the member with fewer is kept off", function()
	local w = world()
	local a, b, c = w.helper(1, 5), w.helper(2, 8), w.helper(3, 20)
	-- both reach the body; a may go east and to the ring's north and south points (9), b only west (7)
	a.accessible = function(_, v) local p = w.verts[v] return p:distance_to(vec()) < 10 or p.x > -10 end
	b.accessible = function(_, v) local p = w.verts[v] return p:distance_to(vec()) < 10 or p.x < -10 end
	w.body(10, 0, { cls = CLSID.gigant_s, sec = "gigant" })
	w.now = w.now + 70000
	T.eq(w.check(a), false, "first pair: 1 and 2, no common drop point")
	local body, _, team = w.bodies.pick(a, w.smart, w.now)
	T.ok(body and team, "the body is not skipped")
	T.ok(team.member[1] and team.member[3] and not team.member[2])
	T.ok(c)
end)

T.test("an NPC on a remark job is no helper, one on a walker job is", function()
	local w = world()
	T.eq(w.bodies.is_idle_helper(w.helper(1, 5, { scheme = "remark" })), false)
	T.eq(w.bodies.is_idle_helper(w.helper(2, 5, { scheme = "walker" })), true)
end)

T.test("a loot window that opens 10 s after the use key protects the body", function()
	local w = world()
	local body = w.body(10, 0)
	w.cb.npc_on_use(body, w.objects[0])
	T.eq(w.bodies.is_open(10, w.now + 1000), true)
	T.eq(w.bodies.is_open(10, w.now + 5000), false)
	w.now = w.now + 10000
	w.cb.ActorMenu_on_mode_changed(4, 0)
	T.eq(w.bodies.is_open(10, w.now + 60000), true)
	w.cb.ActorMenu_on_mode_changed(0, 4)
	T.eq(w.bodies.is_open(10, w.now + 60000), false)
end)

T.test("a use without a window: a stash opened 30 s later does not protect the body", function()
	local w = world()
	local body = w.body(10, 0)
	w.cb.npc_on_use(body, w.objects[0])
	w.now = w.now + 30000
	w.cb.ActorMenu_on_mode_changed(4, 0)
	T.eq(w.bodies.is_open(10, w.now), false)
	w.cb.ActorMenu_on_mode_changed(0, 4)
	T.eq(w.bodies.is_open(10, w.now), false)
	-- and without any window: the use is forgotten once its time is over
	w.cb.npc_on_use(body, w.objects[0])
	T.eq(w.bodies.is_open(10, w.now + 26000), false)
	w.now = w.now + 27000
	w.cb.ActorMenu_on_mode_changed(4, 0)
	T.eq(w.bodies.is_open(10, w.now), false)
end)

T.test("a drag out of time rests 120 s, an interrupted one does not", function()
	for _, late in ipairs({ true, false }) do
		local w = world()
		local npc = w.helper(1, 5)
		w.body(10, 0)
		w.now = w.now + 10000
		T.eq(w.check(npc), true)
		npc.st.job.phase = "drag"
		if late then w.now = npc.st.job.deadline + 1 else npc.best_enemy = function() return {} end end
		T.eq(w.check(npc), false)
		npc.best_enemy = function() return nil end
		w.now = w.now + 5000
		T.eq(w.check(npc), not late)
		w.now = w.now + 120000
		if late then T.eq(w.check(npc), true) end
	end
end)

T.test("giant: a member whose model lacks the drag motion ends the team and is kept off, a lone dragger goes on", function()
	local w = world()
	local a, b, c = w.helper(1, 5), w.helper(2, 8), w.helper(3, 20)
	w.body(10, 0, { cls = CLSID.gigant_s, sec = "gigant" })
	w.now = w.now + 70000
	local body, _, team = w.bodies.pick(a, w.smart, w.now)
	T.ok(body and team and team.member[1] and team.member[2], "first pair: 1 and 2")
	local st = { job = { body_id = 10, team = team, motion = "cdr_drag_pull_0" } }
	T.eq(w.scheme.no_motion(a, st, st.job), true)
	T.eq(st.job, nil)
	T.ok(team.cancelled, "the partner ends too")
	local _, _, next_team = w.bodies.pick(b, w.smart, w.now)
	T.ok(next_team and next_team.member[2] and next_team.member[3] and not next_team.member[1], "next pair without 1, body not skipped")
	T.ok(c)
	local lone = { job = { body_id = 11, motion = "cdr_drag_pull_0" } }
	T.eq(w.scheme.no_motion(b, lone, lone.job), false)
	T.ok(lone.job and lone.job.motion == nil, "backward walk")
end)

return T.run()
