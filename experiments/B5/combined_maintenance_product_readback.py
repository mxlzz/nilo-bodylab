"""B5-MP zero-native readback; no runtime or probe invocation."""
import hashlib,json,sys
from pathlib import Path
from composition_product_evaluate import load,canon,ck,equal,compare
from combined_maintenance_product_evaluate import projection
def main(archive,out,resolution):
    original=load(out/"verdict.json")
    dt={"coarse":.001,"fine":.0005}[resolution]
    cases=["H","P","M","E","C","Q"] if resolution=="coarse" else ["H","C","Q"]
    total=0;results={}
    base={"profile","observe-owner","receipt-owner","command-bool","command-owner","command-range","wear-binding","config-binding","source-binding","cursor-binding","nonfinite-vector","forbidden-pulse"}
    for name in cases:
        src=archive/resolution/name
        q=load(src/"request.json");p="combined-maintenance"
        ck(q["profile"]=="combined" and q["config"]["base"]["dt"]==dt and q["wear"] is True and q["steps"]==round(.64/dt),"frozen request")
        cut=round({"H":.045,"P":.079,"M":.20,"E":.439,"C":.06,"Q":.06}[name]/dt);dest=out/name
        a,b,r=(dest/x for x in ("direct","prefix","restore"))
        for folder,mode in ((a,"direct"),(b,"prefix"),(r,"restore")):
            expected=dict(q,mode=mode,cut=cut,product_profile=p,case=name)
            if mode=="restore":expected["checkpoint"]=load(b/"final.json")
            ck(load(folder/"request.json")==expected,"frozen request "+name+"/"+mode)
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
        reasons=load(b/"negatives.json")
        expected={"profile":"unknown profile","observe-owner":"observation owner","receipt-owner":"receipt owner",
                  "command-bool":"command","command-owner":"command","command-range":"command",
                  "wear-binding":"renewal wear","config-binding":"binding","source-binding":"binding",
                  "cursor-binding":"cursor","nonfinite-vector":"finite vector",
                  "forbidden-pulse":"environment forbidden",
                  "cross-to-viability":"binding","multiple-nonzero":"command","yield-bool":"fuel yield","negative-substrate":"substrate stock","cross-from-viability":"binding","command-nan":"command","command-negative-oversize":"command"}
        ck(set(reasons)==neg and all(reasons[k]==expected[k] for k in neg),"negative coverage/reasons")
        for folder,n in ((a,q["steps"]),(b,cut),(r,q["steps"]-cut)):
            ck(load(folder/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/7"),"counts")
            total+=n
        results[name]=dict(profile=p,steps=2*q["steps"],restores=1,negatives=len(neg))
        print("B5_MP_CASE_PASS="+resolution+"/"+name,flush=True)
    ck(total==7680 and len(results)==len(cases),"frozen counts")
    verdict=dict(pass_all=True,steps=total,restores=len(cases),cases=results,bundle_sha256=hashlib.sha256((out.parent/"bundle.zip").read_bytes()).hexdigest())
    ck(verdict==original and verdict["bundle_sha256"]=="29d9cd402417cf46edb753c5fdaf28cc9ce15ce6a97f89df3057f35764449f47","original verdict")
    ck(sum(x["negatives"] for x in results.values())==(101 if resolution=="coarse" else 50),"negative total")
    print("B5_MP_STORED_PASS="+resolution,flush=True)
if __name__=="__main__":main(*map(lambda x:Path(x).resolve(),sys.argv[1:3]),sys.argv[3])
