"""Independent B5-V physical/event oracle, no candidate runtime imports."""
import copy,itertools,json,math,subprocess,sys
from pathlib import Path
from acquisition_evaluate import matrix as acquisition_matrix, AcquisitionOracle
from general_evaluate import GraphOracle
from composition_evaluate import canon,load,put,ck,near,vec,rows
from composition_product_evaluate import compare
def matrix(dt):
    def template(kind):
        ns=[dict(id="P",p=[0,0],role="port")]
        if kind=="D":ns.append(dict(id="F",p=[-.5,0],role="converter"))
        else:ns.extend([dict(id="J",p=[-.5,0],role="relay"),dict(id="F",p=[-1,0],role="converter")])
        links=[[u["id"],v["id"]] for u,v in zip(ns,ns[1:])];edges=copy.deepcopy(links)
        if kind=="H":
            ns.extend([dict(id="U",p=[-.5,.5],role="inert"),dict(id="W",p=[-.5,-.5],role="inert")]);edges.extend([["J","U"],["J","W"]])
        return dict(schema=1,nodes=ns,links=links,edges=edges)
    def owner(name,kind,origin,sign):
        return dict(owner=name,template=template(kind),origin_m=origin,sign=sign,velocity=[.1,0,0],reserve_quanta=8)
    def donor(name,pos,x=24):return dict(id=name,position_m=pos,velocity=[.1,0,0],stock_quanta=x)
    m={}
    for n in ("D","R","H","P","S","M","E","C","Q"):
        reflected=n in ("H","E");shared=n in ("C","Q")
        if shared:
            bodies=[owner("Lumen","D",[-.5,0],1),owner("Vale","D",[.5,0],-1)];donors=[donor("Shared",[0,0],5)]
        elif n=="P":
            bodies=[owner("Lumen","D",[0,0],1),owner("Vale","H",[0,3],-1)];donors=[donor("Resource",[.5,0]),donor("East",[-.5,3])]
        else:
            sign=-1 if reflected else 1;bodies=[owner("Vale" if reflected else "Lumen","H" if reflected else "R" if n=="R" else "D",[0,0],sign)]
            donors=[donor("East" if reflected else "Resource",[sign*.5,0])]
        priority=[b["owner"] for b in bodies]
        if n=="Q":priority.reverse()
        base=dict(schema=1,dt=dt,instances=bodies,donors=donors,priority=priority,development=[])
        cfg=dict(base=base,fuel_yield=6 if n in ("R","H","P") else 5,substrate_stock=0 if n=="M" else 10 if shared else 48)
        cmd={}
        if n in ("D","R","H","P","E"):
            for b in bodies:
                M=len(b["template"]["nodes"]);alpha=1+1/M;eps=.5e-9/(alpha*.01);phase=.04 if n=="P" and b["owner"]=="Vale" else 0.
                for k in range(6):
                    for t,j in ((.024,.1),(.034,-.2+eps),(.044,.1-eps)):
                        key=str(round((phase+k*.08+t)/dt));ck(key not in cmd,"overlapping frozen commands");cmd[key]={b["owner"]:j}
        if shared:cmd[str(round(.024/dt))]={"Lumen":.1}
        cuts=[round(t/dt) for t in {"D":(.039,),"H":(.045,),"P":(.079,),"M":(.20,),"E":(.439,),"C":(.06,)}.get(n,())]
        m[n]=dict(config=cfg,wear=True,steps=round(.64/dt),commands=cmd,pulses={},cuts=cuts,profile="combined")
    return m

