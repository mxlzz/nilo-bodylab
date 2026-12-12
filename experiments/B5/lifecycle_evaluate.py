"""B5-E oracle, derived from frozen analytical D and B3 reachability, no runtime imports."""
import copy,hashlib,itertools,json,math,os,statistics,subprocess,sys
from pathlib import Path
import dynamic_evaluate as d
o=d.o;ck=o.ck;load=o.load;put=o.put;canon=o.canon;near=o.near;vec=o.vec
def matrix(dt,scale):
    m={k:dict(q,wear=False) for k,q in d.matrix(dt,scale).items()}
    b=[o.body(a,o.direct(),[-.5,y],1,4) for a,y in (("A",0),("B",4))]+[o.body("C",o.relay(),[-1.5,8],1,0)]
    ds=[o.donor("D"+str(i),[0,4*i],12) for i in range(3)]
    def raw(k,a,anchor,p):return dict(id=k,owner=a,anchor=anchor,position_m=p,velocity=[.1,0,0],enabled=True)
    cfg=o.config(b,ds,["A","B","C"],dt)|dict(development=[raw("G0","A","AC",[-1.5,0]),raw("G1","A","G0",[-2,0]),raw("H0","B","BC",[-1.5,4]),raw("H1","B","H0",[-2,4])])
    def q(x,wear,cmd={},extra=False):return dict(mode="capture",config=copy.deepcopy(x),wear=wear,commands=cmd,steps=round(.4/dt),cuts=sorted([round(.10/dt)]+([round(.03/dt)] if extra else [])))
    m["life-wear"]=q(cfg,True,extra=True);x=copy.deepcopy(cfg)
    for r in x["development"][2:]:r["enabled"]=False
    m["life-fixed"]=q(x,True);m["life-push"]=q(cfg,False,{str(round(.06/dt)):{"A":1},str(round(.08/dt)):{"B":1}})
    x=copy.deepcopy(cfg);x["instances"][1]["reserve_quanta"]=0;x["donors"][1]["stock_quanta"]=0;m["life-deprived"]=q(x,False)
    return m
def scale_q():
    bs=[];ds=[];rs=[];cmd={}
    for i in range(64):
        a=f"O{i:02d}";y=4*i;bs.append(o.body(a,o.direct() if i<16 or i%2==0 else o.relay(),[-.5,y],1,4));ds.append(o.donor(f"D{i:02d}",[0,y],100))
        if i<16:
            k=f"G{i:02d}a";rs.extend([dict(id=k,owner=a,anchor=a+"C",position_m=[-1.5,y],velocity=[.1,0,0],enabled=True),dict(id=f"G{i:02d}b",owner=a,anchor=k,position_m=[-2,y],velocity=[.1,0,0],enabled=True)]);cmd[str(60+i)]={a:1}
    return dict(mode="capture",config=o.config(bs,ds,[b["owner"] for b in bs])|dict(development=rs),wear=False,commands=cmd,steps=1000,cuts=[500],sparse=True)
def restore_q(q,k,cp):return dict(q,mode="restore",cut=k,checkpoint=cp)
def neg_q(q,path,chain=False):
    k=q["cuts"][-1];return dict(mode="chain-negative" if chain else "negative",config=q["config"],wear=q["wear"],cut=k,checkpoint=load(path/("cut-"+str(k)+".json")))
def execute(dt,stage,out,scale,active=False):
    ck(not (stage/"experiments/B5/lifecycle_evaluate.py").exists(),"worker isolation")
    def call(q,p):subprocess.run([sys.executable,str(stage/"experiments/B5/lifecycle_worker.py"),str(p)],input=canon(q),cwd=stage,check=True,timeout=300)
    m={"active-scale":scale_q()} if active else matrix(dt,scale)
    for name,q in m.items():
        dest=out/name;call(q,dest)
        for k in q["cuts"]:call(restore_q(q,k,load(dest/("cut-"+str(k)+".json"))),out/(name+"-restore-"+str(k)))
        print("B5_E_CAPTURE="+name,flush=True)
        if active:
            for j in range(3):call(dict(q,mode="plain"),out/("plain-"+str(j)))
    if not active:
        call(neg_q(m["dual-active"],out/"dual-active"),out/"negative")
        call(neg_q(m["life-wear"],out/"life-wear",True),out/"chain-negative")
