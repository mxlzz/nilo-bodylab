"""Native calibration only. Not a product facade or public-interface validation."""
import copy,json,math,sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from general_population import GeneralPopulation
from combined_maintenance_population import CombinedMaintenancePopulation
from dynamic_population import mj,np
from body import need,canon
class Calibration(CombinedMaintenancePopulation):
    def _init(self,config,wear,instrument):
        self._wrapper=copy.deepcopy(config);self.Y=config["fuel_yield"]
        GeneralPopulation._init(self,config["base"],wear,instrument)
        for states,stocks in ((self._initial["states"],self._initial["stocks"]),(self.states,self.stocks)):
            for st in states.values():
                for n in st["nodes"].values():n["packet"]=0
            for stock in stocks.values():stock["substrate"]=config["substrate_stock"]

def config(m,dt):
    def node(i,p,r):return dict(id=i,p=p,role=r)
    R=[node("P",[0,0],"port"),node("J",[-.5,0],"relay"),node("F",[-1,0],"converter")]
    links=[["P","J"],["J","F"]];edges=copy.deepcopy(links)
    if m==6:
        R += [node("U",[-.5,.5],"inert"),node("W",[-.5,-.5],"inert")]
        edges += [["J","U"],["J","W"]]
    bo=(1 if m==3 else 1.5)+1.0001
    def owner(a,t,origin,sign):return dict(owner=a,template=t,origin_m=[origin,0],sign=sign,velocity=[.1,0,0],reserve_quanta=64)
    def donor(a,x):return dict(id=a,position_m=[x,0],velocity=[.1,0,0],stock_quanta=24)
    D=dict(schema=1,nodes=[node("P",[0,0],"port"),node("F",[-.5,0],"converter")],edges=[["P","F"]],links=[["P","F"]])
    return dict(base=dict(schema=1,dt=dt,instances=[owner("A",dict(schema=1,nodes=R,edges=edges,links=links),0,-1),owner("B",D,bo,1)],donors=[donor("DA",-.5),donor("DB",bo+.5)],priority=["A","B"],development=[] if m==3 else [dict(id="G",owner="A",anchor="AF",position_m=[1.5,0],velocity=[.1,0,0],enabled=True)]),fuel_yield=6,substrate_stock=48)

