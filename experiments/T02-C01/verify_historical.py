"""Read back C01 historical evidence without native dependencies."""
import base64,gzip,hashlib,json,sys,tarfile
from pathlib import Path
def main(stored,target):
    v=json.loads((stored/"verdict.json").read_text());idx=json.loads((stored/"index.json").read_text())
    assert v["index"]==idx and v["physics"]["C3"] and v["persistence"]["C4"] and v["persistence"]["replay_exact"]
    target.mkdir(parents=True,exist_ok=False)
    archive=target/"historical.tar.gz"
    with archive.open("wb") as f:
        for i in range(idx["chunks"]):
            z=base64.b64decode((stored/f"chunk-{i:05d}.b64").read_text().strip(),validate=True)
            assert len(z)==min(idx["chunk_bytes"],idx["gzip_bytes"]-i*idx["chunk_bytes"])
            f.write(z)
    with archive.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==idx["gzip_sha256"]
    assert archive.stat().st_size==idx["gzip_bytes"]
    want={f"row-{r['index']:02d}/{n}":h for r in v["persistence"]["rows"] for n,h in r["files"].items()}
    assert want=={n:x["sha256"] for n,x in idx["files"].items()}
    seen=set();raw=target/"raw";raw.mkdir()
    with tarfile.open(archive,"r|gz") as tar:
        for member in tar:
            n=member.name
            assert member.isfile() and n in want and n not in seen and ".." not in Path(n).parts and not Path(n).is_absolute()
            seen.add(n);p=raw/n;p.parent.mkdir(parents=True,exist_ok=True)
            f=tar.extractfile(member)
            with p.open("wb") as out:
                while (z:=f.read(1<<20)):out.write(z)
            assert p.stat().st_size==idx["files"][n]["bytes"]==member.size
            with p.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==want[n]
    assert seen==set(want) and len(seen)==9
    assert len(v["physics"]["rows"])==len(v["persistence"]["rows"])==1
    assert v["persistence"]["cuts"]==3 and v["persistence"]["negative_count"]==76
    assert sum(x["bytes"] for x in idx["files"].values())==idx["raw_bytes"]
    assert {p.name for p in stored.glob("chunk-*.b64")}=={f"chunk-{i:05d}.b64" for i in range(idx["chunks"])}
    run=json.loads((raw/"row-00/run.json").read_text())
    assert set(run["negative"])=={"wear-active","early-exchange","invalid-force","second-exchange"}
    print("HISTORICAL_STORED_ARCHIVE_EXACT=true",flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]))
