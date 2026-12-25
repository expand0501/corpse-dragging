// Corpse Dragging by Expand: flames on a burning body (tools\cdr_flame_particle.py)
#include "common.h"

struct v2p_flame
{
	float2	tc		: TEXCOORD0;
	float2	at		: TEXCOORD1;	// distance along the view, fog
	float4	color	: COLOR;
	float4	hpos	: SV_Position;
};

v2p_flame main(v_TL I)
{
	v2p_flame O;
	O.hpos	= mul(m_VP, I.P);
	O.tc	= I.Tex0;
	O.at	= float2(O.hpos.w, saturate(calc_fogging(float4(I.P.xyz, 1))));
	O.color	= I.Color.bgra;
	return O;
}
