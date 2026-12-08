"""Offline A02 matrix and exact fresh-process persistence comparison."""
import base64,copy,hashlib,io,json,os,shutil,subprocess,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"T04-A01"))
from evaluate_c1 import ROOT,canon,ck,rows,split
from evaluate_c3 import historical,equal,desc
from evaluate_no_command import verify_no_command
def h(x):return hashlib.sha256(canon(x)).hexdigest()
def load(p):return json.loads(p.read_bytes())
def write(p,x):p.write_bytes(canon(x)+b"\n")
def eq(a,b,why):ck(canon(a)==canon(b),why)
def plan(dt):
    rr=[r for r in rows() if r["dt"]==dt];ck(len(rr)==2,"dt rows")
    return [("baseline",r,[round(.04/dt)]) for r in rr]+[(m,rr[0],[round(.02/dt),round(.04/dt)]) for m in ("absent","zero")]
def path(out,m,r):return out/m/f"row-{r['index']:02d}"
def config(m,r):
    return dict(contract=split(r["description"]),command=None if m=="absent" else dict(owner=r["input"]["bindings"]["core_owner"],command=int(m=="baseline")),horizon=r["end_s"] if m=="baseline" else .06)
def dispatch(stage,q,out):
    ck(not (stage/"results").exists(),"runtime isolation")
    out.parent.mkdir(parents=True,exist_ok=True)
    proc=subprocess.run([sys.executable,str(stage/"experiments/T04-A02/worker.py"),str(out)],input=canon(q),capture_output=True,timeout=300,cwd=stage)
    if proc.returncode:raise RuntimeError(proc.stderr.decode(errors="replace"))
    eq(json.loads(proc.stdout),load(out/"worker.json"),"worker receipt")
    return load(out/"worker.json")
def legacy(dt):
    batch="coarse" if dt==.001 else "fine";root=ROOT/"results/T02-B01/full"/batch
    idx=load(root/"index.json")
    packed=b"".join(base64.b64decode((root/f"chunk-{i:05d}.b64").read_text().strip(),validate=True) for i in range(idx["chunks"]))
    ck(len(packed)==idx["gzip_bytes"] and hashlib.sha256(packed).hexdigest()==idx["gzip_sha256"],"legacy archive digest")
    name=f"row-{2 if dt==.001 else 9:02d}/cut-{round(.49/dt)}.json"
    with tarfile.open(fileobj=io.BytesIO(packed),mode="r:gz") as t:raw=t.extractfile(name).read()
    ck(len(raw)==idx["files"][name]["bytes"] and hashlib.sha256(raw).hexdigest()==idx["files"][name]["sha256"],"legacy member")
    result=json.loads(raw);ck(result["payload"]["schema"]==5,"legacy schema5")
    return result
def negatives(m,r,cut,obj,old):
    q=dict(mode="negative",**config(m,r),cut=cut,checkpoint=obj)
    def case(name,fn,rehashed=True):
        z=copy.deepcopy(q);fn(z)
        if rehashed:
            x=z["checkpoint"];x["sha256"]=h({k:x[k] for k in ("namespace","schema","payload")})
        return name,z
    return [
      case("namespace",lambda z:z["checkpoint"].update(namespace="other")),
      case("legacy-schema5",lambda z:z.update(checkpoint=old),False),
      case("digest",lambda z:z["checkpoint"].update(sha256="0"*64),False),
      case("template-instance",lambda z:z["checkpoint"]["payload"]["meta"].update(instances_sha="0"*64)),
      case("scene-operation",lambda z:z["checkpoint"]["payload"]["meta"].update(operations_sha="0"*64)),
      case("source-environment",lambda z:z["checkpoint"]["payload"]["meta"]["sources"].update({"T04-A02/persistence.py":"0"*64})),
      case("expected-cut",lambda z:z.update(cut=round(.02/r["dt"]) if cut==round(.04/r["dt"]) else round(.04/r["dt"]))),
      case("horizon",lambda z:z.update(horizon=.06 if m=="baseline" else r["end_s"])),
      case("admission-debit",lambda z:z["checkpoint"]["payload"]["state"]["record"]["actuator"].update(debit=99)),
      case("owner-stock",lambda z:z["checkpoint"]["payload"]["state"]["record"]["native"]["states"][r["input"]["bindings"]["core_owner"]].update(E=-1)),
      case("vector",lambda z:z["checkpoint"]["payload"]["state"]["record"]["native"].update(vector="AAAA")),
      case("cursor-witness",lambda z:z["checkpoint"]["payload"]["witness"].pop())
    ]
