import copy, json, math, sys, platform, importlib.metadata as md
from pathlib import Path
import numpy as np
import mujoco as mj
import importlib.util
spec=importlib.util.spec_from_file_location("d01_reference",Path(__file__).resolve().parents[1]/"D01-A01"/"run.py")
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
build,snap=ref.build,ref.snap
def step(m,d,n,dt):
    m.opt.timestep=dt;early=[]
    for i in range(n):
        if d.ncon:early.append([float(d.time),int(d.ncon)])
        mj.mj_step(m,d);mj.mj_forward(m,d)
    return early
def merge(pre,members,keep):
    pos=pre["pos"];B=pre["bodies"];C=np.mean([pos[a] for a in members],axis=0)
    M=len(members);I=.025*M+sum(float(np.sum((np.array(pos[a])-C)**2)) for a in members)
    participating=B if not keep else B[:2]
    P=np.sum([b["P"] for b in participating],axis=0);L=sum(b["L"] for b in participating)
    V=P/M;w=(L-(C[0]*P[1]-C[1]*P[0]))/I
    groups=[[(a,pos[a]) for a in members]];vel=[(*V,w)]
    if keep:groups.append([(keep,pos[keep])]);vel.append((*B[-1]["V"],B[-1]["w"]))
    return build(groups,vel,pre["t"])
def case(id,dt):
    m,d=build([[("A",[0.,0.])],[("B",[.7,0.])],[("C",[-1.,0.])]],[[0,0,0],[-1,0,0],[1,0,0]])
    R=.08 if id=="fuel-limited" else .2
    inv=dict(structural=.8,fuel=R,waste=.2-R,raw=2.,owner={"A":"A","B":"env","C":"env"},heat=0.)
    initial=snap(m,d);inv0=copy.deepcopy(inv);events=[];members=["A"]
    for j,target in enumerate(("B","C")):
        early=step(m,d,round(.2/dt),dt);pre=snap(m,d);old=copy.deepcopy(inv)
        gap=math.dist(pre["pos"]["A"],pre["pos"][target])-.5
        i1=mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,"A");i2=mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,target)
        dist=float(mj.mj_geomDistance(m,d,i1,i2,2.,np.empty(6)))
        why="disabled" if id=="fixed" or (id=="second-disabled" and j==1) else "remote" if abs(gap)>1e-9 else "fuel" if inv["fuel"]<.05-1e-12 else None
        if why:
            events.append(dict(target=target,early=early,pre=pre,post=snap(m,d),inv0=old,inv1=copy.deepcopy(inv),gap=gap,dist=dist,reason=why,accepted=False))
            break
        members.append(target);nm,nd=merge(pre,members,"C" if j==0 else None);post=snap(nm,nd)
        inv["owner"][target]="A";inv["structural"]+=1.;inv["raw"]-=1.;inv["fuel"]-=.05;inv["waste"]+=.05;inv["heat"]+=.5+pre["K"]-post["K"]
        events.append(dict(target=target,early=early,pre=pre,post=post,inv0=old,inv1=copy.deepcopy(inv),gap=gap,dist=dist,reason=None,accepted=True))
        m,d=nm,nd
    end=None;post_contacts=None
    if len(members)==3:
        post_contacts=step(m,d,round(.1/dt),dt);end=snap(m,d)
    return dict(id=id,dt=dt,initial=initial,inventory0=inv0,events=events,end=end,post_contacts=post_contacts)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for id in ("growth","fuel-limited","second-disabled","fixed"):
        for dt in (.001,.0005):print(json.dumps(case(id,dt),sort_keys=True,allow_nan=False))
