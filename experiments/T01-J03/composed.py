"""Isolated J03 axial remodeling adapter; frozen parents remain unchanged."""
import copy,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-J02"))
from growth import Scene as Growth,Joint as GrowthJoint,partition,anchor_sites,near,mj,v,admission,choose,observe
from fracture import canon,digest
TKEY="A:remodel"
def bounds(dt):
    return tuple(round(t/dt) for t in (.24,.44,.54,.60))
def finite(x):
    return isinstance(x,(int,float,np.floating)) and math.isfinite(x)
def clean_forces(s):
    s.d.qfrc_applied[:]=0.
    if np.any(s.d.xfrc_applied):raise ValueError("unexpected external Cartesian force")
    mj.mj_forward(s.m,s.d)
def rigid_stats(ids,z):
    pts=np.asarray([z["pos"][n] for n in ids]);C=pts.mean(axis=0)
    return C,.025*len(ids)+sum(float((p-C)@(p-C)) for p in pts)
class Scene(Growth):
    def __init__(self,c,dt):
        if c.get("plastic")!=dict(member="T",position=[0.,2.5],velocity=[0.,-.1,0.]):
            raise ValueError("unsupported J03 fixture")
        super().__init__(c,dt)
        if "T" in self.owners or TKEY in self.idx:raise ValueError("duplicate T")
        self.owners["T"]="A";self.roles["A"]["T"]="inert"
        self.states["A"]["nodes"]["T"]=dict(fuel=0,integrity=0,precursor=0,waste=0)
        self.recipe.append(dict(key=TKEY,members=[["T",[0.,2.5]]],velocity=[0.,-.1,0.]))
        self._install(self.recipe,0.)
        if set(partition(self.recipe))!=set(self.owners) or not near(sum(b["M"] for b in self.snap()["bodies"]),8):
            raise ValueError("initial material inventory")
    def _build(self,recipe,t):
        if self.fracture is None:return super()._build(recipe,t)
        # Same frozen J02 builder, always use material midpoint in plastic fixture.
        bs=[]
        for i,g in enumerate(recipe):
            C=np.mean([p for _,p in g["members"]],axis=0)
            geoms=''.join(f'<geom name="{a}" type="sphere" size=".25" mass="1" pos="{p[0]-C[0]} {p[1]-C[1]} 0" margin="1e-8"/>' for a,p in g["members"])
            site=''
            if g["key"]=="A":
                ps={n:np.asarray(p,dtype=float) for n,p in g["members"]}
                material=(ps["AP"]+ps["AC"])/2;off=material-C
                if abs(off[0])>1e-12:raise ValueError("nonaxial anchor")
                site=f'<site name="core_site" pos="{off[0]} {off[1]} 0" size=".01"/>'
            elif g["key"]==self.skey:site='<site name="sat_site" size=".01"/>'
            bs.append(f'<body name="group{i}" pos="{C[0]} {C[1]} 0"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="hinge" axis="0 0 1"/>{geoms}{site}</body>')
        tendon=f'<tendon><spatial name="link" stiffness="4" springlength="{self.f["rest"]}" damping="0"><site site="core_site"/><site site="sat_site"/></spatial></tendon>' if self.f["connected"] else ''
        xml='<mujoco><compiler inertiafromgeom="true"/><option gravity="0 0 0" timestep=".001" integrator="Euler"/><worldbody>'+''.join(bs)+'</worldbody>'+tendon+'</mujoco>'
        m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
        d.qvel[:]=np.array([g["velocity"] for g in recipe]).ravel();d.time=t
        m.opt.timestep=self.dt;m.geom_margin[:]=0.;m.geom_gap[:]=1e-8;m.geom_condim[:]=1;m.geom_friction[:]=0.;m.geom_solref[:]=[.02,1];m.geom_solimp[:]=[.9,.95,.001,.5,2]
        mj.mj_forward(m,d)
        a,b=anchor_sites(m,d)
        core=next(g for g in recipe if g["key"]=="A")
        ps={n:np.asarray(p,dtype=float) for n,p in core["members"]}
        material=(ps["AP"]+ps["AC"])/2
        if not near(a,[*material,0.]):raise ValueError("anchor placement")
        if m.ntendon and not near(float(d.ten_length[0]),math.dist(a,b)):raise ValueError("native tendon length")
        return m,d


    # Frozen J02 growth transaction, only total scene mass changes from 7 to 8 kg.
    def grow_group(self,req,act):
        pre=self.record();z=pre["physical"];part=partition(self.recipe)
        if set(part)!=set(self.owners):raise ValueError("partition/ownership mismatch")
        a,n,r=req["owner"],req["anchor"],req["raw"]
        reason=None;gap=None;unrelated=None
        if not req["enabled"]:reason="disabled"
        elif act["phase"]!="settled" or act["escrow"]!=0 or np.any(self.d.qfrc_applied) or np.any(self.d.xfrc_applied) or self.m.na:reason="active"
        elif a!="A" or self.owners.get(n)!=a or part.get(n)!=a:reason="wrong-group"
        elif self.owners.get(r)!="environment" or part.get(r)!="raw:"+r:reason="owned"
        else:
            ia,ir=self.idx[a],self.idx["raw:"+r]
            gap=v.gap(self.m,self.d,n,r)
            f=self.d.qfrc_constraint.reshape(-1,3)
            unrelated=max((float(np.max(np.abs(f[i]))) for i in range(len(f)) if i not in (ia,ir)),default=0.)
            if abs(gap["native"])>1e-8 or abs(gap["geometric"])>1e-8:reason="remote"
            elif self.states[a]["E"]<2:reason="reserve"
            elif unrelated>1e-8:reason="unrelated"
        def reject(reason):
            post=self.record()
            if post!=pre:raise ValueError("rejection mutated scene")
            return dict(request=copy.deepcopy(req),accepted=False,reason=reason,gap=gap,unrelated_force=unrelated,pre=pre,post=post)
        if reason:return reject(reason)
        members=sorted([n for n,k in part.items() if k==a]+[r])
        pts=np.asarray([z["pos"][n] for n in members]);C=pts.mean(axis=0)
        I=.025*len(members)+sum(float((p-C)@(p-C)) for p in pts)
        edges=sorted(self.edges[a]+[sorted([n,r])])
        try:v.g07.validate(dict(nodes=[dict(id=k,p=z["pos"][k],m=1.,r=.25) for k in members],edges=[dict(a=p,b=q,kind="rigid") for p,q in edges]))
        except ValueError:return reject("graph-invalid")
        if any(abs(b["angle"])>1e-10 or abs(b["w"])>1e-10 for b in z["bodies"]):raise ValueError("nonaxial fixture")
        b1,b2=z["bodies"][ia],z["bodies"][ir]
        P=np.asarray(b1["P"])+np.asarray(b2["P"]);L=b1["L"]+b2["L"]
        V=P/len(members);w=(L-(C[0]*P[1]-C[1]*P[0]))/I
        recipe=[]
        for g in self.recipe:
            k=g["key"]
            if k=="raw:"+r:continue
            ids=members if k==a else [j for j,_ in g["members"]]
            b=z["bodies"][self.idx[k]]
            velocity=[*V.tolist(),w] if k==a else [*b["V"],b["w"]]
            recipe.append(dict(key=k,members=[[j,z["pos"][j]] for j in ids],velocity=velocity))
        candidate=partition(recipe)
        if set(candidate)!=set(part) or candidate[r]!=a or any(candidate[k]!=part[k] for k in part if k!=r):raise ValueError("candidate partition")
        nm,nd=self._build(recipe,z["t"])
        post=v.ref.snap(nm,nd);loss=z["K"]-post["K"]
        ni={g["key"]:i for i,g in enumerate(recipe)}
        before=pre["connector"];sites=anchor_sites(nm,nd)
        U=.5*4*(float(nd.ten_length[0])-self.f["rest"])**2 if nm.ntendon else 0.
        expected_loss=float(np.sum((np.asarray(b1["V"])-np.asarray(b2["V"]))**2))/3
        if (loss < -1e-12 or not near(loss,expected_loss) or not near(post["P"],z["P"])
            or not near(post["L"],z["L"]) or post["t"]!=z["t"]
            or set(post["pos"])!=set(z["pos"]) or any(not near(post["pos"][k],z["pos"][k]) for k in part)
            or not near(sites,before["sites"]) or not near(U,before["U"])
            or int(nm.ntendon)!=before["ntendon"] or not near(post["bodies"][ni[a]]["M"],3)
            or not near(post["bodies"][ni[a]]["I"],.575)
            or not near(sum(b["M"] for b in post["bodies"]),8)
            or any(not near(post["bodies"][ni[k]][field],z["bodies"][self.idx[k]][field])
                for k in ni if k!=a for field in ("M","C","I","V","w","P","L","K"))):
            raise ValueError("candidate physical invariants")
        # All fallible geometry and conservation checks precede ledger/model installation.
        self.recipe=recipe;self.recipe_t=z["t"];self.m,self.d=nm,nd;self.idx=ni
        self.owners[r]=a;self.roles[a][r]="inert";self.edges[a]=edges
        self.states[a]["nodes"][r]=dict(fuel=0,integrity=0,precursor=0,waste=0)
        self.states[a]["E"]-=2;self.states[a]["Q"]+=2;self.loss+=loss
        self.history.append(dict(step=self.step,owner=a,anchor=n,raw=r))
        return dict(request=copy.deepcopy(req),accepted=True,reason=None,gap=gap,unrelated_force=unrelated,loss=loss,pre=pre,post=self.record())

    def prepare_latch(self,joined):
        """Build and validate a prospective topology; no mutation until commit_latch."""
        pre=self.record();z=pre["physical"];part=partition(self.recipe)
        if type(joined)!=bool or set(part)!=set(self.owners) or self.owners.get("T")!="A":
            raise ValueError("latch ownership")
        core=sorted(n for n,k in part.items() if k=="A" and n!="T")
        if core not in (["AC","AP"],["AC","AP","R"]) or part.get("S")!=self.skey:
            raise ValueError("latch core partition")
        if joined and part.get("T")!=TKEY or not joined and part.get("T")!="A":
            raise ValueError("latch phase")
        if np.any(self.d.qfrc_applied) or np.any(self.d.xfrc_applied) or self.m.na or np.max(np.abs(self.d.qfrc_constraint))>1e-8:
            raise ValueError("latch active or unrelated constraint")
        if any(abs(b["angle"])>1e-10 or abs(b["w"])>1e-10 or abs(b["V"][0])>1e-10 for b in z["bodies"]):
            raise ValueError("outside axial latch fixture")
        a=z["bodies"][self.idx["A"]];n=len(core)
        if joined:
            b=z["bodies"][self.idx[TKEY]]
            P=np.asarray(a["P"])+np.asarray(b["P"]);L=a["L"]+b["L"];ids=sorted(core+["T"])
            C,I=rigid_stats(ids,z);V=P/(n+1);w=float((L-(C[0]*P[1]-C[1]*P[0]))/I)
            want_loss=.5*n/(n+1)*sum((x-y)**2 for x,y in zip(a["V"],b["V"]))
            new=[dict(key="A",members=[[k,z["pos"][k]] for k in ids],velocity=[*V.tolist(),w])]
        else:
            # Axial lock implies identical translational velocities and zero angular velocity.
            C,I=rigid_stats(core,z);V=list(a["V"]);w=float(a["w"]);want_loss=0.
            new=[dict(key="A",members=[[k,z["pos"][k]] for k in core],velocity=[*V,w])]
        recipe=[]
        for g in self.recipe:
            k=g["key"]
            if k=="A":recipe.extend(new)
            elif k==TKEY:continue
            else:
                b=z["bodies"][self.idx[k]]
                recipe.append(dict(key=k,members=[[j,z["pos"][j]] for j,_ in g["members"]],velocity=[*b["V"],b["w"]]))
        if not joined:recipe.append(dict(key=TKEY,members=[["T",z["pos"]["T"]]],velocity=[*V,w]))
        expected=dict(part);expected["T"]="A" if joined else TKEY
        if partition(recipe)!=expected:raise ValueError("latch candidate partition")
        # Normalize recipe representation at the native boundary; preserve exact numeric values.
        recipe=__import__("json").loads(canon(recipe))
        nm,nd=self._build(recipe,z["t"]);post=v.ref.snap(nm,nd);loss=z["K"]-post["K"]
        ni={g["key"]:i for i,g in enumerate(recipe)}
        sites=anchor_sites(nm,nd);U=.5*4*(float(nd.ten_length[0])-self.f["rest"])**2 if nm.ntendon else 0.
        invariant=(loss>=-1e-12 and near(loss,want_loss) and near(post["P"],z["P"]) and near(post["L"],z["L"])
            and post["t"]==z["t"] and set(post["pos"])==set(z["pos"])
            and all(near(post["pos"][k],z["pos"][k]) for k in part)
            and near(sites,pre["connector"]["sites"]) and near(U,pre["connector"]["U"])
            and int(nm.ntendon)==pre["connector"]["ntendon"] and near(sum(b["M"] for b in post["bodies"]),8)
            and near(post["bodies"][ni["A"]]["M"],n+int(joined)) and near(post["bodies"][ni["A"]]["I"],I)
            and all(near(post["bodies"][ni[k]][field],z["bodies"][self.idx[k]][field])
                for k in ni if k not in ("A",TKEY) for field in ("M","C","I","V","w","P","L","K")))
        if not invariant or np.max(np.abs(nd.qfrc_constraint))>1e-8:raise ValueError("latch physical invariants")
        if not joined and (not near(post["bodies"][ni[TKEY]]["M"],1) or not near(post["bodies"][ni[TKEY]]["I"],.025)):
            raise ValueError("release member mass/inertia")
        # No negative heat correction/clipping: retain signed roundoff in loss.
        return dict(pre=pre,recipe=recipe,m=nm,d=nd,idx=ni,loss=loss,joined=joined)
    def commit_latch(self,candidate):
        if self.record()!=candidate["pre"]:raise ValueError("stale latch candidate")
        self.recipe=candidate["recipe"];self.recipe_t=candidate["pre"]["physical"]["t"]
        self.m,self.d,self.idx=candidate["m"],candidate["d"],candidate["idx"]
        return dict(joined=candidate["joined"],loss=candidate["loss"],pre=candidate["pre"],post=self.record())

