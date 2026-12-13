"""B5-C independent scalar/integer experiment and stored verifier. Standard library only."""
import copy,itertools,json,math,subprocess,sys
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def load(p):return json.loads(p.read_text())
def put(p,x):p.write_bytes(canon(x))
def ck(x,label):
    if not x:raise AssertionError(label)
def near(a,b,tol=1e-9):ck(math.isfinite(a) and abs(a-b)<=tol,(a,b,tol))
def vec(a,b,tol=1e-9):
    ck(len(a)==len(b),"vector length")
    for x,y in zip(a,b):near(x,y,tol)
def body(a,y,s,E,extra=False):
    ns=[dict(id="P",p=[0,0],role="port"),dict(id="C",p=[-.5,0],role="converter")];edges=[["P","C"]]
    if extra:ns.append(dict(id="I",p=[-1,0],role="inert"));edges.append(["C","I"])
    return dict(owner=a,template=dict(schema=1,nodes=ns,edges=edges,links=[["P","C"]]),origin_m=[-.5*s,y],sign=s,velocity=[.1,0,0],reserve_quanta=E)
def donor(d,y,x):return dict(id=d,position_m=[0,y],velocity=[.1,0,0],stock_quanta=x)
def raw(k,a,n,p,enabled=True):return dict(id=k,owner=a,anchor=n,position_m=p,velocity=[.1,0,0],enabled=enabled)
def matrix(dt):
    def step(t):return str(round(t/dt))
    def config(bs,ds,dev):return dict(schema=1,dt=dt,instances=bs,donors=ds,priority=[b["owner"] for b in bs],development=dev)
    def req(c,wear,T,commands,pulses,cuts):return dict(config=c,wear=wear,steps=round(T/dt),commands=commands,pulses=pulses,cuts=[round(t/dt) for t in cuts])
    def schedule(seq):
        cmds={};pulses={}
        for a,d,s,M,ts in seq:
            u=.1*(1+1/M)
            for n,t in enumerate(ts):
                ck(step(t) not in cmds,"schedule overlap");cmds[step(t)]={a:1}
                if n<2:
                    pulses[step(t+.005)]={d:s*(-2*u+2e-9/.005)}
                    pulses[step(t+.010)]={d:s*(u-2e-9/.005)}
        ck(not set(cmds)&set(pulses),"schedule overlap")
        return cmds,pulses
    c=config([body("A",0,1,8),body("B",4,-1,8,True)],[donor("D0",0,12),donor("D1",4,12)],
        [raw("G0","A","AC",[-1.5,0]),raw("G1","A","G0",[-2,0]),raw("H0","B","BI",[2,4]),raw("H1","B","H0",[2.5,4])])
    cmds,pulses=schedule([("A","D0",1,4,[.044,.064,.084]),("B","D1",-1,5,[.046,.066,.086])])
    C=req(c,True,.34,cmds,pulses,[.03,.043,.057,.087,.181]);w=copy.deepcopy(c)
    for r in w["development"][2:]:r["enabled"]=False
    W=req(w,True,.34,{}, {},[.03]);N=req(c,True,.34,cmds,{},[.045])
    S=req(config([body("A",0,1,4),body("B",0,-1,4)],[donor("D",0,1)],[]),False,.08,{"0":{"A":1},step(.002):{"B":1}},{},[.021])
    cmd,pulse=schedule([("A","D",1,2,[0,.024,.044])]);P=req(config([body("A",0,1,4)],[donor("D",0,12)],[]),False,.08,cmd,pulse,[.011])
    m=dict(C=C,W=W,N=N,S=S,P=P)
    for name in ("W","N","S","P"):m[name+"-previous"]=dict(m[name],predecessor="repeatable" if name=="P" else "lifecycle",cuts=[])
    return m
def rows(path,previous=None):
    with (path/"trace.jsonl").open() as f:
        for line in f:
            x=json.loads(line);ck(x["stage"]=="input","input stage")
            if previous=="lifecycle":yield x,None,json.loads(next(f))
            else:
                m=json.loads(next(f));r=json.loads(next(f));ck(m["stage"]=="mechanical" and r["stage"]=="settled","trace phases");yield x,m["witness"],r
