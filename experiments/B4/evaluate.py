"""Independent scalar B4 oracle, fresh subprocess orchestration, lossless archive."""
import hashlib,json,math,os,shutil,subprocess,sys,copy,itertools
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
    B=dict(schema=1,nodes=[p,r,far],edges=[["P","R"],["R","C"]],links=[["P","R"],["R","C"]])
    def body(a,t,origin,sign,E,v):return dict(owner=a,template=t,origin_m=origin,sign=sign,reserve_quanta=E,velocity=v)
    def q(x,w=False,reverse=False,reorder=False,remote=False,grow=False,single=False,impact=False,end=.12,cuts=(.06,)):
        v=[.1,0,0];EA=4 if grow else 5 if impact else 0;EB=4 if grow else 9 if impact else 0
        ia=body("A",A,[0,0] if single or impact else [-.5,0],1,EA,[.5,0,0] if impact else v)
        ib=body("B",B,[.7,1 if remote else 0] if impact else [1.5 if remote else .5,0],-1,EB,[-.5,0,0] if impact else v)
        bodies=[ia] if single else [ib,ia] if reorder else [ia,ib]
        raw=dict(id="G",owner="A",anchor="AC",position_m=[-.5-.5,0] if single else [-1.5,0],velocity=v) if grow else None
        cfg=dict(schema=1,dt=dt,instances=bodies,donor=dict(position_m=[10,0] if impact else [.5,0] if single else [0,0],velocity=[0,0,0] if impact else v,stock_quanta=x),priority=["A"] if single else ["B","A"] if reverse else ["A","B"],development=dict(enabled=grow,raw=raw))
        return dict(mode="capture",config=cfg,wear=w,commands={str(round(.06/dt)):{"A":1}} if grow and not single else {},steps=round(end/dt),cuts=[round(k/dt) for k in cuts])
    return {"single-plastic":q(12,w=True,grow=True,single=True,end=.4,cuts=(.02,.2)),
            "scarce":q(3),"reverse-priority":q(3,reverse=True),"reordered":q(3,reorder=True),"plentiful":q(12),"wear-scarce":q(3,w=True),"remote-resource":q(3,remote=True),
            "shared-growth-push":q(12,grow=True,remote=True,end=.24,cuts=(.02,.06,.12)),
            "impact":q(0,impact=True,end=.6,cuts=(.19,.21,.4)),"remote-impact":q(0,impact=True,remote=True,end=.6,cuts=(.3,))}
def run(stage,q,out):
    ck(not (stage/"experiments/B4/evaluate.py").exists(),"worker isolation")
    subprocess.run([sys.executable,str(stage/"experiments/B4/worker.py"),str(out)],input=canon(q),cwd=stage,check=True,timeout=300)
