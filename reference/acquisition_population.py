"""Bounded signed local port interaction; unchanged GeneralPopulation predecessor."""
import copy,itertools,math
from pathlib import Path
from general_population import GeneralPopulation
from body import need,fields,count,numeric,canon,sha
from dynamic_population import legacy,np,mj,v,units

class AcquisitionPopulation(GeneralPopulation):
    def _init(self,config,wear,instrument):
        super()._init(config,wear,instrument)
        need(len(self.states)==len(self.stocks)==1 and not self._initial["raws"],"acquisition domain")
        a=next(iter(self.states));b=config["instances"][0];t=b["template"]
        ns=sorted(t["nodes"],key=lambda n:-n["p"][0])
        roles=[n["role"] for n in ns]
        need(roles in (["port","converter"],["port","relay","converter"]) and all(n["p"]==[-.5*i,0] for i,n in enumerate(ns)),"acquisition graph")
        need({tuple(e) for e in t["links"]}=={(u["id"],v["id"]) for u,v in zip(ns,ns[1:])},"acquisition transport")
    def _metadata(self):
        m=super()._metadata();m["schema"]="bodylab.reference.acquisition/1";m["sources"]["acquisition_population.py"]=sha(Path(__file__).read_bytes());return m
    def _range(self,a):
        k=next(iter(self.stocks));p=a+"P";delta=self.d.geom_xpos[self.gid[k],:2]-self.d.geom_xpos[self.gid[p],:2]
        gaps=v.gap(self.m,self.d,p,k)
        return bool(abs(delta[1])<=1e-8 and self.signs[a]*delta[0]>=0 and all(-1e-12<=x<=.002 for x in gaps.values()))
    def _observation(self,a,touching):
        return dict(super()._observation(a,touching),capture=bool(self._range(a) and max(map(abs,self.d.qfrc_constraint),default=0)<=1e-8))
    def advance(self,commands=None,environment=None):
        commands={} if commands is None else commands;environment={} if environment is None else environment
        need(self.cursor<round(.40/self.dt),"horizon")
        need(type(commands)==dict and all(a in self.states and numeric(x) and abs(x)<=.2 for a,x in commands.items()),"command")
        pos=[a for a,x in commands.items() if x!=0]
        need(type(environment)==dict and not environment,"environment forbidden")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"unsettled force")
        pre=self.snap();cw=self.contact_witness();force=np.zeros_like(self.d.qfrc_applied)
        a=pos[0] if pos else None;k=None;reason=None;event=None;predicted=0.
        active=max(map(abs,cw["constraint"]),default=0)>1e-8
        j=0.
        if a is not None:
            j=commands[a];k=next(iter(self.stocks));sign=self.signs[a];reserve=self.states[a]["E"]
            if reserve<1:reason="reserve"
            elif not self._range(a):reason="range"
            elif active:reason="constraint"
            else:
                i,l=self.idx[a],self.idx[k]
                predicted=j*sign*(pre["bodies"][l]["V"][0]-pre["bodies"][i]["V"][0])+j*j/2*(1+1/pre["bodies"][i]["M"])
                if predicted>.025:reason="work";predicted=0.
                else:
                    reason="accepted";force[3*i]=-j*sign/self.dt;force[3*l]=j*sign/self.dt
                    self.states[a]["E"]-=1
        self.d.qfrc_applied[:]=force
        try:
            mj.mj_step(self.m,self.d);transient=self.d.qfrc_constraint.tolist()
        finally:
            self.d.qfrc_applied[:]=0.;mj.mj_forward(self.m,self.d)
        post=self.snap();after=self.contact_witness()
        work=sum(float(force[3*i])*self.dt*(x["V"][0]+y["V"][0])/2 for i,(x,y) in enumerate(zip(pre["bodies"],post["bodies"])))
        witness=dict(pre=pre,post=post,contact_pre=cw,contact_post=after,step_constraint_N=transient,force_N=force.tolist(),work_J=work)
        if self._instrument is not None:self._instrument(dict(stage="mechanical",step=self.cursor+1,witness=witness))
        need(abs(work-predicted)<=1e-9,"applied work")
        need(max(map(abs,cw["constraint"]+transient+after["constraint"]),default=0)<=1e-8,"unexpected constraint")
        need(all(min(x["gap"].values())>=-1e-12 for ds in after["pairs"].values() for x in ds.values()),"penetration")
        need(abs(post["K"]-pre["K"]-work)<=1e-9,"energy work")
        if reason=="accepted":
            need(work<=.025,"action work");self.paid[a]+=1;self.heat[a]+=.025-work
            self.actions.append(dict(step=self.cursor+1,owner=a,donor=k,impulse_Ns=j,work_J=work))
            event=dict(owner=a,reason=reason,donor=k,impulse_Ns=j,work_J=work,force_N=force.tolist(),reserve_pre=reserve,reserve_post=self.states[a]["E"],pre=pre,post=post)
        elif a is not None:event=dict(owner=a,reason=reason)
        self.cursor+=1;self.action_status={b:reason if b==a else None for b in self.states}
        ph=None;growth=[]
        if self.cursor%round(.02/self.dt)==0:
            before=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks))
            events=self._react()
            ph=dict(pre=before,events=events,post=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks)))
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"settled forces")
        if self._instrument is not None:self._instrument(dict(stage="settled",record=self.record(),public=self.observe_all(),receipts=copy.deepcopy(self.action_status),physiology=ph,growth=growth,action=event,ledger=self._ledger(),environment_ledger=self._environment_ledger(),collision_exchange_J=self.exchange,environment=copy.deepcopy(self.environment),actions=copy.deepcopy(self.actions),boundary_force_N=self.d.qfrc_applied.tolist(),boundary_cartesian_N=self.d.xfrc_applied.tolist()))
        return self.cursor
    def _validate(self):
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
                st=states[a];p=st["nodes"][a+"P"];c=st["nodes"][next(n for n,r in t["roles"][a].items() if r=="converter")];d=local(a)
                if d is not None and stocks[d]["x"] and p["integrity"] and not p["fuel"]:
                    stocks[d]["x"]-=1;stocks[d]["d"]-=1;stocks[d]["z"]+=1;p["fuel"]=1;st["Q"]+=1
                    if self._wear:p["integrity"]-=1;p["waste"]+=1
                nodes=st["nodes"];fuel={n:x["fuel"] for n,x in nodes.items()}
                for u,v in t["links"][a]:
                    if fuel[u] and not fuel[v]:nodes[u]["fuel"]-=1;nodes[v]["fuel"]+=1
                if c["fuel"] and c["integrity"]:
                    c["fuel"]=0;st["E"]+=3;st["Q"]+=1
                    if self._wear:c["integrity"]-=1;c["waste"]+=1
                if st["E"]:st["E"]-=1;st["Q"]+=1
                for n in sorted(st["nodes"]):
                    q=st["nodes"][n]
                    if t["roles"][a].get(n) in ("port","converter") and q["integrity"]<2 and q["precursor"] and st["E"]:
                        q["integrity"]+=1;q["precursor"]-=1;st["E"]-=1;st["Q"]+=1
        need(canon(grown)==canon(self.history) and states==self.states and stocks==self.stocks,"replay growth/physiology")
        need(abs(expected_t-self.recipe_t)<=1e-10 and len(expected_recipe)==len(self.recipe),"replay recipe")
        for a,b in zip(expected_recipe,self.recipe):
            need(a["key"]==b["key"] and math.dist(a["velocity"],b["velocity"])<=1e-9,"recipe velocity")
            for (n,p),(m,q) in zip(a["members"],b["members"]):need(n==m and math.dist(p,q)<=1e-8,"recipe position")
        need(units(self.states,self.stocks)+sum(counts.values())==units(t["states"],t["stocks"]),"chemical units")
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
