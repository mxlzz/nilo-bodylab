import base64,gzip,hashlib,importlib.util,json,math,sys,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;REPO=ROOT.parent
def read(p):return [json.loads(l) for l in Path(p).read_text().splitlines()]
def near(a,b,eps=1e-8):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,eps) for x,y in zip(a,b))
    return abs(a-b)<=eps
def main():
    raw,replay,tm,tr=sys.argv[1:5];rows=read(raw);rr=read(replay)
    cfg=json.loads((ROOT/"T01-A01/config.json").read_text())
    historical={r["dt"]:r for r in json.loads((ROOT/"V03-A01/verdict.json").read_text())["summary"] if r["id"]=="compound"}
    bpath=REPO/"results/T01-B01";prior=json.loads((bpath/"verdict.json").read_text());bhash=hashlib.sha256(gzip.decompress(base64.b64decode((bpath/"raw.jsonl.gz.b64").read_bytes()))).hexdigest()
    original={(r["variant"],r["id"],r["dt"]):r["counts"] for r in prior["cases"]}
    decisions={};summaries={};C4=bhash==json.loads((bpath/"manifest.json").read_text())["raw_sha256"] and all(prior["criteria"].values())
    for name in ("zero","detection","tiny"):
        jr=[r["result"] for r in rows[1:] if r["candidate"]==name and r["bank"]=="joint"]
        sr=[r["result"] for r in rows[1:] if r["candidate"]==name and r["bank"]=="scale"]
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);p=tmp/"joint.jsonl";q=tmp/"replay.jsonl"
            dump=lambda data:"\n".join(json.dumps(r,sort_keys=True,allow_nan=False) for r in [{"meta":"A02"},*data])+"\n"
            # remove pure diagnostic field to preserve original evaluator's reorder check exactly
            clean=lambda r:{k:v for k,v in r.items() if k!="diagnostic"}
            p.write_text(dump([clean(r) for r in jr]));q.write_text(dump([clean(r["result"]) for r in rr[1:] if r["candidate"]==name and r["bank"]=="joint"]))
            process=subprocess.run([sys.executable,str(ROOT/"T01-A01/evaluate.py"),str(p),str(q),tm,tr],capture_output=True,text=True)
            line=next(x for x in process.stdout.splitlines() if x.startswith("VERDICT="))
            j=json.loads(line[len("VERDICT="):])
        # Joint evaluator C1–C4 unchanged; C5 also checked there against frozen source. Shared C6/C7 below.
        jc=j["criteria"]
        jcases=j["cases"]
        if name in ("zero","detection"):
            C4 &= all(r["counts"]==original[(name,r["id"],r["dt"])] for r in jcases if (name,r["id"],r["dt"]) in original)
        guards=[]
        for dt in (.001,.0005):
            ref=next(r for r in sr if r["N"]==2 and r["dt"]==dt)
            vel=ref["rows"][0]["v"];K=ref["rows"][0]["K"];onset=ref["onset"][0]
            hist=historical[dt]["velocity"]
            for r in [x for x in sr if x["dt"]==dt]:
                err=max(abs(a-b) for row in r["rows"] for a,b in zip(row["v"],vel))
                ke=max(abs(row["K"]-K) for row in r["rows"])
                hist_err=max(abs(a-b) for a,b in zip(vel,hist))
                on=onset is not None and all(x is not None and x["step"]==onset["step"] for x in r["onset"])
                physical=(r["maxP"]<=1e-8 and r["maxL"]<=1e-8 and near(r["L"],r["L0"]) and near(r["P"],r["P0"]) and r["rigid"]<=1e-8 and r["maximp"]<=1e-8 and r["maxpen"]<=.03 and r["end_force"]<=.05 and r["cross"]==0 and near(r["time"],.6) and r["peak"]>0 and all(near(x["mass"],[2,3]) and near(x["w"],[0,0]) for x in r["rows"]))
                ok=physical and on and err<=1e-8 and ke<=1e-8 and hist_err<=1e-6
                guards.append(dict(N=r["N"],dt=dt,pass_guard=ok,physical=physical,onset_equal=on,velocity_error=err,energy_error=ke,historical_error=hist_err,first=r["rows"][0],onset=r["onset"][0],maxpen=r["maxpen"],maxP=r["maxP"],maxL=r["maxL"],maximp=r["maximp"]))
        decisions[name]=dict(C1=bool(jc["C1"] and jc["C2"]),C2=bool(jc["C3"] and jc["C4"]),C3=all(g["pass_guard"] for g in guards))
        summaries[name]=dict(joint=j,scale=guards)
    C5=len(rows)==73 and all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in rows[0]["meta"]["sources"].items()) and all(s["joint"]["criteria"]["C5"] for s in summaries.values())
    C6=Path(raw).read_bytes()==Path(replay).read_bytes()
    C7=all(float(Path(p).read_text().split()[0])<=45 and int(Path(p).read_text().split()[1])<=262144 for p in (tm,tr))
    shared=dict(C4=bool(C4),C5=bool(C5),C6=bool(C6),C7=bool(C7))
    candidates=[n for n in ("zero","detection","tiny") if all(decisions[n].values()) and all(shared.values())]
    print("VERDICT="+json.dumps(dict(pass_all=bool(candidates),candidates=candidates,selected=candidates[0] if candidates else None,shared=shared,decisions=decisions,summaries=summaries,prior_raw_hash=bhash),sort_keys=True))
    return 0 if candidates else 1
if __name__=="__main__":sys.exit(main())
