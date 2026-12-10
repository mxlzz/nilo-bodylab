"""Independent scalar B2 oracle, fresh subprocess orchestration, lossless archive."""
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
    def node(id,p,role):return dict(id=id,p=p,role=role)
    p=node("P",[0,0],"port");c=node("C",[-.5,0],"converter");r=node("R",[-.5,0],"relay");far=node("C",[-1,0],"converter")
    def t(nodes,edges,links):return dict(schema=1,nodes=nodes,edges=edges,links=links)
    ts={"A":t([p,c],[["P","C"]],[["P","C"]]),
        "B":t([p,c,node("I",[-1,0],"inert")],[["P","C"],["C","I"]],[["P","C"]]),
        "C":t([p,r,far],[["P","R"],["R","C"]],[["P","R"],["R","C"]]),
        "D":t([p,r,far,node("U",[-.5,.5],"inert"),node("V",[-.5,-.5],"inert")],[["P","R"],["R","C"],["R","U"],["R","V"]],[["P","R"],["R","C"]])}
    def q(t,x,w,commands,seconds,cuts):
        cfg=dict(schema=1,dt=dt,template=t,body=dict(owner="A",origin_m=[0,0],velocity=[.1,0,0],reserve_quanta=4),environment=dict(donor=dict(position_m=[.5,0],velocity=[.1,0,0],stock_quanta=x)))
        return dict(mode="capture",config=cfg,wear=w,commands=commands,steps=round(seconds/dt),cuts=cuts)
    m=round(.06/dt);k=round(.04/dt);half=round(.12/dt);rows={}
    for name,t0 in ts.items():
        rows[name+"-finite"]=q(t0,10,False,{},.8,[round(.4/dt)])
        rows[name+"-wear-push"]=q(t0,120,True,{str(m):"push"},.24,[m+1,half])
    rows["A-neutral"]=q(ts["A"],120,False,{},.24,[half])
    rows["A-perturb"]=q(ts["A"],120,False,{str(k):"perturb",str(k+1):"push"},.24,[k+1,half])
    return rows
def run(stage,q,out):
    ck(not (stage/"experiments/B2/evaluate.py").exists(),"worker isolation")
    subprocess.run([sys.executable,str(stage/"experiments/B2/worker.py"),str(out)],input=canon(q),cwd=stage,check=True,timeout=300)
