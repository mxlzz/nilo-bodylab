import json,math,sys,copy
from pathlib import Path
P=Path(__file__).resolve().parent
def read(p):return [json.loads(l) for l in Path(p).read_text().splitlines()]
def velocity(b,p):
    x,y=p;cx,cy=b["C"];vx,vy=b["V"];w=b["w"];return [vx-w*(y-cy),vy+w*(x-cx)]
def units(states,stock):return 4*(sum(n["fuel"] for s in states.values() for n in s["nodes"].values())+stock["x"])+stock["d"]+sum(s["E"]+s["Q"] for s in states.values())
def check(r,c):
    eps=1e-8;idx=r["indices"];own=r["owners"];di=len(idx);ss=copy.deepcopy(r["initial_states"]);stock=r["initial_stock"].copy();u0=units(ss,stock)
    counts={a:[0,0] for a in idx};history={a:[] for a in idx};physical=True;ref=True;bounds=True
    expected={n["id"]:o["id"] for o in c["organisms"] for n in o["nodes"]}|{"donor":"environment"}
    physical &= own==expected and len(r["rounds"])==c["rounds"] and r["maxP"]<=eps and r["maxL"]<=eps and r["maxK"]<=r["initial"]["K"]+1e-6
    for i,rd in enumerate(r["rounds"],1):
        z=rd["physical"];physical &= abs(z["t"]-.02*i)<=eps
        for a in idx:
            members=[n for n,b in own.items() if b==a];b=z["bodies"][idx[a]];I=.025*len(members)+sum(math.dist(z["pos"][n],b["C"])**2 for n in members)
            physical &= abs(b["M"]-len(members))<=eps and abs(b["I"]-I)<=eps
        physical &= abs(z["bodies"][di]["M"]-1)<=eps
        for ev in rd["events"]:
            a=ev["owner"];s=ss[a];roles=r["roles"][a];touch={};intake=[];accepted=[];converts=[]
            for n in sorted(s["nodes"]):
                if roles[n]!="port":continue
                p=z["pos"][n];dp=z["pos"]["donor"];g=math.dist(p,dp)-.5;vg=math.dist(velocity(z["bodies"][idx[a]],p),velocity(z["bodies"][di],dp));native=ev["geometry"]["ports"][n]["native"]
                # Native distance is instrumented; independent analytic distance verifies it within tolerance.
                ref &= abs(native-g)<=eps and abs(ev["geometry"]["ports"][n]["geometric"]-g)<=eps and abs(ev["geometry"]["relative_speed"][n]-vg)<=eps
                touch[n]=abs(g)<=eps and abs(native)<=eps and vg<=eps
                ok=touch[n] and s["nodes"][n]["integrity"]>0 and not s["nodes"][n]["fuel"] and stock["x"]>0 and stock["d"]>0
                intake.append([n,ok]);history[a].append(ok)
                if ok:s["nodes"][n]["fuel"]=1;stock["x"]-=1;stock["z"]+=1;stock["d"]-=1;s["Q"]+=1;counts[a][0]+=1
            # Frozen fixtures use at most one directed transport edge per organism.
            for p,q in r["links"][a]:
                gap=math.dist(z["pos"][p],z["pos"][q])-.5
                if abs(gap)<=eps and s["nodes"][p]["fuel"]==1 and s["nodes"][q]["fuel"]==0:
                    s["nodes"][p]["fuel"]=0;s["nodes"][q]["fuel"]=1;accepted.append([p,q])
            for n in sorted(s["nodes"]):
                if roles[n]!="converter":continue
                ok=s["nodes"][n]["fuel"]==1 and s["nodes"][n]["integrity"]>0;converts.append([n,ok])
                if ok:s["nodes"][n]["fuel"]=0;s["E"]+=3;s["Q"]+=1
            basal=s["E"]>0
            if basal:s["E"]-=1;s["Q"]+=1;counts[a][1]+=1
            ref &= ev["obs"]["touch"]==touch and ev["intake"]==intake and ev["accepted"]==accepted and ev["converts"]==converts and ev["basal"]==basal and ev["repairs"]==[]
            bounds &= set(ev["obs"])=={"touch","reserve_J"}
        ref &= rd["stock"]==stock and rd["states"]==ss and units(ss,stock)==u0 and stock["x"]+stock["z"]==r["initial_stock"]["x"] and min(stock.values())>=0
        bounds &= all(set(s)=={"nodes","E","Q"} and min(s["E"],s["Q"])>=0 and all(n["fuel"] in (0,1) and n["integrity"]+n["precursor"]+n["waste"]==r["initial_states"][a]["nodes"][k]["integrity"]+r["initial_states"][a]["nodes"][k]["precursor"]+r["initial_states"][a]["nodes"][k]["waste"] for k,n in s["nodes"].items()) for a,s in ss.items())
    ref &= r["stock"]==stock and r["states"]==ss
    id=r["id"];impact=id in ("impact","remote-donor")
    if impact:
        physical &= r["peak"]>eps and r["onset"] is not None and r["impulse"][idx["B"]][0]>.05 and r["impulse"][idx["A"]][0]<0 and r["maxpen"]<=.03
    elif id=="masked":
        # Masked impactor may geometrically overlap B, but no native reaction is allowed.
        physical &= r["peak"]<=eps and r["maxfree"]<=eps
    else:physical &= r["maxfree"]<=eps and r["maxpen"]<=eps
    return dict(physical=bool(physical),reference=bool(ref),boundary=bool(bounds),counts=counts,history=history,E={a:s["E"] for a,s in ss.items()},stock=stock,peak=r["peak"],onset=r["onset"],maxpen=r["maxpen"])
