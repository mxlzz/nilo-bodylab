"""J02 scalar evaluator, stdlib only; frozen E01 physiology predicate, no native imports."""
import base64,copy,hashlib,importlib.util,itertools,json,math,sys
from pathlib import Path
from fixture import cases
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location("e01_eval",ROOT/"T01-E01/evaluate.py")
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
near=e.near
NEG=set("digest owner duplicate-member wrong-group anchor-offset altered-rest growth-history cursor growth-cost loss negative-reserve negative-escrow truncated-vector nonzero-force fixture-hash".split())
WANTS={"attached-grow":"accept","attached-fixed":"disabled","attached-inelastic":"accept","detached-grow":"accept","detached-fixed":"disabled","remote":"remote","scarce":"reserve","wrong-group":"wrong-group","active":"active"}

def reference(c,dt):
    # Absolute coordinates rather than parent COM-relative state; no native code.
    E0=next(o["E"] for o in c["body"]["organisms"] if o["id"]=="A")
    p0=c["body"]["fracture"]["precursor"];prec=p0
    raw=c["body"]["raw"][0];R0=raw["p"][1];vr=raw["velocity"][1]
    y,ys,v,w=0.,-1.1,.4/3,-.8/3
    grown=False;connected=True;rest=.85;broken=None;waste=0;sink=loss=0.;rejections={};deficits=0
    E=E0-4;Q=0;n=0;esc=.1;heat=work=0.;phase="active"
    fh=[];gh=[];events=[];grows=[];rows=[];rounds=[]
    def act():return dict(reason=None,command=1,debit=4,phase=phase,escrow=esc,heat=heat,work=work)
    def sample(i):
        D=y-.25-ys;U=2*(D-rest)**2 if connected else 0.
        return dict(step=i,y=y,ys=ys,v=v,w=w,R=y+.5 if grown else R0+vr*i*dt,vr=vr,grown=grown,connected=connected,rest=rest,D=D,U=U,
            force=4*(D-rest) if connected else 0.,E=E,Q=Q,B=[2*n,3*n],stock=dict(x=100-n,z=n,d=100-n),
            precursor=prec,waste=waste,sink=sink,broken=broken,deficits=deficits,rejections=dict(rejections),loss=loss,fh=copy.deepcopy(fh),gh=copy.deepcopy(gh))
    initial=sample(0);a0=act()
    for i in range(1,round(.24/dt)+1):
        F=1. if i<=round(.06/dt) else 0.
        D=y-.25-ys;f=4*(D-rest) if connected else 0.
        v+=(F-f)*dt/(3 if grown else 2);w-=(F-f)*dt
        y+=v*dt;ys+=w*dt
        D1=y-.25-ys;W=F*(D1-D);work+=W;esc-=2*W;heat+=W
        if i==round(.06/dt):heat+=esc;esc=0.;phase="settled"
        before=sample(i)
        if i%round(.02/dt)==0:
            basal=E>0;n+=1
            if basal:E-=1;Q+=1
            else:deficits+=1
            rounds.append((i,basal,before,sample(i)))
        if connected and 2*(D1-rest)**2>=.01:
            U=2*(D1-rest)**2;sink+=U;connected=False;broken=i;waste+=1;rejections={}
            fh.append(dict(kind="fracture",step=i,rest=rest,energy=U));events.append((i,"fracture",None))
        if not connected and i-broken>=round(.02/dt):
            reason="reach" if D1>.96 else "precursor" if prec<1 else "reserve" if E<2 else None
            if reason is None:
                connected=True;rest=D1;prec-=1;E-=2;Q+=2
                fh.append(dict(kind="repair",step=i,rest=rest,energy=.05));events.append((i,"repair",None))
            else:
                count=rejections.get(reason,0);rejections[reason]=count+1
                if count==0:events.append((i,"repair",reason))
        if i==round(c["growth"]["time"]/dt):
            why=WANTS[c["id"]];grows.append((i,why))
            if why=="accept":
                loss=(v-vr)**2/3;v=(2*v+vr)/3;grown=True;E-=2;Q+=2
                gh.append(dict(step=i,owner="A",anchor="AP",raw="R"))
                if c["id"]=="attached-grow":grows.append((i,"owned"))
        rows.append(dict(pre=before,post=sample(i),act=act(),F=F,W=W))
    return initial,a0,rows,events,grows,rounds

