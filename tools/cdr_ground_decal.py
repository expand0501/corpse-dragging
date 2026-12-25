"""Corpse Dragging: burnt ground as a decal of our own, instead of the engine's wall marks (which it cuts off along the ground's collision triangles).

One layer = one flat, still particle (cdr_ground_NN.pe, half size LADDER[NN]) lying on the ground. Its shader (cdr_ground.s/.vs/.ps, DX10/DX11 only; on DX9 the .s in r1 and r2 draws nothing) is
drawn in the engine's wall mark pass and looks up the real surface behind every pixel, so the soot follows the ground without edges or gaps.
Several layers of different size, added one after another, make a patch that grows and ends softly.

Run:  python cdr_ground_decal.py <gamedata folder>     writes the shader, the texture and the effects there
      python cdr_ground_decal.py preview <png> <ground picture> <px per m> <x> <y>
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEXCONV = os.path.join(WS, "tools", "texmerge", "third_party", "atak", "bin", "texconv.exe")

LADDER = [round(0.186 * 1.16 ** i, 3) for i in range(21)]   # half sizes in m (0.19 to 3.6): each fire takes the nearest ones; same numbers as GROUND_* in cdr_burn.script
LAYERS = [round(0.35 + 0.85 * i / 11, 3) for i in range(12)]   # of one fire, per m of fire radius, as LAYER* in cdr_burn.script (picked in the game 2026-12-25 as 24 layers of SOOT 0.30)
SOOT = 0.51           # what one layer takes from the ground's light in its middle
CORE = 0.45           # share of a layer's radius that is evenly dark; from there it fades out to the rim
RAGGED = 0.38         # how far the noise pushes the rim in and out, per radius
STEEP = 0.05, 0.3    # cosine between a surface and the layer: no soot under the first (87 deg), all of it over the second (73 deg)
RISE = 0.04, 0.12     # m over the ground: what is neither grass nor terrain (props, grave mounds, bare level meshes) is sooted fully up to the first, not at all from the second
RIM = 0, 0.09         # the same for what has bones: black at the ash pile's edge, about half dark on its flat rim (4.5 cm high), clean from the heap on
LEVEL = 0.35, 0.75    # and only where such a surface lies about level (cosine): the pile's rim, not the sides of boots
SOFT = 2.5            # the layers multiply: with this power the fade looks even, not black almost to its end
REACH = 0.12          # m above and below the layer's plane that take the full soot; it is gone at three times this
LAYER_UP = 0.02      # m from the ground to a layer, as in cdr_burn.script
TAGS = "SSFX_MV_LOADED"   # include guard of Screen Space Shaders' screenspace_mvectors.h: it is there, so surfaces are tagged
TILE_GRAIN, TILE_RIM = 1.3, 2.9     # m per repeat of the noise texture
N = 512

S = """-- Corpse Dragging by Expand: burnt ground (tools\\cdr_ground_decal.py)
function normal(shader, t_base, t_second, t_detail)
	shader:begin	("cdr_ground", "cdr_ground")
			: sorting	(1, false)
			: blend		(true, blend.destcolor, blend.srccolor)
			: zb 		(false, false)
			: fog		(false)
			: wmark		(true)
	shader:dx10texture	("s_base", t_base)
	shader:dx10texture	("s_position", "$user$position")
	shader:dx10texture	("s_cdr_tag", "$user$ssfx_motion_vectors")
	shader:dx10texture	("s_cdr_heat", "$user$heat")
	shader:dx10sampler	("smp_base")
	shader:dx10color_write_enable(true, true, true, false)
end
"""
S9 = """-- Corpse Dragging by Expand: burnt ground (tools\\cdr_ground_decal.py). DX9 draws nothing; without this file the game would stop
function normal(shader, t_base, t_second, t_detail)
	shader:begin	("particle", "particle")
			: sorting	(3, false)
			: blend		(true, blend.zero, blend.one)
			: aref 		(false, 0)
			: zb 		(true, false)
			: fog		(false)
	shader:sampler	("s_base")      :texture	(t_base)
%send
"""
S9_R2 = """	shader:sampler	("s_position")  :texture	("$user$position") : f_none ()
"""
VS = """// Corpse Dragging by Expand: burnt ground (tools\\cdr_ground_decal.py)
#include "common.h"

struct v2p_ground
{
	float2	tc		: TEXCOORD0;
	float4	at		: TEXCOORD1;	// place in the world, distance along the view
	float4	color	: COLOR;
	float4	hpos	: SV_Position;
};

v2p_ground main(v_TL I)
{
	v2p_ground O;
	O.hpos	= mul(m_VP, I.P);
	O.tc	= I.Tex0;
	O.at	= float4(I.P.xyz, O.hpos.w);
	O.color	= I.Color.bgra;
	return O;
}
"""
PS = """// Corpse Dragging by Expand: burnt ground (tools\\cdr_ground_decal.py)
// Multiplies the ground by twice the result: 0.5 leaves it as it is.
#include "common.h"

