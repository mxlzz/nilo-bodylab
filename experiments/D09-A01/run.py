import json,math,platform,importlib.metadata as md,importlib.util,itertools
from pathlib import Path
import numpy as np
import mujoco as mj
from controller import choose
ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
ref=load("d01","D01-A01/run.py");g07=load("g07","G07-A01/compiler.py")
KEYS=("a","b","e","p","c","ma","mb","wa","wb","x","z","d","q")
def config(c):
    return dict(a=0,b=0,e=2,p=2,c=2,ma=1,mb=1,wa=0,wb=0,x=8,z=0,d=8,q=0,rounds=9,wear=True,transport=True,growth=False,idle=False,remote=False)|c
def state(c):return tuple(c[k] for k in KEYS)
def units(s):return 4*(s[0]+s[1]+s[9])+s[2]+s[11]+s[12]
def trap(s,transport):return s[2]==0 and (s[4]==0 or (s[1]==0 and (not transport or (s[0]==0 and s[3]==0))))
def transition(s,op,contact,adj,wear):
    a,b,e,p,c,ma,mb,wa,wb,x,z,d,q=s
    if op=="intake" and contact and x>0 and d>0 and a==0 and p>0:
        a=1;x-=1;z+=1;d-=1;q+=1
        if wear:p-=1;wa+=1
    elif op=="transfer" and adj and a==1 and b==0:a=0;b=1
    elif op=="convert" and b==1 and c>0:
        b=0;e+=3;q+=1
        if wear:c-=1;wb+=1
    elif op=="basal" and e>0:e-=1;q+=1
    elif op=="repair-p" and p<2 and ma>0 and e>0:p+=1;ma-=1;e-=1;q+=1
    elif op=="repair-c" and c<2 and mb>0 and e>0:c+=1;mb-=1;e-=1;q+=1
    else:return None
    return (a,b,e,p,c,ma,mb,wa,wb,x,z,d,q)
def build(pos,grown,vel,t,dt):
    ids=["A","B"]+(["C"] if grown else [])
    graph={"nodes":[{"id":a,"p":pos[a],"m":1.,"r":.25} for a in ids],"edges":[{"a":"A","b":"B","kind":"rigid"}]+([{"a":"A","b":"C","kind":"rigid"}] if grown else [])}
    g07.validate(graph)
    groups=[[(a,pos[a]) for a in ids]]+([[( "C",pos["C"])]] if not grown else [])+[[("D",pos["D"])]]
    m,d=ref.build(groups,[vel]*len(groups),t);m.geom_margin[:]=0.;m.opt.timestep=dt;mj.mj_forward(m,d);return m,d
def gap(m,d,a,b):
    i,j=[mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,x) for x in (a,b)]
    native=float(mj.mj_geomDistance(m,d,i,j,2.,np.empty(6)))
    geometric=math.dist(d.geom_xpos[i],d.geom_xpos[j])-.5
    return dict(native=native,geometric=geometric)
def observe(m,d,s,transport):
    z=ref.snap(m,d);ad=gap(m,d,"A","D");ab=gap(m,d,"A","B")
    speed=math.dist(z["bodies"][0]["V"],z["bodies"][-1]["V"])
    touch=abs(ad["native"])<=1e-8 and abs(ad["geometric"])<=1e-8 and speed<=1e-8
    return dict(touch=touch,reserve_J=.025*s[2]),dict(AD=ad,AB=ab,relative_speed=speed,adjacent=bool(transport and abs(ab["native"])<=1e-8 and abs(ab["geometric"])<=1e-8))
