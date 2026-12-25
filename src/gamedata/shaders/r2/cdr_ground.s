-- Corpse Dragging by Expand: burnt ground (tools\cdr_ground_decal.py). DX9 draws nothing; without this file the game would stop
function normal(shader, t_base, t_second, t_detail)
	shader:begin	("particle", "particle")
			: sorting	(3, false)
			: blend		(true, blend.zero, blend.one)
			: aref 		(false, 0)
			: zb 		(true, false)
			: fog		(false)
	shader:sampler	("s_base")      :texture	(t_base)
	shader:sampler	("s_position")  :texture	("$user$position") : f_none ()
end