def new_history():
    return dict(phase="prehistory",D0=None,Dend=None,Hsum=0.,H=None,gate=None,decision=None,
        history_work=0.,impulse=0.,internal_work=0.,escrow=0.,heat=0.,fixture_loss=0.,
        release_loss=0.,relock_loss=0.,events=[])
def local_distance(s):
    z=s.snap();return float(z["pos"]["T"][1]-z["pos"]["AP"][1])
class Joint(GrowthJoint):
    def __init__(self,c,dt):
        self.c=copy.deepcopy(c);self.s=Scene(c["body"],dt);self.r=new_history()
        self.obs0,self.ray0=observe(self.s,c["sensor"])
        cmd=choose(copy.deepcopy(self.obs0),c["command"]);why=admission(c,self.s)
        if cmd!=1 or why is not None:raise ValueError("unsupported initial pulse")
        self.a=dict(reason=None,command=cmd,debit=4,phase="active",escrow=.1,heat=0.,work=0.)
        self.s.states["A"]["E"]-=4
    def record(self):
        return dict(native=self.s.record(),actuator=copy.deepcopy(self.a),remodel=copy.deepcopy(self.r))
    def payload(self):
        raise NotImplementedError("J03 strict composed persistence pending")
    @classmethod
    def restore(cls,*args,**kwargs):
        raise NotImplementedError("J03 strict composed persistence pending")
    def force_for_next(self):
        """Declared next-step force, using only current phase/history and experimental clock."""
        s=self.s;r=self.r;start,gate,end,_=bounds(s.dt)
        if start<=s.step<gate:
            j=(s.step-start)//round(.05/s.dt)
            return 4.*self.c["plastic"]["h"]*(1,-1,-1,1)[j],0.
        if gate<=s.step<end and r["phase"]=="paid":
            return 0.,math.copysign(1.,r["H"])
        return 0.,0.
    def force_vector(self,h,p):
        s=self.s;f=np.zeros_like(s.d.qfrc_applied)
        if h or p:
            if TKEY not in s.idx:raise ValueError("force on latched member")
            f[3*s.idx[TKEY]+1]=h+p;f[3*s.idx["A"]+1]=-p
        return f
    def boundary_force(self):
        # At the prehistory cut retain zero; at active history/paid boundaries
        # store the force for the next step. All transactions run force-free.
        h,p=self.force_for_next()
        if self.s.step==bounds(self.s.dt)[0]:h=0.
        return self.force_vector(h,p)
    def advance(self):
        s=self.s;r=self.r;start,gate,end,_=bounds(s.dt)
        if s.step<start:
            a=super().advance()
            return dict(pulse=a,history_force=0.,paid_force=0.,history_work=0.,internal_work=0.)
        if self.a["phase"]!="settled" or self.a["escrow"]!=0:raise ValueError("overlapping pulse")
        h,p=self.force_for_next();old=s.snap();f=self.force_vector(h,p)
        if np.any(s.d.xfrc_applied):raise ValueError("external Cartesian force")
        s.d.qfrc_applied[:]=f;s.advance();z=s.snap()
        T=z["pos"]["T"][1]-old["pos"]["T"][1];A=z["pos"]["AP"][1]-old["pos"]["AP"][1]
        Wext=float(h*T);Wint=float(p*(T-A))
        if not all(finite(x) for x in (Wext,Wint)) or r["escrow"]-Wint < -1e-12:raise ValueError("paid work outside escrow")
        r["history_work"]+=Wext;r["impulse"]+=h*s.dt;r["internal_work"]+=Wint;r["escrow"]-=Wint
        clean_forces(s)
        return dict(pulse=None,applied=f.tolist(),history_force=h,paid_force=p,history_work=Wext,internal_work=Wint)
    def remodel(self):
        s=self.s;r=self.r;start,gate,end,_=bounds(s.dt);out=[]
        if s.step==start:
            r["D0"]=local_distance(s);r["phase"]="history"
        if start<s.step<=gate:
            r["Hsum"]+=s.dt*(local_distance(s)-r["D0"])
        if s.step==gate:
            r["Dend"]=local_distance(s);N=gate-start
            r["H"]=r["Hsum"]-s.dt*(N+1)/2*(r["Dend"]-r["D0"])
            z=s.snap();a=z["bodies"][s.idx["A"]];b=z["bodies"][s.idx[s.skey]];t=z["bodies"][s.idx[TKEY]]
            E=s.states["A"]["E"];r["gate"]=dict(y=z["pos"]["AP"][1],ys=z["pos"]["S"][1],yt=z["pos"]["T"][1],
                v=a["V"][1],w=b["V"][1],vt=t["V"][1],rest=s.f["rest"],E=E,connected=s.f["connected"])
            H=0. if self.c["plastic"]["ablated"] else r["H"]
            reason="fixed" if not self.c["plastic"]["enabled"] else "signal" if abs(H)<.0004 else "reserve" if E<4 else "accepted"
            tx=s.commit_latch(s.prepare_latch(True));r["fixture_loss"]=tx["loss"];out.append(dict(kind="history-lock",**tx))
            r["events"].append(dict(kind="history-lock",step=s.step,loss=tx["loss"]))
            r["decision"]=reason;r["phase"]="locked"
            if reason=="accepted":
                candidate=s.prepare_latch(False)
                if s.states["A"]["E"]<4 or not near(candidate["loss"],0.):raise ValueError("release ledger")
                tx=s.commit_latch(candidate);s.states["A"]["E"]-=4
                r["release_loss"]=tx["loss"];r["heat"]=.02;r["escrow"]=.08;r["phase"]="paid"
                out.append(dict(kind="paid-release",**tx,ledger_post=s.record()))
                r["events"].append(dict(kind="paid-release",step=s.step,loss=tx["loss"]))
            out.append(dict(kind="gate",reason=reason,reserve=E,H=H))
        if s.step==end:
            if r["phase"]=="paid":
                if r["escrow"]<.02-1e-12:raise ValueError("relock fee unavailable")
                candidate=s.prepare_latch(True);tx=s.commit_latch(candidate)
                r["relock_loss"]=tx["loss"];r["heat"]+=r["escrow"]+tx["loss"];r["escrow"]=0.
                out.append(dict(kind="paid-lock",**tx));r["events"].append(dict(kind="paid-lock",step=s.step,loss=tx["loss"]))
            r["phase"]="settled"
        return out
    def advance_transaction(self):
        s=self.s;act=self.advance();pre=s.record();after=None;obs=None;events=None
        if s.step%round(.02/s.dt)==0:
            public,private=observe(s,self.c["sensor"]);obs=dict(public=public,private=private)
            events=s.react();after=s.record()
        fracture=s.transition();growth=[]
        if s.step==round(self.c["growth"]["time"]/s.dt):
            growth.append(s.grow_group(self.c["growth"],self.a))
        remodel=self.remodel()
        s.d.qfrc_applied[:]=self.boundary_force();mj.mj_forward(s.m,s.d)
        return dict(actuation=act,pre=pre,after_react=after,observation=obs,physiology=events,fracture=fracture,
            growth=growth,remodel=remodel,record=self.record())
def make_joint(c,dt):
    if "plastic" in c:return Joint(c,dt)
    # Frozen no-feature path: resolve J02 explicitly, not a permissive schema fallback.
    sys.path.insert(0,str(ROOT/"T01-J02"))
    from checkpoint import Joint as Frozen
    return Frozen(c,dt)
