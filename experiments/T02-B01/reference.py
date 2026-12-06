"""Independent scalar feasibility and frozen literal description manifest for B01.
No native simulator, constructor or native trajectory imports."""
import base64,copy,gzip,hashlib,itertools,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"T01-K01-R01"))
import reference_k01 as ref
from evaluate_j03 import bank,canon,CASES
from scalar_detail import detailed
J=ref.j04
def ck(x,msg):
    if not x:raise AssertionError(msg)
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def load(name,want):
    raw=gzip.decompress(base64.b64decode((ROOT.parent/"results/T01-K01-R01"/(name+".json.gz.b64")).read_text().strip(),validate=True))
    ck(hashlib.sha256(raw).hexdigest()==want,"archive hash "+name)
    return json.loads(raw)
def node(active):return dict(fuel=0,integrity=2 if active else 0,precursor=2 if active else 0,waste=0)
def extra_geometry(q,line):
    p=ref.positions(q);g=ref.group_rows(q)
    if line:
        p.update(N1=[2.,0.],N2=[2.5,0.])
        g=[(k,ns+["N1","N2"] if k=="B" else ns,v) for k,ns,v in g]
    return p,g
def geom(p,g,line,baseline):
    gap,stats,ray=ref.geometry(p,g)
    b=next(x for x in stats if x["group"]=="B")
    ck(b["velocity"]==[0,0] and b["mass"]==(4 if line else 2),"stationary competitor")
    ck(abs(b["I"]-(1.35 if line else .175))<=1e-12 and b["center"]==([1.75,0.] if line else [1.25,0.]),"competitor mass properties")
    ck(sum(x["mass"] for x in stats)==(10 if line else 8) and gap>=-1e-10,"material/overlap")
    if line:
        ck(all(math.dist(p[n],p[k])>.5+1e-8 for n in ("N1","N2") for k in p if k not in ("BP","BC","N1","N2")),"new intergroup contact")
        ck(ray==baseline,"new occlusion")
    return gap,stats,ray
def ops(row):
    b=row["input"]["bindings"];kind=row["continuation"]
    return dict(times=dict(pulse_end=.06,growth=.145,history_start=.24,history_end=.44,remodel_end=.54,exchange=.56,physiology_period=.02),end_s=row["end_s"],exchange=None if kind is None else dict(at=.56,carrier=b["donor"],anchor=b["port"],offset_m=[-.5,0.]),wear_owners=[b["core_owner"]] if kind=="local-wear" else [])
def description(inp,dt,op):
    # Reference serializes an explicit specification, not the production adapter.
    f=inp["fixture"];b=f["body"];bind=inp["bindings"]
    org=[]
    for o in b["organisms"]:
        org.append(dict(id=o["id"],nodes=[dict(id=n["id"],p_m=n["p"],mass_kg=1,radius_m=.25,role=n["role"]) for n in o["nodes"]],rigid_edges=o["edges"],transport_links=o["links"],velocity=o["velocity"],reserve_quanta=o["E"]))
    raw=b["raw"][0];pl=b["plastic"];d=b["donor"];fr=b["fracture"]
    return dict(schema=1,labels=dict(fixture=f["id"],body=b["id"]),organisms=org,raw=dict(id=raw["id"],p_m=raw["p"],velocity=raw["velocity"],mass_kg=1,radius_m=.25),connector=dict(id=bind["connector_member"],mass_kg=1,radius_m=.25,rest_m=.85,u=fr["u"],mode=fr["mode"],precursor=fr["precursor"],threshold=fr["threshold"]),plastic_member=dict(id=pl["member"],p_m=pl["position"],velocity=pl["velocity"],mass_kg=1,radius_m=.25),donor=dict(id=bind["donor"],p_m=d["p"],velocity=d["velocity"],stock=d["x"],mass_kg=1,radius_m=.25),priority=inp["priority"],group_order=inp["initial_group_order"],bindings=bind,dt=dt,profile=dict(command=f["command"],motor=f["motor"],sensor=f["sensor"],growth=f["growth"],plastic=f["plastic"],rounds=b["rounds"],requests=b["requests"],operations=op))