def expected_groups(q):
    g=[("A",3 if q["grown"] else 2,[0,q["y"] if q["grown"] else q["y"]-.25],q["v"],.575 if q["grown"] else .175),
       ("B",2,[1.25,0],0,.175)]
    if not q["grown"]:g.append(("raw:R",1,[0,q["R"]],q["vr"],.025))
    return g+[("donor",1,[.5,0],0,.025),("A:satellite",1,[0,q["ys"]],q["w"],.025)]

def mechanics(r,q,dt):
    z=r["physical"];co=r["connector"];g=expected_groups(q)
    pos=dict(AP=[0,q["y"]],AC=[0,q["y"]-.5],BP=[1,0],BC=[1.5,0],R=[0,q["R"]],donor=[.5,0],S=[0,q["ys"]])
    force=[v for k,*_ in g for v in (0,-q["force"] if k=="A" else q["force"] if k=="A:satellite" else 0,0)]
    ok=r["step"]==q["step"] and near(z["t"],q["step"]*dt) and set(z["pos"])==set(pos) and all(near(z["pos"][k],p) for k,p in pos.items())
    ok &= len(z["bodies"])==len(g) and all(near(b["M"],m) and near(b["C"],C) and near(b["I"],I) and near(b["V"],[0,v]) and near(b["P"],[0,m*v]) and near(b["K"],.5*m*v*v) and near(b["w"],0) and near(b["angle"],0) and near(b["L"],0) for b,(_,m,C,v,I) in zip(z["bodies"],g))
    ok &= near(z["P"],[0,sum(m*v for _,m,_,v,_ in g)]) and near(z["L"],0) and near(z["K"],sum(.5*m*v*v for _,m,_,v,_ in g))
    ok &= near(co["sites"],[[0,q["y"]-.25,0],[0,q["ys"],0]]) and near(co["D"],q["D"]) and co["ntendon"]==int(q["connected"]) and near(co["length"],q["D"] if q["connected"] else None) and near(co["U"],q["U"]) and near(co["passive"],force) and near(co["constraint"],[0]*len(force))
    ok &= all(ct["dist"]>=-1e-8 for ct in z["contacts"]) and all(math.dist(z["pos"][a],z["pos"][b])>=.5-1e-8 for a,b in itertools.combinations(pos,2))
    return bool(ok)

def ledger(r,q,c):
    f=r["fracture"];top=r["topology"];st=r["states"];p0=c["body"]["fracture"]["precursor"]
    owners=dict(AP="A",AC="A",BP="B",BC="B",donor="environment",S="A" if q["connected"] else "environment",R="A" if q["grown"] else "environment")
    roles=dict(A=dict(AP="port",AC="converter"),B=dict(BP="port",BC="converter"))
    if q["connected"]:roles["A"]["S"]="inert"
    if q["grown"]:roles["A"]["R"]="inert"
    edges=dict(A=[["AC","AP"]]+([["AP","R"]] if q["grown"] else []),B=[["BC","BP"]])
    links=dict(A=[["AP","AC"]],B=[["BP","BC"]])
    nodes={a:{n:dict(fuel=0,integrity=0 if role=="inert" else 2,precursor=0 if role=="inert" else 2,waste=0) for n,role in rr.items()} for a,rr in roles.items()}
    structural=top==dict(owners=owners,roles=roles,edges=edges,links=links) and r["history"]==q["gh"] and near(r["loss"],q["loss"])
    structural &= f["connected"]==q["connected"] and near(f["rest"],q["rest"]) and f["broken"]==q["broken"] and f["rejections"]==q["rejections"] and [f[k] for k in ("bulk_units","precursor","link","waste")]==[49-p0,q["precursor"],int(q["connected"]),q["waste"]] and sum(f[k] for k in ("bulk_units","precursor","link","waste"))==50
    structural &= len(f["history"])==len(q["fh"]) and all(x["kind"]==y["kind"] and x["step"]==y["step"] and near(x["rest"],y["rest"]) and near(x["energy"],y["energy"]) for x,y in zip(f["history"],q["fh"]))
    physiology=st==dict(A=dict(nodes=nodes["A"],E=q["E"],Q=q["Q"]),B=dict(nodes=nodes["B"],E=q["B"][0],Q=q["B"][1])) and r["stock"]==q["stock"] and f["deficits"]==q["deficits"] and near(f["sink"],q["sink"])
    return bool(structural),bool(physiology)

