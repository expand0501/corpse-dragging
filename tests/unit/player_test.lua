-- The player burns a body (cdr_player, 2.1.0) in the fake game: keys, menu, scenes, soaked state, match and cigarette.
local T, world = require("harness"), require("world")

local SCRIPTS = { "cdr_bodies", "cdr_burn", "cdr_bury", "cdr_carry", "cdr_fuel", "cdr_lines", "cdr_mcm", "cdr_player", "cdr_pull", "cdr_route", "cdr_row",
	"cdr_scheme", "cdr_settings", "cdr_sound", "cdr_toss", "cdr_unlit", "cdr_warm" }
local ALT, KEY = 56, 33

-- A game with a dead stalker at the player's feet; o: mcm, items, dist, roof
local function game(o)
	o = o or {}
	local held, cam = { [ALT] = true }, {}
	local w
	local mcm = {}
	for k, v in pairs(o.mcm or {}) do mcm["corpse_dragging/" .. k] = v end
	local s = { ms = o.ms or { cdr_hud_can = 6000, cdr_hud_match = 3535, cdr_hud_cig = 567 }, free = true, played = {}, turns = 0, fx = {}, z = 0 }
	w = world.new{ scripts = SCRIPTS, mcm = mcm, globals = { key_state = function(k) return held[k] and 1 or 0 end, bit_and = function(a, b) return bit.band(a, b) end },
		engine = {
			level = { pick_material = function() return o.roof and "materials\\concrete" or "$null" end, actor_moving_state = function() return 0 end, vertex_id = function() return 1 end,
				vertex_position = function() return w.G.vector():set(0, 0, 0) end, remove_cam_effector = function() end,
				add_attachment = function(name, model)
					s.cig = { name = name, model = model, way = {} }
					function s.cig:set_position(x, y, z) self.way[#self.way + 1] = { x, y, z } end
					function s.cig:set_rotation(h, p) self.h, self.p = h, p end
					return s.cig
				end,
				remove_attachment = function(name) if s.cig and s.cig.name == name then s.cig.gone = true end end, iterate_nearest = function(p, r, f)
					for id, e in pairs(w.ids) do
						local ob = e.online and id ~= 0 and w:handle(id)
						if ob and ob:position():distance_to(p) <= r and f(ob) then return end
					end
				end },
			game = { hud_motion_allowed = function() return s.free end, only_movekeys_allowed = function() return false end, stop_hud_motion = function() s.stopped = true end,
				play_hud_motion = function(_, sec) s.played[#s.played + 1] = sec return s.ms[sec] end } } }
	local d, device = w.G.vector, w.G.device
	w.G.device = function() return setmetatable({ cam_pos = d():set(0, 1.6, -s.z), cam_dir = d():set(0, 0, 1), cam_right = d():set(1, 0, 0), cam_top = d():set(0, 1, 0) }, { __index = device() }) end
	w.G.get_console = function() return { get_float = function(_, k) return k == "fov" and 75 or 0.6 end } end
	w.G.particles_object = function(name)
		local p = { name = name }
		function p:play_at_pos() self.on = true end
		function p:stop() self.on = false end
		p.stop_deffered = p.stop
		function p:playing() return self.on end
		function p:move_to() end
		p.set_hud_mode, p.set_direction, p.set_orientation, p.set_position = p.move_to, p.move_to, p.move_to, p.move_to
		s.fx[#s.fx + 1] = p
		return p
	end
	w.G.utils_stpk.get_anom_zone_data = function() return { shapes = {} } end
	w.G.utils_stpk.set_anom_zone_data = function() end
	w.G.actor_menu.set_msg = function(_, t) s.msg = t end
	local a = w:actor()
	local f = w:e(a).fake
	f.hide_weapon = function() s.weapon = "hidden" end
	f.restore_weapon = function() s.weapon = "back" end
	f.active_item, f.active_detector, f.item_in_slot = function() end, function() end, function() end
	f.get_attached_vehicle = function() end
	f.set_actor_position = function(_, p) w:e(a).at = { p.x, p.y, p.z } end
	f.set_actor_direction = function() s.turns = s.turns + 1 end
	f.level_vertex_id = function() return 1 end
	local body = w:npc{ at = { 0, 0, o.dist or 0.8 } }
	w:kill(body, a)
	w:e(body).fake.get_bone_id = function() return 65535 end
	w.target = body
	s.w, s.body, s.id, s.held = w, body, body:id(), held
	for _, sec in ipairs(o.items or { "kerosene", "matches" }) do
		local item = w:item(sec, a)
		w:e(item).fake.get_remaining_uses = function() return o.uses or 1 end
		w:e(item).fake.set_remaining_uses = function(_, n) s.left = n end
	end
	function s.press() return w:key(KEY, w.G.key_bindings.kUSE) end
	function s.away(z) s.z = z w:e(a).at = { 0, 0, -z } end
	function s.burns() return w.G.cdr_burn.is_burning(s.id) end
	function s.soaked() return w.G.cdr_player.is_soaked(s.id) end
	-- effects of this kind that still play
	function s.playing(part)
		local n = 0
		for _, p in ipairs(s.fx) do if p.on and p.name:find(part, 1, true) then n = n + 1 end end
		return n
	end
	function s.has(sec) return a:object(sec) ~= nil end
	return s
end

T.test("poured on, stepped back, lit by a match", function()
	local s = game()
	T.eq(s.press(), false)
	T.eq(s.weapon, "hidden")
	s.w:advance(4000)
	T.eq(s.soaked(), false)
	T.eq(s.has("kerosene"), true)
	s.w:advance(4000)
	T.eq(s.soaked(), true)
	T.eq(s.weapon, "back")
	T.eq(s.w.input, true)
	s.press()                                              -- still beside it: nothing used
	T.eq(#s.played, 1)
	T.eq(s.msg, "st_cdr_pl_back")
	s.away(3)
	T.eq(s.press(), false)
	s.w:advance(5000)
	T.eq(s.burns(), true)
	T.eq(s.has("matches"), false)
	T.eq(s.weapon, "back")
	s.w:advance(6000)
	T.eq(s.w.G.cdr_player.is_held(s.id), false)
	T.eq(s.playing("wet") + s.playing("match") + s.playing("pour"), 0)
end)

T.test("the key stays the game's own without the modifier, too far, with the switch off", function()
	local s = game()
	s.held[ALT] = nil
	T.eq(s.press(), true)
	s = game{ dist = 3 }
	T.eq(s.press(), true)
	s = game{ mcm = { player_burn = false } }
	T.eq(s.press(), true)
	s = game{ mcm = { enabled = false } }
	T.eq(s.press(), true)
	s = game()
	s.w.target = nil
	T.eq(s.press(), true)
end)

T.test("refused: too far to pour, no fuel, a roof", function()
	for _, o in ipairs{ { dist = 1.5, why = "closer" }, { items = {}, why = "no_fuel" }, { roof = true, why = "roof" } } do
		local s = game(o)
		T.eq(s.press(), false)
		T.eq(s.msg, "st_cdr_pl_" .. o.why)
		s.w:advance(500)
		T.eq(s.w.input ~= false, true)
		T.eq(#s.played, 0)
	end
end)

T.test("a body far above or below is out of reach", function()
	local s = game()
	s.w:e(s.body).at = { 0, 1.2, 0.8 }
	s.press()
	T.eq(s.msg, "st_cdr_pl_closer")
	s.w:e(s.body).at = { 0, -30, 0.8 }
	T.eq(s.press(), true)
	T.eq(s.w.G.cdr_player.menu_pour(), false)
end)

T.test("a hit breaks the pouring off, nothing used", function()
	local s = game()
	s.press()
	s.w:advance(4000)
	s.w.G.SendScriptCallback("actor_on_before_hit", { power = 0.1, type = 5 }, 1, {})
	T.eq(s.w.input, true)
	T.eq(s.weapon, "back")
	T.eq(s.stopped, true)
	T.eq(s.playing("wet") + s.playing("pour"), 0)
	s.w:advance(5000)
	T.eq(s.soaked(), false)
	T.eq(s.has("kerosene"), true)
	T.eq(s.w.G.cdr_player.is_held(s.id), false)
end)

T.test("hands that never get free: input and weapon come back", function()
	local s = game()
	s.press()
	s.free = false
	s.w:advance(4000)
	T.eq(s.w.input, true)
	T.eq(s.weapon, "back")
	T.eq(#s.played, 0)
end)

T.test("a missing motion: the step just happens", function()
	local s = game{ ms = { cdr_hud_can = 0, cdr_hud_match = 0 } }
	s.press()
	s.w:advance(1500)
	T.eq(s.soaked(), true)
	T.eq(s.w.input, true)
	s.away(3)
	s.press()
	s.w:advance(2000)
	T.eq(s.burns(), true)
end)

T.test("NPCs' burning off: the player still burns; switched off while soaked: dry", function()
	local s = game{ mcm = { burning = false } }
	s.press() s.w:advance(8000)
	s.away(3)
	s.press() s.w:advance(5000)
	T.eq(s.burns(), true)
	s = game()
	s.press() s.w:advance(8000)
	s.w:set("corpse_dragging/player_burn", false)
	s.w:advance(1500)
	T.eq(s.soaked(), false)
end)

T.test("soaked: ends after ten game minutes, when moved, survives a load", function()
	local s = game()
	s.press() s.w:advance(8000)
	local w = s.w:reload()
	T.eq(w.G.cdr_player.is_soaked(s.id), true)
	w.engine.level.pick_material = s.w.engine.level.pick_material
	s.w:advance(60000)
	T.eq(s.soaked(), true)
	s.w:advance(45000)
	T.eq(s.soaked(), false)
	s = game()
	s.press() s.w:advance(8000)
	s.w:e(s.body).at = { 3, 0, 0 }
	s.w:advance(1500)
	T.eq(s.soaked(), false)
end)

T.test("a cigarette lights it when the hands are free again; too near it waits for the step back", function()
	local s = game()
	s.press() s.w:advance(8000)
	local function smoke() s.w.G.SendScriptCallback("actor_on_item_use", s.w:actor(), "cigarettes_test") end
	s.w.G.SYS_GetParam = function(_, sec, key, def) return sec == "cigarettes_test" and key == "use_sound" and "interface\\inv_smoke" or def end
	s.w.G.actor_effects = { allow_animation = function() return s.free end }
	s.away(3)
	s.free = false
	smoke()
	s.w:advance(20000)
	T.eq(s.burns(), false)
	s.free = true
	s.w:advance(400)
	T.eq(s.playing("cdr_butt"), 1) -- it is seen flying before the body burns
	T.eq(s.burns(), false)
	s.w:advance(1000)
	T.eq(s.playing("cdr_butt"), 0)
	T.eq(s.burns(), true)
	T.eq(s.has("matches"), true)
	s = game()
	s.press() s.w:advance(8000)
	s.w.G.SYS_GetParam = function(_, _, key, def) return key == "use_sound" and "interface\\inv_smoke" or def end
	s.w.G.actor_effects = { allow_animation = function() return true end }
	smoke()
	s.w:advance(5000)
	T.eq(s.burns(), false)
	s.away(3)
	s.w:advance(500)
	T.eq(s.burns(), true)
end)

-- A soaked body and FDDA Redone's smoke: eaten 3.85 s into a motion of 9.88 s, so 6.03 s are left when the script hears of it
local function redone(dist) -- the body lies 0.8 m further
	local s = game()
	s.press() s.w:advance(8000)
	s.w.G.SYS_GetParam = function(_, _, key, def) return key == "use_sound" and "interface\\inv_smoke" or def end
	s.w.G.actor_effects = { allow_animation = function() return s.free end }
	s.w.G.lam2 = { get_current_action = function() return { is_consumed = true, duration = 9.88, tm = 3.85 } end }
	s.away(dist)
	s.free, s.played = false, {}
	s.w.G.SendScriptCallback("actor_on_item_use", s.w:actor(), "cigarettes_test")
	return s
end

T.test("a cigarette of FDDA Redone: our throw begins 0.82 s before its end, the cigarette flies to where the body lies, near or far", function()
	for _, dist in ipairs{ 2, 5 } do
		local s = redone(dist)
		s.w:advance(5130)
		T.eq(#s.played, 0)
		s.w:advance(120)
		T.eq(s.played[1], "cdr_hud_cig")
		T.eq(s.cig, nil) -- still in the hand
		s.w:advance(170)
		T.eq(s.playing("cdr_butt"), 1)
		T.eq(s.cig.gone, nil)
		while not s.cig.gone do s.w:advance(16) end
		local way = s.cig.way
		local a, b, top = way[1], way[#way], way[1][2]
		for _, p in ipairs(way) do top = math.max(top, p[2]) end
		T.ok(a[3] < -dist + 0.5, "starts at the player")
		T.ok(math.abs(b[3] - 0.8) < 0.3 and math.abs(b[1]) < 0.1, "ends at the body")
		T.ok(top > b[2], "a curve")
		T.eq(math.abs(s.cig.h) < 5, true) -- the body lies straight ahead
		T.eq(#s.played, 1)
		T.eq(s.playing("cdr_butt"), 0)
		s.w:advance(100)
		T.eq(s.burns(), true)
	end
end)

T.test("FDDA Redone's own flick stays: no soaked body under the crosshair; a smoke cut short drops the ember at once", function()
	local s = redone(3)
	s.w.target = nil
	s.w:advance(7000)
	T.eq(#s.played, 0)
	T.eq(s.burns(), false)
	s = redone(3)
	s.w:advance(3000)
	T.eq(s.playing("cdr_butt"), 0)
	s.free = true
	s.w:advance(300)
	T.eq(s.playing("cdr_butt"), 1)
	T.eq(#s.played, 0)
	T.eq(s.cig, nil)
	s.w:advance(1000)
	T.eq(s.burns(), true)
end)

T.test("a level end during the throw or the flight leaves nothing behind", function()
	for _, ms in ipairs{ 5300, 5500 } do
		local s = redone(5)
		s.w:advance(ms)
		T.eq(#s.played, 1)
		s.w.G.SendScriptCallback("actor_on_net_destroy")
		s.w:advance(3000)
		T.eq(s.playing("cdr_butt"), 0)
		T.eq(s.cig == nil or s.cig.gone == true, true)
		T.eq(s.burns(), false)
	end
end)

T.test("a cigarette waits while somebody stands at the body, 15 s at most", function()
	for _, leaves in ipairs{ true, false } do
		local s = game()
		s.press() s.w:advance(8000)
		s.w.G.SYS_GetParam = function(_, _, key, def) return key == "use_sound" and "interface\\inv_smoke" or def end
		s.w.G.actor_effects = { allow_animation = function() return true end }
		s.away(3)
		local near = true
		s.w.G.cdr_burn.bystander = function() return near end
		s.w.G.SendScriptCallback("actor_on_item_use", s.w:actor(), "cigarettes_test")
		s.w:advance(5000)
		T.eq(s.burns(), false)
		T.eq(s.msg, "st_cdr_pl_somebody")
		if not leaves then s.w:advance(14000) end
		near = false
		s.w:advance(1000)
		T.eq(s.burns(), leaves)
	end
end)

T.test("a cigarette waits for the match in the hand: never two in the air; a level end stops it", function()
	local function smoking()
		local s = game()
		s.press() s.w:advance(8000)
		s.w.G.SYS_GetParam = function(_, _, key, def) return key == "use_sound" and "interface\\inv_smoke" or def end
		s.w.G.actor_effects = { allow_animation = function() return true end }
		s.away(3)
		s.w.G.SendScriptCallback("actor_on_item_use", s.w:actor(), "cigarettes_test")
		return s
	end
	local s = smoking()
	s.press()
	for _ = 1, 30 do
		s.w:advance(100)
		T.eq(s.playing("cdr_butt"), 0)
		T.eq(s.burns(), false)
	end
	s.w:advance(6000)
	T.eq(s.burns(), true)
	T.eq(s.playing("cdr_butt") + s.playing("cdr_match_hand"), 0)
	s = smoking()
	for _ = 1, 40 do
		if s.playing("cdr_butt") == 0 then s.w:advance(50) end
	end
	T.eq(s.playing("cdr_butt"), 1)
	s.w.G.SendScriptCallback("actor_on_net_destroy")
	T.eq(s.playing("cdr_butt"), 0)
	s.w:advance(2000)
	T.eq(s.burns(), false)
end)

T.test("item menu: shown over a body in reach only, starts the pouring", function()
	local s = game()
	local P = s.w.G.cdr_player
	T.eq(P.menu_pour(), "st_cdr_pl_menu")
	s.w.target = nil
	T.eq(P.menu_pour(), false)
	s.w.target = s.body
	P.pour_from_menu(s.w:actor():object("kerosene"))
	s.w:advance(8000)
	T.eq(s.soaked(), true)
	T.eq(P.menu_pour(), false)
end)

T.test("a can with more in it loses one use", function()
	local s = game{ uses = 3 }
	s.press() s.w:advance(8000)
	T.eq(s.left, 2)
	T.eq(s.has("kerosene"), true)
end)

T.test("the body goes while fuel is poured: everything comes back", function()
	local s = game()
	s.press() s.w:advance(3000)
	s.w:release(s.id)
	s.w:advance(500)
	T.eq(s.w.input, true)
	T.eq(s.weapon, "back")
end)

return T.run()
