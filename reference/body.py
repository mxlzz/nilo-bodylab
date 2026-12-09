"""BodyLab reference v0.1.0 (B1.0): a fixed planar body, not a controller."""
import copy,hashlib,importlib.util,json,math,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"experiments/T01-C01/runtime.py"
spec=importlib.util.spec_from_file_location("bodylab_fixed_scene",SOURCE)
legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
VERSION="bodylab.reference/1"
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,reason):
    if not x:raise ValueError(reason)
def fields(x,keys):
    need(type(x)==dict and set(x)==set(keys.split()),"schema fields: "+keys)
def numeric(x):
    return type(x) in (int,float) and math.isfinite(x)
def vec(x,n):
    need(type(x)==list and len(x)==n and all(numeric(y) for y in x),"vector")
def count(x):
    need(type(x)==int and x>=0,"nonnegative integer stock")
def decode(raw):
    def pairs(items):
        out={}
        for k,v in items:
            need(k not in out,"duplicate field");out[k]=v
        return out
    def bad(x):raise ValueError("nonfinite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
def project(config):
    fields(config,"schema dt body environment")
    need(type(config["schema"])==int and config["schema"]==1,"schema")
    dt=config["dt"];need(type(dt)==float and dt in (.001,.0005),"dt")
    b=config["body"];fields(b,"template owner origin_m velocity reserve_quanta")
    need(b["template"]=="port-converter-v1","template")
    a=b["owner"];need(type(a)==str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}",a) is not None and a not in ("donor","environment"),"owner")
    vec(b["origin_m"],2);vec(b["velocity"],3);count(b["reserve_quanta"])
    e=config["environment"];fields(e,"donor");d=e["donor"];fields(d,"position_m velocity stock_quanta")
    vec(d["position_m"],2);vec(d["velocity"],3);count(d["stock_quanta"])
    need(b["velocity"][2]==0 and b["velocity"]==d["velocity"],"B1.0 co-moving domain")
    p=b["origin_m"];c=[p[0]-.5,p[1]]
    need(abs(math.dist(p,c)-.5)<=1e-12,"rigid template geometry")
    need(all(math.dist(n,d["position_m"])>=.5-1e-12 for n in (p,c)),"overlap")
    nodes=[dict(id=a+"P",p=p,role="port"),dict(id=a+"C",p=c,role="converter")]
    edge=[[a+"P",a+"C"]]
    return copy.deepcopy(dict(organisms=[dict(id=a,nodes=nodes,edges=edge,links=edge,velocity=b["velocity"],E=b["reserve_quanta"])],raw=[],donor=dict(p=d["position_m"],velocity=d["velocity"],x=d["stock_quanta"]),requests=[]))
def source_hash():return sha(Path(__file__).read_bytes())
class Body:
    def __init__(self,config,instrument=None):
        self._config=copy.deepcopy(config);self._native_config=project(self._config)
        self._scene=legacy.Scene(self._native_config,self._config["dt"]);self._instrument=instrument
    @property
    def cursor(self):return self._scene.step
    def observe(self):
        s=self._scene;a=self._config["body"]["owner"];p=a+"P";z=s.snap();i=s.idx[a]
        g=legacy.v.gap(s.m,s.d,p,"donor");v=legacy.point(z,i,p);vd=legacy.point(z,s.idx["donor"],"donor")
        touch=bool(abs(g["native"])<=1e-8 and abs(g["geometric"])<=1e-8 and math.dist(v,vd)<=1e-8)
        th=z["bodies"][i]["angle"];x,y=z["bodies"][i]["V"];co,si=math.cos(th),math.sin(th)
        return dict(reserve_J=.025*s.states[a]["E"],touch={p:touch},velocity_body_m_s=[co*x+si*y,-si*x+co*y])
    def advance(self):
        s=self._scene;s.advance();round_event=None
        if s.step%round(.02/s.dt)==0:
            pre=dict(states=copy.deepcopy(s.states),stock=copy.deepcopy(s.stock));events=s.react()
            round_event=dict(pre=pre,events=events,post=dict(states=copy.deepcopy(s.states),stock=copy.deepcopy(s.stock)))
        public=self.observe()
        if self._instrument is not None:self._instrument(dict(record=s.record(),public=copy.deepcopy(public),physiology=round_event))
        return public
    def checkpoint(self):
        native=self._scene.payload();p=dict(schema=VERSION,config=copy.deepcopy(self._config),source=source_hash(),native=dict(payload=native,sha256=sha(canon(native))))
        return dict(payload=p,sha256=sha(canon(p)))
    @classmethod
    def restore(cls,config,obj,expected_cursor,instrument=None):
        c=project(config);fields(obj,"payload sha256");p=obj["payload"]
        need(obj["sha256"]==sha(canon(p)),"digest");fields(p,"schema config source native")
        need(p["schema"]==VERSION and p["source"]==source_hash(),"version/source")
        need(canon(config)==canon(p["config"]),"configuration")
        count(expected_cursor);fields(p["native"],"payload sha256");n=p["native"]["payload"];r=n["record"]
        need(type(r["step"])==int and r["step"]==expected_cursor,"cursor")
        a=c["organisms"][0];recipe=[dict(key=a["id"],members=[[n["id"],n["p"]] for n in sorted(a["nodes"],key=lambda n:n["id"])],velocity=a["velocity"]),dict(key="donor",members=[["donor",c["donor"]["p"]]],velocity=c["donor"]["velocity"])]
        need(canon(r["recipe"])==canon(recipe) and not r["history"] and r["recipe_t"]==0. and r["loss"]==0.,"fixed topology")
        s=legacy.Scene.restore(c,config["dt"],p["native"],expected_cursor)
        self=cls.__new__(cls);self._config=copy.deepcopy(config);self._native_config=c;self._scene=s;self._instrument=instrument
        need(canon(self.checkpoint())==canon(obj),"exact readback")
        return self
