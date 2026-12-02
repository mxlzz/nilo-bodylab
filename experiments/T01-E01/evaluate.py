"""Independent scalar reference for the frozen T01-E01 fixture.
No import of runtime, driver, native solver, or physiological implementation.
"""
import base64,hashlib,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
TOL=1e-8
def near(a,b):
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):
        return len(a)==len(b) and all(near(x,y) for x,y in zip(a,b))
    if a is None or b is None:return a is b
    return math.isfinite(a) and math.isfinite(b) and abs(a-b)<=TOL
def sha(p):
    with open(p,"rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def reference(c,dt):
    f=c["fracture"];u=f["u"];D=.85;rest=.85;connected=True;prec=f["precursor"];waste=0;sink=0.;broken=None;reject={};deficits=0
    E=c["organisms"][0]["E"];Q=0;n=0;rows=[];events=[];rounds=[];history=[]
    def sample(i):
        return dict(step=i,D=D,u=u,rest=rest,connected=connected,U=2*(D-rest)**2 if connected else 0.,force=4*(D-rest) if connected else 0.,K=u*u/3,sink=sink,material=[49-f["precursor"],prec,int(connected),waste],broken=broken,rejections=dict(reject),deficits=deficits,A=[E,Q],B=[2*n,3*n],stock=dict(x=100-n,z=n,d=100-n))
    initial=sample(0)
    for i in range(1,round(.4/dt)+1):
        if connected:u-=6*(D-rest)*dt
        D+=u*dt
        if i%round(.02/dt)==0:
            basal=E>0;n+=1
            if basal:E-=1;Q+=1
            else:deficits+=1
            rounds.append((i,basal))
        pre=sample(i)
        if connected and pre["U"]>=f["threshold"]:
            connected=False;broken=i;waste+=1;sink+=pre["U"];reject={}
            history.append(dict(kind="fracture",step=i,rest=rest,energy=pre["U"]))
            events.append((i,"fracture",None))
        due=(f["mode"]=="local" and broken is not None and i-broken>=round(.02/dt)) or (f["mode"]=="scheduled" and i in (round(.206/dt),round(.306/dt)))
        if not connected and due:
            reason="reach" if D>.96 else "precursor" if prec<1 else "reserve" if E<2 else None
            if reason is None:
                connected=True;rest=D;prec-=1;E-=2;Q+=2
                history.append(dict(kind="repair",step=i,rest=D,energy=.05));events.append((i,"repair",None))
            else:
                count=reject.get(reason,0);reject[reason]=count+1
                if count==0 or f["mode"]=="scheduled":events.append((i,"repair",reason))
        rows.append((pre,sample(i)))
    return initial,rows,events,rounds,history
def check_sample(a,r,dt):
    q=a["connector"];b=a["bodies"];D=r["D"];u=r["u"];yc=-1.6/3+D/3;ys=-1.6/3-2*D/3
    # Independent physical group order: A, B, donor, satellite.
    P=[[0,2*u/3],[0,0],[0,0],[0,-2*u/3]];C=[[0,yc],[1.25,0],[.5,0],[0,ys]]
    V=[[0,u/3],[0,0],[0,0],[0,-2*u/3]]
    positions={"AP":[0,yc+.25],"AC":[0,yc-.25],"BP":[1,0],"BC":[1.5,0],"donor":[.5,0],"S":[0,ys]}
    F=r["force"];force=[0,-F,0,0,0,0,0,0,0,0,F,0]
    physical=(a["step"]==r["step"] and near(a["t"],r["step"]*dt) and set(a["pos"])==set(positions) and all(near(a["pos"][k],p) for k,p in positions.items()) and len(b)==4 and all(near(x["M"],m) and near(x["C"],c) and near(x["V"],v) and near(x["P"],p) and near(x["I"],I) and near(x["angle"],0) and near(x["w"],0) and near(x["L"],0) and near(x["K"],.5*m*(v[0]**2+v[1]**2)) for x,m,c,v,p,I in zip(b,[2,2,1,1],C,V,P,[.175,.175,.025,.025])) and near(a["K"],r["K"]) and near(a["P"],[0,0]) and near(a["L"],0) and near(q["D"],D) and q["ntendon"]==int(r["connected"]) and near(q["length"],D if r["connected"] else None) and near(q["U"],r["U"]) and near(q["passive"],force) and near(q["constraint"],[0]*12) and all(ct["dist"]>=-TOL for ct in a["contacts"]))
    keys=list(positions)
    physical &= all(math.dist(a["pos"][x],a["pos"][y])>=.5-TOL for j,x in enumerate(keys) for y in keys[j+1:])
    structural=(a["owner"]==("A" if r["connected"] else "environment") and a["inert"]==r["connected"] and a["connected"]==r["connected"] and near(a["rest"],r["rest"]) and a["material"]==r["material"] and sum(a["material"])==50 and a["broken"]==r["broken"] and a["rejections"]==r["rejections"] and a["sat_inventory"]==(dict(fuel=0,integrity=0,precursor=0,waste=0) if r["connected"] else None))
    physiological=(a["A"]==r["A"] and a["B"]==r["B"] and a["stock"]==r["stock"] and a["fuel"]==0 and a["deficits"]==r["deficits"] and near(a["sink"],r["sink"]))
    return physical,structural,physiological
def project_record(r):
    z=r["physical"];f=r["fracture"]
    return dict(step=r["step"],t=z["t"],pos=z["pos"],bodies=z["bodies"],P=z["P"],L=z["L"],K=z["K"],contacts=z["contacts"],connector=r["connector"],owner=r["topology"]["owners"]["S"],inert="S" in r["topology"]["roles"]["A"],sat_inventory=r["states"]["A"]["nodes"].get("S"),connected=f["connected"],rest=f["rest"],sink=f["sink"],material=[f[k] for k in ("bulk_units","precursor","link","waste")],broken=f["broken"],rejections=f["rejections"],deficits=f["deficits"],A=[r["states"]["A"][k] for k in ("E","Q")],B=[r["states"]["B"][k] for k in ("E","Q")],stock=r["stock"],fuel=sum(n["fuel"] for s in r["states"].values() for n in s["nodes"].values()))
def check_transaction(tx):
    a,b=tx["pre"],tx["post"];p,z=a["physical"],b["physical"];f,g=a["fracture"],b["fracture"]
    ok=p["t"]==z["t"] and all(near(p["pos"][n],z["pos"][n]) for n in p["pos"]) and all(near(x[k],y[k]) for x,y in zip(p["bodies"],z["bodies"]) for k in ("M","I","C","V","w","K","P","L","angle")) and a["stock"]==b["stock"] and a["states"]["B"]==b["states"]["B"]
    if tx["kind"]=="fracture":
        ok &= f["connected"] and not g["connected"] and near(g["sink"]-f["sink"],a["connector"]["U"]) and b["connector"]["ntendon"]==0 and a["states"]["A"]["E"]==b["states"]["A"]["E"] and a["states"]["A"]["Q"]==b["states"]["A"]["Q"] and f["link"]==1 and g["link"]==0 and g["waste"]==f["waste"]+1 and g["precursor"]==f["precursor"]
    elif tx["reason"] is None:
        ok &= not f["connected"] and g["connected"] and b["connector"]["ntendon"]==1 and near(b["connector"]["passive"],[0]*12) and near(b["connector"]["U"],0) and near(g["rest"],a["connector"]["D"]) and b["states"]["A"]["E"]==a["states"]["A"]["E"]-2 and b["states"]["A"]["Q"]==a["states"]["A"]["Q"]+2 and g["precursor"]==f["precursor"]-1 and g["link"]==1 and g["waste"]==f["waste"]
    else:
        ok &= all(a[k]==b[k] for k in a if k!="fracture") and all(f[k]==g[k] for k in f if k!="rejections") and g["rejections"][tx["reason"]]==f["rejections"].get(tx["reason"],0)+1
    return bool(ok)
def check_round(rd,expected):
    i,basal=expected;a=rd["pre"];b=rd["after_react"];ev=rd["events"]
    # No wear, stationary B with one local intake, transport and conversion; moving A no intake.
    ok=rd["step"]==i and len(ev)==2 and [x["owner"] for x in ev]==["A","B"]
    for x,owner,port,converter,touch,want_basal in zip(ev,("A","B"),("AP","BP"),("AC","BC"),(False,True),(basal,True)):
        old=a["states"][owner];new=b["states"][owner]
        ok &= x["obs"]["touch"]=={port:touch} and near(x["obs"]["reserve_J"],.025*old["E"]) and x["intake"]==[[port,touch]] and x["accepted"]==([[port,converter]] if touch else []) and x["converts"]==[[converter,touch]] and x["basal"]==want_basal and x["repairs"]==[] and old["nodes"]==new["nodes"] and new["E"]==old["E"]+3*int(touch)-int(want_basal) and new["Q"]==old["Q"]+2*int(touch)+int(want_basal)
        ok &= near(x["geometry"]["links"][0]["native"],0) and near(x["geometry"]["links"][0]["geometric"],0)
        if touch:ok &= near(x["geometry"]["ports"][port]["native"],0) and near(x["geometry"]["ports"][port]["geometric"],0) and near(x["geometry"]["relative_speed"][port],0)
    return bool(ok and b["stock"]==dict(x=a["stock"]["x"]-1,d=a["stock"]["d"]-1,z=a["stock"]["z"]+1) and a["physical"]==b["physical"] and a["vector"]==b["vector"])
def check(row,c):
    dt=row["dt"];b=row["baseline"];initial,expected,events,rounds,history=reference(c,dt)
    C={f"C{i}":True for i in range(1,6)}
    C["C1"] &= len(b["trace"])==len(expected)==len(b["records"])
    p,s,f=check_sample(project_record(row["initial"]),initial,dt);C["C1"] &= p;C["C2"] &= s;C["C3"] &= f
    maxE=0.;maxD=0.;maxu=0.;elastic=False
    for pair,(pr,po) in zip(b["trace"],expected):
        for key,r in (("pre",pr),("post",po)):
            a=pair[key];p,s,f=check_sample(a,r,dt);C["C1"] &= p;C["C2"] &= s;C["C3"] &= f
            maxD=max(maxD,abs(a["connector"]["D"]-r["D"]));maxu=max(maxu,abs(a["bodies"][0]["V"][1]-a["bodies"][3]["V"][1]-r["u"]))
            units=4*(a["stock"]["x"]+a["fuel"])+a["stock"]["d"]+sum(a["A"])+sum(a["B"])
            residual=.025*(units-(500+initial["A"][0]))+a["K"]+a["connector"]["U"]+a["sink"]-initial["K"]
            maxE=max(maxE,abs(residual));elastic |= a["connector"]["U"]>1e-12
    tx=b["transactions"]
    C["C2"] &= [(t["step"],t["kind"],t.get("reason")) for t in tx]==events and all(check_transaction(t) for t in tx)
    actual_history=b["final"]["fracture"]["history"]
    C["C2"] &= len(actual_history)==len(history) and all(x["kind"]==y["kind"] and x["step"]==y["step"] and near(x["rest"],y["rest"]) and near(x["energy"],y["energy"]) for x,y in zip(actual_history,history))
    C["C3"] &= len(b["rounds"])==len(rounds)==20 and all(check_round(rd,ex) for rd,ex in zip(b["rounds"],rounds)) and maxE<=dt
    cp=row["checkpoint"]["payload"];cr=cp["record"];cut=round(.2/dt);at=expected[cut-1][1]
    C["C5"] &= all(check_sample(project_record(cr),at,dt))
    C["C5"] &= all(row[k] for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal")) and len(row["negative"])==7 and all(v.startswith("checkpoint rejected:") for v in row["negative"].values()) and cr["step"]==cut and near(cr["physical"]["t"],.2) and cr["fracture"]["connected"]==at["connected"] and near(cr["fracture"]["rest"],at["rest"]) and cr["fracture"]["broken"]==at["broken"] and cp["core"]=="4.0.1" and cp["numpy"]=="2.3.5" and cp["size"]*8==len(base64.b64decode(cr["vector"])) and hashlib.sha256(canon(cp)).hexdigest()==row["checkpoint"]["sha256"] and all(sha(ROOT/p)==v for p,v in cp["sources"].items())
    last=b["trace"][-1]["post"]
    return dict(id=row["id"],dt=dt,criteria={k:bool(v) for k,v in C.items()},maxE=maxE,maxD=maxD,maxu=maxu,elastic=elastic,events=[(t["step"],t["kind"],t.get("reason")) for t in tx],connected=last["connected"],deficits=last["deficits"],paid=c["fracture"]["precursor"]-last["material"][1],u=last["bodies"][0]["V"][1]-last["bodies"][3]["V"][1],force=abs(last["connector"]["passive"][1]))
def contrast(by,dt):
    def s(id):return by[(id,dt)]
    def first(id,kind):return next((i*dt for i,k,r in s(id)["events"] if k==kind and r is None),None)
    a=s("nominal-local");o=s("nominal-off");sl=first("slow-local","repair");ss=first("slow-scheduled","repair");fast=s("fast-local");fs=s("fast-scheduled");sc=s("scarce-local");scs=s("scarce-scheduled")
    ok=a["connected"] and a["force"]>.1 and o["u"]-a["u"]>=.02 and not o["connected"] and sl is not None and ss is not None and ss-sl>=.04 and fast["paid"]==1 and not fast["connected"] and not fs["connected"] and fs["paid"]==0 and not s("fast-off")["connected"] and sc["deficits"]==2 and scs["deficits"]==0 and not sc["connected"] and not scs["connected"]
    for id,reason in (("dry-local","precursor"),("empty-local","reserve")):
        ok &= any(k=="repair" and r==reason for _,k,r in s(id)["events"]) and s(id)["paid"]==0 and not s(id)["connected"]
    for id in ("low-load-local","tough-local"):ok &= s(id)["events"]==[] and s(id)["connected"]
    return bool(ok)
def main():
    raw,replay,tm,tr,regression=sys.argv[1:6]
    cfg={c["id"]:c for c in json.loads((HERE/"config.json").read_text())}
    with open(raw) as stream:summary=[check(r,cfg[r["id"]]) for r in map(json.loads,stream)]
    by={(s["id"],s["dt"]):s for s in summary};C={f"C{i}":all(s["criteria"][f"C{i}"] for s in summary) for i in range(1,6)}
    full=len(summary)==len(by)==28 and set(by)=={(id,dt) for id in cfg for dt in (.001,.0005)}
    C["C4"]=full and all(contrast(by,dt) for dt in (.001,.0005))
    C["C3"] &= full and all(not by[(id,.001)]["elastic"] or by[(id,.0005)]["maxE"]<=.75*by[(id,.001)]["maxE"] for id in cfg)
    C["C6"]=json.loads(Path(regression).read_text())["pass_all"] is True
    C["C7"]=full and sha(raw)==sha(replay) and all(float(Path(p).read_text().split()[0])<=60 and int(Path(p).read_text().split()[1])<=262144 for p in (tm,tr))
    C={k:bool(v) for k,v in C.items()};print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,raw_sha256=sha(raw),replay_sha256=sha(replay)),sort_keys=True));return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
