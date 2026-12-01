import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def samepos(a,b):return set(a["pos"])==set(b["pos"])=={"A","B"} and all(near(a["pos"][k],b["pos"][k]) for k in a["pos"])
def state(z,t,d,locked):
    if not (near(z["t"],t) and near(sum(b["M"] for b in z["bodies"]),2) and near(z["pos"]["A"],[-d/2,0]) and near(z["pos"]["B"],[d/2,0]) and near(z["P"],[0,0]) and near(z["L"],0) and not z["contacts"]):return False
    if locked:
        return len(z["bodies"])==1 and near(z["bodies"][0]["I"],.05+.5*d*d) and near(z["bodies"][0]["V"],[0,0]) and near(z["bodies"][0]["w"],0) and near(z["K"],0)
    return len(z["bodies"])==2 and all(near(b["M"],1) and near(b["I"],.025) for b in z["bodies"])
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)}
    C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    ids=("cycle","limited","fixed","no-energy","no-force");assert [(r["id"],r["dt"]) for r in rows[1:]]==[(id,dt) for id in ids for dt in (.001,.0005)]
    results={}
    for r in rows[1:]:
        id=r["id"];dt=r["dt"];F=0 if id=="no-force" else 1;R0={"limited":.1,"no-energy":.01}.get(id,.2)
        T=.2;D=.5*T*(T+dt)*F;W=2*F*D;K=F*F*T*T;d=.6;R=R0;Q=0.;prev=r["initial"]
        C["C1"] &= r["owner"]=={"A":"body","B":"body"} and state(prev,0,d,True) and near(r["R0"],R0) and len(r["events"])==2
        for j,e in enumerate(r["events"]):
            t=j*T;sign=1 if j==0 else -1;accept=id in ("cycle","no-force") or id=="limited" and j==0
            C["C1"] &= state(e["pre"],t,d,True) and samepos(prev,e["pre"]) and near(e["R0"],R) and near(e["Q0"],Q)
            C["C4"] &= e["accepted"]==accept
            if accept:
                newd=d+sign*2*D;release=e["released"];unlock=e["unlocked"];end=e["end"]
                C["C1"] &= state(release,t,d,False) and samepos(release,e["pre"]) and near(release["K"],0) and state(unlock,t+T,newd,False) and state(end,t+T,newd,True) and samepos(unlock,end) and e["contacts"]==0 and e["mingap"]>=.1-1e-9 and e["maxmass"]<=1e-9
                C["C2"] &= all(e[k]<=1e-9 for k in ("maxerr","maxP","maxL","maxCOM","maxforce")) and near(e["force"],[-sign*F,sign*F]) and near(unlock["bodies"][0]["V"],[-sign*F*T,0]) and near(unlock["bodies"][1]["V"],[sign*F*T,0]) and near(unlock["K"]-end["K"],K)
                R-=.04+W;Q+=.04+K;d=newd
                C["C3"] &= near(e["work"],W) and near(e["R1"],R) and near(e["Q1"],Q) and e["minR"]>=-1e-12 and e["maxenergy"]<=(.0005 if dt==.001 else .00025)
                C["C5"] &= F==0 or (abs(d-(.6 if j==0 else .6+2*D))>1e-5)
            else:
                C["C4"] &= e["reason"]==("disabled" if id=="fixed" else "energy") and e["pre"]==e["rejection"] and near(e["R1"],R) and near(e["Q1"],Q) and state(e["end"],t+T,d,True)
                C["C5"] &= samepos(e["pre"],e["end"])
            prev=e["end"]
        expected_d=.6+2*D if id=="limited" else .6
        expected_residual=-(2 if id=="cycle" else 1 if id=="limited" else 0)*.2*dt
        C["C3"] &= near(r["R"],R) and near(r["Q"],Q) and near(r["residual"],expected_residual)
        C["C4"] &= state(r["final"],.4,expected_d,True) and samepos(prev,r["final"]) and near(d,expected_d)
        C["C5"] &= near(sum(b["M"] for b in r["final"]["bodies"]),2)
        results[(id,dt)]=dict(id=id,dt=dt,accepted=[e["accepted"] for e in r["events"]],distance=d,inertia=r["final"]["bodies"][0]["I"],R=r["R"],Q=r["Q"],residual=r["residual"])
    for id in ("cycle","limited"):C["C3"] &= near(results[id,.0005]["residual"]*2,results[id,.001]["residual"])
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    cost=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(cost)==2 and all(t<=10 and m<=131072 for t,m in cost)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(results.values()),timing=cost),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
