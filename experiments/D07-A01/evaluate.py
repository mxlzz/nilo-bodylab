import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    if a is None or b is None:return a is b
    return abs(a-b)<=t
def reference(id,mode,dt):
    v0={"slow":.16,"fast":.4,"scarce":.4,"low-load":.05}.get(id,.2);R0=.065 if id=="scarce" else .14;R=R0;P=0 if id=="dry" else .04;mat=dict(bulk=.98-P,precursor=P,link=.02,waste=0.,B=1.);im=mat.copy();owner={"A":"body","B":"body"}
    u=2*v0;x=.5;k=4.;rest=.5;Q=D=deficit=paid=0.;broken=None;generation=0;events=[];rejected={};first=[];seen=set()
    def snap(i):return dict(t=i*dt,x=[-x/2,x/2],v=[-u/2,u/2],mass=[1.,1.],P=0.,C=0.,K=u*u/4,U=k*(x-rest)**2/2,force=[k*(x-rest),-k*(x-rest)],distance=x,k=k,rest=rest,length=x if k else None,ntendon=int(bool(k)))
    def ledger():return dict(R=R,Q=Q,D=D,deficit=deficit,basal_paid=paid,material=mat.copy(),owner=owner.copy())
    initial=snap(0)
    for i in range(1,round(.35/dt)+1):
        u-=2*k*(x-rest)*dt;x+=u*dt
        debit=min(R,.1*dt);R-=debit;paid+=debit;Q+=debit;deficit+=.1*dt-debit
        if k and k*(x-rest)**2/2>=.01:
            pre=snap(i);before=ledger();D+=pre["U"];mat["waste"]+=mat["link"];mat["link"]=0.;owner["B"]="env";k=0;broken=i;generation+=1
            events.append(dict(type="fracture",step=i,pre=pre,post=snap(i),before=before,after=ledger()))
        age=i-broken if broken is not None else None
        due=(mode=="local" and not k and age is not None and age>=round(.02/dt)) or (mode=="scheduled" and i in (round(.206/dt),round(.306/dt)))
        if due:
            why="intact" if k else "reach" if x>.59 else "precursor" if mat["precursor"]<.02-1e-12 else "reserve" if R<.05 else None
            if why is None:
                pre=snap(i);before=ledger();R-=.05;Q+=.05;mat["precursor"]-=.02;mat["link"]+=.02;owner["B"]="body";k=4.;rest=x;broken=None
                events.append(dict(type="repair",step=i,age=age,pre=pre,post=snap(i),before=before,after=ledger()))
            else:
                rejected[why]=rejected.get(why,0)+1;key=(generation,why)
                if key not in seen or mode=="scheduled":
                    first.append(dict(step=i,reason=why,generation=generation,age=age,pre=snap(i),post=snap(i),before=ledger(),after=ledger()));seen.add(key)
    return initial,im,events,rejected,first,snap(round(.35/dt)),ledger()
