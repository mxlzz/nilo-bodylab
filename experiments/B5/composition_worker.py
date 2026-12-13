"""Isolated caller for virtual-body composition; no expected outcomes or evaluator."""
import copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"reference"))
from composition_population import CompositionPopulation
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
    if mode=="negative":
        cp=q["checkpoint"];k=cp["payload"]["record"]["step"];s=CompositionPopulation.restore(cfg,cp,k,wear);reasons={}
        def probe(name,fn):
            before=canon(s.checkpoint())
            try:fn()
            except ValueError as e:
                assert canon(s.checkpoint())==before and calls==0
                reasons[name]=str(e);put("negatives.json",dict(steps=calls,reasons=reasons));return
            raise AssertionError("accepted negative "+name)
        for name,c,e in [
            ("command-bool",{"A":True},{}),("command-owner",{"X":1},{}),("command-range",{"A":2},{}),("command-multiple",{"A":1,"B":1},{}),
            ("pulse-bool",{},{"D0":True}),("pulse-nonfinite",{},{"D0":float("inf")}),("pulse-owner",{},{"X":.01}),("pulse-oversize",{},{"D0":.31}),
            ("pulse-multiple",{},{"D0":.01,"D1":.01}),("pulse-cumulative",{},{"D0":.01}),("simultaneous",{"A":1},{"D0":.01})]:
            probe(name,lambda c=c,e=e:s.advance(c,e))
        def config_bad(name,mut):
            c=copy.deepcopy(cfg);mut(c);probe(name,lambda:CompositionPopulation(c,wear))
        config_bad("config-chain",lambda c:c["development"][1].update(anchor="missing"))
        config_bad("config-overlap",lambda c:c["instances"][1].update(origin_m=c["instances"][0]["origin_m"],sign=1))
        config_bad("config-reserve",lambda c:c["instances"][0].update(reserve_quanta=9))
        probe("config-wear",lambda:CompositionPopulation(cfg,1))
        def corrupt(name,mut):
            p=copy.deepcopy(cp["payload"]);mut(p);probe(name,lambda:CompositionPopulation.restore(cfg,seal(p),k,wear))
        corrupt("action-count",lambda p:p["paid"].update(A=99))
        corrupt("action-order",lambda p:p["actions"].reverse())
        corrupt("action-owner",lambda p:p["actions"][0].update(owner="X"))
        corrupt("action-donor",lambda p:p["actions"][0].update(donor="D1"))
        corrupt("action-mass-work",lambda p:p["actions"][0].update(work_J=.0075))
        corrupt("heat",lambda p:p["heat"].update(A=.3))
        corrupt("environment-order",lambda p:p["environment"].reverse())
        corrupt("environment-sum",lambda p:p["environment_ledger"]["D0"].update(impulse_Ns=9))
        corrupt("environment-work",lambda p:p["environment"][0].update(work_J=.1))
        corrupt("environment-cap",lambda p:p["environment"][0].update(impulse_Ns=.31))
        corrupt("growth-order",lambda p:p["record"]["history"].reverse())
        corrupt("growth-owner",lambda p:p["record"]["history"][0].update(owner="B"))
        corrupt("recipe",lambda p:p["record"]["recipe"][0]["members"][0][1].__setitem__(0,99))
        corrupt("wear-inventory",lambda p:p["record"]["states"]["A"]["nodes"]["AP"].update(waste=99))
        corrupt("stock",lambda p:p["record"]["stocks"]["D0"].update(x=-1))
        corrupt("vector",lambda p:p["record"].update(vector="AAAA"))
        corrupt("physical",lambda p:p["record"]["physical"].update(K=99))
        corrupt("config-binding",lambda p:p["config"]["instances"][0].update(reserve_quanta=0))
        corrupt("source",lambda p:p["sources"].update({"composition_population.py":"0"}))
        corrupt("receipt",lambda p:p["receipt"].update(A="impossible"))
        put("final.json",s.checkpoint());return
    predecessor=q.get("predecessor")
    cls=LifecyclePopulation if predecessor=="lifecycle" else RepeatablePopulation if predecessor=="repeatable" else CompositionPopulation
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
        before=s.checkpoint();s.observe_all();s.observe_all();assert s.checkpoint()==before
        put("final.json",before);assert calls==q["steps"]-cut;put("counts.json",dict(steps=calls,restored=mode=="restore"))
if __name__=="__main__":main(json.load(sys.stdin),Path(sys.argv[1]))