def case(c,dt):
    c=config(c);s=initial_s=state(c);pos={"A":[0.,0.],"B":[0.,-.5],"C":[0.,.5],"D":[.7 if c["remote"] else .5,0.]}
    m,d=build(pos,False,[.1,0,0],0.,dt);initial=ref.snap(m,d);ac=gap(m,d,"A","C")
    grown=bool(c["growth"] and abs(ac["native"])<=1e-8 and abs(ac["geometric"])<=1e-8 and s[2]>=2)
    if grown:
        v=list(s);v[2]-=2;v[12]+=2;s=tuple(v);m,d=build(initial["pos"],True,[.1,0,0],initial["t"],dt)
    owner={"A":"body","B":"body","C":"body" if grown else "env","D":"env"}
    raw_mass=0 if grown else 1;structural_import=1 if grown else 0
    post=ref.snap(m,d);growth=dict(requested=c["growth"],accepted=grown,AC=ac,pre=initial,post=post,before=initial_s,after=s,owner=owner,raw_mass=raw_mass,structural_import=structural_import)
    balance=.025*units(initial_s)+initial["K"];maxerr=maxP=maxL=maxE=maxpen=0.;minbudget=.025;rounds=[];served=missed=0;opcounts={}
    def check(z,expected,vels,t,escrow=0.):
        nonlocal maxerr,maxP,maxL,maxE,maxpen
        maxerr=max(maxerr,abs(z["t"]-t),*(math.dist(z["pos"][a],p) for a,p in expected.items()),*(math.dist(b["V"],v) for b,v in zip(z["bodies"],vels)),*(abs(b["w"]) for b in z["bodies"]))
        maxP=max(maxP,math.dist(z["P"],[.4,0.]));maxL=max(maxL,abs(z["L"]));maxE=max(maxE,abs(.025*units(s)+z["K"]+escrow-balance))
        maxpen=max(maxpen,*(max(0.,.5-math.dist(z["pos"][a],z["pos"][b])) for a,b in itertools.combinations(pos,2)),*(max(0.,-e["dist"]) for e in z["contacts"]),0.)
    def attempt(op,obs,geo):
        nonlocal s,served,missed
        before=s;n=transition(s,op,obs["touch"],geo["adjacent"],c["wear"])
        if n is not None:s=n;opcounts[op]=opcounts.get(op,0)+1
        if op=="basal":
            served+=int(n is not None);missed+=int(n is None)
        return dict(op=op,before=before,accepted=n is not None,after=s)
    def repairs(obs,geo):
        ev=[]
        if s[3]<2:ev.append(attempt("repair-p",obs,geo))
        if s[4]<2:ev.append(attempt("repair-c",obs,geo))
        return ev
    obs,geo=observe(m,d,s,c["transport"]);zero=dict(obs=obs,geometry=geo,events=repairs(obs,geo),state=s,trap=trap(s,c["transport"]))
    n=round(.02/dt);ng=len(post["bodies"])
    for i in range(1,c["rounds"]+1):
        for j in range(n):
            mj.mj_step(m,d);mj.mj_forward(m,d);z=ref.snap(m,d);t=((i-1)*n+j+1)*dt
            check(z,{a:[p[0]+.1*t,p[1]] for a,p in pos.items()},[[.1,0]]*ng,t)
        obs,geo=observe(m,d,s,c["transport"]);events=[attempt(op,obs,geo) for op in choose(json.loads(json.dumps(obs)),i,c["idle"])]
        events+=repairs(obs,geo)
        check(z,{a:[p[0]+.1*i*.02,p[1]] for a,p in pos.items()},[[.1,0]]*ng,i*.02)
        rounds.append(dict(round=i,physical=z,obs=obs,geometry=geo,events=events,state=s,trap=trap(s,c["transport"])))
    pre_probe=ref.snap(m,d);s0=s;unit=np.array(pre_probe["bodies"][-1]["C"])-pre_probe["bodies"][0]["C"];distance=float(np.linalg.norm(unit));unit/=distance
    F=.2 if not c["idle"] and s[2]>=1 and distance<=2.2 else 0.
    if F:
        z=list(s);z[2]-=1;s=tuple(z)
    body_mass=pre_probe["bodies"][0]["M"];force=-F*unit;work=0.;prev=pre_probe
    for j in range(round(.1/dt)):
        d.qfrc_applied[:]=0.;d.qfrc_applied[:2]=force;d.qfrc_applied[-3:-1]=-force
        mj.mj_step(m,d);mj.mj_forward(m,d);z=ref.snap(m,d)
        dx=np.array(z["bodies"][0]["C"])-prev["bodies"][0]["C"];dy=np.array(z["bodies"][-1]["C"])-prev["bodies"][-1]["C"];work+=float(force@(dx-dy))
        t=(j+1)*dt;acc=force/body_mass;accd=-force
        vels=[(np.array([.1,0.])+acc*t).tolist()]+([[.1,0.]] if not grown else [])+[(np.array([.1,0.])+accd*t).tolist()]
        expected={a:(np.array(p)+np.array([.1*t,0.])+.5*t*(t+dt)*(accd if a=="D" else np.zeros(2) if a=="C" and not grown else acc)).tolist() for a,p in pre_probe["pos"].items()}
        escrow=(.025-work) if F else 0.;minbudget=min(minbudget,escrow) if F else minbudget
        check(z,expected,vels,c["rounds"]*.02+t,escrow);prev=z
    heat=.025-work if F else 0.
    return dict(id=c["id"],dt=dt,initial=initial_s,growth=growth,zero=zero,rounds=rounds,opcounts=opcounts,served=served,missed=missed,pre_probe=pre_probe,pre_probe_state=s0,pre_probe_trap=trap(s0,c["transport"]),probe=dict(F=F,unit=unit.tolist(),distance=distance,work=work,heat=heat,final=prev,state=s,trap=trap(s,c["transport"])),maxerr=maxerr,maxP=maxP,maxL=maxL,maxE=maxE,maxpen=maxpen,minbudget=minbudget,residual=.025*units(s)+prev["K"]+heat-balance)
if __name__=="__main__":
    print(json.dumps(dict(meta=dict(core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version())),sort_keys=True))
    for c in json.loads(Path(__file__).with_name("config.json").read_text()):
        for dt in (.001,.0005):print(json.dumps(case(c,dt),sort_keys=True,allow_nan=False))
