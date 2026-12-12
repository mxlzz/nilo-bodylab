"""Independent B5-D discrete/analytical oracle and archive verification. No runtime imports."""
import copy,hashlib,importlib.util,itertools,json,math,os,subprocess,sys
from pathlib import Path
import scale_evaluate as o
HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location("b4_oracle",HERE.parent/"B4/evaluate.py");b4=importlib.util.module_from_spec(sp);sp.loader.exec_module(b4)
ck=o.ck;load=o.load;put=o.put;canon=o.canon;near=o.near;vec=o.vec
def matrix(dt,scale):
    a=o.body("A",o.direct(),[-.5,0],1,4);b=o.body("B",o.direct(),[.5,4],-1,4);c=o.body("C",o.relay(),[-1.5,8],1,2)
    d0=o.donor("D0",[0,0],12);d1=o.donor("D1",[0,4],12)
    r0=dict(id="G0",owner="A",anchor="AC",position_m=[-1.5,0],velocity=[.1,0,0],enabled=True)
    r1=dict(id="G1",owner="B",anchor="BC",position_m=[1.5,4],velocity=[.1,0,0],enabled=True)
    def q(cfg,cmd,extra=False):
        return dict(mode="capture",config=copy.deepcopy(cfg),commands=cmd,steps=round(.24/dt),cuts=sorted([round(.08/dt)]+([round(.04/dt)] if extra else [])))
    cfg=o.config([a,b,c],[d0,d1],["A","B","C"],dt)|dict(development=[r0,r1])
    cmd={str(round(.06/dt)):{"A":1},str(round(.08/dt)):{"B":1}}
    m={"dual-active":q(cfg,cmd,True),"dual-neutral":q(cfg,{})}
    x=copy.deepcopy(cfg)
    for r in x["development"]:r["enabled"]=False
    m["fixed-neutral"]=q(x,{})
    x=copy.deepcopy(cfg);x["instances"][1]["reserve_quanta"]=0;x["donors"][1]["stock_quanta"]=0;m["resource-limited"]=q(x,cmd)
    x=copy.deepcopy(cfg);x["instances"].append(o.body("D",o.relay(),[.5,0],-1));x["priority"]=["D","A","B","C"];x["donors"][0]["stock_quanta"]=3;m["heldout-shared"]=q(x,cmd)
    p=b4.matrix(dt)["shared-growth-push"];x=copy.deepcopy(p["config"]);d=x.pop("donor")|dict(id="donor");r=x.pop("development")
    x["donors"]=[d];x["development"]=[r["raw"]|dict(enabled=r["enabled"])]
    m["community-overlap"]=q(x,p["commands"])
    x=copy.deepcopy(load(scale/"local/request.json")["config"]);x["dt"]=dt;x["development"]=[];m["population-overlap"]=q(x,{})
    return m
def restore_q(q,k,cp):return dict(q,mode="restore",cut=k,checkpoint=cp)
def neg_q(q,d):
    k=q["cuts"][-1];return dict(mode="negative",config=q["config"],cut=k,checkpoint=load(d/("cut-"+str(k)+".json")))
def execute(dt,stage,out,scale):
    ck(not (stage/"experiments/B5/dynamic_evaluate.py").exists(),"worker isolation")
    def call(q,p):subprocess.run([sys.executable,str(stage/"experiments/B5/dynamic_worker.py"),str(p)],input=canon(q),cwd=stage,check=True,timeout=300)
    for name,q in matrix(dt,scale).items():
        d=out/name;call(q,d)
        for k in q["cuts"]:call(restore_q(q,k,load(d/("cut-"+str(k)+".json"))),out/(name+"-restore-"+str(k)))
        print("B5_DYNAMIC_CAPTURE="+name,flush=True)
    call(neg_q(matrix(dt,scale)["dual-active"],out/"dual-active"),out/"negative")
