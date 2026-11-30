"""Frozen evaluator for U1-C01, algebraic event reference and diagnostic invariant."""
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
        return dict(R=z["R"],P=z["P"],X=z["X"],drive=z["drive"],port_active=z["port_active"],motor_active=z["active"],port_fract=z["port_fragE"]+sum(z["port_ef"]),port_debris=z["port_debris"],motor_fract=z["fract_debris"]+sum(z["ef"])+sum(z["new_ef"]),growth_mass=z["growth_mass"],growth_energy=z["growth_energy"],new_mass=z["new_mass"],motor_repair=z["repair_energy"],H=z["H"],motor_debris=z["debris"],accepted=z["accepted"],repair_energy=z["port_repE"],repair_mass=z["port_repM"],W=z["Wplus"],B=z["B"],deficit=z["Mmiss"],empty=z["empty_onset"],retreat=t(r,17)["start_pos"][0]-z["x"][0] if c["id"]!="free" else None,first_invariant=first,irreversible=invariant(c,portfinal),events=z["events"])
    for r in rows:
        z=r["final"];c=cases[r["id"]];label=[r["dt"],r["id"]]
        test(1,z["mass_err"]<=1e-9 and z["minstock"]>=-1e-9 and z["minpositive"]>=-1e-9 and z["max_u"]<=.5+1e-12 and z["history_err"]<=1e-12 and z["swap_err"]==0 and z["port_threshold_err"]<=1e-9 and close(z["port_repE"],rc*z["port_repM"]) and close(z["growth_energy"],10*z["growth_mass"]) and z["active_g_min"]>=0,label)
        test(2,max(z["energy_err"],z["mechanical_err"])<=(.05 if r["dt"]==C["dt"][-1] else .2) and z["momentum_err"]<=1e-8 and z["reaction_err"]<=1e-8 and z["identity_err"]<=1e-8 and z["flow_err"]<=1e-9 and z["force_err"]<=1e-9 and z["component_err"]<=1e-9 and z["D"]>=-1e-9 and z["Dflow"]>=-1e-9 and z["max_pen"]<=.02 and z["impulse_err"]<=1e-8 and z["wall_no_contact_impulse"]<=1e-8,label)
        prevF=prevM=0.
        for j in z["traces"]:
            pre,mid,post=j["pre"],j["post_repair"],j["post"];idx=j["tick"];S=copy.deepcopy(pre)
            test(1,post["port_fract"]>=prevF-1e-9 and post["port_debris"]>=prevM-1e-9,[label,idx,"history"]);prevF=post["port_fract"];prevM=post["port_debris"]
            moving=math.hypot(*j["start_v"])>.01 or math.hypot(*j["cmd"]["u"])>0
            order=c["order"] if idx in c["build_at"] else ("p" if any(e["tick"]==idx for e in c["port_repair"]) else "")
            expected_ops=[]
            for op in order:
                before=copy.deepcopy(S);expected=None
                if op=="p":
                    slot=next((e["slot"] for e in c["port_repair"] if e["tick"]==idx),None)
                    if slot is not None:
                        if S["port_active"][slot]:expected=dict(kind="active",slot=slot,tick=idx)
                        else:
                            mass=c["port_mass"][slot];cost=rc*mass
                            limits=[k for k,v in [("motion",moving),("material",S["P"]<mass-1e-12),("energy",q*S["R"]<cost-1e-12)] if v]
                            if limits:expected=dict(kind="port-reject",reason=limits[0],limits=limits,slot=slot,tick=idx)
                            else:
                                expected=dict(kind="port-repair",slot=slot,tick=idx,mass=mass,energy=cost)
                                S["P"]-=mass;S["R"]-=cost/q;S["S"]+=cost/q;S["Q"]+=cost;S["port_active"][slot]=True;S["port_repE"]+=cost;S["port_repM"]+=mass
                elif op=="m" and c["repair"] and idx in c["repair_at"] and not all(S["active"]):
                    limits=[k for k,v in [("motion",moving),("material",S["P"]<.02-1e-12),("energy",q*S["R"]<.65-1e-12)] if v]
                    if limits:expected=dict(kind="reject",reason=limits[0],limits=limits,tick=idx)
                    else:
                        slot=S["active"].index(False);expected=dict(kind="repair",slot=slot,tick=idx,mass=.02,energy=.65)
                        S["active"][slot]=True;S["P"]-=.02;S["R"]-=.065;S["S"]+=.065;S["Q"]+=.65;S["repair_energy"]+=.65
                elif op=="g" and idx in c["build_at"]:
                    h=sum(S["H"]);d=min(.04,.2*h) if c["mode"]=="plastic" and h>=.04 else 0.
                    weights=[v/h for v in S["H"]] if d else [0.,0.]
                    limits=[k for k,v in [("motion",moving),("material",S["P"]<d-1e-12),("energy",S["R"]<d-1e-12)] if v]
                    mass=0. if moving else max(0.,min(d,S["P"],S["R"]))
                    expected=dict(kind="growth",tick=idx,demand=d,mass=mass,energy=10*mass,weights=weights,limits=limits,reason=limits[0] if limits else ("no-demand" if d==0 else "full"))
                    if mass>0:
                        S["new_mass"]=[mass*v for v in weights];S["P"]-=mass;S["R"]-=mass;S["S"]+=mass;S["Q"]+=10*mass;S["growth_energy"]+=10*mass;S["growth_mass"]+=mass
                S["gamma"]=[2*c["grip"]*sum(S["active"])+100*v for v in S["new_mass"]]
                if expected is not None:expected_ops.append((op,before,expected,copy.deepcopy(S)))
            test(3,len(expected_ops)==len(j["operations"]),[label,idx,"operation count"])
            for (op,bef,event,aft),actual in zip(expected_ops,j["operations"]):
                test(3,op==actual["op"] and same(bef,actual["before"],list(pre)) and same(event,actual["event"],list(event)) and same(aft,actual["after"],list(pre)),[label,idx,op,"event reference"])
            test(3,same(S,mid,list(pre)),[label,idx,"post operations"])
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
    refs=[by[dt]["free-reference"]["reference_error"] for dt in C["dt"]];refine=[max(r[k] for k in ("x","v","W")) for r in refs]
    test(3,all(refs[-1][k]<=v for k,v in dict(x=.003,v=.003,H=.003,W=.003,R=.001,A=.0001,G=.01).items()) and refine[1]<=.65*refine[0]+1e-9,"free")
    for dt,z in by.items():
        def j(k,i):return t(z[k],i)
        def post(k,i):return j(k,i)["post"]
        def accepted(k,i):return j(k,i)["accepted"]
        def p15(k):return j(k,15)["port_repair"] or {}
        def m15(k):return j(k,15)["repair"] or {}
        def g15(k):return j(k,15)["growth"] or {}
        def p16(k):return j(k,16)["port_repair"] or {}
        nominal=[k for k in z if k.startswith(("joint-","energy-","fixed-")) or k in ("ample","signal-off")]
        for k in nominal:
            f=z[k]["final"];fr=[e for e in f["events"] if e["kind"]=="fracture" and e["slot"]==0];a=j(k,15);s=a["pre"]
            test(4,f["onset"] is not None and f["onset"]<2.5 and fr and f["onset"]<fr[0]["time"]<2.5 and sum(j(k,10)["pre"]["active"])==1 and all(j(k,10)["pre"]["port_active"]) and close([accepted(k,i) for i in range(10,15)],[.02,.015,.01,.005,0]) and not any(s["port_active"]) and a["eligible"] and a["cmd"]["exchange"] and a["cmd"]["u"]==[0,0] and math.hypot(*a["start_v"])<=.01 and (s["H"][0]>=.2 if k!="signal-off" else s["H"][0]==0) and abs(s["H"][1])<=1e-9,[dt,k,"history/contact"])
            for i in range(16):
                a,b=j(k,i),j("joint-pmg",i);fields=["active","gamma","fract","debris","port_active","port_ef","port_debris"]+([] if k=="signal-off" else ["H"])
                test(4,same(a["pre"],b["pre"],fields) and close(a["pre"]["R"]-b["pre"]["R"],cases[k]["R"]-.28) and close(a["start_pos"],b["start_pos"]) and close(a["start_v"],b["start_v"]),[dt,k,i,"pre"])
        for k in [x for x in z if x.startswith("joint-")]:
            first=k[-3];p=first=="p";m=first=="m";g=first=="g";s=post(k,15)
            test(5,(p15(k).get("kind")=="port-repair")==p and (m15(k).get("kind")=="repair")==m and close(g15(k).get("mass"),.04 if g else .02) and close(g15(k).get("energy"),.4 if g else .2) and close(s["P"],0) and close(s["new_mass"],[.04 if g else .02,0]) and close(s["gamma"],[4,2] if p else [6,4] if m else [6,2]) and close(accepted(k,15),.01 if p else 0) and sum(s["port_active"])==int(p) and invariant(cases[k],s)==(not p) and p16(k).get("kind")=="port-reject",[dt,k,"joint"])
            test(5,(p or "material" in p15(k).get("limits",[]) or "energy" in p15(k).get("limits",[])) and (m or "material" in m15(k).get("limits",[]) or "energy" in m15(k).get("limits",[])) and (not g or all("material" in e.get("limits",[]) for e in (p15(k),m15(k)))),[dt,k,"joint rejection"])
        for k in [x for x in z if x.startswith("energy-")]:
            p=k in ("energy-pmg","energy-gpm");s=post(k,15)
            test(6,(p15(k).get("kind")=="port-repair")==p and (m15(k).get("kind")=="repair")== (not p) and "energy" in (m15(k) if p else p15(k)).get("limits",[]) and close(g15(k).get("mass"),.04) and close(s["P"],.02) and close(accepted(k,15),.01 if p else 0) and j(k,16)["pre"]["R"]*q<.65 and "energy" in p16(k).get("limits",[]) and invariant(cases[k],s)==(not p),[dt,k,"energy"])
        s=post("ample",15)
        test(6,p15("ample").get("kind")=="port-repair" and m15("ample").get("kind")=="repair" and close(g15("ample").get("mass"),.04) and close(s["P"],.02) and close(accepted("ample",15),.01) and p16("ample").get("kind")=="port-repair" and close(post("ample",16)["P"],0) and all(post("ample",16)["port_active"]),[dt,"ample"])
        for k in ("fixed-pm","fixed-mp","signal-off"):
            p=k!="fixed-mp";s=post(k,15)
            test(6,(p15(k).get("kind")=="port-repair")==p and (m15(k).get("kind")=="repair")== (not p) and "energy" in (m15(k) if p else p15(k)).get("limits",[]) and g15(k).get("mass")==0 and close(s["P"],.02) and close(accepted(k,15),.01 if p else 0) and "energy" in p16(k).get("limits",[]),[dt,k,"fixed"])
        test(6,all(z["no-wear"]["final"]["port_active"]) and close(z["no-wear"]["final"]["accepted"],.12),[dt,"no-wear"])
        for k in ("dry","remote"):
            test(6,z[k]["final"]["accepted"]==0 and z[k]["final"]["port_fragE"]+sum(z[k]["final"]["port_ef"])==0,[dt,k,"negative"])
        test(6,close([accepted("reserved",i) for i in range(10,16)],[.02,.02,.01,.01,0,.01]) and p15("reserved").get("kind")=="port-repair" and close(g15("reserved").get("mass"),.02) and "material" in p16("reserved").get("limits",[]),[dt,"reserved"])
    met={k:metrics(r) for k,r in fine.items()}
    test(7,all(all(math.isfinite(v) for v in a.values() if isinstance(v,(int,float))) for a in met.values()) and len(met)==19,"complete metrics")
    test(8,all(r["replay_exact_ledger"] and r["replay_error"]<=1e-12 for r in fine.values()),"replays")
    test(9,len(rows)==38 and len(fine)==19 and len(blocks)==4 and {b["block"] for b in blocks}=={1,2,3,4} and all(b["elapsed_s"]<90 and b["rss_mib"]<512 and b["sha256"]==blocks[0]["sha256"] for b in blocks) and sum(b["elapsed_s"] for b in blocks)<360 and all(set(z)==set(cases) for z in by.values()),"resource and integrity")
    return dict(criteria=criteria,passed=all(criteria.values()),H1=all(criteria.values()),issues=issues,metrics=met,runs=len(rows),steps=sum(r["steps"] for r in rows),replays=sum(r["replay_exact_ledger"] is True for r in rows),elapsed_s=sum(b["elapsed_s"] for b in blocks),rss_mib=max(b["rss_mib"] for b in blocks),free_refinement=refine,reference_fine=refs[-1])
if __name__=="__main__":
    records=[json.loads(l) for p in sys.argv[1:] for l in Path(p).read_text().splitlines() if l.strip()]
    result=evaluate([r for r in records if r["type"]=="dynamic"],[r for r in records if r["type"]=="block-summary"])
    print(json.dumps(result,indent=2,allow_nan=False))
    if not result["passed"]:raise SystemExit(1)
