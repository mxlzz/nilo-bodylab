"""B1.1 independent scalar oracle and lossless evidence packaging; no native imports."""
import copy,hashlib,json,math,os,shutil,subprocess,sys
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def put(p,x):p.write_bytes(canon(x)+b"\n")
def load(p):return json.loads(p.read_bytes())
def ck(x,why):
    if not x:raise AssertionError(why)
def near(x,y,tol=1e-9):return math.isfinite(x) and abs(x-y)<=tol
def vecnear(x,y,tol=1e-9):return len(x)==len(y) and all(near(a,b,tol) for a,b in zip(x,y))
def matrix(dt):
    n=round(2.4/dt);k=round(.04/dt)
    def cfg(x=120,E=4,remote=False):
        return dict(schema=1,dt=dt,body=dict(template="port-converter-v1",owner="A",origin_m=[0,0],velocity=[.1,0,0],reserve_quanta=E),environment=dict(donor=dict(position_m=[1.5 if remote else .5,0],velocity=[.1,0,0],stock_quanta=x)))
    def q(c,commands=None,default="absent",mode="capture"):
        return dict(mode=mode,config=c,commands=commands or {},default=default,steps=n)
    cases={"neutral-accessible":q(cfg()),"neutral-finite":q(cfg(10)),"neutral-remote":q(cfg(remote=True)),"neutral-recovered":q(cfg(E=0)),"push":q(cfg(),{str(k):"push"}),"depleted":q(cfg(E=0),{"0":"push",str(k):"push"}),"remote":q(cfg(remote=True),{str(k):"push"}),"perturb":q(cfg(),{str(k):"perturb",str(k+1):"push"}),"zero":q(cfg(),default="zero")}
    cases["replay"]=dict(cases["push"],mode="replay")
    return cases
def negative(dt):
    return dict(mode="negative",config=matrix(dt)["push"]["config"],commands=[True,2,-1,1.0,"push",[],{}])
def run(stage,q,out):
    ck(not (stage/"experiments/B1.1/evaluate.py").exists(),"worker isolation")
    subprocess.run([sys.executable,str(stage/"experiments/B1.1/worker.py"),str(out)],input=canon(q),cwd=stage,check=True,timeout=300)
def execute(dt,mode,stage,out):
    if mode=="capture":
        for k,q in matrix(dt).items():
            if k!="replay":run(stage,q,out/k)
    elif mode=="replay":run(stage,matrix(dt)["replay"],out/"replay")
    elif mode=="negative":run(stage,negative(dt),out/"negative")
    else:raise ValueError(mode)
