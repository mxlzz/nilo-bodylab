"""Verify U4 data and original transition source, then evaluate frozen criteria."""
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent;ORIG=ROOT.parent/"U3-C01"
import evaluate
def main():
    rows=[];blocks=[]
    for c in evaluate.C["cases"]:
        k=c["id"];m=json.loads((ROOT/f"manifest-{k}.json").read_text());raw=(ROOT/f"results-{k}.jsonl").read_bytes()
        assert hashlib.sha256(raw).hexdigest()==m["raw_sha256"] and len(raw)==m["bytes"]
        rec=[json.loads(x) for x in raw.splitlines()];assert len(rec)==m["records"]==3 and rec[0]["case"]==k and all(r["id"]==k for r in rec[1:])
        for p,h in rec[0]["sha256"].items():assert hashlib.sha256((ORIG/p).read_bytes()).hexdigest()==h
        for p,h in rec[0]["instrument_sha256"].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
        blocks.append(rec[0]);rows.extend(rec[1:])
    v=evaluate.evaluate(rows,blocks);print(json.dumps(v,separators=(",",":"),sort_keys=True,allow_nan=False));return 0 if v["H1"] else 1
if __name__=="__main__":sys.exit(main())