def reach(E,nodes,stock,roles,links,wear,remaining_growth):
    # Independent optimistic primitive graph; Q and waste determined by conservation.
    ids=sorted(k for k in roles if roles[k]!="inert");index={k:i for i,k in enumerate(ids)}
    p=next(index[k] for k in ids if roles[k]=="port");c=next(index[k] for k in ids if roles[k]=="converter")
    arcs=[(index[u],index[v]) for u,v in links];w=int(wear)
    start=(E,stock,int(remaining_growth),tuple((nodes[k]["fuel"],nodes[k]["integrity"],nodes[k]["precursor"]) for k in ids))
    def closed(s):
        e,x,g,ns=s;return e==0 and (ns[c][1]==0 or (ns[p][1]==0 and not any(z[0] for z in ns)))
    def successors(s,refill=False):
        e,x,g,ns=s;out=[]
        def modify(i,df=0,di=0,dm=0):
            a=list(ns);f,I,m=a[i];a[i]=(f+df,I+di,m+dm);return tuple(a)
        f,I,m=ns[p]
        if x and not f and I:out.append((e,x-1,g,modify(p,1,-w)))
        for u,v in arcs:
            if ns[u][0] and not ns[v][0]:
                a=list(modify(u,-1));f,I,m=a[v];a[v]=(f+1,I,m);out.append((e,x,g,tuple(a)))
        f,I,m=ns[c]
        if f and I:out.append((e+3,x,g,modify(c,-1,-w)))
        if e:
            out.append((e-1,x,g,ns)) # basal or paid actuation, same useful-energy decrement
            for i in (p,c):
                f,I,m=ns[i]
                if I<2 and m:out.append((e-1,x,g,modify(i,0,1,-1)))
            if e>=2 and g:out.append((e-2,x,g-1,ns))
        if refill:out.append((e,x+1,g,ns))
        return out
    seen={start};todo=[start];positive=False;edges=0
    energy0=4*(stock+sum(z[0] for z in start[3]))+E
    while todo:
        s=todo.pop();e,x,g,ns=s;positive|=e>0
        ck(e>=0 and x>=0 and g in (0,1,2) and all(0<=f<=1 and 0<=I<=2 and m>=0 for f,I,m in ns),"reach state")
        ck(4*(x+sum(z[0] for z in ns))+e<=energy0,"reach energetic upper bound")
        nxt=successors(s);edges+=len(nxt)
        if closed(s):ck(all(closed(v) for v in successors(s,True)),"trap closure including refill")
        for v in nxt:
            if v not in seen:seen.add(v);todo.append(v);ck(len(seen)<=200000,"reach cap")
    ck(not closed(start) or not positive,"closed trap")
    return dict(states=len(seen),edges=edges,positive_reserve=positive,trap=closed(start))
