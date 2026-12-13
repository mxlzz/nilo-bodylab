"""Package-only oracle: compare extracted independent processes and archived endpoints."""
import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
def load(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def ck(x,msg):
    if not x:raise AssertionError(msg)
def equal(a,b):ck(a.read_bytes()==b.read_bytes(),str(a)+" != "+str(b))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def execute(stage,group,fine,out):
    root=Path(__file__).resolve().parents[2]
    probe=Path(__file__).with_name("lifecycle_product_probe.py")
    ck(not (stage/"experiments/B5/lifecycle_product_evaluate.py").exists(),"isolated stage")
    cases=[("wear-coarse",group/"coarse/life-wear",.001,True),("wear-fine",fine/"life-wear",.0005,True),("push-coarse",group/"coarse/life-push",.001,False)]
    totals=0;results={}
    negatives={"profile","observe-owner","receipt-owner","command-owner","command-value","multiple-positive","wear-binding","config-binding"}
    for name,source,dt,wear in cases:
        q=load(source/"request.json")
        ck(q["config"]["dt"]==dt and q["wear"] is wear and q["steps"]==round(.4/dt),"frozen case")
        cut=round(.1/dt);ck(cut in q["cuts"],"frozen cut")
        if name=="wear-coarse":ck(load(stage/"reference/example_lifecycle.json")==q["config"],"example exact")
        dest=out/name;dest.mkdir()
        def call(mode,**kw):
            req=dict(q,mode=mode,cut=cut,**kw)
            subprocess.run([sys.executable,"-B",str(probe),str(stage),str(dest/mode)],input=canon(req),cwd=stage,check=True,timeout=300)
        call("direct");call("prefix");call("restore",checkpoint=load(dest/"prefix/final.json"))
        a,b,c=(dest/x for x in ("direct","prefix","restore"))
        equal(a/"initial_checkpoint.json",b/"initial_checkpoint.json");equal(a/"initial.json",b/"initial.json")
        equal(a/"cut.json",b/"final.json");equal(a/"cut.json",c/"initial_checkpoint.json")
        equal(a/"final.json",c/"final.json")
        trace=(a/"trace.jsonl").read_bytes()
        ck(trace==(b/"trace.jsonl").read_bytes()+(c/"trace.jsonl").read_bytes(),"trace parity")
        ck(load(c/"initial.json")==json.loads((b/"trace.jsonl").read_bytes().splitlines()[-1]),"restore observation")
        cp=load(a/"final.json");z=cp["payload"];old=load(source/"final.json")["payload"]
        ck(cp["sha256"]==hashlib.sha256(canon(z)).hexdigest(),"checkpoint digest")
        for field in ("cursor","topology","history","states","stocks","paid","receipt"):
            ck(canon(z[field])==canon(old[field]),"frozen discrete endpoint "+field)
        actions=lambda p:[(v["step"],v["owner"],v["donor"]) for v in p["actions"]]
        ck(actions(z)==actions(old) and len(z["history"])==4,"frozen growth/action")
        ck(len(z["actions"])==(0 if wear else 2),"expected paid actions")
        ck(set(load(b/"negatives.json"))==negatives and all(load(b/"negatives.json").values()),"negatives")
        for p,n in ((a,q["steps"]),(b,cut),(c,q["steps"]-cut)):
            r=load(p/"result.json");ck(r==dict(steps=n,loader_steps=0,api="bodylab.session/2"),"steps/API")
            totals+=n
        results[name]=dict(dt=dt,wear=wear,growths=4,actions=len(z["actions"]),restores=1,negatives=len(negatives),steps=2*q["steps"])
        print("B5_F_CASE_PASS="+name,flush=True)
    ck(totals==3200,"planned native steps")
    verdict=dict(pass_all=True,cases=results,steps=totals,restores=3,negatives=24,bundle_sha256=digest(out/"bundle.zip"))
    (out/"verdict.json").write_bytes(canon(verdict)+b"\n")
    print("B5_F_VERDICT="+canon(verdict).decode(),flush=True)
if __name__=="__main__":execute(*map(Path,sys.argv[1:]))
