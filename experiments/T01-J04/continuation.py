"""Isolated J04 continuation. Original J03 schema3 and all parents unchanged."""
import base64,copy,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-J03"))
from checkpoint_j03 import Joint as Parent,canon,digest,envelope,mj,MASK,sources
from fixtures_j03 import cases
from composed import observe,v
from runtime import point
# Source paths and original fixture are bound to the checkpoint.
def fixture(dt):
    return next(c for c,d in cases() if c["id"]=="grown-plus" and d==dt)
def fingerprint():
    return sources()|{"T01-J04/"+p.name:digest(p.read_bytes()) for p in sorted(HERE.glob("*.py"))}|{"T01-J04/protocol.md":digest((HERE/"protocol.md").read_bytes())}
def exact(a,b):return canon(a)==canon(b)
def normalized(x):return json.loads(canon(x))
def delta(a,b):return [x-y for x,y in zip(a,b)]
def no_forces(s):
    return not np.any(s.d.qfrc_applied) and not np.any(s.d.xfrc_applied) and not s.f["connected"] and s.m.ntendon==0
def reaction(s,wear):
    z=s.snap();events=[];di=s.idx["donor"]
    for a in sorted(s.states):
        i=s.idx[a];roles=s.roles[a];links=s.links[a]
        pg={n:v.gap(s.m,s.d,n,"donor") for n,r in roles.items() if r=="port"}
        speeds={n:float(np.linalg.norm(point(z,i,n)-point(z,di,"donor"))) for n in pg}
        obs=dict(touch={n:abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speeds[n]<=1e-8 for n,g in pg.items()},reserve_J=.025*s.states[a]["E"])
        geo=dict(ports=pg,links=[dict(edge=[p,q],**v.gap(s.m,s.d,p,q)) for p,q in links],relative_speed=speeds)
        local=copy.deepcopy(s.states[a])|s.stock
        ev=v.react(local,roles,links,obs,geo,wear and a=="A",v.choose(copy.deepcopy(obs),True))
        s.stock={k:local[k] for k in ("x","z","d")};s.states[a]={k:local[k] for k in ("nodes","E","Q")}
        events.append(dict(owner=a,obs=obs,geometry=geo,intake=ev["intake"],accepted=ev["accepted"],converts=ev["converts"],basal=ev["basal"],repairs=ev["repairs"]))
    s.f["deficits"]+=sum(e["owner"]=="A" and not e["basal"] for e in events)
    return events
