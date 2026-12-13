"""Independent acquisition oracle using existing graph/material reference, no runtime imports."""
import copy,itertools,json,math,subprocess,sys
from pathlib import Path
from general_evaluate import GraphOracle,reach
from composition_evaluate import canon,load,put,ck,near,vec,rows
from composition_product_evaluate import compare
def matrix(dt):
    m={}
    for n in "AHENZFRMW":
        h=n=="H";a="Vale" if h else "Lumen";d="East" if h else "Resource";sgn=-1 if h else 1
        ns=[dict(id="P",p=[0,0],role="port"),dict(id="J" if h else "F",p=[-.5,0],role="relay" if h else "converter")]
        if h:ns.append(dict(id="F",p=[-1,0],role="converter"))
        links=[[u["id"],v["id"]] for u,v in zip(ns,ns[1:])]
        t=dict(schema=1,nodes=ns,edges=copy.deepcopy(links),links=links)
        c=dict(schema=1,dt=dt,instances=[dict(owner=a,template=t,origin_m=[0,0],sign=sgn,velocity=[.1,0,0],reserve_quanta=0 if n=="R" else 8)],donors=[dict(id=d,position_m=[sgn*(1.5 if n=="F" else .5),0],velocity=[.1,0,0],stock_quanta=0 if n=="E" else 12)],priority=[a],development=[])
        commands={};alpha=1+1/len(ns)
        def req(t,j):commands[str(round(t/dt))]={a:j}
        for k in range(4):
            if n in "AHE" or (n in "MW" and k==0):
                req(k*.08+.024,.1);req(k*.08+.034,-.2+2e-9/(alpha*.01));req(k*.08+.044,.1-2e-9/(alpha*.01))
            if n=="N":req(k*.08+.024,.1)
        if n=="A":req(.029,.2)
        if n=="F":req(0,.1);req(.024,.1)
        if n=="R":req(0,.1)
        cuts={"A":(.029,.039,.045,.32),"H":(.045,.24),"W":(.045,.26),"E":(.045,)}.get(n,())
        m[n]=dict(config=c,wear=n=="W",steps=round(.4/dt),commands=commands,pulses={},cuts=[round(t/dt) for t in cuts],profile="acquisition")
    for n in "NZ":
        m[n+"-prior"]=dict(m[n],profile="general",commands={k:{a:1 for a in v} for k,v in m[n]["commands"].items()})
    return m

