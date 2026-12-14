"""B5-MP independent archived product comparison; no runtime imports."""
import hashlib,json,math,subprocess,sys
from pathlib import Path
from composition_product_evaluate import load,canon,ck,equal,compare
# Adapt predecessor projection to B5-M strict momentum bound.
def projection(a,b,impact,path=()):
    # All keys retained, with the single documented exception of opaque native vector bytes.
    if isinstance(b,dict):
        ck(type(a)==dict and set(a)==set(b),("keys",path))
        for k,v in b.items():projection(a[k],v,impact,path+(k,))
    elif isinstance(b,list):
        ck(type(a)==list and len(a)==len(b),("length",path))
        for x,y in zip(a,b):projection(x,y,impact,path)
    elif path==("record","vector"):
        ck(type(a)==str and type(b)==str and len(a)==len(b),("vector representation",path))
    elif type(b)==float:
        k=path[-1];tol=1e-9
        if k in ("t","recipe_t"):tol=1e-10
        elif k in ("pos","C","L","contacts","members","gap","native","geometric"):tol=1e-8
        elif k in ("M","I"):tol=1e-8 if impact else 1e-12
        elif k in ("K","loss","heat","exchange","exchange_J","work_J","actuator_heat_J","external_work_J"):tol=1e-8 if impact else 1e-9
        elif "collisions" in path:tol=1e-8
        ck(type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=tol,(path,a,b,tol))
    else:ck(type(a)==type(b) and a==b,(path,a,b))


def main(stage,archive,out,resolution):
    dt={"coarse":.001,"fine":.0005}[resolution]
    probe=Path(__file__).with_name("combined_maintenance_product_probe.py").resolve()
    cases=["H","P","M","E","C","Q"] if resolution=="coarse" else ["H","C","Q"]
    total=0;results={}
    base={"profile","observe-owner","receipt-owner","command-bool","command-owner","command-range","wear-binding","config-binding","source-binding","cursor-binding","nonfinite-vector","forbidden-pulse"}
    for name in cases:
        src=archive/resolution/name
        q=load(src/"request.json");p="combined-maintenance"
        ck(q["profile"]=="combined" and q["config"]["base"]["dt"]==dt and q["wear"] is True and q["steps"]==round(.64/dt),"frozen request")
        cut=round({"H":.045,"P":.079,"M":.20,"E":.439,"C":.06,"Q":.06}[name]/dt);dest=out/name;dest.mkdir()
        def call(mode,**kw):
            req=dict(q,mode=mode,cut=cut,product_profile=p,case=name,**kw)
            subprocess.run([sys.executable,"-B",str(probe),str(stage),str(dest/mode)],input=canon(req),cwd=stage,timeout=300,check=True)
        call("direct");call("prefix");call("restore",checkpoint=load(dest/"prefix/final.json"))
        a,b,r=(dest/x for x in ("direct","prefix","restore"))
        for n in ("initial_checkpoint.json","initial.json"):equal(a/n,b/n)
        equal(a/"cut.json",b/"final.json");equal(a/"cut.json",r/"initial_checkpoint.json");equal(a/"final.json",r/"final.json")
        trace=(a/"trace.jsonl").read_bytes()
        ck(trace==(b/"trace.jsonl").read_bytes()+(r/"trace.jsonl").read_bytes(),"trace parity")
        rows=[json.loads(l) for l in trace.splitlines()]
        ck(load(r/"initial.json")==rows[cut-1],"restore observation")
        # Stream the large scientific trace; retain only the required cut record.
        n=0;cut_record=None
        with (src/"trace.jsonl").open() as f:
            for line in f:
                y=json.loads(line)
                if y.get("stage")!="settled":continue
                x=rows[n];n+=1
                ck(x["cursor"]==y["record"]["step"] and x["receipts"]==y["receipts"],"cursor/receipt")
                projection(x["local"],y["public"],False)
                if n==cut:cut_record=y["record"]
        ck(n==len(rows)==q["steps"] and cut_record is not None,"trace length/cut")
        def validated(path):
            cp=load(path);ck(cp["sha256"]==hashlib.sha256(canon(cp["payload"])).hexdigest(),"digest");return cp["payload"]
        for actual,archived in ((a/"initial_checkpoint.json",src/"initial.json"),(a/"final.json",src/"final.json")):
            projection(validated(actual),validated(archived),False)
        cp=validated(a/"cut.json");old_cut=src/("cut-"+str(cut)+".json")
        if old_cut.exists():projection(cp,validated(old_cut),False)
        else:
            ck(name=="Q","only Q lacks archived cut")
            projection(cp["record"],cut_record,False,("record",))
        neg=base|{"command-nan","command-negative-oversize","yield-bool","negative-substrate"}
        if name in ("P","C","Q"):neg.add("multiple-nonzero")
        if name=="M":neg|={"cross-to-viability","cross-from-viability"}
        reasons=load(b/"negatives.json");ck(set(reasons)==neg and all(reasons.values()),"negative coverage")
        for folder,n in ((a,q["steps"]),(b,cut),(r,q["steps"]-cut)):
            ck(load(folder/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/7"),"counts")
            total+=n
        results[name]=dict(profile=p,steps=2*q["steps"],restores=1,negatives=len(neg))
        print("B5_MP_CASE_PASS="+resolution+"/"+name,flush=True)
    ck(total==2*len(cases)*round(.64/dt) and total==7680 and len(results)==len(cases),"frozen counts")
    verdict=dict(pass_all=True,steps=total,restores=len(cases),cases=results,bundle_sha256=hashlib.sha256((out.parent/"bundle.zip").read_bytes()).hexdigest())
    (out/"verdict.json").write_bytes(canon(verdict));print("B5_MP_VERDICT="+canon(verdict).decode(),flush=True)
if __name__=="__main__":main(*map(lambda x:Path(x).resolve(),sys.argv[1:4]),sys.argv[4])
