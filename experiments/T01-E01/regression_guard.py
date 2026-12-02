"""Exact no-option archival guard, with frozen C01/D01 evaluators run separately."""
import base64,gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=HERE.parents[1]
def hash_file(p):
    with open(p,"rb") as s:return hashlib.file_digest(s,"sha256").hexdigest()
def archive(id):
    p=REPO/"results"/id;m=json.loads((p/"manifest.json").read_text());files=m.get("raw_files")
    data=b"".join((REPO/n).read_bytes() for n in files) if files else (p/"raw.jsonl.gz.b64").read_bytes()
    actual=hashlib.sha256(gzip.decompress(base64.b64decode(data))).hexdigest()
    return actual,actual==m["raw_sha256"]
def main():
    out={};C={}
    for label,id,limit in (("c","T01-C01",30),("d","T01-D01",45)):
        ah,ok=archive(id)
        names=[label+"-"+n for n in ("original","original-replay","subclass","subclass-replay")]
        hashes={n:hash_file(n+".jsonl") for n in names}
        vals={n:json.loads(Path(label+"-"+n+"-verdict.json").read_text()) for n in ("original","subclass")}
        caps=all(float(Path(n+".time").read_text().split()[0])<=limit and int(Path(n+".time").read_text().split()[1])<=262144 for n in names)
        evalcaps=all(float(Path(label+"-"+n+"-eval.time").read_text().split()[0])<=10 and int(Path(label+"-"+n+"-eval.time").read_text().split()[1])<=131072 for n in ("original","subclass"))
        C[label]=ok and all(h==ah for h in hashes.values()) and all(x["pass_all"] for x in vals.values()) and caps and evalcaps
        out[label]=dict(archive=ah,archive_integrity=ok,hashes=hashes,criteria={k:v["criteria"] for k,v in vals.items()},caps=caps,eval_caps=evalcaps)
    result=dict(criteria=C,pass_all=all(C.values()),details=out)
    Path("regression-verdict.json").write_text(json.dumps(result,sort_keys=True)+"\n")
    print("REGRESSION_VERDICT="+json.dumps(result,sort_keys=True))
    return 0 if result["pass_all"] else 1
if __name__=="__main__":sys.exit(main())
