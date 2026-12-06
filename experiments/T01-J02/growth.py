"""J02 isolated group-specific growth transaction. No parent changes."""
import copy, math, sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-J01"))
from adapter import Joint as Pulse, Scene as Elastic, admission, choose, observe, mj
from fracture import v

def partition(recipe):
    keys=set();nodes={}
    for g in recipe:
        key=g["key"]
        if key in keys:raise ValueError("duplicate mechanical group")
        keys.add(key)
        for n,p in g["members"]:
            if n in nodes:raise ValueError("duplicate mechanical member")
            nodes[n]=key
    return nodes

def anchor_sites(m,d):
    ids=[mj.mj_name2id(m,mj.mjtObj.mjOBJ_SITE,k) for k in ("core_site","sat_site")]
    if min(ids)<0:raise ValueError("missing native material site")
    return [d.site_xpos[k].tolist() for k in ids]

def near(a,b,tol=1e-12):
    return bool(np.allclose(a,b,atol=tol,rtol=0))

class Scene(Elastic):
    def _build(self,recipe,t):
        if self.fracture is None or partition(recipe).get("R")!="A":return super()._build(recipe,t)
        # Frozen E01 planar builder; material site declared at compilation.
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

    def mechanics(self):
        result=super().mechanics()
        a,b=anchor_sites(self.m,self.d)
        result["D"]=math.dist(a,b)
        if result["length"] is not None and not near(result["length"],result["D"]):
            raise ValueError("material tendon length")
        result["sites"]=[a,b]
        return result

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
            or not near(sum(b["M"] for b in post["bodies"]),7)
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

class Joint(Pulse):
    def __init__(self,c,dt):
        self.c=copy.deepcopy(c);self.s=Scene(c["body"],dt)
        self.obs0,self.ray0=observe(self.s,c["sensor"])
        cmd=choose(copy.deepcopy(self.obs0),c["command"])
        if cmd!=c["command"]:raise ValueError("unexpected controller command")
        reason=admission(c,self.s);paid=4 if reason is None else 0
        self.a=dict(reason=reason,command=cmd,debit=paid,phase="active" if paid else "settled",escrow=.025*paid,heat=0.,work=0.)
        self.s.states["A"]["E"]-=paid
    def payload(self):
        raise NotImplementedError("J02 strict composed checkpoint pending; do not use parent schema")
    @classmethod
    def restore(cls,*args,**kwargs):
        raise NotImplementedError("J02 strict composed checkpoint pending; no parent fallback")
    def advance_transaction(self):
        act=self.advance();s=self.s
        pre=s.record();after_react=None
        obs=None;events=None
        if s.step%round(.02/s.dt)==0:
            public,private=observe(s,self.c["sensor"])
            obs=dict(public=public,private=private)
            events=s.react();after_react=s.record()
        tx=s.transition();growth=[]
        req=self.c["growth"]
        if s.step==round(req["time"]/s.dt):
            growth.append(s.grow_group(req,self.a))
            if self.c["id"]=="attached-grow" and growth[0]["accepted"]:
                growth.append(s.grow_group(req,self.a))
        return dict(actuation=act,pre=pre,after_react=after_react,observation=obs,physiology=events,fracture=tx,growth=growth,record=self.record())
