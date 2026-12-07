"""Prospectively fixed C3 matrix; validate frozen manifest before native work."""
import base64,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CASES={"B01":((6,"line-E3",.001,.8),(11,"line-fixed",.0005,.56)),
       "C01":((9,"relay-wear",.0005,.8),(6,"direct-ungrown",.001,.56))}
HASHES={"B01":"2629ce11ed1dca29b1ed8d3b712f94a62c55c93c782f893daa94aea7d5bdb62f",
        "C01":"cd44ab4c47f5e3071e31e73f775aa9da5a214e1d7ce6c501843a4614770933c6"}
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def matrix():
    result={}
    for p,expected in CASES.items():
        path=ROOT/"results"/("T02-"+p)/"manifest.json.gz.b64"
        raw=gzip.decompress(base64.b64decode(path.read_text().strip(),validate=True))
        assert sha(raw)==HASHES[p],"manifest digest"
        rows=json.loads(raw);result[p]=[]
        for i,name,dt,end in expected:
            r=rows[i]
            assert (r["index"],r["name"],r["dt"],r["end_s"])==(i,name,dt,end),"fixed case mismatch"
            assert r["operations"]["end_s"]==end and r["description"]["dt"]==dt and .49 in r["cut_s"]
            for key in ("description","input","operations"):assert sha(canon(r[key]))==r[key+"_sha256"],"source row digest"
            result[p].append(dict(profile=p,index=i,name=name,dt=dt,end_s=end,steps=round(end/dt),cut=round(.49/dt),identity=sha(canon(dict(profile=p,description=r["description"]))),row=r))
    assert sum(q["steps"] for rows in result.values() for q in rows)==4080
    assert sum(q["steps"]-q["cut"] for rows in result.values() for q in rows)==1140
    return result
if __name__=="__main__":
    print(json.dumps({p:[{k:v for k,v in q.items() if k!="row"} for q in rows] for p,rows in matrix().items()},sort_keys=True))
