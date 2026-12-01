"""Typed ideal-lock remodeling extension to the frozen C01 Scene."""
import copy,math,sys,base64
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-C01"))
from runtime import Scene as Base,canon,digest,vector,enc,point,inertia,cross,MASK,mj,v
class Scene(Base):
    def __init__(self,c,dt):
        super().__init__(c,dt)
        self.spec=c.get("remodel")
        if self.spec is None:return
        a=self.spec["owner"];n=self.spec["satellite"]["id"];p=self.spec["satellite"]["p"]
        if c["requests"] or n in self.owners or a not in self.states:raise ValueError("unsupported combined transaction")
        self.skey=a+":satellite"
        self.owners[n]=a;self.roles[a][n]="inert"
        self.states[a]["nodes"][n]=dict(fuel=0,integrity=0,precursor=0,waste=0)
        self.recipe.append(dict(key=self.skey,members=[[n,p]],velocity=[0,0,0]))
        self._install(self.recipe,0.)
        self.r=dict(phase="history",H=0.,history_work=0.,probe_work=0.,internal_work=0.,escrow=0.,heat=0.,fixture_loss=0.,decision=None,gate_E=None)
    def record(self):
        z=super().record()
        if getattr(self,"spec",None) is not None:z["remodel"]=copy.deepcopy(self.r)
        return z
    def payload(self):
        p=super().payload()
        if self.spec is not None:
            for name in ("remodeling.py","run.py","config.json"):
                p["sources"]["T01-D01/"+name]=digest((HERE/name).read_bytes())
        return p
    def _transfer(self,joined):
        a=self.spec["owner"];n=self.spec["satellite"]["id"];z=self.snap()
        pre=self.record();targets=(a,self.skey) if joined else (a,)
        if any(k not in self.idx for k in targets):raise ValueError("partition")
        old=[z["bodies"][self.idx[k]] for k in targets]
        ids=sorted([n]+[k for k,o in self.owners.items() if o==a and k!=n])
        if joined:
            P=sum((np.array(b["P"]) for b in old),np.zeros(2));L=sum(b["L"] for b in old)
            C,I=inertia(np.array([z["pos"][i] for i in ids]));V=P/len(ids);w=(L-cross(C,P))/I
            new=[dict(key=a,members=[[i,z["pos"][i]] for i in ids],velocity=[*V.tolist(),w])]
        else:
            b=old[0];core=[i for i in ids if i!=n]
            C=np.mean([z["pos"][i] for i in core],axis=0);r=C-np.array(b["C"])
            V=np.array(b["V"])+b["w"]*np.array([-r[1],r[0]])
            sv=point(z,self.idx[a],n)
            new=[dict(key=a,members=[[i,z["pos"][i]] for i in core],velocity=[*V.tolist(),b["w"]]),dict(key=self.skey,members=[[n,z["pos"][n]]],velocity=[*sv.tolist(),b["w"]])]
        recipe=[]
        for g in self.recipe:
            k=g["key"]
            if k==a:recipe.extend(new)
            elif k in targets:continue
            else:
                b=z["bodies"][self.idx[k]]
                recipe.append(dict(key=k,members=[[i,z["pos"][i]] for i,_ in g["members"]],velocity=[*b["V"],b["w"]]))
        nm,nd=self._build(recipe,z["t"]);post=v.ref.snap(nm,nd);loss=z["K"]-post["K"]
        if loss < -1e-12:raise ValueError("non-passive transfer")
        self.recipe=recipe;self.recipe_t=z["t"];self.m,self.d=nm,nd;self.idx={g["key"]:i for i,g in enumerate(recipe)}
        return dict(joined=joined,pre=pre,post=self.record(),loss=loss)
    def advance(self):
        if self.spec is None:return super().advance()
        a=self.spec["owner"];si=self.idx.get(self.skey);i=self.idx[a];prev=self.snap();self.d.qfrc_applied[:]=0
        phase=self.r["phase"];F=0.
        if phase=="history":
            F=self.spec["h"]*(1,-1,-1,1)[self.step//round(.1/self.dt)]
        elif phase=="paid":F=1. if self.r["H"]>0 else -1.
        if phase in ("history","paid"):
            if si is None:raise ValueError("locked during axial phase")
            self.d.qfrc_applied[3*i+1]=F;self.d.qfrc_applied[3*si+1]=-F
        elif phase=="probe":self.d.qfrc_applied[3*i+2]=.1
        z=super().advance()
        if phase in ("history","paid"):
            work=F*((z["bodies"][i]["C"][1]-prev["bodies"][i]["C"][1])-(z["bodies"][si]["C"][1]-prev["bodies"][si]["C"][1]))
            if phase=="history":
                self.r["history_work"]+=work
                self.r["H"]+=self.dt*(z["bodies"][i]["C"][1]-z["bodies"][si]["C"][1]-.85)
            else:
                self.r["internal_work"]+=work;self.r["escrow"]-=work
                if self.r["escrow"]< -1e-12:raise ValueError("insufficient escrow")
        elif phase=="probe":
            self.r["probe_work"]+=.1*(z["bodies"][i]["angle"]-prev["bodies"][i]["angle"])
        return z
    def transition(self):
        a=self.spec["owner"];out=[]
        if self.step==round(.4/self.dt):
            tx=self._transfer(True);out.append(dict(kind="history-lock",**tx));self.r["fixture_loss"]+=tx["loss"]
            h=0. if self.spec["ablated"] else self.r["H"];E=self.states[a]["E"];self.r["gate_E"]=E
            why="fixed" if not self.spec["enabled"] else "signal" if abs(h)<.001 else "reserve" if E<4 else None
            pre=self.record()
            if why is None:
                tx=self._transfer(False);out.append(dict(kind="paid-release",**tx))
                self.states[a]["E"]-=4;self.r["escrow"]=.08;self.r["heat"]+=.02+tx["loss"];self.r["phase"]="paid"
            else:self.r["phase"]="locked"
            self.r["decision"]=why or "accepted"
            out.append(dict(kind="gate",reason=why,pre=pre,post=self.record()))
        elif self.step==round(.6/self.dt):
            if self.r["phase"]=="paid":
                tx=self._transfer(True);out.append(dict(kind="paid-lock",**tx))
                if self.r["escrow"]<.02-1e-12:raise ValueError("lock escrow")
                self.r["heat"]+=self.r["escrow"]+tx["loss"];self.r["escrow"]=0.
            self.r["phase"]="probe"
        return out
    @classmethod
    def restore(cls,c,dt,obj,expected_step):
        if "remodel" not in c:return super().restore(c,dt,obj,expected_step)
        try:
            if set(obj)!={"payload","sha256"} or digest(canon(obj["payload"]))!=obj["sha256"]:raise ValueError("digest")
            p=obj["payload"];s=cls(c,dt);ref=s.payload()
            if set(p)!=set(ref) or any(p[k]!=ref[k] for k in ref if k not in ("record","size")):raise ValueError("metadata")
            r=p["record"];a=s.spec["owner"];n=s.spec["satellite"]["id"];ext=r["remodel"]
            if set(r)!=set(ref["record"]) or set(ext)!=set(s.r) or type(r["step"])!=int or r["step"]!=expected_step:raise ValueError("schema/cursor")
            if not math.isclose(r["physical"]["t"],expected_step*dt,abs_tol=1e-10,rel_tol=0) or not 0<=r["recipe_t"]<=r["physical"]["t"]:raise ValueError("clock")
            if r["topology"]!=s.topology() or r["history"]!=[] or r["loss"]!=0.:raise ValueError("ownership/history")
            if any(not isinstance(ext[k],(int,float)) or not math.isfinite(ext[k]) for k in ("H","history_work","probe_work","internal_work","escrow","heat","fixture_loss")):raise ValueError("numeric state")
            effective=0. if s.spec["ablated"] else ext["H"]
            if type(ext["gate_E"])!=int or ext["gate_E"]<0:raise ValueError("gate")
            reason="fixed" if not s.spec["enabled"] else "signal" if abs(effective)<.001 else "reserve" if ext["gate_E"]<4 else "accepted"
            paid=reason=="accepted"
            if ext["decision"]!=reason or ext["phase"]!=("paid" if paid else "locked") or ext["escrow"]<0 or ext["probe_work"]!=0.:raise ValueError("phase/escrow")
            if paid:
                if not math.isclose(ext["escrow"]+ext["heat"]+ext["internal_work"],.1,abs_tol=1e-10,rel_tol=0):raise ValueError("escrow ledger")
            elif any(ext[k]!=0 for k in ("escrow","heat","internal_work")):raise ValueError("inactive ledger")
            members={g["key"]:sorted(i for i,_ in g["members"]) for g in s.recipe}
            if not paid:members[a]=sorted(members[a]+members.pop(s.skey))
            recipe=r["recipe"];keys=[g["key"] for g in recipe]
            if len(keys)!=len(set(keys)) or set(keys)!=set(members):raise ValueError("partition")
            for g in recipe:
                if sorted(i for i,_ in g["members"])!=members[g["key"]] or len(g["velocity"])!=3 or not all(math.isfinite(x) for x in g["velocity"]) or any(len(q)!=2 or not all(math.isfinite(x) for x in q) for _,q in g["members"]):raise ValueError("recipe")
            stock=r["stock"];st=r["states"];nonneg=lambda x:type(x)==int and x>=0
            if set(st)!=set(s.states) or set(stock)!={"x","z","d"} or not all(nonneg(x) for x in stock.values()) or stock["x"]+stock["z"]!=c["donor"]["x"] or stock["d"]!=stock["x"]:raise ValueError("stock")
            for owner,state in st.items():
                if set(state)!={"nodes","E","Q"} or not all(nonneg(state[k]) for k in ("E","Q")) or set(state["nodes"])!=set(s.states[owner]["nodes"]):raise ValueError("ledger")
                for i,inv in state["nodes"].items():
                    if set(inv)!=set(s.states[owner]["nodes"][i]) or not all(nonneg(x) for x in inv.values()) or inv!=s.states[owner]["nodes"][i]:raise ValueError("node state")
            u0=s.units();s.recipe=copy.deepcopy(recipe);s.recipe_t=r["recipe_t"];s._install(s.recipe,s.recipe_t);s.step=r["step"];s.states=copy.deepcopy(st);s.stock=copy.deepcopy(stock);s.r=copy.deepcopy(ext)
            if s.units()!=u0-4*int(paid):raise ValueError("energy ledger")
            raw=base64.b64decode(r["vector"],validate=True);size=mj.mj_stateSize(s.m,MASK)
            if p["size"]!=size or len(raw)!=8*size:raise ValueError("vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64)
            if not np.isfinite(arr).all():raise ValueError("vector finite")
            mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
            if s.record()!=r:raise ValueError("native readback")
            return s
        except (KeyError,TypeError,ValueError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
