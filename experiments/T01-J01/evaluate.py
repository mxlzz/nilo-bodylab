"""J01 independent scalar contrast; reuse frozen E01 evaluator predicates only.
No runtime, controller, native solver, or physiological implementation imports."""
import base64,hashlib,importlib.util,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location("e01_checks",ROOT/"T01-E01/evaluate.py")
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
near=e.near
IDS=("nominal-zero","nominal-pulse","scarce-zero","scarce-pulse","dry-pulse","low-reserve","repair-off","disabled")
NEG=("digest","wrong-ownership","wrong-partition","negative-precursor","wrong-rest-connected","cursor","truncated-vector","negative-escrow","wrong-debit","wrong-phase","altered-heat","changed-fixture","nonzero-force","inconsistent-reserve")

def reference(c,dt):
    body=c["body"];f=body["fracture"];e0=next(o["E"] for o in body["organisms"] if o["id"]=="A")
    reason="disabled" if not c["motor"] else "no-command" if not c["command"] else "reserve" if e0<4 else None
    debit=4 if reason is None else 0
    E=e0-debit;Q=0;D=.85;u=.4;rest=.85;connected=True;prec=f["precursor"];waste=0;sink=0.;broken=None;rejections={};deficits=0;n=0
    esc=.025*debit;work=heat=0.;phase="active" if debit else "settled"
    rows=[];events=[];rounds=[];history=[]
    def act():
        return dict(reason=reason,command=c["command"],debit=debit,phase=phase,escrow=esc,heat=heat,work=work)
    def sample(i):
        return dict(step=i,D=D,u=u,rest=rest,connected=connected,U=2*(D-rest)**2 if connected else 0.,force=4*(D-rest) if connected else 0.,K=u*u/3,sink=sink,material=[49-f["precursor"],prec,int(connected),waste],broken=broken,rejections=dict(rejections),deficits=deficits,A=[E,Q],B=[2*n,3*n],stock=dict(x=100-n,z=n,d=100-n))
    initial=sample(0);initial_act=act()
    for i in range(1,round(.4/dt)+1):
        force=float(bool(debit and i<=round(.06/dt) and connected))
        old=D
        u+=1.5*(force-(4*(D-rest) if connected else 0.))*dt
        D+=u*dt
        w=force*(D-old);work+=w;esc-=2*w;heat+=w
        if phase=="active" and (i==round(.06/dt) or not connected):
            heat+=esc;esc=0.;phase="settled"
        if i%round(.02/dt)==0:
            before=sample(i);basal=E>0;n+=1
            if basal:E-=1;Q+=1
            else:deficits+=1
            rounds.append((i,basal,before,sample(i)))
        pre=sample(i)
        if connected and pre["U"]>=f["threshold"]:
            connected=False;broken=i;waste+=1;sink+=pre["U"];rejections={}
            history.append(dict(kind="fracture",step=i,rest=rest,energy=pre["U"]))
            events.append((i,"fracture",None))
        if not connected and f["mode"]=="local" and broken is not None and i-broken>=round(.02/dt):
            why="reach" if D>.96 else "precursor" if prec<1 else "reserve" if E<2 else None
            if why is None:
                connected=True;rest=D;prec-=1;E-=2;Q+=2
                history.append(dict(kind="repair",step=i,rest=rest,energy=.05))
                events.append((i,"repair",None))
            else:
                count=rejections.get(why,0);rejections[why]=count+1
                if count==0:events.append((i,"repair",why))
        rows.append(dict(pre=pre,post=sample(i),force=force,work=w,actuator=act()))
    return initial,initial_act,rows,events,rounds,history

def actuator_ok(actual,wanted):
    return set(actual)==set(wanted) and all(actual[k]==wanted[k] for k in ("reason","command","debit","phase")) and type(actual["debit"])==int and all(near(actual[k],wanted[k]) and actual[k]>=0 for k in ("escrow","heat","work"))

