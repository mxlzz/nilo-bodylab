"""Offline aggregate verification of the recorded PC lifecycle benchmark."""
import json,math,statistics,sys
from pathlib import Path
SHA="23e7cb50280acd8d0f3492c2ad57d042c91f808f1aecdfa2d3908d3a61a458f5"
def load(p):return json.loads(p.read_bytes())
def ck(x,msg):
    if not x:raise AssertionError(msg)
def main(root,expected_head):
    e=load(root/"environment.json")
    ck(e["head"]==expected_head and e["deps"]=={"mujoco-core":"4.0.1","numpy":"2.3.5"} and len(e["affinity"])==1 and e["python"].startswith("3.12.") and "Linux" in e["platform"] and "x86_64" in e["platform"],"environment")
    ck((root/"exit_status.txt").read_text().strip()=="0","exit")
    t,r=map(float,(root/"resource.time").read_text().split())
    ck(0<t<=600 and 0<r<=262144,"resource cap")
    v=load(root/"scale/verdict.json");p=load(root/"product/verdict.json")
    ck(v["correctness_pass"] is True and v["steps"]==4500 and v["restores"]==1 and len(v["cases"]["active-scale"]["growth"])==32 and len(v["cases"]["active-scale"]["actions"])==16,"scale")
    ck(all(math.isfinite(x) and x>0 for x in v["plain_s"]+v["build_s"]) and statistics.median(v["plain_s"])==v["median_s"] and v["performance_pass"]==(v["median_s"]<=1),"timing")
    ck(p["pass_all"] is True and p["steps"]==3200 and p["restores"]==3 and p["negatives"]==24 and p["bundle_sha256"]==SHA,"product")
    result=dict(correctness_pass=True,performance_pass=v["performance_pass"],steps=7700,median_s=v["median_s"],realtime=1/v["median_s"],plain_s=v["plain_s"],build_s=v["build_s"],scale_steps=4500,product=p)
    ck(result==load(root/"verdict.json"),"aggregate exact")
    print("B5_PC_LIFECYCLE_STORED_VERDICT="+json.dumps(result,sort_keys=True),flush=True)
    print("B5_PC_LIFECYCLE_STORED_PASS=true",flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),sys.argv[2])
