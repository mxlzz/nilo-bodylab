import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(p):return json.loads((ROOT/p).read_bytes())
m=load("results/T01-E08/manifest.json");c=m["contrast"];files=c["raw_files"]
parts=["".join((ROOT/p).read_text().split()) for p in files]
encoded="".join(parts)
assert len(files)==53 and len(encoded)==4339484==c["base64_chars"] and sum(len((ROOT/p).read_text().split()) for p in files)==530==c["chunks"]
raw=gzip.decompress(base64.b64decode(encoded,validate=True));h=hashlib.sha256(raw).hexdigest()
assert h==c["raw_sha256"]==c["replay_sha256"]=="8b45b8940946536f481f5f9117d2742a7a622b08f98e73f78e6612447e08655f"
cfg=load("experiments/T01-E01/config.json");ids={(a["id"],dt) for a in cfg for dt in (.001,.0005)}
out=Path(sys.argv[1]);out.mkdir(exist_ok=True);(out/"raw.jsonl").write_bytes(raw)
raw_bytes=len(raw)
del raw, encoded, parts
seen=set()
with (out/"raw.jsonl").open("rb") as stream:
  for line in stream:
    r=json.loads(line)
    key=(r["id"],r["dt"])
    assert key in ids and key not in seen
    seen.add(key)
    b=r["baseline"];n=round(.4/r["dt"])
    assert len(b["trace"])==len(b["records"])==n and len(b["rounds"])==20
    assert all(r[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal"))
    assert len(r["negative"])==7 and all(v!="accepted" for v in r["negative"].values())
    del b,r
assert seen==ids and len(seen)==28
for name,t in zip(("raw","replay"),c["extended"]["timings_s_KiB"]):
    (out/(name+".time")).write_text(f"{t[0]} {int(t[1])}\n")
(out/"regression.json").write_text(json.dumps(m["regression"]["verdict"]))
print("ARCHIVE_VERDICT="+json.dumps(dict(sha256=h,rows=len(seen),bytes=raw_bytes,pass_all=True),sort_keys=True))