def check_case(dt,name,q,out,old4,scale):
    d=out/name;ck(load(d/"request.json")==q,"request")
    cfg=q["config"];period=round(.02/dt);pos={};roles={};edges={};links={};owner={};members={};vel={};states={};signs={};stocks={};raws={};raw_owner={}
    for b in sorted(cfg["instances"],key=lambda b:b["owner"]):
        a=b["owner"];t=b["template"];sg=b["sign"];signs[a]=sg;ns={}
        for n in sorted(t["nodes"],key=lambda n:n["id"]):
            k=a+n["id"];pos[k]=[b["origin_m"][0]+sg*n["p"][0],b["origin_m"][1]+n["p"][1]];owner[k]=a;ns[k]=n["role"]
        roles[a]=ns;members[a]=sorted(ns);vel[a]=.1
        edges[a]=sorted(sorted([a+u,a+w]) for u,w in t["edges"]);links[a]=sorted([a+u,a+w] for u,w in t["links"])
        states[a]=dict(E=b["reserve_quanta"],Q=0,nodes={k:dict(fuel=0,integrity=2 if r in ("port","converter") else 0,precursor=2 if r in ("port","converter") else 0,waste=0) for k,r in ns.items()})
    for r in sorted(cfg["development"],key=lambda r:r["id"]):
        k=r["id"];raws[k]=r;raw_owner[r["owner"]]=k;pos[k]=list(r["position_m"]);owner[k]="environment";members["raw:"+k]=[k];vel["raw:"+k]=.1
    for dd in sorted(cfg["donors"],key=lambda dd:dd["id"]):
        k=dd["id"];pos[k]=list(dd["position_m"]);owner[k]="environment";members[k]=[k];vel[k]=.1;stocks[k]=dict(x=dd["stock_quanta"],d=dd["stock_quanta"],z=0)
    groups=list(members);initial_pos=copy.deepcopy(pos);initial_states=copy.deepcopy(states);initial_stocks=copy.deepcopy(stocks);paid={a:0 for a in states};heat={a:0. for a in states};receipt={a:None for a in states};history=[];actions=[];growthsig=[];reaction_sig=[];action_sig=[];recipe_t=0.;counts={a:[0,0,0] for a in states}
    def topology():return dict(owners=owner,roles=roles,edges=edges,links=links)
    def chem():return dict(states=states,stocks=stocks)
    def ledger():return {a:dict(paid=paid[a],actuator_heat_J=heat[a],external_work_J=0.,external_impulse_Ns=0.) for a in states}
    def recipe():return [dict(key=g,members=[[n,list(pos[n])] for n in members[g]],velocity=[vel[g],0.,0.]) for g in groups]
    expected_recipe=recipe()
    def units(st,ss):return 4*(sum(n["fuel"] for s in st.values() for n in s["nodes"].values())+sum(x["x"] for x in ss.values()))+sum(x["d"] for x in ss.values())+sum(s["E"]+s["Q"] for s in st.values())
    M=len(pos);P0=.1*M;L0=-.1*sum(p[1] for p in pos.values());K0=.005*M;U0=units(states,stocks)
    ys=set(p[1] for p in pos.values());cluster0={}
    for y in ys:
        aa={a:s for a,s in initial_states.items() if pos[a+"P"][1]==y};dd={k:x for k,x in initial_stocks.items() if pos[k][1]==y};mm=sum(p[1]==y for p in pos.values());cluster0[y]=(.1*mm,.005*mm+.025*units(aa,dd))
    maxpos=maxp=maxe=maxpen=0.
    def donor(a):
        p=a+"P";eligible=[k for k in stocks if abs(math.dist(pos[p],pos[k])-.5)<=1e-8 and abs(vel[a]-vel[k])<=1e-8]
        return eligible[0] if len(eligible)==1 else None
    def physical(z,i):
        nonlocal maxpos,maxp,maxpen
        ck(near(z["t"],i*dt,1e-10) and set(z["pos"])==set(pos) and len(z["bodies"])==len(groups),"physical identity/time")
        err=max(math.dist(z["pos"][k],p) for k,p in pos.items());maxpos=max(maxpos,err);ck(err<=1e-8,"position")
        for g,b in zip(groups,z["bodies"]):
            ns=members[g];m=len(ns);C=[sum(pos[n][j] for n in ns)/m for j in (0,1)];I=.025*m+sum(math.dist(pos[n],C)**2 for n in ns)
            ck(near(b["M"],m,1e-12) and near(b["I"],I,1e-12) and vec(b["C"],C,1e-8) and vec(b["V"],[vel[g],0]) and near(b["w"],0) and near(b["angle"],0),"group physical "+g)
            ck(vec(b["P"],[m*vel[g],0]) and near(b["K"],.5*m*vel[g]**2) and near(b["L"],-C[1]*m*vel[g]),"group ledger "+g)
        maxp=max(maxp,math.dist(z["P"],[P0,0]));ck(vec(z["P"],[P0,0]) and near(z["L"],L0,1e-8) and near(z["K"],sum(.5*len(members[g])*vel[g]**2 for g in groups)),"global mechanics")
        pen=max([0.]+[max(0.,.5-math.dist(z["pos"][u],z["pos"][w])) for u,w in itertools.combinations(pos,2)]+[max(0.,-x["dist"]) for x in z["contacts"]])
        maxpen=max(maxpen,pen);ck(pen<=1e-8,"penetration")
        for e in z["contacts"]:
            u,w=e["names"];ck(u in pos and w in pos and abs(math.dist(pos[u],pos[w])-.5)<=1e-8 and abs(e["dist"])<=1e-8,"unexpected contact")
    def public(p):
        ck(set(p)==set(states),"public owners")
        for a,x in p.items():
            ck(set(x)=={"reserve_J","touch","velocity_body_m_s","body_touch"} and x["reserve_J"]==.025*states[a]["E"] and x["touch"]=={a+"P":donor(a) is not None} and vec(x["velocity_body_m_s"],[vel[a]*signs[a],0]) and x["body_touch"] is False,"local observation "+a)
    def same_recipe(actual):
        ck(len(actual)==len(expected_recipe),"recipe length")
        for x,y in zip(actual,expected_recipe):
            ck(x["key"]==y["key"] and vec(x["velocity"],y["velocity"]) and [k for k,_ in x["members"]]==[k for k,_ in y["members"]] and all(vec(p,q,1e-8) for (_,p),(_,q) in zip(x["members"],y["members"])),"recipe identity/geometry")
    def record(r,i):
        ck(r["step"]==i and r["topology"]==topology() and r["history"]==history and near(r["recipe_t"],recipe_t,1e-10) and near(r["loss"],0.),"topology/history")
        ck(r["states"]==states and r["stocks"]==stocks,"chemistry")
        same_recipe(r["recipe"]);physical(r["physical"],i)
    def balances(r):
        nonlocal maxe
        z=r["physical"];ck(units(states,stocks)+sum(paid.values())==U0,"integer energy")
        resid=abs(.025*units(states,stocks)+z["K"]+sum(heat.values())+r["loss"]-(.025*U0+K0));maxe=max(maxe,resid);ck(resid<=1e-9,"global energy")
        for y,(P,E) in cluster0.items():
            aa={a:s for a,s in states.items() if pos[a+"P"][1]==y};dd={k:x for k,x in stocks.items() if pos[k][1]==y};bs=[b for g,b in zip(groups,z["bodies"]) if pos[members[g][0]][1]==y]
            ck(near(sum(b["P"][0] for b in bs),P) and near(.025*units(aa,dd)+sum(b["K"] for b in bs)+sum(heat[a] for a in aa),E),"cluster balance")
    def check_ledger(actual):
        ck(set(actual)==set(states),"ledger owners")
        for a,l in ledger().items():ck(set(actual[a])==set(l) and actual[a]["paid"]==l["paid"] and all(near(actual[a][k],v) for k,v in l.items()),"owner ledger")
    def checkpoint(cp,i,r=None):
        p=cp["payload"];ck(cp["sha256"]==hashlib.sha256(canon(p)).hexdigest() and p["cursor"]==i and p["config"]==cfg and p["wear"] is False and p["schema"]=="bodylab.reference.dynamic_population/1","checkpoint binding")
        rr={k:p[k] for k in ("topology","states","stocks","history","recipe","recipe_t","loss","physical","vector")}|dict(step=i)
        record(rr,i);ck(p["paid"]==paid and all(near(p["heat"][a],heat[a]) for a in states) and p["receipt"]==receipt and len(p["actions"])==len(actions),"checkpoint ledger")
        for a,b in zip(p["actions"],actions):ck({k:a[k] for k in ("step","owner","donor")}=={k:b[k] for k in ("step","owner","donor")} and near(a["work_J"],b["work_J"]),"checkpoint action history")
        if r is not None:ck(rr==r,"checkpoint trace")
    def compare_public(new,old):
        ck(set(new)==set(old),"predecessor public owners")
        for a,x in new.items():
            y=old[a];ck({k:x[k] for k in ("reserve_J","touch","body_touch")}=={k:y[k] for k in ("reserve_J","touch","body_touch")} and vec(x["velocity_body_m_s"],y["velocity_body_m_s"]),"predecessor public")
    def compare_physical(new,old,oldkeys):
        ck(set(new["pos"])==set(old["pos"]) and all(vec(new["pos"][k],old["pos"][k],1e-8) for k in new["pos"]) and vec(new["P"],old["P"]) and near(new["K"],old["K"]) and near(new["L"],old["L"],1e-8),"predecessor physical projection")
        by=dict(zip(oldkeys,old["bodies"]));ck(set(by)==set(groups),"predecessor group identity")
        for g,b in zip(groups,new["bodies"]):
            y=by[g];ck(vec(b["V"],y["V"]) and vec(b["C"],y["C"],1e-8) and vec(b["P"],y["P"]) and near(b["M"],y["M"],1e-12) and near(b["I"],y["I"],1e-12),"predecessor group")
    oldrows=None;oldpop=None
    if name=="community-overlap":oldrows=[json.loads(x) for x in b4.baseline_trace(old4,"shared-growth-push").read_bytes().splitlines()]
    if name=="population-overlap" and dt==.001:oldpop=[json.loads(x) for x in (scale/"local/rounds.jsonl").read_bytes().splitlines()]
    init=load(d/"initial.json");checkpoint(init,0)
    lines=(d/"trace.jsonl").read_bytes().splitlines(keepends=True);ck(len(lines)==q["steps"],"trace length")
    for i,line in enumerate(lines,1):
        row=json.loads(line);r=row["record"];cmd=q["commands"].get(str(i-1),{});receipt={a:None for a in states}
        if cmd:
            a=next(iter(cmd));k=donor(a);raw=raw_owner.get(a);sg=signs[a];E=states[a]["E"]
            reason="raw" if raw is not None and owner[raw]=="environment" else "limit" if paid[a] else "reserve" if E<1 else "contact" if k is None or math.dist([pos[k][0]-pos[a+"P"][0],pos[k][1]-pos[a+"P"][1]],[.5*sg,0])>1e-8 else "shared-contact" if any(donor(b)==k for b in states if b!=a) else "accepted"
            receipt[a]=reason;ac=row["action"];ck(ac["owner"]==a and ac["reason"]==reason,"action admission")
            if reason=="accepted":
                physical(ac["pre"],i-1);work=.005*(1+1/len(members[a]));imp={g:0. for g in groups};imp[a]=-.1*sg;imp[k]=.1*sg
                ck(ac["donor"]==k and near(ac["work_J"],work) and ac["reserve_pre"]==E and ac["reserve_post"]==E-1 and vec(ac["force_N"],[x for g in groups for x in (imp[g]/dt,0.,0.)],1e-8),"action debit/work/force")
                states[a]["E"]-=1;paid[a]+=1;heat[a]+=.025-work;actions.append(dict(step=i,owner=a,donor=k,work_J=work))
                vel[a]+=-.1*sg/len(members[a]);vel[k]+=.1*sg
            else:ck(set(ac)=={"owner","reason"},"rejected action witness")
            action_sig.append([a,reason])
        else:ck(row["action"] is None,"unsolicited action")
        for g in groups:
            for n in members[g]:pos[n][0]+=vel[g]*dt
        if cmd and receipt[a]=="accepted":physical(row["action"]["post"],i);ck(near(row["action"]["post"]["K"]-row["action"]["pre"]["K"],work),"actual mechanical work")
        ph=row["physiology"];growth=row["growth"];ck(row["receipts"]==receipt,"local receipt")
        if i%period==0:
            ck(ph is not None and ph["pre"]==chem() and [e["owner"] for e in ph["events"]]==cfg["priority"],"reaction pre/order");rs=[]
            for a,ev in zip(cfg["priority"],ph["events"]):
                st=states[a];ns=st["nodes"];p=a+"P";k=donor(a);cc=next(n for n,r0 in roles[a].items() if r0=="converter")
                ck(ev["donor"]==k and ev["obs"]==dict(touch={p:k is not None},reserve_J=.025*st["E"]),"resource locality")
                take=k is not None and stocks[k]["x"]>0 and ns[p]["fuel"]==0
                if take:stocks[k]["x"]-=1;stocks[k]["d"]-=1;stocks[k]["z"]+=1;ns[p]["fuel"]=1;st["Q"]+=1
                fuel={n:x["fuel"] for n,x in ns.items()};trans=[];ui=set();uo=set()
                for u,w in links[a]:
                    if fuel[u] and not fuel[w] and u not in uo and w not in ui:trans.append([u,w]);uo.add(u);ui.add(w)
                for u,w in trans:ns[u]["fuel"]-=1;ns[w]["fuel"]+=1
                conv=ns[cc]["fuel"]==1
                if conv:ns[cc]["fuel"]=0;st["E"]+=3;st["Q"]+=1
                basal=st["E"]>0
                if basal:st["E"]-=1;st["Q"]+=1
                ck(ev["intake"]==[[p,take]] and ev["accepted"]==trans and ev["converts"]==[[cc,conv]] and ev["basal"]==basal and ev["repairs"]==[],"scalar physiology")
                ck([x["edge"] for x in ev["geometry"]["links"]]==links[a] and all(near(x["native"],0.,1e-8) and near(x["geometric"],0.,1e-8) for x in ev["geometry"]["links"]),"transport geometry")
                counts[a]=[x+int(y) for x,y in zip(counts[a],(take,conv,basal))];rs.append([a,k,take,trans,conv,basal])
            ck(ph["post"]==chem(),"reaction post")
            expected=[raws[raw_owner[a]] for a in cfg["priority"] if a in raw_owner and owner[raw_owner[a]]=="environment" and raws[raw_owner[a]]["enabled"]]
            ck(len(growth)==len(expected),"growth coverage")
            for ev,raw in zip(growth,expected):
                a,k,n=raw["owner"],raw["id"],raw["anchor"];gap=math.dist(pos[n],pos[k])-.5
                why="relative-speed" if abs(vel[a]-vel["raw:"+k])>1e-8 else "remote" if abs(gap)>1e-8 else "energy" if states[a]["E"]<2 else None
                ck(ev["request"]==dict(enabled=True,owner=a,anchor=n,raw=k) and ev["accepted"]==(why is None) and ev["reason"]==why,"growth gate")
                if why!="relative-speed":
                    record(ev["pre"],i);ck(near(ev["gap"]["native"],gap,1e-8) and near(ev["gap"]["geometric"],gap,1e-8) and ev["unrelated_force"]<=1e-8,"growth geometry")
                growthsig.append([i//period,a,k,why is None,why])
                if why is None:
                    owner[k]=a;roles[a][k]="inert";edges[a]=sorted(edges[a]+[sorted([n,k])]);members[a]=sorted(members[a]+[k]);groups.remove("raw:"+k)
                    states[a]["nodes"][k]=dict(fuel=0,integrity=0,precursor=0,waste=0);states[a]["E"]-=2;states[a]["Q"]+=2
                    history.append(dict(step=i,owner=a,anchor=n,raw=k));recipe_t=i*dt;expected_recipe=recipe()
                    ck(near(ev["loss"],0.),"growth projection energy");record(ev["post"],i)
                elif why!="relative-speed":ck(ev["pre"]==ev["post"],"growth rejection mutation")
            reaction_sig.append([rs,copy.deepcopy(chem())])
        else:ck(ph is None and growth==[],"reaction clock")
        record(r,i);public(row["public"]);check_ledger(row["ledger"]);balances(r)
        if oldrows is not None:
            x=oldrows[i-1];rr=x["record"];ck(rr["states"]==states and rr["stock"]==stocks["donor"] and rr["topology"]==topology() and rr["history"]==history,"B4 chemistry/topology")
            compare_public(row["public"],x["public"]);compare_physical(r["physical"],rr["physical"],[g["key"] for g in rr["recipe"]]);check_ledger(x["ledger"])
            ck((x["action"] is None)==(row["action"] is None) and (x["action"] is None or x["action"]["reason"]==row["action"]["reason"]),"B4 action")
            if ph:
                old=x["physiology"];ck(old["pre"]["states"]==ph["pre"]["states"] and old["pre"]["stock"]==ph["pre"]["stocks"]["donor"] and old["post"]["states"]==ph["post"]["states"] and old["post"]["stock"]==ph["post"]["stocks"]["donor"],"B4 reaction boundary")
                for e,w in zip(ph["events"],old["events"]):ck(all(e[k]==w[k] for k in ("owner","obs","intake","accepted","converts","basal","repairs")),"B4 reaction events")
                ck((x["growth"] is None)==(not growth) and (not growth or all(growth[0][k]==x["growth"][k] for k in ("request","accepted","reason"))),"B4 growth")
        if oldpop is not None and ph:
            x=oldpop[i//period-1];ck(x["states"]==states and x["stocks"]==stocks,"B5 overlap chemistry");compare_public(row["public"],x["public"]);compare_physical(r["physical"],x["physical"],groups)
            for e,w in zip(ph["events"],x["events"]):ck(all(e[k]==w[k] for k in ("owner","donor","obs","intake","accepted","converts","basal","repairs")),"B5 overlap reaction")
        if i in q["cuts"]:checkpoint(load(d/("cut-"+str(i)+".json")),i,r)
    if name=="dual-active":ck(paid=={"A":1,"B":1,"C":0} and [(h["owner"],h["step"]) for h in history]==[("A",period),("B",period)] and counts["C"][0]==0,"dual capability")
    if name=="dual-neutral":ck(len(history)==2 and not any(paid.values()),"neutral control")
    if name=="fixed-neutral":ck(not history and not any(paid.values()),"fixed control")
    if name=="resource-limited":ck([h["owner"] for h in history]==["A"] and paid["A"]==1 and paid["B"]==0 and counts["B"][0]==0,"resource limit")
    if name=="heldout-shared":ck(len(history)==2 and paid["A"]==0 and paid["B"]==1 and ["A","shared-contact"] in action_sig and stocks["D0"]["x"]==0,"heldout")
    final=load(d/"final.json");checkpoint(final,q["steps"],r);result=load(d/"result.json");ck(result["steps"]==q["steps"] and result["loader_steps"]==0 and len(result["affinity"])==1,"native capture count/affinity")
    total=q["steps"]
    for cut in q["cuts"]:
        cp=d/("cut-"+str(cut)+".json");rs=out/(name+"-restore-"+str(cut));ck(load(rs/"request.json")==restore_q(q,cut,load(cp)),"restore request")
        ck((rs/"readback.json").read_bytes()==cp.read_bytes() and (rs/"initial.json").read_bytes()==cp.read_bytes() and (rs/"final.json").read_bytes()==(d/"final.json").read_bytes(),"exact restore")
        ck((rs/"trace.jsonl").read_bytes()==b"".join(lines[cut:]),"exact suffix");rr=load(rs/"result.json");ck(rr["steps"]==q["steps"]-cut and rr["loader_steps"]==0,"restore counts");total+=rr["steps"]
    return dict(steps=total,restores=len(q["cuts"]),terminal=chem(),topology=topology(),growth=growthsig,actions=action_sig,signature=reaction_sig,counts=counts,ledger=ledger(),mass={a:len(members[a]) for a in states},max_position_error=maxpos,max_momentum_error=maxp,max_energy_error=maxe,max_penetration=maxpen)
def verify(dt,out,old4,scale):
    cases={};fail={}
    for name,q in matrix(dt,scale).items():
        try:cases[name]=check_case(dt,name,q,out,old4,scale);print("B5_DYNAMIC_CASE_PASS="+name,flush=True)
        except Exception as e:
            import traceback
            fail[name]=repr(e);print("B5_DYNAMIC_CASE_FAILURE="+name+" "+repr(e),flush=True);traceback.print_exc()
    ck(not fail,"case failures "+repr(fail))
    d=out/"negative";q=neg_q(matrix(dt,scale)["dual-active"],out/"dual-active")
    ck(load(d/"request.json")==q,"negative request");r=load(d/"result.json");vs=load(d/"variants.json")
    names={"duplicate-owner","duplicate-donor","duplicate-raw","namespace","overlap","priority","anchor","multiple-positive","unknown-owner","cursor","config","digest","negative-stock","duplicate-history","vector"}
    ck(set(r["reasons"])==set(vs)==names and all(r["reasons"].values()) and r["steps"]==r["invalid_initial_allocations"]==0,"negative coverage")
    ck(vs["multiple-positive"]=={"A":1,"B":1} and vs["unknown-owner"]=={"unknown":1} and vs["cursor"]["cursor"]==q["cut"]+1 and vs["digest"]["checkpoint"]["sha256"]=="0"*64,"negative identity")
    for k in ("duplicate-owner","duplicate-donor","duplicate-raw","namespace","overlap","priority","anchor"):ck(canon(vs[k])!=canon(q["config"]),"initial negative mutation")
    for k in ("negative-stock","duplicate-history","vector"):ck(canon(vs[k]["checkpoint"])!=canon(q["checkpoint"]),"checkpoint negative mutation")
    steps=sum(v["steps"] for v in cases.values());restores=sum(v["restores"] for v in cases.values());ck(steps==(3000 if dt==.001 else 6000) and restores==8,"planned counts")
    return dict(dt=dt,steps=steps,restores=restores,negatives=15,pass_all=True,cases=cases)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2])
    if mode=="run":execute(dt,*map(Path,sys.argv[3:]))
    else:
        out,old4,scale=map(Path,sys.argv[3:]);v=verify(dt,out,old4,scale)
        if mode=="verify":put(out/"verdict.json",v)
        elif mode=="stored":ck(v==load(out/"verdict.json"),"stored verdict")
        else:raise ValueError("mode")
        print("B5_DYNAMIC_VERDICT="+json.dumps(dict(v,cases={k:{j:x for j,x in r.items() if j!="signature"} for k,r in v["cases"].items()}),sort_keys=True),flush=True)
