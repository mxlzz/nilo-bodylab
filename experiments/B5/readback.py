"""Independent archive re-evaluation of B5 baseline, no native imports or simulation."""
import copy,importlib.util,json,math,sys,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load_module(name,p):
    sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
o=load_module("b4_oracle",HERE.parent/"B4/evaluate.py")
b=load_module("bundle_builder",HERE/"build_bundle.py")
root=Path(sys.argv[1]);stage=Path(sys.argv[2])
p=root/"bundle.zip"
o.ck(p.read_bytes()==(root/"repeat.zip").read_bytes(),"bundle repeat")
with zipfile.ZipFile(p) as z:
    o.ck(len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(b.FILES)|{"MANIFEST.json"},"bundle members")
    z.extractall(stage)
b.verify(stage)
n=o.load(root/"negative.json");o.ck(n==dict(path="reference/example_community.json",reason="bundle content reference/example_community.json"),"negative witness")
results={}
for dt,res in ((.001,"coarse"),(.0005,"fine")):
    out=root/res;q=copy.deepcopy(o.matrix(dt)["scarce"])
    A,B=q["config"]["instances"];A["template"]["nodes"] += [dict(id="U",p=[-.5,.5],role="inert"),dict(id="D",p=[-.5,-.5],role="inert")]
    A["template"]["edges"] += [["C","U"],["C","D"]];A["reserve_quanta"]=1;B["reserve_quanta"]=2;q["config"]["donor"]["stock_quanta"]=7;q["config"]["priority"]=["B","A"]
    q["steps"]=round(.24/dt);q["cuts"]=[round(.08/dt)];cut=q["cuts"][0]
    results[res]=o.check_case(dt,"heldout",q,out,root)
    o.ck(o.load(out/"cli-config.json")==q["config"],"CLI config")
    o.ck((out/"cli-cut.json").read_bytes()==(out/"heldout"/("cut-"+str(cut)+".json")).read_bytes(),"CLI cut")
    o.ck((out/"cli-final.json").read_bytes()==(out/"heldout/final.json").read_bytes(),"CLI final")
    x=[json.loads(z) for z in (out/"cli-prefix.jsonl").read_bytes().splitlines()]
    y=[json.loads(z) for z in (out/"cli-suffix.jsonl").read_bytes().splitlines()]
    trace=[json.loads(z) for z in (out/"heldout/trace.jsonl").read_bytes().splitlines()]
    initial=o.load(out/"heldout/initial.json")["public"]
    o.ck(len(x)==cut+2 and len(y)==q["steps"]-cut+2,"CLI length")
    for i,row in enumerate(x):
        k=min(i,cut);expected=initial if k==0 else trace[k-1]["public"]
        o.ck(row==dict(cursor=k,public=expected,receipts={"A":None,"B":None}),"CLI prefix")
    for i,row in enumerate(y):
        k=min(cut+i,q["steps"])
        o.ck(row==dict(cursor=k,public=trace[k-1]["public"],receipts={"A":None,"B":None}),"CLI suffix")
a,c=results["coarse"],results["fine"]
for k in ("signature","terminal","growth","actions","counts","mass"):o.ck(o.canon(a[k])==o.canon(c[k]),"refinement "+k)
for owner,ld in a["ledger"].items():
    for k,x in ld.items():o.ck(math.isclose(x,c["ledger"][owner][k],abs_tol=1e-9,rel_tol=0),"refinement ledger")
o.ck(a["steps"]==400 and c["steps"]==800,"holdout count")
o.ck(o.load(root/"verdict.json")==dict(pass_all=True,steps=1920,results=results,bundle_sha256=b.digest(p.read_bytes())),"stored verdict")
print("B5_BASELINE_STORED_PASS=true",flush=True)
