"""C01 offline C3 evaluator, adapted from frozen K01 evaluate_full.py.
No native, constructor, or future-state initialization imports."""
import base64,copy,hashlib,gzip,importlib.util,itertools,json,math,sys,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T01-K01-R01"))
import reference_k01 as ref
from evaluate_j03 import near,canon,bank,CASES,continuity
from scalar_detail import detailed
C=ref.C
def load(name,expected):
    raw=gzip.decompress(base64.b64decode((ROOT.parent/"results/T02-C01"/(name+".json.gz.b64")).read_text().strip(),validate=True))
    assert hashlib.sha256(raw).hexdigest()==expected
    return json.loads(raw)
def manifest():return load("manifest","cd44ab4c47f5e3071e31e73f775aa9da5a214e1d7ce6c501843a4614770933c6")
def oracle():return load("oracle","7e8901315df0237c88206cfc06588693e18a1d3c2f85d5fec8b4bae1244edf0c")
def check(x,why):
    if not x:raise AssertionError(why)
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def node(active):return dict(fuel=0,integrity=2 if active else 0,precursor=2 if active else 0,waste=0)
def names(row):
    return {},True
def rename_inventory(s,m):
    return {m.get(a,a):dict(E=q["E"],Q=q["Q"],nodes={m.get(n,n):v for n,v in q["nodes"].items()}) for a,q in s.items()}
def model(q,extra):
    p=ref.positions(q);g=ref.group_rows(q)
    if extra:
        p.update(N1=[2.,0.],N2=[2.5,0.])
        g=[(k,ns+["N1","N2"] if k=="B" else ns,v) for k,ns,v in g]
    return p,g
def mechanics(r,p,g,m,dt,i,connected,rest,U):
    z=r["physical"];co=r["connector"];ident=lambda x:m.get(x,x)
    check(r["step"]==i and near(z["t"],i*dt,1e-10),"clock")
    check(near(z["pos"],{ident(k):v for k,v in p.items()}),"positions")
    check([x["key"] for x in r["recipe"]]==[ident(k) for k,_,_ in g],"ordered groups")
    check(len(z["bodies"])==len(g),"native group count")
    gap,stats,_=ref.geometry(p,g)
    check(gap>=-1e-10,"reference geometry")
    for native,recipe,expected,(_,ns,_) in zip(z["bodies"],r["recipe"],stats,g):
        check([n for n,_ in recipe["members"]]==[ident(n) for n in ns],"member order")
        b=expected
        check(near(native,dict(M=b["mass"],C=b["center"],I=b["I"],V=b["velocity"],P=b["P"],K=b["K"],L=b["L"],w=0.,angle=0.)),"body mass/inertia/velocity/momentum")
    check(near(z["P"],[sum(b["P"][j] for b in stats) for j in (0,1)]) and near(z["L"],sum(b["L"] for b in stats)) and near(z["K"],sum(b["K"] for b in stats)),"scene momentum/energy")
    a=[p["AP"][0],p["AP"][1]-.25,0.];b=[*p["S"],0.]
    D=math.dist(a,b);F=4*(D-rest) if connected else 0.
    passive=[x for k,_,_ in g for x in (0.,-F if k=="A" else F if k=="A:satellite" else 0.,0.)]
    check(near(co["sites"],[a,b]) and near(co["D"],D) and near(co["length"],D if connected else None) and near(co["U"],U) and co["ntendon"]==int(connected) and near(co["passive"],passive) and near(co["constraint"],[0.]*len(passive)),"native connector")
    for c in z["contacts"]:
        n,k=c["names"];check(n in z["pos"] and k in z["pos"] and c["dist"]>=-1e-8 and near(c["dist"],math.dist(z["pos"][n],z["pos"][k])-.5),"native contact")
    check(all(math.dist(a,b)>=.5-1e-8 for a,b in itertools.combinations(z["pos"].values(),2)),"native overlap")
