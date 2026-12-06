"""Verify durable full native campaign indexes and unchanged offline physics verdicts."""
import hashlib,json,sys
from pathlib import Path
from verify_archive import unpack
from evaluate_full import manifest,check
ROOT=Path(__file__).resolve().parents[2]
def main(stored,target,variant):
    d=stored/variant
    v=json.loads((d/"verdict.json").read_text());idx=json.loads((d/"index.json").read_text())
    check(v["index"]==idx and v["physics"]["variant"]==variant and v["persistence"]["variant"]==variant and v["persistence"]["C4"] and v["persistence"]["replay_exact"],"runner verdict")
    raw=unpack(d,target)
    want={}
    for r in v["persistence"]["rows"]:
        for k,h in r["files"].items():
            name=f"row-{r['index']:02d}/"+k
            check(name not in want,"duplicate raw file");want[name]=h
    check(want=={k:x["sha256"] for k,x in idx["files"].items()},"runner replay/index correspondence")
    print("STORED_PERSISTENCE="+json.dumps(dict(variant=variant,files=len(want),cuts=v["persistence"]["cuts"],negative_count=v["persistence"]["negative_count"],exact=True),sort_keys=True),flush=True)
def compare(stored,variant,path):
    v=json.loads((stored/variant/"verdict.json").read_text())
    lines=path.read_text().splitlines()
    verdict=[json.loads(l.split("PHYSICAL_VERDICT=",1)[1]) for l in lines if l.startswith("PHYSICAL_VERDICT=")]
    check(len(verdict)==1 and verdict[0]==v["physics"],"unchanged offline verdict")
    print("STORED_PHYSICS="+json.dumps(dict(variant=variant,exact=True,rows=len(verdict[0]["rows"])),sort_keys=True),flush=True)
if __name__=="__main__":
    if sys.argv[1]=="unpack":main(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4])
    elif sys.argv[1]=="compare":compare(Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]))
    else:raise ValueError("mode")