def execute(dt,stage,out):
    ck(not (stage/"experiments/B5/composition_evaluate.py").exists(),"isolation")
    def call(q,p):subprocess.run([sys.executable,str(stage/"experiments/B5/composition_worker.py"),str(p)],input=canon(q),cwd=stage,timeout=300,check=True)
    m=matrix(dt)
    for name,q in m.items():
        p=out/name;call(q,p)
        for cut in q["cuts"]:call(dict(q,mode="restore",cut=cut,checkpoint=load(p/("cut-"+str(cut)+".json"))),out/(name+"-restore-"+str(cut)))
        print("B5_C_CAPTURE="+name,flush=True)
    q=m["C"];cut=q["cuts"][-1];call(dict(q,mode="negative",checkpoint=load(out/"C"/("cut-"+str(cut)+".json"))),out/"negative")
class Oracle:
    def __init__(self,q):
        c=q["config"];self.dt=c["dt"];self.wear=q["wear"];self.priority=c["priority"];self.pts={};self.groups={};self.sign={};self.states={};self.stocks={};self.raws=c["development"];self.roles={};self.edges={};self.links={};self.owners={}
        self.action_history=[];self.env_history=[];self.growth_history=[];self.reactions=[];self.receipt_history=[];self.renewals={d["id"]:[] for d in c["donors"]}
        for b in sorted(c["instances"],key=lambda b:b["owner"]):
            a=b["owner"];s=b["sign"];self.sign[a]=s;self.groups[a]=[];nodes={};self.roles[a]={}
            for n in sorted(b["template"]["nodes"],key=lambda n:n["id"]):
                key=a+n["id"];x,y=n["p"];self.pts[key]=[b["origin_m"][0]+s*x,b["origin_m"][1]+y];self.groups[a].append(key);self.owners[key]=a;self.roles[a][key]=n["role"];f=int(n["role"]!="inert");nodes[key]=dict(fuel=0,integrity=2*f,precursor=2*f,waste=0)
            self.states[a]=dict(nodes=nodes,E=b["reserve_quanta"],Q=0)
            self.edges[a]=sorted(sorted([a+x,a+y]) for x,y in b["template"]["edges"]);self.links[a]=[[a+"P",a+"C"]]
        for r in sorted(self.raws,key=lambda r:r["id"]):
            n=r["id"];self.pts[n]=r["position_m"][:];self.groups["raw:"+n]=[n];self.owners[n]="environment"
        for d in sorted(c["donors"],key=lambda d:d["id"]):
            n=d["id"];self.pts[n]=d["position_m"][:];self.groups[n]=[n];self.owners[n]="environment";x=d["stock_quanta"];self.stocks[n]=dict(x=x,d=x,z=0)
        self.v={g:.1 for g in self.groups};self.paid={a:0 for a in self.states};self.heat={a:0. for a in self.states}
        self.env={d:dict(pulses=0,impulse_Ns=0.,work_J=0.) for d in self.stocks}
        self.peak={d:[] for d in self.stocks};self.trap_at={a:None for a in self.states};self.initial_units=self.units();self.mass=len(self.pts);self.L0=-.1*sum(p[1] for p in self.pts.values());self.P0=.1*self.mass;self.K0=.005*self.mass;self.t=0.;self.growth_loss=0.
    def units(self):return sum(4*sum(n["fuel"] for n in st["nodes"].values())+st["E"]+st["Q"] for st in self.states.values())+sum(4*x["x"]+x["d"] for x in self.stocks.values())
    def gap(self,a,d):return math.dist(self.pts[a+"P"],self.pts[d])-.5
    def local(self,a):
        ds=[d for d in self.stocks if abs(self.gap(a,d))<=1e-8 and abs(self.v[a]-self.v[d])<=1e-8]
        return ds[0] if len(ds)==1 else None
    def phys(self,z):
        near(z["t"],self.t,1e-10);ck(set(z["pos"])==set(self.pts) and len(z["bodies"])==len(self.groups),"native shape")
        for n,p in self.pts.items():vec(z["pos"][n],p,1e-8)
        P=L=K=0.
        for (g,ns),b in zip(self.groups.items(),z["bodies"]):
            M=len(ns);C=[sum(self.pts[n][j] for n in ns)/M for j in (0,1)]
            I=sum(.025+math.dist(self.pts[n],C)**2 for n in ns);p=M*self.v[g];l=-C[1]*p;k=.5*M*self.v[g]**2
            near(b["M"],M,1e-12);near(b["I"],I,1e-12);vec(b["C"],C,1e-8);vec(b["V"],[self.v[g],0]);near(b["w"],0);near(b["angle"],0);vec(b["P"],[p,0]);near(b["L"],l,1e-8);near(b["K"],k);P+=p;L+=l;K+=k
        vec(z["P"],[P,0]);near(z["L"],L,1e-8);near(z["K"],K)
        group={n:g for g,ns in self.groups.items() for n in ns}
        for c in z["contacts"]:
            a,b=c["names"];ck(a in group and b in group and group[a]!=group[b] and c["dist"]>=-1e-12,"native contact")
        for a,b in itertools.combinations(self.groups,2):
            ck(all(math.dist(self.pts[n],self.pts[m])>=.5-1e-12 and math.dist(z["pos"][n],z["pos"][m])>=.5-1e-12 for n in self.groups[a] for m in self.groups[b]),"geometric penetration")
    def contact(self,c):
        ck(c["local"]=={a:self.local(a) for a in self.states},"local eligibility")
        ck(set(c["pairs"])==set(self.states) and all(set(ds)==set(self.stocks) for ds in c["pairs"].values()),"contact pair coverage")
        ck(all(type(k)==int for k in c["active_addresses"]),"contact witness addresses")
        ck(max(map(abs,c["constraint"]),default=0)<=1e-8,"constraint")
        for a,ds in c["pairs"].items():
            for d,w in ds.items():
                g=self.gap(a,d);near(w["gap"]["geometric"],g,1e-8);near(w["gap"]["native"],min(g,2.),1e-8);near(w["relative_speed"],abs(self.v[a]-self.v[d]))
    def state(self,r):
        self.phys(r["physical"]);ck(r["states"]==self.states and r["stocks"]==self.stocks,"physiology inventory")
        ck(r["topology"]==dict(owners=self.owners,roles=self.roles,edges=self.edges,links=self.links),"topology")
        ck(r["history"]==self.growth_history,"growth history");near(r["loss"],self.growth_loss)
        ck([(g["key"],[n for n,_ in g["members"]]) for g in r["recipe"]]==list(self.groups.items()),"recipe identity")
    def balance(self,z):
        impulse=sum(x["impulse_Ns"] for x in self.env.values());work=sum(x["work_J"] for x in self.env.values())
        torque=-sum(self.pts[d][1]*x["impulse_Ns"] for d,x in self.env.items())
        vec(z["P"],[self.P0+impulse,0]);near(z["L"],self.L0+torque,1e-8)
        ck(self.units()+sum(self.paid.values())==self.initial_units,"material units")
        near(.025*self.units()+z["K"]+sum(self.heat.values())+self.growth_loss-work,.025*self.initial_units+self.K0)
    def advance(self,j,inp,w,r,q):
        cmd=q["commands"].get(str(j));pulse=q["pulses"].get(str(j),{})
        ck(inp==dict(stage="input",cursor=j,commands=cmd,environment=pulse),"frozen inputs")
        self.phys(w["pre"]);self.contact(w["contact_pre"])
        a=next((a for a,c in (cmd or {}).items() if c==1),None);reason=None
        dv={g:0. for g in self.groups};J={g:0. for g in self.groups};old=self.v.copy()
        if pulse:
            d,x=next(iter(pulse.items()));J[d]=x
        if a is not None:
            d=self.local(a);s=self.sign[a]
            if any(x["id"] not in self.groups[a] for x in self.raws if x["owner"]==a):reason="raw"
            elif self.states[a]["E"]<1:reason="reserve"
            elif d is None or abs(self.pts[d][0]-self.pts[a+"P"][0]-.5*s)>1e-8:reason="contact"
            elif any(self.local(b)==d for b in self.states if b!=a):reason="shared-contact"
            else:
                reason="accepted";J[a]=-.1*s;J[d]=.1*s;self.states[a]["E"]-=1;self.paid[a]+=1
        for g,ns in self.groups.items():
            self.v[g]+=J[g]/len(ns)
            for n in ns:self.pts[n][0]+=self.dt*self.v[g]
        self.t=(j+1)*self.dt;work=sum(J[g]*(old[g]+self.v[g])/2 for g in self.groups)
        force=[v for g in self.groups for v in (J[g]/self.dt,0.,0.)];vec(w["force_N"],force);near(w["work_J"],work);near(w["post"]["K"]-w["pre"]["K"],work);ck(max(map(abs,w["step_constraint_N"]),default=0)<=1e-8,"native transient constraint")
        self.phys(w["post"]);self.contact(w["contact_post"])
        if pulse:
            d,x=next(iter(pulse.items()));e=self.env[d];e["pulses"]+=1;e["impulse_Ns"]+=x;e["work_J"]+=work
            self.env_history.append(dict(step=j+1,donor=d,impulse_Ns=x,work_J=work))
            if e["pulses"]%2==1:
                a_near=min(self.states,key=lambda a:abs(self.gap(a,d)))
                peak=w["contact_pre"]["pairs"][a_near][d]["gap"]["geometric"];ck(peak>=.0006-1e-12,"outward gap");self.peak[d].append(peak)
            matching=[a for a in self.states if self.local(a)==d]
            if matching:
                a_local=matching[0];g=self.gap(a_local,d);actual=w["contact_post"]["pairs"][a_local][d]["gap"];ck(-1e-12<=g<=1e-8 and -1e-12<=actual["geometric"]<=1e-8 and -1e-12<=actual["native"]<=1e-8,"renewed contact");near(actual["geometric"],g,1e-12);near(actual["native"],g,1e-12);self.renewals[d].append(actual["geometric"])
        receipt={b:reason if b==a else None for b in self.states}
        ck(r["receipts"]==receipt,"receipt")
        if a is not None:
            self.receipt_history.append([a,reason])
            event=r["action"];ck(event["owner"]==a and event["reason"]==reason,"action event")
            if reason=="accepted":
                self.heat[a]+=.025-work;self.action_history.append(dict(step=j+1,owner=a,donor=d,work_J=work))
                ck(event["donor"]==d and event["reserve_post"]==self.states[a]["E"] and event["reserve_pre"]==self.states[a]["E"]+1,"action debit");near(event["work_J"],work);ck(event["pre"]==w["pre"] and event["post"]==w["post"],"action witness")
        else:ck(r["action"] is None,"unexpected action")
        if (j+1)%round(.02/self.dt)==0:
            ph=r["physiology"];ck(ph["pre"]==dict(states=self.states,stocks=self.stocks),"reaction pre")
            signature=[]
            for a,ev in zip(self.priority,ph["events"]):
                d=self.local(a);st=self.states[a];p=st["nodes"][a+"P"];c=st["nodes"][a+"C"]
                ck(ev["owner"]==a and ev["donor"]==d and ev["obs"]==dict(touch={a+"P":d is not None},reserve_J=.025*st["E"]),"local reaction")
                take=bool(d is not None and self.stocks[d]["x"] and p["integrity"] and not p["fuel"])
                if take:
                    x=self.stocks[d];x["x"]-=1;x["d"]-=1;x["z"]+=1;p["fuel"]=1;st["Q"]+=1
                    if self.wear:p["integrity"]-=1;p["waste"]+=1
                transfer=bool(p["fuel"] and not c["fuel"])
                if transfer:p["fuel"]=0;c["fuel"]=1
                convert=bool(c["fuel"] and c["integrity"])
                if convert:
                    c["fuel"]=0;st["E"]+=3;st["Q"]+=1
                    if self.wear:c["integrity"]-=1;c["waste"]+=1
                basal=st["E"]>0
                if basal:st["E"]-=1;st["Q"]+=1
                repairs=[]
                for n in sorted(st["nodes"]):
                    x=st["nodes"][n]
                    if self.roles[a][n] not in ("port","converter") or x["integrity"]>=2:continue
                    ok=bool(x["precursor"] and st["E"]);repairs.append([n,ok])
                    if ok:x["precursor"]-=1;x["integrity"]+=1;st["E"]-=1;st["Q"]+=1
                ck(ev["intake"]==[[a+"P",take]] and ev["accepted"]==([[a+"P",a+"C"]] if transfer else []) and ev["converts"]==[[a+"C",convert]] and ev["basal"]==basal and ev["repairs"]==repairs,"reaction events")
                signature.append([a,take,transfer,convert,basal,repairs])
            ck(len(ph["events"])==len(self.priority) and ph["post"]==dict(states=self.states,stocks=self.stocks),"reaction post")
            self.reactions.append(signature);gs=iter(r["growth"])
            for a in self.priority:
                raw=next((x for x in self.raws if x["owner"]==a and x["id"] not in self.groups[a]),None)
                if raw is None or not raw["enabled"]:continue
                n=raw["id"];g="raw:"+n;anchor=raw["anchor"];ev=next(gs)
                ck(ev["request"]==dict(enabled=True,owner=a,anchor=anchor,raw=n),"growth request")
                self.state(ev["pre"]);ok=anchor in self.groups[a] and self.states[a]["E"]>=2 and abs(math.dist(self.pts[anchor],self.pts[n])-.5)<=1e-12 and abs(self.v[a]-self.v[g])<=1e-8
                ck(ev["accepted"]==ok,"growth acceptance")
                if ok:
                    self.states[a]["E"]-=2;self.states[a]["Q"]+=2;self.states[a]["nodes"][n]=dict(fuel=0,integrity=0,precursor=0,waste=0)
                    self.v[a]=(len(self.groups[a])*self.v[a]+self.v[g])/(len(self.groups[a])+1)
                    self.groups[a]=sorted(self.groups[a]+self.groups.pop(g));self.v.pop(g);self.owners[n]=a;self.roles[a][n]="inert";self.edges[a]=sorted(self.edges[a]+[sorted([anchor,n])])
                    self.growth_history.append(dict(step=j+1,owner=a,anchor=anchor,raw=n));near(ev["loss"],0);self.growth_loss+=ev["loss"]
                self.state(ev["post"])
            ck(next(gs,None) is None,"extra growth event")
        else:ck(r["physiology"] is None and r["growth"]==[],"unexpected physiology")
        self.state(r["record"]);self.balance(r["record"]["physical"])
        for a,st in self.states.items():
            p=st["nodes"][a+"P"];c=st["nodes"][a+"C"]
            trap=st["E"]==0 and (c["integrity"]==0 or (p["integrity"]==0 and not any(n["fuel"] for n in st["nodes"].values())))
            if trap and self.trap_at[a] is None:self.trap_at[a]=round(self.t,9)
            if self.trap_at[a] is not None:ck(trap,"conditional closure regression")
        if q["wear"] and abs(self.t-.04)<1e-10:
            for a,st in self.states.items():
                if any(x["owner"]==a and x["enabled"] for x in self.raws):ck(st["E"]==4 and st["Q"]==14,"post-growth chemistry")
        for a,st in self.states.items():
            pub=r["public"][a];ck(set(pub)=={"reserve_J","touch","velocity_body_m_s","body_touch"} and pub["touch"]=={a+"P":self.local(a) is not None} and pub["body_touch"] is False,"public observation")
            near(pub["reserve_J"],.025*st["E"]);vec(pub["velocity_body_m_s"],[self.sign[a]*self.v[a],0])
            led=r["ledger"][a];ck(led["paid"]==self.paid[a],"paid count");near(led["actuator_heat_J"],self.heat[a])
        for d,e in self.env.items():
            a=r["environment_ledger"][d];ck(a["pulses"]==e["pulses"],"pulse count");near(a["impulse_Ns"],e["impulse_Ns"]);near(a["work_J"],e["work_J"])
        for actual,expected in ((r["actions"],self.action_history),(r["environment"],self.env_history)):
            ck(len(actual)==len(expected),"history count")
            for x,y in zip(actual,expected):
                near(x["work_J"],y["work_J"]);ck({k:v for k,v in x.items() if k!="work_J"}=={k:v for k,v in y.items() if k!="work_J"},"history identity")
        ck(not any(r["boundary_force_N"]) and not any(y for x in r["boundary_cartesian_N"] for y in x),"settled force")
    def summary(self):
        return dict(paid=self.paid,states=self.states,stocks=self.stocks,growth=self.growth_history,receipts=self.receipt_history,reactions=self.reactions,renewals=self.renewals,positions=self.pts,velocity=self.v,heat=self.heat,environment=self.env,peak_gaps=self.peak,trap_at=self.trap_at)