def check_case(dt,path,q,baseline=None):
    ck(load(path/"request.json")==q,"request")
    c=q["config"];n=q["steps"];period=round(.02/dt);init=load(path/"initial.json");r0=init["record"];a="A";p="AP";cv="AC"
    x0=x=c["environment"]["donor"]["stock_quanta"];E0=E=c["body"]["reserve_quanta"];Q=paid=missed=0
    positions={p:[0.,0.],cv:[-.5,0.],"donor":[float(c["environment"]["donor"]["position_m"][0]),0.]}
    va=vd=.1;H=Wext=Iext=0.;initial_energy=.025*(5*x0+E0)+.015;maxpos=maxenergy=maxmomentum=0.;last=r0;signatures=[];events=[];active=False
    nodes={k:dict(fuel=0,integrity=2,precursor=2,waste=0) for k in (p,cv)}
    def ledger():return dict(states={a:dict(E=E,Q=Q,nodes=nodes)},stock=dict(x=x,z=x0-x,d=x))
    def mechledger():return dict(actuator_heat_J=H,external_work_J=Wext,external_impulse_Ns=Iext)
    def touch():return abs(positions["donor"][0]-positions[p][0]-.5)<=1e-8 and abs(va-vd)<=1e-8
    ck(r0["physical"]["pos"]==positions and {k:r0[k] for k in ("states","stock")}==ledger(),"initial state")
    ck(init["public"]==dict(reserve_J=.025*E,touch={p:touch()},velocity_body_m_s=[.1,0.]) and init["ledger"]==mechledger(),"initial public")
    orig=baseline.open("rb") if baseline is not None else None
    with (path/"trace.jsonl").open("rb") as stream:
        for i,line in enumerate(stream,1):
            row=json.loads(line);r=row["record"];z=r["physical"];op=q["commands"].get(str(i-1),q["default"]);action=row["action"];priorE=E
            expected=None;ia=idn=work=0.
            if op=="push":
                expected="reserve" if E<1 else "contact" if not touch() else "accepted"
                if expected=="accepted":
                    ia=-.1;idn=.1;E-=1;H+=.0175;work=.0075;active=True
            elif op=="perturb":
                expected="accepted";idn=.05;work=.00625;Wext+=work;Iext+=idn;active=True
            if expected is not None:
                ck(action is not None and action["kind"]==op and action["reason"]==expected,"admission")
                ck(action["pre"]==last["physical"] and action["post"]==z,"native action witness")
                ck(action["reserve_pre"]==priorE and action["reserve_post"]==E and vecnear(action["force_N"],[ia/dt,0.,0.,idn/dt,0.,0.]) and near(action["work_J"],work),"force and debit")
                vk=action["pre"]["bodies"];wk=action["post"]["bodies"]
                measured=ia*(vk[0]["V"][0]+wk[0]["V"][0])/2+idn*(vk[1]["V"][0]+wk[1]["V"][0])/2
                ck(near(measured,work) and near(z["K"]-last["physical"]["K"],work),"independent work")
                events.append([op,expected])
            else:ck(action is None,"unexpected action")
            va+=ia/2;vd+=idn
            positions[p][0]+=dt*va;positions[cv][0]+=dt*va;positions["donor"][0]+=dt*vd
            ck(r["step"]==i and near(z["t"],i*dt,1e-10),"clock")
            ck(all(r[k]==r0[k] for k in ("recipe","recipe_t","history","topology","loss")),"fixed material topology")
            ck(set(z["pos"])==set(positions) and len(z["bodies"])==2,"identity")
            for name,pos in positions.items():
                err=math.dist(z["pos"][name],pos);maxpos=max(maxpos,err);ck(err<=1e-8,"position")
            for b,m,v in zip(z["bodies"],(2.,1.),(va,vd)):
                ck(near(b["M"],m,1e-12) and vecnear(b["V"],[v,0.]) and near(b["w"],0.) and near(b["angle"],0.),"body motion")
            P=2*va+vd;K=va*va+.5*vd*vd
            ck(vecnear(z["P"],[P,0.]) and near(z["L"],0.) and near(z["K"],K),"mechanics")
            rawK=sum(.5*b["M"]*sum(v*v for v in b["V"])+.5*b["I"]*b["w"]**2 for b in z["bodies"])
            ck(near(rawK,K) and near(rawK,z["K"]),"kinetic readback")
            maxmomentum=max(maxmomentum,abs(z["P"][0]-.3-Iext));ck(maxmomentum<=1e-9,"momentum balance")
            ck(all(v==0. for v in row["boundary_force_N"]) and all(v==0. for a0 in row["boundary_cartesian_N"] for v in a0),"force clearance")
            ck(set(row["ledger"])==set(mechledger()) and all(near(row["ledger"][k],v) for k,v in mechledger().items()),"mechanical ledger")
            ph=row["physiology"];local=touch()
            if i%period==0:
                ck(ph is not None and ph["pre"]==ledger(),"physiology pre")
                take=local and x>0
                if take:x-=1;E+=3;Q+=2
                basal=E>0
                if basal:E-=1;Q+=1;paid+=1
                else:missed+=1
                ck(len(ph["events"])==1,"reaction count");ev=ph["events"][0]
                ck(ev["owner"]==a and ev["intake"]==[[p,take]] and ev["accepted"]==([[p,cv]] if take else []) and ev["converts"]==[[cv,take]] and ev["basal"]==basal and ev["repairs"]==[],"causal physiology")
                ck(ev["obs"]["touch"]=={p:local} and ev["obs"]["reserve_J"]==.025*ph["pre"]["states"][a]["E"],"reaction observation")
                gap=math.dist(z["pos"][p],z["pos"]["donor"])-.5;geo=ev["geometry"]
                ck(near(geo["ports"][p]["geometric"],gap,1e-8) and near(geo["ports"][p]["native"],gap,1e-8) and near(geo["relative_speed"][p],abs(va-vd),1e-8),"geometry")
                ck(ph["post"]==ledger(),"physiology post");signatures.append([x,E,Q,take,basal])
            else:ck(ph is None,"unscheduled reaction")
            ck({k:r[k] for k in ("states","stock")}==ledger() and min(x,E,Q)>=0,"material and chemical balance")
            pub=row["public"];ck(set(pub)=={"reserve_J","touch","velocity_body_m_s"} and pub["reserve_J"]==.025*E and pub["touch"]=={p:local} and vecnear(pub["velocity_body_m_s"],[va,0.]),"local public boundary")
            err=abs(.025*(5*x+E+Q)+rawK+row["ledger"]["actuator_heat_J"]-initial_energy-row["ledger"]["external_work_J"])
            maxenergy=max(maxenergy,err);ck(err<=1e-9,"total energy")
            if orig is not None:ck(canon({k:row[k] for k in ("record","public","physiology")})+b"\n"==orig.readline(),"frozen B1.0 exact regression")
            last=r
    if orig is not None:ck(not orig.read(1),"baseline length");orig.close()
    ck(i==n and paid+missed==120 and len(signatures)==120,"horizon")
    final=load(path/"final.json");ck(final==dict(record=last,public=pub,ledger=row["ledger"]),"final readback")
    result=load(path/"result.json");ck(result["steps"]==n and result["cursor"]==n,"actual native count")
    if active:ck(bool(result["checkpoint_rejected"]) and not (path/"checkpoint.json").exists(),"active checkpoint rejected")
    else:ck(result["checkpoint_rejected"] is None and (path/"checkpoint.json").is_file(),"neutral checkpoint retained")
    return dict(E=E,x=x,Q=Q,paid=paid,missed=missed,events=events,signature=signatures,max_position_error_m=maxpos,max_energy_residual_J=maxenergy,max_momentum_residual_Ns=maxmomentum,steps=n,actuator_heat_J=H,external_work_J=Wext)