def prefix_chem(e0,rounds,line):
    # Independent D09 delta law for competitor, contact maintained; core scalar basal
    # and mechanical debits evaluated separately by J03 detailed reference.
    s=(0,0,e0,2,2,2,2,0,0,100,0,100,0);initial=s;rows=[]
    for i in range(1,rounds+1):
        accepted={}
        for op in J.d09.OPS:
            nxt=J.d09.transitions(s,True,True,False).get(op)
            accepted[op]=nxt is not None
            if nxt is not None:s=nxt
            ck(J.d09.valid(s,initial) and J.d09.units(s)==J.d09.units(initial),"B balance")
        ck(s[2]==e0+2*i and s[12]==3*i and s[9:12]==(100-i,i,100-i),"B recurrence")
        rows.append(dict(round=i,state=list(s),accepted=accepted))
    return rows
def prefix(dev,dt,raw,frozen,line):
    case=next(c for c in CASES if c[0]==dev)
    summary,ini,pre,post=detailed(case,dt,raw[dt]);ck(canon(summary)==canon(frozen[dev,dt]) and all(summary["checks"].values()),"frozen J03 scalar")
    cut=round(.56/dt);h=hashlib.sha256();minimum=math.inf;rays=[]
    for q in [ini]+pre[:cut]+post[:cut]:
        p,g=extra_geometry(q,line)
        base=ref.geometry(*extra_geometry(q,False))[2]
        gap,stats,ray=geom(p,g,line,base);minimum=min(gap,minimum)
        ck(abs(math.dist(p["BP"],p["donor"])-.5)<=1e-12 and abs(math.dist(p["AP"],p["AC"])-.5)<=1e-10,"prefix contact geometry")
        h.update(canon(dict(pos=p,groups=stats))+b"\n")
    for q in [ini]+[q for q in pre[:cut] if q["i"]%round(.02/dt)==0]:
        ray=ref.geometry(*extra_geometry(q,line))[2];ck(ray["kind"]!="ambiguous","ray ambiguity")
        rays.append(dict(step=q["i"],ray=ray))
    return dict(prefix_sha256=h.hexdigest(),minimum_gap=minimum,rays=rays,summary=summary),post[cut-1]
def continued(q,dt,line,e0,kind,old):
    init=ref.predicted_state(q,False);b=init["states"]["B"];b["E"]+=e0
    if line:b["nodes"].update(N1=node(False),N2=node(False))
    pred=J.predict(init,kind);reach=J.certificate(pred,kind)
    ck(reach==old["reach"] and pred["terminal_round"]==old["pred"]["terminal_round"] and pred["stock"]==old["pred"]["stock"],"closure/stock reference")
    for got,prev in zip(pred["rows"],old["pred"]["rows"]):
        want=copy.deepcopy(prev);want["states"]["B"]["E"]+=e0
        if line:want["states"]["B"]["nodes"].update(N1=node(False),N2=node(False))
        ck(got==want,"independent continuation recurrence")
    p0,g0=extra_geometry(q,line);vs={n:v for _,ns,v in g0 for n in ns};vs["donor"]=vs["AP"]
    p0["donor"]=[-.5,p0["AP"][1]];g0=[(k,ns,vs["donor"] if k=="donor" else v) for k,ns,v in g0]
    h=hashlib.sha256();minimum=math.inf;rays=[]
    for i in range(round(.24/dt)+1):
        p={n:[x,y+vs[n]*i*dt] for n,(x,y) in p0.items()}
        basep={k:v for k,v in p.items() if k not in ("N1","N2")};baseg=[(k,[n for n in ns if n not in ("N1","N2")],v) for k,ns,v in g0]
        gap,stats,ray=geom(p,g0,line,ref.geometry(basep,baseg)[2]);minimum=min(gap,minimum)
        ck(abs(math.dist(p["AP"],p["donor"])-.5)<=1e-10 and all(math.dist(p[n],p["donor"])>.5+1e-8 for n in p if n not in ("AP","donor")),"continuation contact")
        if i and i%round(.02/dt)==0:
            ck(ray["kind"]!="ambiguous","ray ambiguity");rays.append(dict(step=round(.56/dt)+i,ray=ray))
        h.update(canon(dict(i=i,pos=p,groups=stats,ray=ray))+b"\n")
    ck(rays==old["rays"],"continuation ray")
    ex=dict(dP=[0,vs["donor"]],dL=-.5*vs["donor"],dK=.5*vs["donor"]**2)
    ck(ex==old["exchange"],"boundary flux")
    if not line:ck(h.hexdigest()==old["trace_sha256"],"legacy continuation geometry hash")
    return dict(pred=pred,reach=reach,exchange=ex,minimum_gap=minimum,rays=rays,trace_sha256=h.hexdigest())
