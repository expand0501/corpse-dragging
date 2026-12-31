"""Corpse Dragging: spilled fuel as one wet patch over the body and the ground around it (Expand 2026-12-31).

Two still particles at the place the fuel lands on, each a square that faces the camera and is only a window: the shaders look up the real
surface behind every pixel (as cdr_ground does) and decide there. Drawn in the engine's wall mark pass, before the light:
cdr_wet        darkens the surface's own colour
cdr_wet_gloss  adds gloss, kept in the alpha of the same picture: sun, lamps and the torch then shine on it by themselves
The patch grows by itself: the particle's alpha rises (TargetColor) and the shaders read it as size. DX10/DX11 only; on DX9 nothing is drawn.
It lies in the world: a body that is dragged away leaves it.

Run:  python cdr_wet_patch.py
"""
import os

import cdr_ground_decal as g

GD = os.path.join(os.path.dirname(g.HERE), "src", "gamedata")
RADIUS = 0.65         # m, fully grown
FIRST = 0.18          # share of the radius at the start
UP, DOWN = 0.40, 0.45 # m over and under the middle that still get wet
WINDOW = 1.0          # m, half size of the square: covers the patch from every side also at arm's length
DARK = 0.70, 0.73, 0.77   # what wet takes from the surface's red, green, blue; 0.5 was hardly seen on clothes (run 20261231-024518)
GLOSS = 0.60          # gloss added evenly; taken over a darkening applied twice, else it lights the clothes up again; in spots it looked like camouflage, 0.96 like plastic (run 20261231-152158)
GROW = 0.7            # speed of the growth; the engine's 8 bit steps stop alpha at about 0.8, FULL is where the shader calls it grown
FULL = 0.75

S = """-- Corpse Dragging by Expand: spilled fuel (tools\\cdr_wet_patch.py)
function normal(shader, t_base, t_second, t_detail)
	shader:begin	("cdr_wet", "%(ps)s")
			: sorting	(1, false)
			: blend		(true, %(blend)s)
			: zb 		(false, false)
			: fog		(false)
			: wmark		(true)
	shader:dx10texture	("s_base", t_base)
	shader:dx10texture	("s_position", "$user$position")
	shader:dx10sampler	("smp_base")
	shader:dx10color_write_enable(%(write)s)
end
"""
VS = """// Corpse Dragging by Expand: spilled fuel (tools\\cdr_wet_patch.py)
#include "common.h"

struct v2p_wet
{
	float4	at		: TEXCOORD0;	// place in the world, distance along the view
	nointerpolation float4	mid	: TEXCOORD1;	// middle of the patch, how far it has grown
	float4	hpos	: SV_Position;
};

v2p_wet main(v_TL I)
{
	v2p_wet O;
	O.hpos	= mul(m_VP, I.P);
	O.at	= float4(I.P.xyz, O.hpos.w);
	// the engine puts the corners at middle -+ right * half, middle +- up * half
	O.mid	= float4(I.P.xyz - %(window)s * ((2 * I.Tex0.x - 1) * m_V[0].xyz + (1 - 2 * I.Tex0.y) * m_V[1].xyz), saturate(I.Color.a / %(full)s));
	return O;
}
"""
PS = """// Corpse Dragging by Expand: spilled fuel (tools\\cdr_wet_patch.py)
#include "common.h"

#ifndef USE_MSAA
#define CDR_LOAD(t, p) t.Load(int3(p, 0))
#else
#define CDR_LOAD(t, p) t.Load(int2(p), 0)
#endif

struct p_wet
{
	float4	at		: TEXCOORD0;
	nointerpolation float4	mid	: TEXCOORD1;
	float4	hpos	: SV_Position;
};

float4 main(p_wet I) : SV_Target
{
	// the real surface behind this pixel, seen from the middle of the patch
	float	depth = CDR_LOAD(s_position, I.hpos.xy).z;
	float3	P = eye_position + (I.at.xyz - eye_position) * (depth / I.at.w);
	float3	D = P - I.mid.xyz;
	float	size = %(radius)s * lerp(%(first)s, 1, I.mid.w);
	float	r = length(D.xz) / size;
	clip(min(1.35 - r, depth - 0.01));

	// on sides the pattern is drawn out downwards: fuel runs
	float2	at = P.xz + P.y * float2(0.13, 0.11);
	float	lod = max(0, log2(depth * %(lod)s));
	float	grain = s_base.SampleLevel(smp_base, at / 1.3, lod).r;
	float	rim = s_base.SampleLevel(smp_base, at / 1.1, lod).g;
	float	wet = 1 - smoothstep(0.72, 0.95, r + (rim - 0.5) * 0.5);
	wet *= 1 - smoothstep(0.75, 1, D.y > 0 ? D.y / %(up)s : -D.y / %(down)s);
	%(out)s
}
"""


def put(sub, name, text):
    os.makedirs(os.path.join(GD, sub), exist_ok=True)
    open(os.path.join(GD, sub, name), "w", newline="\r\n", encoding="ascii").write(text)


def effect(shader):
    t = "\n".join(g.effect(WINDOW))
    for a, b in (("burnt ground, half size %g m (tools\\cdr_ground_decal.py)" % WINDOW, "spilled fuel (tools\\cdr_wet_patch.py)"), ("flags = %d" % (1 | 1 << 15 | 1 << 21), "flags = 1"),
                 ("shader = cdr_ground", "shader = " + shader), ("[align_to_path]\ndefault_rotation = -1.5708, 0, 0\n\n", ""),
                 ("v0 = 0, 0, 0.01", "v0 = 0, 0, 0"), ("flt_0001 = 0.6", "flt_0001 = %g" % GROW)):
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    return t


if __name__ == "__main__":
    k = dict(window="%.3f" % WINDOW, full=FULL, radius=RADIUS, first=FIRST, up=UP, down=DOWN, lod="%.4f" % (g.N / g.TILE_GRAIN * 0.0012))
    dark = "// multiplies the surface by twice the result: 0.5 leaves it as it is\n\tfloat3 left = 1 - wet * (0.85 + 0.3 * grain) * float3(%g, %g, %g);\n\treturn float4(0.5 * left * left, 1);" % DARK
    gloss = "return float4(0, 0, 0, wet * %g);" % GLOSS
    put("shaders\\r3", "cdr_wet.vs", VS % k)
    for name, out, blend, write in (("cdr_wet", dark, "blend.destcolor, blend.srccolor", "true, true, true, false"),
                                    ("cdr_wet_gloss", gloss, "blend.one, blend.one", "false, false, false, true")):
        put("shaders\\r3", name + ".ps", PS % dict(k, out=out))
        put("shaders\\r3", name + ".s", S % dict(ps=name, blend=blend, write=write))
        for r, more in (("r1", ""), ("r2", g.S9_R2)):
            put("shaders\\" + r, name + ".s", (g.S9 % more).replace("burnt ground (tools\\cdr_ground_decal.py)", "spilled fuel (tools\\cdr_wet_patch.py)"))
        put("particles\\cdr", name + ".pe", effect(name))
