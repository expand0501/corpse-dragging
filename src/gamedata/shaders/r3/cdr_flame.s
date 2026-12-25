-- Corpse Dragging by Expand: flames on a burning body (tools\cdr_flame_particle.py). As particles\alpha_add, with a pixel shader of our own that does the depth test
function normal(shader, t_base, t_second, t_detail)
	shader:begin	("cdr_flame", "cdr_flame")
			: sorting	(3, false)
			: blend		(true, blend.srcalpha, blend.one)
			: aref 		(false, 0)
			: zb 		(false, false)
			: fog		(false)
	shader:dx10texture	("s_base", t_base)
	shader:dx10texture	("s_position", "$user$position")
	shader:dx10sampler	("smp_base")
end
