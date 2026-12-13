"""B5-R: bounded axial repeatable action; no return schedule or body policy."""
import base64,copy,math
from pathlib import Path
from body import need,fields,canon,sha,count,numeric
from lifecycle_population import LifecyclePopulation
from dynamic_population import np,mj,v,legacy,units
from persistent import seal
NS="bodylab.reference.repeatable_population/1"

class RepeatablePopulation(LifecyclePopulation):
    def _init(self,config,wear,instrument):
        need(wear is False and type(config)==dict,"wear/config")
        need(config.get("development")==[] and len(config.get("instances",[]))==len(config.get("donors",[]))==1,"one axial pair")
        b=config["instances"][0];d=config["donors"][0];s=b["sign"]
        need(b["owner"]=="A" and d["id"]=="D" and type(s)==int and s in (-1,1),"pair identity")
        need(b["origin_m"]==[-.5*s,0] and d["position_m"]==[0,0],"initial placement")
        nodes={n["id"]:(n["p"],n["role"]) for n in b["template"]["nodes"]}
        expected={"P":([0,0],"port"),"C":([-.5,0],"converter")}
        if len(nodes)==3:expected["I"]=([-1,0],"inert")
        need(nodes==expected,"direct axial template")
        need((b["reserve_quanta"],d["stock_quanta"]) in ((4,12),(1,0)),"initial stock domain")
        super()._init(config,wear,instrument)
        self.environment=[]
    def _metadata(self):
        m=super()._metadata();m["schema"]=NS;m["sources"]["repeatable_population.py"]=sha(Path(__file__).read_bytes());return m
    def _ledger(self):
        return {"A":dict(paid=self.paid["A"],actuator_heat_J=self.heat["A"],
            external_work_J=sum(e["work_J"] for e in self.environment),
            external_impulse_Ns=sum(e["impulse_Ns"] for e in self.environment))}
    def contact(self):
        gap=v.gap(self.m,self.d,"AP","D")
        return dict(gap=gap,relative_speed=float(np.linalg.norm(self._point_velocity("A","AP")-self._point_velocity("D","D"))),
            local=self._donor("A")=="D",
            constraint=self.d.qfrc_constraint.tolist(),active_addresses=[int(c.efc_address) for c in self.d.contact[:self.d.ncon]])
    def advance(self,commands=None,environment_impulse=None):
        commands={} if commands is None else commands
        need(type(commands)==dict and all(a=="A" and type(x)==int and x in (0,1) for a,x in commands.items()),"command")
        request=commands.get("A",0)==1
        env=environment_impulse is not None
        need(not (request and env),"simultaneous request")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"unsettled force")
        pre=self.snap();contact=self.contact();s=self.signs["A"];M=pre["bodies"][0]["M"]
        force=np.zeros_like(self.d.qfrc_applied);reason=None;event=None
        need(max(map(abs,contact["constraint"]),default=0)<=1e-8,"unexpected boundary constraint")
        if env:
            j=environment_impulse
            need(numeric(j) and 0<abs(j)<=.3 and len(self.environment)<4,"environment pulse cap")
            need(sum(abs(e["impulse_Ns"]) for e in self.environment)+abs(j)<=.9,"environment total impulse cap")
            predicted=j*(pre["bodies"][1]["V"][0]+j/2)
            need(sum(abs(e["work_J"]) for e in self.environment)+abs(predicted)<=.2,"environment work cap")
            force[3*self.idx["D"]]=j/self.dt
        elif request:
            if self.states["A"]["E"]<1:reason="reserve"
            elif not contact["local"] or math.dist((self.d.geom_xpos[self.gid["D"],:2]-self.d.geom_xpos[self.gid["AP"],:2]).tolist(),[.5*s,0])>1e-8:reason="contact"
            else:
                reason="accepted"
                force[3*self.idx["A"]]=-.1*s/self.dt;force[3*self.idx["D"]]=.1*s/self.dt
                predicted=.1*s*(pre["bodies"][1]["V"][0]-pre["bodies"][0]["V"][0])+.005*(1+1/M)
                need(0<=predicted<=.025,"predicted actuation work")
        reserve=self.states["A"]["E"]
        if reason=="accepted":self.states["A"]["E"]-=1
        self.d.qfrc_applied[:]=force
        try:
            mj.mj_step(self.m,self.d)
            transient=self.d.qfrc_constraint.tolist()
        finally:
            self.d.qfrc_applied[:]=0.;mj.mj_forward(self.m,self.d)
        post=self.snap();after=self.contact()
        work=sum(float(force[3*i])*self.dt*(x["V"][0]+y["V"][0])/2 for i,(x,y) in enumerate(zip(pre["bodies"],post["bodies"])))
        witness=dict(pre=pre,post=post,contact_pre=contact,contact_post=after,step_constraint_N=transient,
            force_N=force.tolist(),work_J=work,reserve_pre=reserve,reserve_post=self.states["A"]["E"],reason=reason,environment_impulse=environment_impulse)
        if self._instrument is not None:self._instrument(dict(stage="mechanical",step=self.cursor+1,witness=witness))
        need(max(map(abs,transient+after["constraint"]),default=0)<=1e-8,"force-bearing contact")
        need(abs(post["K"]-pre["K"]-work)<=1e-9,"native work balance")
        if env:
            need(abs(work-predicted)<=1e-9 and sum(abs(e["work_J"]) for e in self.environment)+abs(work)<=.2,"environment work")
            self.environment.append(dict(step=self.cursor+1,impulse_Ns=j,work_J=work))
        if reason=="accepted":
            need(0<=work<=.025 and abs(work-predicted)<=1e-9,"actuator work")
            self.paid["A"]+=1;self.heat["A"]+=.025-work
            self.actions.append(dict(step=self.cursor+1,owner="A",donor="D",work_J=work))
        self.cursor+=1;self.action_status={"A":reason}
        ph=None
        if self.cursor%round(.02/self.dt)==0:
            before=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks))
            events=self._react()
            ph=dict(pre=before,events=events,post=dict(states=copy.deepcopy(self.states),stocks=copy.deepcopy(self.stocks)))
        if self._instrument is not None:self._instrument(dict(stage="settled",record=self.record(),public=self.observe_all(),receipts=copy.deepcopy(self.action_status),physiology=ph,ledger=self._ledger(),environment=copy.deepcopy(self.environment),actions=copy.deepcopy(self.actions),boundary_force_N=self.d.qfrc_applied.tolist(),boundary_cartesian_N=self.d.xfrc_applied.tolist()))
        return self.cursor
    def _validate(self):
        t=self._initial;count(self.cursor);need(not self.history and self.loss==0 and self.recipe_t==0,"fixed topology")
        need(canon(self.topology())==canon(self._history_topology()),"topology");self._recipe_check(self.topology())
        need(set(self.states)==set(self.paid)==set(self.heat)==set(self.action_status)=={"A"} and set(self.stocks)=={"D"},"ledger keys")
        need(type(self.actions)==list and type(self.environment)==list and len(self.environment)<=4,"histories")
        events={}
        for history,kind in ((self.actions,"action"),(self.environment,"environment")):
            last=0
            for e in history:
                fields(e,"step owner donor work_J" if kind=="action" else "step impulse_Ns work_J")
                k=e["step"];need(type(k)==int and last<k<=self.cursor and k not in events and numeric(e["work_J"]),"history order")
                last=k;events[k]=(kind,e)
                if kind=="action":need(e["owner"]=="A" and e["donor"]=="D" and 0<=e["work_J"]<=.025,"action history")
                else:need(numeric(e["impulse_Ns"]) and 0<abs(e["impulse_Ns"])<=.3,"pulse")
        need(sum(abs(e["impulse_Ns"]) for e in self.environment)<=.9 and sum(abs(e["work_J"]) for e in self.environment)<=.2,"environment caps")
        need(type(self.paid["A"])==int and self.paid["A"]==len(self.actions),"count")
        need(numeric(self.heat["A"]) and abs(self.heat["A"]-sum(.025-e["work_J"] for e in self.actions))<=1e-9,"heat")
        # Replay accepted events and chemistry analytically, not by stepping native state.
        M=len(t["roles"]["A"]);s=self.signs["A"];va=vd=.1;pa=t["positions"]["AP"][0];pd=t["positions"]["D"][0]
        E=t["states"]["A"]["E"];Q=0;x=t["stocks"]["D"]["x"];initial_x=x
        for k in range(1,self.cursor+1):
            if k in events:
                kind,e=events[k];old_a,old_d=va,vd
                if kind=="action":
                    need(E>0 and abs(s*(pd-pa)-.5)<=1e-8 and abs(vd-va)<=1e-8,"history physical admission")
                    E-=1;va-=s*.1/M;vd+=s*.1
                    w=(-s*.1*(old_a+va)+s*.1*(old_d+vd))/2
                else:
                    j=e["impulse_Ns"];vd+=j;w=j*(old_d+vd)/2
                need(abs(w-e["work_J"])<=1e-9,"history work")
            pa+=self.dt*va;pd+=self.dt*vd
            need(s*(pd-pa)-.5>=-1e-12,"history penetration")
            if k%round(.02/self.dt)==0:
                if abs(s*(pd-pa)-.5)<=1e-8 and abs(vd-va)<=1e-8 and x>0:x-=1;E+=3;Q+=2
                if E>0:E-=1;Q+=1
        need(self.states["A"]==dict(nodes=t["states"]["A"]["nodes"],E=E,Q=Q) and self.stocks["D"]==dict(x=x,d=x,z=initial_x-x),"chemistry replay")
        need(units(self.states,self.stocks)+self.paid["A"]==units(t["states"],t["stocks"]),"chemical balance")
        receipt=self.action_status["A"];need(receipt in (None,"accepted","contact","reserve"),"receipt")
        need((receipt=="accepted")==any(e["step"]==self.cursor for e in self.actions),"receipt history")
        z=self.snap();need(abs(z["t"]-self.cursor*self.dt)<=1e-10 and np.isfinite(legacy.vector(self.m,self.d)).all(),"native state/time")
        need(not np.any(self.d.qfrc_applied) and not np.any(self.d.xfrc_applied),"settled forces")
        need(set(z["pos"])==set(t["positions"]) and len(z["bodies"])==2,"native mapping")
        for n,p in t["positions"].items():
            want=(pd if n=="D" else pa+p[0]-t["positions"]["AP"][0])
            need(math.dist(z["pos"][n],[want,0])<=1e-8,"replayed position")
        for g,b,m,vel in zip(self.recipe,z["bodies"],(M,1),(va,vd)):
            C,I=legacy.inertia(np.array([z["pos"][n] for n,_ in g["members"]]))
            need(abs(b["M"]-m)<=1e-12 and abs(b["I"]-I)<=1e-12 and math.dist(b["C"],C)<=1e-8,"mass/inertia")
            need(math.dist(b["V"],[vel,0])<=1e-9 and abs(b["w"])<=1e-9 and abs(b["angle"])<=1e-9,"velocity")
        led=self._ledger()["A"]
        need(math.dist(z["P"],[.1*(M+1)+led["external_impulse_Ns"],0])<=1e-9 and abs(z["L"])<=1e-8,"momentum")
        need(abs(z["K"]+led["actuator_heat_J"]-led["external_work_J"]-.005*(M+1)-.025*self.paid["A"])<=1e-9,"energy")
        return z
    def checkpoint(self):
        z=self._validate()
        return seal(dict(self._metadata(),record=self.record(),actions=copy.deepcopy(self.actions),environment=copy.deepcopy(self.environment),paid=copy.deepcopy(self.paid),heat=copy.deepcopy(self.heat),receipt=copy.deepcopy(self.action_status),ledger=self._ledger()))
    @classmethod
    def restore(cls,config,obj,cursor,wear=False,instrument=None):
        try:
            fields(obj,"payload sha256");p=obj["payload"];need(sha(canon(p))==obj["sha256"],"digest")
            s=cls(config,wear,instrument);meta=s._metadata()
            need(set(p)==set(meta)|{"record","actions","environment","paid","heat","receipt","ledger"} and all(canon(p[k])==canon(x) for k,x in meta.items()),"binding")
            r=p["record"];count(cursor);need(type(r["step"])==int and r["step"]==cursor,"cursor")
            s.cursor=cursor;s.states=copy.deepcopy(r["states"]);s.stocks=copy.deepcopy(r["stocks"])
            for key in ("actions","environment","paid","heat"):setattr(s,key,copy.deepcopy(p[key]))
            s.action_status=copy.deepcopy(p["receipt"])
            raw=base64.b64decode(r["vector"],validate=True);need(len(raw)==8*meta["size"],"vector length")
            arr=np.frombuffer(raw,dtype="<f8").astype(np.float64);need(np.isfinite(arr).all(),"finite vector")
            mj.mj_setState(s.m,s.d,arr,legacy.MASK);mj.mj_forward(s.m,s.d);mj.mj_setState(s.m,s.d,arr,legacy.MASK)
            need(canon(s.checkpoint())==canon(obj),"exact readback")
            return s
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