def equal(a,b):
    ck(a.stat().st_size==b.stat().st_size,"exact size")
    with a.open("rb") as f,b.open("rb") as g:
        while True:
            x=f.read(1<<20);y=g.read(1<<20);ck(x==y,"exact content")
            if not x:return
def verify(dt,out,baseline):
    cases=matrix(dt);res={}
    for name,q in cases.items():
        origin=baseline/name.removeprefix("neutral-")/"trace.jsonl" if name.startswith("neutral-") else baseline/"accessible/trace.jsonl" if name=="zero" else None
        res[name]=check_case(dt,out/name,q,origin)
    expected={"push":(0,118,13,9,111),"depleted":(0,118,9,5,115),"remote":(0,120,4,4,116),"perturb":(0,118,14,10,110)}
    for k,v in expected.items():ck(tuple(res[k][x] for x in ("E","x","Q","paid","missed"))==v,"frozen terminal oracle")
    for k,ev in {"push":[["push","accepted"]],"depleted":[["push","reserve"],["push","accepted"]],"remote":[["push","contact"]],"perturb":[["perturb","accepted"],["push","contact"]]}.items():ck(res[k]["events"]==ev,"frozen action oracle")
    for name in ("trace.jsonl","initial.json","final.json"):equal(out/"push"/name,out/"replay"/name)
    ck(load(out/"replay/result.json")["observation_purity"],"replay purity")
    d=out/"negative";ck(load(d/"request.json")==negative(dt),"negative request");z=load(d/"result.json");ck(z["steps"]==0 and z["unchanged"] and len(z["reasons"])==7 and all(z["reasons"]),"negative")
    return dict(dt=dt,pass_all=True,steps=sum(v["steps"] for v in res.values()),negative_count=7,cases=res)
def archive(dt,out,target,baseline):
    verdict=verify(dt,out,baseline);target.mkdir();(target/"data").mkdir();aliases={}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
        dest=target/"data"/h
        if dest.exists():equal(p,dest)
        else:shutil.copyfile(p,dest)
        aliases[p.relative_to(out).as_posix()]=dict(source="data/"+h,sha256=h,bytes=p.stat().st_size)
    put(target/"aliases.json",aliases);put(target/"verdict.json",verdict)
    print("B11_VERDICT="+json.dumps(dict(verdict,cases={k:{x:y for x,y in v.items() if x!="signature"} for k,v in verdict["cases"].items()}),sort_keys=True),flush=True)
def readback(dt,target,out,baseline):
    aliases=load(target/"aliases.json");out.mkdir()
    for key,v in aliases.items():
        ck(not Path(key).is_absolute() and ".." not in Path(key).parts and v["source"]=="data/"+v["sha256"],"safe alias")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True);os.link(target/v["source"],dst)
        with dst.open("rb") as f:ck(hashlib.file_digest(f,"sha256").hexdigest()==v["sha256"] and dst.stat().st_size==v["bytes"],"alias content")
    ck({v["source"] for v in aliases.values()}=={p.relative_to(target).as_posix() for p in (target/"data").iterdir()},"coverage")
    ck(verify(dt,out,baseline)==load(target/"verdict.json"),"stored verdict")
    print("B11_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode in ("archive","readback"):(archive if mode=="archive" else readback)(dt,Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
