"""Offline copy integrity; no native imports or new physical experiment."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(p):return json.loads((ROOT/p).read_bytes())
m=load("results/T01-J01/manifest.json");paths=m["raw_files"]
assert paths==[f"results/T01-J01/raw-{i:03d}.b64" for i in range(33)]
parts=[(ROOT/p).read_text().split() for p in paths]
chunks=[s for p in parts for s in p]
assert len(chunks)==329==m["raw_chunks"] and all(len(s)==8192 for s in chunks[:-1])
encoded="".join(chunks)
assert len(encoded)==2688536==m["base64_chars"]
raw=gzip.decompress(base64.b64decode(encoded,validate=True));h=hashlib.sha256(raw).hexdigest()
assert h==m["raw_sha256"]==m["replay_sha256"]=="209782fdaeac190b0b2d6c96b0e620b420873ab360e7267c591feac29b1943d2"
out=Path(sys.argv[1]);out.mkdir(exist_ok=True);(out/"raw.jsonl").write_bytes(raw);nbytes=len(raw)
del raw,encoded,chunks,parts
ids={(c["id"],dt) for c in load("experiments/T01-J01/config.json") for dt in (.001,.0005)}
neg=set("digest wrong-ownership wrong-partition negative-precursor wrong-rest-connected cursor truncated-vector negative-escrow wrong-debit wrong-phase altered-heat changed-fixture nonzero-force inconsistent-reserve".split())
seen=set()
with (out/"raw.jsonl").open("rb") as stream:
    for line in stream:
        r=json.loads(line);key=(r["id"],r["dt"]);assert key in ids and key not in seen;seen.add(key)
        b=r["baseline"];n=round(.4/r["dt"])
        assert len(b["trace"])==len(b["records"])==n and len(b["rounds"])==20
        assert all(r[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal"))
        assert set(r["negative"])==neg and all(v.startswith("checkpoint rejected:") for v in r["negative"].values())
        del b,r
assert seen==ids and len(seen)==16
for name in ("raw","replay"):
    t=m["timing"]["contrast"][name+"_TIME"];(out/(name+".time")).write_text(f"{t[0]} {int(t[1])}\n")
for name in ("regression","witness"):
    (out/(name+".json")).write_bytes((ROOT/f"results/T01-J01/{name}.json").read_bytes())
print("ARCHIVE_VERDICT="+json.dumps(dict(sha256=h,rows=len(seen),bytes=nbytes,pass_all=True),sort_keys=True))
