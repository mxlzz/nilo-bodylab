"""Reconstruct and verify exact R03 archive without native imports."""
import base64,gzip,hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
D=ROOT/"results/T01-J02"
SHA="db9721b5afe45e582397cc4ba1e635984ce362fca71af766425879aa47c7aa65"
NEG=set("digest owner duplicate-member wrong-group anchor-offset altered-rest growth-history cursor growth-cost loss negative-reserve negative-escrow truncated-vector nonzero-force fixture-hash".split())
m=json.loads((D/"R03-summary.json").read_text())
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
assert m["files"]==[f"results/T01-J02/R03-raw-{i:02d}.gz.b64" for i in range(30)]
chunks=[x for p in m["files"] for x in (ROOT/p).read_bytes().splitlines()]
assert len(chunks)==292 and all(len(x)==8192 for x in chunks[:-1]) and sum(map(len,chunks))==2387320
with (out/"raw.gz").open("wb") as f:
    for chunk in chunks:f.write(base64.b64decode(chunk,validate=True))
h=hashlib.sha256();pairs=set();negatives=0;size=0
with gzip.open(out/"raw.gz","rb") as src,(out/"raw.jsonl").open("wb") as dest:
    for line in src:
        h.update(line);dest.write(line);size+=len(line)
        r=json.loads(line);key=(r["id"],r["dt"]);assert key not in pairs;pairs.add(key)
        steps=round(.24/r["dt"]);b=r["baseline"]
        assert len(b["trace"])==len(b["records"])==steps and len(b["rounds"])==12
        assert len(r["checkpoints"])==2
        for c in r["checkpoints"]:
            assert all(c[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal"))
            assert set(c["negative"])==NEG and all(v.startswith("checkpoint rejected:") for v in c["negative"].values())
            negatives+=len(c["negative"])
        del r,b,c
assert h.hexdigest()==SHA==m["raw_sha256"]==m["replay_sha256"] and len(pairs)==18 and negatives==540
w=json.loads((D/"R03-boundary-witness.json").read_text())
assert len(w)==72 and sum(x["changed"] is True for x in w)==4
for label in ("raw","replay"):
    (out/(label+".time")).write_text(f"{m[label+'_seconds']} {m[label+'_peak_kib']}\n")
(out/"regression.json").write_bytes((D/"original-regression.json").read_bytes())
print("ARCHIVE_VERDICT="+json.dumps(dict(sha=h.hexdigest(),bytes=size,rows=len(pairs),negatives=negatives,witnesses=len(w),changed=4),sort_keys=True))
