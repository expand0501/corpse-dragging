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
		o.object = function() end
		o.is_talking = function() return o.talks or false end
		o.out_restrictions = function() return o.limit and "zone" or "" end
		o.accessible = function(_, v) return not o.limit or w.verts[v]:distance_to(vec()) <= o.limit end
		o.character_community = function() return "stalker" end
		o.get_physics_shell = function() return {} end
		o.iterate_inventory = function(_, f) if o.loot then f() end end
		o.clear_animations = function() o.anim = nil end
		o.add_animation = function(_, name) if w.motions then o.anim = name end end
		o.animation_count = function() return o.anim and 1 or 0 end
		o.path_type = function() return 1 end
		o.set_dest_level_vertex_id = function(_, v) o.dest = v end
		o.movement_type = function() return 2 end
		o.set_desired_position = function(_, p) o.spot = p end
		o.direction = function() return o.dir or vec(1) end
		o.bone_position = function(_, n) return o.bones and o.bones[n] end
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
	w.settings = { enabled = true, delay_ms = 60000, drop_distance = { base = 30, camp = 30, fire = 30 }, max_drags = 2, off_road = false, animation = true, team_giant = true, carry_tiny = true }
	local s = {
		clsid = CLSID, vector = vec, time_global = function() return w.now end,
		db = { actor = object(0, 500), storage = storage },
		level = { object_by_id = function(id) return w.objects[id] end, vertex_id = w.vertex, vertex_position = function(v) return w.verts[v] end },
		IsStalker = function(o) return o.cls ~= CLSID.gigant_s end, IsMonster = function(o) return o.cls == CLSID.gigant_s end,
		IsWounded = no, IsTrader = no, get_object_story_id = no, character_community = function() return "stalker" end,
		xr_danger = { has_danger = no }, xr_conditions = { surge_started = no }, utils_item = { has_quest_item = no },
		se_load_var = function(id, _, name) return not (name == "death_dropped" and w.unopened == id) end, axr_task_manager = {}, ui_mutant_loot = {},
		xr_gulag = { get_npc_smart = function() return smart end },
		release_body_manager = { get_release_body_manager = function() return { release_objects_table = {} } end },
		RegisterScriptCallback = function(n, f) w.cb[n] = f end, UnregisterScriptCallback = function(n) w.cb[n] = nil end,
		cdr_settings = { get = function() return w.settings end, log = function() end, warn = function() end, can_throw = function() return w.can_throw or false end, can_toss = function() return w.can_toss or false end,
			bone_id = function(o, n) return o.bones and o.bones[n] and 1 or nil end },
		ini_sys = { r_string_ex = function() end },
		cdr_pull = { stop = function() end, stop_all = function() end, feet_of = function() end, collar_of = function(b) return b:position() end },
		cdr_fuel = { start = function(n) w.pours = n:id() end, stop = function() w.pours = nil end },
		cdr_carry = { stop = function() end, stop_all = function() end }, cdr_route = { cancel = function() end },
		cdr_burn = {
			is_burning = function(id) return w.lit == id end,
			on_drop = function(b, roofed) w.on_drop_of = b:id() if w.no_light or roofed then return false, "no", true end return true end,
			start = function(b) w.lit = b:id() w.unlit.forget(b:id()) return 1 end,
			fire_point = function(b) return b:position() end,
			fire_near = function(_, reach) if w.fire_rec and (not w.fire_d or w.fire_d <= reach) then return w.fire_rec end end, -- w.fire_d: the fire's edge from the body
			throw_body = function(b) if w.no_physics then return false, "no physics" end w.threw = b:id() return true, 5 end,
			thrown = function(b) w.thrown = b:id() end,
			burning = function(f) return f ~= nil end,
			bystander = function() return w.crowd == true end,
			near_player = function() return w.player_near == true end,
			let_go = function(b) w.on_drop_of = b:id() end,
			THROW_NEAR = 4,
			fire_of = function(id) if w.lit == id and not w.fire_out then return { x = 1, y = 0, z = 0, r = 1.5 } end end,
			time_left = function() return w.fire_left or 180 end,
			is_waiting = function() return w.waits or false end,
			at_edge = function(p) return w.fire ~= nil and p:distance_to(w.fire) < 2 end,
		},
		cdr_player = { is_held = function(id) return w.held ~= nil and w.held[id] or false end },
		cdr_bury = {
			verdict = function() return w.bury and "bury" or w.settings.burning and "burn" or "leave" end,
			judge = function() return w.bury and "bury" or w.settings.burning and "burn" or "leave" end,
			place_of = function() if w.no_grave then return nil, "no", w.no_grave == "final" end return {}, 1 end,
			grave_of = function(id) return w.grave == id and 1 or nil end,
			near_grave = function(p) return w.grave_at ~= nil and p:distance_to(w.grave_at) < 2.5 end,
			open_job = function() end,
			graves_of = function() return w.graves or {} end,
			will_bury = function(id) return w.to_bury ~= nil and w.to_bury[id] or false end,
			begin = function(n, job) job.phase, job.deadline = "bury", w.now + 100000 w.buries = n:id() end,
			step = function() return w.bury_over ~= nil, w.bury_over end,
			leave = function() w.bury_left = true end,
		},
		ini_file = function() return { section_exist = function() return true end, line_count = function() return 1 end,
			r_line = function() return true, "listed_base", "" end } end,
		simulation_objects = { is_on_the_same_level = function(a, b) return (a.lvl or 1) == (b.lvl or 1) end },
		sim_board = { get_sim_board = function() return { smarts = w.smarts or {} } end },
		state_mgr = { set_state = function(_, name) w.state = name end },
		game_object = { level_path = 1 },
	}
	w.level = s.level
	w.bodies = T.load_script("cdr_bodies", s)
	w.bodies.on_game_start()
	s.cdr_bodies = w.bodies
	s.cdr_row = T.load_script("cdr_row", s)
	s.class = function(name) s[name] = {} return function() end end
	s.state_lib = { states = {} }
	w.toss = T.load_script("cdr_toss", s)
	s.cdr_toss = w.toss
	w.warm = T.load_script("cdr_warm", s)
	s.cdr_warm = w.warm
	-- on_game_start of several scripts would overwrite each other's callbacks here: its own table
	w.unlit = T.load_script("cdr_unlit", setmetatable({ RegisterScriptCallback = function(n, f) w["unlit_" .. n] = f end }, { __index = s }))
	w.unlit.on_game_start()
	s.cdr_unlit = w.unlit
	w.scheme_env = s
	w.scheme = T.load_script("cdr_scheme", s)
	s.cdr_scheme = w.scheme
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

-- an NPC that has just dropped body 10 at x = 1, the NPC at x = 0
local function drop(w, o)
	local npc = w.helper(1, 0, o)
	local body = w.body(10, 1)
	w.settings.burning, w.settings.fire_radius = true, 1.5
	local st = { job = { body_id = 10, phase = "drag", drops = { w.vertex(vec(0)) }, drop_i = 1 } }
	npc.st = st
	w.scheme.dropped(npc, st, st.job, "dropped", w.now)
	if not w.motions then w.now = w.now + 800 end -- turned to the body; no pour motion: goes on at once
	return npc, st, body
end

T.test("lighting: the dragger walks out of the fire, turns to the body, then lights it", function()
	local w = world()
	local npc, st = drop(w)
	T.eq(st.job.phase, "burn")
	w.scheme.burn_step(npc, st, st.job, w.now)
	T.ok(npc.dest and w.verts[npc.dest]:distance_to(vec(1)) >= 2)
	T.eq(w.lit, nil)
	npc.pos = w.verts[npc.dest]
	w.now = w.now + 3000
	w.scheme.burn_step(npc, st, st.job, w.now)
	T.eq(w.lit, nil)
	w.scheme.burn_step(npc, st, st.job, w.now + 1000)
	T.eq(w.lit, 10)
	-- the camp lies across the fire: the dragger walks an arc round it, then its job ends
	local n = 0
	while st.job and n < 20 do
		n = n + 1
		w.now = w.now + 1000
		w.scheme.burn_step(npc, st, st.job, w.now)
		if st.job and npc.dest then
			local d = w.verts[npc.dest]
			T.ok(math.sqrt((d.x - 1) ^ 2 + d.z ^ 2) >= 4.0, "every point of the way keeps out of the fire")
			npc.pos = d
		end
	end
	T.eq(st.job, nil)
end)

-- run 20261218-220407: after the match the dragger walked its own route through the fire; now it walks round it
T.test("lighting: with the camp in the open it walks home, not round", function()
	local w = world()
	w.smart.position = vec(-12)
	local npc, st = drop(w)
	w.scheme.burn_step(npc, st, st.job, w.now)
	npc.pos = w.verts[npc.dest]
	w.now = w.now + 3000
	w.scheme.burn_step(npc, st, st.job, w.now)
	w.scheme.burn_step(npc, st, st.job, w.now + 1000)
	T.eq(w.lit, 10)
	w.scheme.burn_step(npc, st, st.job, w.now + 1000)
	T.ok(st.job and st.job.route and st.job.route.home, "straight home")
	T.ok(w.verts[npc.dest]:distance_to(vec(-12)) < 0.5, "to the camp point")
	npc.pos = vec(-9)
	w.scheme.burn_step(npc, st, st.job, w.now + 2000)
	T.eq(st.job, nil)
end)

T.test("lighting: not clear in 10 s, no way out, the player opens the body: not lit", function()
	local w = world()
	local npc, st = drop(w)
	w.scheme.burn_step(npc, st, st.job, w.now)
	w.scheme.burn_step(npc, st, st.job, w.now + 10001)
	T.eq(st.job, nil)
	w = world()
	npc, st = drop(w, { limit = 0.5 })
	w.scheme.burn_step(npc, st, st.job, w.now)
	T.eq(st.job, nil)
	w = world()
	local body
	npc, st, body = drop(w)
	w.cb.npc_on_use(body, w.objects[0])
	w.scheme.burn_step(npc, st, st.job, w.now)
	T.eq(st.job, nil)
	T.eq(w.lit, nil)
end)

