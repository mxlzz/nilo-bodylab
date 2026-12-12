"""Independent scalar population oracle, isolated processes and measured scaling."""
import copy,hashlib,itertools,json,math,os,statistics,subprocess,sys
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def put(p,x):p.write_bytes(canon(x)+b"\n")
def load(p):return json.loads(p.read_bytes())
def ck(x,msg):
    if not x:raise AssertionError(msg)
def near(a,b,tol=1e-9):return math.isfinite(a) and abs(a-b)<=tol
def vec(a,b,tol=1e-9):return len(a)==len(b) and all(near(x,y,tol) for x,y in zip(a,b))
def node(id,p,role):return dict(id=id,p=p,role=role)
def direct():
    return dict(schema=1,nodes=[node("P",[0,0],"port"),node("C",[-.5,0],"converter")],edges=[["P","C"]],links=[["P","C"]])
def relay():
    return dict(schema=1,nodes=[node("P",[0,0],"port"),node("R",[-.5,0],"relay"),node("C",[-1,0],"converter")],edges=[["P","R"],["R","C"]],links=[["P","R"],["R","C"]])
def body(a,t,p,sign,E=0):return dict(owner=a,template=t,origin_m=p,sign=sign,velocity=[.1,0,0],reserve_quanta=E)
def donor(k,p,x):return dict(id=k,position_m=p,velocity=[.1,0,0],stock_quanta=x)
def config(b,d,p,dt=.001):return dict(schema=1,dt=dt,instances=b,donors=d,priority=p)
def request(c,steps,cuts=()):return dict(config=c,steps=steps,cuts=list(cuts),wear=False,mode="sample")
def matrix(base):
    m={}
    for N in (2,16,64,128):
        bs=[];ds=[]
        for j in range(N//2):
            a=f"K{j:03d}A";b=f"K{j:03d}B";y=4.*j
            bs += [body(a,direct(),[-.5,y],1),body(b,direct(),[.5,y],-1)]
            ds.append(donor(f"D{j:03d}",[0.,y],100))
        m[f"scale-{N}"]=request(config(bs,ds,[b["owner"] for b in bs]),1000,(500,) if N==64 else ())
    for res,dt in (("coarse",.001),("fine",.0005)):
        c=load(base/res/"heldout/request.json")["config"]
        d=copy.deepcopy(c["donor"]);d["id"]="donor"
        m["overlap-"+res]=request(config(c["instances"],[d],c["priority"],dt),round(.24/dt))
    for remote in (False,True):
        c=config([body("A",direct(),[-.5,0],1),body("B",relay(),[.5,0],-1),body("C",direct(),[-1.5 if remote else -.5,4],1)],[donor("D0",[0,0],3),donor("D1",[0,4],2)],["B","A","C"])
        m["remote" if remote else "local"]=request(c,240,() if remote else (80,))
    return m
def call(stage,q,out):
    ck(not (stage/"experiments/B5/scale_evaluate.py").exists(),"worker isolation")
    subprocess.run([sys.executable,str(stage/"experiments/B5/scale_worker.py"),str(out)],input=canon(q),cwd=stage,check=True,timeout=300)
def restoreq(q,k,cp):return dict(q,mode="restore",cut=k,checkpoint=cp)
def run(stage,out,base):
    for name,q in matrix(base).items():
        call(stage,q,out/name)
        if name.startswith("scale-"):
            for i in range(3):call(stage,dict(q,mode="plain"),out/(name+"-plain-"+str(i)))
        for k in q["cuts"]:
            cp=load(out/name/("cut-"+str(k)+".json"))
            call(stage,restoreq(q,k,cp),out/(name+"-restore-"+str(k)))
    q=matrix(base)["local"];k=q["cuts"][0]
    call(stage,dict(q,mode="negative",cut=k,checkpoint=load(out/"local"/("cut-"+str(k)+".json"))),out/"negative")
def verify_case(q,d,base,name):
    ck(load(d/"request.json")==q,"request")
    c=q["config"];dt=c["dt"];period=round(.02/dt);positions={};owners={};roles={};links={};states={};stocks={};signs={};groups={};initialE={};initialX={}
    for b in sorted(c["instances"],key=lambda b:b["owner"]):
        a=b["owner"];t=b["template"];sign=b["sign"];signs[a]=sign;ns={};groups[a]=[]
        for n in sorted(t["nodes"],key=lambda n:n["id"]):
            k=a+n["id"];positions[k]=[b["origin_m"][0]+sign*n["p"][0],b["origin_m"][1]+n["p"][1]]
            owners[k]=a;ns[k]=n["role"];groups[a].append(k)
        roles[a]=ns;links[a]=sorted([[a+u,a+v] for u,v in t["links"]])
        states[a]=dict(E=b["reserve_quanta"],Q=0,nodes={k:dict(fuel=0,integrity=2 if r in ("port","converter") else 0,precursor=2 if r in ("port","converter") else 0,waste=0) for k,r in ns.items()});initialE[a]=b["reserve_quanta"]
    for x in sorted(c["donors"],key=lambda d:d["id"]):
        k=x["id"];positions[k]=x["position_m"];owners[k]="environment";groups[k]=[k];stocks[k]=dict(x=x["stock_quanta"],z=0,d=x["stock_quanta"]);initialX[k]=x["stock_quanta"]
    association={}
    for a in roles:
        ds=[k for k in stocks if abs(math.dist(positions[a+"P"],positions[k])-.5)<=1e-8]
        ck(len(ds)<=1,"ambiguous fixture");association[a]=ds[0] if ds else None
    allowed={frozenset((a,b)) for a,b in itertools.combinations(positions,2) if abs(math.dist(positions[a],positions[b])-.5)<=1e-8}
    P0=.1*len(positions);L0=-.1*sum(p[1] for p in positions.values());K0=.005*len(positions)
    maxerr=maxP=maxE=0.
    def physical(z,i):
        nonlocal maxerr,maxP
        ck(near(z["t"],i*dt,1e-10) and set(z["pos"])==set(positions) and len(z["bodies"])==len(groups),"physical mapping/time")
        err=max(math.dist(z["pos"][k],[p[0]+.1*i*dt,p[1]]) for k,p in positions.items());maxerr=max(maxerr,err);ck(err<=1e-8,"free flight")
        for g,b in zip(groups,z["bodies"]):
            ns=groups[g];m=len(ns);C=[sum(positions[k][j] for k in ns)/m for j in (0,1)];I=.025*m+sum(math.dist(positions[k],C)**2 for k in ns)
            ck(near(b["M"],m,1e-12) and near(b["I"],I,1e-12) and vec(b["C"],[C[0]+.1*i*dt,C[1]],1e-8) and vec(b["V"],[.1,0]) and near(b["w"],0) and near(b["angle"],0),"group mass/inertia/free flight")
            ck(vec(b["P"],[.1*m,0]) and near(b["K"],.005*m),"group momentum/energy")
        maxP=max(maxP,math.dist(z["P"],[P0,0]));ck(vec(z["P"],[P0,0],1e-8) and near(z["L"],L0,1e-8) and near(z["K"],K0,1e-9),"global P/L/K")
        ck(all(frozenset(x["names"]) in allowed and abs(x["dist"])<=1e-8 for x in z["contacts"]),"unintended contact")
    def chemistry_units(s):return 4*sum(n["fuel"] for n in s["nodes"].values())+s["E"]+s["Q"]
    def check_energy():
        nonlocal maxE
        for k,x in stocks.items():
            aa=[a for a,v in association.items() if v==k]
            resid=.025*(4*x["x"]+x["d"]+sum(chemistry_units(states[a]) for a in aa)-5*initialX[k]-sum(initialE[a] for a in aa))
            maxE=max(maxE,abs(resid));ck(abs(resid)<=1e-9,"local resource energy")
        for a,k in association.items():
            if k is None:ck(chemistry_units(states[a])==initialE[a],"isolated energy")
    def check_public(z,p):
        ck(set(p)==set(states),"public owners")
        contacts={a for x in z["contacts"] for a,b in [(owners[x["names"][0]],owners[x["names"][1]]),(owners[x["names"][1]],owners[x["names"][0]])] if a!=b and a in states and b in states}
        for a,r in p.items():
            ck(set(r)=={"reserve_J","touch","velocity_body_m_s","body_touch"} and r["reserve_J"]==.025*states[a]["E"] and r["touch"]=={a+"P":association[a] is not None} and r["body_touch"]==(a in contacts) and vec(r["velocity_body_m_s"],[.1*signs[a],0]),"local public boundary")
    def checkpoint(p,i):
        cp=load(p);x=cp["payload"]
        ck(cp["sha256"]==hashlib.sha256(canon(x)).hexdigest() and x["cursor"]==i and x["config"]==c and x["owners"]==owners and x["states"]==states and x["stocks"]==stocks,"checkpoint ledger/binding")
        physical(x["physical"],i);return cp
    initial=checkpoint(d/"initial.json",0)
    counts={a:[0,0,0] for a in roles}
    baseline=None
    if name.startswith("overlap-"):
        res=name.split("-",1)[1];baseline=[json.loads(x) for x in (base/res/"heldout/trace.jsonl").read_bytes().splitlines()]
    rows=0
    with (d/"rounds.jsonl").open() as f:
        for line in f:
            row=json.loads(line);rows+=1;i=rows*period;ck(row["cursor"]==i,"round cursor")
            physical(row["physical"],i);ck([e["owner"] for e in row["events"]]==c["priority"],"reaction order")
            for a,ev in zip(c["priority"],row["events"]):
                p=a+"P";k=association[a];st=states[a];ns=st["nodes"];cc=next(n for n,r in roles[a].items() if r=="converter")
                ck(ev["donor"]==k and ev["obs"]==dict(touch={p:k is not None},reserve_J=.025*st["E"]),"actual local admission")
                take=k is not None and stocks[k]["x"]>0 and ns[p]["fuel"]==0
                if take:
                    ns[p]["fuel"]=1;st["Q"]+=1;stocks[k]["x"]-=1;stocks[k]["d"]-=1;stocks[k]["z"]+=1
                g=ev["geometry"]["links"];ck([x["edge"] for x in g]==links[a] and all(near(x["native"],0,1e-8) and near(x["geometric"],0,1e-8) for x in g),"transport geometry")
                fuel={n:v["fuel"] for n,v in ns.items()};trans=[];used_out=set();used_in=set()
                for u,v in links[a]:
                    if fuel[u] and not fuel[v] and u not in used_out and v not in used_in:trans.append([u,v]);used_out.add(u);used_in.add(v)
                for u,v in trans:ns[u]["fuel"]-=1;ns[v]["fuel"]+=1
                conv=ns[cc]["fuel"]==1
                if conv:ns[cc]["fuel"]=0;st["E"]+=3;st["Q"]+=1
                basal=st["E"]>0
                if basal:st["E"]-=1;st["Q"]+=1
                ck(ev["intake"]==[[p,take]] and ev["accepted"]==trans and ev["converts"]==[[cc,conv]] and ev["basal"]==basal and ev["repairs"]==[],"scalar physiology")
                counts[a]=[x+int(y) for x,y in zip(counts[a],(take,conv,basal))]
            ck(row["states"]==states and row["stocks"]==stocks,"exact state and stock recurrence")
            check_energy();check_public(row["physical"],row["public"])
            if baseline is not None:
                old=baseline[i-1]
                ck(canon(row["physical"])==canon(old["record"]["physical"]) and row["states"]==old["record"]["states"] and row["stocks"]["donor"]==old["record"]["stock"] and canon(row["public"])==canon(old["public"]),"exact B5 predecessor projection")
    ck(rows==q["steps"]//period,"round coverage");final=checkpoint(d/"final.json",q["steps"])
    if name.startswith("scale-"):
        ck(all(v==[50,50,50] for v in counts.values()) and all(s["E"]==100 and s["Q"]==150 for s in states.values()) and all(x==dict(x=0,d=0,z=100) for x in stocks.values()),"V06 reference endpoint")
    if name=="remote":ck(stocks["D1"]==dict(x=2,d=2,z=0),"remote stock unchanged")
    if baseline is not None:
        old=load(base/name.split("-",1)[1]/"heldout/final.json")["payload"]["native"]["payload"]["record"]
        ck(canon(final["payload"]["physical"])==canon(old["physical"]) and final["payload"]["states"]==old["states"] and final["payload"]["stocks"]["donor"]==old["stock"],"final predecessor projection")
    r=load(d/"result.json");ck(r["steps"]==q["steps"] and r["loader_steps"]==0 and r["nbody"]==len(groups)+1 and r["ngeom"]==len(positions),"actual native counts")
    ck(all(math.isfinite(r[k]) and r[k]>0 for k in ("build_s","loop_s")),"timings")
    return dict(steps=r["steps"],rounds=rows,final=final["sha256"],max_position_error=maxerr,max_momentum_error=maxP,max_chemical_energy_error=maxE,counts=counts,terminal_stocks=stocks,loop_s=r["loop_s"],build_s=r["build_s"])
def verify(out,base):
    summaries={};total=0;perf={}
    for name,q in matrix(base).items():
        d=out/name;s=verify_case(q,d,base,name);total+=s["steps"];summaries[name]=s
        if name.startswith("scale-"):
            times=[];builds=[]
            for j in range(3):
                p=out/(name+"-plain-"+str(j));r=load(p/"result.json")
                ck(load(p/"request.json")==dict(q,mode="plain") and r["steps"]==q["steps"] and r["loader_steps"]==0,"plain request/count")
                ck((p/"final.json").read_bytes()==(d/"final.json").read_bytes() and (p/"initial.json").read_bytes()==(d/"initial.json").read_bytes() and (p/"rounds.jsonl").stat().st_size==0,"plain/sampled exact")
                ck(all(math.isfinite(r[k]) and r[k]>0 for k in ("build_s","loop_s")) and len(r["hardware"]["affinity"])==1,"single CPU timing")
                times.append(r["loop_s"]);builds.append(r["build_s"]);total+=r["steps"]
            perf[name]=dict(samples_s=times,build_s=builds,min_s=min(times),median_s=statistics.median(times),max_s=max(times),realtime=1/statistics.median(times),sampled_s=s["loop_s"])
        for k in q["cuts"]:
            p=out/(name+"-restore-"+str(k));r=load(p/"result.json");cp=d/("cut-"+str(k)+".json")
            ck(load(p/"request.json")==restoreq(q,k,load(cp)),"restore request")
            ck(r["loader_steps"]==0 and r["steps"]==q["steps"]-k,"restore steps")
            ck((p/"readback.json").read_bytes()==cp.read_bytes() and (p/"initial.json").read_bytes()==cp.read_bytes() and (p/"final.json").read_bytes()==(d/"final.json").read_bytes(),"exact restore bytes")
            suffix=(d/"rounds.jsonl").read_bytes().splitlines(keepends=True)[k//round(.02/q["config"]["dt"]):]
            ck(b"".join(suffix)==(p/"rounds.jsonl").read_bytes(),"exact suffix")
            total+=r["steps"]
    neg=out/"negative";r=load(neg/"result.json");variants=load(neg/"variants.json")
    expected={"duplicate-owner","duplicate-donor","namespace","overlap","priority","velocity","ambiguous","cursor","config","digest","vector","stock","inventory"}
    ck(set(variants)==set(r["reasons"])==expected and r["steps"]==r["invalid_initial_allocations"]==0,"negative coverage")
    ck("ambiguous donor contact" in r["reasons"]["ambiguous"] and "vector finite" in r["reasons"]["vector"] and "material inventory" in r["reasons"]["inventory"],"negative cause")
    ck(total==17860,"native step total")
    result=dict(correctness_pass=True,performance_pass=perf["scale-64"]["median_s"]<=1.,steps=total,negatives=len(expected),restores=2,cases=summaries,performance=perf)
    put(out/"verdict.json",result)
    print("B5_SCALE_VERDICT="+json.dumps({k:v for k,v in result.items() if k!="cases"},sort_keys=True),flush=True)
    return result
if __name__=="__main__":
    mode=sys.argv[1];stage,out,base=(Path(x).resolve() for x in sys.argv[2:])
    if mode=="run":run(stage,out,base)
    elif mode=="verify":verify(out,base)
    else:raise ValueError("mode")