def ray_ok(obs,record,c,expected_E):
    pub=obs["public"];priv=obs["private"];z=record["physical"]
    origin=[z["pos"]["AP"][0],z["pos"]["AP"][1]+.25,0.]
    # Independent ray-sphere intersection, excluding the actual A core members.
    hits=[]
    for name,pos in z["pos"].items():
        if name in ("AP","AC"):continue
        dx=pos[0]-origin[0];dy=pos[1]-origin[1];disc=.25**2-dx**2
        if disc>=0:
            for t in (dy-math.sqrt(disc),dy+math.sqrt(disc)):
                if t>=0:hits.append((t,name))
    expected=min(hits) if hits else None
    expected_range=expected[0] if c["sensor"] and expected is not None and expected[0]<=1 else None
    return set(pub)=={"range_m","velocity_body_m_s","reserve_J"} and set(priv)=={"origin","axis","raw","hit"} and near(priv["origin"],origin) and near(priv["axis"],[0.,1.,0.]) and ((priv["raw"]<0 and priv["hit"] is None) if expected is None else near(priv["raw"],expected[0]) and priv["hit"]==expected[1]) and near(pub["range_m"],expected_range) and near(pub["velocity_body_m_s"],z["bodies"][0]["V"]) and near(pub["reserve_J"],.025*expected_E)

def check(row,c):
    dt=row["dt"];b=row["baseline"];ini,ia,expected,events,rounds,history=reference(c,dt);C={f"C{i}":True for i in (1,2,3,5,6)}
    p,s,f=e.check_sample(e.project_record(row["initial"]["native"]),ini,dt);C["C1"]&=p;C["C2"]&=s;C["C3"]&=f and actuator_ok(row["initial"]["actuator"],ia)
    C["C5"]&=ray_ok(row["observation0"],row["initial"]["native"],c,ini["A"][0]+ia["debit"])
    C["C1"]&=len(b["trace"])==len(expected)==len(b["records"])
    e0=ini["A"][0]+ia["debit"];maxE=0.;maxD=0.;maxu=0.;elastic=False;prev=ini["D"]
    for pair,r in zip(b["trace"],expected):
        act=pair["actuation"];F=r["force"]
        C["C1"]&=near(act["applied"],[0,F,0,0,0,0,0,0,0,0,-F,0])
        measured=F*(pair["pre"]["connector"]["D"]-prev)
        C["C3"]&=near(act["work"],r["work"]) and near(act["work"],measured) and act["work"]>=0 and actuator_ok(act["actuator"],r["actuator"])
        for key in ("pre","post"):
            a=pair[key];q=r[key];p,s,f=e.check_sample(a,q,dt);C["C1"]&=p;C["C2"]&=s;C["C3"]&=f
            maxD=max(maxD,abs(a["connector"]["D"]-q["D"]));maxu=max(maxu,abs(a["bodies"][0]["V"][1]-a["bodies"][3]["V"][1]-q["u"]))
            units=4*(a["stock"]["x"]+a["fuel"])+a["stock"]["d"]+sum(a["A"])+sum(a["B"])
            ledger=act["actuator"]
            residual=.025*(units-(500+e0))+ledger["escrow"]+ledger["heat"]+a["K"]+a["connector"]["U"]+a["sink"]-ini["K"]
            maxE=max(maxE,abs(residual));elastic|=a["connector"]["U"]>1e-12
        prev=pair["post"]["connector"]["D"]
    tx=b["transactions"];actual_events=[(t["step"],t["kind"],t.get("reason")) for t in tx]
    C["C2"]&=actual_events==events and all(e.check_transaction(t) for t in tx)
    actual_history=b["final"]["native"]["fracture"]["history"]
    C["C2"]&=len(actual_history)==len(history) and all(x["kind"]==y["kind"] and x["step"]==y["step"] and near(x["rest"],y["rest"]) and near(x["energy"],y["energy"]) for x,y in zip(actual_history,history))
    C["C3"]&=len(b["rounds"])==len(rounds)==20 and maxE<=dt
    C["C5"]&=len(b["rounds"])==20
    for rd,(i,basal,before,after) in zip(b["rounds"],rounds):
        C["C3"]&=e.check_round(rd,(i,basal)) and all(e.check_sample(e.project_record(rd["pre"]),before,dt)) and all(e.check_sample(e.project_record(rd["after_react"]),after,dt))
        C["C5"]&=ray_ok(rd["observation"],rd["pre"],c,before["A"][0])
    cut=round(.2/dt);at=expected[cut-1];cp=row["checkpoint"]["payload"];native=cp["native"];cr=native["record"]
    C["C6"]&=all(e.check_sample(e.project_record(cr),at["post"],dt)) and actuator_ok(cp["actuator"],at["actuator"]) and cp["actuator"]["phase"]=="settled" and cp["actuator"]["escrow"]==0
    C["C6"]&=all(row[k] is True for k in ("fresh","native_exact","prefix_equal","suffix_equal","all_equal","final_equal")) and set(row["negative"])==set(NEG) and all(v.startswith("checkpoint rejected:") for v in row["negative"].values())
    C["C6"]&=set(cp)=={"schema","fixture_hash","sources","native","actuator"} and cp["schema"]==1 and cp["fixture_hash"]==hashlib.sha256(e.canon(c)).hexdigest() and hashlib.sha256(e.canon(cp)).hexdigest()==row["checkpoint"]["sha256"] and cr["step"]==cut and near(cr["physical"]["t"],.2) and native["core"]=="4.0.1" and native["numpy"]=="2.3.5" and native["size"]*8==len(base64.b64decode(cr["vector"],validate=True)) and all(e.sha(ROOT/p)==v for p,v in (native["sources"]|cp["sources"]).items())
    last=b["trace"][-1]["post"];final=b["final"];C["C3"]&=actuator_ok(final["actuator"],expected[-1]["actuator"])
    C["C1"]&=all(e.check_sample(e.project_record(final["native"]),expected[-1]["post"],dt))
    return dict(id=row["id"],dt=dt,criteria={k:bool(v) for k,v in C.items()},maxE=maxE,maxD=maxD,maxu=maxu,elastic=elastic,events=actual_events,connected=last["connected"],deficits=last["deficits"],reserve=last["A"][0],repairs=c["body"]["fracture"]["precursor"]-last["material"][1],actuator=final["actuator"])