def actuator(a,b):
    return set(a)==set(b) and all(a[k]==b[k] for k in ("reason","command","debit","phase")) and all(near(a[k],b[k]) and a[k]>=0 for k in ("escrow","heat","work"))

def close(a,b):return abs(a-b)<=1e-12
def vecclose(a,b):return len(a)==len(b) and all(close(x,y) for x,y in zip(a,b))

def transaction(t):
    a,b=t["pre"],t["post"];p,z=a["physical"],b["physical"]
    if not t["accepted"]:return a==b
    part=lambda r:{g["key"]:sorted(n for n,_ in g["members"]) for g in r["recipe"]}
    u,v=part(a),part(b)
    if u.get("A")!=["AC","AP"] or u.get("raw:R")!=["R"] or v.get("A")!=["AC","AP","R"] or set(v)!=set(u)-{"raw:R"} or any(u[k]!=v[k] for k in v if k!="A"):return False
    ba=p["bodies"][0];br=p["bodies"][2];bb=z["bodies"][0]
    expect=sum((x-y)**2 for x,y in zip(ba["V"],br["V"]))/3
    ok=vecclose(p["P"],z["P"]) and close(p["L"],z["L"]) and p["t"]==z["t"] and all(vecclose(p["pos"][k],z["pos"][k]) for k in p["pos"])
    ok &= close(bb["M"],3) and close(bb["I"],.575) and vecclose(bb["P"],[x+y for x,y in zip(ba["P"],br["P"])]) and close(bb["L"],ba["L"]+br["L"]) and close(bb["C"][1]-ba["C"][1],.25)
    ok &= close(t["loss"],expect) and close(p["K"]-z["K"],t["loss"]) and close(b["loss"]-a["loss"],t["loss"]) and t["loss"]>=-1e-12
    ok &= all(vecclose(x,y) for x,y in zip(a["connector"]["sites"],b["connector"]["sites"])) and close(a["connector"]["D"],b["connector"]["D"]) and close(a["connector"]["U"],b["connector"]["U"]) and a["fracture"]==b["fracture"]
    ok &= a["stock"]==b["stock"] and a["states"]["B"]==b["states"]["B"] and b["states"]["A"]["E"]==a["states"]["A"]["E"]-2 and b["states"]["A"]["Q"]==a["states"]["A"]["Q"]+2
    ok &= all(near(t["gap"][k],0) for k in ("native","geometric")) and t["unrelated_force"]<=1e-8
    for k in v:
        if k=="A":continue
        x=p["bodies"][[g["key"] for g in a["recipe"]].index(k)];y=z["bodies"][[g["key"] for g in b["recipe"]].index(k)]
        ok &= all(vecclose(x[f],y[f]) for f in ("C","V","P")) and all(close(x[f],y[f]) for f in ("M","I","K","L","w","angle"))
    return bool(ok)

