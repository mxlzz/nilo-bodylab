"""Independent scalar B3 oracle, fresh subprocess orchestration, lossless archive."""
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
    A=dict(schema=1,nodes=[p,c],edges=[["P","C"]],links=[["P","C"]])
    C=dict(schema=1,nodes=[p,r,far],edges=[["P","R"],["R","C"]],links=[["P","R"],["R","C"]])
    D=dict(schema=1,nodes=[p,r,far,node("U",[-.5,.5],"inert"),node("V",[-.5,-.5],"inert")],edges=[["P","R"],["R","C"],["R","U"],["R","V"]],links=[["P","R"],["R","C"]])
    def q(t,E,x,w,dev,raw_gap,donor_gap,end,cuts,cmd=None):
        raw=None if raw_gap is None else dict(id="G",anchor="AC",position_m=[next(v["p"][0] for v in t["nodes"] if v["id"]=="C")-raw_gap,0],velocity=[.1,0,0])
        cfg=dict(schema=1,dt=dt,template=t,body=dict(owner="A",origin_m=[0,0],velocity=[.1,0,0],reserve_quanta=E),environment=dict(donor=dict(position_m=[donor_gap,0],velocity=[.1,0,0],stock_quanta=x)),development=dict(enabled=dev,raw=raw))
        return dict(mode="capture",config=cfg,wear=w,commands={} if cmd is None else {str(round(cmd/dt)):"push"},steps=round(end/dt),cuts=[round(c/dt) for c in cuts])
    return {"fixed":q(A,4,12,True,False,.5,.5,.4,[.02,.2]),
            "plastic":q(A,4,12,True,True,.5,.5,.4,[.02,.2]),
            "remote-raw":q(A,4,12,True,True,1.5,.5,.4,[.02,.2]),
            "relay-push":q(C,4,12,False,True,.5,.5,.24,[.02,.06+dt],.06),
            "deprived":q(A,0,0,True,True,.5,.5,.24,[.12]),
            "recover":q(A,0,3,False,False,None,.5,.12,[.06]),
            "remote-donor":q(A,0,3,False,False,None,1.5,.12,[.06]),
            "b2-control":q(D,4,120,True,False,None,.5,.24,[.06+dt,.12],.06)}
def run(stage,q,out):
    ck(not (stage/"experiments/B3/evaluate.py").exists(),"worker isolation")
    subprocess.run([sys.executable,str(stage/"experiments/B3/worker.py"),str(out)],input=canon(q),cwd=stage,check=True,timeout=300)
def restore_q(q,cut,cp):return dict(q,mode="restore",cut=cut,checkpoint=cp)
def neg_q(out,dt):
    q=matrix(dt)["plastic"];k=q["cuts"][0]
    return dict(mode="negative",config=q["config"],wear=q["wear"],cut=k,checkpoint=load(out/"plastic"/("cut-"+str(k)+".json")))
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
def trap(E,nodes,port,converter):
    return E==0 and (nodes[converter]["integrity"]==0 or (nodes[port]["integrity"]==0 and not any(v["fuel"] for v in nodes.values())))
