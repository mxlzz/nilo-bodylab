"""B5 holdout oracle and CLI composition; never imports runtime."""
import copy,importlib.util,json,math,os,shutil,subprocess,sys,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load_module(name,p):
    sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
o=load_module("b4_oracle",HERE.parent/"B4/evaluate.py")
b=load_module("bundle_builder",HERE/"build_bundle.py")
def run(root,archive,stage):
    archive.mkdir();p=archive/"bundle.zip";b.build(p);b.build(archive/"repeat.zip")
    o.ck(p.read_bytes()==(archive/"repeat.zip").read_bytes(),"deterministic package")
    with zipfile.ZipFile(p) as z:z.extractall(stage)
    b.verify(stage)
    # Negative: a copy with one altered member must not validate.
    bad=root/"tampered";shutil.copytree(stage,bad);f=bad/"reference/example_community.json";f.write_bytes(f.read_bytes()+b" ")
    try:b.verify(bad)
    except ValueError as exc:o.put(archive/"negative.json",dict(path="reference/example_community.json",reason=str(exc)))
    else:raise AssertionError("tamper accepted")
    worker=stage/"experiments/B4/worker.py";worker.parent.mkdir(parents=True);shutil.copyfile(HERE.parent/"B4/worker.py",worker)
    results={}
    for dt,res in ((.001,"coarse"),(.0005,"fine")):
        out=archive/res;out.mkdir()
        q=copy.deepcopy(o.matrix(dt)["scarce"])
        A,B=q["config"]["instances"];A["template"]["nodes"] += [dict(id="U",p=[-.5,.5],role="inert"),dict(id="D",p=[-.5,-.5],role="inert")]
        A["template"]["edges"] += [["C","U"],["C","D"]]
        A["reserve_quanta"]=1;B["reserve_quanta"]=2;q["config"]["donor"]["stock_quanta"]=7;q["config"]["priority"]=["B","A"]
        q["steps"]=round(.24/dt);q["cuts"]=[round(.08/dt)];cut=q["cuts"][0]
        o.run(stage,q,out/"heldout")
        cp=o.load(out/"heldout"/("cut-"+str(cut)+".json"))
        o.run(stage,o.restore_q(q,cut,cp),out/("heldout-restore-"+str(cut)))
        v=o.check_case(dt,"heldout",q,out,root);results[res]=v
        config=out/"cli-config.json";o.put(config,q["config"]);cpath=out/"cli-cut.json";final=out/"cli-final.json"
        cmd=[sys.executable,str(stage/"reference/run_community.py"),"--config",str(config)]
        def cli(args,n,target):
            z=subprocess.run(cmd+args,input=("step\n"*n+"save\nquit\n").encode(),cwd=stage,check=True,capture_output=True,timeout=300)
            target.write_bytes(z.stdout);rows=[json.loads(x) for x in z.stdout.splitlines()]
            o.ck(len(rows)==n+2,"CLI response count")
            return rows
        x=cli(["--checkpoint",str(cpath)],cut,out/"cli-prefix.jsonl")
        o.ck(cpath.read_bytes()==(out/"heldout"/("cut-"+str(cut)+".json")).read_bytes(),"CLI checkpoint at cut")
        y=cli(["--resume",str(cpath),"--cursor",str(cut),"--checkpoint",str(final)],q["steps"]-cut,out/"cli-suffix.jsonl")
        o.ck(final.read_bytes()==(out/"heldout/final.json").read_bytes(),"CLI final checkpoint")
        initial=o.load(out/"heldout/initial.json")["public"]
        trace=[json.loads(z) for z in (out/"heldout/trace.jsonl").read_bytes().splitlines()]
        for row,expected,i in [(x[0],initial,0),(x[-1],trace[cut-1]["public"],cut),(y[0],trace[cut-1]["public"],cut),(y[-1],trace[-1]["public"],q["steps"])]:
            o.ck(row["cursor"]==i and row["public"]==expected and row["receipts"]=={"A":None,"B":None},"CLI observation")
    a,c=results["coarse"],results["fine"]
    for k in ("signature","terminal","growth","actions","counts","mass"):o.ck(o.canon(a[k])==o.canon(c[k]),"refinement "+k)
    for owner,ld in a["ledger"].items():
        for k,x in ld.items():o.ck(math.isclose(x,c["ledger"][owner][k],abs_tol=1e-9,rel_tol=0),"refinement ledger")
    o.ck(a["steps"]==400 and c["steps"]==800,"holdout count")
    o.put(archive/"verdict.json",dict(pass_all=True,steps=1920,results=results,bundle_sha256=b.digest(p.read_bytes())))
    print("B5_BASELINE_PASS=true",flush=True)
if __name__=="__main__":run(*(Path(x).resolve() for x in sys.argv[1:]))
