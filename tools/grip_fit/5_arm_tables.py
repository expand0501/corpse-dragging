import sys;import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'opt.py')).read())
D=J["d"];GRr,GRl,PR=.92,1.21,np.radians(90)
def smooth(x,loop):
    k=np.exp(-.5*(np.arange(-3,4)/1.3)**2);k/=k.sum();n=len(x)
    y=np.concatenate([x[-4:-1],x,x[1:4]]) if loop else np.concatenate([[x[0]]*3,x,[x[-1]]*3]);return np.convolve(y,k,"valid")
tabs={"ELBOW_R":{},"TURN_L":{},"ELBOW_L":{}}; ends={}
for nm in("cdr_dig_0","cdr_pat_0","cdr_mourn_0"):
    E0=[e for e in D if e["m"]==nm]; loop=nm=="cdr_dig_0"
    for s in "rl":
        E=E0 if s=="r" else [dict(e,n=nz(np.array([0,.6,1])-np.array(e["u"])*(np.array([0,.6,1])@np.array(e["u"])))) for e in E0]
        ph=[PR] if s=="r" else list(np.radians(np.arange(120,390,15)))
        C=np.array([[[ev(s,e,"idle10",1,p,q,GRr if s=="r" else GRl) if s=="r" or e["left"]>.5 else 0 for q in PSI] for p in ph] for e in E]).reshape(len(E),-1)
        st=np.array([(np.degrees(p),np.degrees(q)) for p in ph for q in PSI])
        T=((st[:,None]-st[None])/[15,10]);T=(T**2).sum(2)*.25
        def dp(a,b):
            c=C[0].copy(); 
            if a is not None: c=c+((np.array(st)-a)**2/[25,25]).sum(1)
            bk=[]
            for x in C[1:]:
                m=c[:,None]+T;i=m.argmin(0);bk.append(i);c=m.min(0)+x
            if b is not None: c=c+((st-b)**2/[25,25]).sum(1)
            i=c.argmin();v=c[i];o=[i]
            for k in bk[::-1]: i=k[i];o.append(i)
            return st[o[::-1]],v
        a=ends.get(("dig",s)) if nm=="cdr_pat_0" else ends.get(("pat",s)) if nm=="cdr_mourn_0" else None
        path,_=dp(a,None)
        if loop: 
            m=path[0]; path,_=dp(m,m); path[-1]=path[0]
        P2=np.stack([smooth(path[:,k],loop) for k in(0,1)],1)
        if a is not None: P2[0]=a
        if loop: P2[-1]=P2[0]; ends["dig",s]=P2[0]
        if nm=="cdr_pat_0": ends["pat",s]=P2[-1]
        r=[ev(s,e,"idle10",1,np.radians(a),np.radians(b),GRr if s=="r" else GRl,True) for e,(a,b) in zip(E,P2) if s=="r" or e["left"]>.9]
        print(nm,s,"hand max %.0f mean %.0f, up max %.0f, miss %.3f"%(max(x[1] for x in r),np.mean([x[1] for x in r]),max(x[2] for x in r),max(x[3] for x in r)))
        ks=[i for i in range(len(E)) if i%3==0 or i==len(E)-1]
        if s=="l": tabs["TURN_L"][nm]=[(E[i]["f"],int(round(P2[i,0]))) for i in ks];tabs["ELBOW_L"][nm]=[(E[i]["f"],int(round(P2[i,1]))) for i in ks]
        else: tabs["ELBOW_R"][nm]=[(E[i]["f"],int(round(P2[i,1]))) for i in ks]
with open(sys.argv[1]+"/tables.txt","w") as f:
    for k,v in tabs.items():
        f.write(k+" = {\n"+"".join('    "%s": %s,\n'%(n,l) for n,l in v.items())+"}\n")
