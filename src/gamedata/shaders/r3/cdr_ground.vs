// Corpse Dragging by Expand: burnt ground (tools\cdr_ground_decal.py)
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
