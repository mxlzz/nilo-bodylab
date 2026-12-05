"""Restricted J02 checkpoint: rebuild current partition, not initial trajectory."""
import base64, copy, math, sys
import numpy as np
from growth import Joint as Base, Scene, partition, near, mj, ROOT
from adapter import canon, digest, envelope, admission, source_hashes
from fracture import MASK

def sources():
    paths=("T01-J02/growth.py","T01-J02/checkpoint.py","T01-J02/driver.py","T01-J02/fixture.py","T01-J02/reference.py","T01-J02/protocol.md")
    return source_hashes()|{p:digest((ROOT/p).read_bytes()) for p in paths}

def cuts(c,dt):
    return (round((.19 if c["id"].startswith("detached-") else .14)/dt),round(.22/dt))

def offset(s):
    k=mj.mj_name2id(s.m,mj.mjtObj.mjOBJ_SITE,"core_site")
    if k<0:raise ValueError("missing anchor")
    return s.m.site_pos[k].tolist()

def nonneg(x):return type(x)==int and x>=0
def finite(x):return type(x) in (float,int) and math.isfinite(x)

class Joint(Base):
    def payload(self):
        s=self.s
        if s.step not in cuts(self.c,s.dt) or self.a["phase"]!="settled" or self.a["escrow"]!=0 or np.any(s.d.qfrc_applied) or np.any(s.d.xfrc_applied):
            raise ValueError("settled checkpoint boundary required")
        return dict(schema=2,fixture_hash=digest(canon(self.c)),sources=sources(),
                    native=s.payload(),actuator=copy.deepcopy(self.a),anchor_offset=offset(s))

    @classmethod
    def restore(cls,c,dt,obj,step):
        try:
            if set(obj)!={"payload","sha256"} or digest(canon(obj["payload"]))!=obj["sha256"]:raise ValueError("digest")
            p=obj["payload"]
            if set(p)!={"schema","fixture_hash","sources","native","actuator","anchor_offset"} or p["schema"]!=2 or p["fixture_hash"]!=digest(canon(c)) or p["sources"]!=sources():raise ValueError("metadata")
            if type(step)!=int or step not in cuts(c,dt):raise ValueError("checkpoint boundary")
            s=Scene(c["body"],dt);ref=s.payload();n=p["native"];r=n["record"];f=r["fracture"];act=p["actuator"]
            if set(n)!=set(ref) or any(n[k]!=ref[k] for k in ref if k not in ("record","size")):raise ValueError("native metadata")
            if set(r)!=set(ref["record"]) or set(f)!=set(s.f) or type(r["step"])!=int or r["step"]!=step:raise ValueError("schema/cursor")
            if not finite(r["physical"]["t"]) or not near(r["physical"]["t"],step*dt,1e-10) or not finite(r["recipe_t"]) or not 0<=r["recipe_t"]<=r["physical"]["t"]:raise ValueError("clock")
            reason=admission(c,s);paid=4 if reason is None else 0
            if set(act)!={"reason","command","debit","phase","escrow","heat","work"} or act["reason"]!=reason or act["command"]!=c["command"] or type(act["debit"])!=int or act["debit"]!=paid or act["phase"]!="settled":raise ValueError("actuator admission")
            if any(not finite(act[k]) or act[k]<0 for k in ("escrow","heat","work")) or act["escrow"]!=0 or not near(act["heat"]+act["work"],.025*paid,1e-8) or act["work"]>.0125*paid+1e-8:raise ValueError("actuator ledger")
            if type(f["connected"])!=bool or not all(nonneg(f[k]) for k in ("precursor","link","waste","bulk_units","deficits")):raise ValueError("connector inventory")
            spec=c["body"]["fracture"];prec=spec["precursor"];connected=True;rest=.85;broken=None;waste=0;sink=0.;last=0
            if not isinstance(f["history"],list):raise ValueError("fracture history")
            for h in f["history"]:
                if set(h)!={"kind","step","rest","energy"} or type(h["step"])!=int or not last<h["step"]<=step or not finite(h["rest"]) or not finite(h["energy"]):raise ValueError("fracture history")
                last=h["step"]
                if h["kind"]=="fracture" and connected and h["rest"]==rest and h["energy"]>=spec["threshold"]:
                    connected=False;broken=last;waste+=1;sink+=h["energy"]
                elif h["kind"]=="repair" and not connected and prec>0 and .5<=h["rest"]<=.96 and h["energy"]==.05 and spec["mode"]=="local" and last-broken>=round(.02/dt):
                    connected=True;rest=h["rest"];prec-=1
                else:raise ValueError("fracture transition")
            if (f["connected"],f["rest"],f["broken"],f["precursor"],f["link"],f["waste"],f["bulk_units"],f["sink"])!=(connected,rest,broken,prec,int(connected),waste,49-spec["precursor"],sink):raise ValueError("connector history ledger")
            if not isinstance(f["rejections"],dict) or any(k not in ("reach","precursor","reserve") or not nonneg(x) or x==0 for k,x in f["rejections"].items()):raise ValueError("rejections")
            hist=r["history"];req=c["growth"]
            if not isinstance(hist,list) or len(hist)>1:raise ValueError("growth history")
            grown=bool(hist)
            if grown:
                h=hist[0];expected=dict(step=round(req["time"]/dt),owner=req["owner"],anchor=req["anchor"],raw=req["raw"])
                if h!=expected or type(h["step"])!=int or h["step"]>step or h["step"]<=round(.06/dt) or not req["enabled"] or (h["owner"],h["anchor"],h["raw"])!=("A","AP","R"):raise ValueError("growth admission history")
            # Validate the measured signed projection loss against the declared
            # collinear fixture; no use of a saved future trajectory.
            target_loss=(.005**2/3 if c["id"]=="attached-inelastic" else 0.) if grown else 0.
            if not finite(r["loss"]) or r["loss"]< -1e-12 or (not grown and r["loss"]!=0.) or not near(r["loss"],target_loss):raise ValueError("fusion loss")
            expected_last=max([0]+[h["step"] for h in hist]+[h["step"] for h in f["history"]])
            if not near(r["recipe_t"],expected_last*dt,1e-10):raise ValueError("rebuild cursor")
            s._ownership(connected)
            part=partition(s.recipe);keys=[g["key"] for g in s.recipe]
            if grown:
                part["R"]="A";keys.remove("raw:R");s.owners["R"]="A";s.roles["A"]["R"]="inert"
                s.edges["A"]=sorted(s.edges["A"]+[["AP","R"]])
                s.states["A"]["nodes"]["R"]=dict(fuel=0,integrity=0,precursor=0,waste=0)
            recipe=r["recipe"]
            if r["topology"]!=s.topology() or partition(recipe)!=part or [g["key"] for g in recipe]!=keys:raise ValueError("ownership/partition")
            for g in recipe:
                if set(g)!={"key","members","velocity"} or len(g["velocity"])!=3 or not all(finite(x) for x in g["velocity"]):raise ValueError("recipe")
                if abs(g["velocity"][2])>1e-10 or abs(g["velocity"][0])>1e-10:raise ValueError("axial velocity")
                for _,q in g["members"]:
                    if len(q)!=2 or not all(finite(x) for x in q):raise ValueError("recipe positions")
            pos={k:q for g in recipe for k,q in g["members"]}
            if not near(np.subtract(pos["AP"],pos["AC"]),[0.,.5],1e-8) or (grown and not near(np.subtract(pos["R"],pos["AP"]),[0.,.5],1e-8)):raise ValueError("rigid geometry")
            for key,xy in (("BP",[1.,0.]),("BC",[1.5,0.]),("donor",[.5,0.])):
                if not near(pos[key],xy,1e-8):raise ValueError("stationary environment geometry")
            if any(abs(pos[k][0])>1e-8 for k in ("AP","AC","S","R")):raise ValueError("axial geometry")
            if not near(p["anchor_offset"],[0.,-.25 if grown else 0.,0.],1e-8):raise ValueError("anchor offset")
            st=r["states"];stock=r["stock"];rounds=step//round(.02/dt);x=c["body"]["donor"]["x"]
            if stock!=dict(x=x-rounds,z=rounds,d=x-rounds) or any(not nonneg(v) for v in stock.values()) or set(st)!=set(s.states):raise ValueError("stock")
            for owner,state in st.items():
                if set(state)!={"nodes","E","Q"} or not all(nonneg(state[k]) for k in ("E","Q")) or state["nodes"]!=s.states[owner]["nodes"]:raise ValueError("node ledger")
            # Check finite reserve admission in actual chronological event history.
            e0=next(o["E"] for o in c["body"]["organisms"] if o["id"]=="A")
            E=e0-paid;Q=deficits=0;repairs={h["step"] for h in f["history"] if h["kind"]=="repair"}
            gt=hist[0]["step"] if grown else None
            for i in range(1,step+1):
                if i%round(.02/dt)==0:
                    if E:E-=1;Q+=1
                    else:deficits+=1
                if i in repairs:
                    if E<2:raise ValueError("repair reserve")
                    E-=2;Q+=2
                if i==gt:
                    if E<2:raise ValueError("growth reserve")
                    E-=2;Q+=2
            if (st["A"]["E"],st["A"]["Q"],f["deficits"])!=(E,Q,deficits) or st["B"]["E"]!=2*rounds or st["B"]["Q"]!=3*rounds:raise ValueError("physiology ledger")
            s.f=copy.deepcopy(f);s.recipe=copy.deepcopy(recipe);s.recipe_t=r["recipe_t"];s._install(s.recipe,s.recipe_t)
            s.states=copy.deepcopy(st);s.stock=copy.deepcopy(stock);s.step=step;s.history=copy.deepcopy(hist);s.loss=r["loss"]
            if s.units()+paid!=5*x+sum(o["E"] for o in c["body"]["organisms"]):raise ValueError("energy ledger")
            if offset(s)!=p["anchor_offset"]:raise ValueError("native anchor readback")
            raw=base64.b64decode(r["vector"],validate=True);size=mj.mj_stateSize(s.m,MASK)
            if n["size"]!=size or len(raw)!=8*size:raise ValueError("vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64)
            if not np.isfinite(arr).all():raise ValueError("vector finite")
            mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
            if np.any(s.d.qfrc_applied) or np.any(s.d.xfrc_applied):raise ValueError("checkpoint force")
            if s.record()!=r or s.payload()!=n:raise ValueError("native readback")
            j=cls.__new__(cls);j.c=copy.deepcopy(c);j.s=s;j.a=copy.deepcopy(act)
            if j.payload()!=p:raise ValueError("wrapper readback")
            return j
        except (KeyError,TypeError,ValueError,OverflowError,IndexError) as e:
            raise ValueError("checkpoint rejected: "+str(e)) from e
