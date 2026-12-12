"""B5-E cumulative shared development and finite maintenance, incremental D successor.
No action policy; previous profiles and schemas remain unchanged.
"""
import copy,itertools,math
from pathlib import Path
from body import need,fields,vec,count,canon,sha,numeric
from diverse import identifier
from population import project as fixed_project
from dynamic_population import DynamicPopulation,legacy,np,mj,v,units
NS="bodylab.reference.lifecycle_population/1"

def project(c,wear):
    fields(c,"schema dt instances donors priority development")
    need(type(wear)==bool,"wear flag")
    need(1<=len(c["instances"])<=64 and 1<=len(c["donors"])<=64,"active population size")
    base={k:copy.deepcopy(x) for k,x in c.items() if k!="development"}
    t=fixed_project(base,wear)
    need(all(all(n["p"][1]==0 for n in b["template"]["nodes"]) for b in c["instances"]),"axial domain")
    edges={b["owner"]:sorted(sorted([b["owner"]+u,b["owner"]+w]) for u,w in b["template"]["edges"]) for b in c["instances"]}
    dev=c["development"];need(type(dev)==list and len(dev)<=32,"development list")
    raws={};byowner={}
    for r in dev:
        fields(r,"id owner anchor position_m velocity enabled")
        k,a,n=r["id"],r["owner"],r["anchor"]
        need(identifier(k) and k!="environment" and k not in t["owners"] and k not in t["states"],"raw identity/namespace")
        need(a in t["states"],"raw owner")
        chain=byowner.setdefault(a,[]);need(len(chain)<2,"raw chain count")
        need((not chain and n in t["roles"][a]) or (chain and n==chain[-1]),"raw owner/anchor/order")
        need(type(r["enabled"])==bool,"development flag")
        vec(r["position_m"],2);vec(r["velocity"],3)
        p=t["positions"][n];sign=t["signs"][a]
        if not chain:need(sign*p[0]==min(sign*t["positions"][j][0] for j in t["roles"][a]),"rear anchor")
        else:
            first=raws[chain[0]];anchor=t["positions"][first["anchor"]]
            need(first["enabled"]==r["enabled"] and first["position_m"]==[anchor[0]-.5*sign,anchor[1]],"chain continuity/flags")
        gaps=(.5,) if chain else (.5,1.5)
        need(r["velocity"]==[.1,0,0] and any(r["position_m"]==[p[0]-sign*gap,p[1]] for gap in gaps),"raw geometry")
        raws[k]=copy.deepcopy(r);chain.append(k)
        t["owners"][k]="environment";t["positions"][k]=copy.deepcopy(r["position_m"])
    need(all(math.dist(x,y)>=.5-1e-12 for x,y in itertools.combinations(t["positions"].values(),2)),"initial overlap")
    # B4 ordering preserved in overlap: owner groups, raw groups, donor groups.
    t["recipe"]=[g for g in t["recipe"] if g["key"] in t["states"]]+[dict(key="raw:"+k,members=[[k,r["position_m"]]],velocity=r["velocity"]) for k,r in sorted(raws.items())]+[g for g in t["recipe"] if g["key"] in t["stocks"]]
    t.update(edges=edges,raws=raws,byowner=byowner)
    return t


