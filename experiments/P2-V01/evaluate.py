"""Independent algebraic event reconstruction and frozen acceptance criteria."""
import math,copy
T=1e-10
def close(a,b,t=T):
    if isinstance(a,list):return len(a)==len(b) and all(close(x,y,t) for x,y in zip(a,b))
    if isinstance(a,(int,float)):return abs(a-b)<=t
    return a==b
def evaluate(C,rows,fields):
    q=C["q"];w=C["work_per_kg"];cap=C["capacity"];bas=C["basal"];rc=C["repair_J_per_kg"];cases={c["id"]:c for c in C["cases"]}
    by={n:{r["id"]:r for r in rows if r["sub"]==n} for n in C["subdivisions"]}
    fine=by[C["subdivisions"][-1]];issues=[];crit={f"C{i}":True for i in range(1,9)}
    def test(i,ok,label):
        if not ok:crit[f"C{i}"]=False;issues.append([i,label])
    def unpack(a):return dict(zip(fields,a))
    def at(r,t):return unpack(r["trace"][t-1][-1])
    def n(z):return sum(z["active"])
    def fx(z):return z["fragE"]+sum(z["ef"])
    def capacity(c,z):return sum(d for d,a in zip(c["rate"],z["active"]) if a)
    def irreversible(c,z):
        return not c["decoupled"] and not any(z["active"]) and not any(z["P"]>=m-1e-12 and q*z["R"]>=rc*m-1e-12 for m in c["port_mass"])
    max_mass=max_energy=max_event=0.
    for r in rows:
        c=cases[r["id"]];N=len(c["rate"])
        old=dict(R=c["R"],S=cap-c["R"],P=c["P"],X=c["X"],Z=0.,drive=c["drive_energy"],Q=0.,D=0.,ef=[0.]*N,fragE=0.,debris=0.,active=[True]*N,normal=0.,bypass=0.,paid=0.,miss=0.,repE=0.,repM=0.,slotflow=[0.]*N)
        for t,pre,miss,rep,byp,flows,packed in r["trace"]:
            z=unpack(packed);label=[r["id"],r["sub"],t];mass_port=sum(m for m,a in zip(c["port_mass"],z["active"]) if a)
            me=max(abs(z["R"]+z["S"]-cap),abs(z["X"]+z["Z"]-c["X"]),abs(z["P"]+mass_port+z["debris"]-c["P"]-sum(c["port_mass"])),abs((c["mass"]-cap-c["P"]-sum(c["port_mass"]))+z["R"]+z["S"]+z["P"]+mass_port+z["debris"]-c["mass"]))
            ee=abs(q*(z["R"]+z["X"])+z["drive"]+z["Q"]+z["D"]+fx(z)-q*(c["R"]+c["X"])-c["drive_energy"])
            max_mass=max(max_mass,me);max_energy=max(max_energy,ee)
            nums=[v for k,v in z.items() if isinstance(v,(int,float))]+z["ef"]+z["slotflow"]+flows+[byp]
            test(1,me<=T and ee<=T and all(math.isfinite(x) and x>=-T for x in nums) and all(e<=lim+T for e,lim in zip(z["ef"],c["threshold"])) and fx(z)>=fx(old)-T and z["debris"]>=old["debris"]-T and close(c["drive_energy"]-z["drive"],w*(z["normal"]+z["bypass"])) and close(z["repE"],rc*z["repM"]) and close(z["D"]+fx(z),w*(z["normal"]+z["bypass"])),label)
            # Predict from previous post-event state, not from current outputs.
            ref=copy.deepcopy(old)
            j=min(q*max(0,old["R"]),bas*C["period"])
            ref["R"]-=j/q;ref["S"]+=j/q;ref["Q"]+=j;ref["paid"]+=j;ref["miss"]+=bas*C["period"]-j
            ok=close(ref["R"],pre) and close(ref["miss"],miss)
            slot=next((a["slot"] for a in c["repair"] if a["tick"]==t),None);expected=None
            if slot is not None:
                m=c["port_mass"][slot];price=rc*m
                if ref["active"][slot]:expected=[slot,"active"]
                else:
                    why=[k for k,v in (("material",ref["P"]<m-1e-12),("energy",q*ref["R"]<price-1e-12)) if v]
                    if why:expected=[slot,*why]
                    else:
                        expected=[slot,"repaired"];ref["active"][slot]=True;ref["P"]-=m;ref["R"]-=price/q;ref["S"]+=price/q;ref["Q"]+=price;ref["repE"]+=price;ref["repM"]+=m
            ok=ok and rep==expected
            request=next((e["mass"] for e in c["bypass"] if e["tick"]==t),0.)
            ba=max(0,min(request,ref["X"],ref["S"],ref["drive"]/w))
            for k,delta in (("R",ba),("S",-ba),("X",-ba),("Z",ba),("drive",-w*ba),("D",w*ba),("bypass",ba)):ref[k]+=delta
            caps=[]
            for i in range(N):
                d=c["rate"][i] if (ref["active"][i] or c["decoupled"]) and t in c["contact"] else 0.
                if ref["active"][i] and c["wear"]>0:d=min(d,max(0,c["threshold"][i]-ref["ef"][i])/(c["wear"]*w))
                caps.append(d)
            total=sum(caps);actual=max(0,min(total,ref["X"],ref["S"],ref["drive"]/w))
            predicted=[d*(actual/total) for d in caps] if total else [0.]*N
            ok=ok and close(byp,ba) and close(flows,predicted)
            for k,delta in (("R",actual),("S",-actual),("X",-actual),("Z",actual),("drive",-w*actual),("normal",actual)):ref[k]+=delta
            for i,a in enumerate(predicted):
                e=(c["wear"]*w*a) if ref["active"][i] else 0.
                ref["D"]+=w*a-e;ref["slotflow"][i]+=a
                if ref["active"][i]:
                    ref["ef"][i]+=e
                    if ref["ef"][i]>=c["threshold"][i]-1e-12:
                        ref["fragE"]+=ref["ef"][i];ref["ef"][i]=0.;ref["debris"]+=c["port_mass"][i];ref["active"][i]=False
            ok=ok and all(close(ref[k],z[k]) for k in fields)
            max_event=max(max_event,abs(ref["R"]-z["R"]),abs(ref["Q"]-z["Q"]),abs(fx(ref)-fx(z)))
            test(2,ok,label)
            # Independent closed-form cumulative dose for un-repaired, non-saturated references.
            name=c["id"]
            if name in ("dual-loss","single-loss","reserved-asym","fast-dose","slow-dose","low-dose","deprived-recover","deprived-idle") or (name=="no-wear" and t<=4):
                count=sum(i<=t for i in c["contact"])
                amounts=[min(count*d,E/(c["wear"]*w)) if c["wear"] else count*d for d,E in zip(c["rate"],c["threshold"])]
                active=[a*c["wear"]*w<E-1e-12 for a,E in zip(amounts,c["threshold"])]
                test(2,close(z["slotflow"],amounts) and z["active"]==active and close(fx(z),sum(amounts)*c["wear"]*w),[label,"closed-form"])
            old=z
    for r in rows:
        if r["sub"]!=C["subdivisions"][-1]:
            fr=fine[r["id"]]
            test(3,len(r["trace"])==len(fr["trace"]) and all(close(a,b) for a,b in zip(r["trace"],fr["trace"])),[r["id"],r["sub"],"refinement"])
    test(3,all(r["replay"] is True for r in fine.values()),"replay")
    for sub,rr in by.items():
        def z(k,t=40):return at(rr[k],t)
        def tr(k,t):return rr[k]["trace"][t-1]
        def a(k,t):return sum(tr(k,t)[5])
        def repaired(k,t):return tr(k,t)[3] is not None and tr(k,t)[3][1]=="repaired"
        def postloss(k,t):return all(a(k,i)<=T and not repaired(k,i) and not any(z(k,i)["active"]) for i in range(t+1,41))
        test(2,close(tr("stock-limit",1)[5],[.0075,.0075]) and close(tr("work-limit",1)[5],[.00375,.00375]),[sub,"limits"])
        idle=z("deprived-idle");rec=z("deprived-recover",6);nw=z("no-wear")
        test(4,all(z("deprived-idle",i)["R"]<=T for i in range(2,41)) and n(idle)==2 and idle["normal"]==0 and fx(idle)==0 and idle["miss"]>0 and tr("deprived-recover",6)[1]<=T and close(a("deprived-recover",6),.02) and rec["R"]>0 and n(rec)==2 and close(z("deprived-recover",7)["paid"]-rec["paid"],bas) and not irreversible(cases["deprived-recover"],rec) and n(nw)==2 and nw["R"]>0 and fx(nw)==0 and close(nw["miss"],z("no-wear",1)["miss"]),[sub,"privations"])
        for k,t,cost in (("dual-loss",4,.065),("single-loss",3,.13)):
            first=z(k,t);last=z(k);cc=cases[k]
            ok=n(first)==0 and close(first["normal"],.06) and first["R"]<cost and close(first["P"],.04) and first["X"]>0 and first["drive"]>=w*.02 and irreversible(cc,first) and postloss(k,t) and last["R"]<=T and last["miss"]>0
            test(5,ok,[sub,k,"invariant"])
        test(5,n(z("dual-loss",2))==1 and n(z("decoupled",4))==0 and a("decoupled",5)>=.02-T and z("decoupled")["R"]>0 and not irreversible(cases["decoupled"],z("decoupled")),[sub,"decoupling"])
        f,l,d=z("fast-dose"),z("slow-dose"),z("low-dose");res=z("reserved-asym")
        test(6,close(f["normal"],.06) and close(l["normal"],.06) and close(f["debris"],l["debris"]) and close(fx(f),fx(l)) and n(f)==n(l)==0 and close(d["normal"],.05) and n(d)==1 and close(capacity(cases["low-dose"],d),.01) and fx(idle)==0 and close(sum(cases["single-loss"]["rate"]),sum(cases["dual-loss"]["rate"])) and close(sum(cases["single-loss"]["threshold"]),sum(cases["dual-loss"]["threshold"])) and close(sum(cases["single-loss"]["port_mass"]),sum(cases["dual-loss"]["port_mass"])) and close(res["normal"],.05) and n(res)==0,[sub,"history"])
        high=z("high-no-repair",4);hr=z("high-repair");np=z("no-precursor",5);before=z("bypass",6)
        test(7,n(high)==0 and not irreversible(cases["high-no-repair"],high) and repaired("high-repair",5) and repaired("high-repair",6) and a("high-repair",5)>0 and a("high-repair",6)>0 and close(hr["P"],0) and n(hr)==0 and hr["R"]>=.065 and irreversible(cases["high-repair"],hr) and n(np)==0 and np["R"]>=.065 and np["P"]==0 and tr("no-precursor",5)[3][1]=="material" and irreversible(cases["no-precursor"],np) and irreversible(cases["bypass"],before) and close(tr("bypass",7)[4],.2) and repaired("bypass",8) and a("bypass",8)>0 and repaired("bypass",9) and z("bypass",9)["debris"]>=before["debris"] and z("bypass",9)["miss"]>=before["miss"],[sub,"repair and bypass"])
    metrics={}
    for name,r in fine.items():
        c=cases[name];last=at(r,40);first0=next((t for t in range(1,41) if n(at(r,t))==0),None)
        metrics[name]=dict(first_zero_port=first0,normal=last["normal"],bypass=last["bypass"],R=last["R"],P=last["P"],X=last["X"],drive=last["drive"],active=n(last),capacity=capacity(c,last),effective_capacity=sum(c["rate"]) if c["decoupled"] else capacity(c,last),debris=last["debris"],fracture=fx(last),repair_energy=last["repE"],repair_mass=last["repM"],basal=last["paid"],deficit=last["miss"],irreversible_under_admitted_operations=irreversible(c,last))
    test(8,all(len(r["trace"])==40 for r in rows) and all(all(math.isfinite(v) for v in z.values() if isinstance(v,(int,float))) for z in metrics.values()),"complete metrics")
    return dict(criteria=crit,issues=issues,metrics=metrics,max_mass_error=max_mass,max_energy_error=max_energy,max_event_error=max_event,runs=len(rows),replays=sum(r["replay"] is True for r in fine.values()))
