# see README.md: <dir> [thumb turn of the top hand, turn of the lower hand]; needs st2.json, hv.pkl, d2.json, rest.json in <dir>; IT, PO = rounds, population
import sys,os,time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'opt.py')).read())

class Res: pass
def differential_evolution(f,B,args,maxiter,popsize,seed,**k):
    g=np.random.default_rng(seed);B=np.array(B);n=popsize*len(B);X=B[:,0]+g.random((n,len(B)))*(B[:,1]-B[:,0])
    if args[3] is not None: X[0]=np.clip(args[3],B[:,0],B[:,1])
    C=np.array([f(x,*args) for x in X])
    for it in range(maxiter):
        for i in range(n):
            a,b=g.integers(0,n,2);best=X[C.argmin()];F=.4+.5*g.random()
            v=X[i]+F*(best-X[i])+F*(X[a]-X[b]);v=np.where(g.random(len(B))<.8,v,X[i]);v=np.clip(v,B[:,0],B[:,1]);c=f(v,*args)
            if c<C[i]: X[i],C[i]=v,c
    r=Res();r.x=X[C.argmin()];return r
R=json.load(open(S+"/rest.json"));H={k:np.array(v) for k,v in R["H"].items()};HIP0=np.array(R["hip"]);QH=np.array(R["q"])
rx=lambda a:rot([1,0,0],np.radians(a));rz=lambda a:rot([0,0,1],np.radians(a));UPV=np.array([0,.6,1.])
def body(hips,hy,lean,yaw):
    q=rz(hy)@rx(-lean*.6)@QH;p=HIP0+np.array([hips[0],hips[1],-hips[2]]);hip=p.copy();prev="bip01_pelvis"
    for n,k in(("bip01_spine",.33),("bip01_spine1",.67),("bip01_spine2",1.)):
        p=p+q@(H[n]-H[prev]);q=rz(hy+(yaw-hy)*k)@rx(-lean*(.6+.4*k));prev=n
    sh={s:p+q@(H["bip01_%s_upperarm"%s]-H[prev]) for s in"lr"}
    return hip,sh,q,p+q@(H["bip01_neck"]-H[prev])
PS=np.radians(np.arange(0,101,20))
def rp(e,tt,q):
    c=ev('r',e,'idle10',tt[0],np.radians(tt[1]),q,1.19,True);sh=np.array(e["r"]);gy=(np.array(e["tip"])+np.array(e["u"])*1.19)[1]
    return c[0]+max(0,np.degrees(q)-55)**2/200+max(0,c[1]-30)**2/100+max(0,sh[1]+.10-gy)**2/.0009+max(0,c[4][1]-gy+.05)**2/.0016+max(0,c[4][2]-sh[2]+.12)**2/.0025
def cost(x,ph,tt,tl,prev,full=False):
    hx,hy_,hz,lean,yaw,tx,ty,ux,uy,low=x;hyaw=yaw*.4
    u=nz(np.array([ux,uy,ph["uz"] if "uz" in ph else 1.]));n=nz(UPV-u*(UPV@u));tip=np.array([tx,ty,ph["z"]])
    hip,sh,sp,neck=body((hx,hy_,hz),hyaw,lean,yaw)
    e=dict(u=u,n=n,tip=tip,sp=sp,l=sh["l"],r=sh["r"])
    a=min(ev("l",e,"idle10",tl[0],np.radians(tl[1]),q,low) for q in PS);er=dict(e,n=rot(u,np.radians(ph.get("roll",0)))@n);b=min(rp(er,tt,q) for q in PS)
    d=9
    for g in np.linspace(low+.05,1.29,6):
        c=tip+u*g;ax=neck-hip;t=np.clip((c-hip)@ax/(ax@ax),0,1);v=c-hip-ax*t
        d=min(d,np.hypot(v[0]/.24,v[1]/.21) if v[1]>-.05 else abs(v[0])/.26)
    c=a+b+(max(0,1.-d)/.05)**2+((low-.86)/.05)**2*.3+max(0,abs(lean-ph["lean"]+10)-6)**2/64*.4+max(0,abs(hz-ph["hz"]-.03)-.03)**2/.0016*.5+(hx/.04)**2*.3+((hy_-ph["hy"]+.04)/.06)**2*.3+((yaw-ph["yaw"])/15)**2*.3+((tx+.12)/.08)**2*.3+((ty-ph["y"])/.06)**2*.5
    if "ang" in ph: c+=((np.degrees(np.arccos(u[2]))-ph["ang"])/6)**2*.4
    if prev is not None: c+=.15*(((x-prev)/np.array([.04,.05,.05,8,8,.06,.12,.12,.12,.03]))**2).sum()
    return (c,a,b,d,e) if full else c
PH=[("plant",dict(z=0,y=.8,lean=38,hz=.11,hy=-.03,yaw=-12,ang=38)),("buried",dict(z=-.14,y=.82,lean=50,hz=.2,hy=0,yaw=-12,ang=40)),("pry",dict(z=-.11,y=.85,lean=50,hz=.2,hy=-.08,yaw=-14,ang=47)),
("scoop",dict(z=.05,y=.93,lean=50,hz=.2,hy=-.1,yaw=-16,ang=50)),("lift",dict(z=.25,y=1.,lean=44,hz=.13,hy=-.1,yaw=-16,ang=52)),("throw",dict(z=.66,y=1.22,lean=32,hz=.09,hy=.04,yaw=-28,ang=62)),("rest",dict(z=.3,y=.85,lean=16,hz=.03,hy=-.04,yaw=-10,ang=45))]
B=[(-.06,.06),(-.18,.08),(0,.32),(8,60),(-50,20),(-.35,.1),(.6,1.35),(-.2,1.6),(-2.5,-.1),(.74,.98)]
if __name__=="__main__":
  only=sys.argv[2:]
  for tt in [(1,30),(1,60),(1,90),(-1,150),(1,180),(1,120)] if not only else [(int(only[0]),int(only[1]))]:
    for tl in [(-1,-75),(-1,-100)] if not only else [(-1,int(only[2]))]:
      prev=None;tot=0;out=[]
      for nm,ph in PH:
        r=differential_evolution(cost,B,args=(ph,tt,tl,prev),maxiter=int(os.environ.get("IT","25")),popsize=int(os.environ.get("PO","5")),seed=1,polish=False,tol=1e-3)
        c,a,b,d,e=cost(r.x,ph,tt,tl,prev,True);prev=r.x;tot+=a+b
        f=[]
        for s,(sg,t),G in(("l",tl,r.x[9]),("r",tt,1.19)):
            ee=e if s=="l" else dict(e,n=rot(e["u"],np.radians(ph.get("roll",0)))@e["n"]);q=min(PS,key=lambda q:ev(s,e,"idle10",sg,np.radians(t),q,G) if s=="l" else rp(ee,tt,q));Q,gp=hand(s,"idle10",sg,np.radians(t),e["u"],ee["n"]);w=e["tip"]+e["u"]*G-Q@gp;U,F,el,ms=arm(s,e[s],w,q)
            f.append((s,[int(v) for v in bend(s,F,Q)],int(twist(s,F,Q)),"miss",round(max(ms,0),3),"psi",int(np.degrees(q)+.5)))
        out.append((nm,"l %.1f r %.1f clear %.2f"%(a,b,d),np.round(r.x,2).tolist(),"u",np.round(e["u"],2).tolist(),f))
      print("TOP",tt,"LOW",tl,"arms %.1f"%tot,flush=True)
      for o in out if only else [(o[0],o[1]) for o in out]: print("   ",*o,flush=True)
