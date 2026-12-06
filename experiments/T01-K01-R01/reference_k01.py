"""K01 independent scalar oracle and prospective input manifest; no native runtime."""
import copy,hashlib,importlib.util,itertools,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-J03"))
from reference import CASES,archive
from scalar_detail import detailed
from evaluate_j03 import bank,groups,canon,near
from fixtures_j03 import cases
spec=importlib.util.spec_from_file_location("k01_j04_reference",ROOT/"T01-J04/reference_j04.py")
j04=importlib.util.module_from_spec(spec);spec.loader.exec_module(j04)
C=json.loads((ROOT/"T01-K01/config.json").read_text())
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def rename_ids(value,m):
    """Transform only declared ID slots, never field names or role names."""
    z=copy.deepcopy(value)
    def ident(x):return m.get(x,x)
    b=z["fixture"]["body"]
    for o in b["organisms"]:
        o["id"]=ident(o["id"])
        for n in o["nodes"]:n["id"]=ident(n["id"])
        for field in ("edges","links"):
            o[field]=[[ident(a),ident(c)] for a,c in o[field]]
    for n in b["raw"]:n["id"]=ident(n["id"])
    b["plastic"]["member"]=ident(b["plastic"]["member"])
    assert b["requests"]==[]
    growth=z["fixture"]["growth"]
    for key in ("owner","anchor","raw"):growth[key]=ident(growth[key])
    bindings=z["bindings"]
    for key in ("core_owner","core_group","competitor","port","converter","connector_member","connector_group","growth_raw","raw_group","plastic_member","plastic_group","donor","sensor_anchor"):
        bindings[key]=ident(bindings[key])
    bindings["core_anchor_members"]=[ident(n) for n in bindings["core_anchor_members"]]
    z["priority"]=[ident(n) for n in z["priority"]]
    z["initial_group_order"]=[[ident(k),[ident(n) for n in ns]] for k,ns in z["initial_group_order"]]
    return z
def shape(x):
    if isinstance(x,dict):return {k:shape(v) for k,v in x.items()}
    if isinstance(x,list):return [shape(v) for v in x]
    return type(x).__name__
def positions(q,extra=False):
    p=dict(AP=[0,q["y"]],AC=[0,q["y"]-.5],S=[0,q["ys"]],T=[0,q["yt"]],R=[0,q["R"]],BP=[1,0],BC=[1.5,0],donor=[.5,0])
    if extra:p["BI"]=[1.5,.5]
    return p
def group_rows(q,extra=False):
    return [(k,n+["BI"] if extra and k=="B" else n,v) for k,n,v in groups(q)]
def geometry(p,g):
    keys=[n for _,ns,_ in g for n in ns]
    assert len(keys)==len(set(keys)) and set(keys)==set(p)
    part={n:k for k,ns,_ in g for n in ns}
    stats=[]
    for k,ns,v in g:
        n=len(ns);center=[sum(p[x][j] for x in ns)/n for j in (0,1)]
        I=.025*n+sum(math.dist(p[x],center)**2 for x in ns)
        stats.append(dict(group=k,mass=n,center=center,I=I,velocity=[0,v],P=[0,n*v],K=.5*n*v*v,L=center[0]*n*v))
    gap=min(math.dist(a,b)-.5 for a,b in itertools.combinations(p.values(),2))
    # independent 2D forward sphere ray from AP's material surface
    x,y=p["AP"];origin=(x,y+.25);hits=[];amb=[]
    for n,(a,b) in p.items():
        if part[n]==part["AP"]:continue
        dx=a-origin[0];dy=b-origin[1];disc=.25**2-dx*dx
        if disc<0:continue
        roots=(dy-math.sqrt(disc),dy+math.sqrt(disc))
        if (abs(disc)<=1e-12 and dy>=-1e-8) or any(abs(t)<=1e-8 for t in roots):amb.append(n)
        hits.extend((t,n) for t in roots if t>=0)
    hits.sort()
    d=hits[0][0] if hits else None
    tied=sorted({n for t,n in hits if d is not None and abs(t-d)<=1e-8})
    ray=dict(kind="ambiguous" if amb else "absent" if d is None else "in-range" if d<=1 else "overrange",distance=d,tied=tied,ambiguous=sorted(amb))
    return gap,stats,ray
