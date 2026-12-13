"""Permanent offline parity readback; no native execution."""
import hashlib,json,sys,zipfile
from pathlib import Path
def load(p):return json.loads(p.read_bytes())
def ck(x,msg):
    if not x:raise AssertionError(msg)
def main(out,coarse,fine):
    verdict=load(out/"verdict.json")
    ck(verdict["pass_all"] is True and verdict["steps"]==3720 and verdict["restores"]==6,"verdict")
    ck(hashlib.sha256((out/"bundle.zip").read_bytes()).hexdigest()==verdict["bundle_sha256"]=="63273c80d65f7ad6085a93347f8d71fb632497b9e95d846eebf4e387177f8d71","bundle")
    from composition_product_evaluate import compare,physical
    total=0
    for name in ("C-coarse","W-coarse","N-coarse","S-coarse","P-coarse","C-fine"):
        a,b,c=(out/name/x for x in ("direct","prefix","restore"))
        src=(fine if name.endswith("fine") else coarse)/name[0]
        q=load(src/"request.json");req=load(a/"request.json")
        for k in q:ck(req[k]==q[k],"frozen request "+k)
        for n in ("initial_checkpoint.json","initial.json"):ck((a/n).read_bytes()==(b/n).read_bytes(),n)
        ck((a/"cut.json").read_bytes()==(b/"final.json").read_bytes()==(c/"initial_checkpoint.json").read_bytes(),"cut")
        ck((a/"final.json").read_bytes()==(c/"final.json").read_bytes(),"final")
        trace=(a/"trace.jsonl").read_bytes()
        ck(trace==(b/"trace.jsonl").read_bytes()+(c/"trace.jsonl").read_bytes(),"trace")
        rows=[json.loads(x) for x in trace.splitlines()]
        with (src/"trace.jsonl").open() as f:old=[z for line in f if (z:=json.loads(line)).get("stage")=="settled"]
        ck(len(rows)==len(old)==q["steps"],"length")
        for x,y in zip(rows,old):
            ck(x["cursor"]==y["record"]["step"] and x["receipts"]==y["receipts"],"receipt");compare(x["local"],y["public"])
        ck(load(c/"initial.json")==json.loads((b/"trace.jsonl").read_bytes().splitlines()[-1]),"restore observation")
        z=load(a/"final.json")["payload"];ref=load(src/"final.json")["payload"]
        for k in ("step","history","states","stocks","topology"):ck(z["record"][k]==ref["record"][k],k)
        physical(z["record"]["physical"],ref["record"]["physical"]);compare(z["record"]["loss"],ref["record"]["loss"])
        for k in ("paid","receipt","actions","environment","heat","ledger","environment_ledger"):compare(z[k],ref[k])
        neg=load(b/"negatives.json");ck(len(neg)==verdict["cases"][name]["negatives"] and all(neg.values()),"negatives")
        for p,n in ((a,q["steps"]),(b,req["cut"]),(c,q["steps"]-req["cut"])):
            ck(load(p/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/3"),"counts");total+=n
    ck(total==3720 and sum(x["negatives"] for x in verdict["cases"].values())==72,"totals")
    print("B5_CP_FINAL_STORED_PASS=true")
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
