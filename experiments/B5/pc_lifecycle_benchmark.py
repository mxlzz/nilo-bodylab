"""Actual-PC lifecycle successor driver, no new physical model or oracle."""
import hashlib,json,math,os,platform,subprocess,sys,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SHA="23e7cb50280acd8d0f3492c2ad57d042c91f808f1aecdfa2d3908d3a61a458f5"
def ck(x,msg):
    if not x:raise AssertionError(msg)
def load(p):return json.loads(p.read_bytes())
def put(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def call(*args):subprocess.run([sys.executable,"-B",*map(str,args)],check=True,timeout=300)
def main(out):
    ck(sys.platform=="linux" and platform.machine()=="x86_64" and sys.version_info[:2]==(3,12),"Linux x86_64 CPython3.12 domain")
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    out.mkdir(parents=True,exist_ok=False)
    raw=out/"raw";raw.mkdir()
    import importlib.metadata as md
    env=dict(platform=platform.platform(),wsl="microsoft" in platform.release().lower(),python=sys.version,affinity=sorted(os.sched_getaffinity(0)),cpu=subprocess.check_output(["lscpu"],text=True),head=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip(),deps={x:md.version(x) for x in ("mujoco-core","numpy")})
    put(raw/"environment.json",env)
    ck(env["deps"]=={"mujoco-core":"4.0.1","numpy":"2.3.5"},"dependency versions")
    archives={}
    for name in ("lifecycle-opt-group","lifecycle-opt-fine","dynamic-coarse","scale"):
        dest=out/name
        call(ROOT/"experiments/B1.0/verify_archive.py",HERE/"archive"/name,dest)
        archives[name]=dest
    group,fine,oldD,oldscale=(archives[n] for n in ("lifecycle-opt-group","lifecycle-opt-fine","dynamic-coarse","scale"))
    product=raw/"product";product.mkdir()
    bundle=product/"bundle.zip"
    call(HERE/"build_lifecycle_product.py","build",bundle)
    ck(hashlib.sha256(bundle.read_bytes()).hexdigest()==SHA,"package identity")
    stages=[out/"scale-stage",out/"product-stage"]
    for stage in stages:
        with zipfile.ZipFile(bundle) as z:z.extractall(stage)
        call(HERE/"build_lifecycle_product.py","verify",stage)
    src=(HERE/"lifecycle_worker.py").read_text()
    old="from lifecycle_population import LifecyclePopulation,legacy"
    new="from lifecycle_optimized import OptimizedLifecyclePopulation as LifecyclePopulation\nfrom lifecycle_population import legacy"
    ck(src.count(old)==1,"frozen worker substitution")
    worker=stages[0]/"experiments/B5/lifecycle_worker.py"
    worker.parent.mkdir(parents=True,exist_ok=True)
    worker.write_text(src.replace(old,new))
    scale=raw/"scale";scale.mkdir()
    call(HERE/"lifecycle_evaluate.py","scale-run",".001",stages[0],scale,oldscale)
    call(HERE/"lifecycle_evaluate.py","scale-verify",".001",scale,oldD,oldscale)
    v=load(scale/"verdict.json")
    q=load(scale/"active-scale/request.json")
    ck(q==load(group/"scale/active-scale/request.json"),"frozen scale request")
    ck(v["correctness_pass"] is True and v["steps"]==4500 and v["restores"]==1 and len(v["cases"]["active-scale"]["growth"])==32 and len(v["cases"]["active-scale"]["actions"])==16,"scale acceptance")
    ck(all(math.isfinite(x) and x>0 for x in v["plain_s"]+v["build_s"]),"timings")
    call(HERE/"lifecycle_product_evaluate.py",stages[1],group,fine,product)
    pv=load(product/"verdict.json")
    ck(pv["pass_all"] is True and pv["steps"]==3200 and pv["restores"]==3 and pv["negatives"]==24 and pv["bundle_sha256"]==SHA,"product acceptance")
    result=dict(correctness_pass=True,performance_pass=v["performance_pass"],steps=7700,median_s=v["median_s"],realtime=1/v["median_s"],plain_s=v["plain_s"],build_s=v["build_s"],scale_steps=4500,product=pv)
    put(raw/"verdict.json",result)
    print("B5_PC_LIFECYCLE_VERDICT="+json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