T.test("pouring: turns, pours 6 s, walks out, throws the match, the fire starts 2.3 s into that motion", function()
	local w = world()
	w.motions = true
	local npc, st = drop(w)
	local function step(ms) w.now = w.now + ms if st.job then w.scheme.burn_step(npc, st, st.job, w.now) end end
	step(700)
	T.eq(npc.anim, nil)
	step(100)
	T.eq(npc.anim, "cdr_pour_0")
	T.eq(w.pours, 1)
	step(5900)
	T.eq(npc.anim, "cdr_pour_0")
	step(100)
	T.eq(npc.anim, nil)
	T.eq(w.pours, nil)
	T.eq(w.state, "walk_noweap")
	npc.pos = w.verts[npc.dest]
	step(3000)
	step(1000)
	T.eq(npc.anim, "cdr_light_0")
	step(2200)
	T.eq(w.lit, nil)
	step(100)
	T.eq(w.lit, 10)
	T.ok(st.job, "the motion plays to its end")
	step(430)
	T.ok(st.job and st.job.lit, "then it walks round the fire")
	for _ = 1, 20 do
		if st.job and npc.dest then npc.pos = w.verts[npc.dest] end
		step(1000)
	end
	T.eq(st.job, nil)
end)

T.test("pouring: the player opens the body: can away, motion off, not lit", function()
	local w = world()
	w.motions = true
	local npc, st, body = drop(w)
	w.scheme.burn_step(npc, st, st.job, w.now + 800)
	T.eq(w.pours, 1)
	w.cb.npc_on_use(body, w.objects[0])
	w.scheme.burn_step(npc, st, st.job, w.now + 900)
	T.eq(st.job, nil)
	T.eq(w.pours, nil)
	T.eq(npc.anim, nil)
	T.eq(w.lit, nil)
end)

T.test("a drop that needs no lighting ends the job; switch off too", function()
	local w = world()
	w.no_light = true
	local _, st = drop(w)
	T.eq(st.job, nil)
	w = world()
	local npc = w.helper(1, 0)
	w.body(10, 1)
	st = { job = { body_id = 10, phase = "drag", drops = { w.vertex(vec(0)) }, drop_i = 1 } }
	w.scheme.dropped(npc, st, st.job, "dropped", w.now)
	T.eq(st.job, nil)
end)

T.test("burying (1.4.0): the dragger goes on with phase bury, is not lit; over or interrupted: the grave is left, the body free", function()
	for _, over in ipairs({ "done", false }) do
		local w = world()
		w.bury = true
		w.settings.burning = true
		local npc = w.helper(1, 0)
		w.body(10, 1)
		local st = { job = { body_id = 10, phase = "drag", drops = { w.vertex(vec(0)) }, drop_i = 1 } }
		w.scheme.dropped(npc, st, st.job, "dropped", w.now)
		T.eq(w.buries, 1)
		T.eq(st.job.phase, "bury")
		w.scheme.bury_step(npc, st, st.job, w.now)
		T.ok(st.job ~= nil, "still digging")
		w.bury_over = over or "interrupted"
		w.scheme.bury_step(npc, st, st.job, w.now)
		T.eq(st.job, nil)
		T.ok(w.bury_left)
		T.eq(w.lit, nil)
	end
end)

T.test("burying (1.4.0): no fire to throw it on; the drop point is on soft ground, away from other graves; a body with a grave is left alone", function()
	local w = world()
	w.level.pick_material = function(p) return p.x > 0 and "materials\\asphalt" or "materials\\earth" end
	local npc = w.helper(1, 0)
	local b = w.body(10, 1)
	local first = w.bodies.drop_vertices(npc, w.smart, b:position(), 10, nil, true)[1]
	T.ok(w.verts[first].x <= 0, "soft ground although the option is off")
	w.grave_at = w.verts[first]
	local other = w.bodies.drop_vertices(npc, w.smart, b:position(), 10, nil, true)[1]
	T.ok(w.verts[other].x <= 0 and w.verts[other]:distance_to(w.grave_at) >= 2.5)
	w.now = w.now + 100000
	T.ok(w.bodies.check_body(npc, w.smart, b, w.now) ~= nil)
	w.grave = 10
	T.eq(w.bodies.check_body(npc, w.smart, b, w.now), nil)
end)

