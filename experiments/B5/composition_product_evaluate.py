"""Frozen package parity and archived semantic comparison."""
import hashlib,json,math,subprocess,sys
from pathlib import Path
def load(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def ck(x,msg):
    if not x:raise AssertionError(msg)
def equal(a,b):ck(a.read_bytes()==b.read_bytes(),str(a)+" != "+str(b))
def compare(a,b,tol=1e-9):
    if isinstance(b,dict):
        ck(type(a)==dict and set(a)==set(b),"keys")
        for k,v in b.items():compare(a[k],v,tol)
    elif isinstance(b,list):
        ck(type(a)==list and len(a)==len(b),"list")
        for x,y in zip(a,b):compare(x,y,tol)
    elif type(b)==float:ck(type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=tol,(a,b,tol))
    else:ck(type(a)==type(b) and a==b,(a,b))
def physical(a,b):
    for k in b:
        if k=="pos":compare(a[k],b[k],1e-8)
        elif k=="bodies":
            ck(len(a[k])==len(b[k]),"bodies")
            for x,y in zip(a[k],b[k]):
                for j in y:compare(x[j],y[j],1e-12 if j in ("M","I") else 1e-8 if j in ("C","L") else 1e-9)
        else:compare(a[k],b[k],1e-8 if k in ("L","contacts") else 1e-10 if k=="t" else 1e-9)
def main(stage,coarse,fine,out):
    probe=Path(__file__).with_name("composition_product_probe.py")
    cases=[(n+"-coarse",n,coarse,.001) for n in "CWNSP"]+[("C-fine","C",fine,.0005)]
    total=0;results={}
    base={"profile","observe-owner","receipt-owner","command-bool","command-owner","command-range","environment-bool","environment-owner","environment-oversize","wear-binding","config-binding"}
    for name,case,src,dt in cases:
        source=src/case;q=load(source/"request.json");ck(q["config"]["dt"]==dt,"dt")
        cut=round(.087/dt) if case=="C" else q["cuts"][0];ck(cut in q["cuts"],"cut")
        dest=out/name;dest.mkdir()
        def call(mode,**kw):
            req=dict(q,case=case,mode=mode,cut=cut,**kw)
            subprocess.run([sys.executable,"-B",str(probe),str(stage),str(dest/mode)],input=canon(req),cwd=stage,timeout=300,check=True)
        call("direct");call("prefix");call("restore",checkpoint=load(dest/"prefix/final.json"))
        a,b,c=(dest/x for x in ("direct","prefix","restore"))
        for n in ("initial_checkpoint.json","initial.json"):equal(a/n,b/n)
        equal(a/"cut.json",b/"final.json");equal(a/"cut.json",c/"initial_checkpoint.json");equal(a/"final.json",c/"final.json")
        trace=(a/"trace.jsonl").read_bytes();ck(trace==(b/"trace.jsonl").read_bytes()+(c/"trace.jsonl").read_bytes(),"trace parity")
        ck(load(c/"initial.json")==json.loads((b/"trace.jsonl").read_bytes().splitlines()[-1]),"restore observation")
        rows=[json.loads(l) for l in trace.splitlines()]
        with (source/"trace.jsonl").open() as f:
            old=[z for line in f if (z:=json.loads(line)).get("stage")=="settled"]
        ck(len(rows)==len(old)==q["steps"],"trace length")
        for x,y in zip(rows,old):
            ck(x["cursor"]==y["record"]["step"] and x["receipts"]==y["receipts"],"cursor/receipt")
            compare(x["local"],y["public"])
        cp=load(a/"final.json");z=cp["payload"];ref=load(source/"final.json")["payload"]
        ck(cp["sha256"]==hashlib.sha256(canon(z)).hexdigest(),"digest")
        for k in ("step","history","states","stocks","topology"):ck(z["record"][k]==ref["record"][k],"record "+k)
        physical(z["record"]["physical"],ref["record"]["physical"])
        compare(z["record"]["loss"],ref["record"]["loss"])
        for k in ("paid","receipt","actions","environment","heat","ledger","environment_ledger"):compare(z[k],ref[k])
        negatives=base|({"multiple-positive","simultaneous","multiple-pulses"} if case=="C" else set())
        ck(set(load(b/"negatives.json"))==negatives and all(load(b/"negatives.json").values()),"negative coverage")
        for p,n in ((a,q["steps"]),(b,cut),(c,q["steps"]-cut)):
            ck(load(p/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/3"),"counts");total+=n
        results[name]=dict(steps=2*q["steps"],restores=1,negatives=len(negatives))
        print("B5_CP_CASE_PASS="+name,flush=True)
    ck(total==3720,"frozen steps")
    verdict=dict(pass_all=True,steps=total,restores=6,cases=results,bundle_sha256=hashlib.sha256((out/"bundle.zip").read_bytes()).hexdigest())
    (out/"verdict.json").write_bytes(canon(verdict))
    print("B5_CP_VERDICT="+canon(verdict).decode(),flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
