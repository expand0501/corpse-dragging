import pickle,sys,numpy as np
sys.path.insert(0,"F:/Claude Code/mods/corpse-dragging/tools"); import cdr_ogf
v=np.array(cdr_ogf.submeshes("F:/Claude Code/external/unpacked/anomaly/meshes/dynamics/workshop_room/lopata.ogf")[0]["pos"])
t=v[v[:,1]>1.8]; print("top",t.min(0).round(3),t.max(0).round(3)); cz=(t[:,2].min()+t[:,2].max())/2
R=(t[:,0].max()-t[:,0].min())/2*0.67; print("radius",R)
D=pickle.load(open(sys.argv[1],"rb")); f1,f2,f0=map(np.array,D["axes"])
nz=lambda a:a/np.linalg.norm(a)
T0=nz(f1-f2); F=nz((f1+f2)/2); F=nz(F-T0*(F@T0)); N=np.cross(F,T0)
print("thumb side",T0.round(2),"fingers",F.round(2),"normal",N.round(2))
rng=np.random.default_rng(1)
res=[]
for nm,(o,c) in D["c"].items():
  for sc,pts in o.items():
    G=np.array([p[0].replace("bip01_l_","") for p in pts]); X=np.array([p[1] for p in pts])
    idx={g:np.where(G==g)[0] for g in set(G)}
    def cost(q,full=False):
        a,b,x,n=q; u=nz(T0+F*a+N*b); p=F*x+N*n
        d=X-p; d=np.linalg.norm(d-np.outer(d@u,u),axis=1)
        th=np.isin(G,["finger0","finger01","finger02"])
        pen=np.clip(R-d,0,None); s=(pen[~th]**2).sum()*400+(pen[th]**2).sum()*150
        gap={}
        for g in ("hand","finger1","finger11","finger12","finger2","finger21","finger22","finger02"):
            gap[g]=d[idx[g]].min()-R if g in idx else 0; s+= max(gap[g],0)**2*(1500 if g!="finger02" else 300)
        s+= (np.hypot(a,b)/.6)**4*.02
        return (s,pen.max(),gap) if full else s
    best=(9,None)
    for sgn in(1,-1):
      for k in range(1500):
        q=np.array([rng.uniform(-.5,.5),rng.uniform(-.3,.3),rng.uniform(.04,.12),sgn*rng.uniform(.0,.06)]); s=cost(q)
        if s<best[0]: best=(s,q)
    st=np.array([.1,.1,.01,.01]); 
    for k in range(3000):
        q=best[1]+rng.normal(size=4)*st*(1-k/3300)*.6; s=cost(q)
        if s<best[0]: best=(s,q)
    s,p,g=cost(best[1],True); res.append((s,nm,sc,best[1].round(3),p,g))
res.sort(key=lambda r:r[0])
for r in res[:8]: print(round(r[0],3),r[1],r[2],r[3],"pen %.3f"%r[4],{k:round(float(x),3) for k,x in r[5].items()})
