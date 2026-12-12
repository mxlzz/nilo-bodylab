"""B5-D: bounded active shared scene, no action selection. Frozen predecessors unchanged."""
import base64,copy,itertools,math
from pathlib import Path
from body import need,fields,vec,count,canon,sha,numeric
from diverse import identifier
from population import Population,project as fixed_project,sources as fixed_sources,legacy,np,mj,v
from persistent import seal
NS="bodylab.reference.dynamic_population/1"

def project(c,wear):
    fields(c,"schema dt instances donors priority development")
    need(wear is False,"wear outside dynamic composition domain")
    need(1<=len(c["instances"])<=4 and 1<=len(c["donors"])<=2,"active population size")
    base={k:copy.deepcopy(x) for k,x in c.items() if k!="development"}
    t=fixed_project(base,wear)
    need(all(all(n["p"][1]==0 for n in b["template"]["nodes"]) for b in c["instances"]),"axial domain")
    edges={b["owner"]:sorted(sorted([b["owner"]+u,b["owner"]+w]) for u,w in b["template"]["edges"]) for b in c["instances"]}
    dev=c["development"];need(type(dev)==list and len(dev)<=2,"development list")
    raws={};byowner={}
    for r in sorted(dev,key=lambda r:r["id"]):
        fields(r,"id owner anchor position_m velocity enabled")
        k,a,n=r["id"],r["owner"],r["anchor"]
        need(identifier(k) and k!="environment" and k not in t["owners"] and k not in t["states"],"raw identity/namespace")
        need(a in t["states"] and a not in byowner and n in t["roles"][a],"raw owner/anchor")
        need(type(r["enabled"])==bool,"development flag")
        vec(r["position_m"],2);vec(r["velocity"],3)
        p=t["positions"][n];sign=t["signs"][a]
        need(sign*p[0]==min(sign*t["positions"][j][0] for j in t["roles"][a]),"rear anchor")
        need(r["velocity"]==[.1,0,0] and any(r["position_m"]==[p[0]-sign*gap,p[1]] for gap in (.5,1.5)),"raw geometry")
        raws[k]=copy.deepcopy(r);byowner[a]=k
        t["owners"][k]="environment";t["positions"][k]=copy.deepcopy(r["position_m"])
    need(all(math.dist(x,y)>=.5-1e-12 for x,y in itertools.combinations(t["positions"].values(),2)),"initial overlap")
    # B4 ordering preserved in overlap: owner groups, raw groups, donor groups.
    t["recipe"]=[g for g in t["recipe"] if g["key"] in t["states"]]+[dict(key="raw:"+k,members=[[k,r["position_m"]]],velocity=r["velocity"]) for k,r in raws.items()]+[g for g in t["recipe"] if g["key"] in t["stocks"]]
    t.update(edges=edges,raws=raws,byowner=byowner)
    return t

def units(states,stocks):
    return 4*(sum(n["fuel"] for s in states.values() for n in s["nodes"].values())+sum(x["x"] for x in stocks.values()))+sum(x["d"] for x in stocks.values())+sum(s["E"]+s["Q"] for s in states.values())

