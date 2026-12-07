"""B01 offline C3 evaluator, adapted from frozen K01 evaluate_full.py.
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
    raw=gzip.decompress(base64.b64decode((ROOT.parent/"results/T02-B01"/(name+".json.gz.b64")).read_text().strip(),validate=True))
    assert hashlib.sha256(raw).hexdigest()==expected
    return json.loads(raw)
def manifest():return load("manifest","2629ce11ed1dca29b1ed8d3b712f94a62c55c93c782f893daa94aea7d5bdb62f")
def oracle():return load("oracle","708311e004ac4ee882a1795c92a99d35819dbb37c949e5a8b5225b77922ec7f2")
def check(x,why):
    if not x:raise AssertionError(why)
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def node(active):return dict(fuel=0,integrity=2 if active else 0,precursor=2 if active else 0,waste=0)
def names(row):
    return {},row["name"].startswith("line-")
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
def topology(q,extra,m):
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
    return dict(owners={f(n):f(a) for n,a in owners.items()},roles={f(a):{f(n):r for n,r in rr.items()} for a,rr in roles.items()},edges={f(a):sorted(sorted([f(p),f(q)]) for p,q in es) for a,es in edges.items()},links={f(a):[[f(p),f(q)] for p,q in es] for a,es in links.items()})
def normalized_topology(r):
    t=copy.deepcopy(r["topology"]);t["edges"]={a:sorted(sorted(e) for e in es) for a,es in t["edges"].items()};return t
def ledger(r,q,extra,m,dt,e0):
    t=topology(q,extra,m);check(normalized_topology(r)==t,"owner/role/edge/link")
    f=r["fracture"];a=m.get("A","A");b=m.get("B","B");rounds=q["rounds"]
    expected={a:dict(nodes={n:node(v!="inert") for n,v in t["roles"][a].items()},E=q["E"],Q=q["Q"]),b:dict(nodes={n:node(v!="inert") for n,v in t["roles"][b].items()},E=e0+2*rounds,Q=3*rounds)}
    check(r["states"]==expected and r["stock"]==dict(x=100-rounds,z=rounds,d=100-rounds),"integer ledger")
    check(f["connected"]==q["connected"] and near(f["rest"],q["rest"]) and f["broken"]==q["broken"] and f["deficits"]==q["deficits"] and near(f["sink"],q["sink"]) and f["precursor"]==q["prec"] and f["bulk_units"]==47 and f["link"]==int(q["connected"]) and sum(f[k] for k in ("precursor","bulk_units","link","waste"))==50,"connector inventory")
    hist=[dict(step=round(.145/dt),owner=a,anchor=m.get("AP","AP"),raw=m.get("R","R"))] if q["m"]==3 else []
    check(r["history"]==hist and near(r["loss"],q["loss"]),"growth ledger")
def sample(r,q,extra,m,dt,e0):
    p,g=model(q,extra);mechanics(r,p,g,m,dt,q["i"],q["connected"],q["rest"],q["U"]);ledger(r,q,extra,m,dt,e0)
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
        a=m.get(ex["owner"],ex["owner"]);p=m.get(ex["owner"]+"P",ex["owner"]+"P");c=m.get(ex["owner"]+"C",ex["owner"]+"C");acc=ex["accepted"];geo=e["geometry"];gp=geo["ports"][p]
        check(e["owner"]==a and e["obs"]["touch"]=={p:ex["touch"]} and near(e["obs"]["reserve_J"],.025*pre["states"][a]["E"],1e-12),"physiology boundary")
        gap=math.dist(z["pos"][p],z["pos"][donor])-.5;speed=math.dist(z["bodies"][part[p]]["V"],z["bodies"][part[donor]]["V"])
        check(near(gp["geometric"],gap) and near(gp["native"],min(2.,gap)) and near(geo["relative_speed"][p],speed) and (abs(gap)<=1e-8 and speed<=1e-8)==ex["touch"],"physiology contact")
        check(len(geo["links"])==1 and geo["links"][0]["edge"]==[p,c] and near(geo["links"][0]["native"],0.) and near(geo["links"][0]["geometric"],0.),"nutrient link")
        check(e["intake"]==[[p,acc["intake"]]] and e["accepted"]==([[p,c]] if acc["transfer"] else []) and e["converts"]==[[c,acc["convert"]]] and e["basal"]==acc["basal"],"accepted operations")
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
    e0=next(x["E"] for x in row["input"]["fixture"]["body"]["organisms"] if x["id"]=="B")
    kind=row["continuation"];c=o["continuation"];check(bool(c)==bool(kind),"continuation reference");pred=c["pred"] if c else None
    rays={x["step"]:x["ray"] for x in o["prefix"]["rays"]+(c["rays"] if c else [])};period=round(.02/dt);cut=round(.56/dt);end=round(row["end_s"]/dt)
    initial=json.loads((out/"initial.json").read_text());init=initial["record"];sample(init["native"],ini,extra,m,dt,e0);sense(initial["observation"],init["native"],rays[0],m,True,True)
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
                    pr,po=pre[i-1],post[i-1];pp=t["prefix_post"];q=pp["native"];sample(p,pr,extra,m,dt,e0);sample(q,po,extra,m,dt,e0)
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
                        chem=o["competitor_rounds"][pr["rounds"]];check(chem["round"]==pr["rounds"]+1,"reference round")
                        expected_events=prefix_events(pr);expected_events[1]["accepted"]=chem["accepted"]
                        actual_events(t["physiology"],p,t["after_react"],expected_events,m)
                        after=t["after_react"];want=copy.deepcopy(p["states"]);basal=int(pr["E"]>0)
                        want["A"]["E"]-=basal;want["A"]["Q"]+=basal
                        b=chem["state"];want["B"]["E"]=b[2];want["B"]["Q"]=b[12]
                        check(after["states"]==want and after["stock"]==dict(x=b[9],z=b[10],d=b[11]),"prefix reaction exact integer ledger")
                    events+=transactions(t,m,dt,i,pr,po,case)
                    if i==cut and c:
                        ex=t["boundary"];check(ex is not None and ex["pre"]==pp and ex["post"]==r and ex["exchange"]==r["exchange"],"exchange witness")
                        b=r["exchange"];check(all(near(b[k],c["exchange"][k],1e-12) for k in ("dP","dK","dL")),"boundary flux")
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
                        check(n["states"]==rename_inventory(expected["states"],m) and n["stock"]==expected["stock"],"D09 round ledger")
                        owner=n["states"][m.get("A","A")];trap=owner["E"]==0 and owner["nodes"][m.get("AC","AC")]["integrity"]==0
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
def main(root,dt,indexes=None):
    rows=manifest();refs=oracle();frozen,raw=bank()
    selected=[r for r in rows if r["dt"]==dt and (indexes is None or r["index"] in indexes)]
    check(len(selected)==(7 if indexes is None else len(indexes)),"row selection")
    result=[check_row(r,root/f"row-{r['index']:02d}",frozen,raw,refs) for r in selected]
    by={r["name"]:r for r in result}
    if "direct" in by and "adapter" in by:
        a,b=by["direct"],by["adapter"]
        check(a["nonobservation_sha"]==b["nonobservation_sha"],"direct/adapter trajectory")
        p=root/f"row-{a['index']:02d}";q=root/f"row-{b['index']:02d}"
        for n in ("initial.json","trace.jsonl"):
            with (p/n).open("rb") as f,(q/n).open("rb") as g:
                check(hashlib.file_digest(f,"sha256").digest()==hashlib.file_digest(g,"sha256").digest(),"direct/adapter full trace "+n)
    print("PHYSICAL_VERDICT="+json.dumps(dict(dt=dt,rows=result,C3=True),sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),float(sys.argv[2]),[int(i) for i in sys.argv[3:]] or None)
