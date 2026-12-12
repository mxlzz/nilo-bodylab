"""Actual-PC baseline driver; reuses frozen B5 oracle and product evaluator."""
import hashlib,json,os,platform,shutil,statistics,subprocess,sys,zipfile
from pathlib import Path
import scale_evaluate as o
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SHA="c5faaf75b2c73703397aac1d69cbe86888ca6222f6a6d399fd5763acc5348f8d"
def ck(x,msg):
    if not x:raise AssertionError(msg)
def call(*args):subprocess.run([sys.executable,*map(str,args)],check=True,timeout=300)
def main(out):
    ck(sys.platform=="linux" and platform.machine()=="x86_64" and sys.version_info[:2]==(3,12),"declared Linux x86_64 CPython3.12 domain")
    cpus=os.sched_getaffinity(0);os.sched_setaffinity(0,{min(cpus)})
    out.mkdir(exist_ok=False,parents=True)
    raw=out/"raw";raw.mkdir()
    def cmd(*a):return subprocess.check_output(a,text=True).strip()
    import importlib.metadata as md
    env=dict(platform=platform.platform(),python=sys.version,affinity=sorted(os.sched_getaffinity(0)),cpu=cmd("lscpu"),head=cmd("git","-C",str(ROOT),"rev-parse","HEAD"),deps={x:md.version(x) for x in ("mujoco-core","numpy")})
    o.put(raw/"environment.json",env)
    ck(env["deps"]=={"mujoco-core":"4.0.1","numpy":"2.3.5"},"dependency versions")
    base=out/"base";call(ROOT/"experiments/B1.0/verify_archive.py",HERE/"archive/baseline",base)
    package=raw/"bundle.zip";call(HERE/"build_product.py","build",package)
    ck(hashlib.sha256(package.read_bytes()).hexdigest()==SHA,"frozen product identity")
    stage=out/"stage"
    with zipfile.ZipFile(package) as z:z.extractall(stage)
    call(HERE/"build_product.py","verify",stage)
    worker=stage/"experiments/B5/scale_worker.py";worker.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(HERE/"scale_worker.py",worker)
    q=o.matrix(base)["scale-64"];scale=raw/"scale";scale.mkdir();d=scale/"sample"
    o.call(stage,q,d);summary=o.verify_case(q,d,base,"scale-64")
    times=[];builds=[]
    for j in range(3):
        p=scale/("plain-"+str(j));o.call(stage,dict(q,mode="plain"),p);r=o.load(p/"result.json")
        ck(o.load(p/"request.json")==dict(q,mode="plain") and r["steps"]==1000 and r["loader_steps"]==0 and len(r["hardware"]["affinity"])==1,"plain counts/affinity")
        ck((p/"final.json").read_bytes()==(d/"final.json").read_bytes() and (p/"initial.json").read_bytes()==(d/"initial.json").read_bytes() and (p/"rounds.jsonl").stat().st_size==0,"plain/sample parity")
        ck(all(o.math.isfinite(r[k]) and r[k]>0 for k in ("build_s","loop_s")),"timings")
        times.append(r["loop_s"]);builds.append(r["build_s"])
    k=500;cp=d/"cut-500.json";p=scale/"restore";rq=o.restoreq(q,k,o.load(cp));o.call(stage,rq,p);r=o.load(p/"result.json")
    ck(o.load(p/"request.json")==rq and r["loader_steps"]==0 and r["steps"]==500,"restore request/count")
    ck((p/"readback.json").read_bytes()==cp.read_bytes() and (p/"initial.json").read_bytes()==cp.read_bytes() and (p/"final.json").read_bytes()==(d/"final.json").read_bytes(),"exact restore")
    ck(b"".join((d/"rounds.jsonl").read_bytes().splitlines(keepends=True)[25:])==(p/"rounds.jsonl").read_bytes(),"exact suffix")
    call(HERE/"product_evaluate.py",out/"product-stage",raw/"product")
    product=o.load(raw/"product/verdict.json")
    ck(product==dict(pass_all=True,steps=1920,bundle_sha256=SHA,profiles=2,restores=3,negatives=7),"product verdict")
    med=statistics.median(times)
    result=dict(correctness_pass=True,performance_pass=med<=1.,steps=6420,scale=summary,plain_s=times,build_s=builds,median_s=med,realtime=1/med,product=product)
    o.put(raw/"verdict.json",result);print("B5_PC_BASELINE_VERDICT="+json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
