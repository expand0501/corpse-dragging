// Corpse Dragging by Expand: spilled fuel (tools\cdr_wet_patch.py)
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
	O.mid	= float4(I.P.xyz - 1.000 * ((2 * I.Tex0.x - 1) * m_V[0].xyz + (1 - 2 * I.Tex0.y) * m_V[1].xyz), saturate(I.Color.a / 0.75));
	return O;
}
