"""B5-R independent scalar oracle and isolated process driver; standard library only."""
import copy,json,math,subprocess,sys,os,hashlib
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def put(p,x):p.write_bytes(canon(x))
def load(p):return json.loads(p.read_text())
def ck(ok,label):
    if not ok:raise AssertionError(label)
def near(a,b,tol=1e-9):
    ck(math.isfinite(a) and abs(a-b)<=tol,(a,b,tol))
def matrix(dt):
    out={}
    for name in ("P","H","N","Z","R"):
        M=3 if name=="H" else 2;s=-1 if name=="H" else 1
        E,x=(1,0) if name=="R" else (4,12)
        ns=[dict(id="P",p=[0,0],role="port"),dict(id="C",p=[-.5,0],role="converter")]
        edges=[["P","C"]]
        if M==3:ns.append(dict(id="I",p=[-1,0],role="inert"));edges.append(["C","I"])
        template=dict(schema=1,nodes=ns,edges=edges,links=[["P","C"]])
        cfg=dict(schema=1,dt=dt,instances=[dict(owner="A",template=template,origin_m=[-.5*s,0],sign=s,velocity=[.1,0,0],reserve_quanta=E)],donors=[dict(id="D",position_m=[0,0],velocity=[.1,0,0],stock_quanta=x)],priority=["A"],development=[])
        def k(t):return str(round(t/dt))
        commands={k(t):{"A":1} for t in ([0,.024] if name=="R" else [] if name=="Z" else [0,.024,.044])}
        if name=="Z":commands={str(j):{"A":0} for j in range(1,round(.08/dt),2)}
        pulses={};u=.1*(1+1/M)
        for a in ([0,.024] if name in ("P","H") else [0] if name=="R" else []):
            pulses[k(a+.005)]=s*(-2*u+2e-9/.005);pulses[k(a+.010)]=s*(u-2e-9/.005)
        cuts=[round(t/dt) for t in ([.003,.011,.045] if name=="P" else [.011] if name in ("H","R") else [])]
        out[name]=dict(config=cfg,commands=commands,pulses=pulses,steps=round(.08/dt),cuts=cuts)
    for name in ("N","Z"):out[name+"-previous"]=dict(out[name],predecessor=True)
    return out
def read_trace(p,previous=False):
    a=[json.loads(l) for l in (p/"trace.jsonl").read_text().splitlines()]
    if previous:
        ck(len(a)%2==0,"predecessor trace");return [(a[i],None,a[i+1]) for i in range(0,len(a),2)]
    ck(len(a)%3==0,"trace count")
    for i in range(0,len(a),3):ck([x["stage"] for x in a[i:i+3]]==["input","mechanical","settled"],"trace stages")
    return [tuple(a[i:i+3]) for i in range(0,len(a),3)]
def execute(dt,stage,out):
    ck(not (stage/"experiments/B5/repeatable_evaluate.py").exists(),"worker isolation")
    def call(q,p):
        subprocess.run([sys.executable,str(stage/"experiments/B5/repeatable_worker.py"),str(p)],input=canon(q),cwd=stage,check=True,timeout=300)
    for name,q in matrix(dt).items():
        p=out/name;call(q,p)
        for cut in q["cuts"]:call(dict(q,mode="restore",cut=cut,checkpoint=load(p/("cut-"+str(cut)+".json"))),out/(name+"-restore-"+str(cut)))
        print("B5_R_CAPTURE="+name,flush=True)
    q=matrix(dt)["P"];call(dict(q,mode="negative",checkpoint=load(out/"P/final.json")),out/"negative")
