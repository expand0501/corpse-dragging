-- Offline tests: a body caught on a gate is freed along the way its dragger walked (cdr_pull free_step).
-- Flat ground, one body part of 40 kg, a wall from x = -10 to 0 at z = 0: the NPC walks along its front side, round its end at
-- x = 0 and back behind it; in front the wall meets a post at x = -2.
-- A leg hangs for 2.5 s before the end of the wall, so the body is late and gets pulled straight at it. Only the game can show real ragdolls and real gates.
local T = require("harness")

local function vec(x, y, z)
	return { x = x or 0, y = y or 0, z = z or 0, set = function(s, a, b, c) s.x, s.y, s.z = a, b, c return s end }
end

-- way = points { x, z } the NPC walks, 1.2 m/s; it stands while the body is freed.
local function drag(way, opts)
	local w, frame, log = { now = 100000 }, nil, {}
	local p, v, force = vec(way[1][1] + (opts and opts.ahead or -0.8), 0.2, way[1][2]), vec(), vec()
	local element = {
		get_mass = function() return 40 end,
		global_transform = function() return { c = p } end,
		get_linear_vel = function(_, o) o.x, o.y, o.z = v.x, v.y, v.z end,
		get_angular_vel = function(_, o) o.x, o.y, o.z = 0, 0, 0 end,
		apply_force = function(_, x, y, z) force.x, force.y, force.z = force.x + x, force.y + y, force.z + z end,
	}
	local shell = { get_elements_number = function() return 1 end, get_element_by_order = function() return element end }
	local body = { id = function() return 10 end, section = function() return "dog" end, alive = function() return false end, clsid = function() return "dog" end,
		get_physics_shell = function() return shell end, bone_position = function() end, position = function() return p end }
	local at, face = vec(way[1][1], 0, way[1][2]), vec(1)
	local npc = { id = function() return 1 end, alive = function() return true end, position = function() return at end, direction = function() return face end,
		bone_position = function() return vec(at.x - face.x * 0.45 + face.z * 0.28, 0.8, at.z - face.z * 0.45 - face.x * 0.28) end }
	local m = T.load_script("cdr_pull", {
		clsid = setmetatable({}, { __index = function(_, k) return k end }), vector = vec, time_global = function() return w.now end,
		IsMonster = function() return true end, IsStalker = function() return false end,
		level = { object_by_id = function(id) return id == 10 and body or npc end },
		cdr_settings = { get = function() return { strength = 1, debug = false } end, bone_id = function() end, log = function(f, ...) log[#log + 1] = f end },
		cdr_sound = { drag = function() end, drag_end = function() end },
		RegisterScriptCallback = function(_, f) frame = f end, UnregisterScriptCallback = function() end,
	})
	if opts and opts.off then m.FREE.at = 99 end
	T.ok(m.start(npc, body, p.x, p.y, p.z))
	local i, stood, hung, far, back = 2, 0, 0, -100, 0 -- back = m the body was pulled back
	for _ = 1, 6000 do
		w.now = w.now + 10
		local dx, dz = way[i][1] - at.x, way[i][2] - at.z
		local l = math.sqrt(dx * dx + dz * dz)
		if l < 0.05 then
			i = i + 1
			if not way[i] then return "arrived", stood, p, back end
		else
			dx, dz = dx / l, dz / l
			local ok, why = m.steer(10, npc, dx, dz, true)
			if not ok then return why, stood, p end
			if m.freeing(10) then stood = stood + 10
			else at.x, at.z, face.x, face.z = at.x + dx * 0.012, at.z + dz * 0.012, dx, dz end
		end
		force.x, force.y, force.z = 0, 0, 0
		frame()
		for _, k in ipairs({ "x", "y", "z" }) do v[k] = v[k] + force[k] / 40 * 0.01 end
		local speed = math.sqrt(v.x * v.x + v.z * v.z)
		local slower = math.max(0, 1 - 8 * 0.01 / math.max(speed, 0.001)) -- the ground holds it back
		v.x, v.z = v.x * slower, v.z * slower
		local nx, nz = p.x + v.x * 0.01, p.z + v.z * 0.01
		if (p.z < 0) ~= (nz < 0) and nx < 0 then nz, v.z = p.z, 0 end -- the wall
		if p.z < 0 and p.x > -2 and nx <= -2 then nx, v.x = p.x, 0 end -- the post
		if opts and opts.late and p.x > -1.2 and nx > -1.2 and hung < 2500 then hung, nx, nz, v.x, v.z = hung + 10, p.x, p.z, 0, 0 end
		back = math.max(back, far - p.x)
		far = math.max(far, p.x)
		if opts and opts.hangs and p.x > 6 and hung < 2500 then hung, nx, nz, v.x, v.z = hung + 10, p.x, p.z, 0, 0 end
		if opts and opts.pinned and w.now > 102000 then nx, nz, v.x, v.z = p.x, p.z, 0, 0 end
		p.x, p.y, p.z = nx, math.max(0, p.y + v.y * 0.01), nz
	end
	return "never ends", stood, p
end

local GATE = { { -1, -0.35 }, { 0.2, -0.35 }, { 0.2, 0.35 }, { -10, 0.35 } }

T.test("straight on: the body follows, the NPC never stands", function()
	local how, stood = drag({ { 1, 2 }, { 12, 2 } })
	T.eq(how, "arrived")
	T.eq(stood, 0)
end)

T.test("round the end of a gate: without the freeing the drag fails, with it the body comes along", function()
	local how = drag(GATE, { late = true, off = true })
	T.eq(how, "snagged")
	local how2, stood, p = drag(GATE, { late = true })
	T.eq(how2, "arrived")
	T.ok(stood > 0 and stood < 9000, "stood " .. stood)
	T.ok(p.z > 0, "behind the gate")
end)

T.test("a body that lay ahead of the NPC is not pulled back to where the drag began", function()
	local how, stood, _, back = drag({ { 1, 2 }, { 14, 2 } }, { ahead = 1.6, hangs = true })
	T.eq(how, "arrived")
	T.ok(stood > 0, "it was caught")
	T.ok(back < 1, "pulled back " .. back)
end)

T.test("a body that can't be freed is let go after 6 s", function()
	local how, stood = drag({ { 1, 2 }, { 12, 2 } }, { pinned = true })
	T.eq(how, "snagged")
	T.ok(stood >= 5900 and stood <= 6200, "stood " .. stood)
end)

return T.run()