class CombinedOracle(GraphOracle):
    def __init__(self,q):
        self.Y=q["config"]["fuel_yield"]
        self.S=q["config"]["substrate_stock"]
        super().__init__(dict(q,config=q["config"]["base"]))
        for st in self.states.values():
            for x in st["nodes"].values():x["packet"]=0
        for x in self.stocks.values():x["substrate"]=self.S
        self.initial_material=self.material()
    def units(self):
        return sum(st["E"]+st["Q"]+(self.Y+1)*sum(n["fuel"] for n in st["nodes"].values()) for st in self.states.values())+sum((self.Y+1)*x["x"]+x["d"] for x in self.stocks.values())
    def material(self):
        return sum(x["substrate"] for x in self.stocks.values())+sum(x["integrity"]+x["precursor"]+x["waste"]+x["packet"] for st in self.states.values() for x in st["nodes"].values())
    def candidate(self,a):
        ds=[d for d in self.stocks if abs(self.pts[d][1]-self.pts[a+"P"][1])<=1e-8 and -1e-12<=self.sign[a]*(self.pts[d][0]-self.pts[a+"P"][0])-.5<=.002]
        return ds[0] if len(ds)==1 else None
    def phys(self,z):
        super().phys(z)
        ck(all(math.dist(z["pos"][n],z["pos"][m])>=.5-1e-12 for a,b in itertools.combinations(self.groups,2) for n in self.groups[a] for m in self.groups[b]),"strict penetration")
    def advance(self,j,inp,w,r,q):
        cmd=q["commands"].get(str(j));pulse=q["pulses"].get(str(j),{})
        ck(inp==dict(stage="input",cursor=j,commands=cmd,environment=pulse),"frozen inputs")
        self.phys(w["pre"]);self.contact(w["contact_pre"])
        a=next((a for a,c in (cmd or {}).items() if c!=0),None);reason=None
        J={g:0. for g in self.groups};old=self.v.copy();imp=0.
        if a is not None:
            d=self.candidate(a);s=self.sign[a];imp=cmd[a]
            if self.states[a]["E"]<1:reason="reserve"
            elif d is None:reason="range"
            elif any(self.local(b)==d for b in self.states if b!=a):reason="shared-contact"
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
        for owner,ds in w["contact_post"]["pairs"].items():
            ck(all(min(info["gap"].values())>=-1e-12 for info in ds.values()),"no penetration")
        if reason=="accepted":
            actual=w["contact_post"]["pairs"][a][d]["gap"]
            if imp<0:ck(w["contact_pre"]["pairs"][a][d]["gap"]["geometric"]>=.001,"positive separation")
            if 0<imp<.1:
                ck(self.local(a)==d and max(actual.values())<=1e-8,"renewal")
                self.renewals[d].append(actual["geometric"])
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
                take=bool(d is not None and self.stocks[d]["x"] and self.stocks[d]["d"] and p["integrity"] and not p["fuel"])
                imported=0
                if take:
                    x=self.stocks[d];x["x"]-=1;x["d"]-=1;x["z"]+=1;p["fuel"]=1;st["Q"]+=1
                    imported=min(2,x["substrate"]);x["substrate"]-=imported
                    p["precursor"]+=int(imported>=1);p["packet"]=int(imported==2)
                    if self.wear:p["integrity"]-=1;p["waste"]+=1
                nodes=st["nodes"];fuel={n:x["fuel"] for n,x in nodes.items()}
                transfer=[[u,v] for u,v in self.links[a] if fuel[u] and not fuel[v]]
                for u,v in transfer:
                    nodes[u]["fuel"]-=1;nodes[v]["fuel"]+=1
                    packet=nodes[u]["packet"];nodes[u]["packet"]=0
                    if v==cid:nodes[v]["precursor"]+=packet
                    else:nodes[v]["packet"]=packet
                convert=bool(c["fuel"] and c["integrity"])
                if convert:
                    c["fuel"]=0;st["E"]+=self.Y;st["Q"]+=1
                    if self.wear:c["integrity"]-=1;c["waste"]+=1
                basal=st["E"]>0
                if basal:st["E"]-=1;st["Q"]+=1
                repairs=[]
                for n in sorted(st["nodes"]):
                    x=st["nodes"][n]
                    if self.roles[a][n] not in ("port","converter") or x["integrity"]>=2:continue
                    ok=bool(x["precursor"] and st["E"]);repairs.append([n,ok])
                    if ok:x["precursor"]-=1;x["integrity"]+=1;st["E"]-=1;st["Q"]+=1
                ck(ev["intake"]==[[a+"P",take]] and ev["accepted"]==transfer and ev["converts"]==[[cid,convert]] and ev["basal"]==basal and ev["repairs"]==repairs and ev["substrate_import"]==imported,"reaction events")
                signature.append([a,take,transfer,convert,basal,repairs,imported])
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
        ck(self.material()==self.initial_material,"substrate conservation")
        initial={d["id"]:d["stock_quanta"] for d in q["config"]["base"]["donors"]}
        ck(all(x["d"]==x["x"] and x["x"]+x["z"]==initial[d] for d,x in self.stocks.items()),"donor stock identity")
        ck(all(0<=x["packet"]<=x["fuel"]<=1 and 0<=x["integrity"]<=2 and all(type(v)==int and v>=0 for v in x.values()) for st in self.states.values() for x in st["nodes"].values()),"packet/inventory")
        near(.025*self.units()+r["record"]["physical"]["K"]+sum(self.heat.values()),.025*self.initial_units+self.K0,1e-9)
        for a,st in self.states.items():
            p=st["nodes"][a+"P"];cid=next(n for n,r in self.roles[a].items() if r=="converter");c=st["nodes"][cid]
            trap=all(n["integrity"]==n["precursor"]==n["fuel"]==n["packet"]==0 for n in st["nodes"].values())
            if trap and self.trap_at[a] is None:self.trap_at[a]=round(self.t,9)
            if self.trap_at[a] is not None:ck(trap,"conditional closure regression")
        for a,st in self.states.items():
            pub=r["public"][a];ck(set(pub)=={"reserve_J","touch","velocity_body_m_s","body_touch","capture","maintenance"} and pub["touch"]=={a+"P":self.local(a) is not None} and pub["body_touch"]==any(self.owners[u]!=self.owners[v] and a in (self.owners[u],self.owners[v]) and self.owners[u] in self.states and self.owners[v] in self.states for e in r["record"]["physical"]["contacts"] for u,v in [e["names"]]),"public observation")
            ck(pub["capture"]==(self.candidate(a) is not None),"local capture")
            ck(pub["maintenance"]=={n:{"integrity":x["integrity"],"precursor":x["precursor"]} for n,x in st["nodes"].items()},"local maintenance")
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
    def call(q,p):subprocess.run([sys.executable,"-B",str(stage/"experiments/B5/combined_maintenance_worker.py"),str(p)],input=canon(q),cwd=stage,timeout=300,check=True)
    for n,q in matrix(dt).items():
        p=out/n;call(q,p)
        for k in q["cuts"]:call(dict(q,mode="restore",cut=k,checkpoint=load(p/f"cut-{k}.json")),out/f"{n}-restore-{k}")
        print("B5_M_CAPTURE="+n,flush=True)
    negative(dt,out,stage)
