"""Verify stored C1 artifacts and exact unchanged scalar replay."""
import base64,copy,gzip,hashlib,itertools,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/"results/T01-K01-R01"
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def main():
    meta=json.loads((D/"reference-summary.json").read_text())
    cfg=json.loads((ROOT/"experiments/T01-K01/config.json").read_text())
    target=Path(sys.argv[1]);target.mkdir(parents=True,exist_ok=False)
    data={}
    for key,expected in (("manifest","bb42cbbc0bab6717d870bd389278a803548378ec75ffae0d2a8961edc3157223"),("oracle","1c1355ed18a370d30aeab8085fc400f484452216ea7270e57f3c954d860def55")):
        p=meta["files"][key];b=(ROOT/p["path"]).read_bytes()
        assert b.endswith(b"\n") and b.count(b"\n")==1 and len(b)-1==p["chars"]
        raw=gzip.decompress(base64.b64decode(b[:-1],validate=True))
        data[key]=json.loads(raw)
        assert sha(raw)==expected==p["file_sha256"]
        assert sha(canon(data[key]))==p["canonical_sha256"]==meta[key+"_sha256"]
        assert raw==canon(data[key])+b"\n"
        (target/(key+".json")).write_bytes(raw)
    variants={v["id"]:v for v in cfg["variants"]}
    dts=cfg["dt"];devs=cfg["development_cases"];kinds=cfg["continuations"]
    o={(r["variant"],r["dt"],r["development"]):r for r in data["oracle"]}
    assert len(o)==len(data["oracle"])==18 and set(o)==set(itertools.product(variants,dts,devs))
    m={(r["variant"],r["dt"],r["development"],r["continuation"],r["sensor"]):r for r in data["manifest"]}
    want={(v,d,c,k,e) for v,d,c in itertools.product(variants,dts,devs) for k in (kinds if c=="grown-plus" else [None]) for e in ([True,False] if v=="legacy" and k=="local-wear" else [True])}
    assert len(m)==len(data["manifest"])==32 and set(m)==want
    assert sum(k[3] is not None for k in m)==20
    for key,r in m.items():
        v,d,c,k,e=key
        assert r["cut_s"]==(cfg["cuts_s"] if k else cfg["cuts_s"][:1]) and r["end_s"]==(.8 if k else .56)
        z=copy.deepcopy(r["input"]);assert z["fixture"]["sensor"] is e;z["fixture"]["sensor"]=True
        assert sha(canon(z))==o[v,d,c]["input_sha256"]
        assert "donor" in z["fixture"]["body"]
        names={n for _,ns in z["initial_group_order"] for n in ns}
        assert len(names)==(9 if variants[v]["extra"] else 8)
        assert z["bindings"]["donor"] in names and z["bindings"]["sensor_anchor"] in names
        assert z["priority"]==[variants[v]["rename"].get(n,n) for n in cfg["priority"]]
    count=0
    for key,r in o.items():
        assert r["minimum_gap"]>=-1e-10
        if key[2]!="grown-plus":assert "continuations" not in r;continue
        assert {x["kind"] for x in r["continuations"]}==set(kinds)
        for x in r["continuations"]:
            count+=1;p=x["pred"];k=x["kind"]
            assert x["min_gap"]>=-1e-10
            assert (p["terminal_round"],p["states"]["A"]["E"],p["stock"]["x"])=={"local-wear":(8,0,68),"local-no-wear":(None,24,60),"remote-wear":(None,0,72)}[k]
    assert count==18 and meta["reserved_mass"]==9 and abs(meta["reserved_I"]-.4083333333333333)<=1e-12
    print("ARCHIVE_VERDICT="+json.dumps(dict(pass_all=True,manifest_rows=len(m),oracle_rows=len(o),continuations=count,files={k:sha((target/(k+".json")).read_bytes()) for k in data}),sort_keys=True))
if __name__=="__main__":main()
