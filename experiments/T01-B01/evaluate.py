import importlib.util,json,math,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;SRC=HERE.parent/"T01-A01";RESULTS=HERE.parent.parent/"results/T01-A01"
sp=importlib.util.spec_from_file_location("a01eval",SRC/"evaluate.py");ev=importlib.util.module_from_spec(sp);sp.loader.exec_module(ev)
def read(p):return [json.loads(l) for l in Path(p).read_text().splitlines()]
def main():
    raw,replay,tm,tr=sys.argv[1:5];rr=read(raw);configs={c["id"]:c for c in json.loads((SRC/"config.json").read_text())}
    manifest=json.loads((RESULTS/"manifest.json").read_text());original_bytes=b"".join((RESULTS.parent.parent/p).read_bytes() for p in manifest["ordered_files"])
    original_hash=hashlib.sha256(original_bytes).hexdigest()
    original={ (r["id"],r["dt"]):r for r in map(json.loads,original_bytes.splitlines()[1:])}
    metrics={};equal=True;invariants=True
    for item in rr[1:]:
        r=item["result"];name=item["variant"];key=(name,r["id"],r["dt"])
        q=ev.check(r,configs[r["id"]]);q["initial_force"]=r["diagnostic"]["initial_force"];q["initial_contacts"]=r["diagnostic"]["initial_contacts"]
        q["first"]=[dict(owner=e["owner"],obs=e["obs"],geometry=e["geometry"]) for e in r["rounds"][0]["events"]]
        q["maxP"]=r["maxP"];q["maxL"]=r["maxL"];q["maxfree"]=r["maxfree"];q["impulse"]=r["impulse"]
        if name=="positive":equal &= {k:v for k,v in r.items() if k!="diagnostic"}==original[(r["id"],r["dt"])]
        invariants &= q["reference"] and q["boundary"] and r["maxP"]<=1e-8 and r["maxL"]<=1e-8 and (q["physical"] if r["id"] in ("impact","remote-donor") else True)
        metrics[key]=q
    def checks(name,dt):
        a,i,s,m,r=[metrics[(name,x,dt)] for x in ("scarce","impact","stationary","masked","remote-donor")]
        ok=a["counts"]=={"A":[2,6],"B":[1,3]} and a["physical"] and s["counts"]["B"]==[30,30] and m["counts"]["B"]==[30,30] and s["physical"] and m["physical"] and s["peak"]<=1e-8 and m["peak"]<=1e-8 and all(i["history"]["B"][:19]) and i["counts"]["B"][0]<=25 and i["physical"] and r["counts"]["B"]==[0,0]
        first=lambda q:next(e for e in q["first"] if e["owner"]=="B")
        cause=first(a)["obs"]["touch"]["BP"] and first(s)["obs"]["touch"]["BP"] and first(i)["obs"]["touch"]["BP"] and max(abs(f) for f in a["initial_force"])<=1e-8 and max(abs(f) for f in s["initial_force"])<=1e-8
        return bool(ok),bool(cause)
    candidates=[name for name in ("zero","detection") if all(all(checks(name,dt)) for dt in (.001,.0005))]
    original_failure=all(not checks("positive",dt)[0] for dt in (.001,.0005))
    pos_cause=all(max(abs(f) for f in metrics[("positive","scarce",dt)]["initial_force"])>1e-8 and all(not e["obs"]["touch"]["BP"] for e in metrics[("positive","scarce",dt)]["first"] if e["owner"]=="B") for dt in (.001,.0005))
    C1=equal and original_hash==manifest["raw_sha256"];C2=invariants;C3=bool(candidates) and original_failure;C4=pos_cause and bool(candidates)
    C5=len(metrics)==40 and rr[0]["meta"]["source_sha256"]==hashlib.sha256((SRC/"run.py").read_bytes()).hexdigest() and rr[0]["meta"]["config_sha256"]==hashlib.sha256((SRC/"config.json").read_bytes()).hexdigest()
    C6=Path(raw).read_bytes()==Path(replay).read_bytes();C7=all(float(Path(p).read_text().split()[0])<=30 and int(Path(p).read_text().split()[1])<=131072 for p in (tm,tr))
    verdict={f"C{i}":bool(x) for i,x in enumerate((C1,C2,C3,C4,C5,C6,C7),1)}
    print("VERDICT="+json.dumps(dict(criteria=verdict,candidates=candidates,original_hash=original_hash,cases=[dict(variant=k[0],id=k[1],dt=k[2],**v) for k,v in metrics.items()]),sort_keys=True))
    return 0 if all(verdict.values()) else 1
if __name__=="__main__":sys.exit(main())