T.test("1.5.0: the next grave of a camp lies beside the first one, not on it; no graves: the usual drop points", function()
	local w = world()
	local npc, b = w.helper(1, 0), w.body(10, 1)
	local usual, none = w.bodies.drop_vertices(npc, w.smart, b:position(), 10, nil, true)
	T.eq(none, 0)
	local out = w.verts[usual[1]] -- the first grave: at a usual drop point, its length away from the camp
	local l = math.sqrt(out.x ^ 2 + out.z ^ 2)
	local g = { x = out.x, y = 0, z = out.z, yaw = math.atan2(-out.x / l, out.z / l), stage = 8 }
	w.graves = { g }
	local function middle(v) -- where the body comes to rest, 1.6 m behind its dragger
		local p, bp = w.verts[v], b:position()
		local dx, dz = p.x - bp.x, p.z - bp.z
		local d = math.sqrt(dx * dx + dz * dz)
		return p.x - dx / d * 1.6, p.z - dz / d * 1.6
	end
	for n = 1, 4 do -- one after the other: every one keeps off all before it, and near them
		local list, row = w.bodies.drop_vertices(npc, w.smart, b:position(), 10, nil, true)
		T.ok(row >= 1, "a place beside them")
		T.ok(#list > row, "the usual points are still there")
		local x, z = middle(list[1])
		local near = 1e9
		for _, o in ipairs(w.graves) do near = math.min(near, math.sqrt((o.x - x) ^ 2 + (o.z - z) ^ 2)) end
		T.ok(near > 2.3 and near < 4.5, "grave " .. n + 1 .. " is " .. near .. " m from the next one")
		if n == 1 then T.ok(math.abs((x - g.x) * out.x / l + (z - g.z) * out.z / l) < 0.6, "beside it, not at its end") end
		w.graves[#w.graves + 1] = { x = x, y = 0, z = z, yaw = g.yaw, stage = 8 }
	end
	-- two bodies dragged out at once: the second goes beside the end of the first drag
	w.graves, w.to_bury = {}, { [11] = true }
	w.bodies.reserve_drop(11, usual[1])
	local list, row = w.bodies.drop_vertices(npc, w.smart, b:position(), 10, nil, true)
	T.ok(row >= 1)
	local x, z = middle(list[1])
	local ox, oz = middle(usual[1]) -- (review: the end of the first drag was taken for the middle of its grave, 1.6 m off)
	local d = math.sqrt((ox - x) ^ 2 + (oz - z) ^ 2)
	T.ok(d > 2.3 and d < 4.5, "distance " .. d)
	w.to_bury = nil
	local _, r = w.bodies.drop_vertices(npc, w.smart, b:position(), 10, nil, true)
	T.eq(r, 0, "a body that is burned is no neighbour")
	T.ok(w.scheme.arrive_dist({ to_grave = true, drop_i = 1 }) < 1 and w.scheme.arrive_dist({ drop_i = 1 }) > 2)
end)

T.test("lighting a giant: waits for the other helper to leave the fire", function()
	local w = world()
	local npc, st = drop(w)
	local mate = w.helper(2, 1.5)
	st.job.mate = 2
	npc.pos = vec(-3)
	w.scheme.burn_step(npc, st, st.job, w.now)
	w.scheme.burn_step(npc, st, st.job, w.now + 2000)
	T.eq(w.lit, nil)
	mate.pos = vec(9)
	w.scheme.burn_step(npc, st, st.job, w.now + 3000)
	T.eq(w.lit, 10)
end)

T.test("a fire near the drop point ends the drag at its edge, one far from it does not", function()
	local w = world()
	w.fire = vec(10)
	T.eq(w.scheme.at_fire(vec(9), w.vertex(vec(12))), true)
	T.eq(w.scheme.at_fire(vec(9), w.vertex(vec(60))), false)
	T.eq(w.scheme.at_fire(vec(5), w.vertex(vec(8))), false)
end)

T.test("drop points: roofed ones last, a tree is no roof, one ray per point, none with burning off", function()
	local w = world()
	local rays = 0
	w.level.pick_material = function(p)
		rays = rays + 1
		return p.x > 10 and "materials\\concrete" or p.x < -10 and "materials\\tree_trunk" or "$null"
	end
	-- one vertex id per place, as in the game
	local ids, new = {}, w.level.vertex_id
	w.level.vertex_id = function(p)
		local key = math.floor(p.x + 0.5) .. ":" .. math.floor(p.z + 0.5)
		ids[key] = ids[key] or new(p)
		return ids[key]
	end
	local a = w.helper(1, 5)
	w.bodies.drop_vertices(a, w.smart, vec(40), 10)
	T.eq(rays, 0)
	w.settings.burning = true
	local list = w.bodies.drop_vertices(a, w.smart, vec(40), 10)
	T.eq(#list, 16)
	T.ok(w.verts[list[1]].x < 10 and w.verts[list[16]].x > 10)
	T.eq(rays, 16)
	w.bodies.drop_vertices(a, w.smart, vec(40), 10)
	T.eq(rays, 16)
	T.eq(#w.bodies.open_drops(list), 9)
	T.eq(rays, 16)
end)

local function thrower(w)
	local npc = w.helper(1, 5)
	w.body(10, 0)
	w.settings.burning, w.settings.throw_radius, w.settings.fire_radius = true, 15, 1.5
	w.can_throw, w.fire_rec = true, { x = 82, y = 0, z = 0, r = 1.5 }
	w.now = w.now + 10000
	T.eq(w.check(npc), true)
	return npc, npc.st.job
end

T.test("throwing: a light body is dragged to the edge of a fire near its drop point, then thrown, nobody lights it", function()
	local w = world()
	local npc, job = thrower(w)
	T.eq(job.throw, true)
	T.ok(w.scheme.arrive_dist(job) < 1, "dragged right to the edge, not 2.5 m short of it (run 20261219-020626)")
	T.eq(w.scheme.arrive_dist({ drop_i = 1 }), 2.5)
	local p = w.verts[job.drops[1]]
	local d = math.sqrt((p.x - 82) ^ 2 + p.z ^ 2)
	T.ok(d > 2.1 and d < 3.5, "the point lies just outside the fire, on the body's side")
	T.ok(p.x < 82)
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.eq(w.threw, 10)
	T.eq(w.thrown, 10)
	T.eq(w.lit, nil)
	T.eq(npc.st.job, nil)
end)

T.test("throwing: no fire near, a body that may not be thrown: the drop point stays; the fire gone at the drop: lit as usual", function()
	local w = world()
	local npc = w.helper(1, 5)
	w.body(10, 0)
	w.settings.burning, w.settings.throw_radius = true, 15
	w.now = w.now + 10000
	w.can_throw = false
	w.fire_rec = { x = 82, y = 0, z = 0, r = 1.5 }
	T.eq(w.check(npc), true)
	T.eq(npc.st.job.throw, nil) -- heavy body or switch off
	local w2 = world()
	local npc2, job2 = thrower(w2)
	w2.fire_rec = nil -- burnt out meanwhile
	w2.scheme.dropped(npc2, npc2.st, job2, "dropped", w2.now)
	T.eq(w2.threw, nil)
	T.eq(npc2.st.job.phase, "burn")
	local w3 = world()
	local npc3, job3 = thrower(w3)
	w3.no_physics = true
	w3.scheme.dropped(npc3, npc3.st, job3, "dropped", w3.now)
	T.eq(w3.thrown, nil)
	T.eq(npc3.st.job.phase, "burn")
end)

-- One NPC throws a light body with a motion (2026-12-19). The fire is at x = 82; the dog lies along x, head toward the fire.
local function lay_dog(b, x)
	local function at(s, y) return vec(x + s, y or 0.12, 0) end
	b.bones = { bip01_pelvis = at(-0.35), bip01_spine = at(-0.26), bip01_spine1 = at(-0.08), bip01_spine2 = at(0.11), bip01_head = at(0.35) }
	local parts = {}
	for n, p in pairs(b.bones) do
		local e = { n = n, p = p, v = vec(), f = vec() }
		e.global_transform = function() return { c = e.p } end
		e.get_mass = function() return 5 end
		e.get_linear_vel = function(_, o) o:set(e.v) end
		e.apply_force = function(_, fx, fy, fz) e.f:set(fx, fy, fz) end
		parts[#parts + 1] = e
	end
	b.parts = parts
	b.get_physics_shell = function() return { get_elements_number = function() return #parts end, get_element_by_order = function(_, i) return parts[i + 1] end } end
end

local function heaver(w)
	local npc, job = thrower(w)
	w.motions = true
	npc.pos = vec(79.8)
	lay_dog(w.objects[10], 79)
	w.objects[10].pos = vec(79)
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.eq(job.phase, "heave")
	return npc, job
end

T.test("throwing: the NPC stands beside the light body, takes it in both hands, throws it at 2.2 s, nothing runs afterwards", function()
	local w = world()
	local npc, job = heaver(w)
	T.eq(w.threw, nil)
	w.scheme.heave_step(npc, npc.st, job, w.now)
	T.ok(npc.spot and math.abs(npc.spot.z) > 0.4 and math.abs(npc.spot.x - 78.88) < 0.05, "beside the middle of the back")
	npc.pos, npc.dir = vec(npc.spot.x, 0, npc.spot.z), vec(1)
	w.scheme.heave_step(npc, npc.st, job, w.now)
	T.eq(npc.anim, nil, "not before it faces the body")
	npc.dir = vec(0, 0, npc.spot.z > 0 and -1 or 1)
	w.scheme.heave_step(npc, npc.st, job, w.now)
	T.eq(npc.anim, npc.dir.z > 0 and "cdr_heave_r_0" or "cdr_heave_l_0")
	local b = w.objects[10]
	local function run(ms)
		for _ = 1, ms / 10 do
			w.now = w.now + 10
			if w.cb.actor_on_update then w.cb.actor_on_update() end
			for _, e in ipairs(b.parts) do
				e.v:set(e.v.x + e.f.x * 0.01 / 5, e.v.y + e.f.y * 0.01 / 5 - 0.1962, e.v.z + e.f.z * 0.01 / 5)
				e.p:set(e.p.x + e.v.x * 0.01, e.p.y + e.v.y * 0.01, e.p.z + e.v.z * 0.01)
				if e.p.y < 0.1 then e.p.y, e.v.y = 0.1, 0 end
				e.f:set(0, 0, 0)
			end
		end
	end
	run(1900)
	local at = {}
	for _, e in ipairs(b.parts) do at[e.n] = e.p end
	for _, n in ipairs({ "bip01_pelvis", "bip01_spine1", "bip01_spine2" }) do T.ok(at[n].y > 0.6 and at[n].y < 0.85, n .. " at " .. at[n].y) end
	T.ok(at.bip01_spine2.x - at.bip01_pelvis.x > 0.4, "the head still points to the fire")
	T.eq(w.threw, nil)
	run(400)
	T.eq(w.threw, 10)
	w.scheme.heave_step(npc, npc.st, job, w.now)
	T.eq(w.thrown, 10)
	T.eq(w.cb.actor_on_update, nil)
	T.ok(npc.anim, "the arms follow through")
	w.now = w.now + 1400
	w.scheme.heave_step(npc, npc.st, job, w.now)
	T.eq(npc.st.job, nil) T.eq(npc.anim, nil) T.eq(npc.spot, nil) T.eq(w.lit, nil)
end)

T.test("throwing: place not reached = thrown without the motion; interrupted or opened in mid-throw = let go", function()
	local w = world()
	local npc, job = heaver(w)
	w.now = w.now + 12100
	w.scheme.heave_step(npc, npc.st, job, w.now)
	T.eq(w.threw, 10) T.eq(npc.st.job, nil) T.eq(npc.anim, nil)
	for _, opened in ipairs({ false, true }) do
		local w2 = world()
		local n2, j2 = heaver(w2)
		n2.pos, n2.dir = vec(j2.spot.x, 0, j2.spot.z), vec(j2.spot.fx, 0, j2.spot.fz)
		w2.scheme.heave_step(n2, n2.st, j2, w2.now)
		T.ok(n2.anim) T.ok(w2.cb.actor_on_update)
		if opened then
			w2.cb.npc_on_use(w2.objects[10], w2.objects[0])
			w2.scheme.heave_step(n2, n2.st, j2, w2.now)
		else
			n2.best_enemy = function() return {} end
			w2.check(n2)
		end
		T.eq(n2.st.job, nil) T.eq(n2.anim, nil) T.eq(w2.threw, nil)
		T.eq(w2.cb.actor_on_update, nil)
	end
end)

T.test("throwing: a small body is flung out of the hand, facing the fire; a model without the motion puts it down", function()
	local w = world()
	local npc, job = thrower(w)
	w.motions, job.tiny, job.phase = true, true, "carry"
	npc.pos, npc.dir = vec(79.6), vec(-1)
	local body = w.objects[10]
	body.pos = vec(79.6)
	T.eq(w.scheme.fling_begin(npc, job, body, w.now), true)
	T.eq(job.phase, "fling")
	w.scheme.fling_step(npc, npc.st, job, body, npc.pos, w.now)
	T.eq(npc.anim, nil)
	npc.dir = vec(1)
	w.scheme.fling_step(npc, npc.st, job, body, npc.pos, w.now)
	T.eq(npc.anim, "cdr_fling_0")
	w.now = w.now + 500
	w.scheme.fling_step(npc, npc.st, job, body, npc.pos, w.now)
	T.eq(w.threw, nil)
	w.now = w.now + 450
	w.scheme.fling_step(npc, npc.st, job, body, npc.pos, w.now)
	T.eq(w.threw, 10) T.eq(w.thrown, 10) T.ok(job.flung > w.now)
	local w2 = world()
	local n2, j2 = thrower(w2)
	j2.tiny, j2.phase = true, "carry"
	n2.pos, n2.dir = vec(79.6), vec(1)
	w2.scheme.fling_begin(n2, j2, w2.objects[10], w2.now)
	w2.scheme.fling_step(n2, n2.st, j2, w2.objects[10], n2.pos, w2.now)
	T.eq(j2.phase, "carry")
	T.eq(w2.scheme.fling_begin(n2, j2, w2.objects[10], w2.now), false)
end)

-- Step 6: a heavy body is tossed by two NPCs. The fire is at x = 82; the body lies side-on to it (along z), head toward +z.
local LIMBS = { upperarm = { 0.17, 0.5 }, forearm = { 0.3, 0.3 }, hand = { 0.3, 0.05 }, thigh = { 0.1, 0 }, calf = { 0.1, -0.45 }, foot = { 0.1, -0.9 } }
local function lay(b, x, turn)
	local c, sn = math.cos(turn or 0), math.sin(turn or 0)
	local function at(sx, z) return vec(x + sx * c + z * sn, 0.1, z * c - sx * sn) end
	b.bones = { bip01_pelvis = at(0, 0), bip01_spine = at(0, 0.1), bip01_spine1 = at(0, 0.25), bip01_spine2 = at(0, 0.38), bip01_neck = at(0, 0.55), bip01_head = at(0, 0.65) }
	for n, p in pairs(LIMBS) do
		b.bones["bip01_l_" .. n], b.bones["bip01_r_" .. n] = at(-p[1], p[2]), at(p[1], p[2])
	end
	local parts = {}
	for n, p in pairs(b.bones) do
		local e = { n = n, p = p, v = vec(), f = vec() }
		e.global_transform = function() return { c = e.p } end
		e.get_mass = function() return 5 end
		e.get_linear_vel = function(_, o) o:set(e.v) end
		e.apply_force = function(_, fx, fy, fz) e.f:set(fx, fy, fz) end
		parts[#parts + 1] = e
	end
	b.parts = parts
	b.get_physics_shell = function() return { get_elements_number = function() return #parts end, get_element_by_order = function(_, i) return parts[i + 1] end } end
end

local function tosser(w, with_helper, turn)
	local npc = w.helper(1, 5)
	w.body(10, 0)
	w.now = w.now + 10000
	w.motions, w.settings.burning, w.settings.throw_radius = true, true, 15
	w.settings.toss_radius, w.settings.toss_wait_ms = 25, 20000
	w.can_throw, w.can_toss, w.fire_rec = false, true, { x = 82, y = 0, z = 0, r = 1.5 }
	lay(w.objects[10], 0)
	T.eq(w.check(npc), true)
	local job = npc.st.job
	T.eq(job.throw, true)
	T.ok(job.toss.from and job.toss.to, "a last leg beside the fire")
	T.eq(job.drops[1], job.toss.to)
	w.objects[10].pos = vec(79.4)
	lay(w.objects[10], 79.4, turn)
	npc.pos = vec(79.4, 0, 1)
	local mate
	if with_helper then mate = w.helper(2, 75) end
	return npc, job, mate
end

-- frames of 10 ms without joints: gravity and the forces of cdr_toss
local function play(w, ms)
	local b = w.objects[10]
	for _ = 1, ms / 10 do
		w.now = w.now + 10
		if w.cb.actor_on_update then w.cb.actor_on_update() end
		for _, e in ipairs(b.parts) do
			e.v:set(e.v.x + e.f.x * 0.01 / 5, e.v.y + e.f.y * 0.01 / 5 - 0.1962, e.v.z + e.f.z * 0.01 / 5)
			e.p:set(e.p.x + e.v.x * 0.01, e.p.y + e.v.y * 0.01, e.p.z + e.v.z * 0.01)
			if e.p.y < 0.1 then e.p.y, e.v.y = 0.1, 0 end
			e.f:set(0, 0, 0)
		end
	end
end

T.test("tossing: the last leg of the drag runs beside the fire, outside it, and lays the body side-on", function()
	local w = world()
	local _, job = tosser(w, false)
	local a, b = w.level.vertex_position(job.toss.from), w.level.vertex_position(job.toss.to)
	local l = a:distance_to(b)
	local near = math.abs((b.x - a.x) * (a.z - 0) - (a.x - 82) * (b.z - a.z)) / l
	T.ok(l > 2.5 and near > 2.4 and near < 2.8, "leg " .. l .. " m, " .. near .. " m from the fire")
	local goal, done = w.scheme.toss_leg(job, vec(60))
	T.eq(goal, job.toss.from) T.eq(done, nil)
	goal = w.scheme.toss_leg(job, a)
	T.eq(goal, job.toss.to)
	local _, there = w.scheme.toss_leg(job, b)
	T.eq(there, true)
end)

T.test("tossing: both walk to their ends, play mirrored motions together, the body hangs in the hands and is thrown at 5 s", function()
	local w = world()
	local npc, job, mate = tosser(w, true)
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.eq(job.phase, "toss")
	T.eq(w.check(mate), true)
	local mj = mate.st.job
	T.eq(mj.phase, "toss_help")
	w.scheme.help_step(mate, mate.st, mj, w.now)
	w.scheme.toss_step(npc, npc.st, job, w.now)
	-- the dragger stands up to CUT_MAX (0.45 m) nearer: this body's wrists lie at its sides, not stretched past its head
	T.ok(npc.spot.z > 0.85 and mate.spot.z < -1.1, "dragger beyond the head (arms bent), helper beyond the feet")
	npc.pos, mate.pos = vec(npc.spot.x, 0, npc.spot.z), vec(mate.spot.x, 0, mate.spot.z)
	npc.dir, mate.dir = vec(0, 0, -1), vec(0, 0, -1)
	w.scheme.help_step(mate, mate.st, mj, w.now)
	w.scheme.toss_step(npc, npc.st, job, w.now)
	T.eq(npc.anim, nil, "not before the helper faces the body")
	mate.dir = vec(0, 0, 1)
	w.scheme.help_step(mate, mate.st, mj, w.now)
	w.scheme.toss_step(npc, npc.st, job, w.now)
	w.scheme.help_step(mate, mate.st, mj, w.now)
	T.eq(npc.anim, "cdr_toss_l_0", "facing -z, the fire at +x is on the left")
	T.eq(mate.anim, "cdr_toss_r_0")
	play(w, 3000)
	for _, e in ipairs(w.objects[10].parts) do
		if e.n ~= "bip01_head" then T.ok(e.p.y > 0.55 and e.p.y < 0.95, e.n .. " at " .. e.p.y) end
	end
	T.eq(w.threw, nil)
	w.scheme.toss_step(npc, npc.st, job, w.now)
	play(w, 2100)
	T.eq(w.threw, 10)
	w.scheme.toss_step(npc, npc.st, job, w.now)
	w.scheme.help_step(mate, mate.st, mj, w.now)
	T.eq(w.thrown, 10)
	T.eq(w.cb.actor_on_update, nil, "nothing runs per frame after the throw")
	T.ok(npc.anim and mate.anim, "the arms follow through")
	w.now = w.now + 1300
	w.scheme.toss_step(npc, npc.st, job, w.now)
	w.scheme.help_step(mate, mate.st, mj, w.now)
	T.eq(npc.st.job, nil) T.eq(mate.st.job, nil)
	T.eq(npc.anim, nil) T.eq(mate.anim, nil)
	T.eq(npc.spot, nil) T.eq(mate.spot, nil)
	T.eq(w.lit, nil)
	T.eq(w.on_drop_of, nil, "a thrown body is not offered to the fire again")
end)

T.test("tossing: the helper is called away in mid-swing, or the player opens the body: let go and lit, or left alone", function()
	for _, opened in ipairs({ false, true }) do
		local w = world()
		local npc, job, mate = tosser(w, true)
		w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
		w.check(mate)
		local t = w.bodies.toss_get(10)
		npc.pos, mate.pos = vec(t.a.x, 0, t.a.z), vec(t.b.x, 0, t.b.z)
		npc.dir, mate.dir = vec(0, 0, -1), vec(0, 0, 1)
		w.scheme.help_step(mate, mate.st, mate.st.job, w.now)
		w.scheme.toss_step(npc, npc.st, job, w.now)
		w.scheme.help_step(mate, mate.st, mate.st.job, w.now)
		play(w, 2000)
		if opened then w.cb.npc_on_use(w.objects[10], w.objects[0]) else mate.best_enemy = function() return {} end w.check(mate) end
		w.scheme.toss_step(npc, npc.st, job, w.now)
		T.eq(w.cb.actor_on_update, nil, "the body is let go")
		if opened then T.eq(npc.st.job, nil) else T.eq(job.phase, "burn") T.eq(mate.anim, nil) end
		if opened then w.scheme.help_step(mate, mate.st, mate.st.job, w.now) T.eq(mate.st.job, nil) T.eq(mate.anim, nil) end
		T.eq(w.threw, nil)
	end
end)

T.test("tossing: no helper, none in time, or a body that points at the fire: lit as usual", function()
	local w = world()
	local npc, job = tosser(w, false)
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.eq(job.phase, "burn")
	local w2 = world()
	local npc2, job2 = tosser(w2, true)
	w2.scheme.dropped(npc2, npc2.st, job2, "dropped", w2.now)
	T.eq(job2.phase, "toss")
	w2.now = w2.now + 21000
	w2.scheme.toss_step(npc2, npc2.st, job2, w2.now)
	T.eq(job2.phase, "burn")
	T.eq(w2.threw, nil)
	local w3 = world()
	local npc3, job3 = tosser(w3, true, math.pi / 2)
	w3.scheme.dropped(npc3, npc3.st, job3, "dropped", w3.now)
	T.eq(job3.phase, "burn")
	T.eq(w3.bodies.toss_get(10), nil)
end)

-- Warming hands (step 7) ---------------------------------------------------------------------------------------------

-- NPC 1 has lit body 10 (fire at x = 1, radius 1.5); st.job is in the phase that follows the match
local function lighter(w, guests)
	w.settings.warm_hands, w.settings.warm_guests = true, guests
	w.motions = true
	local npc, st = drop(w)
	w.storage[1].active_section = "walker@a"
	local function step(ms) w.now = w.now + ms if st.job then w.scheme.burn_step(npc, st, st.job, w.now) end end
	step(800)
	step(6000)
	npc.pos = w.verts[npc.dest]
	step(3000)
	step(1000)
	step(2300)
	T.eq(w.lit, 10)
	step(430)
	return npc, st
end

local function warm(w, npc, ms) w.now = w.now + ms if npc.st.job and npc.st.job.phase == "warm" then w.scheme.warm_step(npc, npc.st, npc.st.job, w.now) end end

T.test("warming: the NPC that lit the body stays 20-90 s with the motion, then walks round the fire", function()
	local w = world()
	local npc, st = lighter(w, 0)
	T.eq(st.job.phase, "warm")
	warm(w, npc, 10)
	T.eq(npc.anim, nil)
	local job = st.job
	T.ok(job.warm_until - w.now >= 20000 and job.warm_until - w.now <= 90000)
	warm(w, npc, 1000)
	T.eq(npc.anim, "cdr_warm_0")
	npc.anim = nil -- the cycle is over: it starts again
	warm(w, npc, 10)
	T.eq(npc.anim, "cdr_warm_0")
	w.now = job.warm_until
	warm(w, npc, 300)
	T.eq(npc.anim, nil)
	T.eq(st.job.phase, "burn")
	w.scheme.burn_step(npc, st, st.job, w.now)
	T.ok(st.job.route, "walks round, does not warm its hands again")
	T.eq(next(w.warm.at_fire(10)), nil)
end)

T.test("warming: switch off = straight home; switched off, the fire out or another job of its own = it ends", function()
	local w = world()
	w.settings.warm_hands = false
	local npc, st = drop(w)
	w.scheme.burn_step(npc, st, st.job, w.now)
	npc.pos = w.verts[npc.dest]
	w.now = w.now + 3000
	w.scheme.burn_step(npc, st, st.job, w.now)
	w.scheme.burn_step(npc, st, st.job, w.now + 1000)
	w.scheme.burn_step(npc, st, st.job, w.now + 1001)
	T.ok(st.job.phase == "burn" and st.job.route)
	for _, change in ipairs({ function(x) x.settings.warm_hands = false end, function(x) x.fire_out = true end,
		function(x) x.storage[1].active_section = "walker@b" end, function(x) x.fire = x.objects[1].pos end }) do
		w = world()
		npc, st = lighter(w, 0)
		warm(w, npc, 10)
		warm(w, npc, 1000)
		T.eq(npc.anim, "cdr_warm_0")
		change(w)
		warm(w, npc, 300)
		T.eq(st.job, nil)
		T.eq(npc.anim, nil)
	end
end)

T.test("warming: guests: the nearest free ones, at most N, no guard, each at its own place, each once", function()
	local w = world()
	local far, guard = w.helper(5, 40), w.helper(6, 3)
	w.storage[6].section_logic = "logic@camp_guard_1_walk"
	local a, b, c = w.helper(2, 8), w.helper(3, 9), w.helper(4, 15)
	local npc, st = lighter(w, 2)
	warm(w, npc, 10)
	for _, n in ipairs({ a, b, c, far, guard }) do w.check(n) end
	T.ok(a.st.job and a.st.job.phase == "warm" and b.st.job and b.st.job.phase == "warm")
	T.eq(c.st.job, nil)
	T.eq(far.st.job, nil)
	T.eq(guard.st.job, nil)
	local at = w.warm.at_fire(10)
	T.ok(at[2]:distance_to(at[3]) >= 1.1 and at[1]:distance_to(at[2]) >= 1.1 and at[1]:distance_to(at[3]) >= 1.1)
	T.ok(at[2]:distance_to(vec(1)) >= 2.7)
	warm(w, a, 10)
	T.eq(a.st.job.warm_at, nil)
	T.ok(w.verts[a.dest]:distance_to(at[2]) < 0.01)
	a.pos = vec(at[2].x, 0, at[2].z)
	warm(w, a, 300)
	T.ok(a.st.job.warm_at)
	w.now = a.st.job.warm_until
	warm(w, a, 300)
	if a.st.job then w.scheme.burn_step(a, a.st, a.st.job, w.now) end
	a.st.job = nil
	warm(w, npc, 5000)
	w.check(a)
	w.check(c)
	T.eq(a.st.job, nil, "comes once")
	T.eq(c.st.job, nil, "two guests were there already")
	T.eq(st.job.phase, "warm")
end)

T.test("warming: a call nobody takes goes to the next one; a place not reached in 30 s + the way is given up", function()
	local w = world()
	local a, b = w.helper(2, 8), w.helper(3, 9)
	local npc = lighter(w, 1)
	warm(w, npc, 10)
	w.now = w.now + 6100
	w.check(a)
	T.eq(a.st.job, nil)
	warm(w, npc, 10)
	w.check(b)
	T.eq(b.st.job.phase, "warm")
	warm(w, b, 30100 + 9 / 0.7 * 1000)
	T.eq(b.st.job, nil)
end)

T.test("warming: it holds no drag slot; a body to drag takes it away from the fire; combat ends it", function()
	local w = world()
	w.settings.max_drags, w.settings.delay_ms = 1, 0
	local npc, st = lighter(w, 0)
	warm(w, npc, 10)
	warm(w, npc, 1000)
	T.eq(w.check(npc), true)
	T.eq(st.job.phase, "warm")
	w.body(11, 6)
	w.now = w.now + 6000
	st.job.warm_until = w.now + 20000
	T.eq(w.check(npc), true)
	T.eq(st.job.body_id, 11)
	T.eq(st.job.phase, "approach")
	T.eq(npc.anim, nil)
	T.eq(next(w.warm.at_fire(10)), nil)
	w = world()
	npc, st = lighter(w, 0)
	warm(w, npc, 10)
	npc.best_enemy = function() return {} end
	T.eq(w.check(npc), false)
	T.eq(st.job, nil)
	T.eq(next(w.warm.at_fire(10)), nil)
end)


-- Review 2026-12-19 fixes ---------------------------------------------------------------------------------------------

T.test("review 1: a body that is claimed (held for a toss or throw) does not catch fire from a fire beside it", function()
	local w = world()
	w.helper(1, 5)
	local b = w.body(10, 0)
	T.eq(w.bodies.may_burn(b, w.now), true)
	w.bodies.claim(10, 1)
	T.eq(w.bodies.may_burn(b, w.now + 3500), false)
	w.bodies.release(10, 1)
	T.eq(w.bodies.may_burn(b, w.now + 3500), true)
end)

T.test("review 2: a toss let go before the throw puts the body on the fire's waiting list; a thrown one does not", function()
	local w = world()
	local npc, job, mate = tosser(w, true)
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	w.check(mate)
	local t = w.bodies.toss_get(10)
	npc.pos, mate.pos = vec(t.a.x, 0, t.a.z), vec(t.b.x, 0, t.b.z)
	npc.dir, mate.dir = vec(0, 0, -1), vec(0, 0, 1)
	w.scheme.help_step(mate, mate.st, mate.st.job, w.now)
	w.scheme.toss_step(npc, npc.st, job, w.now)
	w.on_drop_of = nil
	w.cb.npc_on_use(w.objects[10], w.objects[0]) -- the player opens the body
	w.scheme.toss_step(npc, npc.st, job, w.now)
	T.eq(npc.st.job, nil)
	T.eq(w.on_drop_of, 10)
end)

T.test("review 3: NPCs that go offline or die during a toss leave no toss behind", function()
	for _, how in ipairs({ "offline", "death", "unregister" }) do
		local w = world()
		local npc, job, mate = tosser(w, true)
		w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
		T.ok(w.bodies.toss_get(10))
		if how == "offline" then w.cb.npc_on_net_destroy(mate)
		elseif how == "death" then w.cb.npc_on_death_callback(npc)
		else w.cb.server_entity_on_unregister({ id = 10 }) end
		T.eq(w.bodies.toss_get(10), nil, how)
	end
end)

T.test("review 4: an NPC that goes offline at a fire gives its place and call up", function()
	local w = world()
	local npc, st = lighter(w, 1)
	local at = w.warm.at_fire(10)
	local guest = w.helper(3, 3)
	w.warm.forget(1)
	T.eq(next(w.warm.at_fire(10)), nil)
	w.warm.forget(guest:id()) -- not at any fire: nothing happens
end)

T.test("review 5: a toss helper (and leader) is offered no other body", function()
	local w = world()
	local npc, job, mate = tosser(w, true)
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.ok(w.bodies.toss_get(10))
	local other = w.helper(3, 70)
	T.eq(w.bodies.free_near(other, vec(75), 30, function() return false end, w.now), nil, "free_near skips both")
	local b2 = w.body(11, 76)
	T.eq(w.bodies.toss_call(other, b2, 30, 20000, w.now), nil, "toss_call finds nobody")
end)

T.test("review 10-1: a throw goes only to a fire whose edge is within 4 m of the body; a far one: the body is lit as usual", function()
	local w = world()
	local npc, job = thrower(w)
	w.fire_d = 13 -- the dragger was stuck and gave up the place at the fire: the next drop point lies 13 m off
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.eq(w.threw, nil)
	T.eq(npc.st.job.phase, "burn")
	w = world()
	npc, job = thrower(w)
	w.fire_d = 3
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.eq(w.threw, 10)
end)

T.test("review 10-3: a one-NPC throw ends when its NPC goes offline: no frame callback left", function()
	local w = world()
	local npc, job = heaver(w)
	w.scheme.heave_step(npc, npc.st, job, w.now)
	npc.pos, npc.dir = vec(npc.spot.x, 0, npc.spot.z), vec(0, 0, npc.spot.z > 0 and -1 or 1)
	w.scheme.heave_step(npc, npc.st, job, w.now)
	w.scheme.heave_step(npc, npc.st, job, w.now)
	T.ok(w.cb.actor_on_update, "the toss runs")
	w.cb.npc_on_net_destroy(npc)
	T.eq(w.cb.actor_on_update, nil)
	T.eq(w.toss.state(10), "ended")
end)

T.test("review 10-4: a dragger interrupted while pouring asks for a fire beside the body; one that has lit it does not", function()
	local w = world()
	w.motions = true
	local npc, st, body = drop(w)
	w.scheme.burn_step(npc, st, st.job, w.now + 800)
	w.on_drop_of = nil
	w.cb.npc_on_use(body, w.objects[0])
	w.scheme.burn_step(npc, st, st.job, w.now + 900)
	T.eq(st.job, nil)
	T.eq(w.on_drop_of, 10)
end)

T.test("review 11-4: somebody standing where the fire would burn: the match waits; gone = lit; not gone in time = not lit", function()
	local w = world()
	local npc, st = drop(w)
	w.crowd = true
	w.scheme.burn_step(npc, st, st.job, w.now)
	npc.pos = w.verts[npc.dest]
	for i = 1, 6 do w.scheme.burn_step(npc, st, st.job, w.now + i * 1000) end
	T.eq(w.lit, nil)
	T.ok(st.job, "it waits")
	w.crowd = false
	for i = 7, 14 do w.scheme.burn_step(npc, st, st.job, w.now + i * 1000) if w.lit then break end end
	T.eq(w.lit, 10)
	local w2 = world()
	local npc2, st2 = drop(w2)
	w2.crowd = true
	w2.scheme.burn_step(npc2, st2, st2.job, w2.now)
	npc2.pos = w2.verts[npc2.dest]
	for i = 1, 120 do w2.scheme.burn_step(npc2, st2, st2.job, w2.now + i * 1000) if not st2.job then break end end
	T.eq(w2.lit, nil)
	T.eq(st2.job, nil, "the job ended with the body unlit")
end)

T.test("review 16-1: the player standing where the fire would burn: the match waits; gone = lit; not gone in time = not lit", function()
	local w = world()
	local npc, st = drop(w)
	w.player_near = true
	w.scheme.burn_step(npc, st, st.job, w.now)
	npc.pos = w.verts[npc.dest]
	for i = 1, 6 do w.scheme.burn_step(npc, st, st.job, w.now + i * 1000) end
	T.eq(w.lit, nil)
	T.ok(st.job, "it waits")
	w.player_near = false
	for i = 7, 14 do w.scheme.burn_step(npc, st, st.job, w.now + i * 1000) if w.lit then break end end
	T.eq(w.lit, 10)
	local w2 = world()
	local npc2, st2 = drop(w2)
	w2.player_near = true
	w2.scheme.burn_step(npc2, st2, st2.job, w2.now)
	npc2.pos = w2.verts[npc2.dest]
	for i = 1, 120 do w2.scheme.burn_step(npc2, st2, st2.job, w2.now + i * 1000) if not st2.job then break end end
	T.eq(w2.lit, nil)
	T.eq(st2.job, nil, "the job ended with the body unlit")
end)

T.test("review 11-5: with burning on no drop point lies in another camp; off: all of them", function()
	local w = world()
	local a = w.helper(1, 5)
	w.settings.burning, w.settings.fire_radius = true, 1.5
	w.smarts = { [7] = { smrt = { id = 7, position = vec(80), arrive_dist = 20, props = { base = 1 }, name = function() return "other" end } } }
	local list = w.bodies.drop_vertices(a, w.smart, vec(), 10)
	T.ok(#list > 0 and #list < 16, "points near the other camp are left out")
	for _, v in ipairs(list) do T.ok(math.sqrt((w.verts[v].x - 80) ^ 2 + w.verts[v].z ^ 2) > 21.5) end
	w.settings.burning = false
	T.eq(#w.bodies.drop_vertices(a, w.smart, vec(), 10), 16)
	w.settings.burning = true
	w.smarts[7].smrt.props = { base = 0 } -- no base, no campfire: not a camp
	T.eq(#w.bodies.drop_vertices(a, w.smart, vec(), 10), 16)
end)

-- test notes 2026-12-19, no. 6: such a body was never dragged
T.test("drop distance per kind of place: a listed base, a marked camp, a mere campfire", function()
	local w = world()
	local a = w.helper(1, 5)
	w.settings.drop_distance = { base = 10, camp = 20, fire = 40 }
	local function ring() return math.floor(w.verts[w.bodies.drop_vertices(a, w.smart, vec(), 10)[1]]:distance_to(vec()) + 0.5) end
	T.eq(ring(), 70) -- radius 50, props.base = 1, not listed
	w.smart.props = { base = 0 }
	T.eq(ring(), 90)
	w.smart.name = function() return "listed_base" end
	T.eq(ring(), 60)
	w.smart.props = { base = 1 }
	T.eq(ring(), 60)
end)

T.test("every drop point in another camp: they are used all the same, with burning on too", function()
	local w = world()
	local a = w.helper(1, 5)
	w.settings.burning, w.settings.fire_radius = true, 1.5
	w.smarts = { [7] = { smrt = { id = 7, position = vec(0), arrive_dist = 200, props = { base = 1 }, name = function() return "other" end } } }
	T.eq(#w.bodies.drop_vertices(a, w.smart, vec(), 10), 16)
end)

T.test("review 12-3: a small body whose carrier is interrupted before the fling is offered to the fire; after the release not", function()
	local w = world()
	local npc, job = thrower(w)
	w.motions, job.tiny, job.phase = true, true, "carry"
	npc.pos, npc.dir = vec(79.6), vec(-1)
	w.objects[10].pos = vec(79.6)
	T.eq(w.scheme.fling_begin(npc, job, w.objects[10], w.now), true)
	w.on_drop_of = nil
	npc.best_enemy = function() return {} end
	w.check(npc)
	T.eq(w.on_drop_of, 10)
	local w2 = world()
	local n2, j2 = thrower(w2)
	w2.motions, j2.tiny, j2.phase = true, true, "carry"
	n2.pos, n2.dir = vec(79.6), vec(1)
	w2.objects[10].pos = vec(79.6)
	w2.scheme.fling_begin(n2, j2, w2.objects[10], w2.now)
	w2.scheme.fling_step(n2, n2.st, j2, w2.objects[10], n2.pos, w2.now)
	w2.now = w2.now + 950
	w2.scheme.fling_step(n2, n2.st, j2, w2.objects[10], n2.pos, w2.now)
	w2.on_drop_of = nil
	n2.best_enemy = function() return {} end
	w2.check(n2)
	T.eq(w2.on_drop_of, nil)
end)

T.test("review 13-1: a mutant stays held 10 s after its skinning window was last used (search_pending); other bodies are not held", function()
	local w = world()
	w.body(10, 0)
	w.body(11, 0)
	w.cb.monster_on_actor_use_callback(w.objects[10], w.objects[0])
	T.eq(w.bodies.search_pending(10, w.now + 9000), true)
	T.eq(w.bodies.search_pending(10, w.now + 11000), false)
	T.eq(w.bodies.search_pending(11, w.now), false)
end)

T.test("review 13-3: two NPCs on their way home from one fire are both kept off bodies and tosses until the job ends", function()
	local w = world()
	local a, b, other = w.helper(1, 70), w.helper(2, 71), w.helper(3, 72)
	local none = function() return false end
	w.bodies.set_homing(1, true)
	w.bodies.set_homing(2, true)
	T.eq(w.bodies.free_near(other, vec(70), 30, function(id) return id == 3 end, w.now), nil, "both walking home")
	w.bodies.set_homing(1, false)
	T.eq(w.bodies.free_near(other, vec(70), 30, none, w.now), 1, "the first is free again, the second is not")
	w.cb.npc_on_net_destroy(b) -- goes offline on its way
	w.bodies.set_homing(1, true)
	T.eq(w.bodies.free_near(other, vec(70), 30, none, w.now), 2, "offline clears the mark")
end)

-- The engine turns the feet of a standing NPC only when the sight is more than 90 (left) or 60 (right) degrees off them; it goes on until they
-- point there (CSightManager::update). 1.5.0, run 20261224-144045: 26 degrees off at the grave, no cross motion, time ran out.
local function stand_and_turn(start_deg, engine_stuck)
	local w = world()
	local npc = w.helper(1, 0)
	local yaw, turning, target = math.rad(start_deg), false, nil
	local function wrap(a) return (a + math.pi) % (2 * math.pi) - math.pi end
	npc.direction = function() return vec(math.cos(yaw), 0, math.sin(yaw)) end
	w.scheme_env.state_mgr.set_state = function(_, _, _, _, o) if o and o.look_position then target = math.atan2(o.look_position.z, o.look_position.x) end end
	local job, spot = { next_send = 0 }, { x = 0, y = 0, z = 0, v = 1, lx = 1.74, lz = 0, fx = 1, fz = 0, level = true }
	for ms = 0, 12000, 20 do
		w.now = 100000 + ms
		if target and not engine_stuck then
			local off = wrap(target - yaw)
			if not turning and (off > math.rad(90) or off < math.rad(-60)) then turning = true end
			if turning then
				local step = math.min(math.abs(off), 0.06)
				yaw = yaw + (off < 0 and -step or step)
				if math.abs(off) < 0.001 then turning = false end
			end
		end
		if w.scheme.to_spot(npc, job, spot, w.now) then return ms, job, math.deg(wrap(yaw)) end
	end
	return nil, job
end

T.test("1.5.0: an NPC that arrives a little turned away (either side) turns the rest and can begin", function()
	for _, deg in ipairs({ 26, -26, 15, -15, 55, -55, 85, 100, -100, 179 }) do
		local ms, job, yaw = stand_and_turn(deg)
		T.ok(ms and ms < 4000, deg .. " degrees off: " .. tostring(ms) .. " ms")
		T.ok(math.abs(yaw) < 14.1, deg .. " -> " .. yaw)
		T.eq(job.look, nil)
	end
	T.eq((stand_and_turn(5)), 0, "already facing it: no waiting")
end)

T.test("1.5.0: an NPC that cannot turn at all is not taken for ready", function()
	T.eq((stand_and_turn(26, true)), nil)
end)

T.test("1.5.0: what a camp animation left in the hand is put away before the grab (roasting stick, clip of 2026-12-24)", function()
	local w = world()
	local env, npc = w.scheme_env, w.helper(1, 0)
	local item, through = nil, {}
	npc.object = function(_, sec) return sec == "stick_kolbasa" and item or sec == "bread" and w.bread or nil end
	local function thing() local o = { on = true } o.attachable_item_enabled = function() return o.on end o.enable_attachable_item = function(_, v) o.on = v end return o end
	env.state_mgr_animation = { animation = { process_special_action = function(self, a) T.eq(self.npc, npc) through[#through + 1] = a.d item = nil end } }
	item, w.bread = thing(), thing()
	w.bread.on = false
	local job = { phase = "approach" }
	w.scheme.empty_hands(npc, job, 1000)
	T.ok(item, "still getting up: the game's own animation does it")
	job.walked = true
	w.scheme.empty_hands(npc, job, 1100)
	T.eq(item, nil, "gone on the way to the body")
	T.eq(#through, 1, "bread in the pocket stays")
	item = thing() -- made late
	w.scheme.empty_hands(npc, job, 1500)
	T.ok(item, "once a second")
	w.scheme.empty_hands(npc, job, 2200)
	T.eq(item, nil)
	env.state_mgr_animation.animation.process_special_action = function() end -- a handler that does nothing with it
	item = thing()
	job.phase = "bury"
	w.scheme.empty_hands(npc, job, 4000)
	T.eq(item.on, false)
end)

-- 2.0.2 ---------------------------------------------------------------------------------------------------------------

T.test("2.0.2: a camp of another level blocks no drop point here", function()
	local w = world()
	local a = w.helper(1, 5)
	w.settings.burning, w.settings.fire_radius = true, 1.5
	w.smarts = { [7] = { smrt = { id = 7, lvl = 2, position = vec(80), arrive_dist = 20, props = { base = 1 }, name = function() return "other" end } } }
	T.eq(#w.bodies.drop_vertices(a, w.smart, vec(), 10), 16)
	w.smarts[7].smrt.lvl = nil
	T.ok(#w.bodies.drop_vertices(a, w.smart, vec(), 10) < 16)
end)

T.test("2.0.2: an NPC that talks or trades with the player is not sent to a body, the next one is", function()
	local w = world()
	local a, b = w.helper(1, 5, { talks = true }), w.helper(2, 20)
	w.body(10, 0)
	w.now = w.now + 10000
	T.eq(w.check(a), false)
	T.eq(w.check(b), true)
	T.eq(b.st.job.body_id, 10)
end)

T.test("2.0.2: two bodies for one fire get two places, thrown or tossed", function()
	local w = world()
	local npc, job = thrower(w)
	local first = w.verts[job.drops[1]]
	local site = w.scheme.throw_site(npc, w.body(11, 0), { w.vertex(vec(80)) })
	T.ok(not site or w.verts[site]:distance_to(first) >= 4)
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now) -- the first one is over: its place is free
	w.bodies.finish(10)
	T.ok(w.scheme.throw_site(npc, w.objects[11], { w.vertex(vec(80)) }))

	w = world()
	npc, job = tosser(w, true)
	local to = w.verts[job.toss.to]
	w.scheme.dropped(npc, npc.st, job, "dropped", w.now)
	T.eq(job.phase, "toss")
	w.now = w.now + 5000 -- it waits for its helper and reports no more; another drag begins
	T.eq(w.bodies.try_begin(11, w.now), true)
	local leg = w.toss.site(npc, w.fire_rec, vec(79.4), function(_, p, x, y, z) return w.vertex(p:set(x, y, z)) end, 11)
	T.ok(leg and w.verts[leg.to]:distance_to(to) >= 4, "the place is still taken")
end)

-- The state manager's animation object, the parts that matter (vanilla state_mgr_animation): the engine calls back only when a motion ends by
-- itself, clear_animations() leaves the marker set.
T.test("2.0.2: a motion of ours ends the state manager's kneel properly: its marker does not stay", function()
	local w = world()
	w.motions = true
	local npc = w.helper(1, 0)
	local states = { anim_marker = 1, target_state = "cdr_kneel" }
	w.storage[1].state_mgr = { animation = { states = states,
		set_state = function(_, new, fast) if fast then npc:clear_animations() states.anim_marker, states.current_state, states.target_state = nil, new, new end end,
		set_control = function() end } }
	npc.anim = "dinamit_1"
	T.eq(w.scheme.burn_motion(npc, {}, "cdr_pour_0"), true)
	T.eq(states.anim_marker, nil)
	T.eq(states.target_state, nil)
	T.eq(npc.anim, "cdr_pour_0")
end)

T.test("2.0.2: the item action waits for a drag, the drag does not wait for the item; a wounded friend still goes first", function()
	local w = world()
	local s = w.scheme_env
	s.world_property = function(id, v) return { id, v } end
	s.xr_gather_items = { evaid = 90005, actid = 90005 }
	s.xr_evaluators_id = { wounded_exist = 1, sidor_wounded_base = 2, abuse_base = 3 }
	s.xr_actions_id = { state_mgr = 100, alife = 200, stohe_meet_base = 300 }
	local function action() local a = {} function a:add_precondition(p) a[p[1]] = p[2] end return a end
	local actions = { [90005] = action(), [102] = action(), [200] = action(), [301] = action() }
	local npc, temp = w.helper(1, 0), { action = action() }
	npc.motivation_action_manager = function() return { action = function(_, id) return assert(actions[id], "unknown action id") end } end
	w.storage[1].gather_items = {}
	w.scheme.configure_actions(npc, nil, nil, nil, nil, temp)
	T.eq(temp.action[90005], nil)
	T.eq(actions[90005][w.scheme.EVAL_ID], false)
	T.eq(temp.action[1], false)
	w.storage[1].gather_items, actions[90005] = nil, nil -- the scheme is not bound to this NPC: its action does not exist
	w.scheme.configure_actions(npc, nil, nil, nil, nil, { action = action() })
end)

T.test("2.0.2: an NPC warming its hands still leaves for an item it sees", function()
	local w = world()
	local npc, st = lighter(w, 0)
	warm(w, npc, 10)
	T.eq(w.check(npc), true)
	w.storage[1].gather_items = { selected_id = 55 }
	T.eq(w.check(npc), false)
	T.eq(st.job, nil)
end)

T.test("2.0.2: guests come from the middle of the camp, from nearer when the fire is nearly out", function()
	for _, c in ipairs({ { 180, true }, { 60, false } }) do
		local w = world()
		w.fire_left = c[1]
		local a = w.helper(2, 70)
		local npc = lighter(w, 1)
		warm(w, npc, 10)
		w.check(a)
		T.eq(a.st.job ~= nil, c[2])
		if c[2] then
			warm(w, a, 60000)
			T.ok(a.st.job, "70 m take longer than 30 s")
		end
	end
end)

-- Every moment between the drop and the fire x everything that can end the work there. Rules: the body is lit in the end by another NPC of
-- the camp, by nobody of another camp, by nobody that would bury it; no place or claim is left behind; no NPC is stuck in a job.
do
	local states = {
		turning = function() end,
		pouring = function(w, npc) w.now = w.now + 800 w.scheme.burn_step(npc, npc.st, npc.st.job, w.now) end,
		walking_out = function(w, npc)
			for _, ms in ipairs({ 800, 6000 }) do w.now = w.now + ms w.scheme.burn_step(npc, npc.st, npc.st.job, w.now) end
		end,
		match = function(w, npc)
			for _, ms in ipairs({ 800, 6000 }) do w.now = w.now + ms w.scheme.burn_step(npc, npc.st, npc.st.job, w.now) end
			npc.pos = w.verts[npc.dest]
			for _, ms in ipairs({ 3000, 1000 }) do w.now = w.now + ms w.scheme.burn_step(npc, npc.st, npc.st.job, w.now) end
			T.eq(npc.anim, "cdr_light_0")
		end,
		-- the second NPC is on its way to the body already
		to_body = function(w, npc)
			npc.best_enemy = function() return {} end
			w.check(npc)
			npc.best_enemy = function() end
			w.now = w.now + 6000
			T.eq(w.check(npc), true)
			T.eq(npc.st.job.phase, "to_body")
		end,
	}
	local events = {
		combat = function(w, npc) npc.best_enemy = function() return {} end w.check(npc) end,
		taken_over = function(w, npc) w.scheme.act_cdr.finalize({ object = npc, st = npc.st }) npc.talks = true end,
		death = function(w, npc) npc.dead = true w.cb.npc_on_death_callback(npc) w.smart.npc_info[1] = nil end,
	offline = function(w, npc)
		w.objects[1], w.smart.npc_info[1] = nil, nil
		w.storage[1].corpse_dragging = npc.st
		w.cb.npc_on_net_destroy({ id = npc.id, name = npc.name })
		T.eq(npc.st.job, nil, "end_job ran")
		w.storage[1] = nil
	end,
		opened = function(w, npc)
			w.cb.npc_on_use(w.objects[10], w.objects[0])
			w.scheme.act_cdr.execute({ object = npc, st = npc.st })
			T.eq(npc.st.job, nil)
			npc.talks = true
			w.now = w.now + 5000 -- the window did not open
		end,
		load = function(w, npc)
			local data = {}
			w.unlit_save_state(data)
			w.cb.actor_on_first_update()
			w.unlit_load_state(data)
			npc.st, npc.talks = nil, true
		end,
		switched_off = function(w, npc) w.settings.enabled = false w.check(npc) w.settings.enabled = true npc.talks = true end,
	}
	for sname, reach in pairs(states) do
		for ename, event in pairs(events) do
			T.test("2.0.2: unlit body: " .. ename .. " while " .. sname, function()
				local w = world()
				w.motions = true
				w.scheme_env.action_base = { initialize = function() end, execute = function() end, finalize = function() end }
				w.scheme_env.cdr_sound = { begin = function() return { stop = function() end } end }
				w.smart.position, w.smart.id = vec(-75), 3
				local npc, _, body = drop(w)
				reach(w, npc)
				T.eq(w.lit, nil)
				event(w, npc)
				local mate = w.helper(2, -20)
				w.now = w.now + 1000
				if npc.st and not npc.dead and w.objects[1] then T.eq(w.check(mate), false, "it rests first") end -- its job ended (end_job)
				w.now = w.now + 70000
				w.smart.id = 4
				T.eq(w.check(mate), false, "another camp")
				w.smart.id, w.bury = 3, true
				T.eq(w.check(mate), false, "it would bury the body")
				w.bury = nil
				T.eq(w.check(mate), true)
				local job = mate.st.job
				T.eq(job.phase, "to_body")
				local third = w.helper(3, -10)
				T.eq(w.check(third), false, "one is enough")
				for _ = 1, 60 do
					if not mate.st.job or w.lit then break end
					w.now = w.now + 1000
					if mate.dest then mate.pos = w.verts[mate.dest] end
					w.scheme.act_cdr.execute({ object = mate, st = mate.st })
				end
				T.eq(w.lit, 10)
				T.eq(w.check(third), false, "it burns: nobody else comes")
				local data = {}
				w.unlit_save_state(data)
				T.eq(data.cdr_unlit, nil)
				T.ok(body)
			end)
		end
	end
end

T.test("2.0.2: unlit body: not where it is not to be lit, not when it was moved, replaced, or five came in vain; burning off saves nothing", function()
	local function left(w) -- NPC 1 is called away before the pouring; NPC 2 of the camp is asked later
		w.smart.position, w.smart.id = vec(-75), 3
		local npc = drop(w)
		npc.best_enemy = function() return {} end
		w.check(npc)
		w.now = w.now + 6000
		return w.helper(2, -20)
	end
	local w = world()
	T.eq(w.check(left(w)), true)
	w = world()
	w.no_light = true -- a roof, or too many fires: final
	T.eq(w.check(left(w)), false)
	w = world()
	local mate = left(w)
	w.objects[10].pos = vec(20)
	T.eq(w.check(mate), false, "carried away")
	w = world()
	mate = left(w)
	w.objects[10].sec = "boar"
	T.eq(w.check(mate), false, "another object with its id")
	w = world()
	mate = left(w)
	w.settings.burning = false
	T.eq(w.check(mate), false)
	local data = {}
	w.unlit_save_state(data)
	T.eq(data.cdr_unlit, nil)
	w = world()
	mate = left(w)
	for i = 1, 6 do
		T.eq(w.check(mate), i <= 5, "try " .. i)
		if i <= 5 then
			mate.best_enemy = function() return {} end
			w.check(mate)
			mate.best_enemy = function() end
			w.now = w.now + 6000
		end
	end
	w = world() -- somebody stands there until the time is up: it stays unlit, as before
	w.crowd = true
	w.smart.position, w.smart.id = vec(-75), 3
	local npc, st = drop(w)
	w.scheme.burn_step(npc, st, st.job, w.now)
	npc.pos = w.verts[npc.dest]
	for _, ms in ipairs({ 3000, 1000, 10000 }) do
		w.now = w.now + ms
		if st.job then w.scheme.burn_step(npc, st, st.job, w.now) end
	end
	T.eq(st.job, nil)
	w.crowd, w.now = nil, w.now + 6000
	T.eq(w.check(w.helper(2, -20)), false)
end)

T.test("2.0.2: a stalker nobody has opened waits the full time, also with an empty inventory; after that 5 s when it is empty", function()
	local w = world()
	w.unopened = 10
	w.body(10, 1)
	local h = w.helper(1, 2)
	w.now = w.now + 6000
	T.eq(w.check(h), false, "unopened: not after 5 s")
	w.now = w.now + 53000
	T.eq(w.check(h), false, "nor after 59 s")
	w.now = w.now + 2000
	T.ok(w.check(h), "after 61 s")
	w = world()
	w.body(10, 1)
	w.now = w.now + 6000
	T.ok(w.check(w.helper(1, 2)), "opened and empty: 5 s")
end)

T.test("2.0.2: an NPC on a long way to an unlit body keeps it: nobody else is sent meanwhile", function()
	local w = world()
	w.motions = true
	w.smart.position, w.smart.id = vec(-75), 3
	local n = drop(w)
	n.best_enemy = function() return {} end
	w.check(n)
	w.smart.npc_info = {}
	w.now = w.now + 6000
	local a = w.helper(2, -60)
	T.ok(w.check(a), "it sets off")
	T.eq(a.st.job.phase, "to_body")
	a.st.job.deadline = math.huge
	for i = 1, 170 do
		w.now, a.pos = w.now + 1000, vec(-60 + i * 0.3)
		w.scheme.light_walk(a, a.st, a.st.job, w.now)
		T.ok(a.st.job, "still on its way")
	end
	T.eq(w.check(w.helper(4, -20)), false)
end)

T.test("2.0.2: a body let go between its camp and the drop point is lit or buried there by another NPC, also after a load", function()
	local function dragged(x)
		local w = world()
		w.smart.id = 3
		w.scheme_env.cdr_burn.let_go = function() end
		local n, j = thrower(w) -- camp at 0, its radius 50 m; the drag has begun
		j.phase, w.fire_rec, w.can_throw = "drag", nil, false
		n.pos, w.objects[10].pos = vec(x), vec(x)
		return w, n
	end
	local function let_go(w, n)
		n.best_enemy = function() return {} end
		w.check(n)
		T.eq(n.st.job, nil)
		w.smart.npc_info = {}
		w.now = w.now + 6000
	end
	for _, how in ipairs({ "combat", "offline", "load" }) do
		for _, bury in ipairs({ false, true }) do
			local w, n = dragged(65)
			w.bury, w.settings.burying = bury, bury
			if how == "combat" then let_go(w, n) end
			if how == "offline" then
				w.objects[1], w.storage[1].corpse_dragging = nil, n.st
				w.cb.npc_on_net_destroy({ id = n.id, name = n.name })
				w.storage[1], w.now = nil, w.now + 6000
			end
			if how == "load" then
				local data = {}
				w.storage[1].corpse_dragging = n.st
				w.unlit_save_state(data)
				T.eq(data.cdr_unlit.bodies[10].x, 65)
				w.unlit_load_state({})
				w = world()
				w.settings.burning, w.settings.fire_radius, w.bury, w.settings.burying, w.smart.id = true, 1.5, bury, bury, 3
				w.body(10, 65)
				w.unlit_load_state(data)
			end
			local began
			w.scheme_env.cdr_bury.begin = function(_, job) began = job.body_id job.phase = "bury" end
			local m = w.helper(2, 40)
			T.eq(w.check(m), true, how)
			T.eq(m.st.job.phase, "to_body")
			m.pos = vec(64.5)
			w.scheme.light_walk(m, m.st, m.st.job, w.now)
			T.eq(m.st.job.phase, bury and "bury" or "burn")
			T.eq(began, bury and 10 or nil)
		end
	end
	local w, n = dragged(30) -- still in the camp: dragged again
	let_go(w, n)
	local m = w.helper(2, 20)
	w.now = w.now + 70000
	T.eq(w.check(m), true)
	T.eq(m.st.job.phase, "approach")
	w, n = dragged(65) -- burying switched off meanwhile: burned
	w.bury, w.settings.burying = true, true
	let_go(w, n)
	w.bury, w.settings.burying = false, false
	m = w.helper(2, 40)
	T.eq(w.check(m), true)
	T.eq(m.st.job.bury, false)
	w, n = dragged(65) -- a fire beside it: when that is out
	w.bury, w.settings.burying, w.no_grave = true, true, "fire"
	let_go(w, n)
	m = w.helper(2, 40)
	T.eq(w.check(m), false)
	w.no_grave, w.now = nil, w.now + 100000
	T.eq(w.check(m), true)
	T.eq(m.st.job.bury, true)
	w.no_grave = "fire" -- lit while it walked
	m.pos = vec(64.5)
	w.scheme.light_walk(m, m.st, m.st.job, w.now)
	T.eq(m.st.job, nil)
	w.no_grave, w.now = nil, w.now + 6000
	T.eq(w.check(m), true)
	w, n = dragged(65) -- a road or a roof: never there
	w.bury, w.settings.burying, w.no_grave = true, true, "final"
	let_go(w, n)
	m = w.helper(2, 40)
	T.eq(w.check(m), false)
	w.no_grave, w.now = nil, w.now + 100000
	T.eq(w.check(m), false)
	w, n = dragged(65) -- burning and burying off: it stays there
	w.settings.burning = false
	let_go(w, n)
	T.eq(w.check(w.helper(2, 40)), false)
	w, n = dragged(65) -- in another camp: left to that one
	w.smarts = { { smrt = { id = 9, position = vec(100), props = { base = 1 }, name = function() return "next" end } } }
	let_go(w, n)
	T.eq(w.check(w.helper(2, 40)), false)
end)

-- Every phase of a job x everything that can end it (2.0.2) ------------------------------------------------------------
-- One table, the same rules for every pair: a bug found later adds its phase, event or rule here.
-- 2.0.2: an NPC that went offline in phase burn (before the match), heave, toss or fling left the body unlit beside the fire until
-- the next load: the engine runs no finalize for it, so end_job never ran.

-- Body 10 and NPC 1 in the middle of this phase. Returns the NPC the event happens to and, in a toss, the other one.
local function held(phase, x)
	return function(w)
		local n, j = thrower(w)
		j.phase, w.pulled = phase, true
		w.scheme_env.cdr_pull.stop = function() w.pulled = nil end
		if x then n.pos, w.objects[10].pos = vec(x), vec(x) end
		return n
	end
end
local PHASES = {
	approach = held("approach"), pickup = held("pickup"), drag = held("drag"), carry = held("carry"),
	fling = held("fling", 79), putdown = held("putdown", 79), -- a small body, at the fire it is flung onto
	heave = function(w) return (heaver(w)) end,
	toss = function(w) local n, j, mate = tosser(w, true) w.scheme.dropped(n, n.st, j, "dropped", w.now) w.check(mate) return n, mate end,
	toss_help = function(w) local n, j, mate = tosser(w, true) w.scheme.dropped(n, n.st, j, "dropped", w.now) w.check(mate) return mate, n end,
	burn = function(w)
		local n, j = thrower(w)
		w.motions, w.fire_rec, n.pos, w.objects[10].pos = true, nil, vec(79.8), vec(79)
		w.scheme.dropped(n, n.st, j, "dropped", w.now)
		return n
	end,
	warm = function(w) local n = lighter(w, 0) n.st.job.deadline, n.st.next_check = math.huge, 0 return n end,
	bury = function(w) w.bury = true local n, j = thrower(w) w.scheme.dropped(n, n.st, j, "dropped", w.now) w.bodies.set_homing(1, true) return n end, -- as cdr_bury does
}
-- What runs a phase in act_cdr:execute; the others need the real drag and are only watched by the evaluator here.
local STEPS = { heave = "heave_step", toss = "toss_step", toss_help = "help_step", burn = "burn_step", warm = "warm_step", bury = "bury_step" }

local EVENTS = {
	combat = function(_, n) n.best_enemy = function() return {} end end,
	switched_off = function(w) w.settings.enabled = false end,
	dies = function(w, n) n.dead = true w.cb.npc_on_death_callback(n) end,
	opened = function(w) w.cb.npc_on_use(w.objects[10], w.objects[0]) end,
	-- The engine destroys the NPC: it is off the level's list already (CGameObject::net_Destroy), its storage goes after the callback
	-- (xr_motivator). The callback gets an object that answers id and name only: anything else called on it is an error.
	offline = function(w, n)
		local id = n:id()
		w.objects[id], w.storage[id].corpse_dragging = nil, n.st
		w.cb.npc_on_net_destroy({ id = n.id, name = n.name })
		w.storage[id], w.smart.npc_info[id], n.st = nil, nil, nil
	end,
}
local OPENED = { heave = true, toss = true, toss_help = true, burn = true } -- the evaluator does not look at the window, the step does

local function pass(w, ms, ...)
	for _ = 1, ms / 100 do
		w.now = w.now + 100
		for _, n in ipairs({ ... }) do
			local st = n.st
			if st and st.job and w.scheme.eva_cdr.evaluate({ object = n, st = st }) and st.job and STEPS[st.job.phase] then
				w.scheme[STEPS[st.job.phase]](n, st, st.job, w.now)
			end
		end
		if w.cb.actor_on_update then w.cb.actor_on_update() end
	end
end

-- Runs one pair and names the first rule it breaks.
local function broken(phase, event)
	local w = world()
	local offered = 0 -- how often a fire was asked to take the body
	local function offer() offered = offered + 1 return true end
	w.scheme_env.cdr_burn.on_drop, w.scheme_env.cdr_burn.let_go = offer, offer
	local n, other = PHASES[phase](w)
	T.eq(n.st.job.phase, phase, "the test's own set-up")
	pass(w, 1000, n, other)
	T.eq(n.st.job and n.st.job.phase, phase, "still in it after 1 s")
	local id, x, before = n:id(), n.pos.x, offered
	EVENTS[event](w, n)
	pass(w, 300, n, other)
	if n.st and n.st.job and n.st.job.phase == phase then return "the job ends" end
	if w.pours == id then return "the fuel can goes" end
	if w.storage[10].corpse_already_selected == id then return "the body's looting flag is given back" end
	if w.pulled then return "the pull ends" end
	if not other and not w.bodies.may_burn(w.objects[10], w.now) then return "a fire may take the body" end
	if w.cb.actor_on_update then return "no work per frame is left" end
	-- back to normal: no enemy, switched on, online again as a new object
	w.settings.enabled = true
	if event == "offline" then n = w.helper(id, x) else n.best_enemy = function() return nil end end
	if not n.dead then
		if n.anim then return "the motion ends" end
		w.helper(50, x + 1)
		w.smart.npc_info = { [id] = {} }
		if w.bodies.free_near(w.objects[50], n.pos, 5, function() return false end, w.now) ~= id then return "the NPC is free again" end
	end
	if w.lit or w.threw or w.bury_left or offered > before then return end -- burnt, buried, or a fire has it
	local h = w.helper(60, 1) -- else the next NPC takes the body
	w.smart.npc_info = { [60] = {} }
	for _ = 1, 40 do
		w.now = w.now + 5000
		if w.check(h) and h.st.job.body_id == 10 then return end
	end
	return "the body is not forgotten"
end

T.test("every phase x every event: the job gives everything back and the body is not forgotten", function()
	local bad = {}
	for phase in pairs(PHASES) do
		for event in pairs(EVENTS) do
			if event ~= "opened" or OPENED[phase] then
				local ok, why = pcall(broken, phase, event)
				if why then bad[#bad + 1] = ("%s, %s: %s%s"):format(phase, event, ok and "broken: " or "", why) end
			end
		end
	end
	table.sort(bad)
	T.eq(#bad, 0, "\n    " .. table.concat(bad, "\n    ") .. "\n   ")
end)

T.test("every phase while it runs: no fire takes the body, its NPC is not called to another one", function()
	for phase, enter in pairs(PHASES) do
		local w = world()
		local n, other = enter(w)
		w.settings.toss_wait_ms = 40000
		pass(w, 400, n, other)
		T.eq(n.st.job and n.st.job.phase, phase)
		if phase ~= "warm" then
			T.eq(w.bodies.may_burn(w.objects[10], w.now), false, phase)
			w.settings.delay_ms = 0
			w.body(11, 30)
			w.now = w.now + 5000
			n.pos = vec(31) -- the nearest one
			local h = w.helper(70, -20)
			w.check(h)
			T.eq(h.st.job and h.st.job.body_id, 11, phase)
		end
	end
end)

T.test("a failed drag: another direction next time, after three the body stays; an interrupted one does not count", function()
	local w = world()
	local npc = w.helper(1, 5)
	w.body(10, 0)
	w.now = w.now + 10000
	local seen = {}
	for i = 1, 3 do
		T.eq(w.check(npc), true, "try " .. i)
		npc.st.job.phase = "drag"
		npc.best_enemy = function() return {} end
		T.eq(w.check(npc), false)
		npc.best_enemy = function() return nil end
		w.now = w.now + 5000
		T.eq(w.check(npc), true, "after the interruption")
		local job = npc.st.job
		job.phase = "drag"
		local d = w.verts[job.drops[1]]
		for _, o in ipairs(seen) do T.ok(i == 3 or (d.x * o.x + d.z * o.z) / 80 / 80 < 0.55, "a new direction") end
		seen[i] = d
		if i == 2 then job.drop_i = #job.drops + 1 end -- no way out: every drop point was tried
		w.now = job.deadline + 1
		T.eq(w.check(npc), false)
		w.now = w.now + 125000
	end
	T.eq(w.check(npc), false, "left alone")
	w.now = w.now + 1000000
	T.eq(w.check(npc), false, "for good")
end)

return T.run()