class Continuation:
    def __init__(self,dt,kind,original):
        if kind not in ("local-wear","local-no-wear","remote-wear"):raise ValueError("fixture")
        self.dt=dt;self.kind=kind;self.original=copy.deepcopy(original);self.c=fixture(dt)
        self.j=Parent.restore(self.c,dt,original,round(.56/dt));s=self.s=self.j.s
        if not exact(self.j.payload(),original["payload"]) or not no_forces(s):raise ValueError("original checkpoint")
        self.start=s.step;self.rounds=[]
        before=self.j.record();z=before["native"]["physical"];di=s.idx["donor"];ai=s.idx["A"];k=3*di
        old=copy.deepcopy(z["bodies"][di]);oldp=z["pos"]["donor"]
        gap=.75 if kind=="remote-wear" else .5
        dest=np.asarray(z["pos"]["AP"])+np.array([-gap,0.])
        vel=point(z,ai,"AP");q0=s.d.qpos.copy();v0=s.d.qvel.copy()
        s.d.qpos[k:k+2]+=dest-np.asarray(oldp);s.d.qpos[k+2]=0.
        s.d.qvel[k:k+2]=vel;s.d.qvel[k+2]=0.
        mj.mj_forward(s.m,s.d)
        if not np.array_equal(np.delete(q0,np.s_[k:k+3]),np.delete(s.d.qpos,np.s_[k:k+3])) or not np.array_equal(np.delete(v0,np.s_[k:k+3]),np.delete(s.d.qvel,np.s_[k:k+3])):raise ValueError("noncarrier generalized state changed")
        after=self.j.record();zz=after["native"]["physical"];new=zz["bodies"][di]
        self.exchange=normalized(dict(outgoing=dict(position=oldp,body=old),incoming=dict(position=zz["pos"]["donor"],body=new),stock=copy.deepcopy(s.stock),dP=delta(new["P"],old["P"]),dK=new["K"]-old["K"],dL=new["L"]-old["L"]))
        self.before=normalized(before);self.initial=normalized(after)
        if not no_forces(s):raise ValueError("exchange force")
    def record(self):return normalized(self.j.record())
    def advance(self):
        s=self.s;act=self.j.advance();pre=self.record();obs=None;events=None
        if s.step%round(.02/self.dt)==0:
            public,private=observe(s,False);obs=dict(public=public,private=private)
            events=reaction(s,self.kind!="local-no-wear")
        transition=s.transition()
        if not no_forces(s):raise ValueError("unexpected connector or applied force")
        post=self.record()
        result=normalized(dict(pre=pre,post=post,actuation=act,observation=obs,events=events,transition=transition))
        if events is not None:self.rounds.append(result)
        return result
    def payload(self):
        if self.s.step not in (round(.68/self.dt),round(.76/self.dt)) or not no_forces(self.s):raise ValueError("continuation boundary")
        return normalized(dict(schema=4,kind=self.kind,dt=self.dt,original_sha=self.original["sha256"],fixture_hash=digest(canon(self.c)),sources=fingerprint(),exchange=self.exchange,rounds=self.rounds,native=self.s.payload(),actuator=self.j.a,remodel=self.j.r))
    @classmethod
    def restore(cls,dt,kind,original,obj,step):
        # No mechanical replay. Reconstruct the original current model, boundary and exact ledgers, then install stored integration vector.
        from reference_j04 import predict
        try:
            if set(obj)!={"payload","sha256"} or digest(canon(obj["payload"]))!=obj["sha256"]:raise ValueError("digest")
            p=obj["payload"];c=cls(dt,kind,original);s=c.s;n=p["native"];r=n["record"]
            fixed=dict(schema=4,kind=kind,dt=dt,original_sha=original["sha256"],fixture_hash=digest(canon(c.c)),sources=fingerprint(),exchange=c.exchange,actuator=c.j.a,remodel=c.j.r)
            if set(p)!=set(fixed)|{"rounds","native"} or any(not exact(p[k],v) for k,v in fixed.items()):raise ValueError("metadata/exchange/history")
            if type(step)!=int or step not in (round(.68/dt),round(.76/dt)) or r["step"]!=step:raise ValueError("cursor")
            nr=s.payload();base=c.initial["native"]
            if set(n)!=set(nr) or any(not exact(n[k],nr[k]) for k in nr if k!="record"):raise ValueError("native metadata")
            if set(r)!=set(base):raise ValueError("record schema")
            for k in ("recipe","recipe_t","topology","loss","history"):
                if not exact(r[k],base[k]):raise ValueError("frozen "+k)
            count=round((step-c.start)*dt/.02);pred=predict(base,kind,count)
            if len(p["rounds"])!=count:raise ValueError("round count")
            last=base;frozen=base["fracture"]
            for i,(w,exp) in enumerate(zip(p["rounds"],pred["rows"]),1):
                if set(w)!={"pre","post","actuation","observation","events","transition"}:raise ValueError("witness schema")
                pre=w["pre"]["native"];post=w["post"]["native"]
                if pre["step"]!=c.start+i*round(.02/dt) or post["step"]!=pre["step"] or not exact(pre["states"],last["states"]) or not exact(pre["stock"],last["stock"]):raise ValueError("round cursor/chain")
                if not exact(post["states"],exp["states"]) or not exact(post["stock"],exp["stock"]):raise ValueError("witness ledger")
                for side in (w["pre"],w["post"]):
                    if not exact(side["actuator"],c.j.a) or not exact(side["remodel"],c.j.r):raise ValueError("witness history")
                    for k in ("recipe","recipe_t","topology","loss","history"):
                        if not exact(side["native"][k],base[k]):raise ValueError("witness topology")
                if len(w["events"])!=2:raise ValueError("witness events")
                for ev,ee in zip(w["events"],exp["events"]):
                    acc=ee["accepted"];owner=ee["owner"]
                    actual=dict(intake=any(x[1] for x in ev["intake"]),transfer=bool(ev["accepted"]),convert=any(x[1] for x in ev["converts"]),basal=ev["basal"],**{"repair-p":any(x==[owner+"P",True] for x in ev["repairs"]),"repair-c":any(x==[owner+"C",True] for x in ev["repairs"])})
                    if ev["owner"]!=owner or ev["obs"]["touch"]!={owner+"P":ee["touch"]} or actual!=acc:raise ValueError("witness operations")
                last=post
            if not exact(r["states"],pred["states"]) or not exact(r["stock"],pred["stock"]) or not exact(r,last):raise ValueError("final ledger/readback witness")
            if any(not exact(r["fracture"][k],frozen[k]) for k in frozen if k not in ("deficits","rejections")):raise ValueError("connector history")
            misses=sum(not x["events"][0]["accepted"]["basal"] for x in pred["rows"])
            if r["fracture"]["deficits"]!=frozen["deficits"]+misses:raise ValueError("deficit ledger")
            # Rejection counts are diagnostic, but no decrease or unexpected labels permitted.
            rej=r["fracture"]["rejections"]
            if any(k not in ("reach","precursor","reserve") or type(v)!=int or v<0 for k,v in rej.items()) or any(rej.get(k,0)<v for k,v in frozen["rejections"].items()):raise ValueError("rejections")
            raw=base64.b64decode(r["vector"],validate=True);size=mj.mj_stateSize(s.m,MASK)
            if len(raw)!=8*size:raise ValueError("vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64)
            if not np.isfinite(arr).all():raise ValueError("vector finite")
            s.states=copy.deepcopy(r["states"]);s.stock=copy.deepcopy(r["stock"]);s.f=copy.deepcopy(r["fracture"]);s.step=step;c.rounds=copy.deepcopy(p["rounds"])
            mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
            if not no_forces(s) or abs(s.d.time-step*dt)>1e-10:raise ValueError("native force/clock")
            if not exact(c.payload(),p):raise ValueError("native readback")
            return c
        except (ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError,AssertionError) as e:raise ValueError("continuation checkpoint rejected: "+str(e)) from e