def config_for(base,variant):
    b=copy.deepcopy(base);b["sensor"]=True
    extra=variant["extra"]
    if extra:
        o=next(o for o in b["body"]["organisms"] if o["id"]==extra["owner"])
        o["nodes"].append(copy.deepcopy(extra["node"]));o["edges"].append(extra["edge"])
    # explicitly preserve legacy compiler order before applying ID transformation
    order=[]
    for o in sorted(b["body"]["organisms"],key=lambda x:x["id"]):
        ns=sorted(o["nodes"],key=lambda n:n["id"])
        assert len({n["id"] for n in ns})==len(ns)
        roles={n["id"]:n["role"] for n in ns}
        edges={tuple(sorted(e)) for e in o["edges"]}
        assert all(set(e)<=roles.keys() and len(set(e))==2 for e in edges)
        assert all(tuple(sorted(e)) in edges and all(roles[n]!="inert" for n in e) for e in o["links"])
        pos={n["id"]:n["p"] for n in ns}
        assert all(abs(math.dist(pos[a],pos[z])-.5)<=1e-12 for a,z in edges)
        reached={ns[0]["id"]}
        while True:
            nxt=reached|{z for e in edges if reached.intersection(e) for z in e}
            if nxt==reached:break
            reached=nxt
        assert reached==set(roles)
        o["nodes"]=ns
        order.append([o["id"],[n["id"] for n in ns]])
    order.extend([["raw:R",["R"]],["donor",["donor"]],["A:satellite",["S"]],["A:remodel",["T"]]])
    assert len({n for _,ns in order for n in ns})==sum(len(ns) for _,ns in order)
    out=dict(fixture=b,priority=C["priority"],bindings=C["legacy_bindings"],initial_group_order=order)
    m=variant["rename"];z=rename_ids(out,m)
    assert len(set(m.values()))==len(m), ("noninjective ID map",variant["id"])
    assert shape(z)==shape(out), ("schema changed",variant["id"])
    assert rename_ids(z,{v:k for k,v in m.items()})==out, ("ID inverse",variant["id"])
    assert z["fixture"]["body"]["donor"]==out["fixture"]["body"]["donor"]
    assert z["bindings"]["donor"]==m.get("donor","donor")
    assert z["priority"]==[m.get(n,n) for n in out["priority"]]
    assert len({k for k,_ in z["initial_group_order"]})==len(order)
    return z
def predicted_state(q,extra):
    def node(role):return dict(fuel=0,integrity=2 if role else 0,precursor=2 if role else 0,waste=0)
    a=dict(AP=node(True),AC=node(True),R=node(False),T=node(False))
    assert q["m"]==3 and q["locked"] and not q["connected"] and q["E"]==0 and q["rounds"]==28
    b=dict(BP=node(True),BC=node(True))
    if extra:b["BI"]=node(False)
    return dict(states=dict(A=dict(nodes=a,E=q["E"],Q=q["Q"]),B=dict(nodes=b,E=2*q["rounds"],Q=3*q["rounds"])),stock=dict(x=100-q["rounds"],d=100-q["rounds"],z=q["rounds"]))
def continuation(q,dt,extra,kind):
    initial=predicted_state(q,extra);pred=j04.predict(initial,kind)
    reach=j04.certificate(pred,kind)
    want={"local-wear":(8,0,4,68),"local-no-wear":(None,24,0,60),"remote-wear":(None,0,12,72)}[kind]
    ev=[r["events"][0]["accepted"] for r in pred["rows"]]
    actual=(pred["terminal_round"],pred["states"]["A"]["E"],sum(not x["basal"] for x in ev),pred["stock"]["x"])
    assert actual==want and pred["stock"]==dict(x=want[3],d=want[3],z=100-want[3])
    assert pred["states"]["B"]["E"]==initial["states"]["B"]["E"]-12 and pred["states"]["B"]["Q"]==initial["states"]["B"]["Q"]+12
    expected_counts={"local-wear":[4,4,4,8,2,2],"local-no-wear":[12,12,12,12,0,0],"remote-wear":[0,0,0,0,0,0]}[kind]
    assert [sum(x[op] for x in ev) for op in j04.d09.OPS]==expected_counts
    if kind=="local-wear":assert all(pred["states"]["A"]["nodes"][k]==dict(fuel=0,integrity=0,precursor=0,waste=4) for k in ("AP","AC"))
    p0=positions(q,extra);g=group_rows(q,extra);vs={n:v for _,ns,v in g for n in ns};vs["donor"]=vs["AP"]
    off=.75 if kind=="remote-wear" else .5
    p0["donor"]=[-off,p0["AP"][1]]
    g=[(k,ns,vs["donor"] if k=="donor" else v) for k,ns,v in g]
    ex=dict(dP=[0,vs["donor"]],dL=-off*vs["donor"],dK=.5*vs["donor"]**2)
    min_gap=math.inf;ray=[];h=hashlib.sha256()
    for i in range(round(.24/dt)+1):
        p={n:[x,y+vs[n]*i*dt] for n,(x,y) in p0.items()}
        gap,stats,sense=geometry(p,g);min_gap=min(min_gap,gap)
        assert abs(math.dist(p["AP"],p["donor"])-off)<=1e-10
        assert all(math.dist(p[n],p["donor"])>.5+1e-8 for n in p if n not in ("AP","donor"))
        assert abs(math.dist(p["AP"],p["AC"])-.5)<=1e-10
        assert math.dist(p["BP"],p["donor"])>.5+1e-8
        if i and i%round(.02/dt)==0:
            assert sense["kind"]!="ambiguous"
            ray.append(dict(step=round(.56/dt)+i,ray=sense))
        h.update(canon(dict(i=i,pos=p,groups=stats,ray=sense))+b"\n")
    assert min_gap>=-1e-10
    return dict(kind=kind,pred=pred,reach=reach,exchange=ex,min_gap=min_gap,rays=ray,trace_sha256=h.hexdigest())
