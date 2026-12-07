"""Read back C01 full evidence without native dependencies."""
import base64,gzip,hashlib,json,sys,tarfile
from pathlib import Path
def main(stored,target):
    v=json.loads((stored/"verdict.json").read_text());idx=json.loads((stored/"index.json").read_text())
    assert v["index"]==idx and v["physics"]["C3"] and v["persistence"]["C4"] and v["persistence"]["replay_exact"]
    target.mkdir(parents=True,exist_ok=False)
    archive=target/"batch.tar.gz"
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
    assert seen==set(want) and len(seen)==56
    assert sum(x["bytes"] for x in idx["files"].values())==idx["raw_bytes"]
    assert len(v["persistence"]["rows"])==len(v["physics"]["rows"])==8
    assert v["persistence"]["cuts"]==16 and v["persistence"]["negative_count"]==400
    assert {p.name for p in stored.glob("chunk-*.b64")}=={f"chunk-{i:05d}.b64" for i in range(idx["chunks"])}
    # Check stored coverage against frozen manifest, never claim a new replay.
    from evaluate_dynamic import manifest
    from evaluate_persistence import NEG,DYNAMIC
    dt=v["physics"]["dt"]
    assert dt in (.001,.0005) and v["persistence"]["dt"]==dt
    selected=[r for r in manifest() if r["dt"]==dt]
    expected=[r["index"] for r in selected]
    assert len(expected)==8 and [r["index"] for r in v["physics"]["rows"]]==expected==[r["index"] for r in v["persistence"]["rows"]]
    assert v["physics"]["matched_pairs"]==4
    assert v["historical"]["pass_all"] is True and v["historical"]["dt"]==dt
    assert v["historical"]["rows"]==[r["index"] for r in selected if r["name"].startswith("direct-")]
    dynamic=negatives=cuts=steps=0
    for r,physics,persist in zip(selected,v["physics"]["rows"],v["persistence"]["rows"]):
        p=raw/f"row-{r['index']:02d}"
        run=json.loads((p/"run.json").read_text())
        end=round(r["end_s"]/dt);cs=[round(t/dt) for t in r["cut_s"]]
        assert run["index"]==r["index"] and run["steps"]==physics["steps"]==end and run["cuts"]==cs
        assert run["trace_sha256"]==persist["files"]["trace.jsonl"]
        want=DYNAMIC|({"second-exchange"} if r["continuation"] else set())
        assert set(run["negative"])==want and all(isinstance(x,str) and x for x in run["negative"].values())
        dynamic+=len(want);steps+=end;cuts+=len(cs)
        rowneg=0
        for c in cs:
            q=json.loads((p/f"restore-{c}.json").read_text())
            want=NEG|({"exchange-dP","exchange-dK"} if c>round(.56/dt) else set())
            assert q["cut"]==c and q["exact"] is True and q["fresh"] is True and q["suffix"]==end-c
            assert q["all_sha"]==run["trace_sha256"]
            assert set(q["negative"])==want and all(x.startswith("checkpoint rejected:") for x in q["negative"].values())
            rowneg+=len(want)
        assert persist["cuts"]==len(cs) and persist["negative_count"]==rowneg and persist["replay_exact"] is True
        negatives+=rowneg
    assert (cuts,negatives,dynamic,steps)==(16,400,28,5440 if dt==.001 else 10880)
    print("FULL_STORED_ARCHIVE_EXACT=true",flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]))
