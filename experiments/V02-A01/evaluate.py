import ast,hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"V01-A01a"
spec=importlib.util.spec_from_file_location("v01_evaluator",SRC/"evaluate.py")
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
def main():
    configs=[ref.cfg(c) for c in json.loads(Path(__file__).with_name("config.json").read_text())]
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C,summary,raw=ref.evaluate(rows,configs)
    previous=json.loads((SRC/"verdict.json").read_text());assert previous["pass_all"]
    prior={x["dt"]:x for x in previous["summary"] if x["id"]=="multiport"}
    for dt in (.001,.0005):
        z=summary["zigzag",dt];f=summary["fork",dt];m=summary["mirrored",dt];b=summary["zigzag-blocked",dt];r=summary["fork-remote",dt]
        C["C4"] &= [z["counts"][k] for k in ("intake","transfer","convert","basal","missed")]==[4,10,3,5,2] and z["pre"]["E"]==4 and z["mass"]==4 and ref.near(z["I"],.85)
        trace=raw["zigzag",dt]["rounds"]
        C["C4"] &= [i+1 for i,x in enumerate(trace) if any(ok for _,ok in x["events"]["intake"])]==[1,2,4,6] and [len(x["events"]["accepted"]) for x in trace]==[1,1,2,1,2,1,2] and [i+1 for i,x in enumerate(trace) if any(ok for _,ok in x["events"]["converts"])]==[3,5,7]
        C["C4"] &= [f["counts"][k] for k in ("intake","transfer","convert","basal","missed","repair")]==[4,4,4,6,0,4] and f["by_converter"]=={"north":4,"west":0} and f["pre"]["E"]==2
        n=f["pre"]["nodes"]
        C["C4"] &= n["source"]["integrity"]==n["north"]["integrity"]==0 and n["source"]["precursor"]==n["north"]["precursor"]==0 and n["west"]["integrity"]==n["west"]["precursor"]==2
        for rr in raw["fork",dt]["rounds"]:
            ev=rr["events"]
            if ev["accepted"]:C["C4"] &= ev["proposals"]==[["source","north"],["source","west"]] and ev["accepted"]==[["source","north"]]
        o=prior[dt];mp={"A":"a","B":"h","C":"z","D":"k"}
        C["C4"] &= m["counts"]==o["counts"] and m["by_port"]=={mp[a]:v for a,v in o["by_port"].items()} and m["by_converter"]=={mp[a]:v for a,v in o["by_converter"].items()} and m["touch"]=={mp[a]:v for a,v in o["touch"].items()} and ref.near(m["I"],o["I"]) and m["mass"]==o["mass"] and ref.near(m["displacement"],[o["displacement"][0],-o["displacement"][1]])
        for field in ("pre","final"):
            a=o[field];p={k:v for k,v in a.items() if k!="nodes"}|{"nodes":{mp[k]:v for k,v in a["nodes"].items()}};C["C4"] &= p==m[field]
        C["C4"] &= [b["counts"][k] for k in ("intake","transfer","convert","basal","missed")]==[2,1,0,0,7] and b["pre"]["E"]==0 and b["F"]==0
        C["C4"] &= [r["counts"][k] for k in ("intake","transfer","convert","basal","missed","repair")]==[0,0,0,0,6,0] and r["pre"]["E"]==0 and r["F"]==0
    expected={"run.py":"38041e0b4e80c2511fcdf95020b6369eff9486e2606cd02760a6d2e2434ad575","controller.py":"a6305d98d4cd3db28779bedbabdbd548dcd2d04a03e41db8048a4eefcdf780aa","evaluate.py":"82a34e6ba60b3395e6071103cdfb353c8502fbf51d6e2ea5d5d474ac9e26951d"}
    C["C5"] &= all(hashlib.sha256((SRC/p).read_bytes()).hexdigest()==sha for p,sha in expected.items())
    source=ast.parse((SRC/"run.py").read_text());ids={c["id"] for c in configs}
    C["C5"] &= not any(isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value in ids for n in ast.walk(source))
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]];C["C7"]=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(summary.values()),timing=times,unchanged_runtime_hashes=expected),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
