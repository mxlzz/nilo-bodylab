"""Offline C4/replay verification; independent of native restore implementation."""
import base64,hashlib,json,sys
from pathlib import Path
from evaluate_full import manifest,canon,sha,check
ROOT=Path(__file__).resolve().parents[1]
NEG=set("digest owner duplicate-member wrong-group anchor-offset altered-rest growth-history remodel-history gate-reserve history-signal escrow stock drive waste integrity precursor cursor truncated-vector wrong-force input-hash operation-hash".split())
DYNAMIC={"wear-active","early-exchange","invalid-force"}
def hashfile(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def operation_hash(r):
    b=r["input"]["bindings"];kind=r["continuation"]
    times=dict(pulse_end=.06,growth=.145,history_start=.24,history_end=.44,remodel_end=.54,exchange=.56,physiology_period=.02)
    ex=None if kind is None else dict(at=.56,carrier=b["donor"],anchor=b["port"],offset_m=[-.75 if kind=="remote-wear" else -.5,0.])
    return sha(dict(times=times,end_s=r["end_s"],exchange=ex,wear_owners=[b["core_owner"]] if kind in ("local-wear","remote-wear") else []))
def check_row(r,index,out,replay):
    end=round(r["end_s"]/r["dt"]);cuts=[round(t/r["dt"]) for t in r["cut_s"]]
    wanted={"initial.json","trace.jsonl","run.json"}|{f"cut-{i}.json" for i in cuts}|{f"restore-{i}.json" for i in cuts}
    check({p.name for p in out.iterdir()}==wanted=={p.name for p in replay.iterdir()},"file coverage")
    hashes={name:hashfile(out/name) for name in sorted(wanted)}
    check(all(hashfile(replay/name)==h for name,h in hashes.items()),"same-host replay")
    run=json.loads((out/"run.json").read_text())
    check(run["index"]==index and run["steps"]==end and run["cuts"]==cuts and run["trace_sha256"]==hashes["trace.jsonl"],"run metadata")
    check(set(run["negative"])==DYNAMIC|({"second-exchange"} if r["continuation"] else set()) and all(isinstance(x,str) and x for x in run["negative"].values()),"dynamic negatives")
    prefix=hashlib.sha256();suffix={i:hashlib.sha256() for i in cuts};at={};pref={};last=None;step=0
    with (out/"trace.jsonl").open("rb") as f:
        for step,line in enumerate(f,1):
            prefix.update(line)
            for cut in cuts:
                if step>cut:suffix[cut].update(line)
            obj=json.loads(line)
            check(obj["record"]["native"]["step"]==step,"trace cursor")
            if step in cuts:at[step]=obj["record"];pref[step]=prefix.hexdigest()
            last=obj["record"]
    check(step==end and prefix.hexdigest()==hashes["trace.jsonl"],"trace completeness")
    negatives=0
    for cut in cuts:
        cp=json.loads((out/f"cut-{cut}.json").read_text());p=cp["payload"];n=p["record"]["native"];q=json.loads((out/f"restore-{cut}.json").read_text())
        check(sha(p)==cp["sha256"] and p["schema"]==5 and p["input_hash"]==sha(r["input"]) and p["operations_hash"]==operation_hash(r) and p["dt"]==r["dt"] and p["core"]=="4.0.1" and p["numpy"]=="2.3.5","checkpoint metadata")
        check(p["record"]==at[cut] and p["size"]*8==len(base64.b64decode(n["vector"],validate=True)) and p["sources"] and all(hashfile(ROOT/k)==v for k,v in p["sources"].items()),"checkpoint exact readback/source")
        check(q["cut"]==cut and q["exact"] is True and q["fresh"] is True and q["suffix"]==end-cut and q["prefix_sha"]==pref[cut] and q["suffix_sha"]==suffix[cut].hexdigest() and q["all_sha"]==hashes["trace.jsonl"] and q["final_sha"]==sha(last),"fresh suffix evidence")
        want=NEG|({"exchange-dP","exchange-dK"} if cut>round(.56/r["dt"]) else set())
        check(set(q["negative"])==want and all(v.startswith("checkpoint rejected:") for v in q["negative"].values()),"corruption matrix")
        negatives+=len(want)
    return dict(index=index,cuts=len(cuts),negative_count=negatives,files=hashes,C4=True,replay_exact=True)
def main(raw,replay,variant,index_only=None):
    selected=[(i,r) for i,r in enumerate(manifest()) if r["variant"]==variant and (index_only is None or i==index_only)]
    want={f"row-{i:02d}" for i,r in selected}
    check({p.name for p in raw.iterdir()}==want=={p.name for p in replay.iterdir()},"batch directory coverage")
    rows=[check_row(r,i,raw/f"row-{i:02d}",replay/f"row-{i:02d}") for i,r in selected]
    return dict(variant=variant,rows=rows,cuts=sum(r["cuts"] for r in rows),negative_count=sum(r["negative_count"] for r in rows),C4=True,replay_exact=True)
if __name__=="__main__":
    print("PERSISTENCE_VERDICT="+json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else None),sort_keys=True,separators=(",",":")),flush=True)