def execute(dt,mode,stage,out):
    pp=plan(dt)
    if mode=="capture":
        for m,r,cuts in pp:
            dest=path(out,m,r)
            z=dispatch(stage,dict(mode="capture",**config(m,r),cuts=cuts),dest)
            ck(z["steps"]==round(config(m,r)["horizon"]/dt) and z["loader_steps"]==0,"capture step count")
            print("A02_CAPTURE="+m+"/"+str(r["index"]),flush=True)
    elif mode=="restore":
        for m,r,cuts in pp:
            for cut in cuts:
                obj=load(path(out,m,r)/f"cut-{cut}.json");dest=path(out,m,r)/"resume"/str(cut)
                z=dispatch(stage,dict(mode="restore",**config(m,r),cut=cut,checkpoint=obj),dest)
                ck(z["steps"]==round(config(m,r)["horizon"]/dt)-cut and z["loader_steps"]==0,"fresh resume count")
                print("A02_RESTORE="+m+"/"+str(r["index"])+"/"+str(cut),flush=True)
    elif mode=="negative":
        old=legacy(dt)
        for m,r,cuts in (pp[0],pp[2]):
            cut=cuts[-1];p=path(out,m,r);obj=load(p/f"cut-{cut}.json")
            dest=p/"negative";dest.mkdir();records={}
            for name,q in negatives(m,r,cut,obj,old):
                z=dispatch(stage,q,dest/name)
                ck(z["unchanged"] and z["loader_steps"]==z["steps"]==0 and bool(z["reason"]),"negative")
                records[name]=dict(request_sha=h(q),result=z)
            write(dest/"index.json",records)
            print("A02_NEGATIVES="+m+"/"+str(r["index"]),flush=True)
    else:raise ValueError(mode)
def suffix(src,dst,cut):
    with src.open("rb") as f,dst.open("rb") as g:
        for _ in range(cut):ck(bool(f.readline()),"suffix start")
        n=0
        for line in f:ck(g.readline()==line,"suffix mismatch "+str(cut+n+1));n+=1
        ck(not g.read(1),"extra suffix")
    return n
def horizon(p):
    x=load(p/"horizon.json")
    ck(x["reason"]=="admitted horizon","horizon reason");eq(x["before"],x["after"],"horizon unchanged")
    eq(x["before"]["record"],load(p/"final.json"),"horizon final")