def contrast(by,dt):
    def s(k):return by[k,dt]
    def fractures(k):return [i*dt for i,t,r in s(k)["events"] if t=="fracture"]
    a,b=s("nominal-zero"),s("nominal-pulse");x,y=s("scarce-zero"),s("scarce-pulse")
    if not all(fractures(k) for k in IDS):return False
    return bool(a["connected"] and not b["connected"] and len(fractures("nominal-pulse"))==2 and fractures("nominal-zero")[0]-fractures("nominal-pulse")[0]>=.02 and x["connected"] and not y["connected"] and x["reserve"]==y["reserve"]==0 and x["deficits"]==0 and y["deficits"]==4 and s("dry-pulse")["repairs"]==0 and any(k=="repair" and r=="precursor" for _,k,r in s("dry-pulse")["events"]) and s("low-reserve")["actuator"]["reason"]=="reserve" and s("low-reserve")["deficits"]==17 and s("repair-off")["repairs"]==0 and s("disabled")["actuator"]["reason"]=="disabled" and all(s("disabled")[k]==a[k] for k in ("events","connected","deficits","reserve","repairs")))

def cap(path,t,m):
    x,y=Path(path).read_text().split()
    return 0<=float(x)<=t and 0<int(y)<=m

def main():
    raw,replay,tm,tr,regression,witness=sys.argv[1:7]
    cfg={c["id"]:c for c in json.loads((HERE/"config.json").read_text())}
    with open(raw) as stream:summary=[check(r,cfg[r["id"]]) for r in map(json.loads,stream)]
    by={(s["id"],s["dt"]):s for s in summary};full=len(summary)==len(by)==16 and set(by)=={(k,d) for k in IDS for d in (.001,.0005)} and set(cfg)==set(IDS)
    C={f"C{i}":full and all(s["criteria"][f"C{i}"] for s in summary) for i in (1,2,3,5,6)}
    C["C3"]&=full and all(not by[k,.001]["elastic"] or by[k,.0005]["maxE"]<=.75*by[k,.001]["maxE"] for k in IDS)
    C["C4"]=full and all(contrast(by,dt) for dt in (.001,.0005))
    w=json.loads(Path(witness).read_text());C["C5"]&=w.get("pass_all") is True and w.get("cases")==6
    reg=json.loads(Path(regression).read_text());C["C7"]=reg.get("pass_all") is True and set(reg.get("criteria",{}))=={"c","d","e"} and all(v is True for v in reg["criteria"].values())
    C["C8"]=full and e.sha(raw)==e.sha(replay) and all(cap(p,90,262144) for p in (tm,tr))
    # External harness must additionally enforce evaluator's own 15s/128MiB cap.
    C={k:bool(v) for k,v in sorted(C.items())}
    print("VERDICT="+json.dumps(dict(criteria=C,pass_all=all(C.values()),summary=summary,raw_sha256=e.sha(raw),replay_sha256=e.sha(replay)),sort_keys=True))
    return 0 if all(C.values()) else 1
if __name__=="__main__":sys.exit(main())