def main():
    frozen,raw=bank()
    fixture={(c["id"],dt):c for c,dt in cases()}
    assert C["dt"]==[.001,.0005]
    ref=[];manifest=[];oracle={};prefix={}
    # all original C1 rows and refinement, not only selected K01 inputs
    for dt in C["dt"]:
        for case in CASES:
            q,ini,pre,post=detailed(case,dt,raw[dt])
            assert canon(q)==canon(frozen[case[0],dt]) and all(q["checks"].values())
            if case[0] in C["development_cases"]:prefix[case[0],dt]=(q,ini,pre,post)
    for case in CASES:assert frozen[case[0],.0005]["max_residual"]<=.75*frozen[case[0],.001]["max_residual"]
    for variant in C["variants"]:
        name=variant["id"];extra=variant["extra"] is not None
        for dt in C["dt"]:
            for dev in C["development_cases"]:
                q,ini,pre,post=prefix[dev,dt]
                print("INPUT_CHECK="+json.dumps(dict(variant=name,dt=dt,development=dev),sort_keys=True),flush=True)
                inp=config_for(fixture[dev,dt],variant)
                cut=round(.56/dt);samples=[ini]+pre[:cut]+post[:cut]
                gmin=math.inf;h=hashlib.sha256()
                for z in samples:
                    p=positions(z,extra);g=group_rows(z,extra);gap,stats,_=geometry(p,g);gmin=min(gmin,gap)
                    B=next(x for x in stats if x["group"]=="B")
                    assert abs(B["I"]-(.4083333333333333 if extra else .175))<=1e-12
                    assert B["velocity"]==[0,0] and sum(x["mass"] for x in stats)==8+extra
                    assert abs(math.dist(p["BP"],p["donor"])-.5)<=1e-12 and abs(math.dist(p["BP"],p["BC"])-.5)<=1e-12
                    h.update(canon(dict(pos=p,groups=stats))+b"\n")
                assert gmin>=-1e-10
                obs=[(ini,0)]+[(z,z["i"]) for z in pre[:cut] if z["i"]%round(.02/dt)==0]
                rays=[dict(step=i,ray=geometry(positions(z,extra),group_rows(z,extra))[2]) for z,i in obs]
                assert all(x["ray"]["kind"]!="ambiguous" for x in rays)
                oracle[name,dt,dev]=rays
                end=post[cut-1]
                row=dict(variant=name,dt=dt,development=dev,input_sha256=sha(inp),prefix_sha256=h.hexdigest(),minimum_gap=gmin,rays=rays,cut_inventory=dict(E=end["E"],Q=end["Q"],rounds=end["rounds"],connected=end["connected"],m=end["m"],locked=end["locked"]))
                if dev=="grown-plus":row["continuations"]=[continuation(end,dt,extra,k) for k in C["continuations"]]
                ref.append(row)
                for kind in C["continuations"] if dev=="grown-plus" else [None]:
                    for enabled in ([True,False] if name=="legacy" and kind=="local-wear" else [True]):
                        data=copy.deepcopy(inp);data["fixture"]["sensor"]=enabled
                        manifest.append(dict(variant=name,dt=dt,development=dev,continuation=kind,sensor=enabled,input=data,cut_s=C["cuts_s"] if kind else C["cuts_s"][:1],end_s=.80 if kind else .56))
        for dt in C["dt"]:
            rays=oracle[name,dt,"grown-plus"]+oracle[name,dt,"ungrown-plus"]
            assert any(x["ray"]["kind"]=="in-range" and x["step"]*dt<.145 for x in rays)
            assert any(x["ray"]["kind"]=="in-range" and x["step"]*dt>=.145 for x in rays)
            assert any(x["ray"]["kind"] in ("absent","overrange") and x["step"]*dt>.54 for x in rays)
    assert len(manifest)==32 and sum(x["continuation"] is not None for x in manifest)==20
    assert all(oracle["legacy",d,c]==oracle["renamed",d,c] for d in C["dt"] for c in C["development_cases"])
    # Archive-independent analytic prediction checked against stored original viability verdict.
    old=json.loads((ROOT.parent/"results/T01-J04-R03/native-verdict.json").read_text())
    for row in ref:
        for c in row.get("continuations",[]):
            o=next(x for x in old["rows"] if x["dt"]==row["dt"] and x["kind"]==c["kind"])
            assert c["pred"]["stock"]==o["stock"] and c["pred"]["terminal_round"]==o["terminal_round"] and c["reach"]==o["reach"]
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    for name,value in (("manifest",manifest),("oracle",ref)):
        (out/(name+".json")).write_bytes(canon(value)+b"\n")
    summary=dict(pass_all=True,original_scalar_rows=22,manifest_rows=len(manifest),prefix_reference_rows=len(ref),manifest_sha256=sha(manifest),oracle_sha256=sha(ref),min_gap=min(x["minimum_gap"] for x in ref),continuation_min_gap=min(c["min_gap"] for x in ref for c in x.get("continuations",[])),reserved_mass=9,reserved_I=.4083333333333333,archive_bytes=127806312+22771475+47540787)
    print("REFERENCE="+json.dumps(summary,sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":main()
