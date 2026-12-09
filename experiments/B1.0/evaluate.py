"""Offline analytic evaluator: imports no reference or native code."""
import copy,hashlib,itertools,json,math,os,shutil,subprocess,sys
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def ck(x,why):
    if not x:raise AssertionError(why)
def sha(x):return hashlib.sha256(x).hexdigest()
def load(p):return json.loads(p.read_bytes())
def put(p,x):p.write_bytes(canon(x)+b"\n")
def equal(a,b):
    ck(a.stat().st_size==b.stat().st_size,"size")
    with a.open("rb") as f,b.open("rb") as g:
        while True:
            x=f.read(1<<20);y=g.read(1<<20);ck(x==y,"byte equality")
            if not x:return True
def matrix(dt):
    def cfg(x,E,remote=False):
        return dict(schema=1,dt=dt,body=dict(template="port-converter-v1",owner="A",origin_m=[0,0],velocity=[.1,0,0],reserve_quanta=E),environment=dict(donor=dict(position_m=[1.5 if remote else .5,0],velocity=[.1,0,0],stock_quanta=x)))
    return {"accessible":cfg(120,4),"finite":cfg(10,4),"remote":cfg(120,4,True),"recovered":cfg(120,0)}
def run(stage,q,out):
    ck(not (stage/"results").exists(),"worker isolation")
    subprocess.run([sys.executable,str(stage/"experiments/B1.0/worker.py"),str(out)],input=canon(q),check=True,timeout=300,cwd=stage)
def negatives(dt,cut):
    c=matrix(dt)["accessible"];out={}
    for name,change in [
        ("schema",lambda x:x.update(schema=2)),("schedule",lambda x:x.update(schedule=[])),
        ("dt",lambda x:x.update(dt=.01)),("owner",lambda x:x["body"].update(owner="donor")),
        ("reserve",lambda x:x["body"].update(reserve_quanta=-1)),("stock",lambda x:x["environment"]["donor"].update(stock_quanta=1.5)),
        ("overlap",lambda x:x["environment"]["donor"].update(position_m=[.25,0]))]:
        d=copy.deepcopy(c);change(d);out[name]=dict(mode="negative",operation="create",config=d)
    bad=copy.deepcopy(cut);bad["sha256"]="0"*64
    wrong=copy.deepcopy(c);wrong["body"]["reserve_quanta"]=5
    for name,conf,obj,cursor in [("digest",c,bad,round(1.2/dt)),("config",wrong,cut,round(1.2/dt)),("cursor",c,cut,round(1.2/dt)+1)]:
        out[name]=dict(mode="negative",operation="restore",config=conf,checkpoint=obj,cursor=cursor)
    return out
def execute(dt,mode,stage,out):
    n=round(2.4/dt);mid=n//2;cfg=matrix(dt)
    if mode=="capture":
        for k,c in cfg.items():
            q=dict(mode=mode,config=c,steps=n)
            if k=="accessible":q["cut"]=mid
            run(stage,q,out/k)
    elif mode=="replay":run(stage,dict(mode=mode,config=cfg["accessible"],steps=n),out/"replay")
    elif mode=="resume":run(stage,dict(mode=mode,config=cfg["accessible"],steps=mid,checkpoint=load(out/"accessible/cut.json"),cursor=mid),out/"resume")
    elif mode=="negative":
        (out/"negative").mkdir()
        for k,q in negatives(dt,load(out/"accessible/cut.json")).items():run(stage,q,out/"negative"/k)
    else:raise ValueError(mode)
