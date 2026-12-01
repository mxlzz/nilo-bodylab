"""Experimental reusable planar rigid Scene. No controller policy or fixture cases."""
import base64,copy,hashlib,importlib.util,importlib.metadata as md,json,math,platform,sys
from pathlib import Path
import numpy as np
import mujoco as mj
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"V01-A01a"))
sp=importlib.util.spec_from_file_location("v01",ROOT/"V01-A01a/run.py");v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v)
MASK=mj.mjtState.mjSTATE_INTEGRATION
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(x):return hashlib.sha256(x).hexdigest()
def vector(m,d):
    a=np.empty(mj.mj_stateSize(m,MASK),dtype=np.float64);mj.mj_getState(m,d,a,MASK);return a
def enc(a):return base64.b64encode(np.asarray(a,dtype="<f8").tobytes()).decode()
def point(z,idx,a):
    b=z["bodies"][idx];r=np.asarray(z["pos"][a])-np.asarray(b["C"])
    return np.asarray(b["V"])+b["w"]*np.array([-r[1],r[0]])
def cross(a,b):return float(a[0]*b[1]-a[1]*b[0])
def inertia(points):
    C=np.mean(points,axis=0);return C,.025*len(points)+sum(float(np.dot(p-C,p-C)) for p in points)
def fingerprints():
    names=["T01-C01/runtime.py","T01-C01/run.py","T01-C01/config.json","D01-A01/run.py","G07-A01/compiler.py","V01-A01a/run.py","V01-A01a/controller.py"]
    return {p:digest((ROOT/p).read_bytes()) for p in names}
