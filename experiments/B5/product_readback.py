"""Re-evaluate archived B5 product parity without native imports or new stepping."""
import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
root,stage=map(Path,sys.argv[1:3])
here=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def ck(v,msg):
    if not v:raise AssertionError(msg)
p=root/"bundle.zip"
ck(p.read_bytes()==(root/"repeat.zip").read_bytes(),"deterministic bundle")
with zipfile.ZipFile(p) as z:
    names=z.namelist()
    ck(len(names)==len(set(names)) and all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in names),"safe unique members")
    z.extractall(stage)
subprocess.run([sys.executable,str(here/"build_product.py"),"verify",str(stage)],check=True)
total=0
for name,profile,dt,file in (("dynamic-coarse","community",.001,"example_candidate.json"),("dynamic-fine","community",.0005,"example_candidate.json"),("population","population",.001,"example_population.json")):
    c=load(stage/"reference"/file);c["dt"]=dt;steps=round(.24/dt);cut=round(.08/dt)
    q=dict(profile=profile,config=c,steps=steps,cut=cut,commands={str(round(.06/dt)):{"A":1}} if profile=="community" else {})
    d=root/name;a,b,r=(d/x for x in ("direct","prefix","restore"))
    ck(load(a/"request.json")==dict(q,mode="direct") and load(b/"request.json")==dict(q,mode="prefix"),"requests")
    ck(load(r/"request.json")==dict(q,mode="restore",checkpoint=load(b/"final.json")),"restore request")
    ck((a/"initial.json").read_bytes()==(b/"initial.json").read_bytes(),"initial observations")
    ck((a/"cut.json").read_bytes()==(b/"final.json").read_bytes()==(r/"readback.json").read_bytes(),"exact cut/readback")
    ck((a/"final.json").read_bytes()==(r/"final.json").read_bytes(),"exact final")
    ck((a/"trace.jsonl").read_bytes()==(b/"trace.jsonl").read_bytes()+(r/"trace.jsonl").read_bytes(),"all observations and receipts")
    ck(load(r/"initial.json")==json.loads((b/"trace.jsonl").read_bytes().splitlines()[-1]),"restored observations")
    for x,n in ((a,steps),(b,cut),(r,steps-cut)):
        ck(load(x/"result.json")==dict(steps=n,loader_steps=0,api="bodylab.session/1"),"native counts")
        ck(len((x/"trace.jsonl").read_bytes().splitlines())==n,"trace length")
        total+=n
    neg=load(b/"negatives.json")
    ck(set(neg)==({"owner","profile","positive"} if profile=="population" else {"owner","profile"}),"negative coverage")
    ck(all(isinstance(v,str) and v for v in neg.values()),"negative witnesses")
    p0=load(a/"final.json")["payload"]
    if profile=="community":
        rec=p0["native"]["payload"]["record"]
        ck(rec["topology"]["owners"]["G"]=="A" and len(rec["history"])==1 and p0["ledger"]["A"]["paid"]==1 and p0["ledger"]["B"]["paid"]==0,"candidate growth and actuation")
    else:ck(all(x["x"]==0 and x["d"]==0 for x in p0["stocks"].values()),"independent finite stocks")
    print("B5_PRODUCT_STORED_CASE_PASS="+name,flush=True)
ck(total==1920,"planned steps")
v=dict(pass_all=True,steps=total,bundle_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),profiles=2,restores=3,negatives=7)
ck(load(root/"verdict.json")==v,"stored verdict")
print("B5_PRODUCT_STORED_PASS=true",flush=True)
