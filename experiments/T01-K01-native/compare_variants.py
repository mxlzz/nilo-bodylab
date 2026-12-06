"""Cross-variant measured trace comparison, independent of native implementation.
Typed identity slots only. No physical projection is used by the per-variant evaluator.
"""
import base64,copy,itertools,json,struct,sys
from pathlib import Path
from evaluate_full import manifest,names,near,check
def decode(v):
    raw=base64.b64decode(v,validate=True)
    return [x[0] for x in struct.iter_unpack("<d",raw)]
def project_native(r,m,extra=False):
    r=copy.deepcopy(r);f=lambda x:m.get(x,x)
    t=r["topology"];z=r["physical"]
    t["owners"]={f(n):f(a) for n,a in t["owners"].items() if not(extra and n=="BI")}
    t["roles"]={f(a):{f(n):role for n,role in rr.items() if not(extra and n=="BI")} for a,rr in t["roles"].items()}
    t["edges"]={f(a):sorted(sorted(f(n) for n in e) for e in es if not(extra and "BI" in e)) for a,es in t["edges"].items()}
    t["links"]={f(a):[[f(n) for n in e] for e in es] for a,es in t["links"].items()}
    r["states"]={f(a):dict(E=q["E"],Q=q["Q"],nodes={f(n):b for n,b in q["nodes"].items() if not(extra and n=="BI")}) for a,q in r["states"].items()}
    for g in r["recipe"]:
        g["key"]=f(g["key"]);g["members"]=[[f(n),p] for n,p in g["members"] if not(extra and n=="BI")]
    r["history"]=[dict(x,owner=f(x["owner"]),anchor=f(x["anchor"]),raw=f(x["raw"])) for x in r["history"]]
    z["pos"]={f(n):p for n,p in z["pos"].items() if not(extra and n=="BI")}
    z["contacts"]=sorted([dict(names=sorted(f(n) for n in q["names"]),dist=q["dist"]) for q in z["contacts"] if not(extra and "BI" in q["names"])],key=lambda q:q["names"])
    if extra:
        # Independent evaluator checks actual B M,C,I and whole scene including BI.
        # Compare common material positions, all other body stats, B velocity and
        # angular/linear momentum, K, as well as global balances and ledgers.
        i=next(i for i,g in enumerate(r["recipe"]) if g["key"]=="B")
        for k in ("M","C","I"):z["bodies"][i].pop(k)
        r.pop("vector") # different native model, no vector-coordinate equivalence claimed
    else:r["vector"]=decode(r["vector"])
    return r
def compare_native(a,b,m,extra):
    a=project_native(a,{},False);b=project_native(b,m,extra)
    if extra:
        i=next(i for i,g in enumerate(a["recipe"]) if g["key"]=="B")
        for k in ("M","C","I"):a["physical"]["bodies"][i].pop(k)
        a.pop("vector")
    for k in ("step","topology","states","stock","history"):check(a[k]==b[k],"mapped discrete "+k)
    for k in ("connected","precursor","link","waste","bulk_units","broken","deficits","rejections"):
        check(a["fracture"][k]==b["fracture"][k],"mapped connector "+k)
    check(near(a["physical"]["t"],b["physical"]["t"],1e-10),"mapped clock")
    check(near(a,b,1e-8),"mapped native state")
def map_request(q,m):
    return {k:m.get(v,v) if k in ("owner","anchor","raw","carrier") else v for k,v in q.items()}
def compare_exchange(a,b,m):
    if a is None or b is None:check(a is b,"mapped exchange presence");return
    b=copy.deepcopy(b);b["request"]=map_request(b["request"],m);check(near(a,b),"mapped boundary")
def compare_record(a,b,m,extra):
    compare_native(a["native"],b["native"],m,extra)
    check(near(a["actuator"],b["actuator"]) and near(a["remodel"],b["remodel"]),"mapped driver state")
    compare_exchange(a["exchange"],b["exchange"],m)
def compare_obs(a,b,m):
    if a is None or b is None:check(a is b,"mapped observation timing");return
    b=copy.deepcopy(b);b["private"]["hit"]=m.get(b["private"]["hit"],b["private"]["hit"])
    check(near(a,b),"mapped perception")
