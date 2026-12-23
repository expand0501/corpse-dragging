import sys;import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'opt.py')).read())
D=J["d"];UPV=np.array([0,.6,1.])
# hand, m from the tip (None: from the keys), thumb, turn; "own": the shovel is rigid on this hand, so it rolls with the blade
GRIPS={"ELBOW_LOW":("l",None,-1,-88,False),"ELBOW_TOP":("r",1.03,-1,150,True)}
def smooth(x,loop):
    k=np.exp(-.5*(np.arange(-3,4)/1.3)**2);k/=k.sum();n=len(x)
    y=np.concatenate([x[-4:-1],x,x[1:4]]) if loop else np.concatenate([[x[0]]*3,x,[x[-1]]*3]);return np.convolve(y,k,"valid")
with open(sys.argv[1]+"/tables.txt","w") as out:
    for tab,(s,G,sg,turn,own) in GRIPS.items():
        out.write(tab+" = {\n"); end={}
        for nm in("cdr_dig_0","cdr_pat_0","cdr_mourn_0"):
            E=[e if own else dict(e,n=nz(UPV-np.array(e["u"])*(UPV@np.array(e["u"])))) for e in D if e["m"]==nm]; loop=nm=="cdr_dig_0"
            C=np.array([[ev(s,e,"idle10",sg,np.radians(turn),q,G or e["g"]) for q in PSI] for e in E]); st=np.degrees(PSI)
            T=((st[:,None]-st[None])/10)**2*.25
            def dp(a,b):
                c=C[0]+(0 if a is None else (st-a)**2/25); bk=[]
                for x in C[1:]: m=c[:,None]+T;bk.append(m.argmin(0));c=m.min(0)+x
                c=c+(0 if b is None else (st-b)**2/25);i=c.argmin();o=[i]
                for k in bk[::-1]: i=k[i];o.append(i)
                return st[o[::-1]]
            a={"cdr_pat_0":"cdr_dig_0","cdr_mourn_0":"cdr_pat_0"}.get(nm); a=end.get(a); y=dp(a,None)
            if loop: y=dp(y[0],y[0]);y[-1]=y[0]
            y=smooth(y,loop)
            if a is not None: y[0]=a
            if loop: y[-1]=y[0]
            end[nm]=y[-1]
            r=[ev(s,e,"idle10",sg,np.radians(turn),np.radians(q),G or e["g"],True) for e,q in zip(E,y)]
            print(tab,nm,"wrist bend by frame",[(e["f"],int(x[1])) for e,x in zip(E,r)][::3],"up max %.0f miss %.3f"%(max(x[2] for x in r),max(x[3] for x in r)))
            ks=[i for i in range(len(E)) if i%3==0 or i==len(E)-1]
            out.write('    "%s": %s,\n'%(nm,[(E[i]["f"],int(round(y[i]))) for i in ks]))
        out.write("}\n")
