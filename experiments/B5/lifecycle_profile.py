"""Diagnostic only: frozen lifecycle worker, no expected results injected."""
import json, os, pathlib, platform, pstats, statistics, subprocess, sys
P=pathlib.Path
stage, archived, out=map(P,sys.argv[1:])
out.mkdir(parents=True,exist_ok=False)
q=(archived/"plain-0"/"request.json").read_bytes()
assert json.loads(q)["mode"]=="plain" and json.loads(q)["steps"]==1000
worker=stage/"experiments/B5/lifecycle_worker.py"
rows=[]
for i in range(4):
    dest=out/("plain-"+str(i) if i<3 else "profiled")
    cmd=[sys.executable]+(["-m","cProfile","-o",str(out/"profile.pstats")] if i==3 else [])+[str(worker),str(dest)]
    subprocess.run(cmd,input=q,cwd=stage,check=True,timeout=120)
    z=json.loads((dest/"result.json").read_bytes())
    assert z["steps"]==1000 and z["loader_steps"]==0 and z["rebuilds"]==33 and len(z["affinity"])==1
    assert (dest/"trace.jsonl").stat().st_size==0
    for name in ("initial.json","final.json"):
        assert (dest/name).read_bytes()==(out/"plain-0"/name).read_bytes()
    rows.append(z)
stats=pstats.Stats(str(out/"profile.pstats"))
entries=[dict(file=str(k[0]),line=k[1],function=k[2],primitive_calls=v[0],calls=v[1],self_s=v[2],cumulative_s=v[3],callers=[dict(file=str(c[0]),line=c[1],function=c[2],metrics=m) for c,m in sorted(v[4].items())]) for k,v in stats.stats.items()]
assert entries and any(x["function"]=="advance" and x["calls"]==1000 for x in entries)
top_c=sorted(entries,key=lambda x:x["cumulative_s"],reverse=True)[:30]
top_s=sorted(entries,key=lambda x:x["self_s"],reverse=True)[:30]
summary=dict(diagnostic_pass=True,steps=4000,plain_s=[r["loop_s"] for r in rows[:3]],median_s=statistics.median(r["loop_s"] for r in rows[:3]),profiled_s=rows[3]["loop_s"],exact_same_host=True,archive_final_exact=(out/"plain-0"/"final.json").read_bytes()==(archived/"plain-0"/"final.json").read_bytes(),python=platform.python_version(),platform=platform.platform(),affinity=sorted(os.sched_getaffinity(0)),profile_total_s=stats.total_tt)
(out/"profile_functions.json").write_text(json.dumps(entries,sort_keys=True))
(out/"summary.json").write_text(json.dumps(summary,sort_keys=True))
print("B5_E_PROFILE_SUMMARY="+json.dumps(summary,sort_keys=True),flush=True)
for label, data in (("CUMULATIVE",top_c),("SELF",top_s)):
    print("B5_E_PROFILE_"+label+"="+json.dumps([{k:v for k,v in x.items() if k!="callers"} for x in data],sort_keys=True),flush=True)
