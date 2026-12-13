"""B5-I bounded rear contact transfer. Original composition remains untouched."""
import base64,copy,itertools,math
from pathlib import Path
from body import need,fields,count,numeric,canon,sha
from composition_population import CompositionPopulation,MAX_T
from dynamic_population import legacy,np,mj,v,units
from persistent import seal
class InteractionPopulation(CompositionPopulation):
    def _init(self,config,wear,instrument):
        super()._init(config,wear,instrument)
        need(set(self.states)=={"A","B"} and set(self.stocks)=={"D0","D1"} and set(self._initial["raws"])=={"G"} and wear is True,"bounded impact domain")
        self.collisions=[];self.exchange=0.
    def _metadata(self):
        m=super()._metadata();m["schema"]="bodylab.reference.interaction/1";m["sources"]["interaction_population.py"]=sha(Path(__file__).read_bytes());return m
    def advance(self,commands=None,environment=None):
        commands={} if commands is None else commands;environment={} if environment is None else environment
        need(self.cursor<round(MAX_T/self.dt),"horizon")
        need(type(commands)==dict and all(a in self.states and type(x)==int and x in (0,1) for a,x in commands.items()),"command")
        pos=[a for a,x in commands.items() if x==1];need(len(pos)<=1,"multiple positive")
        need(type(environment)==dict and len(environment)<=1 and all(k in self.stocks and numeric(j) and 0<abs(j)<=.3 for k,j in environment.items()),"environment")
        need(not environment,"impact environment forbidden")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"unsettled force")
        pre=self.snap();cw=self.contact_witness();force=np.zeros_like(self.d.qfrc_applied)
        a=pos[0] if pos else None;k=None;reason=None;event=None;predicted=0.
        active=max(map(abs,cw["constraint"]),default=0)>1e-8
        if environment:
            k,j=next(iter(environment.items()));i=self.idx[k]
            predicted=j*(pre["bodies"][i]["V"][0]+j/2);self._pulse_cap(k,j,predicted)
            force[3*i]=j/self.dt
        elif a is not None:
            k=self._donor(a);sign=self.signs[a];p=a+"P";reserve=self.states[a]["E"]
            if any(self.owners[r]=="environment" for r in self._initial["byowner"].get(a,[])):reason="raw"
            elif reserve<1:reason="reserve"
            elif k is None or math.dist((self.d.geom_xpos[self.gid[k],:2]-self.d.geom_xpos[self.gid[p],:2]).tolist(),[.5*sign,0.])>1e-8:reason="contact"
            elif any(self._donor(b)==k for b in self.states if b!=a):reason="shared-contact"
            elif active:reason="constraint"
            else:
                reason="accepted";i,l=self.idx[a],self.idx[k]
                predicted=.1*sign*(pre["bodies"][l]["V"][0]-pre["bodies"][i]["V"][0])+.005*(1+1/pre["bodies"][i]["M"])
                need(0<=predicted<=.025,"predicted action work")
                force[3*i]=-.1*sign/self.dt;force[3*l]=.1*sign/self.dt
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
        need(all(abs(x)<=1e-9 for i,x in enumerate(transient) if i%3),"axial contact")
        need(abs(sum(transient[::3]))<=1e-8,"internal force")
        if reason=="accepted":need(max(map(abs,transient),default=0)<=1e-8,"simultaneous impact and action")
        exchange=work-(post["K"]-pre["K"])
        impulse_work=0.
        for i,(p,q) in enumerate(zip(pre["bodies"],post["bodies"])):
            j=transient[3*i]*self.dt
            need(abs(q["P"][0]-p["P"][0]-j-force[3*i]*self.dt)<=1e-8,"native impulse")
            impulse_work+=j*(p["V"][0]+q["V"][0])/2
        need(abs(exchange+impulse_work)<=1e-8,"constraint work")
        if any(transient):
            self.collisions.append(dict(step=self.cursor+1,forces=dict(zip(self.idx,transient[::3])),exchange_J=exchange))
        else:need(abs(exchange)<=1e-9,"free work")
        self.exchange+=exchange
        if environment:
            self._pulse_cap(k,j,work);self.environment.append(dict(step=self.cursor+1,donor=k,impulse_Ns=j,work_J=work))
        if reason=="accepted":
            need(0<=work<=.025,"action work");self.paid[a]+=1;self.heat[a]+=.025-work
            self.actions.append(dict(step=self.cursor+1,owner=a,donor=k,work_J=work))
            event=dict(owner=a,reason=reason,donor=k,work_J=work,force_N=force.tolist(),reserve_pre=reserve,reserve_post=self.states[a]["E"],pre=pre,post=post)
        elif a is not None:event=dict(owner=a,reason=reason)
        self.cursor+=1;self.action_status={b:reason if b==a else None for b in self.states}
        ph=None;growth=[]
        if self.cursor%round(.02/self.dt)==0:
            before=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks))
            events=self._react()
            ph=dict(pre=before,events=events,post=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks)))
            for b in self._config["priority"]:
                raw=next((x for x in self._initial["byowner"].get(b,[]) if self.owners[x]=="environment"),None)
                if raw is not None and self._initial["raws"][raw]["enabled"]:
                    e=self._grow(self._initial["raws"][raw]);growth.append(e)
                    if e["accepted"]:need(abs(e["loss"])<=1e-9,"growth projection loss")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"settled forces")
        if self._instrument is not None:self._instrument(dict(stage="settled",record=self.record(),public=self.observe_all(),receipts=copy.deepcopy(self.action_status),physiology=ph,growth=growth,action=event,ledger=self._ledger(),environment_ledger=self._environment_ledger(),collision_exchange_J=self.exchange,environment=copy.deepcopy(self.environment),actions=copy.deepcopy(self.actions),boundary_force_N=self.d.qfrc_applied.tolist(),boundary_cartesian_N=self.d.xfrc_applied.tolist()))
        return self.cursor
    def _validate(self):
        t=self._initial;count(self.cursor);need(self.cursor<=round(MAX_T/self.dt),"horizon")
        top=self._history_topology();need(canon(top)==canon(self.topology()),"topology");self._recipe_check(top)
        need(set(self.paid)==set(self.heat)==set(self.action_status)==set(t["states"]),"ledger identities")
        need(type(self.actions)==list and type(self.environment)==list and len(self.environment)<=8,"history types")
        need(not self.environment,"impact environment")
        contacts={};last=0
        for e in self.collisions:
            fields(e,"step forces exchange_J");k=e["step"];need(type(k)==int and last<k<=self.cursor and numeric(e["exchange_J"]),"collision order");last=k;contacts[k]=e
        exchange=0.
        events={};counts={a:0 for a in t["states"]};heat={a:0. for a in counts}
        for history,kind in ((self.actions,"action"),(self.environment,"environment")):
            last=0
            for e in history:
                fields(e,"step owner donor work_J" if kind=="action" else "step donor impulse_Ns work_J")
                k=e["step"];need(type(k)==int and last<k<=self.cursor and k not in events and e["donor"] in t["stocks"] and numeric(e["work_J"]),"history order/identity")
                last=k;events[k]=(kind,e)
                if kind=="action":
                    a=e["owner"];need(a in counts and 0<=e["work_J"]<=.025,"action history")
                    counts[a]+=1;heat[a]+=.025-e["work_J"]
                else:need(numeric(e["impulse_Ns"]) and 0<abs(e["impulse_Ns"])<=.3,"pulse history")
        for d in t["stocks"]:
            es=[e for e in self.environment if e["donor"]==d]
            need(len(es)<=4 and sum(abs(e["impulse_Ns"]) for e in es)<=.9 and sum(abs(e["work_J"]) for e in es)<=.2,"history cap")
        for a in counts:
            need(type(self.paid[a])==int and self.paid[a]==counts[a] and numeric(self.heat[a]) and abs(self.heat[a]-heat[a])<=1e-9,"paid/heat")
            r=self.action_status[a];need(r in (None,"raw","reserve","contact","shared-contact","constraint","accepted"),"receipt")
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
                    need(all(r in groups[a] for r in t["byowner"].get(a,[])) and states[a]["E"]>=1 and local(a)==d and not any(local(b)==d for b in states if b!=a),"replay action admission")
                    need(abs(pts[d][0]-pts[a+"P"][0]-.5*s)<=1e-8 and abs(pts[d][1]-pts[a+"P"][1])<=1e-8,"replay axis")
                    states[a]["E"]-=1;vel[a]-=.1*s/M;vel[d]+=.1*s
                    w=.1*s*(old_d+vel[d]-old_a-vel[a])/2
                else:
                    j=e["impulse_Ns"];vel[d]+=j;w=j*(old_d+vel[d])/2
                need(abs(w-e["work_J"])<=1e-9,"replay work")
            if k in contacts:
                e=contacts[k];f=e["forces"];need(type(f)==dict and set(f)==set(groups) and all(numeric(x) for x in f.values()),"collision force shape")
                need(abs(sum(f.values()))<=1e-8 and all(abs(x)<=1e-8 for g,x in f.items() if g not in states),"collision internal owners")
                need(abs(f.get("A",0)+f.get("B",0))<=1e-8 and f.get("A",0)>=-1e-8,"collision direction")
                need(k not in events or max(map(abs,f.values()))<=1e-8,"collision action overlap")
                if max(map(abs,f.values()),default=0.)>1e-8:
                    need(min(math.dist(pts[n],pts[m]) for n in groups["A"] for m in groups["B"])<=.5+1e-8,"collision geometry")
                w=0.
                for g,ns in groups.items():
                    old=vel[g];j=self.dt*f[g];vel[g]+=j/len(ns);w+=j*(old+vel[g])/2
                need(abs(w+e["exchange_J"])<=1e-8,"collision exchange history");exchange+=e["exchange_J"]
            for g,ns in groups.items():
                for n in ns:pts[n][0]+=self.dt*vel[g]
            for g,h in itertools.combinations(groups,2):
                need(all(math.dist(pts[n],pts[m])>=.5-(.03 if {g,h}=={"A","B"} else 1e-8) for n in groups[g] for m in groups[h]),"replay penetration")
            if k%round(.02/self.dt)!=0:continue
            for a in self._config["priority"]:
                st=states[a];p,c=st["nodes"][a+"P"],st["nodes"][a+"C"];d=local(a)
                if d is not None and stocks[d]["x"] and p["integrity"] and not p["fuel"]:
                    stocks[d]["x"]-=1;stocks[d]["d"]-=1;stocks[d]["z"]+=1;p["fuel"]=1;st["Q"]+=1
                    if self._wear:p["integrity"]-=1;p["waste"]+=1
                if p["fuel"] and not c["fuel"]:p["fuel"]=0;c["fuel"]=1
                if c["fuel"] and c["integrity"]:
                    c["fuel"]=0;st["E"]+=3;st["Q"]+=1
                    if self._wear:c["integrity"]-=1;c["waste"]+=1
                if st["E"]:st["E"]-=1;st["Q"]+=1
                for n in sorted(st["nodes"]):
                    q=st["nodes"][n]
                    if n in (a+"P",a+"C") and q["integrity"]<2 and q["precursor"] and st["E"]:
                        q["integrity"]+=1;q["precursor"]-=1;st["E"]-=1;st["Q"]+=1
            for a in self._config["priority"]:
                raw=next((r for r in t["byowner"].get(a,[]) if r not in groups[a]),None)
                if raw is None:continue
                r=t["raws"][raw];n=r["anchor"];g="raw:"+raw
                if not(r["enabled"] and n in groups[a] and states[a]["E"]>=2 and abs(math.dist(pts[n],pts[raw])-.5)<=1e-12 and abs(vel[a]-vel[g])<=1e-8):continue
                states[a]["E"]-=2;states[a]["Q"]+=2;states[a]["nodes"][raw]=dict(fuel=0,integrity=0,precursor=0,waste=0)
                vel[a]=(vel[a]*len(groups[a])+vel[g])/(len(groups[a])+1)
                groups[a]=sorted(groups[a]+groups.pop(g));vel.pop(g);grown.append(dict(step=k,owner=a,anchor=n,raw=raw))
                expected_recipe=[dict(key=g,members=[[n,pts[n][:]] for n in ns],velocity=[vel[g],0,0]) for g,ns in groups.items()];expected_t=k*self.dt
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
        need(abs(z["K"]+self.loss+self.exchange+sum(heat.values())-sum(e["work_J"] for e in self.environment)-.005*M-.025*sum(counts.values()))<=1e-8,"energy")
        return z
    def checkpoint(self):
        self._validate()
        return seal(dict(self._metadata(),record=self.record(),collisions=copy.deepcopy(self.collisions),exchange=self.exchange,actions=copy.deepcopy(self.actions),environment=copy.deepcopy(self.environment),paid=copy.deepcopy(self.paid),heat=copy.deepcopy(self.heat),receipt=copy.deepcopy(self.action_status),environment_ledger=self._environment_ledger(),ledger=self._ledger()))
    @classmethod
    def restore(cls,config,obj,cursor,wear=False,instrument=None):
        try:
            fields(obj,"payload sha256");p=obj["payload"];need(sha(canon(p))==obj["sha256"],"digest")
            s=cls(config,wear,instrument);meta=s._metadata()
            need(set(p)==set(meta)|{"record","collisions","exchange","actions","environment","paid","heat","receipt","environment_ledger","ledger"} and all(canon(p[k])==canon(x) for k,x in meta.items() if k!="size"),"binding")
            r=p["record"];count(cursor);need(type(r["step"])==int and r["step"]==cursor,"cursor")
            s.cursor=cursor;s.history=copy.deepcopy(r["history"]);top=s._history_topology();need(canon(top)==canon(r["topology"]),"topology")
            for k in ("owners","roles","edges","links"):setattr(s,k,copy.deepcopy(top[k]))
            for k in ("recipe","recipe_t","loss","states","stocks"):setattr(s,k,copy.deepcopy(r[k]))
            s._recipe_check(top);s._install(s.recipe,s.recipe_t)
            for k in ("actions","environment","paid","heat","collisions","exchange"):setattr(s,k,copy.deepcopy(p[k]))
            s.action_status=copy.deepcopy(p["receipt"])
            raw=base64.b64decode(r["vector"],validate=True);size=mj.mj_stateSize(s.m,legacy.MASK)
            need(p["size"]==size and len(raw)==8*size,"vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64);need(np.isfinite(arr).all(),"finite vector")
            mj.mj_setState(s.m,s.d,arr,legacy.MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,legacy.MASK)
            need(canon(s.checkpoint())==canon(obj),"exact readback");return s
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