def negative(dt,out,stage):
    q=dict(matrix(dt)["P"],mode="negative",checkpoint=load(out/"P"/"initial.json"))
    subprocess.run([sys.executable,"-B",str(stage/"experiments/B5/combined_maintenance_worker.py"),str(out/"negative")],input=canon(q),cwd=stage,timeout=300,check=True)

EXPECTED={
"D":[[30,24,24,32,48,18,2,2]],"R":[[21,17,16,32,33,18,2,2]],"H":[[21,17,16,32,33,18,2,2]],"P":[[54,24,24,32,48,18,2,2],[21,17,16,32,33,18,2,2]],
"S":[[48,24,24,32,48,0,2,2]],"M":[[0,4,4,24,4,0,0,0]],"E":[[0,11,11,25,22,16,2,2]],"C":[[0,3,3,17,6,0,2,2],[0,2,2,14,4,0,2,2]],"Q":[[0,2,2,14,4,0,2,2],[0,3,3,17,6,0,2,2]]}
STOCKS={"D":{"Resource":[0,0]},"R":{"Resource":[7,14]},"H":{"East":[7,14]},"P":{"Resource":[0,0],"East":[7,14]},"S":{"Resource":[0,0]},"M":{"Resource":[20,0]},"E":{"East":[13,26]},"C":{"Shared":[0,0]},"Q":{"Shared":[0,0]}}
def evaluate(dt,out):
    results={};steps=0;restores=0
    for n,q in matrix(dt).items():
        p=out/n;ck(load(p/"request.json")==q,"frozen request");o=CombinedOracle(q)
        num=0;receipt_times=[];intake_times=[]
        for j,(inp,w,r) in enumerate(rows(p)):
            o.advance(j,inp,w,r,q);num+=1
            if r["action"] is not None:receipt_times.append([round(j*dt,9),r["action"]["owner"],r["action"]["reason"]])
            if r["physiology"] is not None:
                for ev in r["physiology"]["events"]:
                    if ev["intake"][0][1]:intake_times.append([round((j+1)*dt,9),ev["owner"],ev["donor"]])
        ck(num==q["steps"]==load(p/"counts.json")["steps"],"steps");steps+=num
        for k in q["cuts"]:
            rp=out/f"{n}-restore-{k}";num=0
            for x,y in itertools.zip_longest(itertools.islice(rows(p),k,None),rows(rp)):
                ck(x is not None and x==y,"restore trace");num+=1
            ck(num==q["steps"]-k==load(rp/"counts.json")["steps"],"restore count")
            ck((rp/"initial.json").read_bytes()==(p/f"cut-{k}.json").read_bytes() and (rp/"final.json").read_bytes()==(p/"final.json").read_bytes(),"exact restart")
            steps+=num;restores+=1
        counts=[]
        for a,st in sorted(o.states.items()):
            port=st["nodes"][a+"P"];conv=next(x for k,x in st["nodes"].items() if o.roles[a][k]=="converter")
            rr=[x for r in o.reactions for x in r if x[0]==a]
            counts.append([st["E"],sum(x[1] for x in rr),sum(x[3] for x in rr),sum(x[4] for x in rr),sum(y[1] for x in rr for y in x[5]),o.paid[a],port["integrity"],conv["integrity"]])
            if n=="M":ck(port["precursor"]==conv["precursor"]==0 and not any(x["fuel"] or x["packet"] for x in st["nodes"].values()),"closed material failure")
            if n in ("C","Q"):ck(port["integrity"]==conv["integrity"]==2 and st["E"]==0,"intact depletion")
        ck(counts==EXPECTED[n],("terminal",n,counts))
        stock={d:[s["x"],s["substrate"]] for d,s in o.stocks.items()};ck(stock==STOCKS[n],"terminal stocks")
        denied=[x for x in receipt_times if x[2]!="accepted"]
        want=[[.434,"Vale","reserve"],[.444,"Vale","range"]] if n=="E" else [[.024,"Lumen","shared-contact"]] if n in ("C","Q") else []
        ck(denied==want,"frozen denials")
        if n in ("D","R","H","P"):ck(all(len(x)==6 for x in o.renewals.values()),"six renewals")
        if n=="E":near(o.gap("Vale","East"),.0259200025,1e-8);near(o.sign["Vale"]*(o.v["East"]-o.v["Vale"]),.12)
        results[n]=dict(counts=counts,stocks=stock,receipts=receipt_times,intakes=intake_times,reactions=o.reactions,positions=o.pts,velocity=o.v,heat=o.heat,renewals=o.renewals,trap_at=o.trap_at)
        print("B5_M_CASE_PASS="+n,flush=True)
    negatives=load(out/"negative/negatives.json");ck(negatives["steps"]==0 and len(negatives["reasons"])==29,"negative controls")
    ck(steps==round(8.738/dt) and restores==6,"frozen totals")
    verdict=dict(pass_all=True,steps=steps,restores=restores,negatives=negatives["reasons"],cases=results)
    put(out/"verdict.json",verdict);print("B5_M_VERDICT="+json.dumps(dict(steps=steps,restores=restores,negatives=len(negatives["reasons"]),counts={n:x["counts"] for n,x in results.items()})),flush=True)

def refine(coarse,fine):
    a,b=[load(p/"verdict.json") for p in (coarse,fine)]
    ck(a["negatives"]==b["negatives"],"negative refinement")
    for n,x in a["cases"].items():
        y=b["cases"][n]
        for k in ("counts","stocks","receipts","intakes","reactions","trap_at"):ck(x[k]==y[k],("refinement",n,k))
        for k in ("positions","velocity","heat","renewals"):compare(x[k],y[k],1e-8 if k in ("positions","renewals") else 1e-9)
    print("B5_M_REFINEMENT_PASS=true",flush=True)
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="refine":refine(*map(Path,sys.argv[2:]))
    elif mode=="capture":capture(float(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="negative":negative(float(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
    elif mode=="stored":evaluate(float(sys.argv[2]),Path(sys.argv[3]))
    else:raise ValueError(mode)
