"""Permanent zero-native product readback; reuse frozen comparison logic, never call probe."""
import hashlib,json,sys
from pathlib import Path
from general_product_evaluate import projection,load,canon,ck,equal,compare

def main(g,i,c,out):
    original=load(out/"verdict.json")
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
        dest=out/name
        a,b,r=(dest/x for x in ("direct","prefix","restore"))
        for folder,mode in ((a,"direct"),(b,"prefix"),(r,"restore")):
            expected=dict(q,mode=mode,cut=cut,product_profile=p,alternate_profiles=alts)
            if mode=="restore":expected["checkpoint"]=load(b/"final.json")
            ck(load(folder/"request.json")==expected,"frozen request "+name+"/"+mode)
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
        reasons=load(b/"negatives.json")
        expected={"profile":"unknown profile","observe-owner":"observation owner","receipt-owner":"receipt owner",
            "command-bool":"command","command-owner":"command","command-range":"command",
            "environment-bool":"environment","environment-owner":"environment","environment-oversize":"environment",
            "wear-binding":"binding","config-binding":"binding","source-binding":"binding","cursor-binding":"cursor",
            "nonfinite-vector":"finite vector","forbidden-pulse":"impact environment forbidden","simultaneous":"simultaneous",
            "multiple-positive":"multiple positive","multiple-pulses":"environment"}
        expected.update({"cross-"+other:"binding" for other in alts if other!=p})
        ck(set(reasons)==neg and all(reasons[k]==expected[k] for k in neg),"negative coverage/reasons")
        for folder,n in ((a,q["steps"]),(b,cut),(r,q["steps"]-cut)):
            ck(load(folder/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/4"),"counts")
            total+=n
        results[name]=dict(profile=p,steps=2*q["steps"],restores=1,negatives=len(neg))
        print("B5_GP_CASE_PASS="+name,flush=True)
    ck(total==10440 and len(results)==12,"frozen counts")
    verdict=dict(pass_all=True,steps=total,restores=12,cases=results,bundle_sha256=hashlib.sha256((out/"bundle.zip").read_bytes()).hexdigest())
    ck(verdict==original and verdict["bundle_sha256"]=="2da5d086b87b8c2249490f21d967f2ea206dedc70eee778c19b7653b48ce29c9","stored verdict")
    ck(sum(x["negatives"] for x in results.values())==210,"negative total")
    print("B5_GP_FINAL_STORED_PASS=true",flush=True)
if __name__=="__main__":main(*map(lambda x:Path(x).resolve(),sys.argv[1:]))