def topology(q,extra,m,relay):
    grow=q["m"]==3;connected=q["connected"];f=lambda x:m.get(x,x)
    owners=dict(AP="A",AC="A",T="A",BP="B",BC="B",donor="environment",S="A" if connected else "environment",R="A" if grow else "environment")
    roles=dict(A=dict(AP="port",AC="converter",T="inert"),B=dict(BP="port",BC="converter"))
    edges=dict(A=[["AC","AP"]]+([["AP","R"]] if grow else []),B=[["BC","BP"]])
    links=dict(A=[["AP","AC"]],B=[["BP","BC"]])
    if connected:roles["A"]["S"]="inert"
    if grow:roles["A"]["R"]="inert"
    if extra:
        owners.update(N1="B",N2="B");roles["B"].update(N1="inert",N2="inert")
        edges["B"] += [["BC","N1"],["N1","N2"]]
    if relay:
        roles["B"].update(BC="relay",N1="converter");links["B"]=[["BP","BC"],["BC","N1"]]
    return dict(owners={f(n):f(a) for n,a in owners.items()},roles={f(a):{f(n):r for n,r in rr.items()} for a,rr in roles.items()},edges={f(a):sorted(sorted([f(p),f(q)]) for p,q in es) for a,es in edges.items()},links={f(a):[[f(p),f(q)] for p,q in es] for a,es in links.items()})
def normalized_topology(r):
    t=copy.deepcopy(r["topology"]);t["edges"]={a:sorted(sorted(e) for e in es) for a,es in t["edges"].items()};return t
def ledger(r,q,extra,m,dt,relay,chem):
    t=topology(q,extra,m,relay);check(normalized_topology(r)==t,"owner/role/edge/link")
    f=r["fracture"];a=m.get("A","A");rounds=q["rounds"]
    b=chem[rounds-1]["states"]["B"] if rounds else dict(nodes={n:node(v in ("port","converter")) for n,v in t["roles"]["B"].items()},E=0,Q=0)
    stock=chem[rounds-1]["stock"] if rounds else dict(x=100,z=0,d=100)
    expected={a:dict(nodes={n:node(v in ("port","converter")) for n,v in t["roles"][a].items()},E=q["E"],Q=q["Q"]),"B":b}
    check(r["states"]==expected and r["stock"]==stock,"integer ledger")
    check(f["connected"]==q["connected"] and near(f["rest"],q["rest"]) and f["broken"]==q["broken"] and f["deficits"]==q["deficits"] and near(f["sink"],q["sink"]) and f["precursor"]==q["prec"] and f["bulk_units"]==47 and f["link"]==int(q["connected"]) and sum(f[k] for k in ("precursor","bulk_units","link","waste"))==50,"connector inventory")
    hist=[dict(step=round(.145/dt),owner=a,anchor=m.get("AP","AP"),raw=m.get("R","R"))] if q["m"]==3 else []
    check(r["history"]==hist and near(r["loss"],q["loss"]),"growth ledger")
def sample(r,q,extra,m,dt,relay,chem):
    p,g=model(q,extra);mechanics(r,p,g,m,dt,q["i"],q["connected"],q["rest"],q["U"]);ledger(r,q,extra,m,dt,relay,chem)
def sense(ob,r,ray,m,enabled,initial=False):
    public=ob["public"];private=ob["private"];z=r["physical"];a=m.get("A","A");port=m.get("AP","AP")
    check(set(public)=={"range_m","velocity_body_m_s","reserve_J"},"public schema")
    check(near(public["velocity_body_m_s"],z["bodies"][0]["V"]) and near(public["reserve_J"],.025*(r["states"][a]["E"]+(4 if initial else 0)),1e-12),"public velocity/reserve")
    check(near(private["origin"],[0,z["pos"][port][1]+.25,0]) and near(private["axis"],[0,1,0]),"ray pose")
    check(near(public["range_m"],ray["distance"] if enabled and ray["kind"]=="in-range" else None),"public range")
    if ray["kind"] in ("in-range","overrange"):
        check(near(private["raw"],ray["distance"]) and private["hit"] in [m.get(n,n) for n in ray["tied"]],"native ray")
    else:check(ray["kind"]=="absent" and private["raw"]<0 and private["hit"] is None,"ray absence/ambiguity")