#ifndef USE_MSAA
Texture2D	s_cdr_tag;
Texture2D	s_cdr_heat;
#define CDR_LOAD(t, p) t.Load(int3(p, 0))
#else
Texture2DMS<float4, MSAA_SAMPLES>	s_cdr_tag;
Texture2DMS<float4, MSAA_SAMPLES>	s_cdr_heat;
#define CDR_LOAD(t, p) t.Load(int2(p), 0)
#endif
uniform float4	bus_cdr_heat;	// x = 1 from cdr_burn: this engine draws the heat picture in every frame (Quark does not, an old one stays in it)

struct p_ground
{
	float2	tc		: TEXCOORD0;
	float4	at		: TEXCOORD1;
	float4	color	: COLOR;
	float4	hpos	: SV_Position;
};

float4 main(p_ground I) : SV_Target
{
	// people, bodies and the ash pile: Atmospherics tags what has bones with -0.7, Screen Space Shaders alone has only the heat picture
	float	tag = CDR_LOAD(s_cdr_tag, I.hpos.xy).z;
	bool	bones = abs(tag + 0.7) < 0.05 || CDR_LOAD(s_cdr_heat, I.hpos.xy).x * bus_cdr_heat.x > 0.002;
	bool	grass = abs(tag + 0.525) < 0.05;
#ifdef %(macro)s
	bool	ground = grass || (tag > -0.35 && tag < -0.05);	// grass and terrain
#else
	bool	ground = true;	// no tags without Screen Space Shaders
#endif

	// steps of the flat layer from this pixel to the next ones: they turn a way in the world into a way on the picture
	float3	a = ddx(I.at.xyz), b = ddy(I.at.xyz);
	float2	ta = ddx(I.tc), tb = ddy(I.tc);

	// the real surface behind this pixel
	float4	surface = CDR_LOAD(s_position, I.hpos.xy);
	float	depth = surface.z;
	float3	P = eye_position + (I.at.xyz - eye_position) * (depth / I.at.w);
	float3	D = P - I.at.xyz;

	float3	n = cross(a, b);
	float	area = dot(n, n);
	clip(area - 1e-20);
	float	above = dot(D, n) * (n.y < 0 ? -1 : 1) / sqrt(area), high = abs(above);
	float2	tc = I.tc + ta * (dot(cross(D, b), n) / area) + tb * (dot(cross(a, D), n) / area);
	float	r = length(tc - 0.5) * 2;
	clip(1 - r);

	float	lod = max(0, log2(depth * %(lod)s));
	float	grain = s_base.SampleLevel(smp_base, P.xz / %(tile_grain)s, lod).r;
	float	rim = s_base.SampleLevel(smp_base, P.xz / %(tile_rim)s, lod).g;

	float	soot = 1 - smoothstep(%(core)s, 1, r + (rim - 0.5) * %(ragged)s * smoothstep(0, 0.5, r));
	soot *= (1 - smoothstep(0.93, 1, r)) * (0.6 + 0.8 * grain) * %(soot)s * I.color.a;
	soot *= saturate((3 * %(reach)s - high) / (2 * %(reach)s));
	// none on what stands upright; grass (tagged -0.5 to -0.55) takes it whichever way its blades lean
	float3	up = mul((float3x3)m_V, n * (n.y < 0 ? -1 : 1)) / sqrt(area);
	float	face = dot(gbuf_unpack_normal(surface.xy), up);
	soot *= grass ? 1 : smoothstep(%(steep0)s, %(steep1)s, face);
	// the ash pile's rim and the foot of things go over into the soot, the rest of them stays clean
	if (bones || !ground)
	{
		float	y = above + %(up)s + (grain - 0.5) * 0.03;
		float	k = bones ? saturate((%(rim1)s - y) / (%(rim1)s - %(rim0)s)) : saturate((%(rise1)s - y) / (%(rise1)s - %(rise0)s));
		soot *= pow(k, %(soft)s) * (bones ? smoothstep(%(level0)s, %(level1)s, face) : 1);
	}
	return float4(0.5 * (1 - soot * float3(1.0, 1.02, 1.05)), 1);
}
"""


def tiling_noise(rng, cells, octaves, gain=0.55):
    """Smooth noise that repeats without a seam, spread evenly over 0..1."""
    out, amp = np.zeros((N, N)), 1.0
    for o in range(octaves):
        c = cells * 2 ** o
        g = rng.random((c, c))
        g = np.pad(g, 4, mode="wrap")
        size = int(round(N * (c + 8) / c))
        im = np.asarray(Image.fromarray(g.astype(np.float32)).resize((size, size), Image.BICUBIC))
        off = int(round(N * 4 / c))
        out += amp * im[off:off + N, off:off + N]
        amp *= gain
    rank = out.ravel().argsort().argsort().reshape(N, N) / (N * N - 1)
    return rank


def noise():
    rng = np.random.default_rng(9)
    return tiling_noise(rng, 32, 4, 0.8), tiling_noise(rng, 6, 5)


def vec(v):
    return "%g, %g, %g" % ((v,) * 3 if np.isscalar(v) else tuple(v))


def effect(half):
    # sprite, face the way it "flies" (its speed only turns it: there is no Move action), one particle that stays
    flags = 1 | 1 << 15 | 1 << 21
    t = ["; Corpse Dragging by Expand - burnt ground, half size %g m (tools\\cdr_ground_decal.py)" % half, "[_effect]", "version = 1",
         "max_particles = 1", "flags = %d" % flags, "action_count = 3", "",
         "[sprite]", "shader = cdr_ground", "texture = cdr\\cdr_ground", "",
         "[align_to_path]", "default_rotation = -1.5708, 0, 0", "",
         "[action_0000]", "action_type = 21", "version = 1", "action_name = Source", "flags = 1", "flt_0000 = 0", "flt_0001 = 0.01", "flt_0002 = 0",
         "flt_0003 = 60", "flt_0004 = 0", "bool_0000 = on", "bool_0001 = on", ""]
    for i, v in enumerate((1, 0, 0, 2 * half, (0, 0, 0.01))):
        t += ["[domain_action_0000_%04d]" % i, "type = 0", "v0 = " + vec(v), "v1 = 0, 0, 0", "v2 = 0, 0, 0", ""]
    t += ["[action_0001]", "action_type = 10", "version = 1", "action_name = KillOld", "flags = 1", "flt_0000 = 100000", "bool_0000 = off", "",
          "[action_0002]", "action_type = 23", "version = 1", "action_name = TargetColor", "flags = 1", "flt_0000 = 1", "flt_0001 = 0.6",
          "flt_0002 = 0", "flt_0003 = 1", "vec_0000 = 1, 1, 1", ""]
    return t


def shader_text():
    return PS % dict(lod="%.4f" % (N / TILE_GRAIN * 0.0012), tile_grain=TILE_GRAIN, tile_rim=TILE_RIM, core=CORE, ragged=RAGGED, soot=SOOT, reach=REACH, steep0=STEEP[0], steep1=STEEP[1],
                     macro=TAGS, up=LAYER_UP, rise0=RISE[0], rise1=RISE[1], rim0=RIM[0], rim1=RIM[1], level0=LEVEL[0], level1=LEVEL[1], soft=SOFT)


def write(gd):
    for sub in ("shaders\\r1", "shaders\\r2", "shaders\\r3", "textures\\cdr", "particles\\cdr"):
        os.makedirs(os.path.join(gd, sub), exist_ok=True)
    for name, text in (("s", S), ("vs", VS), ("ps", shader_text())):
        open(os.path.join(gd, "shaders", "r3", "cdr_ground." + name), "w", newline="\r\n", encoding="ascii").write(text)
    for r, more in (("r1", ""), ("r2", S9_R2)):
        open(os.path.join(gd, "shaders", r, "cdr_ground.s"), "w", newline="\r\n", encoding="ascii").write(S9 % more)
    for i, half in enumerate(LADDER):
        open(os.path.join(gd, "particles", "cdr", "cdr_ground_%02d.pe" % (i + 1)), "w", newline="\r\n", encoding="ascii").write("\n".join(effect(half)))
    g, r = noise()
    png = os.path.join(gd, "textures", "cdr", "cdr_ground.png")
    Image.fromarray((np.dstack([g, r, g * 0]) * 255).round().astype(np.uint8)).save(png)
    subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC1_UNORM", "-m", "0", "-o", os.path.dirname(png), png], check=True, stdout=subprocess.DEVNULL)
    os.remove(png)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def light(x, z, radius, layers=len(LAYERS)):
    """What is left of the ground's light at x, z (m from the fire): the pixel shader's sums on flat ground."""
    g, m = noise()
    px = lambda t, tile: t[(z / tile * N).astype(int) % N, (x / tile * N).astype(int) % N]
    grain, rim, out = px(g, TILE_GRAIN), px(m, TILE_RIM), np.ones_like(x)
    for k in LAYERS[:layers]:
        half = min(LADDER, key=lambda h: abs(h - k * radius))
        r = np.hypot(x, z) / half
        soot = 1 - smooth(CORE, 1, r + (rim - 0.5) * RAGGED * smooth(0, 0.5, r))
        out *= 1 - soot * (1 - smooth(0.93, 1, r)) * (0.6 + 0.8 * grain) * SOOT
    return out


if __name__ == "__main__":
    if len(sys.argv) == 2:
        write(sys.argv[1])
    elif len(sys.argv) == 7 and sys.argv[1] == "preview":
        im = np.asarray(Image.open(sys.argv[3]).convert("RGB")).astype(float)
        ppm, cx, cy = map(float, sys.argv[4:])
        y, x = np.mgrid[0:im.shape[0], 0:im.shape[1]]
        l = 0.62 + 0.38 * light((x - cx) / ppm, (y - cy) / ppm, 1.5) ** 0.7  # about what the game left of fully burnt ground (live session 2026-12-25)
        Image.fromarray(np.clip(im * l[..., None], 0, 255).astype(np.uint8)).save(sys.argv[2])
    else:
        print(__doc__)