def restore_q(q,cut,cp):return dict(q,mode="restore",cut=cut,checkpoint=cp)
def neg_q(out,dt):
    q=matrix(dt)["A-wear-push"];k=q["cuts"][0]
    return dict(mode="negative",config=q["config"],wear=q["wear"],cut=k,checkpoint=load(out/"A-wear-push"/("cut-"+str(k)+".json")))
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
    cfg=q["config"];t=cfg["template"];roles={"A"+v["id"]:v["role"] for v in t["nodes"]};ids=sorted(roles);port="AP";converter=next(k for k in ids if roles[k]=="converter")
    links=sorted([["A"+u,"A"+v] for u,v in t["links"]]);edges=sorted([sorted(["A"+u,"A"+v]) for u,v in t["edges"]])
    n=q["steps"];period=round(.02/dt);E=4;Q=0;x0=x=cfg["environment"]["donor"]["stock_quanta"];H=W=I=0.;va=vd=.1
    pos={"A"+v["id"]:list(v["p"]) for v in t["nodes"]};pos["donor"]=[.5,0.]
    M=len(ids);C=[sum(pos[k][j] for k in ids)/M for j in (0,1)];inertia=.025*M+sum(math.dist(pos[k],C)**2 for k in ids)
    nodes={k:dict(fuel=0,integrity=2 if roles[k] in ("port","converter") else 0,precursor=2 if roles[k] in ("port","converter") else 0,waste=0) for k in ids}
    signature=[];actions=[];last=r0;receipt=None;maxE=maxP=0.;raw=[]
    def chemistry():return dict(states={"A":dict(E=E,Q=Q,nodes=nodes)},stock=dict(x=x,z=x0-x,d=x))
    def led():return dict(actuator_heat_J=H,external_work_J=W,external_impulse_Ns=I)
    def contact():return abs(pos["donor"][0]-pos[port][0]-.5)<=1e-8 and abs(va-vd)<=1e-8
    topology=dict(owners={k:"A" for k in ids}|{"donor":"environment"},roles={"A":roles},edges={"A":edges},links={"A":links})
    expected_recipe=[dict(key="A",members=[[k,pos[k]] for k in ids],velocity=[.1,0,0]),dict(key="donor",members=[["donor",[.5,0]]],velocity=[.1,0,0])]
    ck(r0["topology"]==topology and r0["recipe"]==expected_recipe and r0["history"]==[] and r0["loss"]==0 and r0["recipe_t"]==0,"initial mapping")
    ck({k:r0[k] for k in ("states","stock")}==chemistry() and init["ledger"]==led() and init["receipt"] is None,"initial ledger")
    ck(set(r0["physical"]["pos"])==set(pos) and all(vec(r0["physical"]["pos"][k],p,1e-8) for k,p in pos.items()),"initial positions")
    ck(vec(r0["physical"]["bodies"][0]["C"],C,1e-8) and near(r0["physical"]["bodies"][0]["I"],inertia,1e-12),"initial COM inertia")
    baselines={"A-finite":("b11","neutral-finite"),"A-neutral":("b12","neutral"),"A-wear-push":("b12","wear-push"),"A-perturb":("b12","perturb")}
    f=baseline_trace(base/baselines[name][0],baselines[name][1]).open("rb") if name in baselines else None
    with (d/"trace.jsonl").open("rb") as trace:
        for i,line in enumerate(trace,1):
            raw.append(line)
            if f:ck(line==f.readline(),"frozen predecessor prefix")
            row=json.loads(line);r=row["record"];z=r["physical"];op=q["commands"].get(str(i-1),"absent");prior=E;ia=ib=work=0.;reason=None
            if op=="push":
                reason="reserve" if E<1 else "contact" if not contact() else "accepted"
                if reason=="accepted":ia=-.1;ib=.1;work=.005*(1+1/M);H+=.025-work;E-=1
            elif op=="perturb":reason="accepted";ib=.05;work=.00625;W+=work;I+=ib
            receipt=reason if op=="push" else None
            if reason is None:ck(row["action"] is None,"unexpected action")
            else:
                ac=row["action"];ck(ac["kind"]==op and ac["reason"]==reason and ac["pre"]==last["physical"] and ac["post"]==z,"action witness")
                ck(ac["reserve_pre"]==prior and ac["reserve_post"]==E and vec(ac["force_N"],[ia/dt,0.,0.,ib/dt,0.,0.]) and near(ac["work_J"],work),"force/debit")
                ck(near(z["K"]-last["physical"]["K"],work),"work");actions.append([op,reason])
            va+=ia/M;vd+=ib
            for k in ids:pos[k][0]+=dt*va
            pos["donor"][0]+=dt*vd
            ck(r["step"]==i and near(z["t"],i*dt,1e-10),"clock")
            ck(all(r[k]==r0[k] for k in ("recipe","recipe_t","history","topology","loss")),"topology")
            ck(set(z["pos"])==set(pos) and all(vec(z["pos"][k],v,1e-8) for k,v in pos.items()),"position")
            ck(len(z["bodies"])==2,"body count")
            for b,m,v,izz,center in zip(z["bodies"],(M,1.),(va,vd),(inertia,.025),([sum(pos[k][j] for k in ids)/M for j in (0,1)],pos["donor"])):
                ck(near(b["M"],m,1e-12) and near(b["I"],izz,1e-12) and vec(b["C"],center,1e-8) and vec(b["V"],[v,0.]) and near(b["w"],0.) and near(b["angle"],0.),"body motion")
            K=sum(.5*b["M"]*sum(v*v for v in b["V"])+.5*b["I"]*b["w"]**2 for b in z["bodies"])
            ck(near(K,z["K"]) and near(K,.5*M*va**2+.5*vd**2) and vec(z["P"],[.1*(M+1)+I,0.]) and near(z["L"],0.),"mechanical balance")
            ck(all(v==0. for v in row["boundary_force_N"]) and all(v==0. for g in row["boundary_cartesian_N"] for v in g),"force clear")
            ck(set(row["ledger"])==set(led()) and all(near(row["ledger"][k],v) for k,v in led().items()),"actuation ledger")
            ph=row["physiology"];touch=contact()
            if i%period==0:
                ck(ph is not None and ph["pre"]==chemistry(),"reaction pre")
                take=touch and x>0 and nodes[port]["integrity"]>0 and nodes[port]["fuel"]==0
                if take:
                    x-=1;Q+=1;nodes[port]["fuel"]=1
                    if q["wear"]:nodes[port]["integrity"]-=1;nodes[port]["waste"]+=1
                frozen={k:v["fuel"] for k,v in nodes.items()}
                transfers=[];used_in=set();used_out=set()
                for u,v in links:
                    if frozen[u]==1 and frozen[v]==0 and u not in used_out and v not in used_in:
                        transfers.append([u,v]);used_out.add(u);used_in.add(v)
                for u,v in transfers:nodes[u]["fuel"]-=1;nodes[v]["fuel"]+=1
                convert=nodes[converter]["fuel"]==1 and nodes[converter]["integrity"]>0
                if convert:
                    nodes[converter]["fuel"]=0;E+=3;Q+=1
                    if q["wear"]:nodes[converter]["integrity"]-=1;nodes[converter]["waste"]+=1
                basal=E>0
                if basal:E-=1;Q+=1
                repairs=[]
                for k,node in nodes.items():
                    if roles[k] in ("port","converter") and node["integrity"]<2:
                        ok=node["precursor"]>0 and E>0;repairs.append([k,ok])
                        if ok:node["precursor"]-=1;node["integrity"]+=1;E-=1;Q+=1
                ck(len(ph["events"])==1,"reaction count");ev=ph["events"][0]
                ck(ev["owner"]=="A" and ev["intake"]==[[port,take]] and ev["accepted"]==transfers and ev["converts"]==[[converter,convert]] and ev["basal"]==basal and ev["repairs"]==repairs,"scalar reaction")
                ck(ev["obs"]==dict(touch={port:touch},reserve_J=.025*ph["pre"]["states"]["A"]["E"]),"local reaction")
                ck(ph["post"]==chemistry(),"reaction post")
                signature.append([take,transfers,convert,basal,repairs,E,Q,x,[[k,dict(v)] for k,v in nodes.items() if roles[k]!="inert"]])
            else:ck(ph is None,"unscheduled reaction")
            ck({k:r[k] for k in ("states","stock")}==chemistry(),"chemical state")
            ck(all(all(type(v)==int and v>=0 for v in node.values()) and sum(node[k] for k in ("integrity","precursor","waste"))==(4 if roles[id0] in ("port","converter") else 0) for id0,node in nodes.items()),"material inventory")
            ck(set(row["public"])=={"reserve_J","touch","velocity_body_m_s"} and row["public"]["reserve_J"]==.025*E and row["public"]["touch"]=={port:touch} and vec(row["public"]["velocity_body_m_s"],[va,0.]),"public boundary")
            error=abs(.025*(4*(sum(v["fuel"] for v in nodes.values())+x)+x+E+Q)+K+H-W-(.025*(5*x0+4)+.005*(M+1)))
            maxE=max(maxE,error);maxP=max(maxP,abs(z["P"][0]-.1*(M+1)-I));ck(error<=1e-9 and maxP<=1e-9,"expanded balances")
            if i in q["cuts"]:
                cp=load(d/("cut-"+str(i)+".json"));p=cp["payload"];ck(p["native"]["payload"]["record"]==r and p["ledger"]==row["ledger"] and p["receipt"]==receipt and p["wear"]==q["wear"] and p["config"]==cfg,"cut witness")
            last=r
    if f:f.close()
    ck(len(raw)==n and len(signature)==round(n*dt/.02),"complete horizon")
    terminal={"E":E,"Q":Q,"x":x,"nodes":nodes}
    if name.endswith("-finite"):ck(E==0 and x==0 and all(v["fuel"]==0 for v in nodes.values()),"finite terminal")
    if name.endswith("-wear-push"):ck(actions==[["push","accepted"]] and near(va,.1-.1/M),"active contrast")
    final=load(d/"final.json");ck(final["payload"]["native"]["payload"]["record"]==last and final["payload"]["receipt"]==receipt,"final checkpoint")
    ck(load(d/"result.json")==dict(steps=n,cursor=n,loader_steps=0),"capture count")
    count=n
    for cut in q["cuts"]:
        cp=load(d/("cut-"+str(cut)+".json"));rs=out/(name+"-restore-"+str(cut));ck(load(rs/"request.json")==restore_q(q,cut,cp),"restore request")
        ck(load(rs/"readback.json")==cp and load(rs/"final.json")==final,"exact restore and final")
        ck((rs/"trace.jsonl").read_bytes()==b"".join(raw[cut:]),"exact suffix")
        ck(load(rs/"result.json")==dict(steps=n-cut,cursor=n,loader_steps=0),"restore count")
        count+=n-cut
    return dict(steps=count,restores=len(q["cuts"]),terminal=terminal,signature=signature,actions=actions,ledger=led(),mass=M,inertia=inertia,body_velocity=va,max_energy_residual=maxE,max_momentum_residual=maxP)
