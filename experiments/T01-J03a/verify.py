"""Strict streaming J03 archive integrity, no native imports."""
import base64,gzip,hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
D=ROOT/"results/T01-J03"
m=json.loads((D/"native-summary.json").read_text())
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
assert m["files"]==[f"results/T01-J03/raw-{i:02d}.gz.b64" for i in range(89)]
n=0
with (out/"raw.gz").open("wb") as f:
    for i,p in enumerate(m["files"]):
        b=(ROOT/p).read_bytes()
        assert b.endswith(b"\n") and b.count(b"\n")==1
        b=b[:-1];n+=len(b)
        if i<88:assert len(b)==81920
        else:assert len(b)==7278280-88*81920
        f.write(base64.b64decode(b,validate=True))
assert n==7278280
NEG=set("digest owner duplicate-member wrong-group anchor-offset altered-rest growth-history remodel-history remodel-phase H gate-reserve negative-escrow heat-work loss cursor truncated-vector wrong-force fixture-hash".split())
ids="grown-plus grown-minus grown-fixed-plus grown-fixed-minus grown-ablated-plus grown-zero grown-scarce-plus ungrown-plus ungrown-minus ungrown-fixed-plus ungrown-fixed-minus".split()
expected={(i,d) for i in ids for d in (.001,.0005)}
h=hashlib.sha256();pairs=set();negatives=0;size=0
with gzip.open(out/"raw.gz","rb") as src,(out/"raw.jsonl").open("wb") as dest:
    for line in src:
        h.update(line);dest.write(line);size+=len(line)
        r=json.loads(line);key=(r["id"],r["dt"]);assert key in expected and key not in pairs;pairs.add(key)
        dt=key[1];steps=round(.60/dt);b=r["baseline"]
        assert len(b["trace"])==len(b["records"])==steps and len(b["rounds"])==30
        assert [c["cut"] for c in r["checkpoints"]]==[round(t/dt) for t in (.24,.49,.56)]
        for c in r["checkpoints"]:
            assert all(c[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal"))
            assert set(c["negative"])==NEG and all(v.startswith("checkpoint rejected:") for v in c["negative"].values())
            negatives+=len(c["negative"])
        del r,b,c
assert h.hexdigest()=="b0641bde0aa3fbd50426a5d348561e3793ad27ca44911159cc1379b156a6069d"==m["raw_sha256"]==m["replay_sha256"] and pairs==expected and negatives==1188 and size==127806312
for label in ("raw","replay"):
    (out/(label+".time")).write_text(f"{m[label+'_seconds']} {m[label+'_peak_kib']}\n")
(out/"regression.json").write_bytes((D/"preflight-verdict.json").read_bytes())
print("ARCHIVE_VERDICT="+json.dumps(dict(sha=h.hexdigest(),bytes=size,rows=len(pairs),negatives=negatives),sort_keys=True))
