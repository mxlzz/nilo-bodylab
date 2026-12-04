"""Isolated frozen-input numerical witness. No native simulation or edits."""
import base64,gzip,hashlib,json,math,struct,sys
from decimal import Decimal,localcontext
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
HIST="e50c3263612d3fc6da11f665e3197a27f805bfb16a361c8569b637a14a2e2f17"
CURR="201ed9535bd739e0a62df3fca24de8f022bc561ca71f201c58189591103ab577"
TH=1e-8
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)
def load(p):return json.loads((ROOT/p).read_bytes())
def decode(paths):return gzip.decompress(base64.b64decode("".join("".join((ROOT/p).read_text().split()) for p in paths),validate=True))
def rows(b):return [json.loads(l) for l in b.splitlines()]
def hx(v):return [float(x).hex() for x in v]
def bits(v):return struct.unpack(">Q",struct.pack(">d",v))[0]
def ulp(a,b):return abs(bits(a)-bits(b))
def point(z,i,a):
    b=z["bodies"][i];r=np.asarray(z["pos"][a])-np.asarray(b["C"])
    return np.asarray(b["V"])+b["w"]*np.array([-r[1],r[0]])
def scalar_point(z,i,a):
    b=z["bodies"][i];x,y=[float(p)-float(c) for p,c in zip(z["pos"][a],b["C"])]
    vx,vy=map(float,b["V"]);w=float(b["w"])
    return vx+w*(-y),vy+w*x
def extract(row):
    rd=row["baseline"]["rounds"][1];pre=rd["pre"];z=pre["physical"]
    idx={g["key"]:i for i,g in enumerate(pre["recipe"])}
    a=point(z,idx["A"],"AP");b=point(z,idx["donor"],"donor")
    sa=scalar_point(z,idx["A"],"AP");sb=scalar_point(z,idx["donor"],"donor")
    v=a-b;sv=[x-y for x,y in zip(sa,sb)]
    event=next(e for e in rd["events"] if e["owner"]=="A")
    return pre,hx(a),hx(b),hx(v),hx(sv),v,float(event["geometry"]["relative_speed"]["AP"])
def measure(id,v,expected=None):
    x,y=map(float,v)
    with localcontext() as c:
        c.prec=100
        a,b=Decimal.from_float(x),Decimal.from_float(y)
        ref=float((a*a+b*b).sqrt())
    vals=dict(numpy=float(np.linalg.norm(np.asarray([x,y],dtype=np.float64))),scalar=math.sqrt(x*x+y*y),hypot=math.hypot(x,y),reference=ref)
    return dict(id=id,input=hx([x,y]),values={k:a.hex() for k,a in vals.items()},ulp={k:ulp(a,ref) for k,a in vals.items()},eligible={k:a<=TH for k,a in vals.items()},expected=expected)
def main():
    cm=load("results/T01-C01/manifest.json");em=load("results/T01-E03/manifest.json")["regression"]
    h=decode(cm.get("raw_files") or ["results/T01-C01/raw.jsonl.gz.b64"]);c=decode(em["c01_raw_files"])
    hr={r["dt"]:r for r in rows(h) if r["id"]=="approach"};cr={r["dt"]:r for r in rows(c) if r["id"]=="approach"}
    C1=sha(h)==HIST==cm["raw_sha256"] and sha(c)==CURR==em["c01_sha256"] and set(hr)==set(cr)=={.001,.0005}
    C2=True;out=[];witness=[]
    for dt in (.001,.0005):
        a,b=extract(hr[dt]),extract(cr[dt])
        same=canon(a[0])==canon(b[0]) and a[1:5]==b[1:5] and a[3]==a[4] and b[3]==b[4]
        C1 &= same
        r=measure("approach-"+str(dt),a[5],False);ref=float.fromhex(r["values"]["reference"])
        old,new=a[6],b[6];C2 &= old.hex()=="0x1.4d7251582c7b3p-5" and new.hex()=="0x1.4d7251582c7b4p-5" and r["values"]["numpy"] in (old.hex(),new.hex()) and ulp(old,ref)<=2 and ulp(new,ref)<=2
        witness.append(dict(dt=dt,pre_sha=sha(canon(a[0]).encode()),ap=a[1],donor=a[2],vector=a[3],scalar_vector=a[4],same=same,historical=old.hex(),e03=new.hex()))
        out.append(r)
    cases=[("zero",(0.,0.),True),("signed-zero",(-0.,0.),True),("345",(.3,.4),False),("negative-x",(-.3,.4),False),("negative-y",(.3,-.4),False),("swap",(.4,.3),False),("unit",(.6,.8),False),("boundary",(TH,0),True),("below",(math.nextafter(TH,0),0),True),("above",(math.nextafter(TH,math.inf),0),False),("negative-axis",(0,-TH),True),("diagonal-in",(6e-9,6e-9),True),("diagonal-out",(8e-9,8e-9),False),("negative-in",(-8e-9,0),True)]
    for id,v,e in cases:out.append(measure(id,v,e))
    good={k:all(r["ulp"][k]<=1 and r["eligible"][k]==r["eligible"]["reference"]==r["expected"] for r in out) for k in ("scalar","hypot")}
    C3=all(r["ulp"]["numpy"]<=2 and r["eligible"]["numpy"]==r["expected"] for r in out) and any(good.values())
    C=dict(C1=bool(C1),C2=bool(C2),C3=bool(C3))
    print(canon(dict(criteria=C,pass_local=all(C.values()),qualifies=good,witness=witness,cases=out,historical_sha=sha(h),e03_sha=sha(c))))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
