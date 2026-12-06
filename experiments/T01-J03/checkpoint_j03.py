"""Strict J03 checkpoint; restore current native recipe and ledgers, never replay history."""
import base64,copy,json,math,sys
import numpy as np
from composed import Joint as Base,partition,near,mj,ROOT,TKEY,bounds,new_history
from fracture import MASK,canon,digest
from adapter import envelope
sys.path.insert(0,str(ROOT/"T01-J02"))
from checkpoint import sources as parent_sources
def sources():
    names=("composed.py","checkpoint_j03.py","driver_j03.py","fixtures_j03.py","reference.py","protocol.md","native-contract.md")
    return parent_sources()|{"T01-J03/"+n:digest((ROOT/"T01-J03"/n).read_bytes()) for n in names}
def cuts(dt):return tuple(round(t/dt) for t in (.24,.49,.56))
def offset(s):
    k=mj.mj_name2id(s.m,mj.mjtObj.mjOBJ_SITE,"core_site")
    if k<0:raise ValueError("material site missing")
    return s.m.site_pos[k].tolist()
def finite(x):return type(x) in (int,float) and math.isfinite(x)
def nonneg(x):return type(x)==int and x>=0
def exact(a,b):return canon(a)==canon(b)

class Joint(Base):
    def payload(self):
        s=self.s
        if s.step not in cuts(s.dt) or self.a["phase"]!="settled" or self.a["escrow"]!=0 or np.any(s.d.xfrc_applied) or not np.array_equal(s.d.qfrc_applied,self.boundary_force()):
            raise ValueError("checkpoint phase or force")
        return json.loads(canon(dict(schema=3,fixture_hash=digest(canon(self.c)),sources=sources(),
            native=s.payload(),actuator=copy.deepcopy(self.a),remodel=copy.deepcopy(self.r),anchor_offset=offset(s))))

    @classmethod
    def restore(cls,c,dt,obj,step):
        try:
            if set(obj)!={"payload","sha256"} or digest(canon(obj["payload"]))!=obj["sha256"]:raise ValueError("digest")
            p=obj["payload"]
            if set(p)!={"schema","fixture_hash","sources","native","actuator","remodel","anchor_offset"} or p["schema"]!=3 or p["fixture_hash"]!=digest(canon(c)) or p["sources"]!=sources():raise ValueError("metadata")
            if type(step)!=int or step not in cuts(dt):raise ValueError("checkpoint boundary")
            j=cls(c,dt);s=j.s;ref=s.payload();K0=s.snap()["K"]
            n=p["native"];r=n["record"];f=r["fracture"];a=p["actuator"];m=p["remodel"]
            if set(n)!=set(ref) or any(n[k]!=ref[k] for k in ref if k not in ("record","size")):raise ValueError("native metadata")
            if set(r)!=set(ref["record"]) or set(f)!=set(s.f) or type(r["step"])!=int or r["step"]!=step:raise ValueError("schema/cursor")
            if not finite(r["physical"]["t"]) or not near(r["physical"]["t"],step*dt,1e-10) or not finite(r["recipe_t"]) or not 0<=r["recipe_t"]<=r["physical"]["t"]:raise ValueError("clock")
            if set(a)!={"reason","command","debit","phase","escrow","heat","work"} or a["reason"] is not None or a["command"]!=c["command"] or type(a["debit"])!=int or a["debit"]!=4 or a["phase"]!="settled":raise ValueError("actuator admission")
            if any(not finite(a[k]) or a[k]<0 for k in ("escrow","heat","work")) or a["escrow"]!=0 or not near(a["heat"]+a["work"],.1,1e-8) or a["work"]>.05+1e-8:raise ValueError("actuator ledger")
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

            req=c["growth"];grown=req["enabled"]
            gt=round(req["time"]/dt)
            hist=r["history"];expected=[dict(step=gt,owner="A",anchor="AP",raw="R")] if grown else []
            if hist!=expected or (grown and type(hist[0]["step"])!=int):raise ValueError("growth history")
            if not finite(r["loss"]) or abs(r["loss"])>1e-12 or (not grown and r["loss"]!=0.):raise ValueError("fusion loss")
            start,gate,end,_=bounds(dt)
            if set(m)!=set(new_history()) or any(not finite(m[k]) for k in ("D0","Hsum","history_work","impulse","internal_work","escrow","heat","fixture_loss","release_loss","relock_loss")):
                raise ValueError("remodel schema")
            if m["D0"]<.5 or m["escrow"] < -1e-12 or min(m[k] for k in ("fixture_loss","release_loss","relock_loss")) < -1e-12:
                raise ValueError("remodel finite domain")
            debit=0;locked=False
            if step==start:
                if m["phase"]!="history" or any(m[k] is not None for k in ("Dend","H","gate","decision")) or m["events"]!=[] or any(m[k]!=0. for k in ("Hsum","history_work","impulse","internal_work","escrow","heat","fixture_loss","release_loss","relock_loss")):
                    raise ValueError("prehistory boundary")
                if not near(m["D0"],r["physical"]["pos"]["T"][1]-r["physical"]["pos"]["AP"][1]):raise ValueError("prehistory distance")
            else:
                if not finite(m["Dend"]) or not finite(m["H"]) or not near(m["H"],m["Hsum"]-dt*(gate-start+1)/2*(m["Dend"]-m["D0"])):raise ValueError("history integral")
                g=m["gate"]
                if set(g)!={"y","ys","yt","v","w","vt","rest","E","connected"} or not all(finite(g[k]) for k in ("y","ys","yt","v","w","vt","rest")) or not nonneg(g["E"]) or type(g["connected"])!=bool or not near(m["Dend"],g["yt"]-g["y"]):
                    raise ValueError("gate witness")
                pre_conn=True;pre_rest=.85
                for h in f["history"]:
                    if h["step"]>gate:break
                    pre_conn=h["kind"]=="repair"
                    if pre_conn:pre_rest=h["rest"]
                if (g["connected"],g["rest"])!=(pre_conn,pre_rest):raise ValueError("gate connector")
                mass=3 if grown else 2
                if not near(m["fixture_loss"],.5*mass/(mass+1)*(g["v"]-g["vt"])**2):raise ValueError("fixture loss")
                if not near(m["history_work"],1.6*dt*c["plastic"]["h"]**2,1e-8) or abs(m["impulse"])>1e-10:raise ValueError("external history ledger")
                H=0. if c["plastic"]["ablated"] else m["H"]
                why="fixed" if not c["plastic"]["enabled"] else "signal" if abs(H)<.0004 else "reserve" if g["E"]<4 else "accepted"
                if m["decision"]!=why:raise ValueError("gate decision")
                debit=4*int(why=="accepted");locked=step>=end or not debit
                phase="settled" if step>=end else "paid" if debit else "locked"
                if m["phase"]!=phase:raise ValueError("remodel phase")
                events=[dict(kind="history-lock",step=gate,loss=m["fixture_loss"])]
                if debit:
                    events.append(dict(kind="paid-release",step=gate,loss=m["release_loss"]))
                    if abs(m["release_loss"])>1e-12:raise ValueError("release loss")
                    if step<end:
                        if not near(m["heat"],.02) or m["escrow"]<.02-1e-12 or m["relock_loss"]!=0. or not near(m["escrow"]+m["internal_work"],.08,1e-8):raise ValueError("active escrow")
                    else:
                        events.append(dict(kind="paid-lock",step=end,loss=m["relock_loss"]))
                        if m["escrow"]!=0. or not near(m["heat"]+m["internal_work"]-m["relock_loss"],.1,1e-8):raise ValueError("settled escrow")
                elif any(m[k]!=0. for k in ("internal_work","escrow","heat","release_loss","relock_loss")):raise ValueError("unpaid ledger")
                if m["events"]!=events:raise ValueError("remodel event history")
            expected_last=max([0]+[h["step"] for h in hist]+[h["step"] for h in f["history"]]+[h["step"] for h in m["events"]])
            if not near(r["recipe_t"],expected_last*dt,1e-10):raise ValueError("rebuild cursor")
            s._ownership(connected)
            part=partition(s.recipe);keys=[g["key"] for g in s.recipe]
            if grown:
                part["R"]="A";keys.remove("raw:R");s.owners["R"]="A";s.roles["A"]["R"]="inert"
                s.edges["A"]=sorted(s.edges["A"]+[["AP","R"]])
                s.states["A"]["nodes"]["R"]=dict(fuel=0,integrity=0,precursor=0,waste=0)
            if locked:part["T"]="A";keys.remove(TKEY)
            recipe=r["recipe"]
            if r["topology"]!=s.topology() or partition(recipe)!=part or [g["key"] for g in recipe]!=keys:raise ValueError("ownership/partition")
            for g in recipe:
                if set(g)!={"key","members","velocity"} or len(g["velocity"])!=3 or not all(finite(x) for x in g["velocity"]) or abs(g["velocity"][2])>1e-10 or abs(g["velocity"][0])>1e-10:raise ValueError("axial recipe")
                ids=[k for k,_ in g["members"]]
                if ids!=sorted(k for k,owner in part.items() if owner==g["key"]):raise ValueError("member ordering")
                for _,q in g["members"]:
                    if len(q)!=2 or not all(finite(x) for x in q):raise ValueError("recipe positions")
            pos={k:q for g in recipe for k,q in g["members"]}
            if not near(np.subtract(pos["AP"],pos["AC"]),[0.,.5],1e-8) or (grown and not near(np.subtract(pos["R"],pos["AP"]),[0.,.5],1e-8)):raise ValueError("rigid geometry")
            for key,xy in (("BP",[1.,0.]),("BC",[1.5,0.]),("donor",[.5,0.])):
                if not near(pos[key],xy,1e-8):raise ValueError("stationary geometry")
            if any(abs(pos[k][0])>1e-8 for k in ("AP","AC","S","R","T")):raise ValueError("axial positions")
            if any(math.dist(x,y)<.5-1e-8 for i,x in enumerate(pos.values()) for y in list(pos.values())[i+1:]):raise ValueError("recipe overlap")
            ids=[k for k in part if part[k]=="A"]
            expected_offset=(np.asarray(pos["AP"])+np.asarray(pos["AC"]))/2-np.mean([pos[k] for k in ids],axis=0)
            if not near(p["anchor_offset"],[*expected_offset,0.],1e-8):raise ValueError("anchor offset")
            st=r["states"];stock=r["stock"];rounds=step//round(.02/dt);x=c["body"]["donor"]["x"]
            if stock!=dict(x=x-rounds,z=rounds,d=x-rounds) or any(not nonneg(v) for v in stock.values()) or set(st)!=set(s.states):raise ValueError("stock")
            for owner,state in st.items():
                if set(state)!={"nodes","E","Q"} or not all(nonneg(state[k]) for k in ("E","Q")) or state["nodes"]!=s.states[owner]["nodes"]:raise ValueError("node ledger")
            e0=next(o["E"] for o in c["body"]["organisms"] if o["id"]=="A")
            E=e0-4;Q=deficits=0;repairs={h["step"] for h in f["history"] if h["kind"]=="repair"}
            for i in range(1,step+1):
                if i%round(.02/dt)==0:
                    if E:E-=1;Q+=1
                    else:deficits+=1
                if i in repairs:
                    if E<2:raise ValueError("repair reserve")
                    E-=2;Q+=2
                if grown and i==gt:
                    if E<2:raise ValueError("growth reserve")
                    E-=2;Q+=2
                if i==gate:
                    if E!=m["gate"]["E"] or E<debit:raise ValueError("gate reserve")
                    E-=debit
            if (st["A"]["E"],st["A"]["Q"],f["deficits"])!=(E,Q,deficits) or st["B"]["E"]!=2*rounds or st["B"]["Q"]!=3*rounds:raise ValueError("physiology ledger")
            s.f=copy.deepcopy(f);s.recipe=copy.deepcopy(recipe);s.recipe_t=r["recipe_t"];s._install(s.recipe,s.recipe_t)
            s.states=copy.deepcopy(st);s.stock=copy.deepcopy(stock);s.step=step;s.history=copy.deepcopy(hist);s.loss=r["loss"]
            if s.units()+4+debit!=5*x+sum(o["E"] for o in c["body"]["organisms"]):raise ValueError("energy units")
            if offset(s)!=p["anchor_offset"]:raise ValueError("material anchor readback")
            raw=base64.b64decode(r["vector"],validate=True);size=mj.mj_stateSize(s.m,MASK)
            if n["size"]!=size or len(raw)!=8*size:raise ValueError("vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64)
            if not np.isfinite(arr).all():raise ValueError("vector finite")
            mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
            j.a=copy.deepcopy(a);j.r=copy.deepcopy(m)
            if np.any(s.d.xfrc_applied) or not np.array_equal(s.d.qfrc_applied,j.boundary_force()):raise ValueError("applied force")
            if not exact(s.payload(),n):raise ValueError("native readback")
            z=s.snap();co=s.mechanics()
            resid=.025*(E+Q-e0)+a["heat"]+a["escrow"]+m["heat"]+m["escrow"]+z["K"]+co["U"]+f["sink"]+s.loss+m["fixture_loss"]-K0-m["history_work"]
            if abs(resid)>3*dt+1e-8:raise ValueError("combined energy balance")
            if not exact(j.payload(),p):raise ValueError("wrapper readback")
            return j
        except (KeyError,TypeError,ValueError,OverflowError,IndexError,AttributeError) as e:
            raise ValueError("checkpoint rejected: "+str(e)) from e