def evaluate(dt,out):
    summary={};total=0
    for name,q in matrix(dt).items():
        if q.get("predecessor"):continue
        path=out/name;trace=read_trace(path);ck(len(trace)==q["steps"],"steps");total+=len(trace)
        b=q["config"]["instances"][0];M=len(b["template"]["nodes"]);s=b["sign"]
        E=b["reserve_quanta"];x=q["config"]["donors"][0]["stock_quanta"];initial_x=x;Q=0;E0=E
        pa=-.5*s;pd=0.;va=vd=.1;heat=external=impulse=0.;paid=0;reasons=[];peak_gap=0.;gaps=[];event_signature=[]
        nodes={"AP":dict(fuel=0,integrity=2,precursor=2,waste=0),"AC":dict(fuel=0,integrity=2,precursor=2,waste=0)}
        if M==3:nodes["AI"]=dict(fuel=0,integrity=0,precursor=0,waste=0)
        def phys(z,t,pa,pd,va,vd):
            near(z["t"],t,1e-10)
            ck(set(z["pos"])==set(nodes)|{"D"} and len(z["bodies"])==2,"geometry identities")
            for n,p in z["pos"].items():
                v=pd if n=="D" else pa-s*({"AP":0,"AC":.5,"AI":1}[n]);near(p[0],v,1e-8);near(p[1],0,1e-8)
            for body,m,vel,center,I in zip(z["bodies"],(M,1),(va,vd),(pa-s*.25*(M-1),pd),(.025*M+sum((.5*i-.25*(M-1))**2 for i in range(M)),.025)):
                near(body["M"],m,1e-12);near(body["I"],I,1e-12);near(body["C"][0],center,1e-8);near(body["C"][1],0,1e-8)
                near(body["V"][0],vel);near(body["V"][1],0);near(body["w"],0);near(body["angle"],0)
                near(body["P"][0],m*vel);near(body["P"][1],0);near(body["K"],.5*m*vel**2);near(body["L"],0,1e-8)
            near(z["P"][0],M*va+vd);near(z["P"][1],0);near(z["L"],0,1e-8);near(z["K"],.5*M*va**2+.5*vd**2)
            for c in z["contacts"]:ck(set(c["names"])=={"AP","D"} and c["dist"]>=-1e-12,"unexpected contact")
        def contact(c,g,u):
            near(c["gap"]["native"],g,1e-8);near(c["gap"]["geometric"],g,1e-8);near(c["relative_speed"],abs(u))
            ck(c["local"]==(abs(g)<=1e-8 and abs(u)<=1e-8),"local predicate")
            ck(max(map(abs,c["constraint"]),default=0)<=1e-8,"constraint")
        for j,(inp,mech,r) in enumerate(trace):
            w=mech["witness"];z=w["pre"];phys(z,j*dt,pa,pd,va,vd);g=s*(pd-pa)-.5;contact(w["contact_pre"],g,vd-va)
            cmd=q["commands"].get(str(j));env=q["pulses"].get(str(j))
            ck(inp==dict(stage="input",cursor=j,commands=cmd,environment_impulse=env),"input")
            reason=None;ja=jd=0.;old_a,old_d=va,vd;reserve=E
            if env is not None:jd=env
            elif cmd=={"A":1}:
                reason="reserve" if E==0 else "contact" if abs(g)>1e-8 or abs(vd-va)>1e-8 else "accepted"
                if reason=="accepted":ja=-s*.1;jd=s*.1;E-=1;paid+=1
                reasons.append(reason)
            va+=ja/M;vd+=jd;pa+=dt*va;pd+=dt*vd
            work=(ja*(old_a+va)+jd*(old_d+vd))/2
            if env is not None:external+=work;impulse+=env
            if reason=="accepted":heat+=.025-work
            ck(w["reason"]==reason and w["environment_impulse"]==env and w["reserve_pre"]==reserve and w["reserve_post"]==E,"receipt/debit")
            ck(len(w["force_N"])==6,"force shape")
            for a,bv in zip(w["force_N"],[ja/dt,0,0,jd/dt,0,0]):near(a,bv,1e-9)
            near(w["work_J"],work);near(w["post"]["K"]-z["K"],work)
            ck(max(map(abs,w["step_constraint_N"]),default=0)<=1e-8,"transient constraint")
            phys(w["post"],(j+1)*dt,pa,pd,va,vd);g=s*(pd-pa)-.5;contact(w["contact_post"],g,vd-va);peak_gap=max(peak_gap,g)
            ck(g>=-1e-12,"penetration")
            if env is not None and abs(vd-va)<=1e-8:
                ck(0<=g+1e-12 and g<=1e-8 and w["contact_post"]["local"],"renewal");gaps.append(g)
            uptake=False;basal=False
            if (j+1)%round(.02/dt)==0:
                uptake=abs(g)<=1e-8 and abs(vd-va)<=1e-8 and x>0
                if uptake:x-=1;E+=3;Q+=2
                basal=E>0
                if basal:E-=1;Q+=1
                ph=r["physiology"];ck(ph is not None and len(ph["events"])==1,"reaction")
                ev=ph["events"][0];ck(ev["intake"]==[["AP",uptake]] and ev["converts"]==[["AC",uptake]] and ev["basal"]==basal,"reaction signature")
                event_signature.append([uptake,basal])
            else:ck(r["physiology"] is None,"unexpected reaction")
            rr=r["record"];phys(rr["physical"],(j+1)*dt,pa,pd,va,vd)
            ck(rr["states"]=={"A":dict(nodes=nodes,E=E,Q=Q)} and rr["stocks"]=={"D":dict(x=x,d=x,z=initial_x-x)},"chemistry")
            ck(rr["history"]==[] and rr["loss"]==0,"fixed topology")
            ck(rr["topology"]["owners"]==({n:"A" for n in nodes}|{"D":"environment"}) and rr["topology"]["links"]=={"A":[["AP","AC"]]},"topology")
            ck(r["receipts"]=={"A":reason},"receipt")
            pub=r["public"]["A"];ck(set(pub)=={"reserve_J","touch","velocity_body_m_s","body_touch"} and pub["touch"]=={"AP":abs(g)<=1e-8 and abs(vd-va)<=1e-8} and pub["body_touch"] is False,"public scope")
            near(pub["reserve_J"],.025*E);near(pub["velocity_body_m_s"][0],s*va);near(pub["velocity_body_m_s"][1],0)
            l=r["ledger"]["A"];ck(l["paid"]==paid,"paid count");near(l["actuator_heat_J"],heat);near(l["external_work_J"],external);near(l["external_impulse_Ns"],impulse)
            near(rr["physical"]["P"][0],.1*(M+1)+impulse)
            near(.025*(5*x+E+Q)+rr["physical"]["K"]+heat-external,.025*(5*initial_x+E0)+.005*(M+1))
            ck(not any(r["boundary_force_N"]) and not any(y for a in r["boundary_cartesian_N"] for y in a),"settled forces")
        expected={"P":(3,10,3,8,["accepted"]*3,2),"H":(3,10,3,8,["accepted"]*3,2),"N":(1,12,0,3,["accepted","contact","contact"],0),"Z":(0,8,12,12,[],0),"R":(1,0,0,0,["accepted","reserve"],1)}[name]
        ck((paid,x,E,Q,reasons,len(gaps))==expected,("terminal",name,paid,x,E,Q,reasons,gaps))
        if name in ("P","H","R"):
            ck(peak_gap>=6e-4,"outward separation")
            for i,g in enumerate(gaps):near(g,2e-9*(i+1),1e-12)
        for cut in q["cuts"]:
            rp=out/(name+"-restore-"+str(cut));suffix=read_trace(rp)
            ck(suffix==trace[cut:],"exact restored suffix");ck(load(rp/"final.json")==load(path/"final.json"),"exact restored checkpoint")
            ck(load(rp/"initial.json")==load(path/("cut-"+str(cut)+".json")),"exact restored initial");total+=len(suffix)
        if name in ("N","Z"):
            previous=read_trace(out/(name+"-previous"),True);ck(len(previous)==len(trace),"previous steps");total+=len(previous)
            for (_,_,a),(_,_,b) in zip(trace,previous):
                ck(a["record"]==b["record"] and a["public"]==b["public"],"predecessor projection")
        summary[name]=dict(paid=paid,stock=x,E=E,Q=Q,reasons=reasons,renewals=gaps,reactions=event_signature,velocity=[va,vd],position=[pa,pd],heat=heat,external=external,impulse=impulse)
    neg=load(out/"negative/negatives.json");ck(len(neg)==20 and all(n["rejected"] for n in neg),"negative probes")
    ck(total==round(879*.001/dt),"total steps")
    verdict=dict(pass_all=True,steps=total,negative_count=len(neg),cases=summary);put(out/"verdict.json",verdict);print("B5_R_VERDICT="+canon(verdict).decode(),flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2]);out=Path(sys.argv[3])
    if mode=="capture":execute(dt,Path(sys.argv[4]),out)
    elif mode=="stored":evaluate(dt,out)
    else:raise ValueError(mode)
