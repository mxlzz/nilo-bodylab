import base64,gzip,hashlib,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;REPO=ROOT.parent
eps=1e-8
def near(a,b,t=eps):
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    return abs(a-b)<=t
def center(pts):return [sum(p[i] for p in pts)/len(pts) for i in (0,1)]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def group(r,key):return r["physical"]["bodies"][[g["key"] for g in r["recipe"]].index(key)]
def point(r,key,n):
    b=group(r,key);p=r["physical"]["pos"][n];dx,dy=[p[i]-b["C"][i] for i in (0,1)]
    return [b["V"][0]-b["w"]*dy,b["V"][1]+b["w"]*dx]
def units(r):return 4*(sum(n["fuel"] for s in r["states"].values() for n in s["nodes"].values())+r["stock"]["x"])+r["stock"]["d"]+sum(s["E"]+s["Q"] for s in r["states"].values())
def physical(r):
    z=r["physical"];ok=len(z["pos"])==7 and len(r["topology"]["owners"])==7 and sum(b["M"] for b in z["bodies"])==7
    for g,b in zip(r["recipe"],z["bodies"]):
        ns=[n for n,_ in g["members"]];pts=[z["pos"][n] for n in ns];C=center(pts);I=.025*len(pts)+sum(math.dist(p,C)**2 for p in pts)
        ok &= near(b["M"],len(ns)) and near(b["C"],C) and near(b["I"],I)
    return bool(ok)
def check_react(rd):
    pre=rd["pre"];post=rd["after_react"];stock=pre["stock"].copy();states=json.loads(json.dumps(pre["states"]));ok=True;counts={}
    for e in rd["events"]:
        a=e["owner"];s=states[a];roles=pre["topology"]["roles"][a];links=pre["topology"]["links"][a];touch={};intake=[];converts=[];accepted=[];counts[a]=0
        for n in sorted(s["nodes"]):
            if roles[n]!="port":continue
            g=math.dist(pre["physical"]["pos"][n],pre["physical"]["pos"]["donor"])-.5;speed=math.dist(point(pre,a,n),point(pre,"donor","donor"))
            native=e["geometry"]["ports"][n]["native"];ok &= near(g,native) and near(g,e["geometry"]["ports"][n]["geometric"]) and near(speed,e["geometry"]["relative_speed"][n])
            touch[n]=abs(g)<=eps and abs(native)<=eps and speed<=eps
            yes=touch[n] and s["nodes"][n]["integrity"]>0 and s["nodes"][n]["fuel"]==0 and stock["x"]>0 and stock["d"]>0
            intake.append([n,yes])
            if yes:s["nodes"][n]["fuel"]=1;stock["x"]-=1;stock["z"]+=1;stock["d"]-=1;s["Q"]+=1;counts[a]+=1
        for p,q in links:
            if abs(math.dist(pre["physical"]["pos"][p],pre["physical"]["pos"][q])-.5)<=eps and s["nodes"][p]["fuel"]==1 and s["nodes"][q]["fuel"]==0:s["nodes"][p]["fuel"]=0;s["nodes"][q]["fuel"]=1;accepted.append([p,q])
        for n in sorted(s["nodes"]):
            if roles[n]!="converter":continue
            yes=s["nodes"][n]["fuel"]==1 and s["nodes"][n]["integrity"]>0;converts.append([n,yes])
            if yes:s["nodes"][n]["fuel"]=0;s["E"]+=3;s["Q"]+=1
        basal=s["E"]>0
        if basal:s["E"]-=1;s["Q"]+=1
        ok &= e["obs"]=={"touch":touch,"reserve_J":.025*pre["states"][a]["E"]} and e["intake"]==intake and e["accepted"]==accepted and e["converts"]==converts and e["basal"]==basal and e["repairs"]==[]
    return bool(ok and stock==post["stock"] and states==post["states"] and pre["vector"]==post["vector"] and pre["topology"]==post["topology"] and units(pre)==units(post)),counts
def check_growth(g):
    pre=g["pre"];post=g["post"];q=g["request"];a,n,r=q["owner"],q["anchor"],q["raw"];p=pre["physical"];z=post["physical"]
    if not g["accepted"]:return pre==post,pre==post
    ns=[x for x,o in post["topology"]["owners"].items() if o==a];pts=[p["pos"][x] for x in ns];C=center(pts);I=.025*len(ns)+sum(math.dist(x,C)**2 for x in pts)
    b1=group(pre,a);b2=group(pre,"raw:"+r);b=group(post,a);P=[b1["P"][i]+b2["P"][i] for i in (0,1)];L=b1["L"]+b2["L"];V=[x/len(ns) for x in P];w=(L-cross(C,P))/I
    gap=math.dist(p["pos"][n],p["pos"][r])-.5
    loss=b1["K"]+b2["K"]-(.5*len(ns)*sum(x*x for x in V)+.5*I*w*w)
    ok=abs(gap)<=eps and abs(g["gap"]["native"])<=eps and g["unrelated_force"]<=eps and near(b["M"],len(ns)) and near(b["I"],I) and near(b["C"],C) and near(b["V"],V) and near(b["w"],w) and near(p["P"],z["P"]) and near(p["L"],z["L"]) and p["t"]==z["t"] and set(p["pos"])==set(z["pos"]) and all(near(p["pos"][x],z["pos"][x]) for x in p["pos"]) and near(g["loss"],loss) and loss>=-1e-12
    for k in [j["key"] for j in pre["recipe"] if j["key"] not in (a,"raw:"+r)]:
        before=group(pre,k);after=group(post,k)
        ok &= all(near(before[f],after[f]) for f in ("M","I","C","V","w","P","L","K"))
        ok &= all(near(point(pre,k,x),point(post,k,x)) for x,_ in next(j["members"] for j in pre["recipe"] if j["key"]==k))
    own=pre["topology"]["owners"].copy();own[r]=a;states=json.loads(json.dumps(pre["states"]));states[a]["nodes"][r]=dict(fuel=0,integrity=0,precursor=0,waste=0);states[a]["E"]-=2;states[a]["Q"]+=2
    ledger=post["topology"]["owners"]==own and states==post["states"] and pre["stock"]==post["stock"] and units(pre)==units(post) and near(post["loss"]-pre["loss"],loss) and near(.025*units(pre)+p["K"]+pre["loss"],.025*units(post)+z["K"]+post["loss"])
    return bool(ok),bool(ledger)
