import json,math,sys,statistics,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def near(a,b,t=1e-8):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def main():
    a=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()];b=[json.loads(x) for x in Path(sys.argv[2]).read_text().splitlines()];cfg=json.loads((HERE/"config.json").read_text());C={f"C{i}":True for i in range(1,8)}
    meta=a[0]["meta"];C["C4"]=bool(meta["cpu"] and meta["ram"] and len(meta["affinity"])==1 and meta["machine"]=="x86_64")
    C["C5"]=meta["core"]=="4.0.1" and meta["numpy"]=="2.3.5" and all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in meta["sources"].items())
    C["C7"]=len(a)==len(b)==11 and [x["id"] for x in a[1:]]==[x["id"] for x in b[1:]]==[x["id"] for x in cfg] and a[0]==b[0]
    oldref=next(x for x in json.loads((ROOT/"V03-A01"/"verdict.json").read_text())["summary"] if x["id"]=="compound" and x["dt"]==.001)
    diagnostic=json.loads((ROOT/"V06-B01"/"verdict.json").read_text());assert diagnostic["pass_all"]
    mr=next(x for x in diagnostic["summary"] if x["variant"]=="margin" and x["N"]==2 and x["dt"]==.001)
    ref=dict(velocity=mr["velocity"],loss=.625-mr["K_per_pair"])
    C["C2"] &= near(ref["velocity"],oldref["velocity"],1e-6)
    original={x["id"]:x["signature"] for x in json.loads((ROOT/"V06-A01"/"verdict.json").read_text())["summary"]}
    oldrun=(ROOT/"V06-A01"/"run.py").read_text()
    C["C5"] &= (HERE/"run.py").read_text()==oldrun.replace("if not resource:m.geom_condim[:]=1;","if not resource:m.geom_margin[:]=1e-8;m.geom_condim[:]=1;") and (HERE/"config.json").read_bytes()==(ROOT/"V06-A01"/"config.json").read_bytes()
    out=[];sig={}
    for c,r,q in zip(cfg,a[1:],b[1:]):
        resource=c["kind"]=="resource";N=c["N"];n=N//2;d=r["summary"]
        C["C3"] &= r["all_equal"] and q["all_equal"] and r["summary"]==q["summary"] and r["signatures"]==q["signatures"]==[d["sig"]]*3
        C["C7"] &= r["config"]==q["config"]==c and d["bad"]==0
        C["C1"] &= d["organisms"]==N and d["donors"]==(n if resource else 0) and d["bodies"]==(3*n if resource else 2*n) and d["geoms"]==d["owner_count"]==5*n and d["steps"]==(1000 if resource else 600) and d["rounds"]==(50 if resource else 6) and near(d["t"],1 if resource else .6) and d["cross"]==0 and near(d["P"],d["P0"]) and near(d["L"],d["L0"]) and d["err_rigid"]<=1e-8 and d["err_axis"]<=1e-8 and len(d["endrows"])==n
        if resource:
            C["C3"] &= d["sig"]==original[c["id"]]
            C["C1"] &= near(d["P"],[.5*n,0]) and near(d["K"],.025*n) and d["err_pos"]<=1e-8 and d["gaperr"]<=1e-8 and d["maxpen"]<=1e-8 and d["accepted"]==d["obs_count"]==50*N
            for k,row in enumerate(d["endrows"]):
                C["C1"] &= len(row)==3 and [z["id"] for z in row]==[f"K{k:03d}A",f"K{k:03d}B",f"K{k:03d}D"]
                for z,m,I,E,Q in zip(row,[2,2,1],[.175,.175,.025],[100,100,None],[150,150,None]):
                    C["C1"] &= near(z["M"],m) and near(z["I"],I) and near(z["V"],[.1,0]) and z["E"]==E and z["Q"]==Q
                C["C1"] &= row[0]["stock"] is row[1]["stock"] is None and row[2]["stock"]=={"x":0,"z":100,"d":0}
        else:
            C["C2"] &= near(d["P"],[-.5*n,0]) and near(d["K"],(.625-ref["loss"])*n) and d["maxcontact"]>=n and d["maxpen"]<=.03 and d["end_force"]<=.05 and d["obs_count"]==6*N
            for k,row in enumerate(d["endrows"]):
                C["C2"] &= len(row)==2 and [z["id"] for z in row]==[f"K{k:03d}A",f"K{k:03d}B"]
                for j,z in enumerate(row):
                    C["C2"] &= near(z["M"],[2,3][j]) and near(z["I"],[.175,.575][j]) and near(z["V"],[ref["velocity"][j],0]) and z["E"]==[0,3][j] and z["Q"]==[5,6][j]
        for rec in (r,q):
            C["C4"] &= len(rec["timings"])==3 and all(all(math.isfinite(x) and x>=0 for x in t.values()) and t["build_s"]>0 and t["loop_s"]>0 and t["physical_s"]+t["physio_s"]+t["instrument_s"]<=t["loop_s"]+1e-6 for t in rec["timings"])
        times=[t["loop_s"] for t in r["timings"]];med=statistics.median(times);sig[c["id"]]=d["sig"]
        out.append(dict(id=c["id"],kind=c["kind"],N=N,instrumented=c["instrumented"],median_s=med,min_s=min(times),max_s=max(times),realtime=(1 if resource else .6)/med,build_s=statistics.median(t["build_s"] for t in r["timings"]),physical_s=statistics.median(t["physical_s"] for t in r["timings"]),physio_s=statistics.median(t["physio_s"] for t in r["timings"]),instrument_s=statistics.median(t["instrument_s"] for t in r["timings"]),maxcontact=d["maxcontact"],signature=d["sig"]))
    for kind in ("resource","impact"):C["C3"] &= sig[kind+"-16"]==sig[kind+"-16-instrumented"]
    costs=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C5"] &= len(costs)==2 and all(t<=30 and rss<=262144 for t,rss in costs)
    C["C6"]=next(x["median_s"] for x in out if x["id"]=="resource-64")<=1 and all(rss<=262144 for t,rss in costs)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),correctness_pass=all(v for k,v in C.items() if k!="C6"),summary=out,hardware=meta,timing=costs),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