class AcquisitionOracle(GraphOracle):
    def advance(self,j,inp,w,r,q):
        cmd=q["commands"].get(str(j));pulse=q["pulses"].get(str(j),{})
        ck(inp==dict(stage="input",cursor=j,commands=cmd,environment=pulse),"frozen inputs")
        self.phys(w["pre"]);self.contact(w["contact_pre"])
        a=next((a for a,c in (cmd or {}).items() if c!=0),None);reason=None
        J={g:0. for g in self.groups};old=self.v.copy();imp=0.
        if a is not None:
            d=next(iter(self.stocks));s=self.sign[a];imp=cmd[a];gap=s*(self.pts[d][0]-self.pts[a+"P"][0])-.5
            if self.states[a]["E"]<1:reason="reserve"
            elif not -1e-12<=gap<=.002:reason="range"
            elif max(map(abs,w["contact_pre"]["constraint"]),default=0)>1e-8:reason="constraint"
            elif imp*s*(old[d]-old[a])+imp*imp/2*(1+1/len(self.groups[a]))>.025:reason="work"
            else:
                reason="accepted";J[a]=-imp*s;J[d]=imp*s;self.states[a]["E"]-=1;self.paid[a]+=1
        f=w["step_constraint_N"];ck(len(f)==3*len(self.groups) and all(abs(x)<=1e-9 for i,x in enumerate(f) if i%3),"constraint axis");near(sum(f[::3]),0,1e-8)
        cf=dict(zip(self.groups,f[::3]))
        ck(max(map(abs,w["contact_pre"]["constraint"]+f+w["contact_post"]["constraint"]),default=0)<=1e-8,"unexpected constraint")
        for g,ns in self.groups.items():
            self.v[g]+=J[g]/len(ns)
            for n in ns:self.pts[n][0]+=self.dt*self.v[g]
        self.t=(j+1)*self.dt;work=sum(J[g]*(old[g]+self.v[g])/2 for g in self.groups)
        force=[v for g in self.groups for v in (J[g]/self.dt,0.,0.)];vec(w["force_N"],force);near(w["work_J"],work);exchange=work-(w["post"]["K"]-w["pre"]["K"]);near(exchange,-sum(cf[g]*self.dt*(old[g]+self.v[g])/2 for g in self.groups),1e-8);self.exchange+=exchange;near(r["collision_exchange_J"],self.exchange,1e-8)
        self.end_force=max(map(abs,w["contact_post"]["constraint"]),default=0.)
        self.max_pen=max(self.max_pen,max((.5-math.dist(self.pts[n],self.pts[m]) for x,y in itertools.combinations(self.states,2) for n in self.groups[x] for m in self.groups[y]),default=0.))
        self.phys(w["post"]);self.contact(w["contact_post"])
        ck(not pulse,"no external impulse")
        for owner in self.states:
            donor=next(iter(self.stocks));actual=w["contact_post"]["pairs"][owner][donor]["gap"]
            ck(min(actual.values())>=-1e-12,"no penetration")
            if reason=="accepted" and imp<0:
                ck(w["contact_pre"]["pairs"][owner][donor]["gap"]["geometric"]>=.001,"positive separation")
            if reason=="accepted" and 0<imp<.1:
                ck(self.local(owner)==donor and max(actual.values())<=1e-8,"renewal")
                self.renewals[donor].append(actual["geometric"])
        receipt={b:reason if b==a else None for b in self.states}
        ck(r["receipts"]==receipt,"receipt")
        if a is not None:
            self.receipt_history.append([a,reason])
            event=r["action"];ck(event["owner"]==a and event["reason"]==reason,"action event")
            if reason=="accepted":
                self.heat[a]+=.025-work;self.action_history.append(dict(step=j+1,owner=a,donor=d,impulse_Ns=imp,work_J=work))
                ck(event["donor"]==d and event["impulse_Ns"]==imp and event["reserve_post"]==self.states[a]["E"] and event["reserve_pre"]==self.states[a]["E"]+1,"action debit");near(event["work_J"],work);ck(event["pre"]==w["pre"] and event["post"]==w["post"],"action witness")
        else:ck(r["action"] is None,"unexpected action")
        if (j+1)%round(.02/self.dt)==0:
            ph=r["physiology"];ck(ph["pre"]==dict(states=self.states,stocks=self.stocks),"reaction pre")
            signature=[]
            for a,ev in zip(self.priority,ph["events"]):
                d=self.local(a);st=self.states[a];p=st["nodes"][a+"P"];cid=next(n for n,r in self.roles[a].items() if r=="converter");c=st["nodes"][cid]
                ck(ev["owner"]==a and ev["donor"]==d and ev["obs"]==dict(touch={a+"P":d is not None},reserve_J=.025*st["E"]),"local reaction")
                take=bool(d is not None and self.stocks[d]["x"] and p["integrity"] and not p["fuel"])
                if take:
                    x=self.stocks[d];x["x"]-=1;x["d"]-=1;x["z"]+=1;p["fuel"]=1;st["Q"]+=1
                    if self.wear:p["integrity"]-=1;p["waste"]+=1
                nodes=st["nodes"];fuel={n:x["fuel"] for n,x in nodes.items()}
                transfer=[[u,v] for u,v in self.links[a] if fuel[u] and not fuel[v]]
                for u,v in transfer:nodes[u]["fuel"]-=1;nodes[v]["fuel"]+=1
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
                ck(ev["intake"]==[[a+"P",take]] and ev["accepted"]==transfer and ev["converts"]==[[cid,convert]] and ev["basal"]==basal and ev["repairs"]==repairs,"reaction events")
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
        near(.025*self.units()+r["record"]["physical"]["K"]+sum(self.heat.values()),.025*self.initial_units+self.K0,1e-9)
        for a,st in self.states.items():
            p=st["nodes"][a+"P"];cid=next(n for n,r in self.roles[a].items() if r=="converter");c=st["nodes"][cid]
            trap=st["E"]==0 and (c["integrity"]==0 or (p["integrity"]==0 and not any(n["fuel"] for n in st["nodes"].values())))
            if trap and self.trap_at[a] is None:self.trap_at[a]=round(self.t,9)
            if self.trap_at[a] is not None:ck(trap,"conditional closure regression")
        for a,st in self.states.items():
            pub=r["public"][a];ck(set(pub)=={"reserve_J","touch","velocity_body_m_s","body_touch","capture"} and pub["touch"]=={a+"P":self.local(a) is not None} and pub["body_touch"]==any(self.owners[u]!=self.owners[v] and a in (self.owners[u],self.owners[v]) and self.owners[u] in self.states and self.owners[v] in self.states for e in r["record"]["physical"]["contacts"] for u,v in [e["names"]]),"public observation")
            d=next(iter(self.stocks));gap=self.sign[a]*(self.pts[d][0]-self.pts[a+"P"][0])-.5
            ck(pub["capture"]==(-1e-12<=gap<=.002),"local capture")
            self.seen_touch=self.seen_touch or pub["body_touch"]
            near(pub["reserve_J"],.025*st["E"]);vec(pub["velocity_body_m_s"],[self.sign[a]*self.v[a],0])
            led=r["ledger"][a];ck(led["paid"]==self.paid[a],"paid count");near(led["actuator_heat_J"],self.heat[a])
        for d,e in self.env.items():
            a=r["environment_ledger"][d];ck(a["pulses"]==e["pulses"],"pulse count");near(a["impulse_Ns"],e["impulse_Ns"]);near(a["work_J"],e["work_J"])
        for actual,expected in ((r["actions"],self.action_history),(r["environment"],self.env_history)):
            ck(len(actual)==len(expected),"history count")
            for x,y in zip(actual,expected):
                near(x["work_J"],y["work_J"]);ck({k:v for k,v in x.items() if k!="work_J"}=={k:v for k,v in y.items() if k!="work_J"},"history identity")
        ck(not any(r["boundary_force_N"]) and not any(y for x in r["boundary_cartesian_N"] for y in x),"settled force")

