import json,math,sys
from pathlib import Path
def near(a,b,t=1e-9):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    if a is None or b is None:return a is b
    return abs(a-b)<=t
def refcase(id,dt):
    u=.1 if id=="low-load" else .4;dist=.5;k=4.;rest=.5;R0=.03 if id=="low-energy" else .1;R=R0;D=Q=0.;threshold=.1 if id=="tough" else .01;delay=round((.12 if id=="remote" else .02)/dt)
    mat=dict(bulk=.98 if id=="no-precursor" else .93,precursor=0. if id=="no-precursor" else .05,link=.02,waste=0.,B=1.)
    owner={"A":"body","B":"body"};events=[];broken=None;attempted=False
    def z(i):return dict(t=i*dt,x=[-dist/2,dist/2],v=[-u/2,u/2],mass=[1.,1.],P=0.,C=0.,K=u*u/4,U=k*(dist-rest)**2/2,force=[k*(dist-rest),-k*(dist-rest)],distance=dist,k=k,rest=rest,length=dist if k else None,ntendon=int(bool(k)))
    def ledger():return dict(R=R,Q=Q,D=D,material=mat.copy(),owner=owner.copy())
    init=z(0);im=mat.copy()
    for i in range(1,round(.35/dt)+1):
        u-=2*k*(dist-rest)*dt;dist+=u*dt
        if k and .5*k*(dist-rest)**2>=threshold:
            pre=z(i);b=ledger();D+=pre["U"];mat["waste"]+=mat["link"];mat["link"]=0.;owner["B"]="env";k=0.
            if broken is None:broken=i
            events.append(dict(type="fracture",step=i,pre=pre,post=z(i),before=b,after=ledger()))
        if broken is not None and not attempted and i==broken+delay:
            attempted=True;pre=z(i);b=ledger();why="disabled" if id=="no-repair" else "reach" if dist>.59 else "precursor" if mat["precursor"]<.02 else "reserve" if R<.05 else None
            if why is None:
                R-=.05;Q+=.05;mat["precursor"]-=.02;mat["link"]+=.02;owner["B"]="body";k=4.;rest=dist
            events.append(dict(type="repair",step=i,reason=why,pre=pre,post=z(i),before=b,after=ledger()))
    return init,im,events,z(round(.35/dt)),ledger()
def samez(a,b):
    return all(near(a[k],v) for k,v in b.items()) and (a["contacts"]==0 or near(a["t"],0))
def sameledger(a,b):
    return all(near(a[k],b[k]) for k in ("R","Q","D")) and a["owner"]==b["owner"] and set(a["material"])==set(b["material"]) and all(near(a["material"][k],v) for k,v in b["material"].items())
def validledger(l):
    m=l["material"];return all(v>=-1e-12 for v in m.values()) and near(sum(m[k] for k in ("bulk","precursor","link","waste")),1) and near(m["B"],1) and min(l["R"],l["Q"],l["D"])>=-1e-12
def main():
    rows=[json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
    C={f"C{i}":True for i in range(1,8)};C["C1"]=rows[0]["meta"]["core"]=="4.0.1" and rows[0]["meta"]["numpy"]=="2.3.5"
    ids=("repair","no-repair","no-precursor","low-energy","remote","tough","low-load");assert [(r["id"],r["dt"]) for r in rows[1:]]==[(id,dt) for id in ids for dt in (.001,.0005)]
    results={}
    for r in rows[1:]:
        id=r["id"];dt=r["dt"];a,im,events,b,l=refcase(id,dt)
        C["C1"] &= samez(r["initial"],a) and samez(r["final"],b) and all(r[k]<=1e-9 for k in ("maxerr","maxP","maxC","maxmass")) and not r["contacts"]
        C["C2"] &= len(r["events"])==len(events) and sum(e["type"]=="fracture" for e in r["events"])==(0 if id in ("tough","low-load") else 1)
        for x,y in zip(r["events"],events):
            check=x["type"]==y["type"] and x["step"]==y["step"] and samez(x["pre"],y["pre"]) and samez(x["post"],y["post"]) and near(x["pre"]["x"],x["post"]["x"]) and near(x["pre"]["v"],x["post"]["v"]) and near(x["pre"]["t"],x["post"]["t"]) and sameledger(x["before"],y["before"]) and sameledger(x["after"],y["after"])
            C["C4"] &= validledger(x["before"]) and validledger(x["after"])
            if y["type"]=="fracture":
                C["C2"] &= check and x["pre"]["U"]>=.01 and x["post"]["ntendon"]==0 and near(x["post"]["force"],[0,0]) and near(x["after"]["D"]-x["before"]["D"],x["pre"]["U"]) and x["after"]["owner"]["B"]=="env"
            else:
                C["C3"] &= check and x["reason"]==y["reason"]
                if y["reason"] is None:C["C3"] &= x["post"]["ntendon"]==1 and near(x["post"]["k"],4) and near(x["post"]["rest"],x["post"]["distance"]) and near(x["post"]["U"],0) and near(x["post"]["force"],[0,0]) and x["after"]["owner"]["B"]=="body"
                else:C["C3"] &= x["pre"]==x["post"] and x["before"]==x["after"]
        C["C4"] &= all(near(r["initial_material"][k],v) for k,v in im.items()) and sameledger(r,l) and validledger(r) and r["minstock"]>=-1e-12 and r["minR"]>=-1e-12 and r["maxE"]<=(.00015 if dt==.001 else .000075)
        C["C5"] &= (r["final"]["ntendon"]==1 if id in ("repair","tough","low-load") else r["final"]["ntendon"]==0 and near(r["final"]["force"],[0,0]))
        results[id,dt]=dict(id=id,dt=dt,events=[dict(type=e["type"],t=e["pre"]["t"],reason=e.get("reason"),distance=e["pre"]["distance"]) for e in r["events"]],distance=r["final"]["distance"],relative_velocity=r["final"]["v"][1]-r["final"]["v"][0],force=r["final"]["force"][0],R=r["R"],Q=r["Q"],D=r["D"],material=r["material"],owner=r["owner"],maxE=r["maxE"])
    for dt in (.001,.0005):
        a=results["repair",dt];b=results["no-repair",dt]
        C["C5"] &= a["force"]>.05 and b["relative_velocity"]-a["relative_velocity"]>.01
    for id in ids:C["C4"] &= results[id,.0005]["maxE"]<=.75*results[id,.001]["maxE"]
    C["C6"]=Path(sys.argv[1]).read_bytes()==Path(sys.argv[2]).read_bytes()
    cost=[list(map(float,Path(p).read_text().split())) for p in sys.argv[3:5]]
    C["C7"]=len(cost)==2 and all(t<=10 and m<=131072 for t,m in cost)
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=list(results.values()),timing=cost),sort_keys=True));sys.exit(not all(C.values()))
if __name__=="__main__":main()