def energy_units(r):
    return 4*(sum(n["fuel"] for a in r["states"].values() for n in a["nodes"].values())+r["stock"]["x"])+r["stock"]["d"]+sum(a["E"]+a["Q"] for a in r["states"].values())
def energy(record):
    n=record["native"];a=record["actuator"];r=record["remodel"]
    return .025*energy_units(n)+n["physical"]["K"]+n["connector"]["U"]+n["fracture"]["sink"]+n["loss"]+a["escrow"]+a["heat"]+r["escrow"]+r["heat"]+r["fixture_loss"]+r["release_loss"]
def actual_events(ev,pre,after,expected,m):
    """Compare against D09 accepted operations; no reuse of native reaction implementation."""
    check(ev is not None and len(ev)==2,"physiology events")
    z=pre["physical"];part={n:i for i,g in enumerate(pre["recipe"]) for n,_ in g["members"]}
    donor=m.get("donor","donor")
    for e,ex in zip(ev,expected):
        a=ex["owner"];p=a+"P";roles=pre["topology"]["roles"][a];c=next(n for n,r in roles.items() if r=="converter");geo=e["geometry"];gp=geo["ports"][p]
        check(e["owner"]==a and e["obs"]["touch"]=={p:ex["touch"]} and near(e["obs"]["reserve_J"],.025*pre["states"][a]["E"],1e-12),"physiology boundary")
        gap=math.dist(z["pos"][p],z["pos"][donor])-.5;speed=math.dist(z["bodies"][part[p]]["V"],z["bodies"][part[donor]]["V"])
        check(near(gp["geometric"],gap) and near(gp["native"],min(2.,gap)) and near(geo["relative_speed"][p],speed) and (abs(gap)<=1e-8 and speed<=1e-8)==ex["touch"],"physiology contact")
        links=pre["topology"]["links"][a]
        check([g["edge"] for g in geo["links"]]==links and all(near(g["native"],0.) and near(g["geometric"],0.) and near(math.dist(z["pos"][g["edge"][0]],z["pos"][g["edge"][1]]),.5) for g in geo["links"]),"nutrient links")
        if a=="B":
            check(all(e[k]==ex[k] for k in ("intake","accepted","converts","basal","repairs")),"B path operations")
            continue
        acc=ex["accepted"]
        check(e["intake"]==[[p,acc["intake"]]] and e["accepted"]==([[p,c]] if acc["transfer"] else []) and e["converts"]==[[c,acc["convert"]]] and e["basal"]==acc["basal"],"A accepted operations")
        # Determine repair candidates after wear, not from desired final state.
        nodes=pre["states"][a]["nodes"];wear=ex.get("wear",False)
        candidates={n for n,k in ((p,"intake"),(c,"convert")) if nodes[n]["integrity"]-int(wear and acc[k])<2}
        check(len(e["repairs"])==len(candidates) and {x[0] for x in e["repairs"]}==candidates and all(type(ok)==bool and ok==acc["repair-p" if n==p else "repair-c"] for n,ok in e["repairs"]),"repair proposals/acceptance")
    check(pre["physical"]==after["physical"] and pre["vector"]==after["vector"] and energy_units(pre)==energy_units(after),"reaction continuity")
def prefix_events(q):
    ops=("intake","transfer","convert","basal","repair-p","repair-c")
    return [dict(owner=a,touch=a=="B",accepted=dict(zip(ops,(a=="B",a=="B",a=="B",q["E"]>0 if a=="A" else True,False,False)))) for a in ("A","B")]
