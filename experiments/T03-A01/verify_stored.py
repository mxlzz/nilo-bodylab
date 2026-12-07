"""Verify transferred C1 archives against the frozen original CI index."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXPECTED={"catalog.json":(63510,"82e2f8e0a278bdafa17458505c612ac75f6393990049e4302321bdae7d88da3e",2718,"4f15a6da9e38ccae8561025def046353b626133a8ac86b9a71ff0e210a3b80d5"),"provenance.json":(9920,"b45b2f91ee4402daa853d625c66f240797f1d6f54c651d2d179357b397e6fd88",2705,"f61a9bca256a6c456049c471ffd63b3c89a3271f53f92ee242f1d1398e8fa93f")}
def sha(v):return hashlib.sha256(v).hexdigest()
def main(out):
    src=ROOT/"results/T03-A01/C1"
    ix=json.loads((src/"index.json").read_text())
    assert ix["run"]==47894801762 and ix["job"]==146894353032 and ix["source"]=="3046acc95fab99d6e2c8dde7f682af2595c51df9"
    assert len(ix["archives"])==2 and {a["name"] for a in ix["archives"]}==set(EXPECTED)
    assert ix["verdict"]==dict(pass_all=True,source_rows=30,entries=28,profiles=dict(B01=12,C01=16),catalog_sha=EXPECTED["catalog.json"][1],provenance_sha=EXPECTED["provenance.json"][1])
    out.mkdir(parents=True,exist_ok=False)
    for a in ix["archives"]:
        name=a["name"];n,rsha,m,csha=EXPECTED[name]
        assert (a["raw_size"],a["raw_sha"],a["compressed_size"],a["compressed_sha"],a["chunks"])==(n,rsha,m,csha,4)
        packed=base64.b64decode((src/(name+".gz.b64")).read_text().strip(),validate=True)
        assert len(packed)==m and sha(packed)==csha
        raw=gzip.decompress(packed)
        assert len(raw)==n and sha(raw)==rsha
        (out/name).write_bytes(raw)
        print("STORED_EXACT="+name,flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
