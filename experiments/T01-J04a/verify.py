"""Strict archived J04 native output reconstruction (stdlib only)."""
import base64,gzip,hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
D=ROOT/"results/T01-J04-R03"
m=json.loads((D/"native-summary.json").read_text())
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
assert m["files"]==[f"results/T01-J04-R03/raw-{i:02d}.gz.b64" for i in range(11)]
n=0
with (out/"raw.gz").open("wb") as f:
    for i,p in enumerate(m["files"]):
        b=(ROOT/p).read_bytes()
        assert b.endswith(b"\n") and b.count(b"\n")==1
        b=b[:-1];n+=len(b)
        assert len(b)==(81920 if i<10 else 888816-10*81920)
        f.write(base64.b64decode(b,validate=True))
assert n==888816
neg=set("digest stock drive waste precursor integrity exchange-P exchange-K owner group history cursor vector force fixture".split())
expected={(d,k) for d in (.001,.0005) for k in ("local-wear","local-no-wear","remote-wear")}
h=hashlib.sha256();seen=set();size=0;count=0
with gzip.open(out/"raw.gz","rb") as src,(out/"raw.jsonl").open("wb") as dest:
    for line in src:
        h.update(line);dest.write(line);size+=len(line)
        r=json.loads(line);key=(r["dt"],r["kind"]);assert key in expected and key not in seen;seen.add(key)
        assert len(r["baseline"]["trace"])==len(r["baseline"]["records"])==round(.24/key[0])
        assert [c["cut"] for c in r["checkpoints"]]==[round(t/key[0]) for t in (.68,.76)]
        for c in r["checkpoints"]:
            assert all(c[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","final_equal"))
            assert set(c["negative"])==neg and all(v.startswith("continuation checkpoint rejected:") for v in c["negative"].values())
            count+=len(c["negative"])
        del r,c
assert h.hexdigest()=="e5b2b9635ab58e939ea29618567fcc460ae8301ff292cd4d1104956f3e2cfbd3"==m["raw_sha256"]==m["replay_sha256"] and seen==expected and size==22771475 and count==180
print("ARCHIVE_VERDICT="+json.dumps(dict(sha=h.hexdigest(),bytes=size,rows=len(seen),negatives=count),sort_keys=True))
