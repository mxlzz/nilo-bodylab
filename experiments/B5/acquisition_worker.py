"""Isolated caller for virtual-body composition; no expected outcomes or evaluator."""
import copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from composition_population import CompositionPopulation
from general_population import GeneralPopulation
from acquisition_population import AcquisitionPopulation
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
    cls=GeneralPopulation if q.get("profile")=="general" else AcquisitionPopulation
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
        a=cfg["instances"][0]["owner"];d=cfg["donors"][0]["id"]
        for name,cmd in [("owner",{"unknown":.1}),("bool",{a:True}),("nonfinite",{a:float("nan")}),("oversize",{a:.201})]:
            probe(name,lambda cmd=cmd:s.advance(cmd),"command")
        probe("environment",lambda:s.advance({}, {d:.01}),"environment forbidden")
        bad=copy.deepcopy(cfg);bad["donors"].append(dict(id="Other",position_m=[1.5,0],velocity=[.1,0,0],stock_quanta=2))
        probe("domain",lambda:cls(bad,wear),"acquisition domain")
        bad=copy.deepcopy(cfg);bad["instances"][0]["reserve_quanta"]+=1
        probe("config",lambda:cls.restore(bad,cp,k,wear),"binding")
        probe("wear",lambda:cls.restore(cfg,cp,k,not wear),"binding")
        probe("cursor",lambda:cls.restore(cfg,cp,k+1,wear),"cursor")
        probe("digest",lambda:cls.restore(cfg,dict(cp,sha256="0"),k,wear),"digest")
        def corrupt(name,mut,expected=None):
            p=copy.deepcopy(cp["payload"]);mut(p);probe(name,lambda:cls.restore(cfg,seal(p),k,wear),expected)
        corrupt("source",lambda p:p["sources"].update({"acquisition_population.py":"0"}),"binding")
        corrupt("stock",lambda p:p["record"]["stocks"][d].update(x=99),"replay growth/physiology")
        corrupt("material",lambda p:p["record"]["states"][a].update(E=99),"replay growth/physiology")
        corrupt("paid",lambda p:p["paid"].update({a:99}),"paid/heat")
        corrupt("heat",lambda p:p["heat"].update({a:99.}),"paid/heat")
        corrupt("impulse",lambda p:p["actions"][0].update(impulse_Ns=.201),"action history")
        corrupt("order",lambda p:p["actions"][1].update(step=p["actions"][0]["step"]),"history order/identity")
        corrupt("work",lambda p:p["actions"][0].update(work_J=.02),"paid/heat")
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