class Scene:
    def __init__(self,c,dt):
        self.c=copy.deepcopy(c);self.dt=dt;self.step=0;self.loss=0.;self.history=[];self.roles={};self.edges={};self.links={};self.states={};self.owners={};self.recipe=[]
        for o in sorted(c["organisms"],key=lambda o:o["id"]):
            a=o["id"];ns=sorted(o["nodes"],key=lambda n:n["id"]);ids=[n["id"] for n in ns]
            if a in self.states or "donor" in ids or set(ids)&set(self.owners):raise ValueError("duplicate identity")
            self.roles[a]={n["id"]:n["role"] for n in ns}
            if any(r not in ("port","converter","relay","inert") for r in self.roles[a].values()):raise ValueError("role")
            self.edges[a]=sorted([sorted(e) for e in o["edges"]]);self.links[a]=sorted([list(e) for e in o["links"]])
            v.g07.validate(dict(nodes=[dict(id=n["id"],p=n["p"],m=1.,r=.25) for n in ns],edges=[dict(a=p,b=q,kind="rigid") for p,q in self.edges[a]]))
            if any(sorted(e) not in self.edges[a] for e in self.links[a]):raise ValueError("link")
            self.recipe.append(dict(key=a,members=[[n["id"],n["p"]] for n in ns],velocity=o["velocity"]))
            self.owners.update({i:a for i in ids})
            st=v.make_state(dict(x=0,E=o["E"],precursor=2),ids,self.roles[a]);self.states[a]={k:st[k] for k in ("nodes","E","Q")}
        for n in sorted(c["raw"],key=lambda n:n["id"]):
            a=n["id"]
            if a in self.owners or a=="donor":raise ValueError("duplicate raw")
            self.owners[a]="environment";self.recipe.append(dict(key="raw:"+a,members=[[a,n["p"]]],velocity=n["velocity"]))
        self.owners["donor"]="environment";self.recipe.append(dict(key="donor",members=[["donor",c["donor"]["p"]]],velocity=c["donor"]["velocity"]))
        self.recipe_t=0.;self.stock=dict(x=c["donor"]["x"],z=0,d=c["donor"]["x"])
        self._install(self.recipe,self.recipe_t)
    def _build(self,recipe,t):
        groups=[[(n,p) for n,p in g["members"]] for g in recipe];vel=[g["velocity"] for g in recipe]
        m,d=v.ref.build(groups,vel,t);m.opt.timestep=self.dt;m.geom_margin[:]=0.;m.geom_gap[:]=1e-8;m.geom_condim[:]=1;m.geom_friction[:]=0.;m.geom_solref[:]=[.02,1];m.geom_solimp[:]=[.9,.95,.001,.5,2]
        mj.mj_forward(m,d);return m,d
    def _install(self,recipe,t):
        self.m,self.d=self._build(recipe,t)
        self.idx={g["key"]:i for i,g in enumerate(recipe)}
    def snap(self):return v.ref.snap(self.m,self.d)
    def topology(self):return dict(owners=self.owners,roles=self.roles,edges=self.edges,links=self.links)
    def units(self):return 4*(sum(n["fuel"] for s in self.states.values() for n in s["nodes"].values())+self.stock["x"])+self.stock["d"]+sum(s["E"]+s["Q"] for s in self.states.values())
    def record(self):
        return copy.deepcopy(dict(step=self.step,recipe=self.recipe,recipe_t=self.recipe_t,topology=self.topology(),states=self.states,stock=self.stock,loss=self.loss,history=self.history,physical=self.snap(),vector=enc(vector(self.m,self.d))))
    def react(self):
        z=self.snap();events=[];di=self.idx["donor"]
        for a in sorted(self.states):
            i=self.idx[a];roles=self.roles[a];links=self.links[a]
            pg={n:v.gap(self.m,self.d,n,"donor") for n,r in roles.items() if r=="port"}
            speeds={n:float(np.linalg.norm(point(z,i,n)-point(z,di,"donor"))) for n in pg}
            obs=dict(touch={n:abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speeds[n]<=1e-8 for n,g in pg.items()},reserve_J=.025*self.states[a]["E"])
            geo=dict(ports=pg,links=[dict(edge=[p,q],**v.gap(self.m,self.d,p,q)) for p,q in links],relative_speed=speeds)
            local=copy.deepcopy(self.states[a])|self.stock
            ev=v.react(local,roles,links,obs,geo,False,v.choose(copy.deepcopy(obs),True))
            self.stock={k:local[k] for k in ("x","z","d")};self.states[a]={k:local[k] for k in ("nodes","E","Q")}
            events.append(dict(owner=a,obs=obs,geometry=geo,intake=ev["intake"],accepted=ev["accepted"],converts=ev["converts"],basal=ev["basal"],repairs=ev["repairs"]))
        return events
    def grow(self,req):
        a,n,r=req["owner"],req["anchor"],req["raw"];pre=self.record();z=pre["physical"];reason=None;gap=None;unrelated=None
        if not req["enabled"]:reason="disabled"
        elif a not in self.states or self.owners.get(n)!=a:reason="anchor"
        elif self.owners.get(r)!="environment" or "raw:"+r not in self.idx:reason="owned"
        else:
            gap=v.gap(self.m,self.d,n,r);ia,ir=self.idx[a],self.idx["raw:"+r]
            f=self.d.qfrc_constraint.reshape(-1,3)
            unrelated=max((float(np.max(np.abs(f[i]))) for i in range(len(f)) if i not in (ia,ir)),default=0.)
            if abs(gap["native"])>1e-8 or abs(gap["geometric"])>1e-8:reason="remote"
            elif self.states[a]["E"]<2:reason="energy"
            elif unrelated>1e-8 or np.any(self.d.qfrc_applied) or np.any(self.d.xfrc_applied) or self.m.na:reason="active-unrelated"
        if reason:return dict(request=req,accepted=False,reason=reason,gap=gap,unrelated_force=unrelated,pre=pre,post=self.record())
        members=sorted([n for n,o in self.owners.items() if o==a]+[r]);pts=np.asarray([z["pos"][n] for n in members]);C,I=inertia(pts);edges=sorted(self.edges[a]+[sorted([req["anchor"],r])])
        try:v.g07.validate(dict(nodes=[dict(id=n,p=z["pos"][n],m=1.,r=.25) for n in members],edges=[dict(a=p,b=q,kind="rigid") for p,q in edges]))
        except ValueError:return dict(request=req,accepted=False,reason="graph-invalid",gap=gap,unrelated_force=unrelated,pre=pre,post=self.record())
        P=np.asarray(z["bodies"][ia]["P"])+np.asarray(z["bodies"][ir]["P"]);L=z["bodies"][ia]["L"]+z["bodies"][ir]["L"];V=P/len(members);w=(L-cross(C,P))/I
        recipe=[]
        for g in self.recipe:
            k=g["key"]
            if k=="raw:"+r:continue
            if k==a:recipe.append(dict(key=a,members=[[n,z["pos"][n]] for n in members],velocity=[*V.tolist(),w]))
            else:
                b=z["bodies"][self.idx[k]];recipe.append(dict(key=k,members=[[n,z["pos"][n]] for n,_ in g["members"]],velocity=[*b["V"],b["w"]]))
        nm,nd=self._build(recipe,z["t"]);post=v.ref.snap(nm,nd);loss=z["K"]-post["K"]
        if loss < -1e-12:raise ValueError("non-passive projection")
        self.recipe=recipe;self.recipe_t=z["t"];self.m,self.d=nm,nd;self.idx={g["key"]:i for i,g in enumerate(recipe)}
        self.owners[r]=a;self.roles[a][r]="inert";self.edges[a]=edges
        self.states[a]["nodes"][r]=dict(fuel=0,integrity=0,precursor=0,waste=0)
        self.states[a]["E"]-=2;self.states[a]["Q"]+=2;self.loss+=loss
        self.history.append(dict(step=self.step,owner=a,anchor=req["anchor"],raw=r))
        return dict(request=req,accepted=True,reason=None,gap=gap,unrelated_force=unrelated,loss=loss,pre=pre,post=self.record())
    def advance(self):
        mj.mj_step(self.m,self.d);mj.mj_forward(self.m,self.d);self.step+=1
        return self.snap()
    def payload(self):
        return dict(schema=1,config_hash=digest(canon(self.c)),dt=self.dt,core=md.version("mujoco-core"),numpy=np.__version__,python=platform.python_version(),machine=platform.machine(),sources=fingerprints(),mask=int(MASK),size=mj.mj_stateSize(self.m,MASK),record=self.record())
    @classmethod
    def restore(cls,c,dt,obj,expected_step):
        try:
            if set(obj)!={"payload","sha256"} or digest(canon(obj["payload"]))!=obj["sha256"]:raise ValueError("digest")
            p=obj["payload"];s=cls(c,dt);ref=s.payload()
            if set(p)!=set(ref) or any(p[k]!=ref[k] for k in ref if k not in ("record","size")):raise ValueError("metadata")
            r=p["record"]
            if set(r)!=set(ref["record"]) or type(r["step"])!=int or r["step"]!=expected_step:raise ValueError("cursor")
            if not math.isclose(r["physical"]["t"],r["step"]*dt,abs_tol=1e-10,rel_tol=0):raise ValueError("time")
            if not 0<=r["recipe_t"]<=r["physical"]["t"] or not math.isfinite(r["loss"]) or r["loss"]< -1e-12:raise ValueError("recipe time or loss")
            # Validate topology from the trusted fixture and accepted request history, without replaying physics.
            prev=0
            for h in r["history"]:
                if set(h)!={"step","owner","anchor","raw"} or not prev<h["step"]<=r["step"]:raise ValueError("history")
                prev=h["step"];a,n,x=h["owner"],h["anchor"],h["raw"]
                matches=[q for q in c["requests"] if q["enabled"] and round(q["round"]*.02/dt)==h["step"] and (q["owner"],q["anchor"],q["raw"])==(a,n,x)]
                if len(matches)!=1 or s.owners.get(n)!=a or s.owners.get(x)!="environment" or "raw:"+x not in s.idx:raise ValueError("history ownership")
                s.owners[x]=a;s.roles[a][x]="inert";s.edges[a]=sorted(s.edges[a]+[sorted([n,x])]);s.states[a]["nodes"][x]=dict(fuel=0,integrity=0,precursor=0,waste=0)
                s.idx.pop("raw:"+x)
            if r["topology"]!=s.topology():raise ValueError("topology")
            keys=[g["key"] for g in r["recipe"]]
            if len(set(keys))!=len(keys) or set(keys)!=set(s.idx):raise ValueError("recipe groups")
            allnodes=[]
            for g in r["recipe"]:
                k=g["key"];ids=[n for n,_ in g["members"]];allnodes.extend(ids)
                expected=sorted(n for n,o in s.owners.items() if o==k) if k in s.states else [k.removeprefix("raw:")]
                if sorted(ids)!=expected or len(g["velocity"])!=3 or not all(math.isfinite(x) for x in g["velocity"]):raise ValueError("recipe members")
                if any(len(q)!=2 or not all(math.isfinite(x) for x in q) for _,q in g["members"]):raise ValueError("recipe positions")
            if sorted(allnodes)!=sorted(s.owners):raise ValueError("node identity")
            st=r["states"];stock=r["stock"];nonneg=lambda x:type(x)==int and x>=0
            if set(st)!=set(s.states) or set(stock)!={"x","z","d"} or not all(nonneg(x) for x in stock.values()) or stock["x"]+stock["z"]!=c["donor"]["x"] or stock["d"]!=stock["x"]:raise ValueError("stock")
            for a,st1 in st.items():
                if set(st1)!={"nodes","E","Q"} or not all(nonneg(st1[k]) for k in ("E","Q")) or set(st1["nodes"])!=set(s.states[a]["nodes"]):raise ValueError("ledger")
                for n,inv in st1["nodes"].items():
                    old=s.states[a]["nodes"][n]
                    if set(inv)!=set(old) or not all(nonneg(x) for x in inv.values()) or inv["fuel"]>1 or inv["integrity"]>2 or sum(inv[k] for k in ("integrity","precursor","waste"))!=sum(old[k] for k in ("integrity","precursor","waste")) or (s.roles[a][n]=="inert" and any(inv.values())):raise ValueError("node ledger")
            s.recipe=copy.deepcopy(r["recipe"]);s.recipe_t=r["recipe_t"];s._install(s.recipe,s.recipe_t)
            s.states=copy.deepcopy(st);s.stock=copy.deepcopy(stock);s.step=r["step"];s.history=copy.deepcopy(r["history"]);s.loss=r["loss"]
            if s.units()!=5*c["donor"]["x"]+sum(o["E"] for o in c["organisms"]):raise ValueError("energy ledger")
            raw=base64.b64decode(r["vector"],validate=True);size=mj.mj_stateSize(s.m,MASK)
            if p["size"]!=size or len(raw)!=8*size:raise ValueError("vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64)
            if not np.isfinite(arr).all():raise ValueError("vector finite")
            mj.mj_setState(s.m,s.d,arr,MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,MASK)
            if enc(vector(s.m,s.d))!=r["vector"] or s.record()!=r:raise ValueError("native/readback")
            return s
        except (KeyError,TypeError,ValueError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