def verify(dt,out):
    pp=plan(dt);captures=restored=rejects=0;cases=[];aliases={};old=legacy(dt)
    for m,r,cuts in pp:
        p=path(out,m,r);cfg=config(m,r);end=round(cfg["horizon"]/dt);z=load(p/"worker.json")
        ck(z["steps"]==end and z["loader_steps"]==0,"capture counts");captures+=end
        meta=load(p/"boundary.json");initial=load(p/"initial.json")["record"];a=meta["admission"]
        eq(a["request"],cfg["command"],"admission request");eq(a["receipt"],None if m=="absent" else m=="baseline","receipt")
        want=copy.deepcopy(a["neutral"]["record"])
        if m=="baseline":
            want["native"]["states"][r["input"]["bindings"]["core_owner"]]["E"]-=4
            want["actuator"]=dict(reason=None,command=1.0,debit=4,phase="active",escrow=.1,heat=0.,work=0.)
        eq(want,initial,"initial debit only");horizon(p)
        witness=[];i=0
        with (p/"trace.jsonl").open("rb") as f,(p/"public.jsonl").open("rb") as g:
            for i,line in enumerate(f,1):
                t=json.loads(line);public=json.loads(g.readline());rec=t["record"]
                ck(rec["native"]["step"]==i and abs(rec["native"]["physical"]["t"]-i*dt)<=1e-10,"clock")
                ck(set(public)=={"range_m","velocity_body_m_s","reserve_J"} and public["reserve_J"]==.025*rec["native"]["states"][r["input"]["bindings"]["core_owner"]]["E"],"public observation")
                if i<=max(cuts):witness.append(t)
                if i in cuts:
                    o=load(p/f"cut-{i}.json");q=o["payload"];eq(q["witness"],witness,"exact prefix witness")
                    eq(q["state"]["record"],rec,"checkpoint state");eq(q["state"]["public"],public,"checkpoint observation")
                    ck(o["namespace"]=="bodylab.t04.live" and o["schema"]==1 and o["sha256"]==h({k:o[k] for k in ("namespace","schema","payload")}),"checkpoint envelope")
                    eq(q["meta"]["contract"],cfg["contract"],"contract binding")
                    eq(q["meta"]["admission"],dict(request=cfg["command"],receipt=a["receipt"],cursor=None if m=="absent" else 0),"checkpoint admission")
                    ck(q["meta"]["cut"]==i and q["meta"]["dt"]==dt and q["meta"]["horizon"]==cfg["horizon"],"metadata clock")
            ck(not g.read(1) and i==end,"complete streams")
        eq(rec,load(p/"final.json"),"capture final")
        for cut in cuts:
            d=p/"resume"/str(cut);w=load(d/"worker.json")
            ck(w["steps"]==end-cut and w["loader_steps"]==0 and w["allocations"]>=1,"resume steps")
            ck(equal(p/f"cut-{cut}.json",d/"restored.json"),"exact checkpoint readback")
            for k in ("trace.jsonl","public.jsonl"):
                ck(suffix(p/k,d/k,cut)==end-cut,"exact suffix count")
                aliases[(d/k).relative_to(out).as_posix()]=dict(source=(p/k).relative_to(out).as_posix(),skip_lines=cut)
            ck(equal(p/"final.json",d/"final.json") and equal(p/"horizon.json",d/"horizon.json"),"exact final and horizon")
            horizon(d);restored+=w["steps"]
            cases.append(dict(mode=m,index=r["index"],cut=cut,steps=w["steps"],loader_steps=w["loader_steps"],allocations=w["allocations"],suffix_sha=desc(d/"trace.jsonl")["sha256"]))
        if m=="baseline" and r["index"]==pp[0][1]["index"] or m=="absent":
            cut=cuts[-1];records=load(p/"negative/index.json");expected=negatives(m,r,cut,load(p/f"cut-{cut}.json"),old)
            ck(set(records)=={k for k,q in expected},"negative coverage")
            for k,q in expected:
                z=load(p/"negative"/k/"worker.json");eq(records[k],dict(request_sha=h(q),result=z),"negative evidence")
                ck(z["unchanged"] and z["steps"]==z["loader_steps"]==0 and bool(z["reason"]),"negative result")
                rejects+=1
    a,b=(path(out,m,pp[0][1]) for m in ("absent","zero"))
    for k in ("initial.json","trace.jsonl","public.jsonl","final.json","horizon.json"):ck(equal(a/k,b/k),"absent/zero exact "+k)
    for cut in pp[2][2]:
        x,y=(load(z/f"cut-{cut}.json") for z in (a,b));eq(x["payload"]["state"],y["payload"]["state"],"equal neutral state")
        ck(x["payload"]["meta"]["admission"]!=y["payload"]["meta"]["admission"],"distinct command provenance")
    physical=historical(dt,out);no=verify_no_command(pp[0][1],a)
    ck(captures==(1480 if dt==.001 else 2960) and restored==(1400 if dt==.001 else 2800) and rejects==24 and len(cases)==6,"matrix counts")
    return dict(dt=dt,capture_steps=captures,suffix_steps=restored,steps=captures+restored,restores=cases,negative_count=rejects,pass_all=True,physical=physical,no_command=no),aliases
def archive(dt,out,target):
    verdict,suffixes=verify(dt,out);target.mkdir();(target/"data").mkdir();aliases={}
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        key=p.relative_to(out).as_posix();v=desc(p)
        if key in suffixes:aliases[key]=dict(**suffixes[key],**v);continue
        dst=target/"data"/v["sha256"]
        if dst.exists():ck(equal(p,dst),"byte alias")
        else:shutil.copyfile(p,dst)
        aliases[key]=dict(source="data/"+v["sha256"],**v)
    write(target/"aliases.json",aliases);write(target/"verdict.json",verdict)
    print("A02_VERDICT="+json.dumps({k:v for k,v in verdict.items() if k not in ("physical","restores")},sort_keys=True),flush=True)
def readback(dt,target,out):
    aliases=load(target/"aliases.json")
    for key,v in aliases.items():
        if "skip_lines" in v:continue
        ck(v["source"]=="data/"+v["sha256"] and desc(target/v["source"])=={k:v[k] for k in ("bytes","sha256")},"archive hash")
        dst=out/key;dst.parent.mkdir(parents=True,exist_ok=True);os.link(target/v["source"],dst)
    for key,v in aliases.items():
        if "skip_lines" not in v:continue
        ck(v["source"] in aliases and "skip_lines" not in aliases[v["source"]],"suffix alias source")
        p=out/key;p.parent.mkdir(parents=True,exist_ok=True)
        with (out/v["source"]).open("rb") as f,p.open("wb") as g:
            for _ in range(v["skip_lines"]):ck(bool(f.readline()),"suffix cursor")
            shutil.copyfileobj(f,g)
        eq(desc(p),{k:v[k] for k in ("bytes","sha256")},"suffix alias hash")
    v,ss=verify(dt,out);eq(v,load(target/"verdict.json"),"stored verdict")
    print("A02_STORED_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode=="archive":archive(dt,Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="readback":readback(dt,Path(sys.argv[3]),Path(sys.argv[4]))
    else:execute(dt,mode,Path(sys.argv[3]),Path(sys.argv[4]))