class LifecyclePopulation(DynamicPopulation):
    def _init(self,config,wear,instrument):
        self._config=copy.deepcopy(config);self._wear=wear;self._instrument=instrument;self._initial=project(config,wear)
        t=copy.deepcopy(self._initial)
        self.states=t["states"];self.stocks=t["stocks"];self.roles=t["roles"];self.links=t["links"];self.edges=t["edges"];self.owners=t["owners"];self.signs=t["signs"];self.recipe=t["recipe"]
        self.cursor=0;self.dt=config["dt"];self.recipe_t=0.;self.loss=0.;self.history=[];self.actions=[]
        self.paid={a:0 for a in self.states};self.heat={a:0. for a in self.states};self.action_status={a:None for a in self.states}
        self._install(self.recipe,0.)
    def _metadata(self):
        m=super()._metadata()
        m["schema"]=NS;m["sources"]["lifecycle_population.py"]=sha(Path(__file__).read_bytes());return m
    def advance(self,commands=None):
        commands={} if commands is None else commands
        need(type(commands)==dict and all(a in self.states and type(x)==int and x in (0,1) for a,x in commands.items()),"command owner/value")
        pos=[a for a,x in commands.items() if x==1];need(len(pos)<=1,"multiple positive commands")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"unsettled force")
        a=pos[0] if pos else None;reason=None;event=None;ph=None;growth=[]
        if a is not None:
            k=self._donor(a);chain=self._initial["byowner"].get(a,[]);sign=self.signs[a];p=a+"P";reserve=self.states[a]["E"]
            if any(self.owners[r]=="environment" for r in chain):reason="raw"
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
                k=next((x for x in self._initial["byowner"].get(b,[]) if self.owners[x]=="environment"),None)
                if k is not None and self._initial["raws"][k]["enabled"]:
                    e=self._grow(self._initial["raws"][k])
                    if self._instrument is not None:growth.append(e)
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"unsettled post-step")
        if self._instrument is not None:self._instrument(dict(record=self.record(),public=self.observe_all(),receipts=copy.deepcopy(self.action_status),physiology=ph,growth=growth,action=event,ledger=self._ledger()))
        return self.cursor
    def _history_topology(self):
        t=self._initial;owners=copy.deepcopy(t["owners"]);roles=copy.deepcopy(t["roles"]);edges=copy.deepcopy(t["edges"])
        seen=set();prev=(0,-1);last={};order={a:i for i,a in enumerate(self._config["priority"])}
        need(type(self.history)==list and len(self.history)<=len(t["raws"]),"growth history")
        for h in self.history:
            fields(h,"step owner anchor raw");a,k,n=h["owner"],h["raw"],h["anchor"];step=h["step"]
            need(k in t["raws"] and k not in seen,"growth ownership/history")
            r=t["raws"][k]
            need(r["enabled"] and (a,n)==(r["owner"],r["anchor"]),"growth identity")
            need(type(step)==int and 0<step<=self.cursor and step%round(.02/self.dt)==0 and (step,order[a])>prev,"growth order")
            need(abs(math.dist(t["positions"][n],t["positions"][k])-.5)<=1e-12,"growth initial gap")
            need(owners.get(n)==a and step>last.get(a,0),"chain predecessor and distinct growth round")
            seen.add(k);prev=(step,order[a]);last[a]=step;owners[k]=a;roles[a][k]="inert";edges[a]=sorted(edges[a]+[sorted([n,k])])
        return dict(owners=owners,roles=roles,edges=edges,links=t["links"])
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
                need(x["fuel"]<=1 and x["integrity"]<=2 and sum(x[k] for k in ("integrity","precursor","waste"))==sum(old[k] for k in ("integrity","precursor","waste")) and (top["roles"][a][n]!="inert" or x["fuel"]==0),"node inventory")
                if not self._wear:need(all(x[k]==old[k] for k in ("integrity","precursor","waste")),"neutral wear")
        seen=set();prev=0
        need(type(self.actions)==list,"action history")
        for e in self.actions:
            fields(e,"step owner donor work_J");a,k,j,w=e["owner"],e["donor"],e["step"],e["work_J"]
            need(a in self.states and a not in seen and k in self.stocks and type(j)==int and prev<j<=self.cursor,"action identity/order")
            need(numeric(w) and 0<=w<=.025 and abs(self.heat[a]-(.025-w))<=1e-9,"actuator heat")
            chain=t["byowner"].get(a,[]);need(all(any(h["raw"]==r and h["step"]<j for h in self.history) for r in chain),"action before growth")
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
