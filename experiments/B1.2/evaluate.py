"""Independent scalar B1.2 oracle, fresh subprocess orchestration, lossless archive."""
import hashlib,json,math,os,shutil,subprocess,sys
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def put(p,x):p.write_bytes(canon(x)+b"\n")
def load(p):return json.loads(p.read_bytes())
def ck(ok,why):
    if not ok:raise AssertionError(why)
def near(x,y,tol=1e-9):return math.isfinite(x) and abs(x-y)<=tol
def vec(x,y,tol=1e-9):return len(x)==len(y) and all(near(a,b,tol) for a,b in zip(x,y))
def matrix(dt):
    c=dict(schema=1,dt=dt,body=dict(template="port-converter-v1",owner="A",origin_m=[0,0],velocity=[.1,0,0],reserve_quanta=4),environment=dict(donor=dict(position_m=[.5,0],velocity=[.1,0,0],stock_quanta=120)))
    k=round(.04/dt);m=round(.06/dt);end=round(.24/dt)
    def q(w,cmd,cut):return dict(mode="capture",config=c,wear=w,commands=cmd,steps=end,cuts=[cut+1,round(.12/dt)])
    return {"neutral":q(False,{},m),"push":q(False,{str(k):"push"},k),"perturb":q(False,{str(k):"perturb",str(k+1):"push"},k),"wear":q(True,{},m),"wear-push":q(True,{str(m):"push"},m)}
def run(stage,q,out):
    ck(not (stage/"experiments/B1.2/evaluate.py").exists(),"worker isolation")
    subprocess.run([sys.executable,str(stage/"experiments/B1.2/worker.py"),str(out)],input=canon(q),cwd=stage,check=True,timeout=300)
def restore_q(q,cut,cp):return dict(q,mode="restore",cut=cut,checkpoint=cp)
def neg_q(out,dt):
    q=matrix(dt)["push"];k=q["cuts"][0]
    return dict(mode="negative",config=q["config"],wear=q["wear"],cut=k,checkpoint=load(out/"push"/("cut-"+str(k)+".json")))
def execute(dt,mode,stage,out):
    if mode=="capture":
        for name,q in matrix(dt).items():run(stage,q,out/name)
    elif mode=="restore":
        for name,q in matrix(dt).items():
            for cut in q["cuts"]:run(stage,restore_q(q,cut,load(out/name/("cut-"+str(cut)+".json"))),out/(name+"-restore-"+str(cut)))
    elif mode=="negative":run(stage,neg_q(out,dt),out/"negative")
    else:raise ValueError(mode)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def baseline_trace(base,name):
    alias=load(base/"aliases.json")[name+"/trace.jsonl"];p=base/alias["source"]
    ck(alias["source"]=="data/"+alias["sha256"] and digest(p)==alias["sha256"] and p.stat().st_size==alias["bytes"],"baseline alias")
    return p
