import json,math,sys,copy,hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location("ref",ROOT/"V01-A01a"/"evaluate.py");ref=importlib.util.module_from_spec(sp);sp.loader.exec_module(ref)
def near(a,b,t=1e-8):return ref.near(a,b,t)
def valid(states,stock,x):
    if set(stock)!={"x","z","d"} or any(type(v)!=int or v<0 for v in stock.values()) or stock["x"]+stock["z"]!=x or stock["d"]!=stock["x"]:return False
    fuel=E=Q=0
    for a,s in states.items():
        if set(s)!={"nodes","E","Q"} or set(s["nodes"])!={a+"_P",a+"_C"} or any(type(s[k])!=int or s[k]<0 for k in ("E","Q")):return False
        E+=s["E"];Q+=s["Q"]
        for n in s["nodes"].values():
            if any(type(v)!=int or v<0 for v in n.values()) or n["fuel"]>1 or n["integrity"]>2 or n["integrity"]+n["precursor"]+n["waste"]!=4:return False
            fuel+=n["fuel"]
    return 4*(fuel+stock["x"])+stock["d"]+E+Q==5*x
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()];configs=json.loads(Path(__file__).with_name("config.json").read_text())
    C={f"C{i}":True for i in range(1,8)};C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    assert [(r["id"],r["dt"]) for r in rows[1:]]==[(c["id"],dt) for c in configs for dt in (.001,.0005)]
    summary={};raw={}
    for r in rows[1:]:
        id=r["id"];dt=r["dt"];c=next(x for x in configs if x["id"]==id);x=c["x"];shift=.2 if c.get("remote") else 0
        positions={"A_C":[-1,0],"A_P":[-.5,0],"B_C":[1+shift,0],"B_P":[.5+shift,0],"donor":[0,0]};owners={k:k[0] if k!="donor" else "environment" for k in positions}
        priority=sorted(("A","B"),reverse=c.get("reverse",False))
        stock=dict(x=x,z=0,d=x);states={a:dict(nodes={a+"_"+k:dict(fuel=0,integrity=2,precursor=2,waste=0) for k in ("C","P")},E=0,Q=0) for a in ("A","B")}
        C["C1"] &= r["owners"]==owners and r["priority"]==priority and len(r["rounds"])==6 and all(r[k]<=1e-8 for k in ("maxerr","maxP","maxL","maxpen"))
        C["C2"] &= r["initial_stock"]==stock and r["initial_states"]==states and valid(states,stock,x)
        counts={a:dict(intake=0,convert=0,basal=0,missed=0,repair=0) for a in states}
        def phys(z,t):
            return near(z["t"],t) and set(z["pos"])==set(positions) and all(near(p,[positions[a][0]+.1*t,positions[a][1]]) for a,p in z["pos"].items()) and len(z["bodies"])==3 and near(z["P"],[.5,0]) and near(z["L"],0) and near(z["K"],.025) and all(near([b["M"],b["I"],b["w"],b["angle"]],[m,I,0,0]) and near(b["V"],[.1,0]) for b,m,I in zip(z["bodies"],[2,2,1],[.175,.175,.025]))
        C["C1"] &= phys(r["initial"],0) and phys(r["final"],.12)
        for i,rr in enumerate(r["rounds"],1):
            C["C1"] &= phys(rr["physical"],i*.02) and near(rr["t"],i*.02)
            C["C2"] &= rr["stock_before"]==stock and [e["owner"] for e in rr["events"]]==priority
            for record,a in zip(rr["events"],priority):
                p=a+"_P";q=a+"_C";touch=not(a=="B" and c.get("remote"));gap=0 if touch else .2
                obs=record["obs"];geo=record["geometry"]
                C["C1"] &= near(geo["ports"][p]["native"],gap) and near(geo["ports"][p]["geometric"],gap) and near(geo["links"][0]["native"],0) and near(geo["links"][0]["geometric"],0) and near(geo["relative_speed"],0) and geo["links"][0]["edge"]==[p,q]
                C["C3"] &= set(obs)=={"touch","reserve_J"} and obs["touch"]=={p:touch} and near(obs["reserve_J"],.025*states[a]["E"])
                local=copy.deepcopy(states[a])|stock
                expected=ref.reference(local,{q:"converter",p:"port"},[[p,q]],{p:touch},c.get("wear",False),a!=c.get("disabled"))
                C["C3"] &= record["event"]==expected
                stock={k:local[k] for k in ("x","z","d")};states[a]={k:local[k] for k in ("nodes","E","Q")}
                C["C2"] &= valid(states,stock,x)
                n=counts[a];n["intake"]+=sum(ok for _,ok in expected["intake"]);n["convert"]+=sum(ok for _,ok in expected["converts"]);n["repair"]+=sum(ok for _,ok in expected["repairs"]);n["basal"]+=int(expected["basal"] is True);n["missed"]+=int(expected["basal"] is False)
            C["C2"] &= rr["stock_after"]==stock and rr["states"]==states
        C["C2"] &= r["stock"]==stock and r["states"]==states and valid(states,stock,x)
        C["C4"] &= sum(n["intake"] for n in counts.values())==x-stock["x"]
        summary[id,dt]=dict(id=id,dt=dt,counts=counts,E={a:s["E"] for a,s in states.items()},stock=stock,states=states)
        raw[id,dt]={k:v for k,v in r.items() if k!="id"}
    expected={"scarce":([2,1],[6,3],[0,0]),"ample":([6,6],[6,6],[12,12]),"reverse":([1,2],[3,6],[0,0]),"remote":([3,0],[6,0],[3,0]),"disabled":([0,3],[0,6],[0,3]),"empty":([0,0],[0,0],[0,0])}
    for dt in (.001,.0005):
        for id,(intakes,basals,energies) in expected.items():
            z=summary[id,dt];C["C4"] &= [z["counts"][a]["intake"] for a in ("A","B")]==intakes and [z["counts"][a]["convert"] for a in ("A","B")]==intakes and [z["counts"][a]["basal"] for a in ("A","B")]==basals and [z["E"][a] for a in ("A","B")]==energies
        C["C4"] &= [summary["worn",dt]["counts"][a]["intake"] for a in ("A","B")]==[2,1]
        C["C5"] &= raw["scarce",dt]==raw["reordered",dt]
    hashes={"run.py":"38041e0b4e80c2511fcdf95020b6369eff9486e2606cd02760a6d2e2434ad575","evaluate.py":"82a34e6ba60b3395e6071103cdfb353c8502fbf51d6e2ea5d5d474ac9e26951d"}
    C["C5"] &= all(hashlib.sha256((ROOT/"V01-A01a"/p).read_bytes()).hexdigest()==sha for p,sha in hashes.items())
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    times=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]];C["C7"]=len(times)==2 and all(t<=10 and rss<=131072 for t,rss in times)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(summary.values()),timing=times),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
