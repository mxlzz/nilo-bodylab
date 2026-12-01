import json,math,platform,importlib.metadata as md,importlib.util,itertools,copy,sys
from pathlib import Path
import numpy as np
import mujoco as mj
from controller import choose
ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
ref=load("d01","D01-A01/run.py");g07=load("g07","G07-A01/compiler.py")
def normalize(c):
    c=dict(rounds=6,x=8,E=0,wear=False,precursor=2,enabled=True,probe=True)|c
    nodes=sorted(c["nodes"],key=lambda n:n["id"]);ids=[n["id"] for n in nodes];roles={n["id"]:n["role"] for n in nodes}
    if "donor" in ids or len(set(ids))!=len(ids) or any(v not in ("port","relay","converter","inert") for v in roles.values()):raise ValueError("bad role or ID")
    edges=sorted((min(e["a"],e["b"]),max(e["a"],e["b"])) for e in c["edges"])
    links=sorted(tuple(e) for e in c["links"])
    if len(set(links))!=len(links) or any(tuple(sorted(e)) not in edges or roles[e[0]]=="inert" or roles[e[1]]=="inert" for e in links):raise ValueError("nonphysical transport")
    graph={"nodes":[{"id":n["id"],"p":n["p"],"m":1.,"r":.25} for n in nodes],"edges":[{"a":a,"b":b,"kind":"rigid"} for a,b in edges]}
    g07.validate(graph)
    pos={n["id"]:n["p"] for n in nodes}|{"donor":c["donor"]}
    if any(math.dist(pos[a],pos["donor"])<.5-1e-12 for a in ids):raise ValueError("overlapping donor")
    return c,ids,roles,edges,links,pos
def make_state(c,ids,roles):
    n={a:dict(fuel=0,integrity=2 if roles[a] in ("port","converter") else 0,precursor=c["precursor"] if roles[a] in ("port","converter") else 0,waste=0) for a in ids}
    return dict(nodes=n,x=c["x"],z=0,d=c["x"],E=c["E"],Q=0)
def units(s):return 4*(sum(n["fuel"] for n in s["nodes"].values())+s["x"])+s["E"]+s["d"]+s["Q"]
def gap(m,d,a,b):
    i,j=[mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,x) for x in (a,b)]
    return dict(native=float(mj.mj_geomDistance(m,d,i,j,2.,np.empty(6))),geometric=math.dist(d.geom_xpos[i],d.geom_xpos[j])-.5)
def observe(m,d,s,roles,links):
    z=ref.snap(m,d);speed=math.dist(z["bodies"][0]["V"],z["bodies"][1]["V"])
    pg={a:gap(m,d,a,"donor") for a in roles if roles[a]=="port"}
    lg=[dict(edge=[a,b],**gap(m,d,a,b)) for a,b in links]
    touch={a:abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speed<=1e-8 for a,g in pg.items()}
    return dict(touch=touch,reserve_J=.025*s["E"]),dict(ports=pg,links=lg,relative_speed=speed)
def react(s,roles,links,obs,geo,wear,enabled):
    before=copy.deepcopy(s);nodes=s["nodes"];intake=[];converts=[];repairs=[];proposals=[];accepted=[];basal=None
    if enabled:
        for a,n in nodes.items():
            if roles[a]!="port":continue
            ok=bool(obs["touch"][a] and n["integrity"]>0 and n["fuel"]==0 and s["x"]>0 and s["d"]>0);intake.append([a,ok])
            if ok:
                n["fuel"]=1;s["x"]-=1;s["z"]+=1;s["d"]-=1;s["Q"]+=1
                if wear:n["integrity"]-=1;n["waste"]+=1
        fuel={a:n["fuel"] for a,n in nodes.items()};used_out=set();used_in=set()
        for g in geo["links"]:
            a,b=g["edge"]
            if abs(g["native"])>1e-8 or abs(g["geometric"])>1e-8 or fuel[a]!=1 or fuel[b]!=0:continue
            proposals.append([a,b])
            if a not in used_out and b not in used_in:accepted.append([a,b]);used_out.add(a);used_in.add(b)
        for a,b in accepted:nodes[a]["fuel"]-=1;nodes[b]["fuel"]+=1
        for a,n in nodes.items():
            if roles[a]!="converter":continue
            ok=bool(n["fuel"]==1 and n["integrity"]>0);converts.append([a,ok])
            if ok:
                n["fuel"]=0;s["E"]+=3;s["Q"]+=1
                if wear:n["integrity"]-=1;n["waste"]+=1
        basal=s["E"]>0
        if basal:s["E"]-=1;s["Q"]+=1
    for a,n in nodes.items():
        if roles[a] not in ("port","converter") or n["integrity"]>=2:continue
        ok=bool(n["precursor"]>0 and s["E"]>0);repairs.append([a,ok])
        if ok:n["precursor"]-=1;n["integrity"]+=1;s["E"]-=1;s["Q"]+=1
    return dict(before=before,intake=intake,proposals=proposals,accepted=accepted,converts=converts,basal=basal,repairs=repairs,after=copy.deepcopy(s))