def restore_q(q,cut,cp):return dict(q,mode="restore",cut=cut,checkpoint=cp)
def neg_q(out,dt):
    q=matrix(dt)["shared-growth-push"];k=q["cuts"][0]
    return dict(mode="negative",config=q["config"],wear=q["wear"],cut=k,checkpoint=load(out/"shared-growth-push"/("cut-"+str(k)+".json")),shared_config=matrix(dt)["scarce"]["config"])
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
    d=out/name;ck(load(d/"request.json")==q,"request");init=load(d/"initial.json");r0=init["record"];cfg=q["config"];raw=cfg["development"]["raw"];rawid=raw["id"] if raw else None
    ids={};roles={};links={};edges={};sign={};pos={};vel={};states={};owner={};receipts={};paid={};heat={};counts={};sig=[];growthsig=[];actions=[]
    for b in sorted(cfg["instances"],key=lambda b:b["owner"]):
        a=b["owner"];t=b["template"];sign[a]=b["sign"];roles[a]={a+n["id"]:n["role"] for n in t["nodes"]};ids[a]=sorted(roles[a]);links[a]=sorted([[a+u,a+v] for u,v in t["links"]]);edges[a]=sorted([sorted([a+u,a+v]) for u,v in t["edges"]])
        for n in t["nodes"]:
            k=a+n["id"];pos[k]=[b["origin_m"][0]+sign[a]*n["p"][0],b["origin_m"][1]+n["p"][1]];owner[k]=a
        vel[a]=b["velocity"][0];states[a]=dict(E=b["reserve_quanta"],Q=0,nodes={k:dict(fuel=0,integrity=2 if roles[a][k] in ("port","converter") else 0,precursor=2 if roles[a][k] in ("port","converter") else 0,waste=0) for k in ids[a]});paid[a]=0;heat[a]=0.;receipts[a]=None;counts[a]=dict(intake=0,convert=0,basal=0,repair=0)
    if raw:pos[rawid]=list(raw["position_m"]);owner[rawid]="environment";vel["raw:"+rawid]=raw["velocity"][0]
    pos["donor"]=list(cfg["donor"]["position_m"]);owner["donor"]="environment";vel["donor"]=cfg["donor"]["velocity"][0]
    x0=x=cfg["donor"]["stock_quanta"];units0=5*x0+sum(st["E"] for st in states.values());total=len(pos);initialpos=copy.deepcopy(pos);initialvel=copy.deepcopy(vel);grown=False;history=[];recipe_t=0.;impact=name in ("impact","remote-impact")
    def groups():return list(ids)+(["raw:"+rawid] if raw and not grown else [])+["donor"]
    def members(k):return ids[k] if k in ids else [rawid] if k.startswith("raw:") else ["donor"]
    def topology():return dict(owners=owner,roles=roles,edges=edges,links=links)
    def chemistry():return dict(states=states,stock=dict(x=x,z=x0-x,d=x))
    def ledger():return {a:dict(paid=paid[a],actuator_heat_J=heat[a],external_work_J=0.,external_impulse_Ns=0.) for a in ids}
    def recipe():return [dict(key=k,members=[[j,list(pos[j])] for j in members(k)],velocity=[vel[k],0,0]) for k in groups()]
    K0=sum(.5*len(members(k))*vel[k]**2 for k in groups());P0=sum(len(members(k))*vel[k] for k in groups());L0=-sum(sum(pos[j][1] for j in members(k))*vel[k] for k in groups())
    expected_recipe=recipe()
    def physical(z,i):
        ck(near(z["t"],i*dt,1e-10) and set(z["pos"])==set(pos) and len(z["bodies"])==len(groups()),"physical mapping")
        ck(all(vec(z["pos"][k],p,1e-8) for k,p in pos.items()),"position")
        for k,b in zip(groups(),z["bodies"]):
            ns=members(k);m=len(ns);C=[sum(pos[j][u] for j in ns)/m for u in (0,1)];I=.025*m+sum(math.dist(pos[j],C)**2 for j in ns)
            ck(near(b["M"],m,1e-12) and near(b["I"],I,1e-12 if not impact else 1e-8) and vec(b["C"],C,1e-8) and vec(b["V"],[vel[k],0.],1e-9) and near(b["w"],0.) and near(b["angle"],0.),"native group")
            ck(vec(b["P"],[m*vel[k],0.]) and near(b["K"],.5*m*vel[k]**2),"group ledger")
        K=sum(.5*len(members(k))*vel[k]**2 for k in groups());ck(near(z["K"],K) and vec(z["P"],[P0,0.],1e-8 if impact else 1e-9) and near(z["L"],L0,1e-8 if impact else 1e-9),"mechanics")
        return K
    def touch(a):return abs(math.dist(pos[a+"P"],pos["donor"])-.5)<=1e-8 and abs(vel[a]-vel["donor"])<=1e-8
    def public(z):
        result={}
        for a in ids:
            other=any(a in (owner[u],owner[v]) and owner[u]!=owner[v] and owner[u] in ids and owner[v] in ids for e in z["contacts"] for u,v in [e["names"]])
            result[a]=dict(reserve_J=.025*states[a]["E"],touch={a+"P":touch(a)},velocity_body_m_s=[sign[a]*vel[a],0.],body_touch=other)
        return result
    def verify_public(z,obs):
        exp=public(z);ck(set(obs)==set(exp),"public owners")
        for a in ids:
            ck(set(obs[a])==set(exp[a]) and all(obs[a][k]==exp[a][k] for k in ("reserve_J","touch","body_touch")) and vec(obs[a]["velocity_body_m_s"],exp[a]["velocity_body_m_s"]),"local observation")
    ck(r0["topology"]==topology() and r0["recipe"]==expected_recipe and r0["history"]==[] and r0["loss"]==0 and r0["recipe_t"]==0,"initial topology")
    ck({k:r0[k] for k in ("states","stock")}==chemistry() and init["ledger"]==ledger() and init["receipt"]==receipts,"initial state");physical(r0["physical"],0);verify_public(r0["physical"],init["public"])
    period=round(.02/dt);n=q["steps"];last=r0;rows=[];maxE=maxP=maxpen=peak=0.;onset=None;seen_touch=False;end_force=0.
    f=baseline_trace(base,"plastic").open("rb") if name=="single-plastic" else None
    def projection(row):
        v=copy.deepcopy(row);v.pop("constraint_pre_N");v["public"]=v["public"]["A"];v["public"].pop("body_touch");v["ledger"]=v["ledger"]["A"];v["ledger"].pop("paid")
        if v["action"]:v["action"].pop("owner")
        return v
    with (d/"trace.jsonl").open("rb") as trace:
        for i,line in enumerate(trace,1):
            rows.append(line);row=json.loads(line);r=row["record"];z=r["physical"];cmd=q["commands"].get(str(i-1),{});gs=groups();forces=row["constraint_pre_N"];ck(len(forces)==3*len(gs),"constraint shape")
            if f:
                actual=projection(row);expected_line=f.readline()
                if canon(actual)+b"\n"!=expected_line:
                    expected=json.loads(expected_line) if expected_line else None
                    def firstdiff(a,b,path="$"):
                        if type(a)!=type(b):return (path,repr(a)[:240],repr(b)[:240])
                        if isinstance(a,dict):
                            if a.keys()!=b.keys():return (path,sorted(a),sorted(b))
                            for k in sorted(a):
                                d=firstdiff(a[k],b[k],path+"."+k)
                                if d:return d
                        elif isinstance(a,list):
                            if len(a)!=len(b):return (path,len(a),len(b))
                            for j,(x,y) in enumerate(zip(a,b)):
                                d=firstdiff(x,y,path+"["+str(j)+"]")
                                if d:return d
                        elif canon(a)!=canon(b):return (path,repr(a)[:240],repr(b)[:240])
                    raise AssertionError("exact B3 projection at step "+str(i)+": "+repr(firstdiff(actual,expected)))
            if impact:
                ck(all(near(forces[j],0.,1e-8) for j in range(len(forces)) if j%3!=0) and near(sum(forces[::3]),0.,1e-8),"constraint reaction")
                peak=max(peak,max(abs(v) for v in forces))
                if onset is None and max(abs(v) for v in forces)>1e-8:onset=(i-1)*dt
                end_force=max(abs(v) for v in forces)
            else:ck(all(near(v,0.,1e-8) for v in forces),"unexpected constraint force")
            impulse={k:0. for k in gs};receipts={a:None for a in ids};reason=None;work=0.
            if cmd:
                a=next(iter(cmd));E=states[a]["E"];reason="reserve" if E<1 else "contact" if not touch(a) else "accepted";receipts[a]=reason
                if reason=="accepted":
                    impulse[a]=-.1*sign[a];impulse["donor"]=.1*sign[a];work=.005*(1+1/len(ids[a]));states[a]["E"]-=1;heat[a]+=.025-work;paid[a]+=1
                ac=row["action"];ck(ac is not None and ac["owner"]==a and ac["kind"]=="push" and ac["reason"]==reason and ac["pre"]==last["physical"] and ac["post"]==z,"action")
                ck(ac["reserve_pre"]==E and ac["reserve_post"]==states[a]["E"] and near(ac["work_J"],work) and vec(ac["force_N"],[v for k in gs for v in (impulse[k]/dt,0.,0.)]),"action debit/work")
                ck(near(z["K"]-last["physical"]["K"],work),"native paid work");actions.append([a,reason])
            else:ck(row["action"] is None,"unexpected action")
            for j,k in enumerate(gs):
                m=len(members(k));dv=(impulse[k]+forces[3*j]*dt)/m
                old=vel[k];vel[k]+=dv
                if impact:ck(near(z["bodies"][j]["P"][0]-last["physical"]["bodies"][j]["P"][0],forces[3*j]*dt,1e-8),"native impulse")
                for v in members(k):pos[v][0]+=vel[k]*dt
            if impact and (i*dt<=.19+1e-12 or name=="remote-impact"):
                ck(all(vec(z["pos"][j],[initialpos[j][0]+initialvel[k]*i*dt,initialpos[j][1]],1e-8) for k in gs for j in members(k)),"free flight")
            ck(r["step"]==i and len(row["boundary_force_N"])==3*len(gs) and len(row["boundary_cartesian_N"])==len(gs)+1 and all(len(g)==6 for g in row["boundary_cartesian_N"]) and all(v==0 for v in row["boundary_force_N"]) and all(v==0 for g in row["boundary_cartesian_N"] for v in g),"settled pre-growth boundary")
            ph=row["physiology"];ge=row["growth"]
            if i%period==0:
                ck(ph is not None and ph["pre"]==chemistry() and [ev["owner"] for ev in ph["events"]]==cfg["priority"],"reaction pre/order")
                round_sig=[]
                for a,ev in zip(cfg["priority"],ph["events"]):
                    st=states[a];nodes=st["nodes"];p=a+"P";c=next(k for k in ids[a] if roles[a][k]=="converter");local=touch(a);before=st["E"];gap=math.dist(pos[p],pos["donor"])-.5
                    ck(ev["obs"]==dict(touch={p:local},reserve_J=.025*before),"local reaction obs")
                    g=ev["geometry"];ck(near(g["ports"][p]["geometric"],gap,1e-8) and near(g["ports"][p]["native"],min(2.,gap),1e-8) and near(g["relative_speed"][p],abs(vel[a]-vel["donor"]),1e-8),"local measured donor gap")
                    ck([h["edge"] for h in g["links"]]==links[a] and all(near(h["native"],0.,1e-8) and near(h["geometric"],0.,1e-8) for h in g["links"]),"transport geometry")
                    take=local and x>0 and nodes[p]["integrity"]>0 and nodes[p]["fuel"]==0
                    if take:
                        x-=1;st["Q"]+=1;nodes[p]["fuel"]=1;counts[a]["intake"]+=1
                        if q["wear"]:nodes[p]["integrity"]-=1;nodes[p]["waste"]+=1
                    fuel={k:v["fuel"] for k,v in nodes.items()};transfers=[];used_in=set();used_out=set()
                    for u,v in links[a]:
                        if fuel[u] and not fuel[v] and u not in used_out and v not in used_in:transfers.append([u,v]);used_in.add(v);used_out.add(u)
                    for u,v in transfers:nodes[u]["fuel"]-=1;nodes[v]["fuel"]+=1
                    convert=nodes[c]["fuel"]==1 and nodes[c]["integrity"]>0
                    if convert:
                        nodes[c]["fuel"]=0;st["E"]+=3;st["Q"]+=1;counts[a]["convert"]+=1
                        if q["wear"]:nodes[c]["integrity"]-=1;nodes[c]["waste"]+=1
                    basal=st["E"]>0
                    if basal:st["E"]-=1;st["Q"]+=1;counts[a]["basal"]+=1
                    repairs=[]
                    for k in sorted(nodes):
                        node=nodes[k]
                        if roles[a][k] in ("port","converter") and node["integrity"]<2:
                            ok=node["precursor"]>0 and st["E"]>0;repairs.append([k,ok])
                            if ok:node["precursor"]-=1;node["integrity"]+=1;st["E"]-=1;st["Q"]+=1;counts[a]["repair"]+=1
                    ck(ev["intake"]==[[p,take]] and ev["accepted"]==transfers and ev["converts"]==[[c,convert]] and ev["basal"]==basal and ev["repairs"]==repairs,"individual scalar reaction")
                    round_sig.append([a,take,transfers,convert,basal,repairs])
                ck(ph["post"]==chemistry(),"reaction post")
                if raw and cfg["development"]["enabled"] and not grown:
                    a=raw["owner"];anchor=raw["anchor"];gap=math.dist(pos[anchor],pos[rawid])-.5;why="remote" if abs(gap)>1e-8 else "energy" if states[a]["E"]<2 else None
                    ck(ge is not None and ge["request"]==dict(enabled=True,owner=a,anchor=anchor,raw=rawid) and ge["accepted"]==(why is None) and ge["reason"]==why,"growth gate")
                    pre=ge["pre"];ck({k:pre[k] for k in ("states","stock")}==chemistry() and pre["topology"]==topology() and pre["history"]==history,"growth pre")
                    physical(pre["physical"],i);ck(near(ge["gap"]["native"],gap,1e-8) and near(ge["gap"]["geometric"],gap,1e-8) and ge["unrelated_force"]<=1e-8,"growth geometry");growthsig.append([i//period,ge["accepted"],why])
                    if why is None:
                        grown=True;ids[a]=sorted(ids[a]+[rawid]);roles[a][rawid]="inert";owner[rawid]=a;edges[a]=sorted(edges[a]+[sorted([anchor,rawid])]);states[a]["nodes"][rawid]=dict(fuel=0,integrity=0,precursor=0,waste=0);states[a]["E"]-=2;states[a]["Q"]+=2;history=[dict(step=i,owner=a,anchor=anchor,raw=rawid)];recipe_t=i*dt;expected_recipe=recipe();ck(near(ge["loss"],0.) and ge["post"]==r,"growth post")
                    else:ck(ge["pre"]==ge["post"]==r,"growth rejection mutation")
                else:ck(ge is None,"unexpected growth")
                sig.append([round_sig,copy.deepcopy(chemistry())])
            else:ck(ph is None and ge is None,"reaction clock")
            ck(r["topology"]==topology() and r["history"]==history and near(r["recipe_t"],recipe_t,1e-10) and near(r["loss"],0.),"topology")
            ck(len(r["recipe"])==len(expected_recipe),"recipe count")
            for g,ex in zip(r["recipe"],expected_recipe):
                ck(g["key"]==ex["key"] and vec(g["velocity"],ex["velocity"]) and [j for j,_ in g["members"]]==[j for j,_ in ex["members"]] and all(vec(p1,p2,1e-8) for (_,p1),(_,p2) in zip(g["members"],ex["members"])),"recipe")
            K=physical(z,i);ck({k:r[k] for k in ("states","stock")}==chemistry() and set(row["ledger"])==set(ids),"separate chemistry")
            for a,ld in ledger().items():
                ck(set(row["ledger"][a])==set(ld) and row["ledger"][a]["paid"]==ld["paid"] and all(near(row["ledger"][a][k],v) for k,v in ld.items()),"owner ledger")
                ck(all(all(type(v)==int and v>=0 for v in inv.values()) and sum(inv[k] for k in ("integrity","precursor","waste"))==(4 if roles[a][id0] in ("port","converter") else 0) for id0,inv in states[a]["nodes"].items()),"local material")
            verify_public(z,row["public"]);seen_touch|=any(v["body_touch"] for v in row["public"].values())
            if not impact:ck(not any(v["body_touch"] for v in row["public"].values()),"spurious body touch")
            maxpen=max(maxpen,max((max(0.,.5-math.dist(pos[u],pos[v])) for u,v in itertools.combinations(pos,2) if owner[u]!=owner[v]),default=0.))
            units=4*(sum(v["fuel"] for st in states.values() for v in st["nodes"].values())+x)+x+sum(st["E"]+st["Q"] for st in states.values())
            ck(units+sum(paid.values())==units0,"integer energy")
            error=abs(.025*units+K+sum(heat.values())+r["loss"]-(.025*units0+K0));maxE=max(maxE,error if not impact else 0.);maxP=max(maxP,abs(z["P"][0]-P0))
            if not impact:ck(error<=1e-9 and maxpen<=1e-8,"co-moving balances")
            if i in q["cuts"]:
                cp=load(d/("cut-"+str(i)+".json"));p=cp["payload"];ck(p["native"]["payload"]["record"]==r and p["ledger"]==row["ledger"] and p["receipt"]==receipts and p["config"]==cfg and p["wear"]==q["wear"],"cut witness")
            last=r
    if f:f.close()
    ck(len(rows)==n and len(sig)==round(n*dt/.02),"horizon")
    if impact:
        ck(counts["A"]["basal"]==5 and counts["B"]["basal"]==9 and all(counts[a]["intake"]==counts[a]["convert"]==0 for a in ids),"impact isolation")
        if name=="impact":ck(onset is not None and .199<=onset<=.203 and peak>1 and maxpen<=.03 and end_force<=.05 and vel["B"]-vel["A"]>=-1e-3 and K0-K>.01 and K>=P0**2/(2*sum(len(ids[a]) for a in ids))-1e-7 and K<=K0+1e-7 and seen_touch,"native collision endpoint")
        else:ck(onset is None and peak<=1e-8 and not seen_touch and near(K,K0),"remote impact")
    if name=="shared-growth-push":ck(grown and growthsig==[[1,True,None]] and paid=={"A":1,"B":0} and actions==[["A","accepted"]] and near(vel["A"],.1-.1/3) and near(vel["B"],.1) and near(vel["donor"],.2),"growth and addressed push")
    if name=="remote-resource":ck(counts["B"]["intake"]==0 and counts["A"]["intake"]==3,"remote stock")
    if name=="plentiful":ck(counts["A"]["intake"]>0 and counts["B"]["intake"]>0,"both intake")
    final=load(d/"final.json");ck(final["payload"]["native"]["payload"]["record"]==last and final["payload"]["receipt"]==receipts,"final checkpoint");ck(load(d/"result.json")==dict(steps=n,cursor=n,loader_steps=0),"capture count")
    count=n
    for cut in q["cuts"]:
        cp=load(d/("cut-"+str(cut)+".json"));rs=out/(name+"-restore-"+str(cut));ck(load(rs/"request.json")==restore_q(q,cut,cp),"restore request")
        ck(load(rs/"readback.json")==cp and load(rs/"final.json")==final,"exact restore")
        ck((rs/"trace.jsonl").read_bytes()==b"".join(rows[cut:]),"exact suffix");ck(load(rs/"result.json")==dict(steps=n-cut,cursor=n,loader_steps=0),"restore count");count+=n-cut
    return dict(steps=count,restores=len(q["cuts"]),terminal=copy.deepcopy(chemistry()),signature=sig,growth=growthsig,actions=actions,counts=counts,ledger=ledger(),mass={a:len(ids[a]) for a in ids},velocity={k:vel[k] for k in groups()},mechanical_deficit=K0-K if impact else 0.,peak_force=peak,first_force=onset,max_penetration=maxpen,max_energy_residual=maxE,max_momentum_residual=maxP)
def verify(dt,out,base):
    cases={};failures={}
    for name,q in matrix(dt).items():
        try:
            cases[name]=check_case(dt,name,q,out,base)
            print("B4_CASE_PASS="+name,flush=True)
        except Exception as exc:
            import traceback
            failures[name]=repr(exc)
            print("B4_CASE_FAILURE="+name+" "+repr(exc),flush=True)
            traceback.print_exc()
    ck(not failures,"failed cases: "+repr(failures))
    ck(cases["scarce"]["counts"]!=cases["reverse-priority"]["counts"],"priority contrast")
    ck((out/"scarce/trace.jsonl").read_bytes()==(out/"reordered/trace.jsonl").read_bytes(),"canonical ordering")
    ck(cases["scarce"]==cases["reordered"],"reordered verdict")
    d=out/"negative";original=neg_q(out,dt);ck(load(d/"request.json")==original,"negative request")
    initial={"duplicate-owner","namespace","overlap","priority","orientation","raw-owner","raw-anchor","velocity"};commands={"unknown-owner","multiple","raw-push","shared-push"};restore={"config","cursor","schema","source","digest","sealed-priority","topology","history","recipe","stock","ledger","vector","receipt"};names=initial|commands|restore
    res=load(d/"result.json");variants=load(d/"variants.json");ck(res["steps"]==0 and res["invalid_initial_allocations"]==0 and set(res["reasons"])==names and all(res["reasons"].values()) and set(variants)==names,"negative verdict")
    for k in initial:ck(canon(variants[k]["config"])!=canon(original["config"]) and variants[k]["wear"]==original["wear"],"typed initial negative")
    ck(type(variants["orientation"]["config"]["instances"][0]["sign"])==bool,"orientation type")
    for k,c in {"unknown-owner":{"Z":1},"multiple":{"A":1,"B":1},"raw-push":{"A":1},"shared-push":{"A":1}}.items():ck(variants[k]["commands"]==c and variants[k]["config"]==original["shared_config" if k=="shared-push" else "config"],"command negative")
    ck(variants["config"]["checkpoint"]==original["checkpoint"] and canon(variants["config"]["config"])!=canon(original["config"]) and variants["cursor"]["cursor"]==original["cut"]+1 and variants["digest"]["checkpoint"]["sha256"]=="0"*64,"binding negative")
    for k in restore-{"config","cursor","digest"}:ck(canon(variants[k]["checkpoint"])!=canon(original["checkpoint"]) and variants[k]["config"]==original["config"],"altered checkpoint")
    steps=sum(v["steps"] for v in cases.values());restores=sum(v["restores"] for v in cases.values());ck(steps==(5320 if dt==.001 else 10640) and restores==15,"planned counts")
    return dict(dt=dt,steps=steps,restores=restores,negative_count=25,pass_all=True,cases=cases)
def archive(dt,out,target,base):
    verdict=verify(dt,out,base);target.mkdir();(target/"data").mkdir();aliases={}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        h=digest(p);dest=target/"data"/h
        if dest.exists():ck(dest.read_bytes()==p.read_bytes(),"alias collision")
        else:shutil.copyfile(p,dest)
        aliases[p.relative_to(out).as_posix()]=dict(source="data/"+h,sha256=h,bytes=p.stat().st_size)
    put(target/"aliases.json",aliases);put(target/"verdict.json",verdict)
    print("B4_VERDICT="+json.dumps(dict(verdict,cases={k:{x:y for x,y in v.items() if x!="signature"} for k,v in verdict["cases"].items()}),sort_keys=True),flush=True)
def readback(dt,target,out,base):
    aliases=load(target/"aliases.json");out.mkdir()
    for key,v in aliases.items():
        ck(not Path(key).is_absolute() and ".." not in Path(key).parts and v["source"]=="data/"+v["sha256"],"alias path")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True);os.link(target/v["source"],dst)
        ck(digest(dst)==v["sha256"] and dst.stat().st_size==v["bytes"],"alias content")
    ck({v["source"] for v in aliases.values()}=={p.relative_to(target).as_posix() for p in (target/"data").iterdir()},"alias coverage")
    ck(verify(dt,out,base)==load(target/"verdict.json"),"stored verdict")
    print("B4_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode in ("archive","readback"):(archive if mode=="archive" else readback)(dt,Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