def evaluate(dt,out):
    m=matrix(dt);summary={};steps=0
    for name,q in m.items():
        if q.get("predecessor"):continue
        path=out/name;o=Oracle(q);count=0
        for j,(inp,w,r) in enumerate(rows(path)):
            try:o.advance(j,inp,w,r,q)
            except Exception as e:raise AssertionError((name,j,str(e))) from e
            count+=1
        ck(count==q["steps"]==load(path/"counts.json")["steps"],"case steps");steps+=count
        expected={
            "C":({"A":3,"B":3},{"A":(0,25),"B":(0,25)},{"D0":8,"D1":8},4,0),
            "W":({"A":0,"B":0},{"A":(0,28),"B":(0,28)},{"D0":8,"D1":8},2,0),
            "N":({"A":1,"B":1},{"A":(0,17),"B":(0,17)},{"D0":10,"D1":10},4,2),
            "S":({"A":0,"B":0},{"A":(3,6),"B":(0,4)},{"D":0},0,2),
            "P":({"A":3},{"A":(3,8)},{"D":10},0,2)}[name]
        paid,chem,stocks,grow,integrity=expected
        ck(o.paid==paid and {a:(st["E"],st["Q"]) for a,st in o.states.items()}==chem and {d:s["x"] for d,s in o.stocks.items()}==stocks and len(o.growth_history)==grow,"terminal outcomes")
        ck(all(st["nodes"][a+n]["integrity"]==integrity for a,st in o.states.items() for n in ("P","C")),"terminal integrity")
        if name=="C":ck(o.trap_at=={"A":.18,"B":.18},"combined closure time")
        elif name=="W":ck(o.trap_at=={"A":.24,"B":.32},"wear control closure time")
        else:ck(all(t is None for t in o.trap_at.values()),"false closure")
        if name in ("C","P"):
            for d,gs in o.renewals.items():
                ck(len(gs)==2,"return count")
                for i,g in enumerate(gs):near(g,2e-9*(i+1),1e-12)
        if name in ("W","N","S","P"):
            prev=out/(name+"-previous");old=m[name+"-previous"];n=0
            for x,y in itertools.zip_longest(rows(path),rows(prev,old["predecessor"])):
                ck(x is not None and y is not None,"predecessor length");a=x[2];b=y[2];ck(a["record"]==b["record"] and a["public"]==b["public"],("predecessor projection",name,n))
                if name=="P":
                    ck(a["receipts"]==b["receipts"] and a["physiology"]==b["physiology"],"repeatable projection")
                    z=b["ledger"]["A"];near(a["ledger"]["A"]["actuator_heat_J"],z["actuator_heat_J"]);near(a["environment_ledger"]["D"]["work_J"],z["external_work_J"]);near(a["environment_ledger"]["D"]["impulse_Ns"],z["external_impulse_Ns"])
                else:
                    ck(a["physiology"]==b["physiology"] and a["growth"]==b["growth"] and a["ledger"]==b["ledger"],"lifecycle projection")
                    if name=="N":ck({k:("limit" if v=="contact" else v) for k,v in a["receipts"].items()}==b["receipts"],"denial projection")
                    else:ck(a["receipts"]==b["receipts"] and a["action"]==b["action"],"receipt projection")
                n+=1
            ck(n==q["steps"]==load(prev/"counts.json")["steps"],"predecessor steps");steps+=n
        for cut in q["cuts"]:
            rp=out/(name+"-restore-"+str(cut));n=0
            for x,y in itertools.zip_longest(itertools.islice(rows(path),cut,None),rows(rp)):
                ck(x==y and x is not None,"exact restore suffix");n+=1
            ck(n==q["steps"]-cut==load(rp/"counts.json")["steps"],"restore steps")
            ck(load(rp/"initial.json")==load(path/("cut-"+str(cut)+".json")) and load(rp/"final.json")==load(path/"final.json"),"exact checkpoint restore");steps+=n
        summary[name]=o.summary();print("B5_C_CASE_PASS="+name,flush=True)
    neg=load(out/"negative/negatives.json");ck(neg["steps"]==0 and len(neg["reasons"])==35,"negative count")
    ck(steps==round(4055*.001/dt),"total native steps")
    v=dict(pass_all=True,steps=steps,negative_count=len(neg["reasons"]),restores=9,cases=summary);put(out/"verdict.json",v)
    print("B5_C_VERDICT="+canon(dict(pass_all=True,steps=steps,negative_count=len(neg["reasons"]),restores=9,paid={n:q["paid"] for n,q in summary.items()})).decode(),flush=True)
if __name__=="__main__":
    mode=sys.argv[1];dt=float(sys.argv[2]);out=Path(sys.argv[3])
    if mode=="capture":execute(dt,Path(sys.argv[4]),out)
    elif mode=="stored":evaluate(dt,out)
    else:raise ValueError(mode)
