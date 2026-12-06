"""Separate J04 physical, chemical and closure evaluator (no native imports)."""
import copy,hashlib,itertools,json,math,sys
from pathlib import Path
from reference_j04 import load_cuts,predict,certificate,units,inventory,CASES
ROOT=Path(__file__).resolve().parents[1]
NEG=set("digest stock drive waste precursor integrity exchange-P exchange-K owner group history cursor vector force fixture".split())
def near(a,b,t=1e-8):
    if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(near(v,b[k],t) for k,v in a.items())
    if isinstance(a,(list,tuple)):return isinstance(b,(list,tuple)) and len(a)==len(b) and all(near(x,y,t) for x,y in zip(a,b))
    if a is None or b is None or isinstance(a,(bool,str)) or isinstance(b,(bool,str)):return a==b
    return type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=t
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def mul(t,a):return [t*x for x in a]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def group(r):return {n:(g["key"],i) for i,g in enumerate(r["recipe"]) for n,_ in g["members"]}
def discrete_valid(r,base):
    return units(r["states"],r["stock"])==units(base["states"],base["stock"]) and inventory(r["states"],r["stock"])==inventory(base["states"],base["stock"]) and all(type(v)==int and v>=0 for v in r["stock"].values()) and all(type(v)==int and v>=0 for o in r["states"].values() for v in (o["E"],o["Q"])) and all(type(v)==int and v>=0 for o in r["states"].values() for n in o["nodes"].values() for v in n.values()) and all(n["fuel"]<=1 and n["integrity"]<=2 for o in r["states"].values() for n in o["nodes"].values())
def mechanical(r,base,dt):
    z=r["physical"];q=base["physical"];g=group(base);t=(r["step"]-base["step"])*dt
    ok=near(z["t"],r["step"]*dt,1e-10) and r["recipe"]==base["recipe"] and r["topology"]==base["topology"] and len(z["bodies"])==len(q["bodies"])
    for n,pos in z["pos"].items():ok &= near(pos,add(q["pos"][n],mul(t,q["bodies"][g[n][1]]["V"])))
    for b,p in zip(z["bodies"],q["bodies"]):
        ok &= near(b,dict(p,C=add(p["C"],mul(t,p["V"])),L=cross(add(p["C"],mul(t,p["V"])),p["P"])+p["I"]*p["w"]))
    co=r["connector"];bc=base["connector"]
    # Material anchors coast with their actual groups; no active tendon.
    aa=add(bc["sites"][0][:2],mul(t,q["bodies"][g["AP"][1]]["V"]))
    bb=add(bc["sites"][1][:2],mul(t,q["bodies"][g["S"][1]]["V"]))
    ok &= co["ntendon"]==0 and co["length"] is None and near(co["U"],0.) and near(co["sites"],[aa+[0.],bb+[0.]]) and near(co["D"],math.dist(aa,bb))
    ok &= all(abs(x)<=1e-8 for x in co["passive"]+co["constraint"]) and near(z["P"],q["P"]) and near(z["L"],q["L"]) and near(z["K"],q["K"])
    ok &= set(z["pos"])==set(q["pos"]) and all(math.dist(a,b)>=.5-1e-8 for a,b in itertools.combinations(z["pos"].values(),2)) and all(ct["dist"]>=-1e-8 for ct in z["contacts"])
    return bool(ok)
def events_ok(actual,expected,pre,kind):
    if len(actual)!=2:return False
    ok=True
    for ev,e in zip(actual,expected):
        owner=e["owner"];p=owner+"P";c=owner+"C";acc=e["accepted"]
        ok &= ev["owner"]==owner and ev["obs"]["touch"]=={p:e["touch"]} and near(ev["obs"]["reserve_J"],.025*pre["states"][owner]["E"])
        geo=ev["geometry"];gap=geo["ports"][p]
        if owner=="A":ok &= near(gap["native"],0. if e["touch"] else .25) and near(gap["geometric"],0. if e["touch"] else .25) and near(geo["relative_speed"][p],0.)
        else:ok &= gap["geometric"]>1e-8
        ok &= len(geo["links"])==1 and geo["links"][0]["edge"]==[p,c] and near(geo["links"][0]["native"],0.) and near(geo["links"][0]["geometric"],0.)
        ok &= ev["intake"]==[[p,acc["intake"]]] and ev["accepted"]==([[p,c]] if acc["transfer"] else []) and ev["converts"]==[[c,acc["convert"]]] and ev["basal"]==acc["basal"]
        ok &= all(k in (p,c) and type(v)==bool for k,v in ev["repairs"]) and any(x==[p,True] for x in ev["repairs"])==acc["repair-p"] and any(x==[c,True] for x in ev["repairs"])==acc["repair-c"]
    return bool(ok)
