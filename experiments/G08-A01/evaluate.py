import json,sys,math,pathlib
from collections import Counter
raw=pathlib.Path(sys.argv[1]).read_bytes();replay=pathlib.Path(sys.argv[2]).read_bytes()
rows=[json.loads(x) for x in raw.splitlines()]
eps=1e-9
def eq(a,b):return abs(a-b)<=eps
def nearseq(a,b):return len(a)==len(b) and all(eq(x,y) for x,y in zip(a,b))
def energy(s):return 10*(s["R"]+s["X"])+sum(s[k] for k in ("drive","Dflow","fragE","Q"))+sum(p["ef"] for p in s["ports"].values())
ref={"line":([.01,.01,0,.01],["b"],.065,.02,.02,["b","c"]),
"elbow":([.02,.02,0,.02],["b","c"],.03,0,.04,["b","c"]),
"remote-elbow":([0]*4,[],.1,.04,0,["b","c"]),
"no-drive-elbow":([0]*4,[],.1,.04,0,["b","c"]),
"no-precursor-elbow":([.02,.02,0,0],[],.14,0,.04,[]),
"no-fuel-elbow":([.02,.02,0,0],[],.04,.04,.04,[]),
"no-wear-elbow":([.02]*4,[],.18,.04,0,["b","c"]),
"no-request-elbow":([0]*4,[],.1,.04,0,["b","c"])}
c={k:True for k in ("C1","C2","C3","C4","C5")}
summary={}
assert Counter(r["id"] for r in rows)==Counter(ref.keys())
for r in rows:
    id=r["id"];ph=r["physical"];init=r["initial"];el=["b"] if id=="line" else [] if id=="remote-elbow" else ["b","c"]
    expected={"a":[-.5,0,0],"b":[0,0,0],"c":[-1,0,0] if id=="line" else [0,.5,0]}
    dock_nodes=sorted(n[5:] for x in r["contacts"] if "dock" in x["names"] and x["dist"]<=0 for n in x["names"] if n.startswith("geom_"))
    c["C1"] &= eq(ph["mass"],2) and all(nearseq(ph["positions"][a],v) for a,v in expected.items()) and r["eligible"]==el and dock_nodes==el and all(e["physical"]==ph for e in r["events"])
    for a in el:
        c["C1"] &= any(set(x["names"])=={"dock","geom_"+a} and x["dist"]<=0 and x["point"][0]-ph["positions"][a][0]>=.2499 and abs(x["point"][1]-ph["positions"][a][1])<=.025 for x in r["contacts"])
    prev=init
    for e in r["events"]:
        c["C2"] &= e["before"]==prev
        s=e["after"];prev=s
        c["C2"] &= eq(s["R"]+s["S"],.5) and eq(s["X"]+s["Z"],.1) and eq(s["P"]+.02*sum(p["active"] for p in s["ports"].values())+s["debris"],init["P"]+.04) and eq(energy(s),energy(init)) and all(math.isfinite(v) and v>=-eps for k,v in s.items() if k!="ports") and all(-eps<=v["ef"]<=.02+eps for v in s["ports"].values())
    flows=[sum(e["flow"].values()) for e in r["events"] if e["op"]=="request"];rest=r["events"][3];reps=[x["id"] for x in rest["rep"] if x["accepted"]];s=prev
    f,p,R,P,D,A=ref[id]
    result=nearseq(flows,f) and reps==p and eq(s["R"],R) and eq(s["P"],P) and eq(s["debris"],D) and sorted(a for a,v in s["ports"].items() if v["active"])==A and [e["op"] for e in r["events"]]==["request"]*3+["rest","request"]
    result &= [e["fract"] for e in r["events"]]==[[],el if id in ("line","elbow","no-precursor-elbow","no-fuel-elbow") else [],[],[],[]]
    if not p:result &= rest["before"]==rest["after"]
    if id in ("no-drive-elbow","remote-elbow","no-request-elbow"):result &= all(e["after"]==init for e in r["events"])
    if id in ("no-precursor-elbow","no-fuel-elbow"):result &= rest["rep"]==[{"id":a,"accepted":False} for a in ("b","c")]
    c["C3" if id in ("line","elbow") else "C4"] &= result
    summary[id]={"uptake":sum(flows),"repairs":reps,"eligible":el,"final_R":s["R"],"final_P":s["P"]}
c["C5"]=c["C1"] and c["C3"] and c["C4"] and eq(summary["elbow"]["uptake"],2*summary["line"]["uptake"]) and eq(summary["no-wear-elbow"]["uptake"],.08)
c["C6"]=raw==replay
cost=[list(map(float,x.split())) for x in pathlib.Path(sys.argv[3]).read_text().splitlines()]
c["C7"]=len(cost)==2 and all(t<=10 and m<=128*1024 for t,m in cost)
print(json.dumps({"criteria":c,"passed":all(c.values()),"summary":summary,"cost":cost},sort_keys=True))
sys.exit(0 if all(c.values()) else 1)