def fracture_tx(t):
    a,b=t["pre"],t["post"];p,z=a["physical"],b["physical"];f,g=a["fracture"],b["fracture"]
    if t.get("reason") is not None:return all(a[k]==b[k] for k in a if k!="fracture") and all(f[k]==g[k] for k in f if k!="rejections") and g["rejections"][t["reason"]]==f["rejections"].get(t["reason"],0)+1
    ok=p["t"]==z["t"] and all(near(p["pos"][k],z["pos"][k]) for k in p["pos"]) and all(all(near(x[k],y[k]) for k in ("M","I","C","V","w","K","P","L","angle")) for x,y in zip(p["bodies"],z["bodies"])) and a["stock"]==b["stock"] and a["states"]["B"]==b["states"]["B"] and near(a["connector"]["sites"],b["connector"]["sites"])
    if t["kind"]=="fracture":ok &= f["connected"] and not g["connected"] and near(g["sink"]-f["sink"],a["connector"]["U"]) and a["states"]["A"]["E"]==b["states"]["A"]["E"] and a["states"]["A"]["Q"]==b["states"]["A"]["Q"]
    else:ok &= not f["connected"] and g["connected"] and near(g["rest"],a["connector"]["D"]) and near(b["connector"]["U"],0) and b["states"]["A"]["E"]==a["states"]["A"]["E"]-2 and b["states"]["A"]["Q"]==a["states"]["A"]["Q"]+2
    return bool(ok)

