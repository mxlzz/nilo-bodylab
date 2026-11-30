"""Read-only evaluation of original frozen physical criteria and separate instrument gate."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent;ORIG=ROOT.parent/"U3-C01"
sys.path.insert(0,str(ORIG))
import evaluate as old
CASES=("local-fixed","signal-off","scarce-repair-first","scarce-growth-first","dry-local","free-reference")
def read(path,manifest):
    raw=path.read_bytes();m=json.loads(manifest.read_text());assert hashlib.sha256(raw).hexdigest()==m["raw_sha256"] and len(raw)==m["bytes"]
    rec=[json.loads(x) for x in raw.splitlines()];assert len(rec)==m["records"]
    for p,h in rec[0]["sha256"].items():assert hashlib.sha256((ORIG/p).read_bytes()).hexdigest()==h
    return rec
def main():
    rows=[];blocks=[];cases=[]
    for b in (1,2):
        rec=read(ORIG/f"results-block-{b}.jsonl",ORIG/f"block-{b}-manifest.json")
        assert rec[0]["block"]==b and rec[0]["runs"]==6 and len(rec)==7
        blocks.append(rec[0]);rows.extend(rec[1:])
    for k in CASES:
        rec=read(ROOT/f"results-{k}.jsonl",ROOT/f"manifest-{k}.json")
        sm=rec[0];assert sm["case"]==k and len(rec)==3 and all(r["id"]==k for r in rec[1:])
        for p,h in sm["instrument_sha256"].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
        cases.append(sm);rows.extend(rec[1:])
    for b in (3,4):
        sub=[x for x in cases if x["block"]==b];assert len(sub)==3
        blocks.append(dict(type="block-summary",block=b,runs=sum(x["runs"] for x in sub),steps=sum(x["steps"] for x in sub),elapsed_s=sum(x["elapsed_s"] for x in sub),rss_mib=max(x["rss_mib"] for x in sub),sha256=sub[0]["sha256"],reconstructed=True))
    v=old.evaluate(rows,blocks)
    c9a=len(rows)==24 and v["replays"]==12 and len(cases)==6 and all(x["runs"]==2 and x["elapsed_s"]<45 and x["rss_mib"]<512 for x in cases) and sum(x["elapsed_s"] for x in cases)<270 and len({(r["id"],r["dt"]) for r in rows})==24 and (ORIG/"failure-block-3.log").exists()
    p=all(v["criteria"][f"C{i}"] for i in range(1,9)) and c9a
    result=dict(original_campaign_complete=False,original_C9=False,combined_frozen_evaluation=v,C9a=c9a,H1_combined=p,case_summaries=cases)
    print(json.dumps(result,separators=(",",":"),sort_keys=True,allow_nan=False))
    return 0 if p else 1
if __name__=="__main__":sys.exit(main())
