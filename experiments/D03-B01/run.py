import json, math, sys, platform, importlib.metadata as md
from pathlib import Path
import importlib.util
import numpy as np
import mujoco as mj
spec=importlib.util.spec_from_file_location("d01_reference",Path(__file__).resolve().parents[1]/"D01-A01"/"run.py")
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
build,snap=ref.build,ref.snap
def groups(z):return [(a,z["pos"][a]) for a in ("A","B")]
def dist(z):return math.dist(z["pos"]["A"],z["pos"]["B"])
def case(id,dt):
    m,d=build([[("A",[-.3,0]),("B",[.3,0])]],[ [0,0,0] ])
    R0={"limited":.1,"no-energy":.01}.get(id,.2);R=R0;Q=0.;F=0. if id=="no-force" else 1.
    init=snap(m,d);events=[];n=round(.2/dt)
    for j in range(2):
        pre=snap(m,d);r0,q0=R,Q;reason="disabled" if id=="fixed" else "energy" if R<(.081 if F else .041) else None
        if reason:
            rejection=snap(m,d);m.opt.timestep=dt
            for _ in range(n):mj.mj_step(m,d);mj.mj_forward(m,d)
            end=snap(m,d)
            events.append(dict(accepted=False,reason=reason,pre=pre,rejection=rejection,end=end,R0=r0,R1=R,Q0=q0,Q1=Q))
            continue
        m,d=build([[p] for p in groups(pre)],[[0,0,0],[0,0,0]],pre["t"])
        m.opt.timestep=dt;released=snap(m,d);R-=.02;Q+=.02
        sign=1 if j==0 else -1
        f=np.array([-sign*F,sign*F]);work=0.;maxerr=0.;maxP=0.;maxL=0.;maxCOM=0.;maxenergy=abs(R+Q-R0);maxforce=0.;maxmass=0.;minR=R;contacts=0;mingap=dist(released)-.5
        previous=released
        for i in range(n):
            d.qfrc_applied[:]=[f[0],0,0,f[1],0,0]
            maxforce=max(maxforce,abs(float(d.qfrc_applied[0]+d.qfrc_applied[3])))
            mj.mj_step(m,d);mj.mj_forward(m,d);z=snap(m,d)
            w=sum(f[k]*(z["pos"][a][0]-previous["pos"][a][0]) for k,a in enumerate(("A","B")));work+=w;R-=w
            t=(i+1)*dt;D=.5*t*(t+dt)
            for k,a in enumerate(("A","B")):
                bo=z["bodies"][k];p=[released["pos"][a][0]+f[k]*D,released["pos"][a][1]]
                maxerr=max(maxerr,math.dist(z["pos"][a],p),math.dist(bo["V"],[f[k]*t,0]),abs(bo["w"]))
            maxP=max(maxP,math.hypot(*z["P"]));maxL=max(maxL,abs(z["L"]))
            maxCOM=max(maxCOM,math.hypot(*np.mean(list(z["pos"].values()),axis=0)));maxmass=max(maxmass,abs(sum(b["M"] for b in z["bodies"])-2))
            maxenergy=max(maxenergy,abs(R+Q+z["K"]-R0));minR=min(minR,R);contacts+=len(z["contacts"]);mingap=min(mingap,dist(z)-.5);previous=z
        unlocked=previous
        C=np.mean(list(unlocked["pos"].values()),axis=0);I=.05+sum(float(np.sum((np.array(p)-C)**2)) for p in unlocked["pos"].values());P=np.array(unlocked["P"]);V=P/2;w=(unlocked["L"]-(C[0]*P[1]-C[1]*P[0]))/I
        m,d=build([groups(unlocked)],[(*V,w)],unlocked["t"]);end=snap(m,d);R-=.02;Q+=.02+unlocked["K"]-end["K"]
        maxenergy=max(maxenergy,abs(R+Q+end["K"]-R0));minR=min(minR,R)
        events.append(dict(accepted=True,reason=None,pre=pre,released=released,unlocked=unlocked,end=end,R0=r0,R1=R,Q0=q0,Q1=Q,work=work,force=f.tolist(),maxerr=maxerr,maxP=maxP,maxL=maxL,maxCOM=maxCOM,maxenergy=maxenergy,maxforce=maxforce,maxmass=maxmass,minR=minR,contacts=contacts,mingap=mingap))
    return dict(id=id,dt=dt,initial=init,R0=R0,owner={"A":"body","B":"body"},events=events,final=snap(m,d),R=R,Q=Q,residual=R+Q+snap(m,d)["K"]-R0)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for id in ("cycle","limited","fixed","no-energy","no-force"):
        for dt in (.001,.0005):print(json.dumps(case(id,dt),sort_keys=True,allow_nan=False))
