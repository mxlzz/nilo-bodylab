"""Single-scene K01 experimental driver. No reference trajectories or fixture-label dispatch."""
import copy,math,sys,itertools
from pathlib import Path
import numpy as np
from bindings import initial_spec,require,fields,vec,finite
from transactions import Scene
from scene import near,canon,digest,mj,v,vector,enc,point
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T01-F01"))
from probe_controller import choose
MASK=mj.mjtState.mjSTATE_INTEGRATION
TIMES=dict(pulse_end=.06,growth=.145,history_start=.24,history_end=.44,remodel_end=.54,exchange=.56,physiology_period=.02)
def validate_operations(inp,dt,ops):
    # Validate before allocating/compiling any model. Runtime accepts explicit
    # operations; experiment harness alone maps treatment labels to these values.
    z=initial_spec(inp,dt);b=z["bindings"];c=z["input"]["fixture"]
    ops=copy.deepcopy(ops);fields(ops,"times end_s exchange wear_owners")
    require(ops["times"]==TIMES and all(finite(t) for t in ops["times"].values()),"unsupported operation schedule")
    require(ops["end_s"] in (.56,.8),"unsupported duration")
    require(type(ops["wear_owners"])==list and ops["wear_owners"] in ([],[b["core_owner"]]),"wear binding")
    e=ops["exchange"]
    if e is None:
        require(ops["end_s"]==.56 and not ops["wear_owners"],"wear requires exchange")
    else:
        fields(e,"at carrier anchor offset_m")
        require(e["at"]==TIMES["exchange"] and e["carrier"]==b["donor"] and e["anchor"]==b["port"] and vec(e["offset_m"],2),"exchange binding")
        require(e["offset_m"] in ([-.5,0.],[-.75,0.]) and ops["end_s"]==.8,"exchange domain")
        require(c["growth"]["enabled"] and c["plastic"]["enabled"] and not c["plastic"]["ablated"],"unsupported exchange development")
        require(ops["wear_owners"] or e["offset_m"]==[-.5,0.],"unsupported remote no wear")
    require(z["reserve"][b["core_owner"]]>=4,"initial pulse reserve")
    return ops
def new_history():
    return dict(phase="prehistory",D0=None,Dend=None,Hsum=0.,H=None,gate=None,decision=None,history_work=0.,impulse=0.,internal_work=0.,escrow=0.,heat=0.,fixture_loss=0.,release_loss=0.,relock_loss=0.,events=[])