def capture(dt,out,stage):
    def call(q,p):subprocess.run([sys.executable,"-B",str(stage/"experiments/B5/acquisition_worker.py"),str(p)],input=canon(q),cwd=stage,timeout=300,check=True)
    for n,q in matrix(dt).items():
        p=out/n;call(q,p)
        for k in q["cuts"]:call(dict(q,mode="restore",cut=k,checkpoint=load(p/f"cut-{k}.json")),out/f"{n}-restore-{k}")
        print("B5_A_CAPTURE="+n,flush=True)
    negative(dt,out,stage)
def negative(dt,out,stage):
    q=dict(matrix(dt)["A"],mode="negative",checkpoint=load(out/"A"/f"cut-{round(.045/dt)}.json"))
    subprocess.run([sys.executable,"-B",str(stage/"experiments/B5/acquisition_worker.py"),str(out/"negative")],input=canon(q),cwd=stage,timeout=300,check=True)

EXPECTED={"A":[12,0,44,12,12,12,20,0],"H":[6,1,41,12,11,10,20,0],"E":[0,0,5,3,0,0,5,0],"N":[0,11,12,1,1,1,10,0],"Z":[24,0,44,0,12,12,20,0],"F":[0,12,8,0,0,0,8,0],"R":[16,0,44,0,12,12,20,0],"M":[21,0,44,3,12,12,20,0],"W":[0,8,25,3,4,4,13,4]}
def evaluate(dt,out):
    results={};steps=0;restores=0
    for n,q in matrix(dt).items():
        p=out/n;ck(load(p/"request.json")==q,"frozen request")
        o=GraphOracle(q) if n.endswith("-prior") else AcquisitionOracle(q)
        num=0;receipt_times=[];intake_times=[];zero_at=None;wear_at=None
        for j,(inp,w,r) in enumerate(rows(p)):
            o.advance(j,inp,w,r,q);num+=1
            a=next(iter(o.states));st=o.states[a]
            if r["action"] is not None:receipt_times.append([round(j*dt,9),r["action"]["reason"]])
            if r["physiology"] is not None and r["physiology"]["events"][0]["intake"][0][1]:intake_times.append(round((j+1)*dt,9))
            if zero_at is None and st["E"]==0:zero_at=round((j+1)*dt,9)
            if wear_at is None and all(x["integrity"]==x["precursor"]==0 for x in st["nodes"].values()):wear_at=round((j+1)*dt,9)
        ck(num==q["steps"]==load(p/"counts.json")["steps"],"steps");steps+=num
        for k in q["cuts"]:
            rp=out/f"{n}-restore-{k}";num=0
            for x,y in itertools.zip_longest(itertools.islice(rows(p),k,None),rows(rp)):
                ck(x is not None and x==y,"restore trace");num+=1
            ck(num==q["steps"]-k==load(rp/"counts.json")["steps"],"restore count")
            ck((rp/"initial.json").read_bytes()==(p/f"cut-{k}.json").read_bytes() and (rp/"final.json").read_bytes()==(p/"final.json").read_bytes(),"exact restart")
            steps+=num;restores+=1
        a=next(iter(o.states));d=next(iter(o.stocks));st=o.states[a]
        reactions=[x[0] for x in o.reactions];counts=[st["E"],o.stocks[d]["x"],st["Q"],o.paid[a],sum(x[1] for x in reactions),sum(x[3] for x in reactions),sum(x[4] for x in reactions),sum(y[1] for x in reactions for y in x[5])]
        ck(counts==EXPECTED[n[0]],("terminal",n,counts))
        if n in "AH":ck(len(o.renewals[d])==4,"four renewals")
        if n=="A":
            ck([.029,"work"] in receipt_times and intake_times==[.02,.06,.08,.10,.14,.16,.18,.22,.24,.26,.30,.32],"A schedule")
        if n=="W":ck(wear_at==.10 and zero_at==.26 and o.trap_at[a]==.26,"wear trap")
        if n in ("W","E","F"):
            rr=reach(st["E"],st["nodes"],max(1,o.stocks[d]["x"]),o.roles[a],o.links[a],q["wear"],0)
            ck(rr["trap"]==(n=="W") and rr["positive_reserve"]!=(n=="W"),"reachability")
        if n.endswith("-prior"):
            for (_,wa,ra),(_,wb,rb) in zip(rows(out/n[0]),rows(p)):
                compare(wa,wb,1e-9)
                for k in ("states","stocks","history","topology"):ck(ra["record"][k]==rb["record"][k],"prior "+k)
                compare(ra["record"]["physical"],rb["record"]["physical"],1e-9)
                pub=copy.deepcopy(ra["public"]);pub[a].pop("capture");compare(pub,rb["public"],1e-9)
                x=ra["receipts"][a];ck(rb["receipts"][a]==("contact" if x=="range" else x),"prior receipt")
        results[n]=dict(counts=counts,receipts=receipt_times,intakes=intake_times,reactions=o.reactions,positions=o.pts,velocity=o.v,heat=o.heat,renewals=o.renewals,trap_at=o.trap_at)
        print("B5_A_CASE_PASS="+n,flush=True)
    negatives=load(out/"negative/negatives.json");ck(negatives["steps"]==0 and len(negatives["reasons"])==20,"negative controls")
    ck(steps==round(6.932/dt) and restores==9,"frozen totals")
    verdict=dict(pass_all=True,steps=steps,restores=restores,negatives=negatives["reasons"],cases=results)
    put(out/"verdict.json",verdict);print("B5_A_VERDICT="+json.dumps(dict(steps=steps,restores=restores,negatives=len(negatives["reasons"]),counts={n:x["counts"] for n,x in results.items()})),flush=True)
def refine(coarse,fine):
    a,b=[load(p/"verdict.json") for p in (coarse,fine)]
    for n,x in a["cases"].items():
        y=b["cases"][n]
        for k in ("counts","receipts","intakes","reactions","trap_at"):ck(x[k]==y[k],("refinement",n,k))
        for k in ("positions","velocity","heat","renewals"):compare(x[k],y[k],1e-8 if k=="positions" else 1e-9)
    print("B5_A_REFINEMENT_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="refine":refine(*map(Path,sys.argv[2:]))
    elif mode=="capture":capture(float(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="negative":negative(float(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="stored":evaluate(float(sys.argv[2]),Path(sys.argv[3]))
    else:raise ValueError(mode)
