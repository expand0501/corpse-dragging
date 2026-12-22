import sys, json
T = r"F:\Claude Code\mods\corpse-dragging\tools"; sys.path.insert(0, T)
from cdr_rig import *
def dq(n): return (P[n].matrix.to_3x3() @ REST[n].transposed())
rows=[]
for a in list(bpy.data.actions):
    use(a); l=int(a.frame_range[1])
    for f in {l//3, 2*l//3}:
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        r={"a":a.name,"f":f}
        for s in "rl":
            sp,cl,up,fo,ha=[dq(n) for n in ("bip01_spine2","bip01_%s_clavicle"%s,"bip01_%s_upperarm"%s,"bip01_%s_forearm"%s,"bip01_%s_hand"%s)]
            q=(up.transposed()@fo).to_quaternion(); ax,an=q.to_axis_angle(); 
            if an>math.pi: an=2*math.pi-an; ax=-ax
            r[s]=dict(ax=list(ax),an=math.degrees(an),h=list((fo.transposed()@ha).to_quaternion()),up=list((sp.transposed()@up).to_quaternion()),cl=list((sp.transposed()@cl).to_quaternion()))
        rows.append(r)
json.dump(rows,open(sys.argv[-1],"w"))
