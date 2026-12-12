"""Re-evaluate the archived hosted PC baseline without native imports or stepping."""
import hashlib,json,statistics,subprocess,sys
from pathlib import Path
import scale_evaluate as o
root,base,stage=map(Path,sys.argv[1:]);here=Path(__file__).resolve().parent
def ck(x,msg):
    if not x:raise AssertionError(msg)
q=o.matrix(base)["scale-64"];scale=root/"scale";d=scale/"sample";summary=o.verify_case(q,d,base,"scale-64")
times=[];builds=[]
for j in range(3):
    p=scale/("plain-"+str(j));r=o.load(p/"result.json")
    ck(o.load(p/"request.json")==dict(q,mode="plain") and r["steps"]==1000 and r["loader_steps"]==0 and len(r["hardware"]["affinity"])==1,"plain identity")
    ck((p/"final.json").read_bytes()==(d/"final.json").read_bytes() and (p/"initial.json").read_bytes()==(d/"initial.json").read_bytes() and (p/"rounds.jsonl").stat().st_size==0,"plain/sample parity")
    times.append(r["loop_s"]);builds.append(r["build_s"])
p=scale/"restore";cp=d/"cut-500.json";r=o.load(p/"result.json")
ck(o.load(p/"request.json")==o.restoreq(q,500,o.load(cp)) and r["steps"]==500 and r["loader_steps"]==0,"restore identity")
ck((p/"readback.json").read_bytes()==cp.read_bytes() and (p/"initial.json").read_bytes()==cp.read_bytes() and (p/"final.json").read_bytes()==(d/"final.json").read_bytes(),"restore bytes")
ck((p/"rounds.jsonl").read_bytes()==b"".join((d/"rounds.jsonl").read_bytes().splitlines(keepends=True)[25:]),"restore suffix")
subprocess.run([sys.executable,str(here/"product_readback.py"),str(root/"product"),str(stage)],check=True,timeout=60)
product=o.load(root/"product/verdict.json");med=statistics.median(times)
v=dict(correctness_pass=True,performance_pass=med<=1.,steps=6420,scale=summary,plain_s=times,build_s=builds,median_s=med,realtime=1/med,product=product)
ck(v==o.load(root/"verdict.json"),"stored PC verdict")
ck(hashlib.sha256((root/"bundle.zip").read_bytes()).hexdigest()==product["bundle_sha256"],"PC source identity")
t,rss=map(float,(root/"resource.time").read_text().split());ck(t<=600 and rss<=262144 and (root/"exit_status.txt").read_text().strip()=="0","resource cap")
print("B5_PC_HOSTED_STORED_PASS=true",flush=True)
