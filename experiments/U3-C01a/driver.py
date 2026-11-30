"""Instrument only; import exact original U3-C01 transition code."""
import argparse, hashlib, importlib.metadata, json, platform, resource, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ORIG=ROOT.parent/"U3-C01"
sys.path.insert(0,str(ORIG))
import run as original
ALLOWED=("local-fixed","signal-off","scarce-repair-first","scarce-growth-first","dry-local","free-reference")
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--case",choices=ALLOWED,required=True);args=ap.parse_args()
    assert importlib.metadata.version("mujoco-core")==original.mj.mj_versionString()=="4.0.1" and original.np.__version__=="2.3.5"
    c=next(c for c in original.cfg["cases"] if c["id"]==args.case)
    hashes={p:hashlib.sha256((ORIG/p).read_bytes()).hexdigest() for p in ("run.py","controller.py","evaluate.py","config.json","requirements.txt","protocol.md")}
    t0=time.perf_counter();cpu0=time.process_time();rows=[]
    for dt in original.cfg["dt"]:
        r=original.run(c,dt,dt==original.cfg["dt"][-1]);rows.append(r)
        print("CASE_PROGRESS="+json.dumps(dict(case=args.case,dt=dt,elapsed_s=time.perf_counter()-t0)),flush=True)
    sm=dict(type="case-summary",case=args.case,block=c["block"],runs=len(rows),steps=sum(r["steps"] for r in rows),elapsed_s=time.perf_counter()-t0,cpu_s=time.process_time()-cpu0,rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,python=platform.python_version(),platform=platform.platform(),mujoco=original.mj.mj_versionString(),numpy=original.np.__version__,sha256=hashes,instrument_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ("driver.py","protocol.md","aggregate.py")})
    lines=[json.dumps(x,separators=(",",":"),sort_keys=True,allow_nan=False) for x in [sm]+rows];raw="\n".join(lines)+"\n"
    print("RESULT_SHA256="+hashlib.sha256(raw.encode()).hexdigest(),flush=True)
    for line in lines:print("RESULT_LINE="+line,flush=True)
    if sm["elapsed_s"]>=45 or sm["rss_mib"]>=512:raise SystemExit(1)
if __name__=="__main__":main()
