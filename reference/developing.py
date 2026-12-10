"""B3: material incorporation within one life; no deliberate growth policy."""
import copy,math
from pathlib import Path
from body import legacy,need,canon,sha,fields,count,numeric,vec
from active import ActiveBody
from persistent import MaintenanceScene,seal,near
from diverse import DiverseBody,project as project_fixed,identifier
NS="bodylab.reference.developing/4"
def sources():
    here=Path(__file__).resolve().parent
    return {name:sha((here/name).read_bytes()) for name in ("body.py","active.py","persistent.py","diverse.py","developing.py")}
def project(config,wear):
    fields(config,"schema dt template body environment development")
    base=copy.deepcopy(config);dev=base.pop("development");fields(dev,"enabled raw")
    need(type(dev["enabled"])==bool,"development flag")
    c=project_fixed(base,wear);o=c["organisms"][0];raw=dev["raw"]
    if raw is None:
        need(not dev["enabled"],"no raw development");return c
    fields(raw,"id anchor position_m velocity")
    k=raw["id"];nodes={n["id"]:n["p"] for n in o["nodes"]}
    need(identifier(k) and k not in {*nodes,"donor","environment",o["id"]},"raw identity")
    anchor=raw["anchor"];need(type(anchor)==str and anchor in nodes,"anchor")
    p=nodes[anchor];need(p[0]==min(v[0] for v in nodes.values()) and all(v[1]==o["nodes"][0]["p"][1] for v in nodes.values()),"axial extremity")
    vec(raw["position_m"],2);vec(raw["velocity"],3)
    need(raw["velocity"]==o["velocity"] and any(raw["position_m"]==[p[0]-x,p[1]] for x in (.5,1.5)),"raw placement")
    need(all(math.dist(raw["position_m"],v)>=.5-1e-12 for v in [*nodes.values(),c["donor"]["p"]]),"raw overlap")
    c["raw"]=[dict(id=k,p=raw["position_m"],velocity=raw["velocity"])]
    return copy.deepcopy(c)
def initial_recipe(c):
    o=c["organisms"][0]
    return [dict(key=o["id"],members=[[n["id"],n["p"]] for n in sorted(o["nodes"],key=lambda n:n["id"])],velocity=o["velocity"])]+[dict(key="raw:"+n["id"],members=[[n["id"],n["p"]]],velocity=n["velocity"]) for n in c["raw"]]+[dict(key="donor",members=[["donor",c["donor"]["p"]]],velocity=c["donor"]["velocity"])]
