"""Reconstruct frozen J05-R02 archive and verify exact native replay evidence."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def main():
    d=ROOT/"results/T01-J05-R02";m=json.loads((d/"native-summary.json").read_text())
    assert m["raw_sha256"]==m["replay_sha256"]=="2c6d37a996707eebfd8be0759d4936c9c3d2e05d4300fc7b8869aeb03c7f6949"
    assert m["bytes"]==47540787 and m["rows"]==8 and m["chunks"]==383 and m["chars"]==3131936
    assert m["files"]==[f"results/T01-J05-R02/raw-{i:02d}.gz.b64" for i in range(39)]
    target=Path(sys.argv[1]);target.mkdir(parents=True,exist_ok=False)
    with (target/"raw.gz").open("wb") as out:
        for i,p in enumerate(m["files"]):
            b=(ROOT/p).read_bytes();assert b.endswith(b"\n") and b.count(b"\n")==1
            b=b[:-1];assert len(b)==(81920 if i<38 else 3131936-38*81920)
            out.write(base64.b64decode(b,validate=True))
    h=hashlib.sha256();size=0;seen=set()
    with gzip.open(target/"raw.gz","rb") as f,(target/"raw.jsonl").open("wb") as out:
        for line in f:
            h.update(line);size+=len(line);out.write(line);r=json.loads(line)
            k=(r["id"],r["dt"],r["enabled"]);assert k not in seen;seen.add(k)
            assert len(r["baseline"]["rounds"])==30 and len(r["baseline"]["state"])==round(.60/r["dt"])
            del r
    assert seen=={(n,d,e) for n in ("grown-plus","ungrown-plus") for d in (.001,.0005) for e in (False,True)}
    assert h.hexdigest()==m["raw_sha256"] and size==m["bytes"]
    print("R02_ARCHIVE="+json.dumps(dict(sha=h.hexdigest(),bytes=size,rows=len(seen)),sort_keys=True))
if __name__=="__main__":main()