def compare_reactions(a,b,m):
    if a is None or b is None:check(a is b,"mapped reaction timing");return
    b=copy.deepcopy(b);f=lambda x:m.get(x,x)
    for e in b:
        e["owner"]=f(e["owner"]);e["obs"]["touch"]={f(k):v for k,v in e["obs"]["touch"].items()}
        for k in ("intake","converts","repairs"):e[k]=[[f(n),v] for n,v in e[k]]
        e["accepted"]=[[f(p),f(q)] for p,q in e["accepted"]]
        g=e["geometry"];g["ports"]={f(k):v for k,v in g["ports"].items()};g["relative_speed"]={f(k):v for k,v in g["relative_speed"].items()}
        for l in g["links"]:l["edge"]=[f(n) for n in l["edge"]]
    check(len(a)==len(b),"mapped reaction count")
    for x,y in zip(a,b):
        for k in ("owner","intake","converts","repairs","accepted","basal"):check(x[k]==y[k],"mapped reaction "+k)
        check(x["obs"]["touch"]==y["obs"]["touch"] and near(x,y),"mapped reaction geometry")
def compare_transactions(a,b,m,extra):
    check(len(a)==len(b),"mapped transaction count")
    for x,y in zip(a,b):
        for k in ("pre","post"):
            check((k in x)==(k in y),"mapped transaction record")
            if k in x:compare_native(x[k],y[k],m,extra)
        y={k:v for k,v in y.items() if k not in ("pre","post")}
        if "request" in y:y["request"]=map_request(y["request"],m)
        check(near({k:v for k,v in x.items() if k not in ("pre","post")},y),"mapped transaction")
def compare_step(a,b,m,extra):
    compare_native(a["pre"],b["pre"],m,extra)
    if a["after_react"] is None or b["after_react"] is None:check(a["after_react"] is b["after_react"],"mapped reaction cursor")
    else:compare_native(a["after_react"],b["after_react"],m,extra)
    for k in ("record","prefix_post"):compare_record(a[k],b[k],m,extra)
    for k in ("fracture","growth","remodel"):compare_transactions(a[k],b[k],m,extra)
    compare_obs(a["observation"],b["observation"],m);compare_reactions(a["physiology"],b["physiology"],m)
    check(near(a["actuation"],b["actuation"]) and near(a["balance"],b["balance"]),"mapped work and balance")
    x=a["boundary"];y=b["boundary"]
    if x is None or y is None:check(x is y,"mapped boundary timing")
    else:
        for k in ("pre","post"):compare_record(x[k],y[k],m,extra)
        compare_exchange(x["exchange"],y["exchange"],m)
def main(root):
    rows=manifest()
    base={(r["dt"],r["development"],r["continuation"]):i for i,r in enumerate(rows) if r["variant"]=="legacy" and r["sensor"]}
    results=[]
    for i,r in enumerate(rows):
        if r["variant"]=="legacy":continue
        j=base[r["dt"],r["development"],r["continuation"]];m,extra=names(r);m={v:k for k,v in m.items()}
        left=root/"legacy"/f"row-{j:02d}";right=root/r["variant"]/f"row-{i:02d}"
        a=json.loads((left/"initial.json").read_text());b=json.loads((right/"initial.json").read_text())
        compare_record(a["record"],b["record"],m,extra);compare_obs(a["observation"],b["observation"],m)
        n=0
        with (left/"trace.jsonl").open() as f,(right/"trace.jsonl").open() as g:
            for n,(x,y) in enumerate(itertools.zip_longest(f,g),1):
                check(x is not None and y is not None,"mapped trajectory length")
                try:compare_step(json.loads(x),json.loads(y),m,extra)
                except Exception as e:raise AssertionError(f"row {i} vs {j}, step {n}: {e}") from e
        check(n==round(r["end_s"]/r["dt"]),"mapped step count")
        results.append(dict(index=i,legacy=j,steps=n,variant=r["variant"],pass_all=True))
    check(len(results)==20,"cross-variant coverage")
    print("CROSS_VARIANTS="+json.dumps(dict(rows=results,pass_all=True),sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
