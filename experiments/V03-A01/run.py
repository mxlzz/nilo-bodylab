import json,math,platform,copy,sys,importlib.util,importlib.metadata as md
from pathlib import Path
import numpy as np
import mujoco as mj
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"V01-A01a"))
spec=importlib.util.spec_from_file_location('v01_runtime',ROOT/'V01-A01a'/'run.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
def scene(c,dt):
    groups=[];owners={};states={};roles={}
    for o in sorted(c["organisms"],key=lambda x:x["id"]):
        a=o["id"];n=len(o["offsets"]);ids=[f"{a}_{i}" for i in range(n)]
        pos=[[p[0]-(n-1)*.5 if a=="A" else p[0]+.7, p[1]+(1 if a=="B" and c.get("remote") else 0)] for p in o["offsets"]]
        graph={"nodes":[{"id":i,"p":p,"m":1.,"r":.25} for i,p in zip(ids,pos)],"edges":[{"a":x,"b":y,"kind":"rigid"} for x,y in zip(ids,ids[1:])]}
        v.g07.validate(graph);groups.append(list(zip(ids,pos)));owners.update({i:a for i in ids})
        roles[a]={i:"inert" for i in ids};states[a]=v.make_state({"x":0,"E":o["E"],"precursor":0},ids,roles[a])
    m,d=v.ref.build(groups,[[.5,0,0],[-.5,0,0]])
    m.opt.timestep=dt;m.geom_margin[:]=0;m.geom_condim[:]=1;m.geom_friction[:]=0
    m.geom_solref[:]=[.02,1];m.geom_solimp[:]=[.9,.95,.001,.5,2]
    if c.get("masked"):m.geom_contype[:]=0;m.geom_conaffinity[:]=0
    mj.mj_forward(m,d)
    return m,d,owners,states,roles
def case(c,dt):
    m,d,owners,states,roles=scene(c,dt);snap=lambda:v.ref.snap(m,d)
    initial=snap();s0=copy.deepcopy(states);prev=initial;imp=np.zeros((2,2));peak=0.;onset=None;maxpen=0.;maxP=maxL=maxRigid=maxAxis=maxFree=maxImpulse=maxReaction=0.;rounds=[];max_force_end=0.
    ids=[sorted(i for i,a in owners.items() if a==b) for b in ("A","B")]
    step_count=round(.6/dt)
    for step in range(step_count):
        f=np.array([d.qfrc_constraint[0:2],d.qfrc_constraint[3:5]]);peak=max(peak,float(np.max(np.abs(f))))
        if onset is None and np.max(np.abs(f))>1e-8:onset=float(d.time)
        imp+=dt*f;maxReaction=max(maxReaction,float(np.linalg.norm(f.sum(axis=0))))
        mj.mj_step(m,d);mj.mj_forward(m,d);z=snap()
        maxImpulse=max(maxImpulse,*(float(np.linalg.norm(np.array(b["P"])-np.array(p["P"])-dt*ff)) for b,p,ff in zip(z["bodies"],prev["bodies"],f)))
        maxP=max(maxP,math.dist(z["P"],initial["P"]));maxL=max(maxL,abs(z["L"]-initial["L"]))
        for i,group in enumerate(ids):
            for a,b in zip(group,group[1:]):maxRigid=max(maxRigid,abs(math.dist(z["pos"][a],z["pos"][b])-.5))
            bo=z["bodies"][i];maxAxis=max(maxAxis,abs(bo["V"][1]),abs(bo["w"]),abs(bo["angle"]),abs(bo["C"][1]-initial["bodies"][i]["C"][1]))
            if z["t"]<=.19+1e-12 or c.get("remote") or c.get("masked"):
                for a in group:maxFree=max(maxFree,math.dist(z["pos"][a],[initial["pos"][a][0]+initial["bodies"][i]["V"][0]*z["t"],initial["pos"][a][1]]))
        maxpen=max(maxpen,*(max(0.,.5-math.dist(z["pos"][a],z["pos"][b])) for a in ids[0] for b in ids[1]),0.)
        if (step+1)%round(.1/dt)==0:
            events={}
            for a in ("A","B"):
                obs={"touch":bool(z["contacts"]),"reserve_J":.025*states[a]["E"]}
                # The trusted fixture issues only an unconditional basal request.
                ev=v.react(states[a],roles[a],[],obs,{"links":[]},False,True)
                events[a]={"obs":obs,"event":ev}
            rounds.append({"t":z["t"],"events":events,"physical":z})
        prev=z
    end=snap();max_force_end=float(np.max(np.abs(d.qfrc_constraint)))
    return dict(id=c["id"],dt=dt,owners=owners,initial=initial,initial_states=s0,rounds=rounds,final=end,states=states,impulse=imp.tolist(),peak=peak,onset=onset,maxpen=maxpen,maxP=maxP,maxL=maxL,maxRigid=maxRigid,maxAxis=maxAxis,maxFree=maxFree,maxImpulse=maxImpulse,maxReaction=maxReaction,end_force=max_force_end,loss=initial["K"]-end["K"])
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for c in json.loads(Path(__file__).with_name("config.json").read_text()):
        for dt in (.001,.0005):print(json.dumps(case(c,dt),sort_keys=True,allow_nan=False))