def transactions(t,m,dt,i,pr,po,case):
    check(len(t["growth"])==int(i==round(.145/dt)),"growth schedule")
    kinds=[]
    for x in t["fracture"]:
        a=x["pre"];b=x["post"];f=a["fracture"];g=b["fracture"];kind=x["kind"]
        if x.get("reason") is not None:
            reason=x["reason"];owner=m.get("A","A");want="reach" if a["connector"]["D"]>.96 else "precursor" if f["precursor"]<1 else "reserve" if a["states"][owner]["E"]<2 else None
            check(reason==want and not f["connected"] and i-f["broken"]>=round(.02/dt),"repair rejection reason")
            check(all(a[k]==b[k] for k in a if k!="fracture") and all(f[k]==g[k] for k in f if k!="rejections") and g["rejections"][reason]==f["rejections"].get(reason,0)+1,"rejection mutation")
        else:
            check(continuity(x) and near(a["physical"]["bodies"],b["physical"]["bodies"],1e-12),"connector continuity")
            owner=m.get("A","A");u=a["states"][owner];v=b["states"][owner]
            if kind=="fracture":
                check(f["connected"] and not g["connected"] and a["connector"]["U"]>=.01 and near(g["sink"]-f["sink"],a["connector"]["U"],1e-12) and u["E"]==v["E"] and u["Q"]==v["Q"],"fracture")
            else:
                check(kind=="repair" and not f["connected"] and g["connected"] and i-f["broken"]>=round(.02/dt) and a["connector"]["D"]<=.96 and near(g["rest"],a["connector"]["D"],1e-12) and near(b["connector"]["U"],0.,1e-12) and u["E"]-2==v["E"] and u["Q"]+2==v["Q"],"repair")
            kinds.append([i,kind])
    for x in t["growth"]:
        check(x["accepted"]==case[1],"growth control")
        if not case[1]:check(x["reason"]=="disabled" and x["pre"]==x["post"],"disabled growth mutation")
        else:
            a=x["pre"];b=x["post"];owner=m.get("A","A")
            check(continuity(x) and x["reason"] is None and near(x["loss"],a["physical"]["K"]-b["physical"]["K"],1e-12) and near(x["loss"],0.,1e-12) and near(a["connector"]["U"],b["connector"]["U"],1e-12) and a["states"][owner]["E"]-2==b["states"][owner]["E"] and a["states"][owner]["Q"]+2==b["states"][owner]["Q"],"growth projection/ledger")
            kinds.append([i,"growth"])
    want=[]
    if i==round(.44/dt):want=["history-lock"]+(["paid-release"] if po["decision"]=="accepted" else [])+["gate"]
    if i==round(.54/dt) and po["decision"]=="accepted":want=["paid-lock"]
    check([x["kind"] for x in t["remodel"]]==want,"latch phase")
    for x in t["remodel"]:
        if x["kind"]=="gate":
            check(x["reason"]==po["decision"] and x["reserve"]==po["gate"]["E"] and near(x["H"],0. if case[4] else po["H"]),"gate decision")
        else:
            a=x["pre"];b=x["post"];owner=m.get("A","A")
            check(continuity(x) and near(x["loss"],a["physical"]["K"]-b["physical"]["K"],1e-12) and x["loss"]>=-1e-12 and near(a["connector"]["U"],b["connector"]["U"],1e-12),"latch projection")
            check(a["states"][owner]["E"]-b["states"][owner]["E"]==(4 if x["kind"]=="paid-release" else 0) and x["debit"]==(4 if x["kind"]=="paid-release" else 0),"latch debit")
    return kinds
def nonobservation(x):
    # Only top-level range observation may differ in the paired sensor ablation.
    return {k:v for k,v in x.items() if k!="observation"}