class Joint:
    def __init__(self,inp,dt,ops):
        self.ops=validate_operations(inp,dt,ops);self.input=copy.deepcopy(inp);self.dt=dt
        self.s=Scene(inp,dt);self.r=new_history();self.exchange=None
        self.obs0,self.ray0=self.s.observe(self.input["fixture"]["sensor"])
        cmd=choose(copy.deepcopy(self.obs0),self.input["fixture"]["command"])
        s=self.s;a=s.b["core_owner"]
        require(cmd==1 and s.f["connected"] and s.owners[s.b["connector_member"]]==a and s.states[a]["E"]>=4,"pulse admission")
        self.a=dict(reason=None,command=cmd,debit=4,phase="active",escrow=.1,heat=0.,work=0.)
        self.initial_energy=.025*s.units()+s.snap()["K"]+s.mechanics()["U"]
        self.initial_momentum=dict(P=s.snap()["P"],L=s.snap()["L"])
        s.states[a]["E"]-=4
    def at(self,k):return round(self.ops["times"][k]/self.dt)
    def record(self):
        return dict(native=self.s.record(),actuator=copy.deepcopy(self.a),remodel=copy.deepcopy(self.r),exchange=copy.deepcopy(self.exchange))
    def balance(self):
        s=self.s;z=s.snap();r=self.r
        E=.025*s.units()+z["K"]+s.mechanics()["U"]+s.f["sink"]+s.loss+self.a["escrow"]+self.a["heat"]+r["escrow"]+r["heat"]+r["fixture_loss"]+r["release_loss"]
        ext=r["history_work"]+(self.exchange["dK"] if self.exchange else 0.)
        P=np.asarray(self.initial_momentum["P"])+np.array([0.,r["impulse"]])+(np.asarray(self.exchange["dP"]) if self.exchange else 0.)
        L=self.initial_momentum["L"]+(self.exchange["dL"] if self.exchange else 0.)
        return dict(energy=E,external=ext,residual=E-self.initial_energy-ext,P_residual=(np.asarray(z["P"])-P).tolist(),L_residual=z["L"]-L)
    def settle_pulse(self):
        self.a["heat"]+=self.a["escrow"];self.a["escrow"]=0.;self.a["phase"]="settled"
    def local_distance(self):
        z=self.s.snap();b=self.s.b
        return float(np.dot(np.asarray(z["pos"][b["plastic_member"]])-np.asarray(z["pos"][b["port"]]),b["axis"]))
    def history_forces(self):
        s=self.s;r=self.r;start=self.at("history_start");gate=self.at("history_end");end=self.at("remodel_end")
        if start<=s.step<gate:
            j=(s.step-start)//round(.05/s.dt)
            return 4.*self.input["fixture"]["plastic"]["h"]*(1,-1,-1,1)[j],0.
        if gate<=s.step<end and r["phase"]=="paid":return 0.,math.copysign(1.,r["H"])
        return 0.,0.
    def history_vector(self,h,p):
        s=self.s;b=s.b;f=np.zeros_like(s.d.qfrc_applied)
        if h or p:
            require(s.part()[b["plastic_member"]]==b["plastic_group"],"force on latched member")
            f[3*s.idx[b["plastic_group"]]:3*s.idx[b["plastic_group"]]+2]=(h+p)*np.asarray(b["axis"])
            f[3*s.idx[b["core_group"]]:3*s.idx[b["core_group"]]+2]=-p*np.asarray(b["axis"])
        return f
    def boundary_force(self):
        h,p=self.history_forces()
        if self.s.step==self.at("history_start"):h=0.
        return self.history_vector(h,p)
    def clean(self):
        self.s.d.qfrc_applied[:]=0.;mj.mj_forward(self.s.m,self.s.d)
    def advance_motion(self):
        s=self.s;b=s.b;a=self.a;r=self.r
        require(s.step<round(self.ops["end_s"]/self.dt),"end of run")
        require(not np.any(s.d.xfrc_applied) and np.array_equal(s.d.qfrc_applied,self.boundary_force()),"unexpected native force")
        if s.step<self.at("history_start"):
            if a["phase"]=="active" and (not s.f["connected"] or s.owners[b["connector_member"]]!=b["core_owner"]):self.settle_pulse()
            f=1. if a["phase"]=="active" and s.step<self.at("pulse_end") else 0.
            old=s.mechanics()["D"] if f else None
            i=3*s.idx[b["core_group"]];j=3*s.idx[b["connector_group"]]
            s.d.qfrc_applied[:]=0.;s.d.qfrc_applied[i:i+2]=f*np.asarray(b["axis"]);s.d.qfrc_applied[j:j+2]=-f*np.asarray(b["axis"])
            applied=s.d.qfrc_applied.tolist();s.advance()
            w=f*(s.mechanics()["D"]-old) if f else 0.
            require(finite(w) and w>=0 and a["escrow"]-2*w>=0,"pulse work")
            a["work"]+=w;a["escrow"]-=2*w;a["heat"]+=w
            if a["phase"]=="active" and s.step==self.at("pulse_end"):self.settle_pulse()
            if f:self.clean()
            return dict(pulse=dict(applied=applied,work=w,actuator=copy.deepcopy(a)),history_force=0.,paid_force=0.,history_work=0.,internal_work=0.)
        require(a["phase"]=="settled" and a["escrow"]==0,"overlapping pulse")
        h,p=self.history_forces();old=s.snap();f=self.history_vector(h,p);s.d.qfrc_applied[:]=f
        s.advance();z=s.snap()
        T=float(np.dot(np.asarray(z["pos"][b["plastic_member"]])-np.asarray(old["pos"][b["plastic_member"]]),b["axis"]))
        A=float(np.dot(np.asarray(z["pos"][b["port"]])-np.asarray(old["pos"][b["port"]]),b["axis"]))
        Wext=h*T;Wint=p*(T-A)
        require(finite(Wext) and finite(Wint) and r["escrow"]-Wint>=-1e-12,"remodel escrow")
        r["history_work"]+=Wext;r["impulse"]+=h*s.dt;r["internal_work"]+=Wint;r["escrow"]-=Wint
        self.clean()
        return dict(pulse=None,applied=f.tolist(),history_force=h,paid_force=p,history_work=Wext,internal_work=Wint)
    def remodel(self):
        s=self.s;b=s.b;r=self.r;c=self.input["fixture"]["plastic"];start=self.at("history_start");gate=self.at("history_end");end=self.at("remodel_end");out=[]
        if s.step==start:r["D0"]=self.local_distance();r["phase"]="history"
        if start<s.step<=gate:r["Hsum"]+=s.dt*(self.local_distance()-r["D0"])
        if s.step==gate:
            r["Dend"]=self.local_distance();N=gate-start
            r["H"]=r["Hsum"]-s.dt*(N+1)/2*(r["Dend"]-r["D0"])
            z=s.snap();E=s.states[b["core_owner"]]["E"]
            r["gate"]=dict(y=z["pos"][b["port"]][1],ys=z["pos"][b["connector_member"]][1],yt=z["pos"][b["plastic_member"]][1],v=z["bodies"][s.idx[b["core_group"]]]["V"][1],w=z["bodies"][s.idx[b["connector_group"]]]["V"][1],vt=z["bodies"][s.idx[b["plastic_group"]]]["V"][1],rest=s.f["rest"],E=E,connected=s.f["connected"])
            H=0. if c["ablated"] else r["H"]
            reason="fixed" if not c["enabled"] else "signal" if abs(H)<.0004 else "reserve" if E<4 else "accepted"
            tx=s.commit_latch(s.prepare_latch(True));r["fixture_loss"]=tx["loss"];out.append(dict(kind="history-lock",**tx));r["events"].append(dict(kind="history-lock",step=s.step,loss=tx["loss"]))
            r["decision"]=reason;r["phase"]="locked"
            if reason=="accepted":
                candidate=s.prepare_latch(False);require(near(candidate["loss"],0.) and s.states[b["core_owner"]]["E"]>=4,"paid release")
                tx=s.commit_latch(candidate,debit=4)
                r["release_loss"]=tx["loss"];r["heat"]=.02;r["escrow"]=.08;r["phase"]="paid"
                out.append(dict(kind="paid-release",**tx));r["events"].append(dict(kind="paid-release",step=s.step,loss=tx["loss"]))
            out.append(dict(kind="gate",reason=reason,reserve=E,H=H))
        if s.step==end:
            if r["phase"]=="paid":
                require(r["escrow"]>=.02-1e-12,"relock fee")
                tx=s.commit_latch(s.prepare_latch(True));r["relock_loss"]=tx["loss"];r["heat"]+=r["escrow"]+tx["loss"];r["escrow"]=0.
                out.append(dict(kind="paid-lock",**tx));r["events"].append(dict(kind="paid-lock",step=s.step,loss=tx["loss"]))
            r["phase"]="settled"
        return out
    def exchange_carrier(self,request):
        """Stage explicit external carrier replacement in scratch data, then install once."""
        s=self.s;b=s.b;r=self.r
        require(self.exchange is None and request is not None and request==self.ops["exchange"] and s.step==self.at("exchange"),"exchange phase/request")
        require(self.a["phase"]=="settled" and self.a["escrow"]==0 and r["phase"]=="settled" and r["escrow"]==0 and not s.f["connected"] and s.m.ntendon==0 and s.force_free(),"exchange active")
        require(s.part()[b["plastic_member"]]==b["core_group"] and s.part()[b["growth_raw"]]==b["core_group"],"exchange topology")
        pre=self.record();z=pre["native"]["physical"];s.axial(z)
        n=request["carrier"];anchor=request["anchor"];di=s.body_index(n);ai=s.body_index(anchor);k=3*di
        require(s.owners[n]=="environment" and s.owners[anchor]==b["core_owner"] and sum(g==s.part()[n] for g in s.part().values())==1,"carrier ownership")
        dest=np.asarray(z["pos"][anchor])+np.asarray(request["offset_m"]);vel=point(z,ai,anchor)
        require(all(math.dist(dest,p)>=.5-1e-12 for j,p in z["pos"].items() if j!=n),"unsafe carrier position")
        scratch=mj.MjData(s.m);raw=vector(s.m,s.d)
        mj.mj_setState(s.m,scratch,raw,MASK)
        scratch.qpos[k:k+2]+=dest-np.asarray(z["pos"][n]);scratch.qpos[k+2]=0.
        scratch.qvel[k:k+2]=vel;scratch.qvel[k+2]=0.;mj.mj_forward(s.m,scratch)
        zz=v.ref.snap(s.m,scratch)
        require(zz["t"]==z["t"] and near(zz["pos"][n],dest) and near(point(zz,di,n),vel),"carrier readback")
        require(np.array_equal(np.delete(s.d.qpos,np.s_[k:k+3]),np.delete(scratch.qpos,np.s_[k:k+3])) and np.array_equal(np.delete(s.d.qvel,np.s_[k:k+3]),np.delete(scratch.qvel,np.s_[k:k+3])),"noncarrier generalized state")
        require(all(near(zz["pos"][j],p) for j,p in z["pos"].items() if j!=n) and np.max(np.abs(scratch.qfrc_constraint))<=1e-8,"exchange constraint")
        old=z["bodies"][di];new=zz["bodies"][di]
        ex=dict(step=s.step,request=copy.deepcopy(request),outgoing=dict(position=z["pos"][n],body=old),incoming=dict(position=zz["pos"][n],body=new),stock=copy.deepcopy(s.stock),dP=(np.asarray(new["P"])-np.asarray(old["P"])).tolist(),dK=new["K"]-old["K"],dL=new["L"]-old["L"])
        require(near(np.asarray(zz["P"])-np.asarray(z["P"]),ex["dP"]) and near(zz["L"]-z["L"],ex["dL"]) and near(zz["K"]-z["K"],ex["dK"]),"boundary balance")
        require(self.record()==pre,"stale exchange")
        s.d=scratch;self.exchange=ex
        return dict(pre=pre,post=self.record(),exchange=copy.deepcopy(ex))
    def physiology(self,wear_owners=()):
        require(list(wear_owners)==(self.ops["wear_owners"] if self.exchange is not None else []),"wear phase")
        if self.exchange is not None:require(self.s.force_free() and not self.s.f["connected"] and self.r["phase"]=="settled","wear while active")
        return self.s.react(wear_owners)
    def advance_transaction(self):
        s=self.s;act=self.advance_motion();pre=s.record();after=None;obs=None;events=None
        if s.step%self.at("physiology_period")==0:
            public,private=s.observe(self.input["fixture"]["sensor"]);obs=dict(public=public,private=private)
            events=self.physiology(self.ops["wear_owners"] if self.exchange is not None else []);after=s.record()
        fracture=s.connector_transition();growth=[]
        if s.step==self.at("growth"):growth.append(s.grow_group(self.input["fixture"]["growth"],self.a))
        rem=self.remodel()
        s.d.qfrc_applied[:]=self.boundary_force();mj.mj_forward(s.m,s.d)
        prefix=self.record();boundary=None
        if s.step==self.at("exchange") and self.ops["exchange"] is not None:boundary=self.exchange_carrier(self.ops["exchange"])
        if self.exchange is not None:require(s.force_free() and not s.f["connected"] and not s.m.ntendon,"continuation active")
        return dict(actuation=act,pre=pre,after_react=after,observation=obs,physiology=events,fracture=fracture,growth=growth,remodel=rem,prefix_post=prefix,boundary=boundary,record=self.record(),balance=self.balance())
