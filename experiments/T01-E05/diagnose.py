"""Indexed byte-level regression diagnosis; no native engine or tolerance changes."""
import base64,gzip,hashlib,json,math,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HIST="e50c3263612d3fc6da11f665e3197a27f805bfb16a361c8569b637a14a2e2f17"
CURR="201ed9535bd739e0a62df3fca24de8f022bc561ca71f201c58189591103ab577"
def sha(x):return hashlib.sha256(x).hexdigest()
def decode(paths):
    return gzip.decompress(base64.b64decode("".join("".join((ROOT/p).read_text().split()) for p in paths),validate=True))
def bits(x):return struct.unpack(">Q",struct.pack(">d",x))[0]
def classify(path,x,y):
    p=[v for v in path if isinstance(v,str)]
    if p==["baseline","rounds","events","geometry","relative_speed","AP"] and type(x)==type(y)==float and all(math.isfinite(z) and z>0 for z in (x,y)):return "speed"
    if p in (["baseline","records"],["baseline_digest"],["restored_digest"]) and all(isinstance(z,str) and len(z)==64 and all(c in "0123456789abcdef" for c in z) for z in (x,y)):return "digest"
    return "other"
def indexed(a,b):
    out=[]
    def record(path,x,y,case):
        kind=classify(path,x,y)
        row=dict(case=case,path=path,old=x,new=y,kind=kind)
        if kind=="speed":row.update(old_hex=x.hex(),new_hex=y.hex(),ulp=abs(bits(x)-bits(y)),abs_error=abs(x-y))
        out.append(row)
    def visit(x,y,path,case):
        if type(x)!=type(y):record(path,x,y,case)
        elif isinstance(x,dict):
            for k in sorted(set(x)|set(y)):
                if k not in x or k not in y:record(path+[k],x.get(k,"<missing>"),y.get(k,"<missing>"),case)
                else:visit(x[k],y[k],path+[k],case)
        elif isinstance(x,list):
            if len(x)!=len(y):record(path+["length"],len(x),len(y),case)
            for i,(p,q) in enumerate(zip(x,y)):visit(p,q,path+[i],case)
        elif json.dumps(x,sort_keys=True)!=json.dumps(y,sort_keys=True):record(path,x,y,case)
    aa=a.splitlines();bb=b.splitlines()
    if len(aa)!=len(bb):record(["rows"],len(aa),len(bb),["all"])
    for i,(x,y) in enumerate(zip(aa,bb)):
        x=json.loads(x);y=json.loads(y)
        visit(x,y,[],[i,x.get("id"),x.get("dt")])
    return out
def allowed(d):
    return len(d)==8 and sum(r["kind"]=="speed" for r in d)==2 and sum(r["kind"]=="digest" for r in d)==6 and all(r["case"][1]=="approach" for r in d) and all(0<r["ulp"]<=2 and min(r["old"],r["new"])>1e-8 for r in d if r["kind"]=="speed")
def controls():
    def row(x,other=0,digest="a"*64):
        return (json.dumps(dict(id="approach",dt=.001,baseline=dict(rounds=[dict(events=[dict(geometry=dict(relative_speed=dict(AP=x)))])],records=[digest]),other=other))+"\n").encode()
    x=.04;vals=[x]
    for _ in range(3):vals.append(math.nextafter(vals[-1],math.inf))
    d=[indexed(row(x),row(v)) for v in vals[1:]]
    return [len(q)==1 and q[0]["kind"]=="speed" and q[0]["ulp"]==i for i,q in enumerate(d,1)]+[indexed(row(x),row(x))==[],indexed(row(x),row(x,other=1))[0]["kind"]=="other",indexed(row(x),row(x,digest="b"*64))[0]["kind"]=="digest"]
def main():
    cm=json.loads((ROOT/"results/T01-C01/manifest.json").read_text())
    em=json.loads((ROOT/"results/T01-E03/manifest.json").read_text())["regression"]
    h=decode(cm.get("raw_files") or ["results/T01-C01/raw.jsonl.gz.b64"])
    c=decode(em["c01_raw_files"])
    d=indexed(h,c);r=indexed(c,h)
    reverse=all(a["case"]==b["case"] and a["path"]==b["path"] and a["old"]==b["new"] and a["new"]==b["old"] for a,b in zip(d,r)) and len(d)==len(r)
    checks=controls()
    C=dict(C1=sha(h)==HIST==cm["raw_sha256"] and sha(c)==CURR==em["c01_sha256"],C2=len(d)==8 and len(r)==8,C3=allowed(d),C4=all(checks) and reverse and indexed(h,h)==[] and indexed(c,c)==[])
    print(json.dumps(dict(criteria=C,pass_all=all(C.values()),historical_sha=sha(h),current_sha=sha(c),differences=d,reverse=reverse,controls=checks),sort_keys=True,allow_nan=False))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
