import json,math,platform,importlib.metadata as md,importlib.util
from pathlib import Path
import numpy as np
import mujoco as mj
spec=importlib.util.spec_from_file_location("d01",Path(__file__).resolve().parents[1]/"D01-A01"/"run.py")
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
build,snap=ref.build,ref.snap
def groups(z):return [(a,z["pos"][a]) for a in ("A","B")]
def distance(z):return math.dist(z["pos"]["A"],z["pos"]["B"])
def lock(z):
    C=np.mean(list(z["pos"].values()),axis=0);I=.05+sum(float(np.sum((np.array(p)-C)**2)) for p in z["pos"].values());P=np.array(z["P"]);V=P/2;w=(z["L"]-(C[0]*P[1]-C[1]*P[0]))/I
    return build([groups(z)],[(*V,w)],z["t"])
def advance(m,d,dt,n,forces,measure=False):
    m.opt.timestep=dt;first=prev=snap(m,d);work=positive=negative=H=maxres=maxP=maxL=maxCOM=maxmass=0.;contacts=0;mingap=distance(prev)-.5
    for _ in range(n):
        d.qfrc_applied[:]=[forces[0],0,0,forces[1],0,0]
        mj.mj_step(m,d);mj.mj_forward(m,d);z=snap(m,d)
        w=sum(forces[k]*(z["pos"][a][0]-prev["pos"][a][0]) for k,a in enumerate(("A","B")));work+=w;positive+=max(w,0);negative+=min(w,0)
        if measure:H+=dt*(distance(z)-.6)
        maxres=max(maxres,abs(z["K"]-first["K"]-work));maxP=max(maxP,math.hypot(*z["P"]));maxL=max(maxL,abs(z["L"]));maxCOM=max(maxCOM,math.hypot(*np.mean(list(z["pos"].values()),axis=0)));maxmass=max(maxmass,abs(sum(b["M"] for b in z["bodies"])-2))
        contacts+=len(z["contacts"]);mingap=min(mingap,distance(z)-.5);prev=z
    return dict(start=first,end=prev,work=work,positive=positive,negative=negative,H=H,maxres=maxres,maxP=maxP,maxL=maxL,maxCOM=maxCOM,maxmass=maxmass,contacts=contacts,mingap=mingap,forces=list(forces))
def case(id,dt):
    h=0 if id.endswith("zero") else -1 if id.endswith("minus") else 1
    R0=.03 if id=="low-reserve-plus" else .1;R=R0;Q=0.
    m,d=build([[("A",[-.3,0])],[("B",[.3,0])]],[[0,0,0],[0,0,0]])
    initial=snap(m,d);phases=[];H=W=0.;maxres=0.
    for pulse in (1,-1,-1,1):
        f=h*pulse
        e=advance(m,d,dt,round(.1/dt),[-f,f],True);phases.append(e)
        maxres=max(maxres,abs(e["start"]["K"]-W)+e["maxres"]);W+=e["work"];H+=e["H"]
    history=phases[-1]["end"];m,d=lock(history);pre=snap(m,d);fixture_heat=history["K"]-pre["K"]
    effective=0. if id.startswith("ablated") else H
    why="fixed" if id.startswith("fixed") else "signal" if abs(effective)<.001 else "reserve" if R<.081 else None
    if why:
        m.opt.timestep=dt
        for _ in range(round(.2/dt)):mj.mj_step(m,d);mj.mj_forward(m,d)
        remodel=dict(accepted=False,reason=why,pre=pre,end=snap(m,d))
    else:
        sign=1 if effective>0 else -1
        m,d=build([[p] for p in groups(pre)],[[0,0,0],[0,0,0]],pre["t"]);R-=.02;Q+=.02
        e=advance(m,d,dt,round(.2/dt),[-sign,sign]);R-=e["work"]
        m,d=lock(e["end"]);end=snap(m,d);R-=.02;Q+=.02+e["end"]["K"]-end["K"]
        remodel=dict(accepted=True,reason=None,pre=pre,unlocked=e,end=end)
    probe0=snap(m,d);m.opt.timestep=dt;PW=0.;probe_contacts=0
    prev=probe0
    for _ in range(round(.1/dt)):
        d.qfrc_applied[:]=[0,0,.1];mj.mj_step(m,d);mj.mj_forward(m,d);z=snap(m,d);PW+=.1*(z["bodies"][0]["angle"]-prev["bodies"][0]["angle"]);probe_contacts+=len(z["contacts"]);prev=z
    final=prev
    return dict(id=id,dt=dt,R0=R0,initial=initial,owner={"A":"body","B":"body"},phases=phases,H=H,effective=effective,history_work=W,history_residual=history["K"]-W,history_maxres_bound=maxres,fixture_heat=fixture_heat,remodel=remodel,R=R,Q=Q,remodel_residual=R+Q+probe0["K"]-R0,probe0=probe0,probe_work=PW,probe_contacts=probe_contacts,probe_residual=final["K"]-probe0["K"]-PW,final=final,total_residual=R+Q+fixture_heat+final["K"]-R0-W-PW)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for id in ("plastic-plus","plastic-minus","plastic-zero","fixed-plus","fixed-minus","ablated-plus","ablated-minus","low-reserve-plus"):
        for dt in (.001,.0005):print(json.dumps(case(id,dt),sort_keys=True,allow_nan=False))
