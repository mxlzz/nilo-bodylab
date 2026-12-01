import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    if a is None or b is None:return a is b
    return abs(a-b)<=t
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)};C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    ids=("line-visible","vertical-visible","occluded-a","occluded-b","far","absent","sensor-off","low-energy","disabled","no-command","uncoupled","saturated","reverse")
    assert [(r["id"],r["dt"]) for r in rows[1:]]==[(id,dt) for id in ids for dt in (.001,.0005)]
    result={};obs={}
    for r in rows[1:]:
        id=r["id"];dt=r["dt"];vert=id=="vertical-visible";rx=-3 if id=="uncoupled" else -2;R0=.01 if id=="low-energy" else .04;cmd=0 if id=="no-command" else 2 if id=="saturated" else -1 if id=="reverse" else 1
        why={"disabled":"disabled","no-command":"no-command","uncoupled":"uncoupled","low-energy":"reserve"}.get(id);F=0 if why else -1 if id=="reverse" else 1
        T=.2;x=F*T*(T+dt)/4;xr=-F*T*(T+dt)/6;v=F*T/2;vr=-F*T/3;K=5/12*F*F*T*T;W=5/12*F*F*T*(T+dt);R=R0-2*W
        p0={"A":[0,-.25],"B":[0,.25]} if vert else {"A":[-.25,0],"B":[.25,0]}
        for z,t,dx,dr,vb,ve,k in ((r["initial"],0,0,0,0,0,0),(r["final"],T,x,xr,v,vr,K)):
            C["C1"] &= near(z["t"],t) and len(z["bodies"])==2 and near([b["M"] for b in z["bodies"]],[2,3]) and near(z["bodies"][0]["I"],.175) and all(near(z["pos"][a],[p[0]+dx,p[1]]) for a,p in p0.items()) and r["owner"]=={"A":"body","B":"body","reaction":"env"}
            C["C4"] &= near(z["bodies"][0]["C"],[dx,0]) and near(z["bodies"][1]["C"],[rx+dr,0]) and near(z["bodies"][0]["v"],[vb,0]) and near(z["bodies"][1]["v"],[ve,0]) and near(z["K"],k) and near(z["P"],[0,0]) and near(z["L"],0) and not z["contacts"] and all(near(b["w"],0) and near(b["angle"],0) for b in z["bodies"])
        raw0=None if id=="absent" else .75 if vert else .3 if id.startswith("occluded") else 1.5 if id=="far" else .5
        for suffix,dx,vel,res in (("0",0,0,R0),("1",x,v,R)):
            ray=r["ray"+suffix];o=r["obs"+suffix];raw=None if raw0 is None else raw0-dx
            C["C1"] &= near(ray["origin"],[p0["B"][0]+.25+dx,p0["B"][1],0]) and near(ray["axis"],[1,0,0]) and (ray["raw"]<0 and ray["hit"] is None if raw is None else near(ray["raw"],raw) and ray["hit"]==("occluder" if id.startswith("occluded") else "target"))
            public=None if raw is None or raw>1 or id=="sensor-off" else raw
            C["C1"] &= near(o["range_m"],public)
            C["C2"] &= set(o)=={"range_m","velocity_body_m_s","reserve_J"} and near(o["velocity_body_m_s"],[vel,0]) and near(o["reserve_J"],res)
        C["C3"] &= near(r["command"],cmd) and near(r["clipped"],max(-1,min(1,cmd))) and r["reason"]==why and near(r["force"],F) and (not why or near(r["R"],R0) and near(r["Q"],0))
        C["C4"] &= not r["contacts"] and all(r[k]<=1e-9 for k in ("maxerr","maxP","maxL","maxmass","maxforce")) and (F==0 or r["maxdistance"]<2.2)
        residual=K-W
        C["C5"] &= near(r["work"],W) and near(r["R"],R) and near(r["Q"],W) and near(r["residual"],residual) and r["minR"]>=0 and r["maxres"]<=(.0001 if dt==.001 else .00005)
        obs[id,dt]=(r["obs0"],r["obs1"],r["command"],r["force"])
        result[id,dt]=dict(id=id,dt=dt,range0=r["obs0"]["range_m"],range1=r["obs1"]["range_m"],force=r["force"],displacement=x,reaction_displacement=xr,R=r["R"],Q=r["Q"],residual=r["residual"],reason=why)
    for dt in (.001,.0005):
        C["C2"] &= obs["occluded-a",dt]==obs["occluded-b",dt] and obs["far",dt]==obs["absent",dt]==obs["sensor-off",dt]
    for id in ids:C["C5"] &= near(2*result[id,.0005]["residual"],result[id,.001]["residual"])
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    cost=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(cost)==2 and all(t<=10 and m<=131072 for t,m in cost)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(result.values()),timing=cost),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