def check(r,original,sizing):
    dt=r["dt"];kind=r["kind"];orig=original["payload"];before=r["before"];ini=r["initial"];a=before["native"];b=ini["native"];z=a["physical"];q=b["physical"];g=group(a);di=g["donor"][1]
    C1=r["original_sha"]==original["sha256"] and a==orig["native"]["record"] and before["actuator"]==orig["actuator"] and before["remodel"]==orig["remodel"]
    ex=r["exchange"];want=sizing["witness"]["remote" if kind=="remote-wear" else "local"]
    old=z["bodies"][di];new=q["bodies"][di]
    C2=ex["outgoing"]==dict(position=z["pos"]["donor"],body=old) and ex["incoming"]==dict(position=q["pos"]["donor"],body=new) and ex["stock"]==a["stock"]==b["stock"]
    C2 &= near(old["M"],1.) and near(new["M"],1.) and near(sum(x["M"] for x in q["bodies"]),8.) and all(near(z["pos"][n],q["pos"][n],1e-12) for n in z["pos"] if n!="donor") and all(near(x,y,1e-12) for i,(x,y) in enumerate(zip(z["bodies"],q["bodies"])) if i!=di)
    C2 &= near(q["pos"]["donor"],want["center"]) and near(new["V"],want["velocity"]) and near(ex["dP"],want["dP"]) and near(ex["dL"],want["dL"]) and near(ex["dK"],want["dK"])
    C2 &= near(sub(q["P"],z["P"]),ex["dP"]) and near(q["L"]-z["L"],ex["dL"]) and near(q["K"]-z["K"],ex["dK"])
    C2 &= all(a[k]==b[k] for k in ("states","stock","recipe","recipe_t","history","topology","fracture","loss","step")) and before["actuator"]==ini["actuator"] and before["remodel"]==ini["remodel"] and mechanical(b,b,dt)
    pred=predict(b,kind);trace=r["baseline"]["trace"];records=r["baseline"]["records"];steps=round(.24/dt);C2 &= len(trace)==len(records)==steps;C3=True;n=0;last=b;miss=0;terminal=None
    for i,(ev,h) in enumerate(zip(trace,records),1):
        pre=ev["pre"]["native"];post=ev["post"]["native"]
        C2 &= hashlib.sha256(canon(ev)).hexdigest()==h and pre["step"]==post["step"]==b["step"]+i and mechanical(pre,b,dt) and mechanical(post,b,dt)
        C2 &= all(discrete_valid(x,b) for x in (pre,post)) and all(pre[k]==last[k] for k in ("states","stock","fracture"))
        C2 &= all(ev[x]["actuator"]==ini["actuator"] and ev[x]["remodel"]==ini["remodel"] for x in ("pre","post")) and all(abs(x)<=1e-8 for x in ev["actuation"]["applied"]) if "applied" in ev["actuation"] else False
        C2 &= all(x["fracture"][k]==b["fracture"][k] for x in (pre,post) for k in b["fracture"] if k not in ("deficits","rejections")) and all(x["history"]==b["history"] and x["loss"]==b["loss"] for x in (pre,post))
        C2 &= all(x.get("reason") is not None and x["kind"]=="repair" for x in ev["transition"])
        C2 &= abs(.025*(units(post["states"],post["stock"])-units(a["states"],a["stock"]))+post["physical"]["K"]-z["K"]-ex["dK"])<=1e-8
        if post["step"]%round(.02/dt)==0:
            exp=pred["rows"][n];n+=1;miss+=not exp["events"][0]["accepted"]["basal"]
            C3 &= ev["events"] is not None and ev["observation"]["public"]["range_m"] is None and events_ok(ev["events"],exp["events"],pre,kind) and post["states"]==exp["states"] and post["stock"]==exp["stock"]
            if terminal is None and post["states"]["A"]["E"]==0 and post["states"]["A"]["nodes"]["AC"]["integrity"]==0:terminal=n
        else:C3 &= ev["events"] is None and ev["observation"] is None and post["states"]==pre["states"] and post["stock"]==pre["stock"]
        C3 &= post["fracture"]["deficits"]==b["fracture"]["deficits"]+miss
        last=post
    C3 &= n==12 and terminal==pred["terminal_round"] and last["states"]==pred["states"] and last["stock"]==pred["stock"]
    reach=certificate(dict(states=last["states"],stock=last["stock"]),kind)
    C4=True
    cps=r["checkpoints"];C4 &= [x["cut"] for x in cps]==[round(t/dt) for t in (.68,.76)]
    for cp in cps:
        p=cp["checkpoint"]["payload"];nr=p["native"]["record"];k=cp["cut"]-b["step"]-1
        C4 &= all(cp[x] is True for x in ("fresh","native_exact","prefix_equal","suffix_equal","final_equal")) and set(cp["negative"])==NEG and all(v.startswith("continuation checkpoint rejected:") for v in cp["negative"].values())
        C4 &= p["schema"]==4 and p["original_sha"]==original["sha256"] and hashlib.sha256(canon(p)).hexdigest()==cp["checkpoint"]["sha256"] and nr==trace[k]["post"]["native"] and p["rounds"]==[x for x in trace[:k+1] if x["events"] is not None] and p["exchange"]==ex
    C2 &= r["baseline"]["final"]["native"]==last
    return dict(C1=bool(C1),C2=bool(C2),C3=bool(C3),C4=bool(C4),terminal_round=terminal,reach=reach,stock=last["stock"],E=last["states"]["A"]["E"],deficits=miss)
def main():
    raw,replay,archive=sys.argv[1:4];cuts=load_cuts(archive);sizing=json.loads((ROOT.parent/"results/T01-J05-R01/summary.json").read_text())["summary"]["sizing"];rows=[];seen=set()
    with open(raw,"rb") as f:
        for line in f:
            r=json.loads(line);key=(r["dt"],r["kind"]);assert key not in seen;seen.add(key)
            rows.append(dict(dt=r["dt"],kind=r["kind"],**check(r,cuts[r["dt"]],next(x for x in sizing if x["dt"]==r["dt"]))))
    want={(d,k) for d in (.001,.0005) for k in CASES}
    C={k:seen==want and all(r[k] for r in rows) for k in ("C1","C2","C3","C4")};C["C5"]=seen==want and hashlib.file_digest(open(raw,"rb"),"sha256").hexdigest()==hashlib.file_digest(open(replay,"rb"),"sha256").hexdigest()
    print("VERDICT="+json.dumps(dict(criteria=C,rows=rows,pass_all=all(C.values())),sort_keys=True,separators=(",",":")))
    if not all(C.values()):sys.exit(1)
if __name__=="__main__":main()