def case(c,dt):
    c,ids,roles,edges,links,pos=normalize(c);M=len(ids);s=make_state(c,ids,roles);initial_state=copy.deepcopy(s)
    m,d=ref.build([[(a,pos[a]) for a in ids],[("donor",pos["donor"])]],[[.1,0,0],[.1,0,0]]);m.geom_margin[:]=0.;m.opt.timestep=dt;mj.mj_forward(m,d)
    initial=ref.snap(m,d);balance=.025*units(s)+initial["K"];maxerr=maxP=maxL=maxE=maxpen=0.;rounds=[];minbudget=.025
    def check(z,expected,vels,t,escrow=0.):
        nonlocal maxerr,maxP,maxL,maxE,maxpen
        maxerr=max(maxerr,abs(z["t"]-t),*(math.dist(z["pos"][a],p) for a,p in expected.items()),*(math.dist(b["V"],v) for b,v in zip(z["bodies"],vels)),*(abs(b["w"]) for b in z["bodies"]))
        maxP=max(maxP,math.dist(z["P"],initial["P"]));maxL=max(maxL,abs(z["L"]-initial["L"]));maxE=max(maxE,abs(.025*units(s)+z["K"]+escrow-balance))
        maxpen=max(maxpen,*(max(0.,.5-math.dist(z["pos"][a],z["pos"][b])) for a,b in itertools.combinations(pos,2)),*(max(0.,-e["dist"]) for e in z["contacts"]),0.)
    n=round(.02/dt)
    for i in range(1,c["rounds"]+1):
        for j in range(n):
            mj.mj_step(m,d);mj.mj_forward(m,d);z=ref.snap(m,d);t=((i-1)*n+j+1)*dt
            check(z,{a:[p[0]+.1*t,p[1]] for a,p in pos.items()},[[.1,0],[.1,0]],t)
        obs,geo=observe(m,d,s,roles,links);events=react(s,roles,links,obs,geo,c["wear"],choose(json.loads(json.dumps(obs)),c["enabled"]))
        check(z,{a:[p[0]+.1*i*.02,p[1]] for a,p in pos.items()},[[.1,0],[.1,0]],i*.02)
        rounds.append(dict(round=i,physical=z,obs=obs,geometry=geo,events=events))
    pre=ref.snap(m,d);prestate=copy.deepcopy(s);unit=np.array(pre["bodies"][1]["C"])-pre["bodies"][0]["C"];distance=float(np.linalg.norm(unit));unit/=distance
    F=.2 if c["probe"] and s["E"]>=1 else 0.
    if F:s["E"]-=1
    force=-F*unit;work=0.;prev=pre
    for j in range(round(.1/dt)):
        d.qfrc_applied[:]=0.;d.qfrc_applied[:2]=force;d.qfrc_applied[3:5]=-force
        mj.mj_step(m,d);mj.mj_forward(m,d);z=ref.snap(m,d)
        dx=np.array(z["bodies"][0]["C"])-prev["bodies"][0]["C"];dy=np.array(z["bodies"][1]["C"])-prev["bodies"][1]["C"];work+=float(force@(dx-dy))
        t=(j+1)*dt;acc=force/M;accd=-force;vels=[(np.array([.1,0.])+a*t).tolist() for a in (acc,accd)]
        expected={a:(np.array(p)+np.array([.1*t,0.])+.5*t*(t+dt)*(accd if a=="donor" else acc)).tolist() for a,p in pre["pos"].items()}
        escrow=.025-work if F else 0.;minbudget=min(minbudget,escrow) if F else minbudget
        check(z,expected,vels,c["rounds"]*.02+t,escrow);prev=z
    heat=.025-work if F else 0.
    return dict(id=c["id"],dt=dt,roles=roles,edges=edges,links=links,initial=initial,initial_state=initial_state,rounds=rounds,pre_probe=pre,pre_probe_state=prestate,probe=dict(F=F,unit=unit.tolist(),distance=distance,work=work,heat=heat,final=prev,state=s),maxerr=maxerr,maxP=maxP,maxL=maxL,maxE=maxE,maxpen=maxpen,minbudget=minbudget,residual=.025*units(s)+prev["K"]+heat-balance)
def main():
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    cfg=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("config.json")
    for c in json.loads(cfg.read_text()):
        for dt in (.001,.0005):print(json.dumps(case(c,dt),sort_keys=True,allow_nan=False))
if __name__=="__main__":main()
