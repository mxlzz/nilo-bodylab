"""C3 independent comparison harness; native worker receives no historical evidence."""
import base64,copy,gzip,hashlib,io,json,shutil,subprocess,sys,tarfile
from pathlib import Path
from c3_cases import matrix,canon,sha,ROOT
from trajectory_io import sha_file
HERE=Path(__file__).resolve().parent
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def request(q):return dict(profile=q["profile"],identity=q["identity"])
def load(path):return json.loads(path.read_bytes())
def equal(a,b):
    if a.stat().st_size!=b.stat().st_size:return False
    with a.open("rb") as f,b.open("rb") as g:
        while True:
            x=f.read(1<<20);y=g.read(1<<20)
            if x!=y:return False
            if not x:return True
def historical_foreign(profile):
    # Coarse .49 cut of the preregistered case in the other profile.
    p="C01" if profile=="B01" else "B01"
    src=ROOT/"results"/("T02-"+p)/"full/coarse"
    idx=load(src/"index.json");v=load(src/"verdict.json")
    ck(v["index"]==idx and v["physics"]["C3"] and v["persistence"]["C4"],"historical acceptance")
    packed=b"".join(base64.b64decode((src/f"chunk-{i:05d}.b64").read_text().strip(),validate=True) for i in range(idx["chunks"]))
    ck(len(packed)==idx["gzip_bytes"] and sha(packed)==idx["gzip_sha256"],"foreign archive hash")
    key="row-06/cut-490.json";raw=None
    with tarfile.open(fileobj=io.BytesIO(packed),mode="r|gz") as t:
        for m in t:
            if m.name==key:
                ck(raw is None and m.isfile(),"foreign member")
                raw=t.extractfile(m).read()
    ck(raw is not None and len(raw)==idx["files"][key]["bytes"] and sha(raw)==idx["files"][key]["sha256"],"foreign member hash")
    return json.loads(raw),dict(profile=p,member=key,sha256=sha(raw))
def setup(stage,data):
    ck(not (stage/"results").exists(),"runtime historical results")
    sys.path.insert(0,str(stage/"experiments/T03-A01"))
    from dynamic_entry import DynamicCatalog,wrap
    return DynamicCatalog((data/"catalog.json").read_bytes()),wrap
def run(mode,profile,stage,data,out):
    cases=matrix()[profile];c,wrap=setup(stage,data)
    if mode=="replay":cases=list(reversed(cases))
    for q in cases:
        r=q["row"];dest=out/mode/f"row-{q['index']:02d}"
        dest.parent.mkdir(parents=True,exist_ok=True);req=request(q)
        ck(canon(c.inspect(**req))==canon(r["description"]),"literal mapping")
        before=canon(req);old=c.dispatches
        if mode=="baseline":
            payload=dict(profile=profile,input=r["input"],dt=r["dt"],operations=r["operations"],cut=q["cut"])
            proc=subprocess.run([sys.executable,str(HERE/"dynamic_baseline.py"),str(dest)],input=canon(payload),capture_output=True,timeout=300)
            if proc.returncode:raise RuntimeError(proc.stderr.decode(errors="replace"))
            z=json.loads(proc.stdout)
        else:z=c.run(req,q["cut"],dest)
        ck(z["accepted"] and z["allocations"]>0 and z["result"]["steps"]==q["steps"] and z["result"]["start"]==0,"positive run")
        ck(canon(req)==before and c.dispatches-old==(0 if mode=="baseline" else 1),"dispatch/mutation")
        (dest/"worker.json").write_bytes(canon(z))
        print("C3_CASE="+mode+" "+profile+" "+str(q["index"]),flush=True)
def restore(profile,stage,data,out,index):
    q=next(x for x in matrix()[profile] if x["index"]==index)
    c,wrap=setup(stage,data);req=request(q);src=out/"catalog"/f"row-{index:02d}"
    obj=load(src/"checkpoint.json");env=wrap(req,obj)
    dest=out/"restore"/f"row-{index:02d}";dest.parent.mkdir(parents=True,exist_ok=True)
    before=canon(env);z=c.restore(req,env,q["cut"],dest)
    ck(z["accepted"] and z["allocations"]>0 and z["result"]["start"]==q["cut"] and z["result"]["steps"]==q["steps"]-q["cut"],"restore positive")
    ck(c.dispatches==1 and canon(env)==before,"restore mutation")
    (dest/"worker.json").write_bytes(canon(z))
    neg={}
    def outer(name,bad):
        old=c.dispatches;original=canon(bad);path=dest/name
        try:c.restore(req,bad,q["cut"],path)
        except ValueError as e:neg[name]=dict(reason=str(e),dispatches=0,allocations=0)
        else:raise AssertionError("accepted "+name)
        ck(c.dispatches==old and canon(bad)==original and not path.exists(),"outer reject")
    other="B01" if profile=="C01" else "C01"
    outer("wrong-profile",wrap(dict(profile=other,identity=req["identity"]),obj))
    alt=next(x["identity"] for x in c.list() if x["profile"]==profile and x["identity"]!=req["identity"])
    outer("wrong-identity",wrap(dict(profile=profile,identity=alt),obj))
    bad=copy.deepcopy(env);bad["sha256"]="0"*64;outer("outer-digest",bad)
    def native(name,bad,cut,reason):
        old=c.dispatches;original=canon(bad);path=dest/name
        r=c.restore(req,bad,cut,path)
        ck(not r["accepted"] and r["allocations"]==0 and reason in r["reason"],"native reject "+name+str(r))
        ck(c.dispatches==old+1 and canon(bad)==original and not path.exists(),"native reject mutation")
        neg[name]=dict(reason=r["reason"],dispatches=1,allocations=r["allocations"])
    bad=copy.deepcopy(obj);bad["sha256"]="0"*64
    native("native-digest",wrap(req,bad),q["cut"],"digest")
    native("wrong-cursor",env,q["cut"]+1,"cut")
    if q["dt"]==.001:
        foreign,meta=historical_foreign(profile)
        native("cross-profile-native",wrap(req,foreign),q["cut"],"metadata")
        neg["cross-profile-native"]["foreign"]=meta
    ck(len(neg)==5+int(q["dt"]==.001),"negative coverage")
    (dest/"negatives.json").write_bytes(canon(neg))