def rec(cp):return cp["payload"]["native"]["payload"]["record"]
def check_case(dt,path,c,remote):
    n=round(2.4/dt);period=round(.02/dt);q=load(path/"request.json");ck(q["config"]==c and q["mode"]=="capture" and q["steps"]==n,"request")
    init=rec(load(path/"initial.json"));r0=init;positions=init["physical"]["pos"];E=c["body"]["reserve_quanta"];x=c["environment"]["donor"]["stock_quanta"];x0=x;E0=E;Q=paid=missed=0;signatures=[];maxpos=maxe=0.;last=r0
    a=c["body"]["owner"];p=a+"P";cv=a+"C";nodes={k:dict(fuel=0,integrity=2,precursor=2,waste=0) for k in (p,cv)}
    ck(positions=={p:[0.,0.],cv:[-.5,0.],"donor":c["environment"]["donor"]["position_m"]},"initial geometry")
    def ledger():return dict(states={a:dict(E=E,Q=Q,nodes=nodes)},stock=dict(x=x,z=x0-x,d=x))
    ck({k:init[k] for k in ("states","stock")}==ledger(),"initial ledger")
    for i,line in enumerate((path/"trace.jsonl").open("rb"),1):
        row=json.loads(line);r=row["record"];z=r["physical"];t=i*dt;ck(r["step"]==i and abs(z["t"]-t)<=1e-10,"clock")
        ck(all(r[k]==r0[k] for k in ("recipe","recipe_t","history","topology","loss")),"fixed state")
        for k,pos in positions.items():
            err=math.dist(z["pos"][k],[pos[0]+.1*t,pos[1]]);maxpos=max(maxpos,err);ck(err<=1e-8,"position")
        ck(set(z["pos"])==set(positions),"material identity")
        for b,m in zip(z["bodies"],(2.,1.)):
            ck(abs(b["M"]-m)<=1e-12 and math.dist(b["V"],[.1,0.])<=1e-10 and abs(b["w"])<=1e-10 and abs(b["angle"])<=1e-10,"motion")
        ck(len(z["bodies"])==2 and math.dist(z["P"],[.3,0.])<=1e-10 and abs(z["L"])<=1e-10,"momentum")
        # Recompute kinetic energy from per-body mass/inertia/velocity and exact chemical inventory.
        K=sum(.5*b["M"]*sum(v*v for v in b["V"])+.5*b["I"]*b["w"]**2 for b in z["bodies"])
        ck(abs(K-z["K"])<=1e-10,"kinetic")
        ph=row["physiology"]
        if i%period==0:
            ck(ph is not None and ph["pre"]==ledger(),"physiology pre")
            take=not remote and x>0
            if take:x-=1;E+=3;Q+=2
            basal=E>0
            if basal:E-=1;Q+=1;paid+=1
            else:missed+=1
            ev=ph["events"];ck(len(ev)==1,"events");e=ev[0]
            ck(e["owner"]==a and e["intake"]==[[p,take]] and e["accepted"]==([[p,cv]] if take else []) and e["converts"]==[[cv,take]] and e["basal"]==basal and e["repairs"]==[],"causal reaction")
            ck(e["obs"]["touch"]=={p:not remote} and e["obs"]["reserve_J"]==.025*ph["pre"]["states"][a]["E"],"reaction observation")
            geo=e["geometry"];gap=math.dist(z["pos"][p],z["pos"]["donor"])-.5
            ck(abs(geo["ports"][p]["geometric"]-gap)<=1e-8 and abs(geo["ports"][p]["native"]-gap)<=1e-8 and abs(geo["relative_speed"][p])<=1e-8,"physical intake")
            ck(ph["post"]==ledger(),"physiology post")
            signatures.append([x,E,Q,take,basal])
        else:ck(ph is None,"no scripted operation")
        ck({k:r[k] for k in ("states","stock")}==ledger(),"exact state")
        err=abs(.025*(5*x+E+Q)+K+r["loss"]-(.025*(5*x0+E0)+.015));maxe=max(maxe,err);ck(err<=1e-10,"energy")
        pub=row["public"];ck(set(pub)=={"reserve_J","touch","velocity_body_m_s"} and pub["reserve_J"]==.025*E and pub["touch"]=={p:not remote} and math.dist(pub["velocity_body_m_s"],[.1,0.])<=1e-10,"public boundary")
        last=r
    ck(i==n and len(signatures)==120 and paid+missed==120,"count")
    ck(last==rec(load(path/"final.json")),"final")
    result=load(path/"result.json");ck(result["steps"]==n and result["cursor"]==n and result["loader_steps"]==0,"native count")
    return dict(E=E,x=x,Q=Q,paid=paid,missed=missed,steps=n,max_position_error_m=maxpos,max_energy_residual_J=maxe,signature=signatures)
