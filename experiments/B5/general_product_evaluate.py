"""Frozen product transfer oracle; no runtime imports."""
import hashlib,json,math,subprocess,sys
from pathlib import Path
from composition_product_evaluate import load,canon,ck,equal,compare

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
        elif k in ("pos","C","L","P","contacts","members"):tol=1e-8
        elif k in ("M","I"):tol=1e-8 if impact else 1e-12
        elif k in ("K","loss","heat","exchange","exchange_J","work_J","actuator_heat_J","external_work_J"):tol=1e-8 if impact else 1e-9
        elif "collisions" in path:tol=1e-8
        ck(type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=tol,(path,a,b,tol))
    else:ck(type(a)==type(b) and a==b,(path,a,b))

def main(stage,g,i,c,out):
    probe=Path(__file__).with_name("general_product_probe.py").resolve()
    cases=[(n+"-coarse",g/"coarse"/n,.001,"general",.20,n=="H") for n in "DRGXVZHS"]
    cases += [(n+"-fine",g/"fine"/n,.0005,"general",.20,n=="H") for n in "HS"]
    cases += [("I-coarse",i/"I",.001,"interaction",.18,True),("P-coarse",c/"P",.001,"composition",.011,False)]
    alts={p:load(src/"request.json") for _,src,_,p,_,_ in (cases[6],cases[-2],cases[-1])}
    alts={p:dict(config=q["config"],wear=q["wear"]) for p,q in alts.items()}
    total=0;results={}
    base={"profile","observe-owner","receipt-owner","command-bool","command-owner","command-range","environment-bool","environment-owner","environment-oversize","wear-binding","config-binding","source-binding","cursor-binding","nonfinite-vector"}
    for name,src,dt,p,cut_s,impact in cases:
        q=load(src/"request.json");ck(q["config"]["dt"]==dt,"dt")
        cut=round(cut_s/dt);ck(cut in q["cuts"],"cut")
        ck(q["steps"]==round((.08 if p=="composition" else .34 if p=="interaction" else .40)/dt),"horizon")
        dest=out/name;dest.mkdir()
        def call(mode,**kw):
            req=dict(q,mode=mode,cut=cut,product_profile=p,alternate_profiles=alts,**kw)
            subprocess.run([sys.executable,"-B",str(probe),str(stage),str(dest/mode)],input=canon(req),cwd=stage,timeout=300,check=True)
        call("direct");call("prefix");call("restore",checkpoint=load(dest/"prefix/final.json"))
        a,b,r=(dest/x for x in ("direct","prefix","restore"))
        for n in ("initial_checkpoint.json","initial.json"):equal(a/n,b/n)
        equal(a/"cut.json",b/"final.json");equal(a/"cut.json",r/"initial_checkpoint.json");equal(a/"final.json",r/"final.json")
        trace=(a/"trace.jsonl").read_bytes()
        ck(trace==(b/"trace.jsonl").read_bytes()+(r/"trace.jsonl").read_bytes(),"trace parity")
        ck(load(r/"initial.json")==json.loads((b/"trace.jsonl").read_bytes().splitlines()[-1]),"restore observation")
        rows=[json.loads(l) for l in trace.splitlines()]
        with (src/"trace.jsonl").open() as f:old=[z for line in f if (z:=json.loads(line)).get("stage")=="settled"]
        ck(len(rows)==len(old)==q["steps"],"trace length")
        for x,y in zip(rows,old):
            ck(x["cursor"]==y["record"]["step"] and x["receipts"]==y["receipts"],"cursor/receipt")
            compare(x["local"],y["public"],1e-9)
        for actual,archived in ((a/"initial_checkpoint.json",src/"initial.json"),(a/"cut.json",src/("cut-"+str(cut)+".json")),(a/"final.json",src/"final.json")):
            cp,prev=load(actual),load(archived)
            for obj in (cp,prev):ck(obj["sha256"]==hashlib.sha256(canon(obj["payload"])).hexdigest(),"digest")
            projection(cp["payload"],prev["payload"],impact)
        neg=base|{"cross-"+other for other in alts if other!=p}|({"simultaneous"} if p=="composition" else {"forbidden-pulse"})
        if len(q["config"]["instances"])==2:neg.add("multiple-positive")
        if len(q["config"]["donors"])==2:neg.add("multiple-pulses")
        reasons=load(b/"negatives.json");ck(set(reasons)==neg and all(reasons.values()),"negative coverage")
        for folder,n in ((a,q["steps"]),(b,cut),(r,q["steps"]-cut)):
            ck(load(folder/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/4"),"counts")
            total+=n
        results[name]=dict(profile=p,steps=2*q["steps"],restores=1,negatives=len(neg))
        print("B5_GP_CASE_PASS="+name,flush=True)
    ck(total==10440 and len(results)==12,"frozen counts")
    verdict=dict(pass_all=True,steps=total,restores=12,cases=results,bundle_sha256=hashlib.sha256((out/"bundle.zip").read_bytes()).hexdigest())
    (out/"verdict.json").write_bytes(canon(verdict));print("B5_GP_VERDICT="+canon(verdict).decode(),flush=True)
if __name__=="__main__":main(*map(lambda x:Path(x).resolve(),sys.argv[1:]))
