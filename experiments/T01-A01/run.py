import copy,itertools,json,math,sys,importlib.util,importlib.metadata as md,platform
from pathlib import Path
import numpy as np
import mujoco as mj
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"V01-A01a"))
sp=importlib.util.spec_from_file_location("v01",ROOT/"V01-A01a/run.py");v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v)
def point(z,idx,a):
    b=z["bodies"][idx];r=np.asarray(z["pos"][a])-np.asarray(b["C"])
    return np.asarray(b["V"])+b["w"]*np.array([-r[1],r[0]])
def case(c,dt):
    groups=[];vel=[];roles={};links={};states={};owners={};indices={}
    for o in sorted(c["organisms"],key=lambda o:o["id"]):
        a=o["id"];ns=sorted(o["nodes"],key=lambda n:n["id"]);ids=[n["id"] for n in ns]
        if a in indices or "donor" in ids or set(ids)&set(owners):raise ValueError("duplicate identity")
        indices[a]=len(groups);roles[a]={n["id"]:n["role"] for n in ns}
        if any(r not in ("port","converter","relay","inert") for r in roles[a].values()):raise ValueError("role")
        edges=sorted(tuple(sorted(e)) for e in o["edges"]);links[a]=sorted(tuple(e) for e in o["links"])
        v.g07.validate(dict(nodes=[dict(id=n["id"],p=n["p"],m=1.,r=.25) for n in ns],edges=[dict(a=p,b=q,kind="rigid") for p,q in edges]))
        if any(tuple(sorted(e)) not in edges for e in links[a]):raise ValueError("link")
        groups.append([(n["id"],n["p"]) for n in ns]);vel.append(o["velocity"]);owners.update({i:a for i in ids})
        st=v.make_state(dict(x=0,E=0,precursor=2),ids,roles[a]);states[a]={k:st[k] for k in ("nodes","E","Q")}
    donoridx=len(groups);groups.append([("donor",c["donor"]["p"])]);vel.append(c["donor"]["velocity"]);owners["donor"]="environment"
    m,d=v.ref.build(groups,vel);m.opt.timestep=dt;m.geom_margin[:]=1e-8;m.geom_condim[:]=1;m.geom_friction[:]=0.;m.geom_solref[:]=[.02,1];m.geom_solimp[:]=[.9,.95,.001,.5,2]
    for a in c["masked"]:
        i=mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,a);m.geom_contype[i]=m.geom_conaffinity[i]=0
    mj.mj_forward(m,d)
    stock=dict(x=c["donor"]["x"],z=0,d=c["donor"]["x"]);s0=copy.deepcopy(states);stock0=stock.copy()
    snap=lambda:v.ref.snap(m,d);initial=snap();prev=initial;rounds=[];peak=maxP=maxL=maxK=maxpen=maxreaction=maximpulse=maxfree=0.;imp=np.zeros((len(groups),2));onset=None
    for i in range(c["rounds"]):
        for j in range(round(.02/dt)):
            force=d.qfrc_constraint.reshape(-1,3)[:,:2].copy();peak=max(peak,float(np.max(np.abs(force))))
            if onset is None and np.max(np.abs(force))>1e-8:onset=float(d.time)
            maxreaction=max(maxreaction,float(np.linalg.norm(force.sum(axis=0))));imp+=dt*force
            mj.mj_step(m,d);mj.mj_forward(m,d);z=snap()
            maximpulse=max(maximpulse,*(float(np.linalg.norm(np.array(b["P"])-np.array(p["P"])-dt*f)) for b,p,f in zip(z["bodies"],prev["bodies"],force)))
            maxP=max(maxP,math.dist(z["P"],initial["P"]));maxL=max(maxL,abs(z["L"]-initial["L"]));maxK=max(maxK,z["K"])
            maxpen=max(maxpen,*(max(0.,.5-math.dist(z["pos"][a],z["pos"][b])) for a,b in itertools.combinations(owners,2) if owners[a]!=owners[b]),0.)
            for a in owners:
                idx=donoridx if a=="donor" else indices[owners[a]]
                maxfree=max(maxfree,math.dist(z["pos"][a],np.asarray(initial["pos"][a])+z["t"]*np.asarray(vel[idx][:2])))
            prev=z
        evs=[]
        for a in sorted(states):
            idx=indices[a];pg={n:v.gap(m,d,n,"donor") for n,r in roles[a].items() if r=="port"}
            speeds={n:float(np.linalg.norm(point(z,idx,n)-point(z,donoridx,"donor"))) for n in pg}
            obs=dict(touch={n:abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speeds[n]<=1e-8 for n,g in pg.items()},reserve_J=.025*states[a]["E"])
            geo=dict(ports=pg,links=[dict(edge=[p,q],**v.gap(m,d,p,q)) for p,q in links[a]],relative_speed=speeds)
            local=copy.deepcopy(states[a])|stock
            event=v.react(local,roles[a],links[a],obs,geo,False,v.choose(copy.deepcopy(obs),True))
            stock={k:local[k] for k in ("x","z","d")};states[a]={k:local[k] for k in ("nodes","E","Q")}
            evs.append(dict(owner=a,obs=obs,geometry=geo,intake=event["intake"],accepted=event["accepted"],converts=event["converts"],basal=event["basal"],repairs=event["repairs"]))
        rounds.append(dict(t=z["t"],physical=z,events=evs,stock=stock.copy(),states=copy.deepcopy(states)))
    return dict(id=c["id"],dt=dt,owners=owners,indices=indices,roles=roles,links=links,initial=initial,initial_states=s0,initial_stock=stock0,rounds=rounds,final=snap(),stock=stock,states=states,impulse=imp.tolist(),peak=peak,onset=onset,maxP=maxP,maxL=maxL,maxK=maxK,maxpen=maxpen,maxreaction=maxreaction,maximpulse=maximpulse,maxfree=maxfree)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for c in json.loads((HERE/"config.json").read_text()):
        for dt in (.001,.0005):print(json.dumps(case(c,dt),sort_keys=True,allow_nan=False))