def suffix(src,dst,cut):
    with src.open("rb") as f,dst.open("rb") as g:
        for _ in range(cut):ck(bool(f.readline()),"cut")
        for line in g:ck(f.readline()==line,"suffix")
        ck(not f.read(1),"suffix length")
def verify(dt,out):
    cfg=matrix(dt);n=round(2.4/dt);mid=n//2
    results={k:check_case(dt,out/k,c,k=="remote") for k,c in cfg.items()}
    for k,expected in {"accessible":(244,0,120,0),"finite":(0,0,34,86),"remote":(0,120,4,116),"recovered":(240,0,120,0)}.items():
        ck(tuple(results[k][x] for x in ("E","x","paid","missed"))==expected,"frozen terminal oracle")
    p=out/"accessible";r=out/"replay";s=out/"resume"
    for name in ("trace.jsonl","initial.json","final.json"):equal(p/name,r/name)
    ck(load(r/"result.json")["steps"]==n and load(r/"result.json")["observation_purity"],"replay")
    equal(p/"cut.json",s/"initial.json");equal(p/"cut.json",s/"restored.json");equal(p/"final.json",s/"final.json");suffix(p/"trace.jsonl",s/"trace.jsonl",mid)
    z=load(s/"result.json");ck(z["steps"]==mid and z["cursor"]==n and z["loader_steps"]==0,"restore")
    neg=negatives(dt,load(p/"cut.json"));rejections={}
    for k,q in neg.items():
        d=out/"negative"/k;ck(load(d/"request.json")==q,"negative request")
        z=load(d/"result.json");ck(z["steps"]==0 and z["unchanged"] and bool(z["reason"]) and z["allocations"]==0,"rejection")
        rejections[k]=z
    return dict(dt=dt,steps=4*n+n+mid,restores=1,negative_count=len(neg),rejections=rejections,cases=results,pass_all=True)
def archive(dt,out,target):
    verdict=verify(dt,out);target.mkdir();(target/"data").mkdir();aliases={}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        key=p.relative_to(out).as_posix()
        with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
        v=dict(sha256=h,bytes=p.stat().st_size)
        if key=="resume/trace.jsonl":aliases[key]=dict(source="accessible/trace.jsonl",skip_lines=round(1.2/dt),**v);continue
        dst=target/"data"/h
        if dst.exists():equal(p,dst)
        else:shutil.copyfile(p,dst)
        aliases[key]=dict(source="data/"+h,**v)
    put(target/"aliases.json",aliases);put(target/"verdict.json",verdict)
    print("B1_VERDICT="+json.dumps({**{k:v for k,v in verdict.items() if k not in ("cases","rejections")},"cases":{k:{x:y for x,y in v.items() if x!="signature"} for k,v in verdict["cases"].items()}},sort_keys=True),flush=True)
def readback(dt,target,out):
    aliases=load(target/"aliases.json");out.mkdir()
    for key,v in aliases.items():
        ck(not Path(key).is_absolute() and ".." not in Path(key).parts,"safe path")
        if "skip_lines" in v:continue
        ck(v["source"]=="data/"+v["sha256"],"alias")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True);os.link(target/v["source"],dst)
    for key,v in aliases.items():
        if "skip_lines" not in v:continue
        ck(key=="resume/trace.jsonl" and v["source"]=="accessible/trace.jsonl" and v["skip_lines"]==round(1.2/dt),"suffix alias")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True)
        with (out/v["source"]).open("rb") as f,dst.open("wb") as g:
            for _ in range(v["skip_lines"]):ck(bool(f.readline()),"suffix cursor")
            shutil.copyfileobj(f,g)
    for key,v in aliases.items():
        p=out/key
        with p.open("rb") as f:ck(hashlib.file_digest(f,"sha256").hexdigest()==v["sha256"] and p.stat().st_size==v["bytes"],"alias hash")
    ck({v["source"] for v in aliases.values() if "skip_lines" not in v}=={p.relative_to(target).as_posix() for p in (target/"data").iterdir()},"coverage")
    ck(verify(dt,out)==load(target/"verdict.json"),"stored verdict")
    print("B1_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode=="archive":archive(dt,Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="readback":readback(dt,Path(sys.argv[3]),Path(sys.argv[4]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
