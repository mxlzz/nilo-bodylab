"""Frozen evaluator for U4-C01, algebraic event reference and diagnostic invariant."""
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
    def generation_summary(r,c,label):
        g=[dict(slot=i,generation=0,start_tick=0,restored=False,dose=0.,broken_tick=None) for i in range(2)]
        done=[]
        wear=c["port_wear"]
        bounds=[h/(wear*w) if wear>0 else None for h in c["port_threshold"]]
        for j in r["final"]["traces"]:
            for e in [op["event"] for op in j["operations"] if op["event"]["kind"]=="port-repair"]:
                k=e["slot"];old=g[k]
                test(7,old is None,[label,j["tick"],"repair of lost generation"])
                n=sum(x["slot"]==k for x in done)
                g[k]=dict(slot=k,generation=n,start_tick=j["tick"],restored=True,dose=0.,broken_tick=None)
            for k,dose in enumerate(j["flow"]):
                if g[k] is None:
                    test(7,abs(dose)<=1e-9,[label,j["tick"],"dose absent"]);continue
                g[k]["dose"]+=dose
                if bounds[k] is not None:test(7,g[k]["dose"]<=bounds[k]+1e-9,[label,j["tick"],"generation bound"])
                if j["post_repair"]["port_active"][k] and not j["post"]["port_active"][k]:
                    test(7,bounds[k] is not None and close(g[k]["dose"],bounds[k]),[label,j["tick"],"full life dose"])
                    g[k]["broken_tick"]=j["tick"];done.append(g[k]);g[k]=None
        allg=done+[x for x in g if x is not None]
        for x in allg:
            x["chemical_J"]=q*x["dose"]
            x["max_chemical_J"]=None if bounds[x["slot"]] is None else q*bounds[x["slot"]]
            x["repair_cost_J"]=rc*c["port_mass"][x["slot"]] if x["restored"] else 0.
            x["net_observed_J"]=x["chemical_J"]-x["repair_cost_J"]
        test(7,close(sum(x["dose"] for x in allg),r["final"]["accepted"]) and close(sum(x["repair_cost_J"] for x in allg),r["final"]["port_repE"]),[label,"generation totals"])
        return allg,[None if v is None else q*v-rc*m for v,m in zip(bounds,c["port_mass"])]
    def metrics(r):
        z=r["final"];c=cases[r["id"]];label=[r["dt"],r["id"]];portfinal=dict(R=z["R"],P=z["P"],port_active=z["port_active"]);first=next((j["tick"] for j in z["traces"] if invariant(c,j["post"])),None)
        gens,bounds=generation_summary(r,c,label)
        cycles=[]
        for start,end in ((10,23),) if c["id"]!="free-reference" else ():
            ts=z["traces"][start:end+1];a=ts[0]["pre"];b=ts[-1]["end"];dose=sum(j["accepted"] for j in ts);motor=sum(j["Wplus"] for j in ts)/C["eta"];basal=sum(j["B"] for j in ts);rep=b["repair_energy"]-a["repair_energy"];port=b["port_repE"]-a["port_repE"];growth=b["growth_energy"]-a["growth_energy"]
            err=abs(q*(b["R"]-a["R"])-(q*dose-motor-basal-rep-port-growth))
            test(7,err<=1e-8,[label,start,"cycle chemical balance",err])
            cycles.append(dict(start_tick=start,end_tick=end,dose_kg=dose,chemical_J=q*dose,motor_cost_J=motor,basal_paid_J=basal,basal_deficit_J=C["basal"]*C["period"]*len(ts)-basal,motor_repair_J=rep,port_repair_J=port,growth_J=growth,R_start=a["R"],R_end=b["R"],P_start=a["P"],P_end=b["P"],contact_steps=sum(j["contact_steps"] for j in ts),eligible_exposure_ticks=sum(j["eligible"] and j["cmd"]["exchange"] for j in ts),sampled_path_m=sum(math.dist(j["start_pos"],j["end_pos"]) for j in ts),I_end=invariant(c,b),balance_error_J=err,port_end=b["port_active"],motor_end=b["active"]))
        repairs=sum(e["kind"] in ("repair","port-repair") for e in z["events"])
        test(1,close(c["P"]-z["P"],z["repair_energy"]/C["repair_cost"]*C["patch_mass"]+z["port_repM"]+z["growth_mass"]) and repairs*C["patch_mass"]+z["growth_mass"]<=c["P"]+1e-9,[label,"precursor total"])
        test(7,all(math.isfinite(v) for v in (z["R"],z["P"],z["accepted"],z["Wplus"],z["B"],z["Mmiss"],z["growth_mass"],z["repair_energy"],z["port_repE"])),[label,"finite metrics"])
        first_repair=next((e["tick"] for e in z["events"] if e["kind"] in ("repair","port-repair")),None)
        first_growth=next((e["tick"] for e in z["events"] if e["kind"]=="growth" and e["mass"]>0),None)
        j=z["traces"][16] if c["id"]!="free-reference" else None
        return dict(probe_v025=j["end_v"] if j else None,probe_dx025=[b-a for a,b in zip(j["start_pos"],j["end_pos"])] if j else None,probe_dx_final=[b-a for a,b in zip(j["start_pos"],z["x"])] if j else None,first_repair_tick=first_repair,first_growth_tick=first_growth,R=z["R"],P=z["P"],X=z["X"],drive=z["drive"],port_active=z["port_active"],motor_active=z["active"],port_fract=z["port_fragE"]+sum(z["port_ef"]),port_debris=z["port_debris"],motor_fract=z["fract_debris"]+sum(z["ef"])+sum(z["new_ef"]),growth_mass=z["growth_mass"],growth_energy=z["growth_energy"],new_mass=z["new_mass"],motor_repair=z["repair_energy"],H=z["H"],motor_debris=z["debris"],accepted=z["accepted"],repair_energy=z["port_repE"],repair_mass=z["port_repM"],W=z["Wplus"],B=z["B"],deficit=z["Mmiss"],empty=z["empty_onset"],retreat=z["traces"][16]["start_pos"][0]-z["x"][0] if c["id"]!="free-reference" else None,first_invariant=first,irreversible=invariant(c,portfinal),cycles=cycles,generations=gens,ideal_net_per_repair_J=bounds,events=z["events"])
    for r in rows:
        z=r["final"];c=cases[r["id"]];label=[r["dt"],r["id"]]
        test(1,z["mass_err"]<=1e-9 and z["minstock"]>=-1e-9 and z["minpositive"]>=-1e-9 and z["max_u"]<=.5+1e-12 and z["history_err"]<=1e-12 and z["swap_err"]==0 and z["port_threshold_err"]<=1e-9 and close(z["port_repE"],rc*z["port_repM"]) and close(z["growth_energy"],10*z["growth_mass"]) and z["active_g_min"]>=0,label)
        test(2,max(z["energy_err"],z["mechanical_err"])<=(.05 if r["dt"]==C["dt"][-1] else .2) and z["momentum_err"]<=1e-8 and z["reaction_err"]<=1e-8 and z["identity_err"]<=1e-8 and z["flow_err"]<=1e-9 and z["force_err"]<=1e-9 and z["component_err"]<=1e-9 and z["D"]>=-1e-9 and z["Dflow"]>=-1e-9 and z["max_pen"]<=.02 and z["impulse_err"]<=1e-8 and z["wall_no_contact_impulse"]<=1e-8,label)
        prevF=prevM=0.;previous=None;inv_seen=False
        for j in z["traces"]:
            pre,mid,post=j["pre"],j["post_repair"],j["post"];idx=j["tick"];S=copy.deepcopy(pre)
            test(1,post["port_fract"]>=prevF-1e-9 and post["port_debris"]>=prevM-1e-9,[label,idx,"history"]);prevF=post["port_fract"];prevM=post["port_debris"]
            if previous is not None:
                test(1,close(previous["end_pos"],j["start_pos"],1e-12) and close(previous["end_v"],j["start_v"],1e-12) and same(previous["end"],pre,list(pre)),[label,idx,"persistent boundary"])
            test(1,all(pre[k]>=mid[k]-1e-9 and mid[k]>=post[k]-1e-9 and post[k]>=j["end"][k]-1e-9 for k in ("P","X","drive")),[label,idx,"finite monotone stocks"])
            test(7,not inv_seen or invariant(c,j["end"]),[label,idx,"invariant persistence"])
            inv_seen|=invariant(c,post) or invariant(c,j["end"])
            previous=j
            moving=math.hypot(*j["start_v"])>.01 or math.hypot(*j["cmd"]["u"])>0
            if c["regulation"]=="local":
                flags={"p":not pre["port_active"][0],"s":not pre["port_active"][1],"m":c["repair"] and not all(pre["active"]),"g":c["mode"]=="plastic" and pre["growth_mass"]==0 and sum(pre["H"])>=.04}
                order="" if moving else "".join(k for k in c["local_order"] if flags[k])
                test(3,not c["event_order"] and not c["repair_at"] and not c["port_repair"] and not c["build_at"],[label,idx,"no physiological calendar"])
                if pre["growth_mass"]>0:test(3,same(pre,j["end"],["H","growth_mass","growth_energy"]),[label,idx,"development capacity spent"])
                if c["signal_off"]:test(3,pre["H"]==[0,0],[label,idx,"signal-off"])
            else:order=c["event_order"].get(str(idx),"")
            expected_ops=[]
            for op in order:
                before=copy.deepcopy(S);expected=None
                if op in ("p","s"):
                    slot=(0 if op=="p" else 1) if c["regulation"]=="local" else next((e["slot"] for e in c["port_repair"] if e["tick"]==idx),None)
                    if slot is not None:
                        if S["port_active"][slot]:expected=dict(kind="active",slot=slot,tick=idx)
                        else:
                            mass=c["port_mass"][slot];cost=rc*mass
                            limits=[k for k,v in [("motion",moving),("material",S["P"]<mass-1e-12),("energy",q*S["R"]<cost-1e-12)] if v]
                            if limits:expected=dict(kind="port-reject",reason=limits[0],limits=limits,slot=slot,tick=idx)
                            else:
                                expected=dict(kind="port-repair",slot=slot,tick=idx,mass=mass,energy=cost)
                                S["P"]-=mass;S["R"]-=cost/q;S["S"]+=cost/q;S["Q"]+=cost;S["port_active"][slot]=True;S["port_repE"]+=cost;S["port_repM"]+=mass
                elif op=="m" and c["repair"] and (c["regulation"]=="local" or idx in c["repair_at"]) and not all(S["active"]):
                    limits=[k for k,v in [("motion",moving),("material",S["P"]<.02-1e-12),("energy",q*S["R"]<.65-1e-12)] if v]
                    if limits:expected=dict(kind="reject",reason=limits[0],limits=limits,tick=idx)
                    else:
                        slot=S["active"].index(False);expected=dict(kind="repair",slot=slot,tick=idx,mass=.02,energy=.65)
                        S["active"][slot]=True;S["P"]-=.02;S["R"]-=.065;S["S"]+=.065;S["Q"]+=.65;S["repair_energy"]+=.65
                elif op=="g" and (c["regulation"]=="local" or idx in c["build_at"]):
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
            expected_u=next(s["u"] for s in reversed(c["segments"]) if s["tick"]<=idx)
            test(8,j["cmd"]["u"]==expected_u,[label,idx,"prescribed command"])
            test(8,set(j["obs"])=={"rays","touch","touch_impulse_Ns","fuel_kg","velocity_body"} and j["obs"]["velocity_body"]==j["start_v"] and j["obs"]["fuel_kg"]==pre["R"],[label,idx,"schema"])
    refs=[by[dt]["free-reference"]["reference_error"] for dt in C["dt"]];refine=[max(r[k] for k in ("x","v","W")) for r in refs]
    test(3,all(refs[-1][k]<=v for k,v in dict(x=.003,v=.003,H=.003,W=.003,R=.001,A=.0001,G=.01).items()) and refine[1]<=.65*refine[0]+1e-9,"free")
    for dt,z in by.items():
        def j(k,i):return t(z[k],i)
        def ops(k,i):return [o["event"] for o in j(k,i)["operations"]]
        def cnt(k,i,kind):return sum(e["kind"]==kind for e in ops(k,i))
        def gm(k,i):return sum(e["mass"] for e in ops(k,i) if e["kind"]=="growth")
        nominal=[k for k in z if k.startswith("holdout-")]
        for k in nominal+["calendar-miss"]:
            f=z[k]["final"];fr=[e for e in f["events"] if e["kind"]=="fracture" and e["slot"]==0]
            for i in range(15):
                a,b=j(k,i),j("holdout-x-plastic",i)
                test(4,same(a["pre"],b["pre"],list(a["pre"])) and close(a["start_pos"],b["start_pos"]) and close(a["start_v"],b["start_v"]),[dt,k,i,"matched pre"])
            a=j(k,14);pre=a["pre"];post=a["post"]
            test(4,f["onset"] is not None and f["onset"]<2.5 and fr and f["onset"]<fr[0]["time"]<2.5 and close([j(k,i)["accepted"] for i in range(10,14)],[.02,.015,.01,.005]) and pre["active"]==[False,True] and pre["port_active"]==[False,False] and pre["H"][0]>=.2 and abs(pre["H"][1])<=1e-9 and a["cmd"]["u"]==[0,0] and math.hypot(*a["start_v"])<=.01 and all(j(k,i)["accepted"]==0 for i in range(14,24)),[dt,k,"new rest and loss"])
            if k!="calendar-miss":
                plastic=k.endswith("plastic")
                test(4,all(not j(k,i)["operations"] for i in range(14)) and cnt(k,14,"repair")==1 and cnt(k,14,"port-repair")==2 and close(gm(k,14),.04 if plastic else 0) and close(post["P"],0 if plastic else .04) and close(post["gamma"],[8,4] if plastic else [4,4]) and all(post["port_active"]) and all(post["active"]) and (plastic or not any(e["kind"]=="growth" for e in f["events"])),[dt,k,"local response"])
            else:
                test(4,not ops(k,14) and not ops(k,15) and len(ops(k,18))==3 and len(ops(k,19))==1 and all("motion" in e.get("limits",[]) for i in (18,19) for e in ops(k,i)) and close(f["P"],.10) and f["growth_mass"]==f["repair_energy"]==f["port_repE"]==0,[dt,k,"calendar miss"])
        for k in ("drive-limited-fixed","drive-limited-plastic"):
            f=z[k]["final"];plastic=k.endswith("plastic")
            for i in range(11):
                a,b=j(k,i),j("holdout-x-plastic",i);fields=[x for x in a["pre"] if x!="drive"]
                test(5,same(a["pre"],b["pre"],fields) and close(a["start_pos"],b["start_pos"]) and close(a["start_v"],b["start_v"]),[dt,k,i,"matched before drive restriction"])
            a=j(k,14);post=a["post"]
            test(5,close([j(k,i)["accepted"] for i in range(10,14)],[.02,.01,0,0]) and close(j(k,11)["flow"],[.01/3,.02/3]) and close(post["drive"],0) and close(post["X"],.13) and close(post["port_ef"],[.01+.01/3,.01+.02/3]) and all(post["port_active"]) and all(f["port_active"]) and f["port_repM"]==0 and f["port_debris"]==0 and cnt(k,14,"repair")==1 and close(gm(k,14),.04 if plastic else 0) and close(post["P"],.04 if plastic else .08) and close(post["gamma"],[8,4] if plastic else [4,4]) and close(f["accepted"],.03) and not invariant(cases[k],post),[dt,k,"drive exhaustion not structural failure"])
        for k in nominal:
            a=j(k,16)
            test(6,a["end"]["R"]>0 and a["cap_steps"]==0 and close(a["post"]["gamma"],a["end"]["gamma"]) and math.hypot(*a["start_v"])<=.01,[dt,k,"valid early probe"])
        vx=lambda k:-j(k,16)["end_v"][0];vy=lambda k:j(k,16)["end_v"][1]
        test(6,vx("holdout-x-plastic")-vx("holdout-x-fixed")>=.06 and abs(vy("holdout-y-plastic")-vy("holdout-y-fixed"))<=.003,[dt,"directional response",vx("holdout-x-plastic"),vx("holdout-x-fixed"),vy("holdout-y-plastic"),vy("holdout-y-fixed")])
    met_all=[metrics(r) for r in rows]
    met={r["id"]:m for r,m in zip(rows,met_all) if r["dt"]==C["dt"][-1]}
    test(7,all(all(math.isfinite(v) for v in a.values() if isinstance(v,(int,float))) for a in met.values()) and len(met)==8,"complete metrics")
    test(8,all(r["replay_exact_ledger"] and r["replay_error"]<=1e-12 for r in fine.values()),"replays")
    test(9,len(rows)==16 and len(fine)==8 and len(blocks)==8 and {b["case"] for b in blocks}==set(cases) and {b["block"] for b in blocks}=={1,2,3,4} and all(sum(x["block"]==i for x in blocks)==2 for i in (1,2,3,4)) and all(b["runs"]==2 and b["elapsed_s"]<45 and b["rss_mib"]<512 and b["sha256"]==blocks[0]["sha256"] for b in blocks) and sum(b["elapsed_s"] for b in blocks)<360 and all(set(z)==set(cases) for z in by.values()),"resource and integrity")
    return dict(criteria=criteria,passed=all(criteria[f"C{i}"] for i in (1,2,3,4,5,7,8,9)),H1=all(criteria[f"C{i}"] for i in (1,2,3,4,5,7,8,9)),H2=criteria["C6"],issues=issues,metrics=met,runs=len(rows),steps=sum(r["steps"] for r in rows),replays=sum(r["replay_exact_ledger"] is True for r in rows),elapsed_s=sum(b["elapsed_s"] for b in blocks),rss_mib=max(b["rss_mib"] for b in blocks),free_refinement=refine,reference_fine=refs[-1])
if __name__=="__main__":
    records=[json.loads(l) for p in sys.argv[1:] for l in Path(p).read_text().splitlines() if l.strip()]
    result=evaluate([r for r in records if r["type"]=="dynamic"],[r for r in records if r["type"]=="block-summary"])
    print(json.dumps(result,indent=2,allow_nan=False))
    if not result["passed"]:raise SystemExit(1)
