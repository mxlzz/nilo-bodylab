import json,math,platform,copy,sys,importlib.util,importlib.metadata as md,itertools
from pathlib import Path
import numpy as np
import mujoco as mj
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"V01-A01a"))
spec=importlib.util.spec_from_file_location("v01_runtime",ROOT/"V01-A01a"/"run.py");v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
def description(c):
    return [dict(id=a,nodes={a+"_P":[-.5,0] if a=="A" else [.5+(.2 if c.get("remote") else 0),0],a+"_C":[-1,0] if a=="A" else [1+(.2 if c.get("remote") else 0),0]}) for a in c.get("order",["A","B"])]
def case(c,dt):
    groups=[];roles={};links={};states={};owners={}
    for o in sorted(description(c),key=lambda q:q["id"]):
        a=o["id"];p=o["nodes"];ids=sorted(p)
        roles[a]={i:"port" if i.endswith("_P") else "converter" for i in ids};links[a]=[(a+"_P",a+"_C")]
        v.g07.validate(dict(nodes=[dict(id=i,p=p[i],m=1.,r=.25) for i in ids],edges=[dict(a=ids[0],b=ids[1],kind="rigid")]))
        groups.append([(i,p[i]) for i in ids]);owners.update({i:a for i in ids})
        z=v.make_state(dict(x=0,E=0,precursor=2),ids,roles[a]);states[a]={k:z[k] for k in ("nodes","E","Q")}
    groups.append([("donor",[0,0])]);owners["donor"]="environment"
    m,d=v.ref.build(groups,[[.1,0,0]]*3);m.geom_margin[:]=0;m.opt.timestep=dt;mj.mj_forward(m,d)
    snap=lambda:v.ref.snap(m,d)
    init=snap();stock=dict(x=c["x"],z=0,d=c["x"]);stock0=copy.deepcopy(stock);s0=copy.deepcopy(states)
    priority=sorted(states,reverse=c.get("reverse",False));rounds=[];maxerr=maxP=maxL=maxpen=0.
    for i in range(6):
        for j in range(round(.02/dt)):
            mj.mj_step(m,d);mj.mj_forward(m,d);z=snap()
            t=(i*round(.02/dt)+j+1)*dt
            maxerr=max(maxerr,abs(z["t"]-t),*(math.dist(p,[init["pos"][a][0]+.1*t,init["pos"][a][1]]) for a,p in z["pos"].items()),*(math.dist(b["V"],[.1,0]) for b in z["bodies"]),*(abs(b["w"]) for b in z["bodies"]))
            maxP=max(maxP,math.dist(z["P"],init["P"]));maxL=max(maxL,abs(z["L"]-init["L"]))
            maxpen=max(maxpen,*(max(0.,.5-math.dist(z["pos"][a],z["pos"][b])) for a,b in itertools.combinations(owners,2) if owners[a]!=owners[b]),0.)
        old=copy.deepcopy(stock);events=[]
        for a in priority:
            p=a+"_P";q=a+"_C";idx=0 if a=="A" else 1
            g=v.gap(m,d,p,"donor");lg=v.gap(m,d,p,q);speed=math.dist(z["bodies"][idx]["V"],z["bodies"][2]["V"])
            touch=abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speed<=1e-8
            obs=dict(touch={p:touch},reserve_J=.025*states[a]["E"])
            geo=dict(ports={p:g},links=[dict(edge=[p,q],**lg)],relative_speed=speed)
            local=copy.deepcopy(states[a])|stock
            event=v.react(local,roles[a],links[a],obs,geo,c.get("wear",False),v.choose(obs,a!=c.get("disabled")))
            stock={k:local[k] for k in ("x","z","d")};states[a]={k:local[k] for k in ("nodes","E","Q")}
            events.append(dict(owner=a,obs=obs,geometry=geo,event=event))
        rounds.append(dict(t=z["t"],physical=z,stock_before=old,events=events,stock_after=copy.deepcopy(stock),states=copy.deepcopy(states)))
    return dict(id=c["id"],dt=dt,owners=owners,initial=init,initial_stock=stock0,initial_states=s0,priority=priority,rounds=rounds,final=snap(),stock=stock,states=states,maxerr=maxerr,maxP=maxP,maxL=maxL,maxpen=maxpen)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for c in json.loads(Path(__file__).with_name("config.json").read_text()):
        for dt in (.001,.0005):print(json.dumps(case(c,dt),sort_keys=True,allow_nan=False))
