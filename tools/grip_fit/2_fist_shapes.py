import sys, os, json
T = r"F:\Claude Code\mods\corpse-dragging\tools"; sys.path.insert(0, T)
from cdr_rig import *
import pickle
SH = os.path.join(EXT,"unpacked","anomaly","meshes","dynamics","workshop_room","lopata.ogf")
v=np.array(cdr_ogf.submeshes(SH)[0]["pos"])
for y in (0.6,0.9,1.2,1.5,1.8):
    q=v[abs(v[:,1]-y)<0.12]; print("SHAFT",y,len(q), q.min(0).round(4) if len(q) else "", q.max(0).round(4) if len(q) else "")
print("VR", v.min(0), v.max(0))
mesh=[o for o in bpy.data.objects if o.type=="MESH"]
def dq(n): return (P[n].matrix.to_3x3() @ REST[n].transposed())
SEQ=("finger0","finger01","finger02","finger1","finger11","finger12","finger2","finger21","finger22")
cands={}
for a,f,s in (("cr_idle_10_0",33,"l"),("norm_torso_10_idle_1",40,"l"),("dmg_norm_torso_10_aim_0",26,"l"),("stoya_kurit_in2",132,"l"),("norm_torso_5_run_1",8,"r"),("norm_torso_5_idle_0",5,"r"),("norm_torso_5_run_1",8,"l")):
    if a not in bpy.data.actions: print("no",a); continue
    use(bpy.data.actions[a]); bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    h=dq("bip01_%s_hand"%s); cum=[h.transposed()@dq("bip01_%s_%s"%(s,j)) for j in SEQ]
    if s=="r":
        M=Matrix.Diagonal((-1,1,1)); cum=[M@m@M for m in cum]
    out={}
    dg=bpy.context.evaluated_depsgraph_get()
    pts=[]
    # pose the left hand with these deltas in the rest pose
    arm.animation_data.action=None
    for scale in (0.7,0.8,0.9,1.0):
        for pb in P: pb.matrix_basis=Matrix()
        bpy.context.view_layer.update()
        for k in range(3):
            prev=Matrix.Identity(3); acc=Matrix.Identity(3)
            for j in range(3):
                c=cum[k*3+j]; loc=(prev.transposed()@c).to_quaternion(); prev=c
                ax,an=loc.to_axis_angle(); an=an if an<=math.pi else an-2*math.pi
                acc=acc@Matrix.Rotation(an*(scale if k else 1),3,ax)
                set_world("bip01_l_"+SEQ[k*3+j], acc)
        dg=bpy.context.evaluated_depsgraph_get(); dg.update()
        res=[]
        for o in mesh:
            gi={g.index:g.name for g in o.vertex_groups}
            e=o.evaluated_get(dg); m=e.to_mesh()
            for vv,ov in zip(m.vertices,o.data.vertices):
                best=max(ov.groups,key=lambda g:g.weight,default=None)
                if best and ("l_hand" in gi[best.group] or "l_finger" in gi[best.group]):
                    res.append((gi[best.group],tuple(e.matrix_world@vv.co-P["bip01_l_hand"].head)))
            e.to_mesh_clear()
        out[scale]=res
    cands[a+"_"+s]=(out,[[list(r) for r in c] for c in cum])
    print("OK",a,s,len(res))
pickle.dump(dict(c=cands,axes=[list(HEAD["bip01_l_"+n]-HEAD["bip01_l_hand"]) for n in ("finger1","finger2","finger0")],fo=list(HEAD["bip01_l_hand"]-HEAD["bip01_l_forearm"])),open(sys.argv[-1],"wb"))