def samez(a,b):return all(near(a[k],v) for k,v in b.items()) and (a["contacts"]==0 or near(a["t"],0))
def sameledger(a,b):return all(near(a[k],b[k]) for k in ("R","Q","D","deficit","basal_paid")) and a["owner"]==b["owner"] and set(a["material"])==set(b["material"]) and all(near(a["material"][k],v) for k,v in b["material"].items())
def valid(l):
    m=l["material"];return all(v>=-1e-12 for v in m.values()) and near(sum(m[k] for k in ("bulk","precursor","link","waste")),1) and near(m["B"],1) and min(l["R"],l["Q"],l["D"],l["deficit"],l["basal_paid"])>=-1e-12
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)};C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    cases=[(id,mode,dt) for id in ("nominal","slow","fast","scarce","dry","low-load") for mode in (("local","scheduled","ablated") if id in ("nominal","fast") else ("local","scheduled")) for dt in (.001,.0005)]
    assert [(r["id"],r["mode"],r["dt"]) for r in rows[1:]]==cases
    results={}
    for r in rows[1:]:
        id,mode,dt=r["id"],r["mode"],r["dt"];a,im,events,rej,first,b,l=reference(id,mode,dt)
        C["C1"] &= samez(r["initial"],a) and samez(r["final"],b) and all(r[k]<=1e-9 for k in ("maxerr","maxP","maxC","maxmass")) and not r["contacts"]
        C["C2"] &= len(r["events"])==len(events) and r["rejected"]==rej and len(r["first_rejections"])==len(first)
        for x,y in list(zip(r["events"],events))+list(zip(r["first_rejections"],first)):
            C["C1"] &= samez(x["pre"],y["pre"]) and samez(x["post"],y["post"]) and near(x["pre"]["x"],x["post"]["x"]) and near(x["pre"]["v"],x["post"]["v"]) and near(x["pre"]["t"],x["post"]["t"])
            C["C2"] &= all(x.get(k)==y.get(k) for k in ("type","step","age","reason","generation"))
            C["C3"] &= sameledger(x["before"],y["before"]) and sameledger(x["after"],y["after"]) and valid(x["before"]) and valid(x["after"])
            if x.get("reason"):C["C2"] &= x["pre"]==x["post"] and x["before"]==x["after"]
        C["C3"] &= all(near(r["initial_material"][k],v) for k,v in im.items()) and sameledger(r,l) and valid(r) and r["minstock"]>=-1e-12 and r["minR"]>=-1e-12 and near(r["basal_paid"]+r["deficit"],.035) and r["maxE"]<=(.0008 if dt==.001 else .0004)
        repairs=[e for e in r["events"] if e["type"]=="repair"];fractures=[e for e in r["events"] if e["type"]=="fracture"]
        results[id,mode,dt]=dict(id=id,mode=mode,dt=dt,repairs=[e["pre"]["t"] for e in repairs],fractures=[e["pre"]["t"] for e in fractures],connected=bool(r["final"]["ntendon"]),force=r["final"]["force"][0],R=r["R"],P=r["material"]["precursor"],Q=r["Q"],D=r["D"],deficit=r["deficit"],rejected=r["rejected"],maxE=r["maxE"])
    for dt in (.001,.0005):
        for mode in ("local","scheduled"):
            n=results["nominal",mode,dt];sl=results["slow",mode,dt];dry=results["dry",mode,dt];lo=results["low-load",mode,dt]
            C["C4"] &= len(n["repairs"])==len(sl["repairs"])==1 and n["connected"] and sl["connected"] and n["force"]>0 and sl["force"]>0 and near(n["R"],.055) and near(n["P"],.02) and near(n["deficit"],0) and not dry["repairs"] and not dry["connected"] and not lo["fractures"] and not lo["repairs"] and lo["connected"]
        sl=results["slow","local",dt];ss=results["slow","scheduled",dt];f=results["fast","local",dt];fs=results["fast","scheduled",dt]
        C["C4"] &= ss["repairs"][0]-sl["repairs"][0]>=.04 and len(f["repairs"])==1 and len(f["fractures"])==2 and not f["connected"] and not fs["connected"] and not fs["repairs"] and near(f["R"],.055) and near(f["P"],.02) and near(fs["R"],.105) and near(fs["P"],.04)
        for id in ("nominal","fast"):
            z=results[id,"ablated",dt];C["C4"] &= not z["repairs"] and not z["connected"] and len(z["fractures"])==1
        a=results["scarce","local",dt];b=results["scarce","scheduled",dt]
        C["C5"] &= len(a["repairs"])==1 and len(a["fractures"])==2 and not b["repairs"] and not a["connected"] and not b["connected"] and near(a["R"],0) and near(a["deficit"],.02) and near(b["R"],.03) and near(b["deficit"],0)
    for id,mode,dt in cases:
        if dt==.001:C["C3"] &= results[id,mode,.0005]["maxE"]<=.75*results[id,mode,.001]["maxE"]
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    cost=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(cost)==2 and all(t<=10 and m<=131072 for t,m in cost)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(results.values()),timing=cost),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
