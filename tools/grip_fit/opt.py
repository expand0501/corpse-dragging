import json,sys,pickle,numpy as np
S=sys.argv[1]
J=json.load(open(S+"/d2.json")); V=json.load(open(S+"/st2.json"))
nz=lambda v:v/np.linalg.norm(v)
def rot(k,a):
    k=nz(np.array(k,float));K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def q2(m):
    # quaternion batch-free
    w=np.sqrt(max(0,1+m[0,0]+m[1,1]+m[2,2]))/2
    x=np.sqrt(max(0,1+m[0,0]-m[1,1]-m[2,2]))/2*np.sign(m[2,1]-m[1,2]+1e-12)
    y=np.sqrt(max(0,1-m[0,0]+m[1,1]-m[2,2]))/2*np.sign(m[0,2]-m[2,0]+1e-12)
    z=np.sqrt(max(0,1-m[0,0]-m[1,1]+m[2,2]))/2*np.sign(m[1,0]-m[0,1]+1e-12)
    return np.array([w,x,y,z])
MIR=np.array([1,1,-1,-1])
VH={};VU={}
h={s:np.array([r[s]["h"] for r in V]) for s in "rl"}; up={s:np.array([r[s]["up"] for r in V]) for s in "rl"}
VH["r"]=np.vstack([h["r"],h["l"]*MIR]);VH["l"]=VH["r"]*MIR
VU["r"]=np.vstack([up["r"],up["l"]*MIR]);VU["l"]=VU["r"]*MIR
H0={"r":nz(np.array([.382,-.001,.921])),"l":nz(np.array([.251,.002,-.967]))}
A0={s:np.array(J["R"][s]["a"]) for s in "rl"};F0={s:np.array(J["R"][s]["f"]) for s in "rl"}
def nn(q,T,k=6):   # angle to the k-th nearest vanilla sample: one freak pose does not count
    d=np.abs(T@q);return np.degrees(2*np.arccos(min(1,np.partition(d,-k)[-k])))
TH={}
for s in "rl":
    th=np.radians(np.arange(-45,150,1.));TH[s]=(th,np.array([np.degrees(np.arccos(np.clip(nz(A0[s])@(rot(H0[s],t)@nz(F0[s])),-1,1))) for t in th]))
def frame(a,b):
    a=nz(a);c=nz(np.cross(a,b));return np.array([a,np.cross(c,a),c]).T
def arm(s,sh,w,psi):
    l1,l2=np.linalg.norm(A0[s]),np.linalg.norm(F0[s]);v=w-sh;L=np.linalg.norm(v);n=min(L,(l1+l2)*.985);v=v/L
    a=(l1*l1-l2*l2+n*n)/(2*n);r=np.sqrt(max(0,l1*l1-a*a))
    dn=np.array([0,0,-1.]);e1=nz(dn-v*(dn@v));side=1 if s=="r" else -1
    e2=np.cross(v,e1);e2*=side*(1 if (e2[0])>0 else -1)*1.0
    e2=e2 if e2[0]*side>0 else -e2
    p=e1*np.cos(psi)+e2*np.sin(psi);el=sh+v*a+p*r;wr=sh+v*n
    A,B=el-sh,wr-el;ang=np.degrees(np.arccos(np.clip(nz(A)@nz(B),-1,1)))
    th,tb=TH[s];i=np.argmin(tb);t=np.interp(ang,tb[i:],th[i:])
    f1=rot(H0[s],t)@F0[s];U=frame(A,B)@frame(A0[s],f1).T
    return U,U@rot(H0[s],t),el,L-n
# grips in the left hand's delta frame, mirrored for the right
f1,f2=[np.array(a) for a in pickle.load(open(S+"/hv.pkl","rb"))["axes"][:2]]
T0=nz(f1-f2);Fg=nz((f1+f2)/2);Fg=nz(Fg-T0*(Fg@T0));N=np.cross(Fg,T0)
GR={"idle10":(-.046,-.062,.084,.030),"idle10s":(-.027,-.105,.088,.035),"cr10":(.17,-.141,.073,.037),"aim10":(-.008,-.1,.094,.036)}
def grip(name,s):
    a,b,x,n=GR[name];u=nz(T0+Fg*a+N*b);p=Fg*x+N*n
    if s=="r":u=u*[-1,1,1];p=p*[-1,1,1]
    return u,p
def hand(s,gr,sg,phi,u,n):
    gu,gp=grip(gr,s);gq=nz(gp-gu*(gp@gu)) # from wrist to shaft
    tgt=rot(u,phi)@n
    return np.array([u*sg,tgt,np.cross(u*sg,tgt)]).T@np.array([gu,gq,np.cross(gu,gq)]),gp
def bend(s,F,Q):   # degrees: whole angle of the wrist, flexion (17 is the middle of vanilla motions), sideways
    f,n,t=[v if s=="l" else v*[-1,1,1] for v in (Fg,N,T0)];fa=nz(F@F0[s])
    return [np.degrees(a) for a in (np.arccos(np.clip(fa@(Q@f),-1,1)),np.arcsin(fa@(Q@n)),np.arcsin(fa@(Q@t)))]
def twist(s,F,Q):  # degrees the hand is turned about the forearm: the rig has it in the wrist, a body in the forearm. 0 = palm down (bind pose, fully
    q=q2(F.T@Q);a=(np.degrees(2*np.arctan2(q[1:]@nz(F0[s]),q[0]))+180)%360-180   # pronated), 90 = thumb up, 170 = palm up (fully supinated)
    return a if s=="r" else -a
# b[0] counts too (ev): a hand folded back by 150 degrees has small angles in the other two
def comfort(b,tw): # free: 15 sideways, 25 around the middle, forearm 15 short of both ends of its turn
    tw=tw+360 if tw<-100 else tw
    return (max(0,abs(b[2])-15)/12)**2+(max(0,abs(b[1]-5)-25)/14)**2+(max(0,15-tw,tw-155)/15)**2
PHI=np.radians(np.arange(0,360,15));PSI=np.radians(np.arange(-20,111,10))
def ev(s,e,gr,sg,phi,psi,G,full=False):
    u,n,tip,sh,sp=[np.array(e[k]) for k in("u","n","tip",s,"sp")]
    Q,gp=hand(s,gr,sg,phi,u,n);w=tip+u*G-Q@gp
    U,F,el,miss=arm(s,sh,w,psi)
    dh=nn(q2(F.T@Q),VH[s]);du=nn(q2(sp.T@U),VU[s])
    b=bend(s,F,Q);c=comfort(b,twist(s,F,Q))+(max(0,b[0]-45)/12)**2+(dh/40)**2+(du/25)**2+(max(miss,0)/.02)**2+max(0,(el[2]-sh[2])/.05)**2
    return (c,b[0],du,miss,el.round(2)) if full else c
