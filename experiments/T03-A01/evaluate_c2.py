"""C2 runner/evaluator; source/catalog stage contains no historical results."""
import base64,copy,gzip,hashlib,importlib.util,io,json,math,sys,subprocess,tarfile
from pathlib import Path
from physical_readback import readback
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def load_rows():
    rows={}
    for p,h in (("B01","2629ce11ed1dca29b1ed8d3b712f94a62c55c93c782f893daa94aea7d5bdb62f"),("C01","cd44ab4c47f5e3071e31e73f775aa9da5a214e1d7ce6c501843a4614770933c6")):
        raw=gzip.decompress(base64.b64decode((ROOT/"results"/("T02-"+p)/"manifest.json.gz.b64").read_text().strip(),validate=True))
        ck(sha(raw)==h,"manifest")
        for row in json.loads(raw):
            for f in ("description","input","operations"):ck(sha(canon(row[f]))==row[f+"_sha256"],"row hash")
            rows[p,row["index"]]=row
    ck(len(rows)==30,"source rows")
    return rows
def inputs(data):
    c=json.loads((data/"catalog.json").read_bytes());p=json.loads((data/"provenance.json").read_bytes());rows=load_rows()
    entries={(e["profile"],e["identity"]):e for e in c["entries"]}
    prov={(e["profile"],e["identity"]):e for e in p["entries"]}
    ck(len(entries)==len(prov)==28 and set(entries)==set(prov),"entries")
    seen=[];mapping={}
    for k,e in entries.items():
        ck(sha(canon(dict(profile=k[0],description=e["description"])))==k[1],"identity")
        source=[]
        for r in prov[k]["rows"]:
            row=rows[k[0],r["index"]];seen.append((k[0],r["index"]))
            ck(canon(row["description"])==canon(e["description"]) and row["name"]==r["name"] and row["dt"]==r["dt"],"literal provenance")
            source.append(row)
        ck(all(canon(x["input"])==canon(source[0]["input"]) and canon(x["operations"])==canon(source[0]["operations"]) for x in source),"duplicate source mapping")
        mapping[k]=source
    ck(sorted(seen)==sorted(rows),"30 source rows once")
    return entries,mapping
def load_catalog(stage):
    spec=importlib.util.spec_from_file_location("staged_catalog",stage/"experiments/T03-A01/catalog.py")
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod
def request(e):return dict(profile=e["profile"],identity=e["identity"],description=copy.deepcopy(e["description"]))
def negatives(mod,c,entries,mapping,raw):
    def pick(p,n):return request(next(e for k,e in entries.items() if k[0]==p and mapping[k][0]["name"]==n and mapping[k][0]["dt"]==.001))
    q=pick("B01","line-wear");relay=pick("C01","relay-wear");e3=pick("B01","line-E3")
    results={}
    def check(name,fn):
        old=c.dispatches;keys=copy.deepcopy(c._entries);orig=c._raw
        try:fn()
        except ValueError as ex:results[name]=str(ex)
        else:raise AssertionError("accepted "+name)
        ck(c.dispatches==old and c._entries==keys and c._raw==orig,"rejection mutated or dispatched "+name)
    def mutate(name,fn,src=q):
        x=copy.deepcopy(src);fn(x);before=repr(x)
        ck(before!=repr(src),"no-op "+name)
        check(name,lambda:c.initialize(x))
        ck(repr(x)==before,"caller mutated "+name)
    def d(x):return x["description"]
    def b(x):return next(o for o in d(x)["organisms"] if o["id"]==d(x)["bindings"]["competitor"])
    def n(x):return b(x)["nodes"][-1]
    mutate("unknown-profile",lambda x:x.update(profile="UNKNOWN"))
    mutate("unknown-identity",lambda x:x.update(identity="missing"))
    mutate("wrong-identity-digest",lambda x:x.update(identity=("0" if x["identity"][0]!="0" else "1")+x["identity"][1:]))
    mutate("relay-under-B01",lambda x:x.update(profile="B01"),relay)
    mutate("E3-under-C01",lambda x:x.update(profile="C01"),e3)
    mutate("geometry",lambda x:n(x)["p_m"].__setitem__(0,n(x)["p_m"][0]+.1))
    mutate("role",lambda x:n(x).update(role="relay"))
    mutate("mass",lambda x:n(x).update(mass_kg=2))
    mutate("radius",lambda x:n(x).update(radius_m=.3))
    mutate("reserve",lambda x:b(x).update(reserve_quanta=-1))
    mutate("schedule",lambda x:d(x)["profile"]["operations"].update(end_s=.81))
    mutate("dt",lambda x:d(x).update(dt=.002))
    mutate("reverse-link",lambda x:b(x)["transport_links"][0].reverse())
    mutate("member-order",lambda x:next(g[1] for g in d(x)["group_order"] if len(g[1])>1).reverse())
    mutate("extra-field",lambda x:d(x).update(extra=1))
    mutate("missing-field",lambda x:d(x).pop("bindings"))
    mutate("nonfinite",lambda x:d(x).update(dt=float("nan")))
    duplicate=b'{"profile":"B01","profile":"B01","identity":"'+q["identity"].encode()+b'"}'
    check("duplicate-json-key",lambda:c.initialize(mod.decode(duplicate)))
    mutate("checkpoint-as-description",lambda x:x.update(description={"payload":{"schema":5},"sha256":"0"*64}))
    mutate("unvalidated-E1",lambda x:b(x).update(reserve_quanta=1))
    check("wrong-catalog-digest",lambda:mod.Catalog(raw+b" "))
    mutate("A01-profile",lambda x:x.update(profile="A01"))
    mutate("K01-profile",lambda x:x.update(profile="K01"))
    ck(len(results)==23,"negative count")
    return results