def check_case(dt,name,q,out,base):
    d=out/name;ck(load(d/"request.json")==q,"capture request");init=load(d/"initial.json");r0=init["record"]
    n=q["steps"];period=round(.02/dt);E=4;Q=0;x=120;H=W=I=0.;va=vd=.1;pos={"AP":[0.,0.],"AC":[-.5,0.],"donor":[.5,0.]};nodes={k:dict(fuel=0,integrity=2,precursor=2,waste=0) for k in ("AC","AP")};signature=[];actions=[];last=r0;receipt=None;maxE=maxP=0.;raw=[]
    def chemistry():return dict(states={"A":dict(E=E,Q=Q,nodes=nodes)},stock=dict(x=x,z=120-x,d=x))
    def led():return dict(actuator_heat_J=H,external_work_J=W,external_impulse_Ns=I)
    def contact():return abs(pos["donor"][0]-pos["AP"][0]-.5)<=1e-8 and abs(va-vd)<=1e-8
    ck({k:r0[k] for k in ("states","stock")}==chemistry() and init["ledger"]==led() and init["receipt"] is None,"initial")
    f=baseline_trace(base,{"neutral":"neutral-accessible","push":"push","perturb":"perturb"}[name]).open("rb") if not q["wear"] else None
    with (d/"trace.jsonl").open("rb") as trace:
        for i,line in enumerate(trace,1):
            raw.append(line)
            if f:ck(line==f.readline(),"frozen B1.1 prefix")
            row=json.loads(line);r=row["record"];z=r["physical"];op=q["commands"].get(str(i-1),"absent");prior=E;ia=ib=work=0.;reason=None
            if op=="push":
                reason="reserve" if E<1 else "contact" if not contact() else "accepted"
                if reason=="accepted":ia=-.1;ib=.1;work=.0075;H+=.0175;E-=1
            elif op=="perturb":reason="accepted";ib=.05;work=.00625;W+=work;I+=ib
            receipt=reason if op=="push" else None
            if reason is None:ck(row["action"] is None,"unexpected action")
            else:
                a=row["action"];ck(a["kind"]==op and a["reason"]==reason and a["pre"]==last["physical"] and a["post"]==z,"action witness")
                ck(a["reserve_pre"]==prior and a["reserve_post"]==E and vec(a["force_N"],[ia/dt,0.,0.,ib/dt,0.,0.]) and near(a["work_J"],work),"force/debit")
                ck(near(z["K"]-last["physical"]["K"],work),"work")
                actions.append([op,reason])
            va+=ia/2;vd+=ib
            for k in ("AP","AC"):pos[k][0]+=dt*va
            pos["donor"][0]+=dt*vd
            ck(r["step"]==i and near(z["t"],i*dt,1e-10),"clock")
            ck(all(r[k]==r0[k] for k in ("recipe","recipe_t","history","topology","loss")),"topology")
            ck(set(z["pos"])==set(pos) and all(vec(z["pos"][k],v,1e-8) for k,v in pos.items()),"position")
            ck(len(z["bodies"])==2,"body count")
            for b,m,v in zip(z["bodies"],(2.,1.),(va,vd)):
                ck(near(b["M"],m,1e-12) and vec(b["V"],[v,0.]) and near(b["w"],0.) and near(b["angle"],0.),"body motion")
            K=sum(.5*b["M"]*sum(v*v for v in b["V"])+.5*b["I"]*b["w"]**2 for b in z["bodies"])
            ck(near(K,z["K"]) and near(K,va*va+.5*vd*vd) and vec(z["P"],[.3+I,0.]) and near(z["L"],0.),"mechanical balance")
            ck(all(v==0. for v in row["boundary_force_N"]) and all(v==0. for g in row["boundary_cartesian_N"] for v in g),"force clear")
            ck(set(row["ledger"])==set(led()) and all(near(row["ledger"][k],v) for k,v in led().items()),"actuation ledger")
            ph=row["physiology"];touch=contact()
            if i%period==0:
                ck(ph is not None and ph["pre"]==chemistry(),"reaction pre")
                take=touch and x>0 and nodes["AP"]["integrity"]>0 and nodes["AP"]["fuel"]==0
                if take:
                    x-=1;Q+=1;nodes["AP"]["fuel"]=1
                    if q["wear"]:nodes["AP"]["integrity"]-=1;nodes["AP"]["waste"]+=1
                transfer=nodes["AP"]["fuel"]==1 and nodes["AC"]["fuel"]==0
                if transfer:nodes["AP"]["fuel"]-=1;nodes["AC"]["fuel"]+=1
                convert=nodes["AC"]["fuel"]==1 and nodes["AC"]["integrity"]>0
                if convert:
                    nodes["AC"]["fuel"]=0;E+=3;Q+=1
                    if q["wear"]:nodes["AC"]["integrity"]-=1;nodes["AC"]["waste"]+=1
                basal=E>0
                if basal:E-=1;Q+=1
                repairs=[]
                for k,node in nodes.items():
                    if node["integrity"]<2:
                        ok=node["precursor"]>0 and E>0;repairs.append([k,ok])
                        if ok:node["precursor"]-=1;node["integrity"]+=1;E-=1;Q+=1
                ck(len(ph["events"])==1,"reaction count");ev=ph["events"][0]
                ck(ev["owner"]=="A" and ev["intake"]==[["AP",take]] and ev["accepted"]==([["AP","AC"]] if transfer else []) and ev["converts"]==[["AC",convert]] and ev["basal"]==basal and ev["repairs"]==repairs,"scalar reaction")
                ck(ev["obs"]==dict(touch={"AP":touch},reserve_J=.025*ph["pre"]["states"]["A"]["E"]),"local reaction")
                ck(ph["post"]==chemistry(),"reaction post")
                signature.append([take,transfer,convert,basal,repairs,E,Q,x,[[k,dict(v)] for k,v in nodes.items()]])
            else:ck(ph is None,"unscheduled reaction")
            ck({k:r[k] for k in ("states","stock")}==chemistry(),"chemical state")
            ck(all(all(type(v)==int and v>=0 for v in node.values()) and sum(node[k] for k in ("integrity","precursor","waste"))==4 for node in nodes.values()),"material inventory")
            ck(set(row["public"])=={"reserve_J","touch","velocity_body_m_s"} and row["public"]["reserve_J"]==.025*E and row["public"]["touch"]=={"AP":touch} and vec(row["public"]["velocity_body_m_s"],[va,0.]),"public boundary")
            error=abs(.025*(4*(sum(v["fuel"] for v in nodes.values())+x)+x+E+Q)+K+H-W-(.025*604+.015))
            maxE=max(maxE,error);maxP=max(maxP,abs(z["P"][0]-.3-I));ck(error<=1e-9 and maxP<=1e-9,"expanded balances")
            if i in q["cuts"]:
                cp=load(d/("cut-"+str(i)+".json"));p=cp["payload"];ck(p["native"]["payload"]["record"]==r and p["ledger"]==row["ledger"] and p["receipt"]==receipt and p["wear"]==q["wear"],"cut witness")
            last=r
    if f:f.close()
    ck(len(raw)==n and len(signature)==12,"complete horizon")
    terminal={"E":E,"Q":Q,"x":x,"nodes":nodes}
    if name=="neutral":ck((E,Q,x)==(28,36,108),"neutral terminal")
    if name=="wear":ck((E,Q,x)==(0,24,116) and all(v==dict(fuel=0,integrity=0,precursor=0,waste=4) for v in nodes.values()),"wear terminal")
    if name=="wear-push":ck((E,Q,x)==(0,18,117) and all(v==dict(fuel=0,integrity=1,precursor=0,waste=3) for v in nodes.values()),"wear active terminal")
    final=load(d/"final.json");ck(final["payload"]["native"]["payload"]["record"]==last and final["payload"]["receipt"]==receipt,"final checkpoint")
    ck(load(d/"result.json")==dict(steps=n,cursor=n,loader_steps=0),"capture count")
    count=n
    for cut in q["cuts"]:
        cp=load(d/("cut-"+str(cut)+".json"));rs=out/(name+"-restore-"+str(cut));ck(load(rs/"request.json")==restore_q(q,cut,cp),"restore request")
        ck(load(rs/"readback.json")==cp and load(rs/"final.json")==final,"exact restore and final")
        ck((rs/"trace.jsonl").read_bytes()==b"".join(raw[cut:]),"exact suffix")
        ck(load(rs/"result.json")==dict(steps=n-cut,cursor=n,loader_steps=0),"restore count")
        count+=n-cut
    return dict(steps=count,restores=2,terminal=terminal,signature=signature,actions=actions,ledger=led(),max_energy_residual=maxE,max_momentum_residual=maxP)
