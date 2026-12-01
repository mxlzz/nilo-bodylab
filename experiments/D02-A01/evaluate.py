import json,sys
from pathlib import Path
def ledger(s,pool):
    if pool:
        assert all(type(x)==int and x>=0 for x in s.values()) and s["R"]+s["S"]==12
        return 4*s["R"]+s["W"]+s["Q"]
    assert all(len(s[k])==3 for k in ("R","S","W")) and all(type(x)==int and x>=0 for k in ("R","S","W") for x in s[k]) and type(s["Q"])==int and s["Q"]>=0
    assert all(r+s==4 for r,s in zip(s["R"],s["S"]))
    return 4*sum(s["R"])+sum(s["W"])+s["Q"]
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()][1:]
    cfg=json.loads(Path(__file__).with_name("config.json").read_text());assert [r["id"] for r in rows]==[c["id"] for c in cfg]
    C={f"C{i}":True for i in range(1,8)};metrics={}
    chain=[[3,1,0],[2,1,0],[1,1,0],[1,0,0]];blocked=[[3,1,0],[2,2,0],[2,2,0],[2,2,0]]
    refs={"chain":(chain,[1,1,0],18,3,6),"blocked":(blocked,[2,4,0],2,0,2),"no-work":(blocked,[2,0,0],2,0,2),"passive":(chain,[4,4,0],12,3,6),"competition":([[0,0,0]]*4,[0,0,0],5,1,1),"competition-reverse":([[0,0,0]]*4,[0,0,0],5,1,1),"equilibrium":([[2,2,2]]*4,[4,4,0],0,0,0)}
    for row,c in zip(rows,cfg):
        id=row["id"];pool=c.get("pool",False);init=row["initial"];prev=init;total=ledger(init,pool);served=0;transfers=0
        C["C1"] &= len(row["trace"])==4 and (init["R"]==sum(c["R"]) and init["W"]==sum(c["W"]) if pool else init["R"]==c["R"] and init["W"]==c["W"]) and init["Q"]==0
        for e in row["trace"]:
            before=e["before"];after=e["after"];C["C1"] &= before==prev and ledger(after,pool)==total
            if pool:
                expected=int(before["R"]>0)
                C["C2"] &= e["service"]==[[2,expected]] and after==dict(R=before["R"]-expected,S=before["S"]+expected,W=before["W"],Q=before["Q"]+4*expected)
            else:
                candidates=sorted([a,b] if before["R"][a]>before["R"][b] else [b,a] for a,b in c["edges"] if before["R"][a]!=before["R"][b])
                C["C2"] &= candidates==e["proposals"]
                used=[0]*3;incoming=[0]*3;expected=[];reject=[]
                for a,b in candidates:
                    why="fuel" if used[a]>=before["R"][a] else "capacity" if incoming[b]>=before["S"][b] else "work" if (used[a]+1)*c["cost"]>before["W"][a] else None
                    if why:reject.append([a,b,why])
                    else:used[a]+=1;incoming[b]+=1;expected.append([a,b])
                C["C2"] &= e["accepted"]==expected and e["rejected"]==reject
                tr=e["transported"];r=[before["R"][i]+incoming[i]-used[i] for i in range(3)];w=[before["W"][i]-c["cost"]*used[i] for i in range(3)];q=before["Q"]+len(expected)*c["cost"]
                C["C1"] &= ledger(tr,False)==total
                C["C2"] &= tr==dict(R=r,S=[4-x for x in r],W=w,Q=q)
                services=[[i,int(r[i]>0)] for i in sorted(c["sinks"])]
                C["C2"] &= e["service"]==services
                rr=[x-sum(v for i,v in services if i==j) for j,x in enumerate(r)]
                C["C2"] &= after==dict(R=rr,S=[4-x for x in rr],W=w,Q=q+4*sum(v for _,v in services))
                transfers+=len(expected)
            served+=sum(v for _,v in e["service"]);prev=after
        if not pool:
            path,W,Q,serv,n=refs[id];ok=[e["after"]["R"] for e in row["trace"]]==path and prev["W"]==W and prev["Q"]==Q and served==serv and transfers==n
            if id in ("chain","blocked","no-work","passive"):
                C["C3"] &= ok and [e["service"][0][1] for e in row["trace"]]==([0,1,1,1] if id in ("chain","passive") else [0]*4)
            else:C["C4"] &= ok
            if id=="no-work":C["C3"] &= any([1,2,"work"] in e["rejected"] for e in row["trace"])
            if id.startswith("competition"):
                C["C4"] &= row["trace"][0]["accepted"]==[[0,1]] and row["trace"][0]["rejected"]==[[0,2,"fuel"]] and row["trace"][0]["service"]==[[1,1],[2,0]]
        else:C["C5"] &= served==4 and prev==dict(R=0,S=12,W=8,Q=16)
        metrics[id]=dict(served=served,transfers=transfers,final=prev)
    a=dict(rows[4]);b=dict(rows[5]);a.pop("id");b.pop("id");C["C4"] &= a==b
    C["C5"] &= [metrics[k]["served"] for k in ("common-pool","chain","blocked")]==[4,3,0] and metrics["chain"]["final"]["Q"]-metrics["passive"]["final"]["Q"]==6
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    timing=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(timing)==2 and all(t<=10 and rss<=131072 for t,rss in timing)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),metrics=metrics,timing=timing),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