def run(mode,stage,data,out):
    entries,mapping=inputs(data);raw=(data/"catalog.json").read_bytes()
    ck(not (stage/"results").exists(),"historical results in stage")
    mod=load_catalog(stage);c=mod.Catalog(raw)
    ck(c.list()==[dict(profile=p,identity=i) for p,i in sorted(entries)],"list")
    for k,e in entries.items():ck(canon(c.inspect(*k))==canon(e["description"]),"inspect")
    order=sorted(entries)
    if mode=="replay":
        # Reverse within each profile and interleave while both have entries.
        a=[k for k in reversed(order) if k[0]=="B01"];b=[k for k in reversed(order) if k[0]=="C01"];order=[]
        while a or b:
            if b:order.append(b.pop(0))
            if a:order.append(a.pop(0))
    neg=negatives(mod,c,entries,mapping,raw) if mode=="catalog" else {}
    ck(c.dispatches==0,"negative dispatches")
    results=[]
    for k in order:
        e=entries[k];r=mapping[k][0];q=request(e);before=canon(q)
        if mode=="baseline":
            inp=dict(profile=k[0],input=r["input"],dt=r["dt"],operations=r["operations"])
            proc=subprocess.run([sys.executable,str(HERE/"baseline_worker.py")],input=canon(inp),capture_output=True,check=True,timeout=30)
            z=json.loads(proc.stdout)
        else:
            try:z=c.initialize(q if mode=="catalog" else dict(profile=k[0],identity=k[1]))
            except subprocess.CalledProcessError as ex:raise RuntimeError(ex.stderr.decode(errors="replace")) from ex
        ck(canon(q)==before,"caller mutation")
        for f in ("input","dt","operations"):ck(canon(z[f])==canon(r[f]),"mapping "+f+" "+str(k))
        ck(z["allocations"]>0,"no native allocation")
        physical=readback(z["initial"],e["description"])
        results.append(dict(profile=k[0],identity=k[1],source_indices=[x["index"] for x in mapping[k]],output=z,physical=physical))
    ck(len(results)==28 and c.dispatches==(0 if mode=="baseline" else 28),"dispatch coverage")
    out.write_bytes(canon(dict(mode=mode,order=[list(k) for k in order],rows=results,negative=neg,dispatches=c.dispatches,native_steps=0)))
    print("C2_MODE="+mode+" 28 initialized; negatives="+str(len(neg)),flush=True)
