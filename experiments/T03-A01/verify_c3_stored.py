"""Clean offline readback: verify original CI archive digests, every member,
lossless aliases, all cursors, source identities, suffix hashes and verdict."""
import base64,gzip,hashlib,io,json,tarfile,sys
from pathlib import Path
from c3_cases import matrix,canon,sha,ROOT
EXPECTED={
"B01":(14,802195,29996277,"30bd037a81bd349d657ff853bfbab245ef9715344a7ef3aeed9bfe92da78b053","2f1fe14f5f6ea08a02391c6012bb61c450290c9c18f881b6307f24f96b523c1f"),
"C01":(16,903643,34683044,"732d2d4beb6a7433bb53c6422673340db35c98b43680f5892e973216a0d72488","63a8de803390d6fa004adcace97d7e7585bf9f7d1c339e92676b85c4ea64e9d5")}
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def verify(p):
    src=ROOT/"results/T03-A01/C3"/p
    ix=json.loads((src/"index.json").read_bytes());n,b,r,h,vh=EXPECTED[p]
    ck((ix["chunks"],ix["gzip_bytes"],ix["raw_bytes"],ix["gzip_sha256"],ix["chunk_bytes"])==(n,b,r,h,60000),"original archive index")
    ck({x.name for x in src.glob("chunk-*.b64")}=={f"chunk-{i:05d}.b64" for i in range(n)},"chunk set")
    parts=[]
    for i in range(n):
        z=base64.b64decode((src/f"chunk-{i:05d}.b64").read_text().strip(),validate=True)
        ck(len(z)==min(60000,b-i*60000),"chunk length");parts.append(z)
    raw=b"".join(parts);ck(len(raw)==b and sha(raw)==h,"archive SHA")
    cases=matrix()[p];expected={"verdict.json"}|{f"row-{q['index']:02d}/{f}" for q in cases for f in ("initial.json","trace.jsonl","checkpoint.json","final.json","run.json","comparison.json")}
    ck(set(ix["files"])==expected,"member set")
    data={}
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r|gz") as tar:
        for m in tar:
            ck(m.isfile() and m.name in expected and m.name not in data,"unexpected member")
            z=tar.extractfile(m).read()
            ck(dict(bytes=len(z),sha256=sha(z))==ix["files"][m.name],"member digest")
            data[m.name]=z
    ck(set(data)==expected and sum(map(len,data.values()))==r,"member coverage")
    ck(sha(data["verdict.json"])==vh,"original verdict hash")
    original=json.loads(data["verdict.json"])
    ck(original==json.loads((src/"runner-verdict.json").read_bytes()),"runner verdict")
    rows=[]
    for q in cases:
        folder=f"row-{q['index']:02d}/"
        def get(f):return data[folder+f]
        def obj(f):return json.loads(get(f))
        ev=obj("comparison.json");initial=obj("initial.json");checkpoint=obj("checkpoint.json");final=obj("final.json");run=obj("run.json")
        ck(ev["case"]=={k:v for k,v in q.items() if k!="row"},"case identity")
        ck(ev["source_hashes"]=={k:q["row"][k] for k in ("input_sha256","description_sha256","operations_sha256")},"source hash")
        ck(initial["record"]["native"]["step"]==0 and final["native"]["step"]==q["steps"],"initial/final cursor")
        ck(sha(canon(checkpoint["payload"]))==checkpoint["sha256"],"native checkpoint digest")
        ck(checkpoint["payload"]["record"]["native"]["step"]==q["cut"],"cut cursor")
        fset=("initial.json","trace.jsonl","checkpoint.json","final.json","run.json")
        alias={m+"/"+f:dict(source=f,bytes=len(get(f)),sha256=sha(get(f))) for m in ("baseline","catalog","replay") for f in fset}
        hs=hashlib.sha256();ns=0;size=0;last=None;count=0
        for i,line in enumerate(io.BytesIO(get("trace.jsonl")),1):
            x=json.loads(line);count=i;last=x["record"];ck(last["native"]["step"]==i,"trace cursor")
            if i==q["cut"]:ck(canon(last)==canon(checkpoint["payload"]["record"]),"checkpoint at cut")
            if i>q["cut"]:hs.update(line);ns+=1;size+=len(line)
        ck(count==q["steps"] and ns==q["steps"]-q["cut"] and canon(last)==canon(final),"final/suffix")
        alias.update({"restore/restored.json":dict(source="checkpoint.json",bytes=len(get("checkpoint.json")),sha256=sha(get("checkpoint.json"))),"restore/final.json":dict(source="final.json",bytes=len(get("final.json")),sha256=sha(get("final.json"))),"restore/trace.jsonl":dict(source="trace.jsonl",skip_lines=q["cut"],bytes=size,sha256=hs.hexdigest())})
        ck(ev["aliases"]==alias,"lossless aliases")
        ck(run==dict(start=0,end=q["steps"],steps=q["steps"],trace_sha256=sha(get("trace.jsonl")),final_sha256=sha(get("final.json"))),"full run")
        rr=dict(start=q["cut"],end=q["steps"],steps=ns,trace_sha256=hs.hexdigest(),final_sha256=sha(get("final.json")))
        ck(ev["restore_run"]==rr,"restore run")
        ck(set(ev["workers"])=={"baseline","catalog","replay","restore"},"worker set")
        for m,z in ev["workers"].items():ck(z["accepted"] is True and z["allocations"]>0 and z["result"]==(rr if m=="restore" else run),"worker result")
        neg=ev["negative"]
        ck(set(neg)=={"wrong-profile","wrong-identity","outer-digest","native-digest","wrong-cursor"}|({"cross-profile-native"} if q["dt"]==.001 else set()),"negative set")
        for k,z in neg.items():
            ck(z["reason"] and z["allocations"]==0 and z["dispatches"]==(0 if k in ("wrong-profile","wrong-identity","outer-digest") else 1),"negative counters")
            if k=="cross-profile-native":
                other="C01" if p=="B01" else "B01"
                hist=json.loads((ROOT/"results"/("T02-"+other)/"full/coarse/index.json").read_bytes())
                ck(z["foreign"]==dict(profile=other,member="row-06/cut-490.json",sha256=hist["files"]["row-06/cut-490.json"]["sha256"]),"foreign provenance")
        rows.append(dict(index=q["index"],steps=q["steps"],suffix=ns,negatives=len(neg),trace_sha=sha(get("trace.jsonl")),checkpoint_sha=sha(get("checkpoint.json")),suffix_sha=hs.hexdigest()))
    verdict=dict(profile=p,pass_all=True,baseline_exact=True,replay_exact=True,restore_exact=True,rows=rows,steps_per_pass=sum(x["steps"] for x in rows),suffix_steps=sum(x["suffix"] for x in rows),negatives=sum(x["negatives"] for x in rows))
    ck(verdict==original and canon(verdict)==data["verdict.json"],"exact original verdict")
    print("C3_STORED_VERDICT="+json.dumps(verdict,sort_keys=True),flush=True)
    print("C3_STORED_EXACT="+p,flush=True)
if __name__=="__main__":verify(sys.argv[1])