def check_case(dt,name,q,out,oldD,scale):
    d=out/name;ck(load(d/"request.json")==q,"request")
    cfg=q["config"];wear=q["wear"];sparse=q.get("sparse",False);period=round(.02/dt);pos={};roles={};edges={};links={};owner={};members={};vel={};states={};signs={};stocks={};raws={};raw_owner={}
    for b in sorted(cfg["instances"],key=lambda b:b["owner"]):
        a=b["owner"];t=b["template"];sg=b["sign"];signs[a]=sg;ns={}
        for n in sorted(t["nodes"],key=lambda n:n["id"]):
            k=a+n["id"];pos[k]=[b["origin_m"][0]+sg*n["p"][0],b["origin_m"][1]+n["p"][1]];owner[k]=a;ns[k]=n["role"]
        roles[a]=ns;members[a]=sorted(ns);vel[a]=.1
        edges[a]=sorted(sorted([a+u,a+w]) for u,w in t["edges"]);links[a]=sorted([a+u,a+w] for u,w in t["links"])
        states[a]=dict(E=b["reserve_quanta"],Q=0,nodes={k:dict(fuel=0,integrity=2 if r in ("port","converter") else 0,precursor=2 if r in ("port","converter") else 0,waste=0) for k,r in ns.items()})
    for r in sorted(cfg["development"],key=lambda r:r["id"]):
        k=r["id"];raws[k]=r;raw_owner.setdefault(r["owner"],[]).append(k);pos[k]=list(r["position_m"]);owner[k]="environment";members["raw:"+k]=[k];vel["raw:"+k]=.1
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
        p=cp["payload"];ck(cp["sha256"]==hashlib.sha256(canon(p)).hexdigest() and p["cursor"]==i and p["config"]==cfg and p["wear"] is wear and p["schema"]=="bodylab.reference.lifecycle_population/1","checkpoint binding")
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
    oldfile=(oldD/name/"trace.jsonl").open("rb") if (oldD/name/"trace.jsonl").exists() else None
    init=load(d/"initial.json");checkpoint(init,0)
    path=d/"trace.jsonl";samples=[i for i in range(1,q["steps"]+1) if not sparse or i%period==0 or str(i-1) in q["commands"]]
    trap_rounds={a:None for a in states}
    def trap(a):
        st=states[a];ns=st["nodes"];cc=next(k for k,v in roles[a].items() if v=="converter")
        return st["E"]==0 and (ns[cc]["integrity"]==0 or (ns[a+"P"]["integrity"]==0 and not any(n["fuel"] for n in ns.values())))
    with path.open("rb") as trace:
      for i in range(1,q["steps"]+1):
        sampled=not sparse or i%period==0 or str(i-1) in q["commands"]
        row=json.loads(trace.readline()) if sampled else None
        r=row["record"] if sampled else None;cmd=q["commands"].get(str(i-1),{});receipt={a:None for a in states}
        if cmd:
            a=next(iter(cmd));k=donor(a);raw=raw_owner.get(a,[]);sg=signs[a];E=states[a]["E"]
            reason="raw" if any(owner[k0]=="environment" for k0 in raw) else "limit" if paid[a] else "reserve" if E<1 else "contact" if k is None or math.dist([pos[k][0]-pos[a+"P"][0],pos[k][1]-pos[a+"P"][1]],[.5*sg,0])>1e-8 else "shared-contact" if any(donor(b)==k for b in states if b!=a) else "accepted"
            receipt[a]=reason;ac=row["action"];ck(ac["owner"]==a and ac["reason"]==reason,"action admission")
            if reason=="accepted":
                physical(ac["pre"],i-1);work=.005*(1+1/len(members[a]));imp={g:0. for g in groups};imp[a]=-.1*sg;imp[k]=.1*sg
                ck(ac["donor"]==k and near(ac["work_J"],work) and ac["reserve_pre"]==E and ac["reserve_post"]==E-1 and vec(ac["force_N"],[x for g in groups for x in (imp[g]/dt,0.,0.)],1e-8),"action debit/work/force")
                states[a]["E"]-=1;paid[a]+=1;heat[a]+=.025-work;actions.append(dict(step=i,owner=a,donor=k,work_J=work))
                vel[a]+=-.1*sg/len(members[a]);vel[k]+=.1*sg
            else:ck(set(ac)=={"owner","reason"},"rejected action witness")
            action_sig.append([a,reason])
        elif sampled:ck(row["action"] is None,"unsolicited action")
        for g in groups:
            for n in members[g]:pos[n][0]+=vel[g]*dt
        if not sampled:continue
        if cmd and receipt[a]=="accepted":physical(row["action"]["post"],i);ck(near(row["action"]["post"]["K"]-row["action"]["pre"]["K"],work),"actual mechanical work")
        ph=row["physiology"];growth=row["growth"];ck(row["receipts"]==receipt,"local receipt")
        if i%period==0:
            ck(ph is not None and ph["pre"]==chem() and [e["owner"] for e in ph["events"]]==cfg["priority"],"reaction pre/order");rs=[]
            for a,ev in zip(cfg["priority"],ph["events"]):
                st=states[a];ns=st["nodes"];p=a+"P";k=donor(a);cc=next(n for n,r0 in roles[a].items() if r0=="converter")
                ck(ev["donor"]==k and ev["obs"]==dict(touch={p:k is not None},reserve_J=.025*st["E"]),"resource locality")
                take=k is not None and stocks[k]["x"]>0 and ns[p]["fuel"]==0 and ns[p]["integrity"]>0
                if take:
                    stocks[k]["x"]-=1;stocks[k]["d"]-=1;stocks[k]["z"]+=1;ns[p]["fuel"]=1;st["Q"]+=1
                    if wear:ns[p]["integrity"]-=1;ns[p]["waste"]+=1
                fuel={n:x["fuel"] for n,x in ns.items()};trans=[];ui=set();uo=set()
                for u,w in links[a]:
                    if fuel[u] and not fuel[w] and u not in uo and w not in ui:trans.append([u,w]);uo.add(u);ui.add(w)
                for u,w in trans:ns[u]["fuel"]-=1;ns[w]["fuel"]+=1
                conv=ns[cc]["fuel"]==1 and ns[cc]["integrity"]>0
                if conv:
                    ns[cc]["fuel"]=0;st["E"]+=3;st["Q"]+=1
                    if wear:ns[cc]["integrity"]-=1;ns[cc]["waste"]+=1
                basal=st["E"]>0
                if basal:st["E"]-=1;st["Q"]+=1
                repairs=[]
                for n in sorted(ns):
                    if roles[a][n] in ("port","converter") and ns[n]["integrity"]<2:
                        ok=ns[n]["precursor"]>0 and st["E"]>0;repairs.append([n,ok])
                        if ok:ns[n]["precursor"]-=1;ns[n]["integrity"]+=1;st["E"]-=1;st["Q"]+=1
                ck(ev["intake"]==[[p,take]] and ev["accepted"]==trans and ev["converts"]==[[cc,conv]] and ev["basal"]==basal and ev["repairs"]==repairs,"scalar physiology")
                ck([x["edge"] for x in ev["geometry"]["links"]]==links[a] and all(near(x["native"],0.,1e-8) and near(x["geometric"],0.,1e-8) for x in ev["geometry"]["links"]),"transport geometry")
                counts[a]=[x+int(y) for x,y in zip(counts[a],(take,conv,basal))];rs.append([a,k,take,trans,conv,basal,repairs])
            ck(ph["post"]==chem(),"reaction post")
            first=[next((k for k in raw_owner.get(a,[]) if owner[k]=="environment"),None) for a in cfg["priority"]]
            expected=[raws[k] for k in first if k is not None and raws[k]["enabled"]]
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
            for a in states:
                if trap(a) and trap_rounds[a] is None:trap_rounds[a]=i//period
            reaction_sig.append([rs,copy.deepcopy(chem())])
        else:ck(ph is None and growth==[],"reaction clock")
        record(r,i);public(row["public"]);check_ledger(row["ledger"]);balances(r)
        if oldfile:
            old=json.loads(oldfile.readline());ck(canon(old)==canon(row),"exact B5-D per-step projection")
        if i in q["cuts"]:checkpoint(load(d/("cut-"+str(i)+".json")),i,r)
      ck(not trace.readline(),"no extra trace")
    if oldfile:ck(not oldfile.readline(),"predecessor trace complete");oldfile.close()
    if name=="dual-active":ck(paid=={"A":1,"B":1,"C":0} and [(h["owner"],h["step"]) for h in history]==[("A",period),("B",period)] and counts["C"][0]==0,"dual capability")
    if name=="dual-neutral":ck(len(history)==2 and not any(paid.values()),"neutral control")
    if name=="fixed-neutral":ck(not history and not any(paid.values()),"fixed control")
    if name=="resource-limited":ck([h["owner"] for h in history]==["A"] and paid["A"]==1 and paid["B"]==0 and counts["B"][0]==0,"resource limit")
    if name=="heldout-shared":ck(len(history)==2 and paid["A"]==0 and paid["B"]==1 and ["A","shared-contact"] in action_sig and stocks["D0"]["x"]==0,"heldout")
    reachability={}
    if name.startswith("life-"):
        for a in states:
            n=states[a]["nodes"];remain=sum(owner[k]=="environment" and raws[k]["enabled"] for k in raw_owner.get(a,[]))
            reachability[a]=reach(states[a]["E"],n,12,roles[a],links[a],wear,remain)
            ck(reachability[a]["trap"]==trap(a),"reach predicate")
        if name in ("life-wear","life-fixed"):
            ck(trap("A") and trap("B") and not trap("C") and stocks["D0"]["x"]>0 and stocks["D1"]["x"]>0,"conditional trap")
            ck(trap_rounds["A"] is not None and trap_rounds["B"] is not None and trap_rounds["A"]<20 and trap_rounds["B"]<20,"continued physical steps")
            ck([(h["raw"],h["step"]//period) for h in history if h["owner"]=="A"]==[("G0",1),("G1",2)],"A repeated growth")
            if name=="life-wear":ck(len(history)==4,"both chains")
            else:ck(len(history)==2 and trap_rounds["A"]<trap_rounds["B"],"fixed contrast")
        elif name=="life-push":ck(len(history)==4 and paid["A"]==paid["B"]==1 and not any(trap(a) for a in states),"two growths then two pushes")
        else:ck(len(history)==2 and states["B"]["E"]==0 and not trap("B") and reachability["B"]["positive_reserve"] and reachability["C"]["positive_reserve"],"temporary deprivation")
    if sparse:
        ck(len(history)==32 and sum(paid.values())==16,"active scale growth/action endpoint")
        # Direct path processes every round; relay alternates after initial fill.
        for a in states:
            if int(a[1:])>=16:
                relay=any(role=="relay" for role in roles[a].values())
                ck(counts[a]==([26,25,50] if relay else [50,50,50]),"fixed intake/convert/basal endpoint "+a)
                ck(len(members[a])==(3 if relay else 2) and stocks["D"+a[1:]]["x"]==(74 if relay else 50),"fixed mass/stock endpoint "+a)
    final=load(d/"final.json");checkpoint(final,q["steps"],r);result=load(d/"result.json");ck(result["steps"]==q["steps"] and result["loader_steps"]==0 and len(result["affinity"])==1,"native capture count/affinity")
    total=q["steps"]
    for cut in q["cuts"]:
        cp=d/("cut-"+str(cut)+".json");rs=out/(name+"-restore-"+str(cut));ck(load(rs/"request.json")==restore_q(q,cut,load(cp)),"restore request")
        ck((rs/"readback.json").read_bytes()==cp.read_bytes() and (rs/"initial.json").read_bytes()==cp.read_bytes() and (rs/"final.json").read_bytes()==(d/"final.json").read_bytes(),"exact restore")
        with path.open("rb") as whole,(rs/"trace.jsonl").open("rb") as suffix:
            for j in samples:
                line=whole.readline()
                if j>cut:ck(line==suffix.readline(),"exact suffix")
            ck(not suffix.readline(),"suffix length")
        rr=load(rs/"result.json");ck(rr["steps"]==q["steps"]-cut and rr["loader_steps"]==0,"restore counts");total+=rr["steps"]
    return dict(trap_rounds=trap_rounds,reachability=reachability,steps=total,restores=len(q["cuts"]),terminal=chem(),topology=topology(),growth=growthsig,actions=action_sig,signature=reaction_sig,counts=counts,ledger=ledger(),mass={a:len(members[a]) for a in states},max_position_error=maxpos,max_momentum_error=maxp,max_energy_error=maxe,max_penetration=maxpen)
def verify(dt,out,oldD,scale,active=False):
    m={"active-scale":scale_q()} if active else matrix(dt,scale);cases={}
    for name,q in m.items():
        cases[name]=check_case(dt,name,q,out,oldD,scale);print("B5_E_CASE_PASS="+name,flush=True)
    steps=sum(x["steps"] for x in cases.values());restores=sum(x["restores"] for x in cases.values())
    if active:
        q=m["active-scale"];p=out/"active-scale";times=[];builds=[]
        for j in range(3):
            r=out/("plain-"+str(j));z=load(r/"result.json");ck(load(r/"request.json")==dict(q,mode="plain") and z["steps"]==1000 and z["loader_steps"]==0 and len(z["affinity"])==1 and z["rebuilds"]==33,"plain native counts")
            ck((r/"initial.json").read_bytes()==(p/"initial.json").read_bytes() and (r/"final.json").read_bytes()==(p/"final.json").read_bytes() and (r/"trace.jsonl").stat().st_size==0,"plain/sample exact")
            times.append(z["loop_s"]);builds.append(z["build_s"])
        ck(steps==1500 and restores==1,"scale count")
        return dict(correctness_pass=True,performance_pass=statistics.median(times)<=1.,steps=4500,restores=1,plain_s=times,build_s=builds,median_s=statistics.median(times),sampled=load(p/"result.json"),cases=cases)
    for name,case,chain,names in (("negative","dual-active",False,{"duplicate-owner","duplicate-donor","duplicate-raw","namespace","overlap","priority","anchor","multiple-positive","unknown-owner","cursor","config","digest","negative-stock","duplicate-history","vector"}),("chain-negative","life-wear",True,{"second-unknown","second-other-owner","duplicate-raw","noncontiguous","reversed","mixed-flags","over-cap","wear-type","second-first","wear-inventory","premature-action","wear-binding"})):
        r=out/name;ck(load(r/"request.json")==neg_q(m[case],out/case,chain),"negative request");z=load(r/"result.json");ck(set(z["reasons"])==set(load(r/"variants.json"))==names and all(z["reasons"].values()) and z["steps"]==z["invalid_initial_allocations"]==0,"negative coverage")
    ck(steps==(6170 if dt==.001 else 12340) and restores==13,"planned A/B counts")
    return dict(pass_all=True,dt=dt,steps=steps,restores=restores,negatives=27,cases=cases)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2]);active=mode.startswith("scale-")
    if mode in ("run","scale-run"):execute(dt,*map(Path,sys.argv[3:]),active)
    else:
        out,oldD,scale=map(Path,sys.argv[3:]);v=verify(dt,out,oldD,scale,active)
        if mode in ("verify","scale-verify"):put(out/"verdict.json",v)
        elif mode in ("stored","scale-stored"):ck(v==load(out/"verdict.json"),"stored verdict")
        else:raise ValueError("mode")
        print("B5_E_VERDICT="+json.dumps({**v,"cases":{k:{j:x for j,x in r.items() if j not in ("signature","terminal","topology","ledger")} for k,r in v["cases"].items()}},sort_keys=True),flush=True)