def historical():
    found={}
    for p in ("B01","C01"):
        for batch in ("coarse","fine"):
            src=ROOT/"results"/("T02-"+p)/"full"/batch
            idx=json.loads((src/"index.json").read_text());v=json.loads((src/"verdict.json").read_text())
            ck(v["index"]==idx and v["physics"]["C3"] and v["persistence"]["C4"],"historical verdict")
            packed=b"".join(base64.b64decode((src/f"chunk-{i:05d}.b64").read_text().strip(),validate=True) for i in range(idx["chunks"]))
            ck(len(packed)==idx["gzip_bytes"] and sha(packed)==idx["gzip_sha256"],"historical archive")
            want={k:v for k,v in idx["files"].items() if k.endswith("/initial.json")}
            seen=set()
            with tarfile.open(fileobj=io.BytesIO(packed),mode="r|gz") as tar:
                for m in tar:
                    if m.name not in want:continue
                    ck(m.isfile() and m.name not in seen,"historical member")
                    seen.add(m.name);raw=tar.extractfile(m).read();meta=want[m.name]
                    ck(len(raw)==meta["bytes"] and sha(raw)==meta["sha256"],"historical initial hash")
                    i=int(m.name.split("/")[0].split("-")[1]);ck((p,i) not in found,"duplicate archive row")
                    found[p,i]=dict(initial=json.loads(raw),sha256=sha(raw))
            ck(seen==set(want),"historical initial coverage")
    ck(len(found)==30,"archived rows")
    return found
def compare_numeric(a,b,path=""):
    if type(a)==dict:
        ck(type(b)==dict and set(a)==set(b),"archived keys "+path)
        for k in a:compare_numeric(a[k],b[k],path+"/"+k)
    elif type(a)==list:
        ck(type(b)==list and len(a)==len(b),"archived list "+path)
        for i,(x,y) in enumerate(zip(a,b)):compare_numeric(x,y,path+"/"+str(i))
    elif type(a)==float or type(b)==float:
        ck(type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=(1e-10 if path.endswith(("/t","/recipe_t")) else 1e-8),"archived numeric "+path)
    else:ck(type(a)==type(b) and a==b,"archived discrete "+path)
def compare(data,folder):
    entries,mapping=inputs(data);old=historical()
    runs={mode:json.loads((folder/(mode+".json")).read_bytes()) for mode in ("baseline","catalog","replay")}
    maps={m:{(r["profile"],r["identity"]):r for r in v["rows"]} for m,v in runs.items()}
    for m,v in runs.items():ck(v["mode"]==m and v["native_steps"]==0 and len(v["rows"])==28 and set(maps[m])==set(entries),"mode coverage")
    ck(len(runs["catalog"]["negative"])==23 and runs["baseline"]["dispatches"]==0 and runs["catalog"]["dispatches"]==runs["replay"]["dispatches"]==28,"counts")
    checks=[]
    for k in sorted(entries):
        a,b,c=(maps[m][k] for m in ("baseline","catalog","replay"))
        ck(canon(b)==canon(c),"same-host replay")
        ck(canon(a["physical"])==canon(b["physical"]),"physical readback")
        ck(canon(a["output"])==canon({f:v for f,v in b["output"].items() if f!="modules"}),"baseline equality")
        initial=b["output"]["initial"]
        for source in mapping[k]:
            hist=old[k[0],source["index"]]
            # Native vector binary encoding is intentionally not compared across hosts.
            actual=copy.deepcopy(initial);expected=copy.deepcopy(hist["initial"])
            actual["record"]["native"].pop("vector");expected["record"]["native"].pop("vector")
            compare_numeric(actual,expected)
            checks.append(dict(profile=k[0],index=source["index"],identity=k[1],historical_sha=hist["sha256"],initial_sha=sha(canon(initial))))
    ck(len(checks)==30,"archived comparisons")
    verdict=dict(pass_all=True,entries=28,source_rows=30,negative=23,initializations=84,native_steps=0,baseline_exact=True,replay_exact=True,archived_numeric=True,checks=checks)
    (folder/"verdict.json").write_bytes(canon(verdict));print("C2_VERDICT="+json.dumps({k:v for k,v in verdict.items() if k!="checks"},sort_keys=True),flush=True)
if __name__=="__main__":
    if sys.argv[1]=="compare":compare(Path(sys.argv[2]),Path(sys.argv[3]))
    else:run(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
