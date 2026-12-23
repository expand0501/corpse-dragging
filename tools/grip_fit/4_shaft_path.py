import sys, os, json
T = r"F:\Claude Code\mods\corpse-dragging\tools"
out=sys.argv[-1]
src = open(os.path.join(T, "cdr_shaft_grip.py"), encoding="utf-8").read().replace("os.path.dirname(os.path.abspath(__file__))", repr(T)).split("acts = [build(")[0]
exec(compile(src, "dig", "exec"))
D0=[]
for nm,keys,bow in (("cdr_dig_0",DIG_KEYS,0),("cdr_pat_0",PAT_KEYS,0),("cdr_mourn_0",MOURN_KEYS,32)):
    act=build(nm,keys,poser(nm,keys,bow))
    for f in range(0,keys[-1][0]+1,3):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        u=Vector(curve(6,f,keys)).normalized(); tip=Vector(curve(5,f,keys)); n=held[nm,f][2]; g=float(curve(8,f,keys))
        sp=(P["bip01_spine2"].matrix.to_3x3()@REST["bip01_spine2"].transposed())
        D0.append(dict(m=nm,f=f,left=1.0,g=g,tip=list(tip),u=list(u),n=list(n),r=list(P['bip01_r_upperarm'].head),l=list(P['bip01_l_upperarm'].head),sp=[list(r) for r in sp]))
R0={s:dict(a=list(HEAD['bip01_%s_forearm'%s]-HEAD['bip01_%s_upperarm'%s]),f=list(HEAD['bip01_%s_hand'%s]-HEAD['bip01_%s_forearm'%s])) for s in "rl"}
json.dump(dict(R=R0,d=D0),open(out,"w"))
