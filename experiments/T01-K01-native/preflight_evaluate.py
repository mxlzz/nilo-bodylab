"""Offline comparator for historical technical preflight; no native runtime imports."""
import base64,copy,gzip,hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"T01-J03"))
from evaluate_j03 import bank,mechanical,ledger,near,CASES,canon,groups,continuity
from scalar_detail import detailed
def normalized(r):
    x=copy.deepcopy(r)
    # Rigid edges are undirected; directed nutrient links are untouched.
    x["topology"]["edges"]={a:sorted(sorted(e) for e in es) for a,es in x["topology"]["edges"].items()}
    return x
def load(name,expected):
    p=ROOT.parent/"results/T01-K01-R01"/(name+".json.gz.b64")
    raw=gzip.decompress(base64.b64decode(p.read_text().strip(),validate=True))
    assert hashlib.sha256(raw).hexdigest()==expected
    return json.loads(raw)
def check_ray(ob,r,expected,initial=False):
    public=ob["public"];private=ob["private"];z=r["physical"];q=expected["ray"]
    assert set(public)=={"range_m","velocity_body_m_s","reserve_J"}
    v=z["bodies"][0]["V"];assert near(public["velocity_body_m_s"],v)
    assert near(public["reserve_J"],.025*(r["states"]["A"]["E"]+(4 if initial else 0)),1e-12)
    assert near(private["origin"],[0,z["pos"]["AP"][1]+.25,0]) and near(private["axis"],[0,1,0])
    assert near(public["range_m"],q["distance"] if q["kind"]=="in-range" else None)
    if q["kind"] in ("in-range","overrange"):
        assert near(private["raw"],q["distance"]) and private["hit"] in q["tied"]
    else:assert private["raw"]<0 and private["hit"] is None
def main(out):
    dt=.001;frozen,raw=bank();case=next(c for c in CASES if c[0]=="grown-plus")
    summary,ini,pre,post=detailed(case,dt,raw[dt]);assert canon(summary)==canon(frozen[case[0],dt])
    oracle=load("oracle","1c1355ed18a370d30aeab8085fc400f484452216ea7270e57f3c954d860def55")
    o=next(r for r in oracle if r["variant"]=="legacy" and r["dt"]==dt and r["development"]=="grown-plus")
    c=next(q for q in o["continuations"] if q["kind"]=="local-wear");pred=c["pred"];rays={x["step"]:x for x in o["rays"]+c["rays"]}
    initial=json.loads((out/"initial.json").read_text());init=initial["record"]["native"]
    assert mechanical(init,ini,dt) and ledger(normalized(init),ini,dt);check_ray(initial["observation"],init,rays[0],True)
    max_resid=0.;base=None;bound=None;old=None;seen=[];rounds=0
    with (out/"trace.jsonl").open() as f:
        for i,line in enumerate(f,1):
            try:
                t=json.loads(line);record=t["record"];q=record["native"];p=t["pre"];pp=t["prefix_post"];act=t["actuation"]
                if i<=560:
                    pr,po=pre[i-1],post[i-1];n=pp["native"];a=pp["actuator"];m=pp["remodel"]
                    assert mechanical(p,pr,dt) and mechanical(n,po,dt),"mechanical"
                    assert ledger(normalized(p),pr,dt) and ledger(normalized(n),po,dt),"ledger"
                    assert near(a["escrow"],po["pulse_esc"]) and near(a["heat"],po["pulse_heat"])
                    assert all(near(m[k],po[v]) for k,v in (("escrow","esc"),("heat","heat"),("history_work","external"),("impulse","impulse"),("internal_work","internal"),("fixture_loss","fixture_loss"),("H","H"),("Hsum","Hsum"),("D0","D0"),("gate","gate"),("decision","decision"))),"history"
                    if act["pulse"] is not None:
                        force=[x for k,_,_ in groups(pr) for x in (0,pr["pulse"] if k=="A" else -pr["pulse"] if k=="A:satellite" else 0,0)]
                        assert near(act["pulse"]["applied"],force) and near(act["pulse"]["work"],pr["work"])
                    else:
                        force=[x for k,_,_ in groups(pr) for x in (0,pr["hist"]+pr["paid"] if k=="A:remodel" else -pr["paid"] if k=="A" else 0,0)]
                        assert near(act["applied"],force)
                    assert near(act["history_force"],pr["hist"]) and near(act["paid_force"],pr["paid"]) and near(act["history_work"],pr["external_step"]) and near(act["internal_work"],pr["internal_step"])
                    resid=t["balance"]["residual"];max_resid=max(max_resid,abs(resid))
                    assert near(resid,po["residual"],1e-10) and abs(resid)<=3*dt,"energy"
                    for tx in t["fracture"]+t["growth"]+[x for x in t["remodel"] if x["kind"]!="gate"]:
                        if tx.get("reason") is not None:continue
                        assert continuity(tx),"transaction continuity"
                    seen.extend([x["kind"] for x in t["fracture"] if x.get("reason") is None]);seen.extend(["growth"] for x in [])
                    if any(x["accepted"] for x in t["growth"]):seen.append("growth")
                    seen.extend(x["kind"] for x in t["remodel"] if x["kind"]!="gate")
                    if i==560:
                        assert t["boundary"] is not None and all(near(record["exchange"][k],c["exchange"][k],1e-12) for k in ("dP","dK","dL")),"exchange"
                        base=copy.deepcopy(q);bound=resid
                else:
                    z=q["physical"];z0=base["physical"];idx={n:k for k,g in enumerate(base["recipe"]) for n,_ in g["members"]}
                    for n,x in z0["pos"].items():
                        v=z0["bodies"][idx[n]]["V"];assert near(z["pos"][n],[x[j]+v[j]*(i-560)*dt for j in (0,1)]),"coast"
                    assert near(z["t"],i*dt,1e-10) and near(z["P"],z0["P"]) and near(z["K"],z0["K"]) and near(z["L"],z0["L"]) and abs(t["balance"]["residual"]-bound)<=1e-8,"continuation balance"
                    assert not t["fracture"] or all(x.get("reason") is not None for x in t["fracture"])
                    if i%20==0:
                        expect=pred["rows"][(i-560)//20-1];assert q["states"]==expect["states"] and q["stock"]==expect["stock"],"continuation ledger";rounds+=1
                        old=expect
                    else:
                        expect=old if old else base
                        assert q["states"]==expect["states"] and q["stock"]==expect["stock"],"interround ledger"
                if i%20==0:check_ray(t["observation"],p,rays[i])
                else:assert t["observation"] is None
            except Exception:
                print("EVALUATOR_FAIL_STEP="+str(i),flush=True);raise
    assert i==800 and rounds==12 and {"fracture","repair","growth","history-lock","paid-release","paid-lock"}<=set(seen)
    assert q["states"]==pred["states"] and q["stock"]==pred["stock"]
    print("TECHNICAL_COMPARATOR="+json.dumps(dict(pass_all=True,steps=i,continuation_rounds=rounds,max_prefix_residual=max_resid,events=seen),sort_keys=True),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
