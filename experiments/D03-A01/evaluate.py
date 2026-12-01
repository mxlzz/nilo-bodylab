import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def material(s):return sum(s[k] for k in ("structural","fuel","waste","raw"))
def energy(s,K):return 10*s["fuel"]+s["heat"]+K
def body(b,M,C,I,V,K):return near([b["M"],b["I"],b["K"],b["w"]],[M,I,K,0]) and near(b["C"],[C,0]) and near(b["V"],[V,0])
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)}
    C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    assert [(r["id"],r["dt"]) for r in rows[1:]]==[(id,dt) for id in ("growth","fuel-limited","second-disabled","fixed") for dt in (.001,.0005)]
    summary=[]
    for r in rows[1:]:
        id=r["id"];events=r["events"];initial=r["initial"];inv=r["inventory0"];E=energy(inv,initial["K"])
        C["C1"] &= near(initial["t"],0) and all(near(initial["pos"][a],[x,0]) for a,x in (("A",0),("B",.7),("C",-1))) and near(initial["K"],1) and len(events)==(1 if id=="fixed" else 2)
        for j,e in enumerate(events):
            pre,post=e["pre"],e["post"];s0,s1=e["inv0"],e["inv1"];target=("B","C")[j]
            pos={"A":[0,0],"B":[.5,0],"C":[-.8,0]} if j==0 else {"A":[-.1,0],"B":[.4,0],"C":[-.6,0]}
            K0=(1,.75)[j];T=(.2,.4)[j]
            C["C1"] &= e["target"]==target and near(pre["t"],T) and all(near(pre["pos"][a],p) for a,p in pos.items()) and not e["early"] and near(e["gap"],0) and near(e["dist"],0) and all(set(x["names"])=={"A",target} and abs(x["dist"])<=1e-8 for x in pre["contacts"])
            if j==0:C["C1"] &= len(pre["bodies"])==3 and body(pre["bodies"][0],1,0,.025,0,0) and body(pre["bodies"][1],1,.5,.025,-1,.5) and body(pre["bodies"][2],1,-.8,.025,1,.5)
            else:C["C1"] &= len(pre["bodies"])==2 and body(pre["bodies"][0],2,.15,.175,-.5,.25) and body(pre["bodies"][1],1,-.6,.025,1,.5)
            C["C3"] &= s0==inv and near(material(s0),3) and near(material(s1),3) and near(pre["K"],K0) and near(pre["P"],[0,0]) and near(post["P"],[0,0]) and near(pre["L"],0) and near(post["L"],0) and near(energy(s0,pre["K"]),E) and near(energy(s1,post["K"]),E) and all(s1[k]>=-1e-12 for k in ("structural","raw","fuel","waste","heat"))
            accepted=(id!="fixed" if j==0 else id=="growth")
            if not accepted:
                C["C4"] &= not e["accepted"] and e["reason"]==("fuel" if id=="fuel-limited" else "disabled") and pre==post and s0==s1
            else:
                C["C2"] &= e["accepted"] and e["reason"] is None and near(post["t"],T) and all(near(post["pos"][a],p) for a,p in pos.items())
                if j==0:C["C2"] &= len(post["bodies"])==2 and body(post["bodies"][0],2,.25,.175,-.5,.25) and body(post["bodies"][-1],1,-.8,.025,1,.5) and near(post["bodies"][-1]["L"],pre["bodies"][-1]["L"]) and near(post["bodies"][-1]["P"],pre["bodies"][-1]["P"]) and near(post["bodies"][-1]["angle"],pre["bodies"][-1]["angle"])
                else:C["C2"] &= len(post["bodies"])==1 and body(post["bodies"][0],3,-.1,.575,0,0)
                ownership=dict(s0["owner"]);ownership[target]="A"
                C["C3"] &= s1["owner"]==ownership and near([s1[k] for k in ("structural","fuel","waste","raw","heat")],[s0["structural"]+1,s0["fuel"]-.05,s0["waste"]+.05,s0["raw"]-1,s0["heat"]+(.75 if j==0 else 1.25)])
            inv=s1
        if id=="growth":
            end=r["end"];C["C5"] &= near(end["t"],.5,1e-7) and all(near(end["pos"][a],p,1e-7) for a,p in {"A":[-.1,0],"B":[.4,0],"C":[-.6,0]}.items()) and near(end["P"],[0,0],1e-7) and near([end["L"],end["K"]],[0,0],1e-7) and not r["post_contacts"] and not end["contacts"] and near([inv["structural"],inv["fuel"],inv["waste"],inv["raw"],inv["heat"]],[2.8,.1,.1,0,2])
        else:C["C4"] &= r["end"] is None
        summary.append(dict(id=id,dt=r["dt"],events=[e["accepted"] for e in events],mass=events[-1]["post"]["bodies"][0]["M"],I=events[-1]["post"]["bodies"][0]["I"],inventory=inv))
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    cost=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(cost)==2 and all(t<=10 and m<=131072 for t,m in cost)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,timing=cost),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
