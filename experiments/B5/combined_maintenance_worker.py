"""Isolated caller for virtual-body composition; no expected outcomes or evaluator."""
import copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from composition_population import CompositionPopulation
from general_population import GeneralPopulation
from acquisition_population import AcquisitionPopulation
from combined_maintenance_population import CombinedMaintenancePopulation
from lifecycle_population import LifecyclePopulation
from repeatable_population import RepeatablePopulation
from body import canon
from persistent import seal
from dynamic_population import legacy
def main(q,out):
    out.mkdir(parents=True)
    def put(n,x):(out/n).write_bytes(canon(x))
    put("request.json",q);cfg=q["config"];wear=q["wear"];mode=q.get("mode","capture")
    calls=0;step=legacy.mj.mj_step
    def counted(*a,**kw):
        nonlocal calls
        calls+=1;return step(*a,**kw)
    legacy.mj.mj_step=counted
    cls=CombinedMaintenancePopulation
    if mode=="negative":
        cp=q["checkpoint"];k=cp["payload"]["record"]["step"];s=cls.restore(cfg,cp,k,wear);reasons={}
        def probe(name,fn,expected=None):
            before=canon(s.checkpoint())
            try:fn()
            except ValueError as e:
                assert canon(s.checkpoint())==before and calls==0
                if expected is not None:assert str(e)==expected,(name,str(e),expected)
                reasons[name]=str(e);put("negatives.json",dict(steps=calls,reasons=reasons));return
            raise AssertionError("accepted negative "+name)
        a=cfg["base"]["instances"][0]["owner"];d=cfg["base"]["donors"][0]["id"]
        for name,cmd in [("owner",{"unknown":.1}),("bool",{a:True}),("nonfinite",{a:float("nan")}),("oversize",{a:.201})]:
            probe(name,lambda cmd=cmd:s.advance(cmd),"command")
        b=cfg["base"]["instances"][1]["owner"]
        probe("multiple",lambda:s.advance({a:.1,b:.1}),"command")
        probe("observe",lambda:s.observe("unknown"),"observation owner")
        probe("receipt",lambda:s.receipt("unknown"),"receipt owner")
        probe("environment",lambda:s.advance({}, {d:.01}),"environment forbidden")
        for name,key,value,reason in (("yield","fuel_yield",True,"fuel yield"),("yield-range","fuel_yield",7,"fuel yield"),("substrate","substrate_stock",-1,"substrate stock")):
            bad=copy.deepcopy(cfg);bad[key]=value
            probe(name,lambda bad=bad:cls(bad,wear),reason)
        bad=copy.deepcopy(cfg);extra=copy.deepcopy(bad["base"]["instances"][0]);extra.update(owner="Other",origin_m=[0,6]);bad["base"]["instances"].append(extra)
        probe("domain",lambda:cls(bad,wear),"active population size")
        bad=copy.deepcopy(cfg);bad["base"]["instances"][0]["template"]["nodes"][0]["role"]="unknown"
        probe("graph",lambda:cls(bad,wear),"role")
        bad=copy.deepcopy(cfg);bad["base"]["donors"][0]["position_m"]=bad["base"]["instances"][0]["origin_m"][:]
        probe("overlap",lambda:cls(bad,wear),"initial overlap")
        bad=copy.deepcopy(cfg);bad["base"]["development"]=[{}]
        probe("raw",lambda:cls(bad,wear),"combined raw domain")
        bad=copy.deepcopy(cfg);bad["substrate_stock"]+=1
        probe("config",lambda:cls.restore(bad,cp,k,wear),"binding")
        probe("wear",lambda:cls.restore(cfg,cp,k,not wear),"renewal wear")
        probe("cursor",lambda:cls.restore(cfg,cp,k+1,wear),"cursor")
        probe("digest",lambda:cls.restore(cfg,dict(cp,sha256="0"),k,wear),"digest")
        def corrupt(name,mut,expected=None):
            p=copy.deepcopy(cp["payload"]);mut(p);probe(name,lambda:cls.restore(cfg,seal(p),k,wear),expected)
        corrupt("source",lambda p:p["sources"].update({"combined_maintenance_population.py":"0"}),"binding")
        corrupt("packet",lambda p:p["record"]["states"][a]["nodes"][a+"P"].update(packet=2),"packet occupancy")
        corrupt("substrate-negative",lambda p:p["record"]["stocks"][d].update(substrate=-1),"substrate stock")
        corrupt("substrate-history",lambda p:p["record"]["stocks"][d].update(substrate=99),"replay growth/physiology")
        corrupt("inventory",lambda p:p["record"]["states"][a]["nodes"][a+"P"].update(precursor=99),"replay growth/physiology")
        corrupt("energy",lambda p:p["record"]["states"][a].update(E=99),"replay growth/physiology")
        corrupt("paid",lambda p:p["paid"].update({a:99}),"paid/heat")
        corrupt("heat",lambda p:p["heat"].update({a:99.}),"paid/heat")
        import base64,struct
        def vector(p,n):
            raw=base64.b64decode(p["record"]["vector"]);p["record"]["vector"]=base64.b64encode(struct.pack("<d",n)+raw[8:]).decode()
        corrupt("nonfinite-vector",lambda p:vector(p,float("nan")),"finite vector")
        corrupt("native-vector",lambda p:vector(p,99.),"native state/time")
        return
    predecessor=q.get("predecessor")
    cut=q.get("cut",0)
    with (out/"trace.jsonl").open("wb") as f:
        def emit(row):f.write(canon(row)+b"\n");f.flush()
        s=cls.restore(cfg,q["checkpoint"],cut,wear,instrument=emit) if mode=="restore" else cls(cfg,wear,instrument=emit)
        assert calls==0
        put("initial.json",s.checkpoint())
        for j in range(cut,q["steps"]):
            cmd=q["commands"].get(str(j));env=q["pulses"].get(str(j),{})
            emit(dict(stage="input",cursor=j,commands=cmd,environment=env))
            if predecessor=="lifecycle":s.advance(cmd)
            elif predecessor=="repeatable":s.advance(cmd,env.get("D"))
            else:s.advance(cmd,env)
            if j+1 in q["cuts"]:put("cut-"+str(j+1)+".json",s.checkpoint())
        before=s.checkpoint();s.observe_all();s.observe_all();[s.receipt(a) for a in s.states];assert s.checkpoint()==before
        put("final.json",before);assert calls==q["steps"]-cut;put("counts.json",dict(steps=calls,restored=mode=="restore"))
if __name__=="__main__":main(json.load(sys.stdin),Path(sys.argv[1]))
