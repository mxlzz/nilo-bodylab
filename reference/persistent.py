"""B1.2 settled active checkpoint and optional finite operation-induced wear."""
import copy,math
from pathlib import Path
from body import Body,legacy,need,canon,sha,fields,count,numeric,project,VERSION,source_hash
from active import ActiveBody
NS="bodylab.reference.active/2"
def sources():
    here=Path(__file__).resolve().parent
    return {name:sha((here/name).read_bytes()) for name in ("body.py","active.py","persistent.py")}
def seal(p):return dict(payload=p,sha256=sha(canon(p)))
def near(a,b,tol=1e-9):need(numeric(a) and abs(a-b)<=tol,"augmented balance")
def config_domain(config,wear):
    c=project(config);need(type(wear)==bool,"wear flag")
    o=c["organisms"][0];d=c["donor"];b=config["body"]
    need(b["origin_m"]==[0,0] and o["velocity"]==[.1,0,0] and d["p"] in ([.5,0],[1.5,0]) and o["E"]==4 and d["x"]==120,"B1.2 domain")
    return c
class MaintenanceScene(legacy.Scene):
    wear=False
    def react(self):
        if not self.wear:return super().react()
        z=self.snap();events=[];di=self.idx["donor"];v=legacy.v
        for a in sorted(self.states):
            i=self.idx[a];roles=self.roles[a];links=self.links[a]
            pg={n:v.gap(self.m,self.d,n,"donor") for n,r in roles.items() if r=="port"}
            speeds={n:float(legacy.np.linalg.norm(legacy.point(z,i,n)-legacy.point(z,di,"donor"))) for n in pg}
            obs=dict(touch={n:abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and speeds[n]<=1e-8 for n,g in pg.items()},reserve_J=.025*self.states[a]["E"])
            geo=dict(ports=pg,links=[dict(edge=[p,q],**v.gap(self.m,self.d,p,q)) for p,q in links],relative_speed=speeds)
            local=copy.deepcopy(self.states[a])|self.stock
            ev=v.react(local,roles,links,obs,geo,True,v.choose(copy.deepcopy(obs),True))
            self.stock={k:local[k] for k in ("x","z","d")};self.states[a]={k:local[k] for k in ("nodes","E","Q")}
            events.append(dict(owner=a,obs=obs,geometry=geo,intake=ev["intake"],accepted=ev["accepted"],converts=ev["converts"],basal=ev["basal"],repairs=ev["repairs"]))
        return events
class PersistentBody(ActiveBody):
    def __init__(self,config,wear=False,instrument=None):
        self._config=copy.deepcopy(config);self._native_config=config_domain(self._config,wear)
        self._scene=MaintenanceScene(self._native_config,config["dt"]);self._scene.wear=wear
        self._wear=wear;self._instrument=instrument;self._init_active()
    def _validate(self):
        s=self._scene;a=self._config["body"]["owner"];z=s.snap();led=self._ledger()
        need(not any(s.d.qfrc_applied) and not any(s.d.xfrc_applied.flat),"unsettled force")
        paid=604-s.units();need(type(paid)==int and paid in (0,1),"paid count")
        for v in led.values():need(numeric(v),"finite ledger")
        n=round(led["external_impulse_Ns"]/.05)
        need(n>=0 and paid+n<=s.step,"external count");near(led["external_impulse_Ns"],.05*n)
        va=.1-.05*paid;vd=.1+.1*paid+.05*n
        near(led["actuator_heat_J"],.0175*paid)
        near(led["external_work_J"],.5*(vd**2-(.1+.1*paid)**2))
        near(z["P"][0],.3+led["external_impulse_Ns"]);near(z["P"][1],0);near(z["L"],0)
        for b,m,v in zip(z["bodies"],(2.,1.),(va,vd)):
            near(b["M"],m,1e-12);near(b["V"][0],v);near(b["V"][1],0);near(b["w"],0);near(b["angle"],0)
        near(z["K"],va**2+.5*vd**2)
        near(.025*s.units()+z["K"]+led["actuator_heat_J"]-led["external_work_J"],.025*604+.015)
        need(self.action_status is None or (type(self.action_status)==str and self.action_status in ("accepted","reserve","contact")),"receipt")
        need(self.action_status!="accepted" or paid==1,"receipt admission")
        need(self._active_transition==bool(paid+n),"active flag")
        for q in s.states[a]["nodes"].values():
            need(all(type(v)==int and v>=0 for v in q.values()) and q["integrity"]<=2 and q["fuel"]<=1 and q["integrity"]+q["precursor"]+q["waste"]==4,"node inventory")
            if not self._wear:need(q["integrity"]==2 and q["precursor"]==2 and q["waste"]==0,"neutral wear")
        return paid
    def checkpoint(self):
        self._validate();p=dict(schema=NS,config=copy.deepcopy(self._config),wear=self._wear,sources=sources(),native=seal(self._scene.payload()),ledger=self._ledger(),receipt=self.action_status)
        return seal(p)
    @classmethod
    def restore(cls,config,obj,expected_cursor,wear=False,instrument=None):
        try:
            c=config_domain(config,wear);count(expected_cursor)
            fields(obj,"payload sha256");p=obj["payload"];need(obj["sha256"]==sha(canon(p)),"digest")
            fields(p,"schema config wear sources native ledger receipt")
            need(p["schema"]==NS and p["sources"]==sources(),"schema/source")
            need(type(p["wear"])==bool and p["wear"]==wear and canon(config)==canon(p["config"]),"configuration/wear")
            n=p["native"];fields(n,"payload sha256");need(n["sha256"]==sha(canon(n["payload"])),"native digest")
            r=n["payload"]["record"];need(type(r["step"])==int and r["step"]==expected_cursor,"cursor")
            a=config["body"]["owner"];st=r["states"][a];stock=r["stock"]
            fields(st,"nodes E Q");fields(stock,"x z d")
            for v in [st["E"],st["Q"],*stock.values()]:count(v)
            units=4*(sum(v["fuel"] for v in st["nodes"].values())+stock["x"])+stock["d"]+st["E"]+st["Q"]
            paid=604-units;need(type(paid)==int and paid in (0,1),"paid count")
            # Reuse the old strict closed-chemistry loader on a COPY; never expose this projection.
            shadow=copy.deepcopy(n["payload"]);shadow["record"]["states"][a]["Q"]+=paid
            base=Body.restore(config,seal(dict(schema=VERSION,config=config,source=source_hash(),native=seal(shadow))),expected_cursor)
            self=cls.__new__(cls);self._config=copy.deepcopy(config);self._native_config=c;self._scene=base._scene
            self._scene.__class__=MaintenanceScene;self._scene.wear=wear;self._wear=wear;self._instrument=instrument
            self._scene.states[a]["Q"]-=paid
            led=p["ledger"];fields(led,"actuator_heat_J external_work_J external_impulse_Ns")
            self._actuator_heat=led["actuator_heat_J"];self._external_work=led["external_work_J"];self._external_impulse=led["external_impulse_Ns"]
            self._active_transition=bool(paid or self._external_impulse);self.action_status=p["receipt"]
            self._validate()
            need(canon(self.checkpoint())==canon(obj),"exact readback")
            return self
        except (KeyError,TypeError,IndexError,AttributeError,OverflowError) as e:raise ValueError("checkpoint rejected: "+str(e)) from e
def perturb_donor(body):
    need(type(body)==PersistentBody,"persistent body required")
    return body._step(None,True)
