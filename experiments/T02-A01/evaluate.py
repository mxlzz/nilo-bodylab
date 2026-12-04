"""Independent scalar reference; no import of adapter or fixtures."""
import json,math,sys
from pathlib import Path
EXPECTED={
"pair":(dict(a=[0,0],b=[.5,0]),dict(a="port",b="converter"),[["a","b"]],[["a","b"]],2,[.25,0],.175),
"line":(dict(a=[0,0],b=[.5,0],c=[1,0]),dict(a="port",b="relay",c="converter"),[["a","b"],["b","c"]],[["a","b"],["b","c"]],3,[.5,0],.575),
"reserved-T":(dict(a=[0,0],b=[-.5,0],c=[.5,0],d=[0,.5]),dict(a="relay",b="port",c="converter",d="inert"),[["a","b"],["a","c"],["a","d"]],[["a","c"],["b","a"]],4,[0,.125],.7875),
"single":(dict(a=[0,0]),dict(a="inert"),[],[],1,[0,0],.025)}
INVALID=set("mass radius spring role dangling disconnected overlap non-tangent duplicate-id duplicate-edge duplicate-link inert-link missing-link extra reserved nonfinite wrong-type".split())
def near(a,b):
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(near(x,y) for x,y in zip(a,b))
    return math.isfinite(a) and abs(a-b)<=1e-9
def main():
    raw,replay,t1,t2=sys.argv[1:];rows=[json.loads(l) for l in Path(raw).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)};seen={};bad=set()
    for r in rows:
        if r["variant"]=="invalid":
            bad.add(r["id"]);C["C2"] &= bool(r["reason"]) and r["unchanged"] and r["g07_compile_delta"]==r["scene_calls"]==0;continue
        k=r["id"];v=r["variant"];pos,roles,edges,links,M,com,I=EXPECTED[k]
        d=r["canonical"];C["C1"] &= r["unchanged"] and r["roundtrip"] and {n["id"]:n["p"] for n in d["nodes"]}==pos and {n["id"]:n["role"] for n in d["nodes"]}==roles and all(n["m"]==1 and n["r"]==.25 for n in d["nodes"]) and [[e["a"],e["b"]] for e in d["edges"]]==edges and all(e["kind"]=="rigid" for e in d["edges"]) and d["links"]==links
        refI=sum(.025+math.dist(p,com)**2 for p in pos.values())
        for b in (r["g07"],r["scene"]):
            C["C3"] &= near(b["M"],M) and near(b["C"],com) and near(b["I"],I) and near(refI,I) and b["dofs"]==3 and b["tendons"]==0 and set(b["pos"])==set(pos) and all(near(b["pos"][n],p) for n,p in pos.items()) and near(b["V"],[0,0]) and near(b["w"],0) and near(b["angle"],0) and near(b["clock"],0)
        t=r["topology"];s=r["stores"]["O"]
        C["C4"] &= t==dict(owners={n:"O" for n in roles}|{"donor":"environment"},roles={"O":roles},edges={"O":edges},links={"O":links}) and set(r["stores"])=={"O"} and s==dict(E=0,Q=0,nodes={n:dict(fuel=0,waste=0,integrity=2 if role in ("port","converter") else 0,precursor=2 if role in ("port","converter") else 0) for n,role in roles.items()}) and r["stock"]==dict(x=0,z=0,d=0) and r["donor"]==[4,4] and r["step"]==0
        seen[k,v]={x:y for x,y in r.items() if x!="variant"}
    C["C2"] &= bad==INVALID and len([r for r in rows if r["variant"]=="invalid"])==17
    C["C5"] &= len(seen)==8 and all(seen[k,"original"]==seen[k,"permuted"] for k in EXPECTED) and len({seen[k,"original"]["scene"]["M"] for k in EXPECTED})==4
    C["C6"]=len(rows)==25 and Path(raw).read_bytes()==Path(replay).read_bytes()
    C["C7"]=all(float(Path(t).read_text().split()[0])<=10 and int(Path(t).read_text().split()[1])<=131072 for t in (t1,t2))
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),valid=len(seen),invalid=len(bad)),sort_keys=True))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
