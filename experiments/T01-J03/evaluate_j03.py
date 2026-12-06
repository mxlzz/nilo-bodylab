"""J03 stdlib-only comparator; independent of native runtime."""
import base64,hashlib,gzip,itertools,json,math,sys,importlib.util
from pathlib import Path
from scalar_detail import detailed
from reference import archive,CASES
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
SHA="7ba1c7b738e700359e83a220c98f4987b97991e12658d5b0b37996daf5264877"
NEG=set("digest owner duplicate-member wrong-group anchor-offset altered-rest growth-history remodel-history remodel-phase H gate-reserve negative-escrow heat-work loss cursor truncated-vector wrong-force fixture-hash".split())
spec=importlib.util.spec_from_file_location("e01_eval",ROOT/"T01-E01/evaluate.py")
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
def near(a,b,tol=1e-8):
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):return len(a)==len(b) and all(near(x,y,tol) for x,y in zip(a,b))
    if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(near(a[k],b[k],tol) for k in a)
    if a is None or b is None or isinstance(a,(str,bool)) or isinstance(b,(str,bool)):return a==b
    return type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=tol
def sha(path):
    with open(path,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def bank():
    raw=gzip.decompress(base64.b64decode("".join((ROOT.parent/"results/T01-J03/reference.json.gz.b64").read_text().split()),validate=True))
    assert hashlib.sha256(raw).hexdigest()==SHA
    f=json.loads(raw);assert f["pass_all"] is True and len(f["rows"])==22
    return {(x["id"],x["dt"]):x for x in f["rows"]},archive()
def preflight():
    b,raw=bank()
    for dt in (.001,.0005):
        for c in CASES:
            q,initial,pre,post=detailed(c,dt,raw[dt])
            assert canon(q)==canon(b[c[0],dt])
            assert len(pre)==len(post)==round(.60/dt)
    print("DETAILED_REFERENCE_EXACT=true",flush=True)
def groups(q):
    a=["AC","AP"]+(["R"] if q["m"]==3 else [])+(["T"] if q["locked"] else [])
    g=[("A",a,q["v"]),("B",["BC","BP"],0.)]
    if q["m"]==2:g.append(("raw:R",["R"],q["vr"]))
    g.extend([("donor",["donor"],0.),("A:satellite",["S"],q["w"])])
    if not q["locked"]:g.append(("A:remodel",["T"],q["vt"]))
    return g
def mechanical(r,q,dt):
    z=r["physical"];co=r["connector"];g=groups(q)
    pos=dict(AP=[0,q["y"]],AC=[0,q["y"]-.5],S=[0,q["ys"]],T=[0,q["yt"]],R=[0,q["R"]],BP=[1,0],BC=[1.5,0],donor=[.5,0])
    D=q["y"]-.25-q["ys"];F=4*(D-q["rest"]) if q["connected"] else 0.
    force=[x for k,_,_ in g for x in (0,-F if k=="A" else F if k=="A:satellite" else 0,0)]
    ok=r["step"]==q["i"] and near(z["t"],q["i"]*dt) and near(z["pos"],pos) and len(z["bodies"])==len(g)
    for b,(key,ids,v) in zip(z["bodies"],g):
        n=len(ids);C=[sum(pos[k][j] for k in ids)/n for j in (0,1)]
        I=.025*n+sum(math.dist(pos[k],C)**2 for k in ids)
        ok &= all(near(b[k],val) for k,val in dict(M=n,C=C,I=I,V=[0,v],P=[0,n*v],K=.5*n*v*v,L=0.,w=0.,angle=0.).items())
    ok &= near(z["P"],[0,q["P"]]) and near(z["L"],0.) and near(z["K"],q["K"])
    ok &= near(co["sites"],[[0,q["y"]-.25,0],[0,q["ys"],0]]) and near(co["D"],D) and near(co["length"],D if q["connected"] else None) and near(co["U"],q["U"]) and co["ntendon"]==int(q["connected"]) and near(co["passive"],force) and near(co["constraint"],[0]*len(force))
    ok &= all(ct["dist"]>=-1e-8 for ct in z["contacts"]) and all(math.dist(a,b)>=.5-1e-8 for a,b in itertools.combinations(z["pos"].values(),2))
    return bool(ok)
def ledger(r,q,dt):
    f=r["fracture"];top=r["topology"];grow=q["m"]==3
    owners=dict(AP="A",AC="A",T="A",BP="B",BC="B",donor="environment",S="A" if q["connected"] else "environment",R="A" if grow else "environment")
    roles=dict(A=dict(AP="port",AC="converter",T="inert"),B=dict(BP="port",BC="converter"))
    if q["connected"]:roles["A"]["S"]="inert"
    if grow:roles["A"]["R"]="inert"
    edges=dict(A=[["AC","AP"]]+([["AP","R"]] if grow else []),B=[["BC","BP"]])
    links=dict(A=[["AP","AC"]],B=[["BP","BC"]])
    nodes={a:{k:dict(fuel=0,integrity=0 if v=="inert" else 2,precursor=0 if v=="inert" else 2,waste=0) for k,v in rr.items()} for a,rr in roles.items()}
    n=q["rounds"];hist=[dict(step=round(.145/dt),owner="A",anchor="AP",raw="R")] if grow else []
    ok=top==dict(owners=owners,roles=roles,edges=edges,links=links) and r["history"]==hist and near(r["loss"],q["loss"])
    ok &= f["connected"]==q["connected"] and near(f["rest"],q["rest"]) and f["broken"]==q["broken"] and f["deficits"]==q["deficits"] and near(f["sink"],q["sink"])
    ok &= f["precursor"]==q["prec"] and f["bulk_units"]==47 and f["link"]==int(q["connected"]) and sum(f[k] for k in ("precursor","bulk_units","link","waste"))==50
    ok &= r["states"]==dict(A=dict(nodes=nodes["A"],E=q["E"],Q=q["Q"]),B=dict(nodes=nodes["B"],E=2*n,Q=3*n)) and r["stock"]==dict(x=100-n,z=n,d=100-n)
    return bool(ok)
def partition(r):
    p={n:g["key"] for g in r["recipe"] for n,_ in g["members"]}
    return p if len(p)==sum(len(g["members"]) for g in r["recipe"]) else {}
def continuity(tx):
    a,b=tx["pre"],tx["post"];p,z=a["physical"],b["physical"]
    return p["t"]==z["t"] and near(p["pos"],z["pos"],1e-12) and near(p["P"],z["P"],1e-12) and near(p["L"],z["L"],1e-12) and near(a["connector"]["sites"],b["connector"]["sites"],1e-12)
def latch(tx):
    a,b=tx["pre"],tx["post"];p,z=a["physical"],b["physical"];u,v=partition(a),partition(b)
    joined=tx["joined"];want=dict(u);want["T"]="A" if joined else "A:remodel"
    loss=tx["loss"]
    ok=bool(u and v) and continuity(tx) and v==want and near(p["K"]-z["K"],loss,1e-12) and loss>=-1e-12 and a["topology"]==b["topology"] and a["states"]==b["states"] and a["stock"]==b["stock"] and a["fracture"]==b["fracture"] and near(a["connector"]["U"],b["connector"]["U"],1e-12)
    if joined:
        x=p["bodies"][[g["key"] for g in a["recipe"]].index("A")]
        y=p["bodies"][[g["key"] for g in a["recipe"]].index("A:remodel")]
        ok &= near(loss,.5*x["M"]/(x["M"]+1)*sum((s-t)**2 for s,t in zip(x["V"],y["V"])),1e-12)
    else:ok &= near(loss,0.,1e-12)
    return bool(ok)
def growth(tx,enabled):
    a,b=tx["pre"],tx["post"]
    if not enabled:return tx["accepted"] is False and tx["reason"]=="disabled" and a==b
    u,v=partition(a),partition(b);want=dict(u);want["R"]="A"
    return tx["accepted"] is True and tx["reason"] is None and continuity(tx) and v==want and near(tx["loss"],0.,1e-12) and near(a["physical"]["K"]-b["physical"]["K"],tx["loss"],1e-12) and near(a["connector"]["U"],b["connector"]["U"],1e-12) and a["fracture"]==b["fracture"] and a["stock"]==b["stock"] and a["states"]["A"]["E"]-2==b["states"]["A"]["E"] and a["states"]["A"]["Q"]+2==b["states"]["A"]["Q"]
def elastic(tx):
    a,b=tx["pre"],tx["post"];f,g=a["fracture"],b["fracture"]
    if tx.get("reason") is not None:
        return all(a[k]==b[k] for k in a if k!="fracture") and all(f[k]==g[k] for k in f if k!="rejections") and g["rejections"][tx["reason"]]==f["rejections"].get(tx["reason"],0)+1
    ok=continuity(tx) and near(a["physical"]["bodies"],b["physical"]["bodies"],1e-12) and a["stock"]==b["stock"] and a["states"]["B"]==b["states"]["B"]
    if tx["kind"]=="fracture":
        return ok and f["connected"] and not g["connected"] and near(g["sink"]-f["sink"],a["connector"]["U"],1e-12) and a["states"]["A"]["E"]==b["states"]["A"]["E"] and a["states"]["A"]["Q"]==b["states"]["A"]["Q"] and g["waste"]==f["waste"]+1 and g["precursor"]==f["precursor"]
    return ok and not f["connected"] and g["connected"] and near(b["connector"]["U"],0.,1e-12) and near(g["rest"],a["connector"]["D"],1e-12) and a["states"]["A"]["E"]-2==b["states"]["A"]["E"] and a["states"]["A"]["Q"]+2==b["states"]["A"]["Q"] and g["precursor"]==f["precursor"]-1
def check(row,c,dt,raw,expected):
    summary,initial,pre,post=detailed(c,dt,raw);b=row["baseline"];C={f"C{i}":True for i in (2,3,4)}
    assert canon(summary)==canon(expected)
    init=row["initial"];C["C2"] &= mechanical(init["native"],initial,dt);C["C3"] &= ledger(init["native"],initial,dt)
    C["C2"] &= len(b["trace"])==len(b["records"])==len(post)
    maxE=0.;max_error=0.;min_esc=.08;failures=[];K0=init["native"]["physical"]["K"]
    for pair,pr,po in zip(b["trace"],pre,post):
        phys=mechanical(pair["pre"],pr,dt) and mechanical(pair["post"],po,dt)
        led=ledger(pair["pre"],pr,dt) and ledger(pair["post"],po,dt)
        act=pair["actuation"];a=pair["actuator"];r=pair["remodel"];g=groups(pr)
        if act["pulse"] is not None:
            force=[x for k,_,_ in g for x in (0,pr["pulse"] if k=="A" else -pr["pulse"] if k=="A:satellite" else 0,0)]
            phys &= near(act["pulse"]["applied"],force) and near(act["pulse"]["work"],pr["work"])
        else:
            force=[x for k,_,_ in g for x in (0,pr["hist"]+pr["paid"] if k=="A:remodel" else -pr["paid"] if k=="A" else 0,0)]
            phys &= near(act["applied"],force)
        phys &= near(act["history_force"],pr["hist"]) and near(act["paid_force"],pr["paid"]) and near(act["history_work"],pr["external_step"]) and near(act["internal_work"],pr["internal_step"])
        led &= near(a["escrow"],po["pulse_esc"]) and near(a["heat"],po["pulse_heat"])
        led &= all(near(r[k],po[v]) for k,v in (("escrow","esc"),("heat","heat"),("history_work","external"),("impulse","impulse"),("internal_work","internal"),("fixture_loss","fixture_loss"),("H","H"),("Hsum","Hsum"),("D0","D0"),("gate","gate"),("decision","decision")))
        q=pair["post"];z=q["physical"];s=q["states"]["A"]
        resid=.025*(s["E"]+s["Q"]-c[-1])+a["heat"]+a["escrow"]+r["heat"]+r["escrow"]+z["K"]+q["connector"]["U"]+q["fracture"]["sink"]+q["loss"]+r["fixture_loss"]-K0-r["history_work"]
        maxE=max(maxE,abs(resid));max_error=max(max_error,abs(resid-po["residual"]));min_esc=min(min_esc,r["escrow"] if r["phase"]=="paid" else .08)
        led &= near(resid,po["residual"]) and abs(resid)<=3*dt and r["escrow"]>=-1e-12
        if (not phys or not led) and len(failures)<10:failures.append(dict(step=po["i"],mechanical=bool(phys),ledger=bool(led)))
        C["C2"] &= phys;C["C3"] &= led
    ftx=b["fracture"];gtx=b["growth"];rtx=b["remodel"]
    actual=[[t["step"],t["kind"]] for t in ftx if t.get("reason") is None]+[[t["post"]["step"],"growth"] for t in gtx if t["accepted"]]
    C["C3"] &= sorted(actual)==sorted(summary["events"]) and all(elastic(t) for t in ftx)
    C["C2"] &= len(gtx)==1 and growth(gtx[0],c[1])
    want=["history-lock","paid-release","gate","paid-lock"] if summary["decision"]=="accepted" else ["history-lock","gate"]
    C["C2"] &= [t["kind"] for t in rtx]==want and all(latch(t) for t in rtx if t["kind"]!="gate")
    gate=next((t for t in rtx if t["kind"]=="gate"),{})
    C["C3"] &= gate.get("reason")==summary["decision"] and gate.get("reserve")==summary["gate"]["E"] and near(gate.get("H"),0. if c[4] else summary["H"])
    C["C3"] &= len(b["rounds"])==30 and all(e.check_round(rd,(i,pre[i-1]["E"]>0)) for rd,i in zip(b["rounds"],range(round(.02/dt),round(.60/dt)+1,round(.02/dt))))
    if summary["decision"]=="accepted":
        release=next(t for t in rtx if t["kind"]=="paid-release")
        C["C3"] &= release["post"]["states"]["A"]["E"]-4==release["ledger_post"]["states"]["A"]["E"] and min_esc>=.02-1e-12
    final=b["final"];C["C2"] &= mechanical(final["native"],post[-1],dt);C["C3"] &= ledger(final["native"],post[-1],dt)
    cp=row["checkpoints"];cuts=[round(x/dt) for x in (.24,.49,.56)]
    C["C4"] &= [x["cut"] for x in cp]==cuts
    for x in cp:
        p=x["checkpoint"]["payload"];n=p["native"];r=n["record"];i=x["cut"];q=post[i-1]
        C["C4"] &= all(x[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal")) and set(x["negative"])==NEG and all(v.startswith("checkpoint rejected:") for v in x["negative"].values()) and p["schema"]==3 and n["core"]=="4.0.1" and n["numpy"]=="2.3.5" and n["size"]*8==len(base64.b64decode(r["vector"],validate=True)) and hashlib.sha256(canon(p)).hexdigest()==x["checkpoint"]["sha256"] and mechanical(r,q,dt) and ledger(r,q,dt)
        C["C4"] &= all(sha(ROOT/k)==v for k,v in (p["sources"]|n["sources"]).items())
    z=final["native"]["physical"];D=z["pos"]["T"][1]-z["pos"]["AP"][1]
    return dict(id=c[0],dt=dt,criteria={k:bool(v) for k,v in C.items()},failures=failures,max_residual=maxE,max_reference_error=max_error,D=D,I=z["bodies"][0]["I"],gate=final["remodel"]["gate"],H=final["remodel"]["H"],decision=final["remodel"]["decision"],negatives=sum(len(x["negative"]) for x in cp))
def main():
    if sys.argv[1:]==["--preflight"]:preflight();return
    rawfile,replay,rawtime,replaytime,regfile=sys.argv[1:]
    b,raw=bank();cases={(c[0],dt):c for dt in (.001,.0005) for c in CASES};rows=[];seen=set()
    with open(rawfile) as stream:
        for line in stream:
            r=json.loads(line);key=r["id"],r["dt"];assert key not in seen;seen.add(key)
            rows.append(check(r,cases[key],key[1],raw[key[1]],b[key]))
    C={"C1":True}|{f"C{i}":all(r["criteria"][f"C{i}"] for r in rows) and seen==set(cases) for i in (2,3,4)}
    reg=json.load(open(regfile));C["C5"]=reg==dict(frozen_regressions=True,no_option=True,archive_exact=True)
    C["C6"]=sha(rawfile)==sha(replay) and seen==set(cases) and C["C4"]
    times=[list(map(float,Path(p).read_text().split())) for p in (rawtime,replaytime)]
    C["C7"]=all(len(t)==2 and 0<=t[0]<=300 and 0<t[1]<=262144 for t in times)
    by={(r["id"],r["dt"]):r for r in rows}
    if seen==set(cases):
        for c in CASES:C["C3"] &= by[c[0],.0005]["max_residual"]<=.75*by[c[0],.001]["max_residual"]
        for dt in (.001,.0005):
            for prefix in ("grown","ungrown"):
                p,n,fp,fn=[by[prefix+"-"+x,dt] for x in ("plus","minus","fixed-plus","fixed-minus")]
                C["C3"] &= near(p["gate"],n["gate"],1e-10) and near(p["gate"],fp["gate"],1e-10) and near(n["gate"],fn["gate"],1e-10) and p["D"]-fp["D"]>=.004 and fn["D"]-n["D"]>=.004 and p["I"]>fp["I"]>n["I"]
    verdict=dict(criteria={k:bool(v) for k,v in C.items()},rows=rows,raw_sha=sha(rawfile),replay_sha=sha(replay),times=times)
    print("VERDICT="+json.dumps(verdict,sort_keys=True,separators=(",",":")),flush=True)
    if not all(C.values()):raise SystemExit(1)
if __name__=="__main__":main()
