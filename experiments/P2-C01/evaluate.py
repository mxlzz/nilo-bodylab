"""Frozen evaluator for P2-C01, algebraic event reference and diagnostic invariant."""
import json,math,copy,sys
from pathlib import Path
C=json.loads((Path(__file__).resolve().parent/"config.json").read_text());q=C["q"];w=C["work_per_kg"];rc=C["port_repair_J_per_kg"]
def close(a,b,t=1e-9):
    if isinstance(a,list):return len(a)==len(b) and all(close(x,y,t) for x,y in zip(a,b))
    if isinstance(a,(int,float)):return abs(a-b)<=t
    return a==b
def evaluate(rows,blocks):
    by={dt:{r["id"]:r for r in rows if r["dt"]==dt} for dt in C["dt"]};fine=by[C["dt"][-1]]
    cases={c["id"]:c for c in C["cases"]};criteria={f"C{i}":True for i in range(1,10)};issues=[]
    def test(i,ok,label):
        if not ok:criteria[f"C{i}"]=False;issues.append([i,label])
    def same(a,b,fields):return all(close(a[k],b[k]) for k in fields)
    def invariant(c,z):
        return not c["decoupled"] and not any(z["port_active"]) and not any(z["P"]>=m-1e-12 and q*z["R"]>=rc*m-1e-12 for m in c["port_mass"])
    def t(r,i):return r["final"]["traces"][i]
    def metrics(r):
        z=r["final"];c=cases[r["id"]];portfinal=dict(R=z["R"],P=z["P"],port_active=z["port_active"]);first=next((j["tick"] for j in z["traces"] if invariant(c,j["post"])),None)
        return dict(R=z["R"],P=z["P"],X=z["X"],drive=z["drive"],port_active=z["port_active"],motor_active=z["active"],port_fract=z["port_fragE"]+sum(z["port_ef"]),port_debris=z["port_debris"],motor_fract=z["fract_debris"]+sum(z["ef"]),motor_debris=z["debris"],accepted=z["accepted"],repair_energy=z["port_repE"],repair_mass=z["port_repM"],W=z["Wplus"],B=z["B"],deficit=z["Mmiss"],empty=z["empty_onset"],retreat=t(r,17)["start_pos"][0]-z["x"][0] if c["id"]!="free" else None,first_invariant=first,irreversible=invariant(c,portfinal),events=z["events"])
    for r in rows:
        z=r["final"];c=cases[r["id"]];label=[r["dt"],r["id"]]
        test(1,z["mass_err"]<=1e-9 and z["minstock"]>=-1e-9 and z["minpositive"]>=-1e-9 and z["max_u"]<=.5+1e-12 and z["history_err"]<=1e-12 and z["swap_err"]==0 and z["port_threshold_err"]<=1e-9 and close(z["port_repE"],rc*z["port_repM"]),label)
        test(2,max(z["energy_err"],z["mechanical_err"])<=(.05 if r["dt"]==C["dt"][-1] else .2) and z["momentum_err"]<=1e-8 and z["reaction_err"]<=1e-8 and z["identity_err"]<=1e-8 and z["flow_err"]<=1e-9 and z["force_err"]<=1e-9 and z["D"]>=-1e-9 and z["Dflow"]>=-1e-9 and z["max_pen"]<=.02 and z["impulse_err"]<=1e-8 and z["wall_no_contact_impulse"]<=1e-8,label)
        prevF=prevM=0.
        for j in z["traces"]:
            pre,mid,post=j["pre"],j["post_repair"],j["post"];idx=j["tick"];S=copy.deepcopy(pre)
            test(1,post["port_fract"]>=prevF-1e-9 and post["port_debris"]>=prevM-1e-9,[label,idx,"history"]);prevF=post["port_fract"];prevM=post["port_debris"]
            expected=None;slot=next((e["slot"] for e in c["port_repair"] if e["tick"]==idx),None)
            if slot is not None:
                if S["port_active"][slot]:expected=dict(kind="active",slot=slot,tick=idx)
                else:
                    mass=c["port_mass"][slot];cost=rc*mass;limits=[]
                    if math.hypot(*j["start_v"])>.01 or math.hypot(*j["cmd"]["u"])>0:limits.append("motion")
                    if S["P"]<mass-1e-12:limits.append("material")
                    if q*S["R"]<cost-1e-12:limits.append("energy")
                    if limits:expected=dict(kind="port-reject",reason=limits[0],limits=limits,slot=slot,tick=idx)
                    else:
                        expected=dict(kind="port-repair",slot=slot,tick=idx,mass=mass,energy=cost)
                        S["P"]-=mass;S["R"]-=cost/q;S["S"]+=cost/q;S["Q"]+=cost;S["port_active"][slot]=True;S["port_repE"]+=cost;S["port_repM"]+=mass
            test(3,expected==j["repair"] and same(S,mid,list(pre)),[label,idx,"repair"])
            eligible=math.hypot(*j["start_v"])<=.01 and any(x>=.24 and abs(y)<=.025 for x,y in j["port_points"])
            requested=idx in c["exchange_at"] and j["obs"]["touch"] and math.hypot(*j["start_v"])<=.01
            test(3,eligible==j["eligible"] and requested==j["cmd"]["exchange"] and (not j["port_points"] or j["obs"]["touch"]),[label,idx,"contact gate"])
            caps=[]
            for k,rate in enumerate(c["port_rate"]):
                d=rate if (S["port_active"][k] or c["decoupled"]) and eligible and requested else 0.
                if S["port_active"][k] and c["port_wear"]>0:d=min(d,max(0,c["port_threshold"][k]-S["port_ef"][k])/(c["port_wear"]*w))
                caps.append(d)
            total=sum(caps);dose=max(0,min(total,S["X"],S["S"],S["drive"]/w));f=[d*dose/total for d in caps] if total else [0.]*len(caps)
            for key,delta in (("R",dose),("S",-dose),("X",-dose),("Z",dose),("drive",-w*dose),("accepted",dose)):S[key]+=delta
            for k,a in enumerate(f):
                e=c["port_wear"]*w*a if S["port_active"][k] else 0.;S["Dflow"]+=w*a-e
                if S["port_active"][k]:
                    S["port_ef"][k]+=e
                    if S["port_ef"][k]>=c["port_threshold"][k]-1e-12:
                        S["port_fragE"]+=S["port_ef"][k];S["port_ef"][k]=0.;S["port_active"][k]=False;S["port_debris"]+=c["port_mass"][k]
            S["port_fract"]=S["port_fragE"]+sum(S["port_ef"])
            test(3,close(f,j["flow"]) and close(dose,j["accepted"]) and same(S,post,list(pre)),[label,idx,"flow"])
            test(8,set(j["obs"])=={"rays","touch","touch_impulse_Ns","fuel_kg","velocity_body"} and j["obs"]["velocity_body"]==j["start_v"] and j["obs"]["fuel_kg"]==pre["R"],[label,idx,"schema"])
    refs=[by[dt]["free"]["reference_error"] for dt in C["dt"]];refine=[max(r[k] for k in ("x","v","W")) for r in refs]
    test(3,all(refs[-1][k]<=v for k,v in dict(x=.003,v=.003,W=.003,R=.001).items()) and refine[1]<=.65*refine[0]+1e-9,"free")
    for dt,z in by.items():
        def j(k,i):return t(z[k],i)
        def post(k,i):return j(k,i)["post"]
        def n(k,i):return sum(post(k,i)["port_active"])
        def accepted(k,i):return j(k,i)["accepted"]
        def rep(k,i):return j(k,i)["repair"]
        a=z["loss"]["final"];fr=[e for e in a["events"] if e["kind"]=="fracture" and e["slot"]==0]
        test(4,a["onset"] is not None and a["onset"]<2.5 and fr and a["onset"]<fr[0]["time"]<2.5 and sum(j("loss",10)["pre"]["active"])==1,[dt,"arrival"])
        for k in ("no-wear","decoupled","reserved","high-repair","high-no-repair","high-no-precursor","dry"):
            for i in range(11):
                x,y=j(k,i),j("loss",i);offset=cases[k]["R"]-cases["loss"]["R"]
                test(4,same(x["pre"],y["pre"],["active","gamma","fract","debris"]) and close(x["pre"]["R"]-y["pre"]["R"],offset) and close(x["start_pos"],y["start_pos"]) and close(x["start_v"],y["start_v"]),[dt,k,i,"pre"])
        x=post("loss",13);y=j("loss",14)
        test(4,close([accepted("loss",i) for i in range(10,14)],[.02,.015,.01,.005]) and n("loss",11)==1 and n("loss",13)==0 and close(x["accepted"],.05) and q*x["R"]<.65 and close(x["P"],.04) and x["X"]>0 and x["drive"]>=w*.02 and y["obs"]["touch"] and y["cmd"]["exchange"] and y["eligible"] and accepted("loss",14)==0 and n("no-wear",14)==2 and close(accepted("no-wear",14),.02) and n("decoupled",13)==0 and close(accepted("decoupled",14),.02) and not invariant(cases["decoupled"],post("decoupled",14)),[dt,"transfer"])
        test(5,invariant(cases["loss"],x) and all(invariant(cases["loss"],post("loss",i)) and accepted("loss",i)==0 for i in range(14,len(a["traces"]))) and all(rep("loss",i) is not None and rep("loss",i)["kind"]=="port-reject" and "energy" in rep("loss",i)["limits"] for i in (15,16)),[dt,"loss invariant"])
        test(5,n("high-repair",13)==0 and not invariant(cases["high-repair"],j("high-repair",15)["pre"]) and all(rep("high-repair",i) is not None and rep("high-repair",i)["kind"]=="port-repair" and close(rep("high-repair",i)["energy"],.65) and close(rep("high-repair",i)["mass"],.02) for i in (15,16)) and j("high-repair",15)["eligible"] and j("high-repair",15)["cmd"]["exchange"] and close(accepted("high-repair",15),.01) and n("high-repair",16)==2,[dt,"restore"])
        test(5,n("high-no-repair",15)==0 and not invariant(cases["high-no-repair"],j("high-no-repair",15)["pre"]) and accepted("high-no-repair",15)==0 and rep("high-no-precursor",15) is not None and "material" in rep("high-no-precursor",15).get("limits",[]) and j("high-no-precursor",15)["pre"]["R"]*q>=.65 and n("high-no-precursor",15)==0,[dt,"controls recovery"])
        test(6,z["dry"]["final"]["accepted"]==0 and z["dry"]["final"]["port_fragE"]+sum(z["dry"]["final"]["port_ef"])==0 and j("remote",10)["obs"]["rays"][0] is not None and not j("remote",10)["obs"]["touch"] and not j("remote",10)["cmd"]["exchange"] and z["remote"]["final"]["accepted"]==0 and z["remote"]["final"]["port_fragE"]+sum(z["remote"]["final"]["port_ef"])==0 and close([accepted("reserved",i) for i in range(10,14)],[.02,.02,.01,.01]) and n("reserved",13)==0 and accepted("reserved",14)==0,[dt,"negative and reserved"])
    met={k:metrics(r) for k,r in fine.items()}
    test(7,all(all(math.isfinite(v) for v in a.values() if isinstance(v,(int,float))) for a in met.values()) and len(met)==10,"complete metrics")
    test(8,all(r["replay_exact_ledger"] and r["replay_error"]<=1e-12 for r in fine.values()),"replays")
    test(9,len(rows)==20 and len(fine)==10 and len(blocks)==2 and {b["block"] for b in blocks}=={1,2} and all(b["elapsed_s"]<90 and b["rss_mib"]<512 and b["sha256"]==blocks[0]["sha256"] for b in blocks) and sum(b["elapsed_s"] for b in blocks)<180 and all(set(z)==set(cases) for z in by.values()),"resource and integrity")
    return dict(criteria=criteria,passed=all(criteria.values()),H1=all(criteria.values()),issues=issues,metrics=met,runs=len(rows),steps=sum(r["steps"] for r in rows),replays=sum(r["replay_exact_ledger"] is True for r in rows),elapsed_s=sum(b["elapsed_s"] for b in blocks),rss_mib=max(b["rss_mib"] for b in blocks),free_refinement=refine,reference_fine=refs[-1])
if __name__=="__main__":
    records=[json.loads(l) for p in sys.argv[1:] for l in Path(p).read_text().splitlines() if l.strip()]
    result=evaluate([r for r in records if r["type"]=="dynamic"],[r for r in records if r["type"]=="block-summary"])
    print(json.dumps(result,indent=2,allow_nan=False))
    if not result["passed"]:raise SystemExit(1)