def verify(dt,out,base):
    cases={name:check_case(dt,name,q,out,base) for name,q in matrix(dt).items()}
    for suffix in ("-finite","-wear-push"):
        b,c,d=[cases[k+suffix] for k in ("B","C","D")]
        ck(b["signature"][0][2] and not c["signature"][0][2] and c["signature"][1][2],"first conversion contrast")
        ck(b["signature"]!=c["signature"] and c["signature"]==d["signature"],"transport and held-out composition")
        ck(b["mass"]==c["mass"]==3 and d["mass"]==5 and near(b["inertia"],c["inertia"],1e-12),"matched geometry")
    ck(near(cases["A-wear-push"]["body_velocity"],.05) and near(cases["B-wear-push"]["body_velocity"],.1-.1/3) and near(cases["D-wear-push"]["body_velocity"],.08),"mass contrast")
    d=out/"negative";ck(load(d/"request.json")==neg_q(out,dt),"negative input")
    names={"duplicate","disconnected","overlap","edge","path","extra-port","role","off-axis","donor","initial-stock","owner","unknown","command","template","config","restore-owner","cursor","schema","source","digest","vector","stock","ledger","recipe","receipt"}
    res=load(d/"result.json");variants=load(d/"variants.json");ck(res["steps"]==0 and res["invalid_initial_allocations"]==0 and set(res["reasons"])==names and all(res["reasons"].values()) and set(variants)==names,"negatives")
    original=neg_q(out,dt);cfg=original["config"];cp=original["checkpoint"]
    ck(variants["command"]=={"command":True} and variants["cursor"]["cursor"]==original["cut"]+1 and variants["digest"]["checkpoint"]["sha256"]=="0"*64,"negative identity")
    for k in ("duplicate","disconnected","overlap","edge","path","extra-port","role","off-axis","donor","initial-stock","owner","unknown"):
        ck(variants[k]["config"]!=cfg and variants[k]["wear"]==original["wear"],"invalid config witness")
    for k in ("template","config","restore-owner"):ck(variants[k]["config"]!=cfg and variants[k]["checkpoint"]==cp,"wrong binding witness")
    for k in ("schema","source","vector","stock","ledger","recipe","receipt"):ck(variants[k]["checkpoint"]!=cp and variants[k]["config"]==cfg,"altered checkpoint witness")
    steps=sum(v["steps"] for v in cases.values());restores=sum(v["restores"] for v in cases.values());ck(steps==(7875 if dt==.001 else 15755) and restores==15,"planned steps")
    return dict(dt=dt,steps=steps,restores=restores,negative_count=25,pass_all=True,cases=cases)
