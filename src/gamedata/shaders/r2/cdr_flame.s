-- Corpse Dragging by Expand: flames on a burning body (tools\cdr_flame_particle.py). DX9: the game's own particle shader, with its long fade
function normal(shader, t_base, t_second, t_detail)
	shader:begin	("particle", "particle")
			: sorting	(3, false)
			: blend		(true, blend.srcalpha, blend.one)
			: aref 		(false, 0)
			: zb 		(true, false)
			: fog		(false)
	shader:sampler	("s_base")      :texture	(t_base)
	shader:sampler	("s_position")  :texture	("$user$position") : f_none ()
end