def reach(E,nodes,stock,roles,links,wear,remaining_growth):
    # Independent optimistic primitive graph; Q and waste determined by conservation.
    ids=sorted(k for k in roles if roles[k]!="inert");index={k:i for i,k in enumerate(ids)}
    p=next(index[k] for k in ids if roles[k]=="port");c=next(index[k] for k in ids if roles[k]=="converter")
    arcs=[(index[u],index[v]) for u,v in links];w=int(wear)
    start=(E,stock,int(remaining_growth),tuple((nodes[k]["fuel"],nodes[k]["integrity"],nodes[k]["precursor"]) for k in ids))
    def closed(s):
        e,x,g,ns=s;return e==0 and (ns[c][1]==0 or (ns[p][1]==0 and not any(z[0] for z in ns)))
    def successors(s,refill=False):
        e,x,g,ns=s;out=[]
        def modify(i,df=0,di=0,dm=0):
            a=list(ns);f,I,m=a[i];a[i]=(f+df,I+di,m+dm);return tuple(a)
        f,I,m=ns[p]
        if x and not f and I:out.append((e,x-1,g,modify(p,1,-w)))
        for u,v in arcs:
            if ns[u][0] and not ns[v][0]:
                a=list(modify(u,-1));f,I,m=a[v];a[v]=(f+1,I,m);out.append((e,x,g,tuple(a)))
        f,I,m=ns[c]
        if f and I:out.append((e+3,x,g,modify(c,-1,-w)))
        if e:
            out.append((e-1,x,g,ns)) # basal or paid actuation, same useful-energy decrement
            for i in (p,c):
                f,I,m=ns[i]
                if I<2 and m:out.append((e-1,x,g,modify(i,0,1,-1)))
            if e>=2 and g:out.append((e-2,x,0,ns))
        if refill:out.append((e,x+1,g,ns))
        return out
    seen={start};todo=[start];positive=False;edges=0
    energy0=4*(stock+sum(z[0] for z in start[3]))+E
    while todo:
        s=todo.pop();e,x,g,ns=s;positive|=e>0
        ck(e>=0 and x>=0 and g in (0,1) and all(0<=f<=1 and 0<=I<=2 and m>=0 for f,I,m in ns),"reach state")
        ck(4*(x+sum(z[0] for z in ns))+e<=energy0,"reach energetic upper bound")
        nxt=successors(s);edges+=len(nxt)
        if closed(s):ck(all(closed(v) for v in successors(s,True)),"trap closure including refill")
        for v in nxt:
            if v not in seen:seen.add(v);todo.append(v);ck(len(seen)<=200000,"reach cap")
    ck(not closed(start) or not positive,"closed trap")
    return dict(states=len(seen),edges=edges,positive_reserve=positive,trap=closed(start))
