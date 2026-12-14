"""B5-V additive material-renewal profile. Inherits unchanged native acquisition advance."""
import copy,itertools,math
from pathlib import Path
from acquisition_population import AcquisitionPopulation
from body import need,fields,count,numeric,canon,sha
from dynamic_population import legacy,np,mj,v

class ViabilityPopulation(AcquisitionPopulation):
    def _init(self,config,wear,instrument):
        fields(config,"base fuel_yield substrate_stock")
        need(type(config["fuel_yield"])==int and config["fuel_yield"] in (3,4,5,6),"fuel yield")
        need(type(config["substrate_stock"])==int and config["substrate_stock"]>=0,"substrate stock")
        need(wear is True,"renewal wear")
        self._wrapper=copy.deepcopy(config);self.Y=config["fuel_yield"]
        super()._init(config["base"],wear,instrument)
        for states,stocks in ((self._initial["states"],self._initial["stocks"]),(self.states,self.stocks)):
            for st in states.values():
                for n in st["nodes"].values():n["packet"]=0
            for stock in stocks.values():stock["substrate"]=config["substrate_stock"]

    def _metadata(self):
        m=super()._metadata()
        m["schema"]="bodylab.reference.viability/1";m["config"]=self._wrapper
        m["sources"]["viability_population.py"]=sha(Path(__file__).read_bytes())
        return m

    def _units(self,states,stocks):
        return sum(st["E"]+st["Q"]+(self.Y+1)*sum(n["fuel"] for n in st["nodes"].values()) for st in states.values())+sum((self.Y+1)*s["x"]+s["d"] for s in stocks.values())

    def _material(self,states,stocks):
        return sum(s["substrate"] for s in stocks.values())+sum(n["integrity"]+n["precursor"]+n["waste"]+n["packet"] for st in states.values() for n in st["nodes"].values())

    def _observation(self,a,touching):
        return dict(super()._observation(a,touching),maintenance={k:dict(integrity=n["integrity"],precursor=n["precursor"]) for k,n in self.states[a]["nodes"].items()})

    def _renew(self,states,stocks,a,d,links):
        st=states[a];nodes=st["nodes"];p=nodes[a+"P"];cid=next(n for n,r in self.roles[a].items() if r=="converter");c=nodes[cid]
        take=bool(d is not None and stocks[d]["x"] and stocks[d]["d"] and p["integrity"] and not p["fuel"])
        imported=0
        if take:
            x=stocks[d];x["x"]-=1;x["d"]-=1;x["z"]+=1;p["fuel"]=1;st["Q"]+=1
            if x["substrate"]:x["substrate"]-=1;p["precursor"]+=1;imported+=1
            if x["substrate"]:x["substrate"]-=1;p["packet"]=1;imported+=1
            p["integrity"]-=1;p["waste"]+=1
        fuel={n:x["fuel"] for n,x in nodes.items()}
        transfer=[[u,w] for u,w in links if fuel[u] and not fuel[w]]
        for u,w in transfer:
            left,right=nodes[u],nodes[w];left["fuel"]-=1;right["fuel"]+=1
            right["packet"]=left["packet"];left["packet"]=0
            if w==cid:right["precursor"]+=right["packet"];right["packet"]=0
        convert=bool(c["fuel"] and c["integrity"])
        if convert:
            c["fuel"]=0;st["E"]+=self.Y;st["Q"]+=1;c["integrity"]-=1;c["waste"]+=1
        basal=st["E"]>0
        if basal:st["E"]-=1;st["Q"]+=1
        repairs=[]
        for n in sorted(nodes):
            x=nodes[n]
            if self.roles[a][n] not in ("port","converter") or x["integrity"]>=2:continue
            ok=bool(x["precursor"] and st["E"]);repairs.append([n,ok])
            if ok:x["precursor"]-=1;x["integrity"]+=1;st["E"]-=1;st["Q"]+=1
        return dict(intake=[[a+"P",take]],accepted=transfer,converts=[[cid,convert]],basal=basal,repairs=repairs,substrate_import=imported)

    def _react(self):
        events=[]
        before=self._material(self.states,self.stocks)
        energy=self._units(self.states,self.stocks)
        for a in self._config["priority"]:
            d=self._donor(a);obs=dict(touch={a+"P":d is not None},reserve_J=.025*self.states[a]["E"])
            geo=dict(links=[dict(edge=[p,q],**v.gap(self.m,self.d,p,q)) for p,q in self.links[a]])
            links=[g["edge"] for g in geo["links"] if abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8]
            ev=self._renew(self.states,self.stocks,a,d,links)
            events.append(dict(owner=a,donor=d,obs=obs,geometry=geo,**ev))
        need(before==self._material(self.states,self.stocks),"substrate inventory")
        need(energy==self._units(self.states,self.stocks),"chemical units")
        return events

    def _validate(self):
        for st in self.states.values():
            fields(st,"nodes E Q");count(st["E"]);count(st["Q"])
            for n in st["nodes"].values():
                fields(n,"fuel integrity precursor waste packet")
                for x in n.values():count(x)
                need(n["packet"]<=n["fuel"]<=1 and n["integrity"]<=2,"packet occupancy")
        for s in self.stocks.values():
            fields(s,"x z d substrate")
            need(type(s["substrate"])==int and s["substrate"]>=0,"substrate stock")
            for x in s.values():count(x)
        t=self._initial;count(self.cursor);need(self.cursor<=round(.40/self.dt),"horizon")
        top=self._history_topology();need(canon(top)==canon(self.topology()),"topology");self._recipe_check(top)
        need(set(self.paid)==set(self.heat)==set(self.action_status)==set(t["states"]),"ledger identities")
        need(type(self.actions)==list and type(self.environment)==list and len(self.environment)<=8,"history types")
        need(not self.environment and not self.collisions and self.exchange==0,"closed pair history")
        contacts={};last=0
        for e in self.collisions:
            fields(e,"step forces exchange_J");k=e["step"];need(type(k)==int and last<k<=self.cursor and numeric(e["exchange_J"]),"collision order");last=k;contacts[k]=e
        exchange=0.
        events={};counts={a:0 for a in t["states"]};heat={a:0. for a in counts}
        for history,kind in ((self.actions,"action"),(self.environment,"environment")):
            last=0
            for e in history:
                fields(e,"step owner donor impulse_Ns work_J" if kind=="action" else "step donor impulse_Ns work_J")
                k=e["step"];need(type(k)==int and last<k<=self.cursor and k not in events and e["donor"] in t["stocks"] and numeric(e["work_J"]),"history order/identity")
                last=k;events[k]=(kind,e)
                if kind=="action":
                    a=e["owner"];need(a in counts and numeric(e["impulse_Ns"]) and 0<abs(e["impulse_Ns"])<=.2 and e["work_J"]<=.025,"action history")
                    counts[a]+=1;heat[a]+=.025-e["work_J"]
                else:need(numeric(e["impulse_Ns"]) and 0<abs(e["impulse_Ns"])<=.3,"pulse history")
        for d in t["stocks"]:
            es=[e for e in self.environment if e["donor"]==d]
            need(len(es)<=4 and sum(abs(e["impulse_Ns"]) for e in es)<=.9 and sum(abs(e["work_J"]) for e in es)<=.2,"history cap")
        for a in counts:
            need(type(self.paid[a])==int and self.paid[a]==counts[a] and numeric(self.heat[a]) and abs(self.heat[a]-heat[a])<=1e-9,"paid/heat")
            r=self.action_status[a];need(r in (None,"reserve","range","constraint","work","accepted"),"receipt")
            need((r=="accepted")==any(e["step"]==self.cursor and e["owner"]==a for e in self.actions),"receipt history")
        # Deterministic analytic reconstruction from accepted histories, independent of native stepping.
        states=copy.deepcopy(t["states"]);stocks=copy.deepcopy(t["stocks"]);pts=copy.deepcopy(t["positions"])
        groups={g["key"]:[n for n,_ in g["members"]] for g in t["recipe"]};vel={k:.1 for k in groups}
        grown=[];expected_recipe=copy.deepcopy(t["recipe"]);expected_t=0.
        def eligible(a,d):return abs(math.dist(pts[a+"P"],pts[d])-.5)<=1e-8 and abs(vel[a]-vel[d])<=1e-8
        def local(a):
            q=[d for d in stocks if eligible(a,d)];return q[0] if len(q)==1 else None
        for k in range(1,self.cursor+1):
            if k in events:
                kind,e=events[k];d=e["donor"];old_d=vel[d]
                if kind=="action":
                    a=e["owner"];s=t["signs"][a];old_a=vel[a];M=len(groups[a])
                    j=e["impulse_Ns"];gap=s*(pts[d][0]-pts[a+"P"][0])-.5
                    need(states[a]["E"]>=1 and -1e-12<=gap<=.002 and abs(pts[d][1]-pts[a+"P"][1])<=1e-8,"replay action admission")
                    need(j*s*(old_d-old_a)+j*j/2*(1+1/M)<=.025,"replay predicted work")
                    states[a]["E"]-=1;vel[a]-=j*s/M;vel[d]+=j*s
                    w=j*s*(old_d+vel[d]-old_a-vel[a])/2
                else:
                    j=e["impulse_Ns"];vel[d]+=j;w=j*(old_d+vel[d])/2
                need(abs(w-e["work_J"])<=1e-9,"replay work")
            for g,ns in groups.items():
                for n in ns:pts[n][0]+=self.dt*vel[g]
            for g,h in itertools.combinations(groups,2):
                need(all(math.dist(pts[n],pts[m])>=.5-1e-12 for n in groups[g] for m in groups[h]),"replay penetration")
            if k%round(.02/self.dt)!=0:continue
            for a in self._config["priority"]:
                d=local(a)
                self._renew(states,stocks,a,d,t["links"][a])
        need(canon(grown)==canon(self.history) and states==self.states and stocks==self.stocks,"replay growth/physiology")
        need(abs(expected_t-self.recipe_t)<=1e-10 and len(expected_recipe)==len(self.recipe),"replay recipe")
        for a,b in zip(expected_recipe,self.recipe):
            need(a["key"]==b["key"] and math.dist(a["velocity"],b["velocity"])<=1e-9,"recipe velocity")
            for (n,p),(m,q) in zip(a["members"],b["members"]):need(n==m and math.dist(p,q)<=1e-8,"recipe position")
        need(self._units(self.states,self.stocks)+sum(counts.values())==self._units(t["states"],t["stocks"]),"chemical units")
        need(self._material(self.states,self.stocks)==self._material(t["states"],t["stocks"]),"substrate inventory")
        need(numeric(self.loss) and abs(self.loss)<=1e-9,"growth loss")
        need(numeric(self.exchange) and abs(self.exchange-exchange)<=1e-8,"collision exchange total")
        z=self.snap();need(abs(z["t"]-self.cursor*self.dt)<=1e-10 and np.isfinite(legacy.vector(self.m,self.d)).all(),"native state/time")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"settled forces")
        need(set(z["pos"])==set(pts) and len(z["bodies"])==len(groups),"native mapping")
        for n,p in pts.items():need(math.dist(z["pos"][n],p)<=1e-8,"replay position")
        for g,b in zip(self.recipe,z["bodies"]):
            key=g["key"];ns=groups[key];C,I=legacy.inertia(np.array([pts[n] for n in ns]))
            need(abs(b["M"]-len(ns))<=1e-12 and abs(b["I"]-I)<=1e-12 and math.dist(b["C"],C)<=1e-8,"mass inertia")
            need(math.dist(b["V"],[vel[key],0])<=1e-9 and abs(b["w"])<=1e-9 and abs(b["angle"])<=1e-9,"velocity")
        M=len(pts);P=.1*M+sum(e["impulse_Ns"] for e in self.environment);L=-.1*sum(p[1] for p in t["positions"].values())-sum(t["positions"][e["donor"]][1]*e["impulse_Ns"] for e in self.environment)
        need(math.dist(z["P"],[P,0])<=1e-9 and abs(z["L"]-L)<=1e-8,"momentum")
        need(abs(z["K"]+self.loss+self.exchange+sum(heat.values())-sum(e["work_J"] for e in self.environment)-.005*M-.025*sum(counts.values()))<=1e-9,"energy")
        return z
