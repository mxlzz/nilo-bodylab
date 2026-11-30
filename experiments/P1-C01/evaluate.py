"""Offline evaluation of all three preserved blocks. No simulation, no criteria fitting."""
import json,math,sys
from pathlib import Path
C=json.loads((Path(__file__).resolve().parent/"config.json").read_text())
def close(a,b,t=1e-9):
    if isinstance(a,list):return len(a)==len(b) and all(close(x,y,t) for x,y in zip(a,b))
    if isinstance(a,(float,int)):return abs(a-b)<=t
    return a==b
def evaluate(rows,blocks):
    results={dt:{r["id"]:r for r in rows if r["dt"]==dt} for dt in C["dt"]}
    cases={c["id"]:c for c in C["cases"]};fine=results[C["dt"][-1]]
    fs=[r["final"] for r in rows]
    C1=all(z["mass_err"]<=1e-9 and z["minstock"]>=-1e-9 and z["minpositive"]>=-1e-9 and z["active_g_min"]>=0 and z["max_u"]<=.5+1e-12 and z["history_err"]<=1e-12 and z["swap_err"]==0 for z in fs)
    C2=all(z["momentum_err"]<=1e-8 and z["reaction_err"]<=1e-8 and z["identity_err"]<=1e-8 and z["force_err"]<=1e-9 and z["wall_no_contact_impulse"]<=1e-8 and z["max_pen"]<=.02 and z["impulse_err"]<=1e-8 and z["component_err"]<=1e-9 and z["D"]>=-1e-9 and max(z["energy_err"],z["mechanical_err"])<=(.05 if r["dt"]==C["dt"][-1] else .20) for r,z in zip(rows,fs))
    refs=[results[dt]["free-reference"]["reference_error"] for dt in C["dt"]]
    E=[max(r[k] for k in ("x","v","W")) for r in refs]
    C3=all(refs[-1][k]<=v for k,v in dict(x=.003,v=.003,H=.003,W=.003,R=.001,A=.0001,G=.01).items()) and E[1]<=.65*E[0]+1e-9 and all(fine[k]["retreat_error"]["valid"] and max(fine[k]["retreat_error"][a] for a in ("x","v","W"))<=.003 for k in ("full-x-fixed","full-x-plastic"))
    C4=C5=C6=True;issues=[]
    def test(n,cond,desc):
        if not cond:issues.append([n,desc])
        return bool(cond)
    def same(a,b,fields):return all(close(a[k],b[k]) for k in fields)
    for dt,z in results.items():
        def t(k,i):return z[k]["final"]["traces"][i]
        def pre(k):return t(k,11)["pre"]
        def post(k):return t(k,11)["post"]
        def op(k,typ):return next((a for a in t(k,11)["operations"] if a["op"]==typ),None)
        def growth(k):return op(k,"growth")["event"]["mass"]
        def repaired(k):return op(k,"repair") is not None and op(k,"repair")["event"]["kind"]=="repair"
        nom=[k for k in z if k not in ("remote","free-reference")]
        for k in nom:
            a=z[k]["final"];t10=t(k,10);fs0=[e for e in a["events"] if e["kind"]=="fracture" and e["slot"]==0]
            ok=a["onset"] is not None and a["onset"]<2.5 and fs0 and a["onset"]<fs0[0]["time"]<2.5 and sum(t10["pre"]["active"])==1 and t10["repair"] is not None and t10["repair"]["kind"]=="reject" and t10["repair"]["reason"] in ("energy","material") and t10["obs"]["touch"] and close(t10["accepted"],min(.16,t10["pre"]["X"],t10["pre"]["S"])) and not any(e["kind"]=="growth" and e["tick"]!=11 for e in a["events"])
            C4=test(4,ok,[dt,k,"arrival"]) and C4
            if cases[k]["mode"]=="plastic" and not cases[k]["signal_off"]:C4=test(4,pre(k)["H"][0]>=.2 and abs(pre(k)["H"][1])<=1e-9,[dt,k,"history"]) and C4
            for i in range(11):
                a,b=t(k,i),t("full-x-fixed",i)
                fields=["R","fract","gamma","active","debris"]+([] if cases[k]["signal_off"] else ["H"])
                C4=test(4,same(a["pre"],b["pre"],fields) and close(a["start_pos"],b["start_pos"]) and close(a["start_v"],b["start_v"]),[dt,k,i,"pre"]) and C4
            a,b=t(k,11),t("full-x-fixed",11)
            C4=test(4,same(a["pre"],b["pre"],["fract","gamma","active","debris"]+([] if cases[k]["signal_off"] else ["H"])) and close(a["start_pos"],b["start_pos"]) and close(a["start_v"],b["start_v"]) and (cases[k]["X"]!=.16 or close(a["pre"]["R"],b["pre"]["R"])),[dt,k,"pre11"]) and C4
        for axis in ("x","y"):
            for mode,A in (("fixed",[0.,0.]),("plastic",[.04,0.]),("balanced",[.02,.02]),("specialist-x",[.04,0.]),("specialist-y",[0.,.04])):
                k=f"full-{axis}-{mode}";a=post(k);want=[4+100*x for x in A]
                C4=test(4,repaired(k) and close(a["new_mass"],A) and close(a["gamma"],want) and close(a["repair_energy"],.65) and close(a["growth_energy"],10*sum(A)) and close(a["P"],.04-sum(A)) and close(a["R"],post(f"full-{axis}-fixed")["R"]-sum(A)),[dt,k,"full"]) and C4
        a,b=z["full-x-plastic"]["final"],z["full-x-growth-first"]["final"]
        C4=test(4,repaired("full-x-growth-first") and close(growth("full-x-growth-first"),.04) and same(a,b,["x","v","R","new_mass","debris"]) and close(post("full-x-growth-first")["gamma"],[8,4]),[dt,"order-full"]) and C4
        C4=test(4,repaired("signal-off") and growth("signal-off")==0 and pre("signal-off")["H"]==[0,0] and all(not repaired(k) and growth(k)==0 for k in ("no-precursor-fixed","no-precursor-plastic")) and not t("remote",10)["cmd"]["exchange"] and not t("remote",10)["obs"]["touch"] and t("remote",10)["obs"]["rays"][0] is not None and t("remote",10)["accepted"]==0,[dt,"controls"]) and C4
        C5=test(5,all(repaired(k) and growth(k)==0 and close(post(k)["P"],0) for k in ("material-fixed","material-repair-first")) and close(growth("material-growth-first"),.02) and not repaired("material-growth-first") and op("material-growth-first","repair")["event"]["reason"]=="material" and op("material-growth-first","repair")["before"]["R"]*10>=.65 and close(post("material-growth-first")["gamma"],[4,2]),[dt,"material"]) and C5
        a=post("energy-repair-first");b=post("energy-growth-first");a_mass=growth("energy-repair-first")
        C5=test(5,repaired("energy-fixed") and post("energy-fixed")["R"]>0 and repaired("energy-repair-first") and 0<a_mass<.04 and a["R"]<=1e-9 and a["P"]>0 and abs(sum(j["Wplus"] for j in z["energy-repair-first"]["final"]["traces"][11:]))<=1e-9 and close(a["gamma"],[4+100*a_mass,4]) and close(growth("energy-growth-first"),.04) and not repaired("energy-growth-first") and op("energy-growth-first","repair")["event"]["reason"]=="energy" and b["P"]>=.02-1e-9 and close(b["gamma"],[6,2]),[dt,"energy"]) and C5
        C5=test(5,all(t(k,10)["accepted"]==0 and not repaired(k) for k in ("dry-fixed","dry-plastic")) and close(growth("dry-plastic"),.04) and close(post("dry-fixed")["R"]-post("dry-plastic")["R"],.04),[dt,"dry"]) and C5
        # Independent algebraic reference per event, propagated from tick11 pre-event.
        for k,r in z.items():
            c=cases[k];j=t(k,11);S=dict(j["pre"]);S["active"]=list(S["active"]);S["new_mass"]=list(S["new_mass"]);moving=math.hypot(*j["start_v"])>.01
            order=["growth","repair"] if c["order"]=="growth-first" else ["repair","growth"]
            for typ in order:
                if typ=="repair" and c["repair"] and 11 in c["repair_at"] and not all(S["active"]):
                    if not moving and S["P"]>=.02-1e-12 and S["R"]*10>=.65-1e-12:
                        S["active"][S["active"].index(False)]=True;S["P"]-=.02;S["R"]-=.065;S["S"]+=.065;S["repair_energy"]+=.65
                elif typ=="growth":
                    h=sum(S["H"]);d=0.;w=[0.,0.]
                    if c["mode"]=="plastic" and h>=.04:d=min(.04,.2*h);w=[x/h for x in S["H"]]
                    elif c["mode"] in ("balanced","specialist-x","specialist-y"):d=.04;w={"balanced":[.5,.5],"specialist-x":[1,0],"specialist-y":[0,1]}[c["mode"]]
                    a=0 if moving else max(0,min(d,S["P"],S["R"]));S["P"]-=a;S["R"]-=a;S["S"]+=a;S["new_mass"]=[a*x for x in w];S["growth_mass"]+=a;S["growth_energy"]+=10*a
                ref=op(k,typ)
                if ref is not None:
                    S["gamma"]=[2*sum(S["active"])+100*a for a in S["new_mass"]]
                    C5=test(5,same(S,ref["after"],["P","R","S","active","new_mass","growth_mass","growth_energy","repair_energy","gamma","fract","debris"]),[dt,k,typ,"algebra"]) and C5
            C5=test(5,same(S,j["post"],["P","R","S","active","new_mass","growth_mass","growth_energy","repair_energy","fract","debris"]),[dt,k,"algebra-final"]) and C5
        v=lambda k:z[k]["metrics"]["v025"]
        positive=lambda k:t(k,13)["pre"]["R"]>0
        C6=test(6,all(positive(k) for k in ("full-x-plastic","full-x-fixed","full-x-balanced","full-y-plastic","full-y-fixed","full-y-balanced")) and v("full-x-plastic")-v("full-x-fixed")>=.06 and v("full-x-plastic")-v("full-x-balanced")>=.025 and abs(v("full-y-plastic")-v("full-y-fixed"))<=.003 and v("full-y-balanced")-v("full-y-plastic")>=.025 and close(t("full-x-plastic",13)["pre"]["new_mass"],[.04,0]) and close(t("reserved-tough",13)["pre"]["new_mass"],[.04,0]),[dt,"response"]) and C6
        frag=[e for e in z["fragile-control"]["final"]["events"] if e["kind"]=="new-fracture" and e["axis"]==0]
        C6=test(6,len(frag)==1 and 2.75<frag[0]["time"]<=4.5 and close(frag[0]["mass"],.04) and close(frag[0]["energy"],.02) and z["fragile-control"]["final"]["new_mass"][0]==0,[dt,"fragility"]) and C6
    utility={}
    for mode in ("fixed","plastic","balanced","specialist-x","specialist-y"):
        rs=[fine[f"full-{a}-{mode}"]["metrics"] for a in ("x","y")]
        den=sum(x["chemical"] for x in rs)
        utility[mode]=dict(mean_dx025=sum(x["dx025"] for x in rs)/2,mean_dx15=sum(x["dx15"] for x in rs)/2,mean_chemical=den/2,efficiency025=sum(x["dx025"] for x in rs)/den if den else None,efficiency15=sum(x["dx15"] for x in rs)/den if den else None)
    C7=all(all(math.isfinite(r["metrics"][k]) for k in ("dx025","dx15","v025","chemical","W","basal","deficit","repair","growth","fract","debris")) for r in rows)
    C8=all(r["replay_exact_ledger"] and r["replay_error"]<=1e-12 for r in fine.values()) and all(all(set(j["obs"])=={"rays","touch","touch_impulse_Ns","fuel_kg","velocity_body"} and j["obs"]["fuel_kg"]==j["pre"]["R"] and j["obs"]["velocity_body"]==j["start_v"] for j in z["traces"]) for z in fs)
    C9=len(rows)==52 and all(set(z)==set(cases) for z in results.values()) and len(fine)==26 and len(blocks)==3 and {b["block"] for b in blocks}=={1,2,3} and all(b["elapsed_s"]<90 and b["rss_mib"]<512 for b in blocks) and sum(b["elapsed_s"] for b in blocks)<270 and all(b["sha256"]==blocks[0]["sha256"] for b in blocks)
    criteria={f"C{i+1}":bool(v) for i,v in enumerate((C1,C2,C3,C4,C5,C6,C7,C8,C9))}
    return dict(criteria=criteria,passed=all(criteria.values()),H1=all(criteria.values()),utility=utility,issues=issues,reference_fine=refs[-1],free_refinement=E,elapsed_s=sum(b["elapsed_s"] for b in blocks),rss_mib=max(b["rss_mib"] for b in blocks),runs=len(rows),steps=sum(r["steps"] for r in rows),replays=sum(r["replay_exact_ledger"] is True for r in rows))
if __name__=="__main__":
    records=[json.loads(l) for p in sys.argv[1:] for l in Path(p).read_text().splitlines() if l.strip()]
    result=evaluate([r for r in records if r["type"]=="dynamic"],[r for r in records if r["type"]=="block-summary"])
    print(json.dumps(result,indent=2,allow_nan=False))
    if not result["passed"]:raise SystemExit(1)
