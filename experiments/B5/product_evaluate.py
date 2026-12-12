"""Package and exact direct/facade composition verifier (no runtime imports)."""
import copy,hashlib,json,subprocess,sys,zipfile
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def load(p):return json.loads(p.read_bytes())
def ck(v,msg):
    if not v:raise AssertionError(msg)
def main(stage,out):
    root=Path(__file__).resolve().parent
    out.mkdir();p=out/"bundle.zip";r=out/"repeat.zip"
    for z in (p,r):subprocess.run([sys.executable,str(root/"build_product.py"),"build",str(z)],check=True)
    ck(p.read_bytes()==r.read_bytes(),"deterministic bundle")
    with zipfile.ZipFile(p) as z:
        ck(len(z.namelist())==len(set(z.namelist())),"unique members");z.extractall(stage)
    subprocess.run([sys.executable,str(root/"build_product.py"),"verify",str(stage)],check=True)
    total=0
    for name,profile,dt,file in (("dynamic-coarse","community",.001,"example_candidate.json"),("dynamic-fine","community",.0005,"example_candidate.json"),("population","population",.001,"example_population.json")):
        c=load(stage/"reference"/file);c["dt"]=dt;steps=round(.24/dt);cut=round(.08/dt)
        q=dict(profile=profile,config=c,steps=steps,cut=cut,commands={str(round(.06/dt)):{"A":1}} if profile=="community" else {})
        d=out/name;d.mkdir()
        def call(mode,extra=None):
            request=dict(q,mode=mode)| (extra or {})
            subprocess.run([sys.executable,str(root/"product_probe.py"),str(stage),str(d/mode)],input=canon(request),check=True,cwd=stage,timeout=300)
        call("direct");call("prefix");cp=load(d/"prefix/final.json");call("restore",dict(checkpoint=cp))
        a,b,c0=(d/x for x in ("direct","prefix","restore"))
        ck((a/"initial.json").read_bytes()==(b/"initial.json").read_bytes(),"initial observations")
        ck((a/"cut.json").read_bytes()==(b/"final.json").read_bytes()==(c0/"readback.json").read_bytes(),"exact cut/readback")
        ck((a/"final.json").read_bytes()==(c0/"final.json").read_bytes(),"exact final")
        ck((a/"trace.jsonl").read_bytes()==(b/"trace.jsonl").read_bytes()+(c0/"trace.jsonl").read_bytes(),"all local observations and receipts")
        ck(load(c0/"initial.json")==json.loads((b/"trace.jsonl").read_bytes().splitlines()[-1]),"restored observations")
        for x,n in ((a,steps),(b,cut),(c0,steps-cut)):
            ck(load(x/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/1"),"native counts")
            total+=n
        neg=load(b/"negatives.json");ck(set(neg)==({"owner","profile","positive"} if profile=="population" else {"owner","profile"}),"negative coverage")
        p0=load(a/"final.json")["payload"]
        if profile=="community":
            rec=p0["native"]["payload"]["record"]
            ck(rec["topology"]["owners"]["G"]=="A" and len(rec["history"])==1 and p0["ledger"]["A"]["paid"]==1 and p0["ledger"]["B"]["paid"]==0,"candidate growth and actuation")
        else:ck(all(x["x"]==0 and x["d"]==0 for x in p0["stocks"].values()),"independent finite stocks")
        print("B5_PRODUCT_CASE_PASS="+name,flush=True)
    ck(total==1920,"planned steps")
    verdict=dict(pass_all=True,steps=total,bundle_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),profiles=2,restores=3,negatives=7)
    (out/"verdict.json").write_bytes(canon(verdict)+b"\n")
    print("B5_PRODUCT_VERDICT="+json.dumps(verdict,sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