def check_row(row,out,frozen,raw,refs):
    dt=row["dt"];m,extra=names(row);case=next(c for c in CASES if c[0]==row["development"])
    summary,ini,pre,post=detailed(case,dt,raw[dt]);check(canon(summary)==canon(frozen[case[0],dt]),"frozen scalar")
    o=refs[row["index"]];check(o["index"]==row["index"] and canon(summary)==canon(o["prefix"]["summary"]),"B01 frozen scalar")
    relay=row["name"].startswith("relay-");chem=o["rounds"];check(len(chem)==28,"prefix rounds")
    kind=row["continuation"];c=o["continuation"];check(bool(c)==bool(kind),"continuation reference");pred=c["pred"] if c else None;geom=c["geometry"] if c else None
    rays={x["step"]:x["ray"] for x in o["prefix"]["rays"]+(geom["rays"] if c else [])};period=round(.02/dt);cut=round(.56/dt);end=round(row["end_s"]/dt)
    initial=json.loads((out/"initial.json").read_text());init=initial["record"];sample(init["native"],ini,extra,m,dt,relay,chem);sense(initial["observation"],init["native"],rays[0],m,True,True)
    E0=energy(init);P0=init["native"]["physical"]["P"];L0=init["native"]["physical"]["L"]
    check(init["actuator"]["debit"]==4 and init["actuator"]["command"]==1 and init["actuator"]["escrow"]==.1,"initial command")
    max_resid=0.;bound=None;events=[];rounds=0;miss=0;terminal=None;last=init;coverage=set();native_hash=hashlib.sha256();native_hash.update(canon(nonobservation(initial))+b"\n");i=0
    q0=post[cut-1];p0,g0=model(q0,extra)
    if c:
        off=.75 if kind=="remote-wear" else .5
        p0["donor"]=[-off,p0["AP"][1]]
        g0=[(k,ns,q0["v"] if k=="donor" else v) for k,ns,v in g0];vel={n:v for _,ns,v in g0 for n in ns}
    with (out/"trace.jsonl").open("rb") as f:
        for i,line in enumerate(f,1):
            try:
                t=json.loads(line);r=t["record"];n=r["native"];p=t["pre"];a=r["actuator"];rm=r["remodel"];act=t["actuation"];native_hash.update(canon(nonobservation(t))+b"\n")
                if i<=cut:
                    pr,po=pre[i-1],post[i-1];pp=t["prefix_post"];q=pp["native"];sample(p,pr,extra,m,dt,relay,chem);sample(q,po,extra,m,dt,relay,chem)
                    check(near(a["escrow"],po["pulse_esc"]) and near(a["heat"],po["pulse_heat"]),"pulse ledger")
                    check(all(near(rm[k],po[v]) for k,v in (("escrow","esc"),("heat","heat"),("history_work","external"),("impulse","impulse"),("internal_work","internal"),("fixture_loss","fixture_loss"),("H","H"),("Hsum","Hsum"),("D0","D0"),("gate","gate"),("decision","decision"))),"history ledger")
                    _,g=model(pr,extra)
                    if act["pulse"] is not None:
                        force=[x for k,_,_ in g for x in (0.,pr["pulse"] if k=="A" else -pr["pulse"] if k=="A:satellite" else 0.,0.)]
                        check(near(act["pulse"]["applied"],force) and near(act["pulse"]["work"],pr["work"]),"pulse applied work")
                    else:
                        force=[x for k,_,_ in g for x in (0.,pr["hist"]+pr["paid"] if k=="A:remodel" else -pr["paid"] if k=="A" else 0.,0.)]
                        check(near(act["applied"],force),"history applied force")
                    check(near(act["history_force"],pr["hist"]) and near(act["paid_force"],pr["paid"]) and near(act["history_work"],pr["external_step"]) and near(act["internal_work"],pr["internal_step"]),"signed work")
                    residual=energy(pp)-E0-rm["history_work"];max_resid=max(max_resid,abs(residual))
                    check(abs(residual)<=3*dt and near(residual,po["residual"],1e-10) and near(residual,po["defect"],1e-10),"prefix energy/defect")
                    if i%period==0:
                        rr=chem[pr["rounds"]];check(rr["round"]==pr["rounds"]+1 and rr["step"]==i,"reference round")
                        actual_events(t["physiology"],p,t["after_react"],rr["events"],m)
                        after=t["after_react"];want=copy.deepcopy(p["states"]);want["A"]["E"]=rr["states"]["A"]["E"];want["A"]["Q"]=rr["states"]["A"]["Q"];want["B"]=rr["states"]["B"]
                        check(all(want["A"]["nodes"][k]==v for k,v in rr["states"]["A"]["nodes"].items()),"A prefix stores")
                        check(after["states"]==want and after["stock"]==rr["stock"],"prefix reaction exact integer ledger")
                    events+=transactions(t,m,dt,i,pr,po,case)
                    if i==cut and c:
                        ex=t["boundary"];check(ex is not None and ex["pre"]==pp and ex["post"]==r and ex["exchange"]==r["exchange"],"exchange witness")
                        b=r["exchange"];check(all(near(b[k],geom["exchange"][k],1e-12) for k in ("dP","dK","dL")),"boundary flux")
                        mechanics(n,p0,g0,m,dt,i,False,q0["rest"],0.)
                        check(all(q[k]==n[k] for k in q if k not in ("physical","vector","connector")) and all(near(q["physical"]["pos"][k],v,1e-12) for k,v in n["physical"]["pos"].items() if k!=m.get("donor","donor")),"carrier only")
                        for gq,gz,recipe in zip(q["physical"]["bodies"],n["physical"]["bodies"],n["recipe"]):
                            if recipe["key"]!=m.get("donor","donor"):check(near(gq,gz,1e-12),"unaffected body")
                        bound=residual
                    else:check(t["boundary"] is None and r==pp,"unexpected exchange")
                else:
                    check(c is not None,"prefix overrun")
                    pp={k:[x,y+vel[k]*(i-cut)*dt] for k,(x,y) in p0.items()}
                    for sample0 in (p,n):mechanics(sample0,pp,g0,m,dt,i,False,q0["rest"],0.)
                    check(all(p[k]==last["native"][k] for k in ("states","stock","topology","history","recipe","recipe_t","loss","fracture")),"continuation pre-state")
                    check(a==last["actuator"] and rm==last["remodel"] and not any(act["applied"]) and not t["growth"] and not t["remodel"] and t["boundary"] is None and all(x.get("reason") is not None for x in t["fracture"]),"continuation activity")
                    check(n["topology"]==p["topology"] and n["history"]==p["history"] and n["recipe"]==p["recipe"] and n["loss"]==p["loss"] and all(n["fracture"][k]==p["fracture"][k] for k in p["fracture"] if k not in ("deficits","rejections")),"continuation topology")
                    residual=energy(r)-E0-rm["history_work"]-r["exchange"]["dK"]
                    check(abs(residual-bound)<=1e-8,"continuation energy")
                    if i%period==0:
                        expected=pred["rows"][rounds];ev=copy.deepcopy(expected["events"])
                        ev[0]["wear"]=kind!="local-no-wear";actual_events(t["physiology"],p,t["after_react"],ev,m)
                        rounds+=1;miss+=int(not ev[0]["accepted"]["basal"])
                        check(t["after_react"]["states"]==n["states"]==rename_inventory(expected["states"],m) and t["after_react"]["stock"]==n["stock"]==expected["stock"],"D09/path round ledger")
                        owner=n["states"][m.get("A","A")];trap=ref.j04.d09.trap(ref.j04.state(owner,n["stock"],"A"),True)
                        check(trap==expected["terminal"],"terminal predicate")
                        if trap and terminal is None:terminal=rounds
                    else:check(n["states"]==p["states"] and n["stock"]==p["stock"],"interround ledger")
                    check(n["fracture"]["deficits"]==q0["deficits"]+miss,"deficit ledger")
                external=rm["history_work"]+(r["exchange"]["dK"] if r["exchange"] else 0.)
                check(near(t["balance"]["residual"],energy(r)-E0-external,1e-10),"instrumentation residual")
                wantP=[P0[0],P0[1]+rm["impulse"]];wantL=L0
                if r["exchange"]:wantP=[x+y for x,y in zip(wantP,r["exchange"]["dP"])];wantL+=r["exchange"]["dL"]
                check(near(n["physical"]["P"],wantP,1e-10) and near(n["physical"]["L"],wantL,1e-10),"momentum balance")
                if i%period==0:
                    sense(t["observation"],p,rays[i],m,True);coverage.add(("pre-growth" if i*dt<.145 else "post-growth",rays[i]["kind"]))
                else:check(t["observation"] is None and t["physiology"] is None and t["after_react"] is None,"round timing")
                last=r
            except Exception as e:
                raise AssertionError(f"{row['name']}/{dt}/{row['development']}/{kind} step {i}: {e}") from e
    check(i==end and sorted(events)==sorted([x for x in summary["events"] if x[0]<=cut]),"trajectory coverage")
    reach=None
    if c:
        check(rounds==12 and terminal==pred["terminal_round"] and last["native"]["states"]==rename_inventory(pred["states"],m) and last["native"]["stock"]==pred["stock"],"terminal ledger")
        inv={v:k for k,v in m.items()};actual=dict(states=rename_inventory(last["native"]["states"],inv),stock=last["native"]["stock"])
        reach=ref.j04.certificate(actual,kind);check(reach==c["reach"],"actual terminal reachability")
    return dict(index=row["index"],name=row["name"],dt=dt,development=row["development"],continuation=kind,steps=i,max_prefix_residual=max_resid,nonobservation_sha=native_hash.hexdigest(),terminal_round=terminal,reach=reach,coverage=sorted(coverage),final_B_E=last["native"]["states"]["B"]["E"],C3=True)
