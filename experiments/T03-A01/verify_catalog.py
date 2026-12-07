"""Independent row-by-row catalog verification; no extractor imports."""
import base64,collections,gzip,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXPECTED={
 "B01":("2629ce11ed1dca29b1ed8d3b712f94a62c55c93c782f893daa94aea7d5bdb62f",["direct","adapter","line-wear","line-no-wear","line-fixed","line-ungrown","line-E3"],"evidence/T02-B01-full-stored-review.md"),
 "C01":("cd44ab4c47f5e3071e31e73f775aa9da5a214e1d7ce6c501843a4614770933c6",["direct-wear","relay-wear","direct-no-wear","relay-no-wear","direct-fixed","relay-fixed","direct-ungrown","relay-ungrown"],"evidence/T02-C01-full-stored-review.md"),
}
def encode(v):return json.dumps(v,ensure_ascii=True,allow_nan=False,separators=(",",":"),sort_keys=True).encode()
def digest(v):return hashlib.sha256(v).hexdigest()
def check(ok,msg):
    if not ok:raise AssertionError(msg)
def main(out):
    files=[(out/(n+".json")).read_bytes() for n in ("catalog","provenance")]
    c,p=map(json.loads,files)
    check([encode(c),encode(p)]==files,"canonical")
    check(set(c)=={"schema","entries"} and c["schema"]==1,"catalog schema")
    check(set(p)=={"schema","source_base","sources","entries","references_only"} and p["schema"]==1,"provenance schema")
    check(p["source_base"]=="5f2c954a4eb8825f849c6169d35c381e2bc1f21a" and p["references_only"]==["T02-A01","T01-K01","F-local/P-local 0.1"],"reference metadata")
    check(set(p["sources"])==set(EXPECTED),"sources")
    keys=[];seen={};lookup={}
    for e in c["entries"]:
        check(set(e)=={"profile","identity","description"},"payload fields")
        k=(e["profile"],e["identity"])
        check(k[0] in EXPECTED and k not in lookup,"profile or duplicate")
        check(digest(encode({"profile":k[0],"description":e["description"]}))==k[1],"identity")
        keys.append(k);lookup[k]=e["description"]
    check(keys==sorted(keys) and len(keys)==28,"order/count")
    check(collections.Counter(k[0] for k in keys)=={"B01":12,"C01":16},"profile counts")
    for e in p["entries"]:
        check(set(e)=={"profile","identity","description_sha256","rows"},"provenance fields")
        k=(e["profile"],e["identity"])
        check(k in lookup and k not in seen,"provenance key")
        seen[k]=e
        check(e["description_sha256"]==digest(encode(lookup[k])),"provenance digest")
    check(list(seen)==keys,"provenance order")
    matched=collections.defaultdict(list)
    for profile,(want,names,ev) in EXPECTED.items():
        path="results/T02-"+profile+"/manifest.json.gz.b64"
        raw=gzip.decompress(base64.b64decode((ROOT/path).read_text().strip(),validate=True))
        check(digest(raw)==want,"source hash")
        rows=json.loads(raw)
        check(len(rows)==2*len(names),"source count")
        check(p["sources"][profile]==dict(path=path,sha256=want,rows=len(rows),evidence=ev),"source provenance")
        check((ROOT/ev).is_file(),"review missing")
        for i,row in enumerate(rows):
            check(row["index"]==i and row["name"]==names[i%len(names)] and row["dt"]==(.001 if i<len(names) else .0005),"matrix")
            for f in ("description","input","operations"):
                check(digest(encode(row[f]))==row[f+"_sha256"],"source row hash")
            matches=[k for k in keys if k[0]==profile and encode(lookup[k])==encode(row["description"])]
            check(len(matches)==1,"literal description mapping")
            k=matches[0]
            matched[k].append(dict(index=i,name=row["name"],dt=row["dt"],description_sha256=row["description_sha256"]))
            check(lookup[k]["profile"]["operations"]==row["operations"] and lookup[k]["dt"]==row["dt"],"operations")
    check(set(matched)==set(lookup) and sum(map(len,matched.values()))==30,"coverage")
    for k,v in matched.items():check(seen[k]["rows"]==v,"row provenance")
    check(sorted((k[0],tuple(r["index"] for r in v)) for k,v in matched.items() if len(v)>1)==[("B01",(0,1)),("B01",(7,8))],"dedup")
    print("C1_VERDICT="+json.dumps(dict(pass_all=True,source_rows=30,entries=28,profiles={"B01":12,"C01":16},catalog_sha=digest(files[0]),provenance_sha=digest(files[1])),sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