def compare(profile,out,archive):
    cases=matrix()[profile];rows=[]
    archive.mkdir(parents=True,exist_ok=False)
    for q in cases:
        name=f"row-{q['index']:02d}"
        b,c,r=(out/m/name for m in ("baseline","catalog","replay"))
        s=out/"restore"/name;target=archive/name;target.mkdir()
        files={}
        for f in ("initial.json","trace.jsonl","checkpoint.json","final.json","run.json"):
            ck(equal(b/f,c/f) and equal(b/f,r/f),"same-host equality "+name+"/"+f)
            files[f]=dict(bytes=(b/f).stat().st_size,sha256=sha_file(b/f))
            shutil.copyfile(b/f,target/f)
        workers={m:load(out/m/name/"worker.json") for m in ("baseline","catalog","replay","restore")}
        for m in ("baseline","catalog","replay"):
            z=workers[m]
            ck(z["accepted"] and z["result"]==load(b/"run.json") and z["result"]["trace_sha256"]==files["trace.jsonl"]["sha256"],"worker run")
        ck(equal(b/"checkpoint.json",s/"restored.json") and equal(b/"final.json",s/"final.json"),"restored state")
        h=hashlib.sha256();count=0;last=None
        with (b/"trace.jsonl").open("rb") as f,(s/"trace.jsonl").open("rb") as g:
            for i,line in enumerate(f,1):
                row=json.loads(line);ck(row["record"]["native"]["step"]==i,"step cursor")
                if i==q["cut"]:ck(canon(row["record"])==canon(load(b/"checkpoint.json")["payload"]["record"]),"checkpoint record")
                if i>q["cut"]:
                    got=g.readline();ck(got==line,"suffix exact");h.update(got);count+=1
                last=row["record"]
            ck(not g.read(1),"extra suffix")
        ck(i==q["steps"] and count==q["steps"]-q["cut"] and canon(last)==canon(load(b/"final.json")),"trace count/final")
        info=load(s/"run.json")
        ck(info["trace_sha256"]==h.hexdigest() and info["steps"]==count and workers["restore"]["result"]==info,"suffix hash")
        neg=load(s/"negatives.json")
        ck(set(neg)=={"wrong-profile","wrong-identity","outer-digest","native-digest","wrong-cursor"}|({"cross-profile-native"} if q["dt"]==.001 else set()),"controls")
        ck(all(x["reason"] and x["allocations"]==0 for x in neg.values()),"negative verdict")
        # Preserve byte-identical streams once, with exact path/hash alias records.
        aliases={m+"/"+f:dict(source=f,**v) for m in ("baseline","catalog","replay") for f,v in files.items()}
        aliases.update({"restore/restored.json":dict(source="checkpoint.json",**files["checkpoint.json"]),"restore/final.json":dict(source="final.json",**files["final.json"]),"restore/trace.jsonl":dict(source="trace.jsonl",skip_lines=q["cut"],bytes=(s/"trace.jsonl").stat().st_size,sha256=h.hexdigest())})
        evidence=dict(case={k:v for k,v in q.items() if k!="row"},source_hashes={k:q["row"][k] for k in ("input_sha256","description_sha256","operations_sha256")},aliases=aliases,workers=workers,restore_run=info,negative=neg)
        (target/"comparison.json").write_bytes(canon(evidence))
        rows.append(dict(index=q["index"],steps=q["steps"],suffix=count,negatives=len(neg),trace_sha=files["trace.jsonl"]["sha256"],checkpoint_sha=files["checkpoint.json"]["sha256"],suffix_sha=h.hexdigest()))
    verdict=dict(profile=profile,pass_all=True,baseline_exact=True,replay_exact=True,restore_exact=True,rows=rows,steps_per_pass=sum(x["steps"] for x in rows),suffix_steps=sum(x["suffix"] for x in rows),negatives=sum(x["negatives"] for x in rows))
    (archive/"verdict.json").write_bytes(canon(verdict));print("C3_VERDICT="+json.dumps(verdict,sort_keys=True),flush=True)
if __name__=="__main__":
    mode,profile=sys.argv[1:3]
    if mode=="compare":compare(profile,Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="restore":restore(profile,Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]),int(sys.argv[6]))
    else:run(mode,profile,Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]))
