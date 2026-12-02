"""T01-E01 native compliant connector; no-feature paths delegate unchanged."""
import base64,copy,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-D01"))
from remodeling import Scene as Parent,canon,digest,vector,enc,MASK,mj,v

class Scene(Parent):
    def __init__(self,c,dt):
        self.fracture=None
        super().__init__(c,dt)
        self.fracture=c.get("fracture")
        if self.fracture is None:return
        if self.spec is not None or c["requests"] or "S" in self.owners:raise ValueError("combined mechanisms unsupported")
        f=self.fracture
        self.f=dict(connected=True,rest=.85,precursor=f["precursor"],link=1,waste=0,bulk_units=49-f["precursor"],sink=0.,broken=None,history=[],rejections={},deficits=0)
        self.skey="A:satellite"
        self.recipe.append(dict(key=self.skey,members=[["S",[0.,-1.1]]],velocity=[0.,-2*f["u"]/3,0.]))
        self._ownership(True)
        self._install(self.recipe,0.)
    def _ownership(self,connected):
        self.owners["S"]="A" if connected else "environment"
        if connected:
            self.roles["A"]["S"]="inert"
            self.states["A"]["nodes"]["S"]=dict(fuel=0,integrity=0,precursor=0,waste=0)
        else:
            self.roles["A"].pop("S",None);self.states["A"]["nodes"].pop("S",None)
    def _build(self,recipe,t):
        if self.fracture is None:return super()._build(recipe,t)
        # Same reviewed planar D01 builder geometry/joints; two additional COM sites.
        bs=[]
        for i,g in enumerate(recipe):
            C=np.mean([p for _,p in g["members"]],axis=0)
            geoms=''.join(f'<geom name="{a}" type="sphere" size=".25" mass="1" pos="{p[0]-C[0]} {p[1]-C[1]} 0" margin="1e-8"/>' for a,p in g["members"])
            site='<site name="core_site" size=".01"/>' if g["key"]=="A" else '<site name="sat_site" size=".01"/>' if g["key"]==self.skey else ''
            bs.append(f'<body name="group{i}" pos="{C[0]} {C[1]} 0"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="hinge" axis="0 0 1"/>{geoms}{site}</body>')
        tendon=f'<tendon><spatial name="link" stiffness="4" springlength="{self.f["rest"]}" damping="0"><site site="core_site"/><site site="sat_site"/></spatial></tendon>' if self.f["connected"] else ''
        xml='<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep=".001" integrator="Euler"/><worldbody>'+''.join(bs)+'</worldbody>'+tendon+'</mujoco>'
        m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
        d.qvel[:]=np.array([g["velocity"] for g in recipe]).ravel();d.time=t
        m.opt.timestep=self.dt;m.geom_margin[:]=0.;m.geom_gap[:]=1e-8;m.geom_condim[:]=1;m.geom_friction[:]=0.;m.geom_solref[:]=[.02,1];m.geom_solimp[:]=[.9,.95,.001,.5,2]
        mj.mj_forward(m,d);return m,d
    def mechanics(self):
        z=self.snap();a=z["bodies"][self.idx["A"]];s=z["bodies"][self.idx[self.skey]]
        D=math.dist(a["C"],s["C"]);length=float(self.d.ten_length[0]) if self.m.ntendon else None
        return dict(D=D,length=length,U=.5*4*(length-self.f["rest"])**2 if length is not None else 0.,ntendon=int(self.m.ntendon),passive=self.d.qfrc_passive.tolist(),constraint=self.d.qfrc_constraint.tolist())
    def record(self):
        z=super().record()
        if self.fracture is not None:z.update(fracture=copy.deepcopy(self.f),connector=self.mechanics())
        return z
    def payload(self):
        p=super().payload()
        if self.fracture is not None:
            for name in ("fracture.py","run.py","config.json"):
                p["sources"]["T01-E01/"+name]=digest((HERE/name).read_bytes())
        return p
    def react(self):
        ev=super().react()
        if self.fracture is not None:self.f["deficits"]+=sum(e["owner"]=="A" and not e["basal"] for e in ev)
        return ev
    def _rebuild_connector(self):
        z=self.snap()
        recipe=[]
        for g in self.recipe:
            b=z["bodies"][self.idx[g["key"]]]
            if abs(b["angle"])>1e-10:raise ValueError("outside axial fixture")
            recipe.append(dict(key=g["key"],members=[[n,z["pos"][n]] for n,_ in g["members"]],velocity=[*b["V"],b["w"]]))
        self.recipe=recipe;self.recipe_t=z["t"];self._install(recipe,z["t"])
    def transition(self):
        if self.fracture is None:return super().transition()
        f=self.f;spec=self.fracture;out=[]
        z=self.mechanics()
        if f["connected"] and z["U"]>=spec["threshold"]:
            pre=self.record();f["sink"]+=z["U"];f["connected"]=False;f["broken"]=self.step
            f["waste"]+=f["link"];f["link"]=0;f["rejections"]={}
            f["history"].append(dict(kind="fracture",step=self.step,rest=f["rest"],energy=z["U"]))
            self._ownership(False);self._rebuild_connector()
            out.append(dict(kind="fracture",step=self.step,pre=pre,post=self.record()))
        due=(spec["mode"]=="local" and f["broken"] is not None and self.step-f["broken"]>=round(.02/self.dt)) or (spec["mode"]=="scheduled" and self.step in (round(.206/self.dt),round(.306/self.dt)))
        if not f["connected"] and due:
            pre=self.record();D=pre["connector"]["D"];E=self.states["A"]["E"]
            reason="reach" if D>.96 else "precursor" if f["precursor"]<1 else "reserve" if E<2 else None
            if reason is None:
                f["connected"]=True;f["rest"]=D;f["precursor"]-=1;f["link"]=1
                self.states["A"]["E"]-=2;self.states["A"]["Q"]+=2
                f["history"].append(dict(kind="repair",step=self.step,rest=D,energy=.05))
                self._ownership(True);self._rebuild_connector()
                out.append(dict(kind="repair",step=self.step,reason=None,pre=pre,post=self.record()))
            else:
                count=f["rejections"].get(reason,0)
                # Diagnostic counts are not physical state; rejection does not change resources or native vector.
                f["rejections"][reason]=count+1
                if count==0 or spec["mode"]=="scheduled":
                    out.append(dict(kind="repair",step=self.step,reason=reason,pre=pre,post=self.record()))
        return out
    @classmethod
    def restore(cls,c,dt,obj,expected_step):
        if "fracture" not in c:return super().restore(c,dt,obj,expected_step)
        try:
            if set(obj)!={"payload","sha256"} or digest(canon(obj["payload"]))!=obj["sha256"]:raise ValueError("digest")
            p=obj["payload"];s=cls(c,dt);ref=s.payload();r=p["record"];f=r["fracture"]
            if set(p)!=set(ref) or any(p[k]!=ref[k] for k in ref if k not in ("record","size")):raise ValueError("metadata")
            if set(r)!=set(ref["record"]) or set(f)!=set(s.f) or type(r["step"])!=int or r["step"]!=expected_step:raise ValueError("schema/cursor")
            if not math.isclose(r["physical"]["t"],expected_step*dt,abs_tol=1e-10,rel_tol=0) or not 0<=r["recipe_t"]<=r["physical"]["t"]:raise ValueError("clock")
            nonneg=lambda x:type(x)==int and x>=0
            if type(f["connected"])!=bool or not all(nonneg(f[k]) for k in ("precursor","link","waste","bulk_units","deficits")):raise ValueError("connector inventory")
            # Validate alternating transaction history and material accounting without replaying mechanics.
            connected=True;rest=.85;broken=None;prec=c["fracture"]["precursor"];waste=0;sink=0.;last=0
            for h in f["history"]:
                if set(h)!={"kind","step","rest","energy"} or type(h["step"])!=int or not last<h["step"]<=expected_step:raise ValueError("history")
                last=h["step"]
                if h["kind"]=="fracture" and connected and h["rest"]==rest and math.isfinite(h["energy"]) and h["energy"]>=c["fracture"]["threshold"]:
                    connected=False;broken=last;waste+=1;sink+=h["energy"]
                elif h["kind"]=="repair" and not connected and prec>0 and .5<=h["rest"]<=.96 and h["energy"]==.05:
                    mode=c["fracture"]["mode"]
                    if mode=="off" or (mode=="local" and last-broken<round(.02/dt)) or (mode=="scheduled" and last not in (round(.206/dt),round(.306/dt))):raise ValueError("repair timing")
                    connected=True;rest=h["rest"];prec-=1
                else:raise ValueError("history transition")
            if (f["connected"],f["rest"],f["broken"],f["precursor"],f["link"],f["waste"],f["bulk_units"],f["sink"])!=(connected,rest,broken,prec,int(connected),waste,49-c["fracture"]["precursor"],sink):raise ValueError("connector history ledger")
            if not isinstance(f["rejections"],dict) or any(k not in ("reach","precursor","reserve") or not nonneg(n) or n==0 for k,n in f["rejections"].items()):raise ValueError("rejections")
            s._ownership(connected)
            if r["topology"]!=s.topology() or r["history"]!=[] or r["loss"]!=0.:raise ValueError("ownership")
            recipe=r["recipe"];members={g["key"]:sorted(n for n,_ in g["members"]) for g in s.recipe}
            if len(recipe)!=len(members) or [g["key"] for g in recipe]!=[g["key"] for g in s.recipe]:raise ValueError("partition")
            for g in recipe:
                if sorted(n for n,_ in g["members"])!=members[g["key"]] or len(g["velocity"])!=3 or not all(math.isfinite(x) for x in g["velocity"]) or any(len(q)!=2 or not all(math.isfinite(x) for x in q) for _,q in g["members"]):raise ValueError("recipe")
            st=r["states"];stock=r["stock"];rounds=expected_step//round(.02/dt)
            if stock!=dict(x=c["donor"]["x"]-rounds,z=rounds,d=c["donor"]["x"]-rounds) or set(st)!=set(s.states):raise ValueError("stock")
            for a,state in st.items():
                if set(state)!={"nodes","E","Q"} or not all(nonneg(state[k]) for k in ("E","Q")) or state["nodes"]!=s.states[a]["nodes"]:raise ValueError("ledger")
            paid=c["fracture"]["precursor"]-prec
            e0=next(o["E"] for o in c["organisms"] if o["id"]=="A")
            if st["A"]["Q"]!=rounds-f["deficits"]+2*paid or st["A"]["E"]+st["A"]["Q"]!=e0 or not 0<=f["deficits"]<=rounds or st["B"]["E"]!=2*rounds or st["B"]["Q"]!=3*rounds:raise ValueError("physiology ledger")
            s.f=copy.deepcopy(f);s.recipe=copy.deepcopy(recipe);s.recipe_t=r["recipe_t"];s._install(s.recipe,s.recipe_t);s.states=copy.deepcopy(st);s.stock=copy.deepcopy(stock);s.step=expected_step
            if s.units()!=5*c["donor"]["x"]+sum(o["E"] for o in c["organisms"]):raise ValueError("energy ledger")
            raw=base64.b64decode(r["vector"],validate=True);size=mj.mj_stateSize(s.m,MASK)
            if p["size"]!=size or len(raw)!=8*size:raise ValueError("vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64)
            if not np.isfinite(arr).all():raise ValueError("vector finite")
            mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
            if s.record()!=r:raise ValueError("native readback")
            return s
        except (KeyError,TypeError,ValueError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