class DynamicPopulation(Population):
    def _init(self,config,wear,instrument):
        self._config=copy.deepcopy(config);self._wear=wear;self._instrument=instrument;self._initial=project(config,wear)
        t=copy.deepcopy(self._initial)
        self.states=t["states"];self.stocks=t["stocks"];self.roles=t["roles"];self.links=t["links"];self.edges=t["edges"];self.owners=t["owners"];self.signs=t["signs"];self.recipe=t["recipe"]
        self.cursor=0;self.dt=config["dt"];self.recipe_t=0.;self.loss=0.;self.history=[];self.actions=[]
        self.paid={a:0 for a in self.states};self.heat={a:0. for a in self.states};self.action_status={a:None for a in self.states}
        self._install(self.recipe,0.)
    @property
    def step(self):return self.cursor
    def _build(self,recipe,t):
        return legacy.Scene._build(self,recipe,t)
    def _install(self,recipe,t):
        self.m,self.d=self._build(recipe,t);self._index()
    def _index(self):
        self.idx={g["key"]:i for i,g in enumerate(self.recipe)}
        self.gid={k:mj.mj_name2id(self.m,mj.mjtObj.mjOBJ_GEOM,k) for k in self.owners}
        need(all(i>=0 for i in self.gid.values()),"native geometry identity")
        self.donors=sorted(self.stocks);self.donor_gids=[self.gid[k] for k in self.donors];self.geom_owners={i:self.owners[k] for k,i in self.gid.items()}
    def snap(self):return v.ref.snap(self.m,self.d)
    def topology(self):return dict(owners=self.owners,roles=self.roles,links=self.links,edges=self.edges)
    def record(self):
        return copy.deepcopy(dict(step=self.cursor,recipe=self.recipe,recipe_t=self.recipe_t,topology=self.topology(),states=self.states,stocks=self.stocks,loss=self.loss,history=self.history,physical=self.snap(),vector=legacy.enc(legacy.vector(self.m,self.d))))
    def _donor(self,a):
        p=a+"P";pos=self.d.geom_xpos[self.gid[p]]
        ds=np.linalg.norm(self.d.geom_xpos[self.donor_gids]-pos,axis=1);eligible=[]
        for i in np.flatnonzero(np.abs(ds-.5)<=1e-8):
            k=self.donors[int(i)];g=v.gap(self.m,self.d,p,k)
            if abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and math.dist(self._point_velocity(a,p),self._point_velocity(k,k))<=1e-8:eligible.append(k)
        return eligible[0] if len(eligible)==1 else None
    def receipt(self,owner):
        need(owner in self.states,"receipt owner");return self.action_status[owner]
    def _ledger(self):
        return {a:dict(paid=self.paid[a],actuator_heat_J=self.heat[a],external_work_J=0.,external_impulse_Ns=0.) for a in self.states}
    def _grow(self,r):
        req=dict(enabled=r["enabled"],owner=r["owner"],anchor=r["anchor"],raw=r["id"]);a,n,k=req["owner"],req["anchor"],req["raw"]
        if math.dist(self._point_velocity(a,n),self._point_velocity("raw:"+k,k))>1e-8:
            return dict(request=req,accepted=False,reason="relative-speed")
        ev=legacy.Scene.grow(self,req)
        if ev["accepted"]:self._index()
        # Keep full pre/post witness outside runtime state; only the instrumentation receives it.
        return ev
    def advance(self,commands=None):
        commands={} if commands is None else commands
        need(type(commands)==dict and all(a in self.states and type(x)==int and x in (0,1) for a,x in commands.items()),"command owner/value")
        pos=[a for a,x in commands.items() if x==1];need(len(pos)<=1,"multiple positive commands")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"unsettled force")
        a=pos[0] if pos else None;reason=None;event=None;ph=None;growth=[]
        if a is not None:
            k=self._donor(a);r=self._initial["byowner"].get(a);sign=self.signs[a];p=a+"P";reserve=self.states[a]["E"]
            if r is not None and self.owners[r]=="environment":reason="raw"
            elif self.paid[a]:reason="limit"
            elif reserve<1:reason="reserve"
            elif k is None or math.dist((self.d.geom_xpos[self.gid[k],:2]-self.d.geom_xpos[self.gid[p],:2]).tolist(),[.5*sign,0.])>1e-8:reason="contact"
            elif any(self._donor(b)==k for b in self.states if b!=a):reason="shared-contact"
            elif np.any(np.abs(self.d.qfrc_constraint)>1e-8):reason="constraint"
            else:reason="accepted"
            if reason=="accepted":
                pre=self.snap();i,j=self.idx[a],self.idx[k];force=np.zeros_like(self.d.qfrc_applied)
                force[3*i]=-.1*sign/self.dt;force[3*j]=.1*sign/self.dt;self.states[a]["E"]-=1
                self.d.qfrc_applied[:]=force
                try:mj.mj_step(self.m,self.d)
                finally:self.d.qfrc_applied[:]=0.;mj.mj_forward(self.m,self.d)
                post=self.snap()
                work=sum(float(force[3*h])*self.dt*(pre["bodies"][h]["V"][0]+post["bodies"][h]["V"][0])/2 for h in (i,j))
                need(abs(post["K"]-pre["K"]-work)<=1e-9 and 0<=work<=.025,"actuator energy")
                self.paid[a]+=1;self.heat[a]+=.025-work
                self.actions.append(dict(step=self.cursor+1,owner=a,donor=k,work_J=work))
                event=dict(owner=a,reason=reason,donor=k,work_J=work,force_N=force.tolist(),reserve_pre=reserve,reserve_post=self.states[a]["E"],pre=pre,post=post)
            else:event=dict(owner=a,reason=reason)
        if reason!="accepted":mj.mj_step(self.m,self.d);mj.mj_forward(self.m,self.d)
        self.cursor+=1
        self.action_status={b:reason if b==a else None for b in self.states}
        if self.cursor%round(.02/self.dt)==0:
            before=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks)) if self._instrument is not None else None
            events=self._react()
            if self._instrument is not None:ph=dict(pre=before,events=events,post=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks)))
            for b in self._config["priority"]:
                k=self._initial["byowner"].get(b)
                if k is not None and self.owners[k]=="environment" and self._initial["raws"][k]["enabled"]:
                    e=self._grow(self._initial["raws"][k])
                    if self._instrument is not None:growth.append(e)
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"unsettled post-step")
        if self._instrument is not None:self._instrument(dict(record=self.record(),public=self.observe_all(),receipts=copy.deepcopy(self.action_status),physiology=ph,growth=growth,action=event,ledger=self._ledger()))
        return self.cursor
    def _metadata(self):
        m=super()._metadata();m.update(schema=NS,sources=fixed_sources()|{"dynamic_population.py":sha(Path(__file__).read_bytes())});return m
    def _history_topology(self):
        t=self._initial;owners=copy.deepcopy(t["owners"]);roles=copy.deepcopy(t["roles"]);edges=copy.deepcopy(t["edges"])
        seen=set();prev=(0,-1);order={a:i for i,a in enumerate(self._config["priority"])}
        need(type(self.history)==list and len(self.history)<=len(t["raws"]),"growth history")
        for h in self.history:
            fields(h,"step owner anchor raw");a,k,n=h["owner"],h["raw"],h["anchor"];step=h["step"]
            need(k in t["raws"] and k not in seen,"growth ownership/history")
            r=t["raws"][k]
            need(r["enabled"] and (a,n)==(r["owner"],r["anchor"]),"growth identity")
            need(type(step)==int and 0<step<=self.cursor and step%round(.02/self.dt)==0 and (step,order[a])>prev,"growth order")
            need(abs(math.dist(t["positions"][n],t["positions"][k])-.5)<=1e-12,"growth initial gap")
            seen.add(k);prev=(step,order[a]);owners[k]=a;roles[a][k]="inert";edges[a]=sorted(edges[a]+[sorted([n,k])])
        return dict(owners=owners,roles=roles,edges=edges,links=t["links"])
    def _recipe_check(self,top):
        t=self._initial;seen={h["raw"] for h in self.history}
        expected=[(g["key"],sorted([n for n,_ in g["members"]]+[h["raw"] for h in self.history if h["owner"]==g["key"]])) for g in t["recipe"] if g["key"] not in {"raw:"+k for k in seen}]
        need(type(self.recipe)==list and len(self.recipe)==len(expected),"recipe groups")
        need(numeric(self.recipe_t) and abs(self.recipe_t-(self.history[-1]["step"]*self.dt if self.history else 0.))<=1e-10,"recipe time")
        if not self.history:need(canon(self.recipe)==canon(t["recipe"]),"initial recipe")
        for g,(k,ids) in zip(self.recipe,expected):
            fields(g,"key members velocity");need(g["key"]==k and [n for n,_ in g["members"]]==ids,"recipe identities");vec(g["velocity"],3)
            need(abs(g["velocity"][1])<=1e-9 and abs(g["velocity"][2])<=1e-9,"axial recipe velocity")
            for n,p in g["members"]:vec(p,2);need(abs(p[1]-t["positions"][n][1])<=1e-8,"recipe y")
            for (a,p),(b,q) in itertools.combinations(g["members"],2):
                need(abs((p[0]-q[0])-(t["positions"][a][0]-t["positions"][b][0]))<=1e-8,"recipe rigid shape")
    def _validate(self):
        t=self._initial;count(self.cursor);top=self._history_topology()
        need(canon(top)==canon(self.topology()),"topology");self._recipe_check(top)
        need(set(self.states)==set(t["states"])==set(self.paid)==set(self.heat)==set(self.action_status) and set(self.stocks)==set(t["stocks"]),"ledger identities")
        for k,s in self.stocks.items():
            fields(s,"x z d");[count(x) for x in s.values()]
            need(s["x"]==s["d"] and s["x"]+s["z"]==t["stocks"][k]["x"],"stock inventory")
        for a,s in self.states.items():
            fields(s,"nodes E Q");count(s["E"]);count(s["Q"]);need(set(s["nodes"])==set(top["roles"][a]),"node identity")
            for n,x in s["nodes"].items():
                fields(x,"fuel integrity precursor waste");[count(y) for y in x.values()]
                old=t["states"][a]["nodes"].get(n,dict(fuel=0,integrity=0,precursor=0,waste=0))
                need(x["fuel"]<=1 and all(x[k]==old[k] for k in ("integrity","precursor","waste")) and (top["roles"][a][n]!="inert" or x["fuel"]==0),"node inventory")
        seen=set();prev=0
        need(type(self.actions)==list,"action history")
        for e in self.actions:
            fields(e,"step owner donor work_J");a,k,j,w=e["owner"],e["donor"],e["step"],e["work_J"]
            need(a in self.states and a not in seen and k in self.stocks and type(j)==int and prev<j<=self.cursor,"action identity/order")
            need(numeric(w) and 0<=w<=.025 and abs(self.heat[a]-(.025-w))<=1e-9,"actuator heat")
            r=t["byowner"].get(a);need(r is None or any(h["raw"]==r and h["step"]<j for h in self.history),"action before growth")
            seen.add(a);prev=j
        for a in self.states:
            need(type(self.paid[a])==int and self.paid[a]==int(a in seen) and numeric(self.heat[a]) and (a in seen or self.heat[a]==0.),"paid ledger")
            need(self.action_status[a] in (None,"raw","limit","reserve","contact","shared-contact","constraint","accepted"),"receipt")
            need(self.action_status[a]!="accepted" or any(e["owner"]==a and e["step"]==self.cursor for e in self.actions),"receipt history")
        need(units(self.states,self.stocks)+sum(self.paid.values())==units(t["states"],t["stocks"]),"chemical energy")
        z=self.snap();need(abs(z["t"]-self.cursor*self.dt)<=1e-10 and np.isfinite(legacy.vector(self.m,self.d)).all(),"native time/vector")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"settled forces")
        need(set(z["pos"])==set(t["positions"]) and len(z["bodies"])==len(self.recipe),"native mapping")
        M=len(t["positions"]);L0=-.1*sum(p[1] for p in t["positions"].values())
        need(math.dist(z["P"],[.1*M,0])<=1e-9 and abs(z["L"]-L0)<=1e-8,"global momentum")
        need(numeric(self.loss) and abs(self.loss)<=1e-9 and abs(z["K"]+self.loss+sum(self.heat.values())-.005*M-.025*sum(self.paid.values()))<=1e-9,"mechanical/actuator energy")
        for g,b in zip(self.recipe,z["bodies"]):
            ids=[n for n,_ in g["members"]];m=len(ids);pts=np.array([z["pos"][n] for n in ids]);C,I=legacy.inertia(pts)
            need(abs(b["M"]-m)<=1e-12 and abs(b["I"]-I)<=1e-12 and math.dist(b["C"],C)<=1e-8,"mass/inertia")
            need(abs(b["V"][1])<=1e-9 and abs(b["w"])<=1e-9 and abs(b["angle"])<=1e-9,"axial state")
            for n in ids:need(abs(z["pos"][n][1]-t["positions"][n][1])<=1e-8,"axial position")
        return z
    def checkpoint(self):
        z=self._validate();return seal(dict(self._metadata(),cursor=self.cursor,topology=self.topology(),recipe=self.recipe,recipe_t=self.recipe_t,history=self.history,actions=self.actions,loss=self.loss,states=self.states,stocks=self.stocks,paid=self.paid,heat=self.heat,receipt=self.action_status,physical=z,vector=legacy.enc(legacy.vector(self.m,self.d))))
    @classmethod
    def restore(cls,config,obj,cursor,wear=False,instrument=None):
        try:
            fields(obj,"payload sha256");p=obj["payload"];need(obj["sha256"]==sha(canon(p)),"digest");count(cursor)
            need(type(p["cursor"])==int and p["cursor"]==cursor,"cursor")
            s=cls(config,wear,instrument);meta=s._metadata()
            need(set(p)==set(meta)|{"cursor","topology","recipe","recipe_t","history","actions","loss","states","stocks","paid","heat","receipt","physical","vector"} and all(canon(p[k])==canon(x) for k,x in meta.items() if k!="size"),"binding")
            s.cursor=cursor;s.history=copy.deepcopy(p["history"]);top=s._history_topology();need(canon(top)==canon(p["topology"]),"topology")
            s.owners=top["owners"];s.roles=top["roles"];s.edges=top["edges"];s.links=copy.deepcopy(top["links"])
            s.recipe=copy.deepcopy(p["recipe"]);s.recipe_t=p["recipe_t"];s._recipe_check(top);s._install(s.recipe,s.recipe_t)
            for key in ("states","stocks","actions","loss","paid","heat"):setattr(s,key,copy.deepcopy(p[key]))
            s.action_status=copy.deepcopy(p["receipt"]);raw=base64.b64decode(p["vector"],validate=True);size=mj.mj_stateSize(s.m,legacy.MASK)
            need(p["size"]==size and len(raw)==8*size,"vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64);need(np.isfinite(arr).all(),"vector finite")
            mj.mj_setState(s.m,s.d,arr,legacy.MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,legacy.MASK)
            need(canon(s.checkpoint())==canon(obj),"exact readback");return s
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
