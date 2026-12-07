"""Verify C2 transferred archives against original CI hashes, without native code."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXPECTED={
"baseline.json":(210784,"c547ba133166dd7fc25c038a2ff106b027a759d124506d0e181994c637ce63f4",7170,"e477059d7357bf488e0de82dcd779298b4e3e4e4003787474bce1fd9bc93b427",8),
"catalog.json":(218492,"f57b7ca6ded70d07dd07d2f8221a9121313f01509c4b937a2d5e18570f74ea57",7662,"8709fd09b9f7754106210412e73ca247bf47eb75d1706684037a28c78c28492e",9),
"replay.json":(217307,"48384a7973cfcf412eab622361109fcfadf382ac5cd90a705e065ee641f755c9",7536,"21b7e2f9de57842df616166e0974a8360f2e0d9352cae40f0ebf0eb64d53d104",9),
"verdict.json":(8316,"bccf1ddd1413b997fabd5927cfb81096091a1141dad58b3b1c0c6a5438a41ff2",2127,"66ff1d1ccf3e173ebf04dfcb6dba5137f06ee6f534e29ffd059eaf30726ac26a",3)}
VERDICT=dict(archived_numeric=True,baseline_exact=True,entries=28,initializations=84,native_steps=0,negative=23,pass_all=True,replay_exact=True,source_rows=30)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main(out):
    src=ROOT/"results/T03-A01/C2"
    ix=json.loads((src/"index.json").read_text())
    assert (ix["run"],ix["job"],ix["source"])==(47898312182,146906754946,"d01068762b847570cbe1516d363c0e9da0017d9e")
    assert ix["verdict"]==VERDICT and len(ix["archives"])==4 and {a["name"] for a in ix["archives"]}==set(EXPECTED)
    out.mkdir(parents=True,exist_ok=False)
    for a in ix["archives"]:
        name=a["name"];n,rsha,m,csha,k=EXPECTED[name]
        assert (a["raw_size"],a["raw_sha"],a["compressed_size"],a["compressed_sha"],a["chunks"])==(n,rsha,m,csha,k)
        packed=base64.b64decode((src/(name+".gz.b64")).read_text().strip(),validate=True)
        assert len(packed)==m and sha(packed)==csha
        raw=gzip.decompress(packed)
        assert len(raw)==n and sha(raw)==rsha
        (out/name).write_bytes(raw)
        print("C2_STORED_EXACT="+name,flush=True)
    v=json.loads((out/"verdict.json").read_bytes())
    assert {k:x for k,x in v.items() if k!="checks"}==VERDICT and len(v["checks"])==30
    for mode in ("baseline","catalog","replay"):
        x=json.loads((out/(mode+".json")).read_bytes())
        assert x["mode"]==mode and len(x["rows"])==28 and x["native_steps"]==0
        assert x["dispatches"]==(0 if mode=="baseline" else 28)
        assert len(x["negative"])==(23 if mode=="catalog" else 0)
        if mode=="catalog":
            assert all(x["negative"].values())
            print("C2_STORED_NEGATIVES="+json.dumps(x["negative"],sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
