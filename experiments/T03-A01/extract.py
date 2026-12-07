"""Extract literal catalog and separate provenance; no simulator imports."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE="5f2c954a4eb8825f849c6169d35c381e2bc1f21a"
SOURCES={
    "B01":("2629ce11ed1dca29b1ed8d3b712f94a62c55c93c782f893daa94aea7d5bdb62f",14,"evidence/T02-B01-full-stored-review.md"),
    "C01":("cd44ab4c47f5e3071e31e73f775aa9da5a214e1d7ce6c501843a4614770933c6",16,"evidence/T02-C01-full-stored-review.md"),
}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate key "+k);d[k]=v
    return d
def reject(s):raise ValueError("nonfinite "+s)
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("utf-8")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main(out):
    entries={};prov={};sources={}
    for profile,(digest,n,evidence) in SOURCES.items():
        path="results/T02-"+profile+"/manifest.json.gz.b64"
        raw=gzip.decompress(base64.b64decode((ROOT/path).read_text().strip(),validate=True))
        require(sha(raw)==digest,"manifest digest "+profile)
        rows=json.loads(raw,object_pairs_hook=unique,parse_constant=reject)
        require(type(rows)==list and len(rows)==n,"row count "+profile)
        sources[profile]=dict(path=path,sha256=digest,rows=n,evidence=evidence)
        for i,r in enumerate(rows):
            require(type(r["index"])==int and r["index"]==i,"row index")
            for key in ("description","input","operations"):
                require(sha(canon(r[key]))==r[key+"_sha256"],"row hash "+key)
            d=r["description"]
            require(d["dt"]==r["dt"] and d["profile"]["operations"]==r["operations"],"literal dt/operations")
            payload=dict(profile=profile,description=d)
            identity=sha(canon(payload));key=(profile,identity)
            if key not in entries:
                entries[key]=dict(identity=identity,**payload)
                prov[key]=dict(profile=profile,identity=identity,description_sha256=r["description_sha256"],rows=[])
            require(canon(entries[key]["description"])==canon(d),"identity collision")
            prov[key]["rows"].append(dict(index=i,name=r["name"],dt=r["dt"],description_sha256=r["description_sha256"]))
    keys=sorted(entries)
    require(len(keys)==28 and sum(k[0]=="B01" for k in keys)==12,"unique count")
    require(sorted((p["profile"],tuple(r["index"] for r in p["rows"])) for p in prov.values() if len(p["rows"])>1)==[("B01",(0,1)),("B01",(7,8))],"duplicates")
    catalog=dict(schema=1,entries=[entries[k] for k in keys])
    provenance=dict(schema=1,source_base=BASE,sources=sources,entries=[prov[k] for k in keys],references_only=["T02-A01","T01-K01","F-local/P-local 0.1"])
    out.mkdir(parents=True,exist_ok=False)
    for name,obj in (("catalog",catalog),("provenance",provenance)):
        raw=canon(obj);(out/(name+".json")).write_bytes(raw)
        print(name.upper()+"_SHA="+sha(raw),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