def main():
    raw,replay,tm,tr=sys.argv[1:5];rows=read(raw);cfg={c["id"]:c for c in json.loads((P/"config.json").read_text())}
    results={(r["id"],r["dt"]):check(r,cfg[r["id"]]) for r in rows[1:]};C1=all(x["physical"] for x in results.values());C2=all(x["reference"] and x["boundary"] for x in results.values())
    C3=C4=True
    for dt in (.001,.0005):
        for name,expected,E in [("scarce",{"A":[2,6],"B":[1,3]},{"A":0,"B":0}),("ample",{"A":[6,6],"B":[6,6]},{"A":12,"B":12}),("remote-B",{"A":[3,6],"B":[0,0]},{"A":3,"B":0})]:
            q=results[(name,dt)];C3 &= q["counts"]==expected and q["E"]==E
        a,b=[{k:v for k,v in next(r for r in rows[1:] if r["id"]==n and r["dt"]==dt).items() if k!="id"} for n in ("scarce","reorder")];C3 &= a==b
        i,s,m,r=[results[(n,dt)] for n in ("impact","stationary","masked","remote-donor")]
        C4 &= all(i["history"]["B"][:19]) and i["counts"]["B"][0]<=25 and s["counts"]["B"]==[30,30] and m["counts"]["B"]==[30,30] and s["E"]["B"]==m["E"]["B"]==60 and r["counts"]["B"]==[0,0] and i["counts"]["A"][0]==0
    source=(P/"run.py").read_text();C5=len(results)==16 and 'c["id"]' in source and source.count('c["id"]')==1 and all(x["boundary"] for x in results.values()) and "v.react(" in source and "m.geom_margin[:]=1e-8" in source
    C6=Path(raw).read_bytes()==Path(replay).read_bytes();C7=all(float(Path(p).read_text().split()[0])<=10 and int(Path(p).read_text().split()[1])<=131072 for p in (tm,tr))
    verdict={f"C{i}":bool(x) for i,x in enumerate((C1,C2,C3,C4,C5,C6,C7),1)}
    print("VERDICT="+json.dumps(dict(criteria=verdict,cases=[dict(id=k[0],dt=k[1],**v) for k,v in results.items()]),sort_keys=True))
    return 0 if all(verdict.values()) else 1
if __name__=="__main__":sys.exit(main())