def main():
    raw,replay,tm,tr=sys.argv[1:5];rows=[json.loads(x) for x in Path(raw).read_text().splitlines()];C={f"C{i}":True for i in range(1,8)};summary=[]
    cfg={c["id"]:c for c in json.loads((HERE/"config.json").read_text())}
    expected={"repeated":([True,True],[None,None],4,8,22),"fixed":([False,False],["disabled","disabled"],2,12,18),"energy-limited":([True,False],[None,"energy"],3,0,3),"remote":([False,True],["remote",None],3,10,20),"duplicate":([True,False],[None,"owned"],3,10,20),"approach":([True],[None],3,None,None)}
    prior=REPO/"results/T01-A02";prior_hash=hashlib.sha256(gzip.decompress(base64.b64decode((prior/"raw.jsonl.gz.b64").read_bytes()))).hexdigest()
    C["C5"] &= prior_hash==json.loads((prior/"manifest.json").read_text())["raw_sha256"]
    for r in rows:
        b=r["baseline"];final=b["final"];initial=r["initial"];counts={"A":0,"B":0};events=[];c=cfg[r["id"]]
        C["C1"] &= physical(initial) and physical(final) and b["maxP"]<=eps and b["maxL"]<=eps and near(final["physical"]["t"],.12)
        C["C2"] &= b["maxE"]<=eps and units(initial)==units(final)
        for rd in b["rounds"]:
            good,cnt=check_react(rd);C["C2"] &= good;C["C1"] &= physical(rd["pre"]) and physical(rd["post"])
            for a,n in cnt.items():counts[a]+=n
            for g in rd["growth"]:
                a,l=check_growth(g);C["C1"] &= a;C["C2"] &= l;events.append(g)
        want,reasons,M,E,Q=expected[r["id"]];A=final["states"]["A"];B=final["states"]["B"]
        C["C3"] &= [g["accepted"] for g in events]==want and [g["reason"] for g in events]==reasons and near(group(final,"A")["M"],M) and (E is None or A["E"]==E) and (Q is None or A["Q"]==Q) and near(group(final,"B")["M"],2)
        if r["id"]=="approach" and events[0]["accepted"]:
            g=events[0];C["C1"] &= g["loss"]>0 and near(group(g["post"],"A")["V"],[.1,-1/30]) and near(group(g["post"],"A")["w"],-.0408163265306) and near(group(g["post"],"A")["I"],.4083333333333)
            C["C3"] &= counts["B"]==6 and b["rounds"][0]["events"][0]["intake"]==[["AP",True]]
        elif r["id"]!="energy-limited":C["C3"] &= counts=={"A":6,"B":6} and B["E"]==12 and final["stock"]=={"x":0,"z":12,"d":0}
        else:C["C3"] &= counts=={"A":0,"B":0} and B["E"]==0
        cp=r["checkpoint"]["payload"];rec=cp["record"]
        C["C4"] &= all(r[k] for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal")) and r["baseline_digest"]==r["restored_digest"] and near(rec["physical"]["t"],.04) and len(r["negative"])==6 and all(x.startswith("checkpoint rejected:") for x in r["negative"].values()) and len(rec["history"])==int(want[0])
        C["C5"] &= cp["core"]=="4.0.1" and cp["numpy"]=="2.3.5" and all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in cp["sources"].items()) and cp["mask"]>0 and cp["size"]*8==len(base64.b64decode(rec["vector"]))
        summary.append(dict(id=r["id"],dt=r["dt"],events=[g["accepted"] for g in events],reasons=[g["reason"] for g in events],mass=group(final,"A")["M"],I=group(final,"A")["I"],E=A["E"],Q=A["Q"],B_E=B["E"],counts=counts,loss=final["loss"],maxP=b["maxP"],maxL=b["maxL"],maxE=b["maxE"],checkpoint_nodes=len(rec["states"]["A"]["nodes"]),fresh=r["fresh"],exact=r["native_exact"],replay=r["all_equal"]))
    source=(HERE/"runtime.py").read_text();C["C5"] &= 'm.geom_margin[:]=0.;m.geom_gap[:]=1e-8' in source and 'c["id"]' not in source
    C["C6"]=len(rows)==12 and Path(raw).read_bytes()==Path(replay).read_bytes()
    C["C7"]=all(float(Path(p).read_text().split()[0])<=30 and int(Path(p).read_text().split()[1])<=262144 for p in (tm,tr))
    C={k:bool(v) for k,v in C.items()};print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,prior_hash=prior_hash),sort_keys=True));return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