def verify(dt,out,base):
    cases={name:check_case(dt,name,q,out,base) for name,q in matrix(dt).items()}
    d=out/"negative";ck(load(d/"request.json")==neg_q(out,dt),"negative input")
    names={"cursor","config","wear","source","schema","digest","vector","stock","actuator_heat_J","external_work_J","external_impulse_Ns","receipt"}
    res=load(d/"result.json");ck(res["steps"]==0 and set(res["reasons"])==names and all(res["reasons"].values()) and set(load(d/"variants.json"))==names,"negatives")
    steps=sum(v["steps"] for v in cases.values());ck(steps==(2735 if dt==.001 else 5475),"planned steps")
    return dict(dt=dt,steps=steps,restores=10,negative_count=12,pass_all=True,cases=cases)
def archive(dt,out,target,base):
    verdict=verify(dt,out,base);target.mkdir();(target/"data").mkdir();aliases={}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        h=digest(p);dest=target/"data"/h
        if dest.exists():ck(dest.read_bytes()==p.read_bytes(),"alias collision")
        else:shutil.copyfile(p,dest)
        aliases[p.relative_to(out).as_posix()]=dict(source="data/"+h,sha256=h,bytes=p.stat().st_size)
    put(target/"aliases.json",aliases);put(target/"verdict.json",verdict)
    print("B12_VERDICT="+json.dumps(dict(verdict,cases={k:{x:y for x,y in v.items() if x!="signature"} for k,v in verdict["cases"].items()}),sort_keys=True),flush=True)
def readback(dt,target,out,base):
    aliases=load(target/"aliases.json");out.mkdir()
    for key,v in aliases.items():
        ck(not Path(key).is_absolute() and ".." not in Path(key).parts and v["source"]=="data/"+v["sha256"],"alias path")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True);os.link(target/v["source"],dst)
        ck(digest(dst)==v["sha256"] and dst.stat().st_size==v["bytes"],"alias content")
    ck({v["source"] for v in aliases.values()}=={p.relative_to(target).as_posix() for p in (target/"data").iterdir()},"alias coverage")
    ck(verify(dt,out,base)==load(target/"verdict.json"),"stored verdict")
    print("B12_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode in ("archive","readback"):(archive if mode=="archive" else readback)(dt,Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