def check(row,c,dt):
    ini,ia,rows,events,grows,rounds=reference(c,dt);b=row["baseline"];C={k:True for k in ("C2","C3","C4","C5")}
    def sample(r,q):
        C["C2"] &= mechanics(r,q,dt)
        st,ph=ledger(r,q,c);C["C2"] &= st;C["C3"] &= ph
    sample(row["initial"]["native"],ini);C["C3"] &= actuator(row["initial"]["actuator"],ia)
    C["C2"] &= len(rows)==len(b["trace"])==len(b["records"]) and all(len(h)==64 and all(x in "0123456789abcdef" for x in h) for h in b["records"])
    E0=next(o["E"] for o in c["body"]["organisms"] if o["id"]=="A");K0=row["initial"]["native"]["physical"]["K"]
    maxE=0.;maxD=0.
    for pair,q in zip(b["trace"],rows):
        act=pair["actuation"];F=q["F"];groups=expected_groups(q["pre"])
        C["C3"] &= actuator(act["actuator"],q["act"]) and near(act["work"],q["W"]) and act["work"]>=0 and near(act["applied"],[v for k,*_ in groups for v in (0,F if k=="A" else -F if k=="A:satellite" else 0,0)])
        for key in ("pre","post"):
            a=pair[key];sample(a,q[key]);z=a["physical"];st=a["states"]
            units=4*(a["stock"]["x"]+sum(n["fuel"] for x in st.values() for n in x["nodes"].values()))+a["stock"]["d"]+sum(x["E"]+x["Q"] for x in st.values())
            maxE=max(maxE,abs(.025*(units-500-E0)+act["actuator"]["escrow"]+act["actuator"]["heat"]+z["K"]+a["connector"]["U"]+a["fracture"]["sink"]+a["loss"]-K0))
            maxD=max(maxD,abs(a["connector"]["D"]-q[key]["D"]))
    actual=[(t["step"],t["kind"],t.get("reason")) for t in b["fracture"]]
    C["C2"] &= actual==events and all(fracture_tx(t) for t in b["fracture"])
    C["C3"] &= maxE<=dt and len(b["rounds"])==len(rounds)==12
    for rd,(i,basal,pre,post) in zip(b["rounds"],rounds):
        sample(rd["pre"],pre);sample(rd["after_react"],post)
        C["C3"] &= e.check_round(rd,(i,basal))
        pub=rd["observation"]["public"];C["C3"] &= set(pub)=={"range_m","velocity_body_m_s","reserve_J"} and pub["range_m"] is None and near(pub["reserve_J"],.025*pre["E"]) and near(pub["velocity_body_m_s"],[0,pre["v"]])
    gt=b["growth"];got=[(t["pre"]["step"],"accept" if t["accepted"] else t["reason"]) for t in gt]
    C["C4"] &= got==grows and all(transaction(t) for t in gt) and all(t["request"]==c["growth"] for t in gt)
    sample(b["final"]["native"],rows[-1]["post"]);C["C3"] &= actuator(b["final"]["actuator"],rows[-1]["act"])
    cuts=[round((.19 if c["id"].startswith("detached-") else .14)/dt),round(.22/dt)]
    C["C5"] &= [x["cut"] for x in row["checkpoints"]]==cuts
    for item in row["checkpoints"]:
        cut=item["cut"];obj=item["checkpoint"];p=obj["payload"];n=p["native"];r=n["record"];q=rows[cut-1]["post"]
        sample(r,q)
        C["C5"] &= all(item[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal")) and set(item["negative"])==NEG and all(x.startswith("checkpoint rejected:") for x in item["negative"].values())
        C["C5"] &= p["schema"]==2 and p["fixture_hash"]==hashlib.sha256(e.canon(c)).hexdigest() and obj["sha256"]==hashlib.sha256(e.canon(p)).hexdigest() and r["step"]==cut and near(p["anchor_offset"],[0,-.25 if q["grown"] else 0,0]) and actuator(p["actuator"],rows[cut-1]["act"])
        C["C5"] &= n["core"]=="4.0.1" and n["numpy"]=="2.3.5" and n["dt"]==dt and n["size"]*8==len(base64.b64decode(r["vector"],validate=True)) and all(e.sha(ROOT/k)==v for k,v in (p["sources"]|n["sources"]).items())
    return dict(id=row["id"],dt=dt,criteria={k:bool(v) for k,v in C.items()},maxE=maxE,maxD=maxD,events=actual,growth=got,final_E=b["final"]["native"]["states"]["A"]["E"],final_mass=b["final"]["native"]["physical"]["bodies"][0]["M"],loss=b["final"]["native"]["loss"])

def cap(path,t,m):
    a,b=Path(path).read_text().split();return 0<=float(a)<=t and 0<int(b)<=m
def main():
    raw,replay,tm,tr,reg=sys.argv[1:6]
    cfg={(c["id"],dt):c for c,dt in cases()}
    summary=[]
    with open(raw) as stream:
        for line in stream:
            r=json.loads(line);key=(r["id"],r["dt"]);summary.append(check(r,cfg[key],key[1]));del r
    by={(r["id"],r["dt"]):r for r in summary};full=len(summary)==len(by)==18 and set(by)==set(cfg)
    C={k:full and all(r["criteria"][k] for r in summary) for k in ("C2","C3","C4","C5")}
    C["C1"]=full # fixture loader verifies exact accepted reference archive
    C["C3"] &= full and all(by[k,.0005]["maxE"]<=.75*by[k,.001]["maxE"] for k in WANTS)
    C["C4"] &= full and all(by[k,d]["final_mass"]==3 and by[k,d]["final_E"]==by[f,d]["final_E"]-2 and by[f,d]["final_mass"]==2 for d in (.001,.0005) for k,f in (("attached-grow","attached-fixed"),("detached-grow","detached-fixed")))
    reg=json.loads(Path(reg).read_text());C["C6"]=reg.get("pass_all") is True and all(reg.get("criteria",{}).get(k) is True for k in ("c","d","e","j"))
    C["C7"]=full and e.sha(raw)==e.sha(replay) and all(cap(p,120,262144) for p in (tm,tr))
    C={k:bool(v) for k,v in sorted(C.items())}
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,raw_sha256=e.sha(raw),replay_sha256=e.sha(replay)),sort_keys=True))
    return 0 if all(C.values()) else 1
if __name__=="__main__":raise SystemExit(main())