def run(m,dt,out):
    cfg=config(m,dt); s=Calibration(cfg,True); initial=s.snap(); P=initial["P"]; K=initial["K"]
    chem=s._units(s.states,s.stocks);mat=s._material(s.states,s.stocks); starts={};brakes={};release=None;contacts=0;events=[];growth=0;postintake={"A":0,"B":0};poststeps=0;maxpen=0.;peak=0.;exchange=0.;step_count=0
    def geom(z,a):
        d="D"+a;sign=s.signs[a];g=sign*(z["pos"][d][0]-z["pos"][a+"P"][0])-.5
        u=sign*(z["bodies"][s.idx[d]]["V"][0]-z["bodies"][s.idx[a]]["V"][0])
        return g,u
    def rear(z):return z["pos"]["BF"][0]-z["pos"]["AF" if m==3 or not growth else "G"][0]-.5
    def emit(x):out.write(canon(x)+b"\n");out.flush()
    emit(dict(stage="initial",config=cfg,record=s.record()))
    for k in range(round(.64/dt)):
        z=s.snap();f0=s.d.qfrc_constraint.copy();g=rear(z);dv=z["bodies"][s.idx["B"]]["V"][0]-z["bodies"][s.idx["A"]]["V"][0]
        if contacts and release is None and g>=0 and dv>=0 and max(abs(f0))<=1e-8:release=k
        cmd=None
        if k==round(.04/dt):cmd=("A",.01,"launch")
        elif k==round(.041/dt):cmd=("B",.01,"launch")
        elif release is not None:
            for i,a in enumerate(("A","B")):
                gap,u=geom(z,a);mass=z["bodies"][s.idx[a]]["M"]
                if k==release+i:cmd=(a,(-gap/.02-u)/(1+1/mass),"return");starts[a]=k
                elif a in starts and k==starts[a]+round(.02/dt):cmd=(a,-u/(1+1/mass),"brake");brakes[a]=k
        force=np.zeros_like(s.d.qfrc_applied);pred=0.
        emit(dict(stage="input",k=k,command=cmd,pre=z,constraint=f0.tolist()))
        if cmd:
            a,j,kind=cmd;d=s._capture_donor(a);gap,u=geom(z,a);mass=z["bodies"][s.idx[a]]["M"]
            need(d=="D"+a and -1e-12<=gap<=.002 and abs(j)<=.2 and s.states[a]["E"]>=1 and max(abs(f0))<=1e-8,"command admission")
            need(not any(s._donor(b)==d for b in s.states if b!=a),"shared donor")
            pred=j*u+j*j/2*(1+1/mass);need(pred<=.025,"action work cap")
            force[3*s.idx[a]]=-s.signs[a]*j/dt;force[3*s.idx[d]]=s.signs[a]*j/dt
            s.states[a]["E"]-=1;s.paid[a]+=1;s.heat[a]+=.025-pred;events.append([k,a,j,kind,pred])
        need(not np.any(s.d.qfrc_applied) and not np.any(s.d.xfrc_applied),"hidden force")
        s.d.qfrc_applied[:]=force
        try:mj.mj_step(s.m,s.d);step_count+=1;ft=s.d.qfrc_constraint.copy()
        finally:s.d.qfrc_applied[:]=0.;mj.mj_forward(s.m,s.d)
        q=s.snap();f1=s.d.qfrc_constraint.copy()
        emit(dict(stage="mechanical",k=k,post=q,force=force.tolist(),native_constraint=ft.tolist(),post_constraint=f1.tolist()))
        active=max(abs(ft))>1e-8
        if active:contacts+=1;peak=max(peak,max(abs(ft)));need(cmd is None,"action-contact overlap")
        need(abs(sum(ft[::3]))<=1e-8 and max(abs(ft[1::3]))<=1e-8 and max(abs(ft[2::3]))<=1e-8,"internal axial constraint")
        for key,i in s.idx.items():
            if key not in s.states:need(max(abs(ft[3*i:3*i+3]))<=1e-8,"donor/raw constraint")
        work=0.;cw=0.
        for i,(a,b) in enumerate(zip(z["bodies"],q["bodies"])):
            need(abs(b["P"][0]-a["P"][0]-(force[3*i]+ft[3*i])*dt)<=1e-8,"impulse")
            work+=force[3*i]*dt*(a["V"][0]+b["V"][0])/2;cw+=ft[3*i]*dt*(a["V"][0]+b["V"][0])/2
            if not active:need(abs(b["C"][0]-a["C"][0]-b["V"][0]*dt)<=1e-8,"free position oracle")
        need(abs(work-pred)<=1e-8 and abs(q["K"]-z["K"]-work-cw)<=1e-8,"work identity")
        exchange-=cw;maxpen=max(maxpen,-rear(q));need(maxpen<=.001,"penetration cap")
        need(all(geom(q,a)[0]>=-1e-12 for a in s.states),"donor clearance")
        if release is not None:need(rear(q)>=-1e-12 and not active,"rear recontact")
        s.cursor+=1
        if s.cursor%round(.02/dt)==0:
            e=s._react();grow=None
            if m!=3 and s.cursor==round(.02/dt):
                grow=s._grow(s._initial["raws"]["G"]);need(grow["accepted"],"growth rejected")
                s.states["A"]["nodes"]["G"]["packet"]=0;growth+=1;need(abs(grow["loss"])<=1e-9,"growth loss")
            if len(brakes)==2:
                for a in s.states:postintake[a]+=sum(int(take) for row in e if row["owner"]==a for _,take in row["intake"])
            emit(dict(stage="reaction",k=k,events=e,growth=grow,record=s.record()))
        q=s.snap();need(math.dist(q["P"],P)<=1e-8,"momentum")
        need(abs(q["K"]+s.loss+exchange+sum(s.heat.values())-K-.025*sum(s.paid.values()))<=1e-8,"total energy")
        need(s._units(s.states,s.stocks)+sum(s.paid.values())==chem and s._material(s.states,s.stocks)==mat,"inventory")
        if len(brakes)==2:
            poststeps+=1;need(all(max(map(abs,geom(q,a)))<=1e-8 for a in s.states),"terminal tangent")
    need(contacts and release is not None and len(events)==6 and poststeps*dt>=.12 and all(postintake.values()),"incomplete recovery")
    need(growth==int(m!=3),"growth count")
    return dict(m=m,dt=dt,steps=step_count,contacts=contacts,release_s=release*dt,maxpen=maxpen,peak_force=peak,post_s=poststeps*dt,postintake=postintake,growth=growth,events=events,pass_all=True)
if __name__=="__main__":
    root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True);results=[]
    for m in (3,4,6):
        for dt in (.001,.0005):
            tag=f"{m}-{dt}"
            try:
                with (root/(tag+".jsonl")).open("wb") as f:r=run(m,dt,f)
            except Exception as e:r=dict(m=m,dt=dt,pass_all=False,error=str(e),traceback=traceback.format_exc())
            results.append(r); print(json.dumps(r),flush=True);(root/"results.json").write_bytes(canon(results))
    sys.exit(0 if all(r["pass_all"] for r in results) else 1)