def check_case(dt,name,q,out,base):
    d=out/name;ck(load(d/"request.json")==q,"capture request");init=load(d/"initial.json");r0=init["record"]
    cfg=q["config"];t=cfg["template"];dev=cfg["development"];raw=dev["raw"];rawid=raw["id"] if raw else None
    roles={"A"+v["id"]:v["role"] for v in t["nodes"]};ids=sorted(roles);port="AP";converter=next(k for k in ids if roles[k]=="converter")
    links=sorted([["A"+u,"A"+v] for u,v in t["links"]]);edges=sorted([sorted(["A"+u,"A"+v]) for u,v in t["edges"]])
    n=q["steps"];period=round(.02/dt);E0=E=cfg["body"]["reserve_quanta"];Q=0;x0=x=cfg["environment"]["donor"]["stock_quanta"];H=W=I=0.;va=vd=.1
    pos={"A"+v["id"]:list(v["p"]) for v in t["nodes"]};pos["donor"]=list(cfg["environment"]["donor"]["position_m"])
    if raw:pos[rawid]=list(raw["position_m"])
    total=len(pos);grown=False;history=[];recipe_t=0.
    nodes={k:dict(fuel=0,integrity=2 if roles[k] in ("port","converter") else 0,precursor=2 if roles[k] in ("port","converter") else 0,waste=0) for k in ids}
    signature=[];actions=[];growth_signature=[];last=r0;receipt=None;maxE=maxP=0.;trace_rows=[];first_trap=None;served=0;missed=0;recovered=False
    def chemistry():return dict(states={"A":dict(E=E,Q=Q,nodes=nodes)},stock=dict(x=x,z=x0-x,d=x))
    def led():return dict(actuator_heat_J=H,external_work_J=W,external_impulse_Ns=I)
    def contact():return abs(pos["donor"][0]-pos[port][0]-.5)<=1e-8 and abs(va-vd)<=1e-8
    def topology():
        owners={k:"A" for k in ids}|{"donor":"environment"}
        if raw and not grown:owners[rawid]="environment"
        return dict(owners=owners,roles={"A":roles},edges={"A":edges},links={"A":links})
    def groups():return [("A",ids,va)]+([("raw:"+rawid,[rawid],.1)] if raw and not grown else [])+[("donor",["donor"],vd)]
    def recipe():
        return [dict(key=k,members=[[j,list(pos[j])] for j in members],velocity=[v,0,0]) for k,members,v in groups()]
    expected_recipe=recipe()
    def physical(z,i):
        ck(near(z["t"],i*dt,1e-10),"clock")
        ck(set(z["pos"])==set(pos) and all(vec(z["pos"][k],v,1e-8) for k,v in pos.items()),"position")
        gs=groups();ck(len(z["bodies"])==len(gs),"body count")
        for b,(_,members,v) in zip(z["bodies"],gs):
            m=len(members);C=[sum(pos[k][j] for k in members)/m for j in (0,1)];izz=.025*m+sum(math.dist(pos[k],C)**2 for k in members)
            ck(near(b["M"],m,1e-12) and near(b["I"],izz,1e-12) and vec(b["C"],C,1e-8) and vec(b["V"],[v,0.]) and near(b["w"],0.) and near(b["angle"],0.),"body motion")
        K=sum(.5*len(members)*v*v for _,members,v in gs)
        ck(near(z["K"],K) and vec(z["P"],[.1*total+I,0.]) and near(z["L"],0.),"mechanical balance")
        return K
    ck(r0["topology"]==topology() and r0["recipe"]==expected_recipe and r0["history"]==[] and r0["loss"]==0 and r0["recipe_t"]==0,"initial mapping")
    ck({k:r0[k] for k in ("states","stock")}==chemistry() and init["ledger"]==led() and init["receipt"] is None,"initial ledger");physical(r0["physical"],0)
    f=baseline_trace(base,"D-wear-push").open("rb") if name=="b2-control" else None
    with (d/"trace.jsonl").open("rb") as trace:
        for i,line in enumerate(trace,1):
            trace_rows.append(line);row=json.loads(line);r=row["record"];z=r["physical"];op=q["commands"].get(str(i-1),"absent");prior=E;ia=ib=work=0.;reason=None;M=len(ids)
            if f:ck(canon({k:v for k,v in row.items() if k!="growth"})+b"\n"==f.readline(),"B2 exact prefix")
            if op=="push":
                ck(not raw or grown,"raw actuator domain")
                reason="reserve" if E<1 else "contact" if not contact() else "accepted"
                if reason=="accepted":ia=-.1;ib=.1;work=.005*(1+1/M);H+=.025-work;E-=1
            receipt=reason if op=="push" else None
            if reason is None:ck(row["action"] is None,"unexpected action")
            else:
                ac=row["action"];ck(ac["kind"]==op and ac["reason"]==reason and ac["pre"]==last["physical"] and ac["post"]==z,"action witness")
                ck(ac["reserve_pre"]==prior and ac["reserve_post"]==E and vec(ac["force_N"],[ia/dt,0.,0.,ib/dt,0.,0.]) and near(ac["work_J"],work),"force/debit")
                ck(near(z["K"]-last["physical"]["K"],work),"work");actions.append([op,reason])
            va+=ia/M;vd+=ib
            for k in ids:pos[k][0]+=dt*va
            if raw and not grown:pos[rawid][0]+=dt*.1
            pos["donor"][0]+=dt*vd
            ck(r["step"]==i,"cursor")
            ck(all(v==0. for v in row["boundary_force_N"]) and all(v==0. for g in row["boundary_cartesian_N"] for v in g),"force clear")
            ck(set(row["ledger"])==set(led()) and all(near(row["ledger"][k],v) for k,v in led().items()),"actuation ledger")
            ph=row["physiology"];touch=contact();ge=row["growth"]
            if i%period==0:
                ck(ph is not None and ph["pre"]==chemistry(),"reaction pre")
                take=touch and x>0 and nodes[port]["integrity"]>0 and nodes[port]["fuel"]==0
                if take:
                    x-=1;Q+=1;nodes[port]["fuel"]=1
                    if q["wear"]:nodes[port]["integrity"]-=1;nodes[port]["waste"]+=1
                frozen={k:v["fuel"] for k,v in nodes.items()};transfers=[];used_in=set();used_out=set()
                for u,v in links:
                    if frozen[u]==1 and frozen[v]==0 and u not in used_out and v not in used_in:transfers.append([u,v]);used_out.add(u);used_in.add(v)
                for u,v in transfers:nodes[u]["fuel"]-=1;nodes[v]["fuel"]+=1
                convert=nodes[converter]["fuel"]==1 and nodes[converter]["integrity"]>0
                if convert:
                    nodes[converter]["fuel"]=0;E+=3;Q+=1
                    if q["wear"]:nodes[converter]["integrity"]-=1;nodes[converter]["waste"]+=1
                basal=E>0
                if basal:E-=1;Q+=1;served+=1
                else:missed+=1
                repairs=[]
                for k in sorted(nodes):
                    node=nodes[k]
                    if roles[k] in ("port","converter") and node["integrity"]<2:
                        ok=node["precursor"]>0 and E>0;repairs.append([k,ok])
                        if ok:node["precursor"]-=1;node["integrity"]+=1;E-=1;Q+=1
                ck(len(ph["events"])==1,"reaction count");ev=ph["events"][0]
                ck(ev["owner"]=="A" and ev["intake"]==[[port,take]] and ev["accepted"]==transfers and ev["converts"]==[[converter,convert]] and ev["basal"]==basal and ev["repairs"]==repairs,"scalar reaction")
                ck(ev["obs"]==dict(touch={port:touch},reserve_J=.025*ph["pre"]["states"]["A"]["E"]),"local reaction")
                ck(ph["post"]==chemistry(),"reaction post")
                if dev["enabled"] and raw and not grown:
                    anchor=raw["anchor"];gap=math.dist(pos[anchor],pos[rawid])-.5
                    why="remote" if abs(gap)>1e-8 else "energy" if E<2 else None
                    ck(ge is not None and ge["request"]==dict(enabled=True,owner="A",anchor=anchor,raw=rawid) and ge["accepted"]==(why is None) and ge["reason"]==why,"growth admission")
                    pre=ge["pre"];ck({k:pre[k] for k in ("states","stock")}==chemistry() and pre["topology"]==topology() and pre["history"]==history,"growth pre")
                    physical(pre["physical"],i)
                    ck(near(ge["gap"]["native"],gap,1e-8) and near(ge["gap"]["geometric"],gap,1e-8),"local raw gap")
                    ck(ge["unrelated_force"]<=1e-8,"unrelated force")
                    growth_signature.append([i//period,ge["accepted"],why])
                    if why is None:
                        grown=True;ids=sorted(ids+[rawid]);roles[rawid]="inert";edges=sorted(edges+[sorted([anchor,rawid])]);nodes[rawid]=dict(fuel=0,integrity=0,precursor=0,waste=0)
                        E-=2;Q+=2;history=[dict(step=i,owner="A",anchor=anchor,raw=rawid)];recipe_t=i*dt;expected_recipe=recipe()
                        ck(near(ge["loss"],0.) and ge["post"]==r,"growth post")
                    else:ck(ge["pre"]==ge["post"]==r,"rejected mutation")
                else:ck(ge is None,"unexpected growth")
                is_trap=trap(E,nodes,port,converter)
                if is_trap and first_trap is None:first_trap=i//period
                recovered|=E>0
                signature.append([take,transfers,convert,basal,repairs,E,Q,x,[[k,dict(v)] for k,v in sorted(nodes.items())],is_trap])
            else:ck(ph is None and ge is None,"unscheduled reaction")
            ck(r["topology"]==topology() and r["history"]==history and near(r["recipe_t"],recipe_t,1e-10) and near(r["loss"],0.),"topology and growth history")
            ck(len(r["recipe"])==len(expected_recipe),"recipe count")
            for gr,ex in zip(r["recipe"],expected_recipe):
                ck(gr["key"]==ex["key"] and vec(gr["velocity"],ex["velocity"]) and [j for j,_ in gr["members"]]==[j for j,_ in ex["members"]] and all(vec(p0,p1,1e-8) for (_,p0),(_,p1) in zip(gr["members"],ex["members"])),"recipe geometry")
            K=physical(z,i)
            ck({k:r[k] for k in ("states","stock")}==chemistry(),"chemical state")
            ck(all(all(type(v)==int and v>=0 for v in node.values()) and sum(node[k] for k in ("integrity","precursor","waste"))==(4 if roles[id0] in ("port","converter") else 0) for id0,node in nodes.items()),"material inventory")
            ck(set(row["public"])=={"reserve_J","touch","velocity_body_m_s"} and row["public"]["reserve_J"]==.025*E and row["public"]["touch"]=={port:touch} and vec(row["public"]["velocity_body_m_s"],[va,0.]),"public boundary")
            error=abs(.025*(4*(sum(v["fuel"] for v in nodes.values())+x)+x+E+Q)+K+H+r["loss"]-W-(.025*(5*x0+E0)+.005*total))
            maxE=max(maxE,error);maxP=max(maxP,abs(z["P"][0]-.1*total-I));ck(error<=1e-9 and maxP<=1e-9,"expanded balances")
            if i in q["cuts"]:
                cp=load(d/("cut-"+str(i)+".json"));p=cp["payload"];ck(p["native"]["payload"]["record"]==r and p["ledger"]==row["ledger"] and p["receipt"]==receipt and p["wear"]==q["wear"] and p["config"]==cfg,"cut witness")
            last=r
    if f:f.close()
    ck(len(trace_rows)==n and len(signature)==round(n*dt/.02),"complete horizon")
    terminal={"E":E,"Q":Q,"x":x,"nodes":nodes};reachability=reach(E,nodes,x,roles,links,q["wear"],dev["enabled"] and not grown)
    if name in ("fixed","plastic","remote-raw"):
        ck(E==0 and x==8 and first_trap==(10 if name=="plastic" else 12) and reachability["trap"] and not reachability["positive_reserve"],"dynamic closed trap")
        ck(all(nodes[k]==dict(fuel=0,integrity=0,precursor=0,waste=4) for k in (port,converter)),"terminal wear")
        ck(grown==(name=="plastic") and (not grown or growth_signature==[[1,True,None]]),"fixed/P growth")
    if name=="relay-push":ck(grown and growth_signature==[[1,True,None]] and actions==[["push","accepted"]] and near(va,.075) and not signature[0][2] and signature[1][2],"post-growth relay actuation")
    if name=="deprived":ck(not grown and not reachability["trap"] and E==0,"intact deprivation")
    if name=="recover":ck(recovered and served>0 and not reachability["trap"],"actual recovery")
    if name=="remote-donor":ck(not recovered and served==0 and not reachability["trap"] and reachability["positive_reserve"],"optimistic recovery")
    final=load(d/"final.json");ck(final["payload"]["native"]["payload"]["record"]==last and final["payload"]["receipt"]==receipt,"final checkpoint")
    ck(load(d/"result.json")==dict(steps=n,cursor=n,loader_steps=0),"capture count")
    count=n
    for cut in q["cuts"]:
        cp=load(d/("cut-"+str(cut)+".json"));rs=out/(name+"-restore-"+str(cut));ck(load(rs/"request.json")==restore_q(q,cut,cp),"restore request")
        ck(load(rs/"readback.json")==cp and load(rs/"final.json")==final,"exact restore and final")
        ck((rs/"trace.jsonl").read_bytes()==b"".join(trace_rows[cut:]),"exact suffix")
        ck(load(rs/"result.json")==dict(steps=n-cut,cursor=n,loader_steps=0),"restore count");count+=n-cut
    return dict(steps=count,restores=len(q["cuts"]),terminal=terminal,signature=signature,growth=growth_signature,first_trap=first_trap,reach=reachability,basal_served=served,basal_missed=missed,actions=actions,ledger=led(),mass=len(ids),body_velocity=va,max_energy_residual=maxE,max_momentum_residual=maxP)
def verify(dt,out,base):
    cases={name:check_case(dt,name,q,out,base) for name,q in matrix(dt).items()}
    d=out/"negative";ck(load(d/"request.json")==neg_q(out,dt),"negative input")
    names={"raw-id","overlap","anchor","off-axis","flag","command","config","cursor","schema","source","digest","history-owner","history-anchor","history-cursor","recipe","stock","vector","ledger","receipt","duplicate-growth"}
    res=load(d/"result.json");variants=load(d/"variants.json");ck(res["steps"]==0 and res["invalid_initial_allocations"]==0 and set(res["reasons"])==names and all(res["reasons"].values()) and set(variants)==names,"negatives")
    original=neg_q(out,dt);cfg=original["config"];cp=original["checkpoint"]
    ck(variants["command"]=={"command":1} and variants["cursor"]["cursor"]==original["cut"]+1 and variants["digest"]["checkpoint"]["sha256"]=="0"*64,"negative identity")
    for k in ("raw-id","overlap","anchor","off-axis","flag"):ck(canon(variants[k]["config"])!=canon(cfg) and variants[k]["wear"]==original["wear"],"invalid input")
    ck(type(variants["flag"]["config"]["development"]["enabled"])==int and variants["flag"]["config"]["development"]["enabled"]==1 and cfg["development"]["enabled"] is True,"invalid flag type witness")
    ck(variants["config"]["config"]!=cfg and variants["config"]["checkpoint"]==cp,"binding witness")
    for k in names-{"raw-id","overlap","anchor","off-axis","flag","command","config","cursor","digest"}:ck(variants[k]["checkpoint"]!=cp and variants[k]["config"]==cfg,"altered checkpoint")
    steps=sum(v["steps"] for v in cases.values());restores=sum(v["restores"] for v in cases.values());ck(steps==(4838 if dt==.001 else 9678) and restores==13,"planned steps")
    return dict(dt=dt,steps=steps,restores=restores,negative_count=20,pass_all=True,cases=cases)
def archive(dt,out,target,base):
    verdict=verify(dt,out,base);target.mkdir();(target/"data").mkdir();aliases={}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        h=digest(p);dest=target/"data"/h
        if dest.exists():ck(dest.read_bytes()==p.read_bytes(),"alias collision")
        else:shutil.copyfile(p,dest)
        aliases[p.relative_to(out).as_posix()]=dict(source="data/"+h,sha256=h,bytes=p.stat().st_size)
    put(target/"aliases.json",aliases);put(target/"verdict.json",verdict)
    print("B3_VERDICT="+json.dumps(dict(verdict,cases={k:{x:y for x,y in v.items() if x!="signature"} for k,v in verdict["cases"].items()}),sort_keys=True),flush=True)
def readback(dt,target,out,base):
    aliases=load(target/"aliases.json");out.mkdir()
    for key,v in aliases.items():
        ck(not Path(key).is_absolute() and ".." not in Path(key).parts and v["source"]=="data/"+v["sha256"],"alias path")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True);os.link(target/v["source"],dst)
        ck(digest(dst)==v["sha256"] and dst.stat().st_size==v["bytes"],"alias content")
    ck({v["source"] for v in aliases.values()}=={p.relative_to(target).as_posix() for p in (target/"data").iterdir()},"alias coverage")
    ck(verify(dt,out,base)==load(target/"verdict.json"),"stored verdict")
    print("B3_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode in ("archive","readback"):(archive if mode=="archive" else readback)(dt,Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
