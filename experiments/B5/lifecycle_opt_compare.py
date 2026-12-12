"""Same-host baseline and semantic comparison for frozen B5-E workload."""
import hashlib,json,os,statistics,subprocess,sys
from pathlib import Path
def load(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def ck(x,msg):
    if not x:raise AssertionError(msg)
def normalized(p,candidate):
    x=load(p);z=x["payload"]
    ck(x["sha256"]==hashlib.sha256(canon(z)).hexdigest(),"checkpoint digest")
    if candidate:
        fingerprint=z["sources"].pop("lifecycle_optimized.py")
        ck(len(fingerprint)==64 and all(c in "0123456789abcdef" for c in fingerprint),"source fingerprint")
    else:ck("lifecycle_optimized.py" not in z["sources"],"baseline source")
    return canon(z)
mode=sys.argv[1]
if mode=="baseline":
    stage,archive,out=map(Path,sys.argv[2:]);out.mkdir()
    q=(archive/"plain-0/request.json").read_bytes()
    for i in range(3):
        dest=out/("plain-"+str(i))
        subprocess.run([sys.executable,str(stage/"experiments/B5/lifecycle_worker.py"),str(dest)],input=q,cwd=stage,check=True,timeout=120)
        r=load(dest/"result.json")
        ck(r["steps"]==1000 and r["loader_steps"]==0 and r["rebuilds"]==33 and len(r["affinity"])==1,"baseline counts")
        for n in ("initial.json","final.json"):ck((dest/n).read_bytes()==(out/"plain-0"/n).read_bytes(),"baseline exact")
elif mode=="coarse":
    old,new=map(Path,sys.argv[2:]);a,b=load(old/"verdict.json"),load(new/"verdict.json")
    ck(a["pass_all"] is b["pass_all"] is True and b["steps"]==6170 and b["restores"]==13 and b["negatives"]==27,"coarse acceptance")
    ck(set(a["cases"])==set(b["cases"]),"case ids")
    for k in a["cases"]:
        for field in ("terminal","topology","growth","actions","counts","ledger","mass","signature","trap_rounds","reachability"):
            ck(canon(a["cases"][k][field])==canon(b["cases"][k][field]),k+" "+field)
    print("B5_E_OPT_COARSE_EQUIVALENCE_PASS=true")
elif mode=="scale":
    baseline,candidate=map(Path,sys.argv[2:]);v=load(candidate/"verdict.json");bt=[]
    ck(v["correctness_pass"] is True and v["steps"]==4500,"candidate correctness")
    for i in range(3):
        a=baseline/("plain-"+str(i));b=candidate/("plain-"+str(i))
        ck(load(a/"request.json")==load(b/"request.json"),"paired request")
        for n in ("initial.json","final.json"):
            ck(normalized(a/n,False)==normalized(b/n,True),"exact paired state "+n)
        bt.append(load(a/"result.json")["loop_s"])
    bm=statistics.median(bt);cm=v["median_s"]
    result=dict(correctness_pass=True,baseline_s=bt,baseline_median_s=bm,candidate_s=v["plain_s"],candidate_median_s=cm,speedup=bm/cm,performance_pass=cm<=1 and cm<=.9*bm)
    (candidate/"paired-verdict.json").write_text(json.dumps(result,sort_keys=True))
    print("B5_E_OPT_PAIRED="+json.dumps(result,sort_keys=True),flush=True)
else:raise ValueError(mode)
