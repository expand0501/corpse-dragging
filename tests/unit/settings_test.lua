-- Offline tests: which row of the MCM lists a body belongs to (tools\lua-test.ps1 -Mod corpse-dragging).
local T = require("harness")

-- classes as the game has them (class_registrator.script): none for lurker and psysucker
local C = { bloodsucker_s = 1, chimera_s = 2, dog_s = 3, tushkano_s = 4 }

local function load(options)
	local s = {
		clsid = C, IsStalker = function(b) return b.stalker == true end,
		ui_mcm = { get = function(path) return options[path:match("/(.*)")] end },
		cdr_bodies = { is_tiny = function(b) return b:clsid() == C.tushkano_s end },
	}
	return T.load_script("cdr_settings", s)
end
local function body(cls, sec, stalker) return { stalker = stalker, clsid = function() return cls end, section = function() return sec end } end
local LURKER, PSY = body(C.chimera_s, "lurker_1_normal"), body(C.bloodsucker_s, "psysucker_white")
local CHIMERA, SUCKER = body(C.chimera_s, "chimera_strong"), body(C.bloodsucker_s, "bloodsucker_normal")

T.test("lurker and psysucker have rows of their own: heavy, throw, toss, ash", function()
	local s = load({})
	T.eq(s.body_type(LURKER).key, "lurker")
	T.eq(s.body_type(LURKER).ash, "cdr_ash_dog")
	T.eq(s.is_heavy(LURKER), false)
	T.eq(s.is_heavy(CHIMERA), true)
	T.eq(s.can_throw(LURKER) or s.can_toss(LURKER), false)
	T.eq(s.can_toss(PSY), true)
	s = load({ heavy_lurker = true, heavy_chimera = false, heavy_psysucker = true, throw_psysucker = true })
	T.eq(s.is_heavy(LURKER), true)
	T.eq(s.is_heavy(CHIMERA), false)
	T.eq(s.is_heavy(PSY), true)
	T.eq(s.is_heavy(SUCKER), false)
	T.eq(s.can_throw(PSY) and not s.can_toss(PSY), true)
	T.eq(s.can_toss(SUCKER) and not s.can_throw(SUCKER), true)
end)

T.test("stalkers, a class in no row", function()
	local s = load({ heavy_stalker = true })
	T.eq(s.is_heavy(body(99, "stalker", true)), true)
	T.eq(s.can_toss(body(99, "stalker", true)), true)
	T.eq(s.body_type(body(99, "crow")), nil)
	T.eq(s.is_heavy(body(99, "crow")) or s.can_throw(body(99, "crow")) or s.can_toss(body(99, "crow")), false)
end)

return T.run()