def main(out):
    manifest=load("manifest","bb42cbbc0bab6717d870bd389278a803548378ec75ffae0d2a8961edc3157223")
    oracle=load("oracle","1c1355ed18a370d30aeab8085fc400f484452216ea7270e57f3c954d860def55")
    frozen,raw=bank();rows=[];preds=[];cache={}
    cases=[("direct",False,0,"grown-plus","local-wear"),("adapter",False,0,"grown-plus","local-wear"),("line-wear",True,0,"grown-plus","local-wear"),("line-no-wear",True,0,"grown-plus","local-no-wear"),("line-fixed",True,0,"grown-fixed-plus",None),("line-ungrown",True,0,"ungrown-plus",None),("line-E3",True,3,"grown-plus","local-wear")]
    for dt in (.001,.0005):
        for name,line,e0,dev,kind in cases:
            print("REFERENCE_CASE="+str((dt,name)),flush=True)
            old=next(r for r in manifest if r["variant"]=="legacy" and r["dt"]==dt and r["development"]==dev and r["continuation"]==kind and r["sensor"])
            old_o=next(r for r in oracle if r["variant"]=="legacy" and r["dt"]==dt and r["development"]==dev)
            inp=copy.deepcopy(old["input"]);b=next(o for o in inp["fixture"]["body"]["organisms"] if o["id"]=="B");b["E"]=e0
            if line:
                b["nodes"] += [dict(id="N1",p=[2.,0.],role="inert"),dict(id="N2",p=[2.5,0.],role="inert")]
                b["edges"] += [["BC","N1"],["N1","N2"]]
                next(g for g in inp["initial_group_order"] if g[0]=="B")[1].extend(["N1","N2"])
            row=dict(index=len(rows),name=name,dt=dt,development=dev,continuation=kind,end_s=old["end_s"],cut_s=old["cut_s"],input=inp)
            op=ops(row);desc=description(inp,dt,op)
            row.update(operations=op,description=desc,input_sha256=sha(inp),operations_sha256=sha(op),description_sha256=sha(desc))
            if not line:ck(inp==old["input"] and sha(inp)==old_o["input_sha256"],"baseline mapping")
            key=(dev,dt,line)
            if key not in cache:cache[key]=prefix(dev,dt,raw,frozen,line)
            pr,q=cache[key];ck(pr["rays"]==old_o["rays"],"prefix ray")
            if not line:ck(pr["prefix_sha256"]==old_o["prefix_sha256"],"legacy prefix hash")
            chem=prefix_chem(e0,q["rounds"],line)
            cont=None
            if kind:
                oc=next(c for c in old_o["continuations"] if c["kind"]==kind)
                cont=continued(q,dt,line,e0,kind,oc)
            rows.append(row);preds.append(dict(index=row["index"],prefix=pr,competitor_rounds=chem,cut_core=dict(E=q["E"],Q=q["Q"],rounds=q["rounds"]),continuation=cont))
    ck(len(rows)==14 and sum(r["continuation"] is not None for r in rows)==10,"matrix")
    for d in (.001,.0005):
        a,b=[r for r in rows if r["dt"]==d and r["name"] in ("direct","adapter")]
        ck(a["description"]==b["description"] and a["input_sha256"]==b["input_sha256"],"paired baseline")
    out.mkdir(parents=True,exist_ok=False)
    for n,x in (("manifest",rows),("oracle",preds)):
        raw=canon(x);(out/(n+".json")).write_bytes(raw)
        print(n.upper()+"_SHA="+hashlib.sha256(raw).hexdigest(),flush=True)
    print("REFERENCE_VERDICT="+json.dumps(dict(C1=True,rows=len(rows),full=10,prefix=4,reserved_mass=10,competitor_mass=4,competitor_I=1.35,final=[dict(index=x["index"],E_B=x["continuation"]["pred"]["states"]["B"]["E"] if x["continuation"] else x["competitor_rounds"][-1]["state"][2],terminal=x["continuation"]["pred"]["terminal_round"] if x["continuation"] else None) for x in preds]),sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