def archive(dt,out,target,base):
    verdict=verify(dt,out,base);target.mkdir();(target/"data").mkdir();aliases={}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        h=digest(p);dest=target/"data"/h
        if dest.exists():ck(dest.read_bytes()==p.read_bytes(),"alias collision")
        else:shutil.copyfile(p,dest)
        aliases[p.relative_to(out).as_posix()]=dict(source="data/"+h,sha256=h,bytes=p.stat().st_size)
    put(target/"aliases.json",aliases);put(target/"verdict.json",verdict)
    print("B2_VERDICT="+json.dumps(dict(verdict,cases={k:{x:y for x,y in v.items() if x!="signature"} for k,v in verdict["cases"].items()}),sort_keys=True),flush=True)
def readback(dt,target,out,base):
    aliases=load(target/"aliases.json");out.mkdir()
    for key,v in aliases.items():
        ck(not Path(key).is_absolute() and ".." not in Path(key).parts and v["source"]=="data/"+v["sha256"],"alias path")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True);os.link(target/v["source"],dst)
        ck(digest(dst)==v["sha256"] and dst.stat().st_size==v["bytes"],"alias content")
    ck({v["source"] for v in aliases.values()}=={p.relative_to(target).as_posix() for p in (target/"data").iterdir()},"alias coverage")
    ck(verify(dt,out,base)==load(target/"verdict.json"),"stored verdict")
    print("B2_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode in ("archive","readback"):(archive if mode=="archive" else readback)(dt,Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
