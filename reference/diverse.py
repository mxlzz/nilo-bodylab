"""B2 data-defined rigid planar bodies with shared B1 laws and settled persistence."""
import copy,math,re
from pathlib import Path
from body import legacy,need,canon,sha,fields,count,numeric,vec
from active import ActiveBody
from persistent import MaintenanceScene,seal,near
NS="bodylab.reference.diverse/3"
def sources():
    here=Path(__file__).resolve().parent
    return {name:sha((here/name).read_bytes()) for name in ("body.py","active.py","persistent.py","diverse.py")}
def identifier(s):
    return type(s)==str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}",s) is not None
def schema(x):
    need(type(x)==int and x==1,"schema")
def pairs(es,ids):
    need(type(es)==list,"edges")
    for e in es:
        need(type(e)==list and len(e)==2 and all(type(k)==str and k in ids for k in e) and e[0]!=e[1],"edge endpoint")
    return es
def template(t):
    fields(t,"schema nodes edges links");schema(t["schema"])
    need(type(t["nodes"])==list and 2<=len(t["nodes"])<=5,"node count")
    ns={}
    for n in t["nodes"]:
        fields(n,"id p role");k=n["id"];need(identifier(k) and k not in ns,"node identity");vec(n["p"],2)
        need(n["role"] in ("port","converter","relay","inert"),"role")
        ns[k]=n
    groups={r:[k for k,n in ns.items() if n["role"]==r] for r in ("port","converter","relay","inert")}
    need(groups["port"]==["P"] and ns["P"]["p"]==[0,0] and len(groups["converter"])==1 and len(groups["relay"])<=1,"functional roles")
    need(all(n["p"][0]<=0 for n in ns.values()) and abs(sum(n["p"][1] for n in ns.values()))<=1e-12,"axis")
    inert=groups["inert"];need(len(inert)<=2,"inert count")
    if len(inert)==1:need(ns[inert[0]]["p"][1]==0,"axial inert")
    if len(inert)==2:
        p,q=[ns[k]["p"] for k in inert];need(p[0]==q[0] and p[1]==-q[1] and p[1]!=0,"symmetric inert")
    es=pairs(t["edges"],ns);links=pairs(t["links"],ns)
    legacy.v.g07.validate(dict(nodes=[dict(id=k,p=n["p"],m=1.,r=.25) for k,n in ns.items()],edges=[dict(a=u,b=v,kind="rigid") for u,v in es]))
    route=["P"]+groups["relay"]+groups["converter"]
    need(sorted(links)==sorted([list(e) for e in zip(route,route[1:])]),"transport path")
    need(all(sorted(e) in [sorted(f) for f in es] for e in links),"transport edge")
    return copy.deepcopy(t)
def project(config,wear):
    fields(config,"schema dt template body environment");schema(config["schema"])
    dt=config["dt"];need(type(dt)==float and dt in (.001,.0005),"dt");need(type(wear)==bool,"wear")
    t=template(config["template"]);b=config["body"];fields(b,"owner origin_m velocity reserve_quanta")
    a=b["owner"];need(identifier(a) and a not in ("donor","environment"),"owner")
    vec(b["origin_m"],2);vec(b["velocity"],3);count(b["reserve_quanta"]);need(b["velocity"]==[.1,0,0],"co-moving velocity")
    d=config["environment"];fields(d,"donor");d=d["donor"];fields(d,"position_m velocity stock_quanta");vec(d["position_m"],2);vec(d["velocity"],3);count(d["stock_quanta"])
    origin=b["origin_m"];need(d["velocity"]==b["velocity"] and any(d["position_m"]==[origin[0]+x,origin[1]] for x in (.5,1.5)),"donor placement")
    ns=[dict(id=a+n["id"],p=[origin[i]+n["p"][i] for i in range(2)],role=n["role"]) for n in t["nodes"]]
    need(all(n["id"]!="donor" and math.dist(n["p"],d["position_m"])>=.5-1e-12 for n in ns),"namespace/overlap")
    es=[[a+u,a+v] for u,v in t["edges"]];links=[[a+u,a+v] for u,v in t["links"]]
    legacy.v.g07.validate(dict(nodes=[dict(id=n["id"],p=n["p"],m=1.,r=.25) for n in ns],edges=[dict(a=u,b=v,kind="rigid") for u,v in es]))
    return copy.deepcopy(dict(organisms=[dict(id=a,nodes=ns,edges=es,links=links,velocity=b["velocity"],E=b["reserve_quanta"])],raw=[],donor=dict(p=d["position_m"],velocity=d["velocity"],x=d["stock_quanta"]),requests=[]))
def recipe(c):
    o=c["organisms"][0];return [dict(key=o["id"],members=[[n["id"],n["p"]] for n in sorted(o["nodes"],key=lambda n:n["id"])],velocity=o["velocity"]),dict(key="donor",members=[["donor",c["donor"]["p"]]],velocity=c["donor"]["velocity"])]