def check_recipe(config,c,r):
    dt=config["dt"];hist=r["history"];need(type(hist)==list and len(hist)<=1,"growth count")
    initial=initial_recipe(c)
    if not hist:
        need(canon(r["recipe"])==canon(initial) and r["recipe_t"]==0. and r["loss"]==0.,"initial recipe");return []
    dev=config["development"];raw=dev["raw"];need(dev["enabled"] and raw is not None,"growth disabled")
    h=hist[0];fields(h,"step owner anchor raw");k=h["step"];period=round(.02/dt)
    need(type(k)==int and 0<k<=r["step"] and k%period==0,"growth cursor")
    o=c["organisms"][0];need((h["owner"],h["anchor"],h["raw"])==(o["id"],raw["anchor"],raw["id"]),"growth identity")
    t=k*dt;near(r["recipe_t"],t,1e-10);near(r["loss"],0.)
    need(math.dist(next(n["p"] for n in o["nodes"] if n["id"]==raw["anchor"]),raw["position_m"])<=.5+1e-12,"remote growth")
    p={n:xy for g in initial for n,xy in g["members"]};p={n:[xy[0]+.1*t,xy[1]] for n,xy in p.items()}
    expected=[(o["id"],sorted([n["id"] for n in o["nodes"]]+[raw["id"]])),("donor",["donor"])]
    need(len(r["recipe"])==len(expected),"grown recipe count")
    for g,(key,ids) in zip(r["recipe"],expected):
        fields(g,"key members velocity");need(g["key"]==key and [n for n,_ in g["members"]]==ids,"grown recipe identity")
        vec(g["velocity"],3)
        for x,y in zip(g["velocity"],(.1,0.,0.)):near(x,y)
        for n,xy in g["members"]:
            vec(xy,2);need(math.dist(xy,p[n])<=1e-8,"grown recipe geometry")
    return [dict(enabled=True,round=k//period,owner=o["id"],anchor=raw["anchor"],raw=raw["id"])]
class DevelopingBody(DiverseBody):
    def __init__(self,config,wear=False,instrument=None):
        self._config=copy.deepcopy(config);self._native_config=project(self._config,wear)
        self._scene=MaintenanceScene(self._native_config,config["dt"]);self._scene.wear=wear
        self._wear=wear;self._instrument=instrument;self._init_active()
    def _raw_external(self):
        raw=self._config["development"]["raw"]
        return raw is not None and self._scene.owners[raw["id"]]=="environment"
    def _step(self,command,external):
        need(not ((command==1 or external) and self._raw_external()),"unincorporated raw actuation")
        instrument=self._instrument;rows=[];self._instrument=rows.append
        try:super()._step(command,external)
        finally:self._instrument=instrument
        row=rows[0];s=self._scene;dev=self._config["development"];event=None
        if dev["enabled"] and self._raw_external() and s.step%round(.02/s.dt)==0:
            raw=dev["raw"];a=self._config["body"]["owner"];z=s.snap()
            req=dict(enabled=True,owner=a,anchor=raw["anchor"],raw=raw["id"])
            if math.dist(legacy.point(z,s.idx[a],raw["anchor"]),legacy.point(z,s.idx["raw:"+raw["id"]],raw["id"]))>1e-8:
                event=dict(request=req,accepted=False,reason="relative-speed",pre=s.record(),post=s.record())
            else:event=s.grow(req)
        row["growth"]=event;row["record"]=s.record();row["public"]=self.observe()
        if instrument is not None:instrument(row)
        return row["public"]
    def _validate(self):
        s=self._scene;c=self._native_config;o=c["organisms"][0];a=o["id"];M=len(s.roles[a]);total=len(o["nodes"])+len(c["raw"])+1;initial=5*c["donor"]["x"]+o["E"];z=s.snap();led=self._ledger();check_recipe(self._config,c,s.record())
        need(not any(s.d.qfrc_applied) and not any(s.d.xfrc_applied.flat),"unsettled force")
        paid=initial-s.units();need(type(paid)==int and paid in (0,1),"paid count")
        for v in led.values():need(numeric(v),"finite ledger")
        n=round(led["external_impulse_Ns"]/.05);need(n>=0 and paid+n<=s.step,"external count");near(led["external_impulse_Ns"],.05*n)
        va=.1-.1*paid/M;vd=.1+.1*paid+.05*n
        near(led["actuator_heat_J"],(.025-.005*(1+1/M))*paid)
        near(led["external_work_J"],.5*(vd**2-(.1+.1*paid)**2))
        near(z["P"][0],.1*total+led["external_impulse_Ns"]);near(z["P"][1],0);near(z["L"],-self._config["body"]["origin_m"][1]*z["P"][0])
        groups=[(a,M,va)]+[("raw:"+raw["id"],1.,.1) for raw in c["raw"] if self._raw_external()]+[("donor",1.,vd)]
        need(len(z["bodies"])==len(groups),"group count");need(not (self._raw_external() and (paid or n)),"external raw impulse")
        for key,m,v in groups:
            b=z["bodies"][s.idx[key]]
            near(b["M"],m,1e-12);near(b["V"][0],v);near(b["V"][1],0);near(b["w"],0);near(b["angle"],0)
        near(z["K"],.5*M*va**2+.5*vd**2+(.005 if self._raw_external() else 0.))
        near(.025*s.units()+z["K"]+led["actuator_heat_J"]+s.loss-led["external_work_J"],.025*initial+.005*total)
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
            allowed=check_recipe(config,c,r)
            a=config["body"]["owner"];st=r["states"][a];stock=r["stock"];fields(st,"nodes E Q");fields(stock,"x z d")
            for v in [st["E"],st["Q"],*stock.values()]:count(v)
            units=4*(sum(v["fuel"] for v in st["nodes"].values())+stock["x"])+stock["d"]+st["E"]+st["Q"]
            paid=5*c["donor"]["x"]+c["organisms"][0]["E"]-units;need(type(paid)==int and paid in (0,1),"paid count")
            shadow=copy.deepcopy(n["payload"]);shadow["record"]["states"][a]["Q"]+=paid
            trusted=copy.deepcopy(c);trusted["requests"]=allowed
            shadow["config_hash"]=legacy.digest(legacy.canon(trusted))
            scene=legacy.Scene.restore(trusted,config["dt"],seal(shadow),expected_cursor);scene.c=copy.deepcopy(c)
            self=cls.__new__(cls);self._config=copy.deepcopy(config);self._native_config=c;self._scene=scene
            scene.__class__=MaintenanceScene;scene.wear=wear;self._wear=wear;self._instrument=instrument;scene.states[a]["Q"]-=paid
            led=p["ledger"];fields(led,"actuator_heat_J external_work_J external_impulse_Ns")
            self._actuator_heat=led["actuator_heat_J"];self._external_work=led["external_work_J"];self._external_impulse=led["external_impulse_Ns"]
            self._active_transition=bool(paid or self._external_impulse);self.action_status=p["receipt"]
            self._validate();need(canon(self.checkpoint())==canon(obj),"exact readback");return self
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
def perturb_donor(body):
    need(type(body)==DevelopingBody,"developing body required")
    return body._step(None,True)
