import json,base64,hashlib,math,sys,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def near(a,b):return abs(a-b)<=1e-8
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()];cfg=json.loads((HERE/"config.json").read_text())
    refs3=json.loads((ROOT/"V03-A01"/"verdict.json").read_text())["summary"];refs4=json.loads((ROOT/"V04-A01"/"verdict.json").read_text())["summary"]
    C={f"C{i}":True for i in range(1,8)};assert [(r["id"],r["dt"]) for r in rows[1:]]==[(c["id"],dt) for c in cfg for dt in (.001,.0005)]
    summary=[]
    for r in rows[1:]:
        c=next(x for x in cfg if x["id"]==r["id"]);dt=r["dt"];collision=c["kind"]=="collision";cut=round((.21 if collision else .02)/dt);stop=round((.6 if collision else .12)/dt)
        p=r["checkpoint"]["payload"];meta=p["meta"];raw=base64.b64decode(p["vector"],validate=True)
        C["C1"] &= r["fresh"] and r["native_exact"] and r["restored_start"]==p["step"]==cut and near(p["t"],cut*dt) and len(raw)==8*meta["size"] and all(math.isfinite(x[0]) for x in struct.iter_unpack("<d",raw)) and r["checkpoint_bytes"]==len(canon(r["checkpoint"])) and sha(canon(p))==r["checkpoint"]["sha256"]
        C["C2"] &= all(r[k] for k in ("prefix_equal","suffix_equal","all_equal","final_equal")) and r["baseline_digest"]==r["restored_digest"] and r["baseline_suffix_digest"]==r["restored_suffix_digest"] and r["records"]==stop and r["suffix_records"]==stop-cut and r["baseline_final"]==r["restored_final"]
        C["C2"] &= r["checkpoint_force"]>1 if collision else p["stock"]["x"]==(2 if c["id"]=="remote" else 1)
        f=r["restored_final"];z=f["physical"]
        C["C3"] &= f["step"]==stop and near(z["t"],stop*dt) and f["owners"]==meta["owners"] and set(z["pos"])==set(meta["owners"]) and set(f["states"])=={"A","B"}
        if collision:
            q=next(x for x in refs3 if x["id"]=="compound" and x["dt"]==dt)
            C["C3"] &= f["stock"] is None and p["stock"] is None and all(near(b["V"][0],v) for b,v in zip(z["bodies"],q["velocity"])) and near(z["P"][0],-.5) and near(z["K"],.625-q["loss"]) and [f["states"][a]["Q"] for a in ("A","B")]==[5,6] and [f["states"][a]["E"] for a in ("A","B")]==[0,3]
        else:
            q=next(x for x in refs4 if x["id"]==c["id"] and x["dt"]==dt)
            C["C3"] &= f["states"]==q["states"] and f["stock"]==q["stock"] and near(z["P"][0],.5) and near(z["K"],.025)
        C["C4"] &= set(r["negative"])=={"digest","schema","missing-ledger","wrong-dt","vector-length","negative-reserve"} and all(v.startswith("checkpoint rejected:") for v in r["negative"].values())
        C["C5"] &= meta["schema"]==1 and meta["config"]==c and meta["dt"]==dt and meta["core"]=="4.0.1" and meta["numpy"]=="2.3.5" and meta["machine"]=="x86_64" and meta["mask"]>0 and all(sha((ROOT/path).read_bytes())==s for path,s in meta["sources"].items()) and len(meta["sources"])==8
        summary.append(dict(id=c["id"],dt=dt,bytes=r["checkpoint_bytes"],step=cut,steps=stop,suffix=stop-cut,force=r["checkpoint_force"],stock=p["stock"],negative=len(r["negative"]),digest=r["restored_digest"],exact=r["all_equal"] and r["final_equal"]))
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]];C["C7"]=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,timing=times),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