class DiverseBody(ActiveBody):
    def __init__(self,config,wear=False,instrument=None):
        self._config=copy.deepcopy(config);self._native_config=project(self._config,wear)
        self._scene=MaintenanceScene(self._native_config,config["dt"]);self._scene.wear=wear
        self._wear=wear;self._instrument=instrument;self._init_active()
    def _validate(self):
        s=self._scene;c=self._native_config;o=c["organisms"][0];a=o["id"];M=len(o["nodes"]);initial=5*c["donor"]["x"]+o["E"];z=s.snap();led=self._ledger()
        need(not any(s.d.qfrc_applied) and not any(s.d.xfrc_applied.flat),"unsettled force")
        paid=initial-s.units();need(type(paid)==int and paid in (0,1),"paid count")
        for v in led.values():need(numeric(v),"finite ledger")
        n=round(led["external_impulse_Ns"]/.05);need(n>=0 and paid+n<=s.step,"external count");near(led["external_impulse_Ns"],.05*n)
        va=.1-.1*paid/M;vd=.1+.1*paid+.05*n
        near(led["actuator_heat_J"],(.025-.005*(1+1/M))*paid)
        near(led["external_work_J"],.5*(vd**2-(.1+.1*paid)**2))
        near(z["P"][0],.1*(M+1)+led["external_impulse_Ns"]);near(z["P"][1],0);near(z["L"],-self._config["body"]["origin_m"][1]*z["P"][0])
        for b,m,v in zip(z["bodies"],(M,1.),(va,vd)):
            near(b["M"],m,1e-12);near(b["V"][0],v);near(b["V"][1],0);near(b["w"],0);near(b["angle"],0)
        near(z["K"],.5*M*va**2+.5*vd**2)
        near(.025*s.units()+z["K"]+led["actuator_heat_J"]-led["external_work_J"],.025*initial+.005*(M+1))
        need(self.action_status is None or (type(self.action_status)==str and self.action_status in ("accepted","reserve","contact")),"receipt")
        need(self.action_status!="accepted" or paid==1,"receipt admission");need(self._active_transition==bool(paid+n),"active flag")
        for k,q in s.states[a]["nodes"].items():
            role=s.roles[a][k];functional=role in ("port","converter")
            need(all(type(v)==int and v>=0 for v in q.values()) and q["integrity"]<=2 and q["fuel"]<=1 and q["integrity"]+q["precursor"]+q["waste"]==(4 if functional else 0),"node inventory")
            if role=="inert":need(q["fuel"]==0,"inert fuel")
            if functional and not self._wear:need(q["integrity"]==2 and q["precursor"]==2 and q["waste"]==0,"neutral wear")
        return paid
    def checkpoint(self):
        self._validate();return seal(dict(schema=NS,config=copy.deepcopy(self._config),wear=self._wear,sources=sources(),native=seal(self._scene.payload()),ledger=self._ledger(),receipt=self.action_status))
    @classmethod
    def restore(cls,config,obj,expected_cursor,wear=False,instrument=None):
        try:
            c=project(config,wear);count(expected_cursor);fields(obj,"payload sha256");p=obj["payload"];need(obj["sha256"]==sha(canon(p)),"digest")
            fields(p,"schema config wear sources native ledger receipt");need(p["schema"]==NS and p["sources"]==sources(),"schema/source")
            need(type(p["wear"])==bool and p["wear"]==wear and canon(config)==canon(p["config"]),"configuration/wear")
            n=p["native"];fields(n,"payload sha256");need(n["sha256"]==sha(canon(n["payload"])),"native digest")
            r=n["payload"]["record"];need(type(r["step"])==int and r["step"]==expected_cursor,"cursor")
            need(canon(r["recipe"])==canon(recipe(c)) and r["history"]==[] and r["recipe_t"]==0. and r["loss"]==0.,"fixed recipe")
            a=config["body"]["owner"];st=r["states"][a];stock=r["stock"];fields(st,"nodes E Q");fields(stock,"x z d")
            for v in [st["E"],st["Q"],*stock.values()]:count(v)
            units=4*(sum(v["fuel"] for v in st["nodes"].values())+stock["x"])+stock["d"]+st["E"]+st["Q"]
            paid=5*c["donor"]["x"]+c["organisms"][0]["E"]-units;need(type(paid)==int and paid in (0,1),"paid count")
            shadow=copy.deepcopy(n["payload"]);shadow["record"]["states"][a]["Q"]+=paid
            scene=legacy.Scene.restore(c,config["dt"],seal(shadow),expected_cursor)
            self=cls.__new__(cls);self._config=copy.deepcopy(config);self._native_config=c;self._scene=scene
            scene.__class__=MaintenanceScene;scene.wear=wear;self._wear=wear;self._instrument=instrument;scene.states[a]["Q"]-=paid
            led=p["ledger"];fields(led,"actuator_heat_J external_work_J external_impulse_Ns")
            self._actuator_heat=led["actuator_heat_J"];self._external_work=led["external_work_J"];self._external_impulse=led["external_impulse_Ns"]
            self._active_transition=bool(paid or self._external_impulse);self.action_status=p["receipt"]
            self._validate();need(canon(self.checkpoint())==canon(obj),"exact readback");return self
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
def perturb_donor(body):
    need(type(body)==DiverseBody,"diverse body required")
    return body._step(None,True)
