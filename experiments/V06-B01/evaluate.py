import json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def near(a,b,t=1e-8):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()];cfg=json.loads((HERE/"config.json").read_text())
    assert [(r["id"],r["dt"]) for r in rows[1:]]==[(c["id"],dt) for c in cfg for dt in (.001,.0005)]
    C={f"C{i}":True for i in range(1,8)};C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    old={x["id"]:x["summary"] for x in [json.loads(z) for z in (ROOT/"V06-A01"/"raw.jsonl").read_text().splitlines()][1:]}
    fine=next(x for x in json.loads((ROOT/"V03-A01"/"verdict.json").read_text())["summary"] if x["id"]=="compound" and x["dt"]==.0005)
    result={};summary=[]
    for r in rows[1:]:
        n=r["N"]//2;dt=r["dt"];variant=r["variant"];o=r["options"]
        C["C2"] &= len(r["rows"])==n and len(r["onset"])==n and all(x is not None for x in r["onset"]) and r["peak"]>1 and r["maxpen"]<=.03 and r["cross"]==0 and all(r[k]<=1e-8 for k in ("maxP","maxL","maximp","rigid")) and near(r["time"],.6) and near(r["P"],r["P0"]) and near(r["L"],r["L0"]) and .025*n-1e-8<=r["K"]<=r["K0"]+1e-8 and r["end_force"]<=.05 and all(x["mass"]==[2.,3.] and near(x["w"],[0,0]) for x in r["rows"])
        C["C2"] &= near(r["K"],sum(x["K"] for x in r["rows"]))
        if variant=="baseline":
            if dt==.001:
                a=old[f"impact-{r['N']}"];C["C1"] &= near(r["K"],a["K"]) and near(r["maxpen"],a["maxpen"]) and all(near(x["v"],[q["V"][0] for q in y]) for x,y in zip(r["rows"],a["endrows"]))
            elif r["N"]==2:C["C1"] &= near(r["rows"][0]["v"],fine["velocity"]) and near(r["K"],.625-fine["loss"]) and near(r["maxpen"],fine["penetration"])
        C["C5"] &= o["margin"]==(1e-8 if variant=="margin" else 0.) and len(r["trace"])>=6 and all(set(x)=={"step","t","gap","v","force","contacts","pair_dist"} for x in r["trace"])
        result[variant,r["N"],dt]=r
        summary.append(dict(variant=variant,N=r["N"],dt=dt,onset=r["onset"],velocity=r["rows"][0]["v"],K_per_pair=r["K"]/n,penetration=r["maxpen"],options=o))
    contrasts=[]
    for dt in (.001,.0005):
        a,b=[result["baseline",N,dt] for N in (2,16)];sa=a["onset"][0]["step"];sb=b["onset"][0]["step"];first=min(sa,sb)
        ta=next(x for x in a["trace"] if x["step"]==first);tb=next(x for x in b["trace"] if x["step"]==first)
        C["C3"] &= abs(sa-sb)==1 and near(first*dt,.2) and near(ta["gap"]["geometric"],tb["gap"]["geometric"]) and near(ta["v"],tb["v"]) and not near(ta["force"],tb["force"])
        for variant in ("offset","margin"):
            a,b=[result[variant,N,dt] for N in (2,16)]
            onset=a["onset"][0]["step"];same=all(x["step"]==onset for x in a["onset"]+b["onset"]);err=max(abs(x-y) for row in b["rows"] for x,y in zip(row["v"],a["rows"][0]["v"]))
            C["C4"] &= same and err<=1e-8 and near(a["K"],b["K"]/8)
            contrasts.append(dict(dt=dt,variant=variant,onset_equal=same,velocity_error=err))
        a,b=[result["island-off",N,dt] for N in (2,16)]
        C["C5"] &= a["options"]["island_supported"]==b["options"]["island_supported"] and (not a["options"]["island_supported"] or (a["options"]["disableflags"]!=result["baseline",2,dt]["options"]["disableflags"] and b["options"]["disableflags"]!=result["baseline",16,dt]["options"]["disableflags"]))
        contrasts.append(dict(dt=dt,variant="island-off",supported=a["options"]["island_supported"],onset_equal=a["onset"][0]["step"]==b["onset"][0]["step"],velocity_error=max(abs(x-y) for row in b["rows"] for x,y in zip(row["v"],a["rows"][0]["v"]))))
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]];C["C7"]=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,contrasts=contrasts,timing=times),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