def material_projection(x):
    # Extract each physical snapshot with actual ordered native recipe, forces,
    # and transaction ledgers. Do not equate or discard physiology for C3:
    # the independent per-row evaluator checks that separately.
    if isinstance(x,dict):
        if "physical" in x and "recipe" in x:
            return {k:x[k] for k in ("step","physical","recipe","recipe_t","connector","vector","history","loss","fracture")}
        branch={k:v for k,a in x.items() if (v:=material_projection(a)) is not None}
        return branch or None
    if isinstance(x,list):
        vals=[material_projection(a) for a in x];return vals if any(v is not None for v in vals) else None
    return None
def historical_near(a,b):
    if isinstance(a,dict) and isinstance(b,dict):
        if a.keys()!=b.keys():return False
        for k,v in a.items():
            if k=="vector":
                x,y=base64.b64decode(v,validate=True),base64.b64decode(b[k],validate=True)
                if len(x)!=len(y) or not near(struct.unpack("<"+"d"*(len(x)//8),x),struct.unpack("<"+"d"*(len(y)//8),y)):return False
            elif not historical_near(v,b[k]):return False
        return True
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(historical_near(x,y) for x,y in zip(a,b))
    if type(a)==int or type(b)==int:return a==b
    return near(a,b)
def compare_pair(a,b,matched):
    for name in ("initial.json","trace.jsonl"):
        with (a/name).open("rb") as f,(b/name).open("rb") as g:
            for i,(x,y) in enumerate(itertools.zip_longest(f,g),1):
                check(x is not None and y is not None,"pair length")
                x,y=json.loads(x),json.loads(y)
                if matched:
                    check(material_projection(x)==material_projection(y),"same-host material projection "+str(i))
                else:
                    check(historical_near(x,y),"archived direct projection "+str(i))
def main(root,dt,indexes=None):
    rows=manifest();refs=oracle();frozen,raw=bank()
    selected=[r for r in rows if r["dt"]==dt and (indexes is None or r["index"] in indexes)]
    check(len(selected)==(8 if indexes is None else len(indexes)),"row selection")
    result=[check_row(r,root/f"row-{r['index']:02d}",frozen,raw,refs) for r in selected]
    by={r["name"]:r for r in result};pairs=0
    for key,a in by.items():
        if key.startswith("direct-") and "relay-"+key[7:] in by:
            b=by["relay-"+key[7:]]
            compare_pair(root/f"row-{a['index']:02d}",root/f"row-{b['index']:02d}",True)
            pairs+=1
    check(pairs==(4 if indexes is None else 0),"matched pair coverage")
    print("PHYSICAL_VERDICT="+json.dumps(dict(dt=dt,rows=result,matched_pairs=pairs,C3=True),sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),float(sys.argv[2]),[int(i) for i in sys.argv[3:]] or None)
