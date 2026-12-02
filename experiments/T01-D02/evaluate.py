import base64,gzip,hashlib,json,sys,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;REPO=ROOT.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def archived(id):
    p=REPO/"results"/id;m=json.loads((p/"manifest.json").read_text())
    names=m.get("raw_files")
    if names:raw=b"".join((REPO/n).read_bytes() for n in names)
    else:raw=(p/"raw.jsonl.gz.b64").read_bytes()
    data=gzip.decompress(base64.b64decode(raw))
    return data,sha(data)==m["raw_sha256"]
def compare(a,b):
    ar=[json.loads(l) for l in a.splitlines()];br=[json.loads(l) for l in b.splitlines()];out={};counts=collections.Counter()
    def visit(x,y,path,case):
        if type(x)==type(y) and isinstance(x,dict):
            for k in sorted(set(x)|set(y)):
                if k in x and k in y:visit(x[k],y[k],path+[k],case)
                else:record(path+[k],x.get(k,"<missing>"),y.get(k,"<missing>"),case,"missing")
        elif type(x)==type(y) and isinstance(x,list):
            if len(x)!=len(y):record(path+["length"],len(x),len(y),case,"length")
            for i,(v,w) in enumerate(zip(x,y)):visit(v,w,path+["[]"],case)
        elif type(x)!=type(y) or x!=y or json.dumps(x,sort_keys=True)!=json.dumps(y,sort_keys=True):
            record(path,x,y,case,"value")
    def record(path,x,y,case,kind):
        key="/".join(path);counts[key]+=1
        cls="metadata" if path[:2]==["checkpoint","payload"] and len(path)>2 and path[2]!="record" else "digest" if any("digest" in v or "sha256" in v for v in path) or "records" in path else "numeric" if isinstance(x,(float,int)) and not isinstance(x,bool) and isinstance(y,(float,int)) and not isinstance(y,bool) else "other"
        if key not in out:out[key]=dict(case=case,first_a=x,first_b=y,kind=kind,classification=cls)
    if len(ar)!=len(br):record(["row_count"],len(ar),len(br),"all","length")
    for x,y in zip(ar,br):visit(x,y,[ ],[x.get("id"),x.get("dt")])
    for k,n in counts.items():out[k]["count"]=n
    return dict(byte_equal=a==b,sha_a=sha(a),sha_b=sha(b),count=sum(counts.values()),paths=out)
def main():
    names=["original","original-replay","subclass","subclass-replay"];data={n:Path(n+".jsonl").read_bytes() for n in names}
    c01,ok1=archived("T01-C01");d01,ok2=archived("T01-D01")
    verdicts=[json.loads(Path(n+"-verdict.json").read_text()) for n in ("original","subclass")]
    diffs={k:compare(a,b) for k,a,b in [("original_subclass",data["original"],data["subclass"]),("archive_original",c01,data["original"]),("archive_subclass",c01,data["subclass"])]}
    caps=all(float(Path(n+".time").read_text().split()[0])<=30 and int(Path(n+".time").read_text().split()[1])<=262144 for n in names)
    C=dict(C1=ok1 and ok2,C2=data["original"]==data["original-replay"] and data["subclass"]==data["subclass-replay"],C3=data["original"]==data["subclass"] and all(v["pass_all"] for v in verdicts),C4=True,C5=caps)
    print("DIAGNOSTIC="+json.dumps(dict(criteria=C,pass_all=all(C.values()),diffs=diffs,hashes={n:sha(d) for n,d in data.items()},archived_d01_sha=sha(d01),original_criteria=verdicts[0]["criteria"],subclass_criteria=verdicts[1]["criteria"]),sort_keys=True))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
